"""独立检查画面位移与三维位置。几何和读片分开运行，不在游戏或影片中绘制标记。"""
import argparse
import csv
import gc
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from 成片 import DEST, FILES, PLAN, RATE

OUT=DEST/'测量'
W,H=960,540
HALF=RATE//2
EDGE=20
STEP=6

def readcameras():
    poses={}
    for place in ('山岭','渡口'):
        with (OUT/(place+'机位.csv')).open(encoding='utf-8-sig') as f:
            for r in csv.DictReader(f):
                poses[int(r['帧'])]=[float(r[k]) for k in ('横向','高度','纵深','朝右','朝上','朝前','焦距毫米')]
    return poses

def cast(plan,output):
    from mathutils import Vector
    from 活动网格 import append,dynamic_point
    sys.path.insert(0,str(HERE.parent/'场景'))
    from 山径复验 import SCAPE,read_mesh
    poses=readcameras()
    level=json.loads((SCAPE/'Echo.json').read_text())['level']
    def camera(f):
        p=poses[f]
        forward=Vector(p[3:6]).normalized()
        right=Vector((forward.z,0,-forward.x)).normalized()
        up=forward.cross(right)
        focal=p[6]*W/36
        def screen(v):
            d=v.dot(forward)
            if d<.1:return -1.,-1.
            return (W-1)/2+v.dot(right)*focal/d,(H-1)/2-v.dot(up)*focal/d
        def line(x,y):
            return (forward+right*((x-(W-1)/2)/focal)+up*(((H-1)/2-y)/focal)).normalized()
        return Vector(p[:3]),screen,line,forward
    def valid(u,v):
        return EDGE<=u<W-EDGE and EDGE<=v<H-EDGE
    for area,source in enumerate(['Ridge.bytes','Hechuan.bytes']):
        group=[s for s in plan if s['place']==area]
        if not group:continue
        ray,_=read_mesh(SCAPE/source)
        setup=append(area)
        for shot in group:
            f=shot['mid']
            start,_,line,axis=camera(f)
            end,project,_,_=camera(f+HALF)
            rows=[]
            ids={}
            moving=[]
            names={}
            if f>=625:first,last=setup(f,f+HALF,start,end)
            for y in range(EDGE,H-EDGE,STEP):
                for x in range(EDGE,W-EDGE,STEP):
                    v=line(x,y)
                    label,d=ray(start,v,2000.)
                    if f>=625:
                        point=dynamic_point(x,y,v,names,ray,project,start,end,axis,label,d,first,last,valid)
                        if point is not None:moving.append(point)
                    if not label or '九响铜钟' in label or d<.15:continue
                    world=start+v*d
                    if area and world.y<0:continue
                    if not area and world.z>90 and world.y<level:continue
                    dst=world-end
                    a,b=project(dst)
                    if not valid(a,b):continue
                    tag,second=ray(end,dst.normalized(),dst.length+.05)
                    if not tag or abs(second-dst.length)>.02:continue
                    key=ids.setdefault(label,len(ids))
                    rows.append((x,y,a,b,(world-start).dot(axis),world.x,world.y,world.z,key))
            if not rows:raise RuntimeError(shot['label']+' 没有可见采样点')
            np.savez(output/(shot['label']+'.npz'),rays=np.array(rows,dtype=np.float32),
                     motions=np.array(moving,dtype=np.float32).reshape(-1,12),bodies=np.array(list(names)),
                     labels=np.array(list(ids)),start=f,end=f+HALF,size=[W,H],poses=[poses[f],poses[f+HALF]])
            print(shot['label'],f,f+HALF,'两个时刻都可见的固定网格取样',len(rows),'运动物件取样',len(moving),flush=True)
        del ray
        gc.collect()

def picture_sequence(path,frame):
    raw=subprocess.check_output([
        'ffmpeg','-nostdin','-loglevel','error','-xerror','-threads','1','-filter_threads','1',
        '-ss',f'{(frame-1)/RATE:.9f}','-i',str(path),'-map','0:v','-an','-frames:v',str(HALF+1),
        '-vf',f'scale={W}:{H}:flags=area,format=gray','-c:v','rawvideo','-threads','1','-f','rawvideo','-'])
    return np.frombuffer(raw,np.uint8).reshape(HALF+1,H,W)

def corners(cv,initial,grid,tile=24):
    # 在每个小区只取初始画面中角点响应最强的可见点。筛选时不读取终点的画面。
    scores=cv.cornerMinEigenVal(initial,blockSize=7,ksize=3)
    x,y=grid[:,:2].astype(int).T
    strength=scores[y,x]
    keep=strength>max(6e-6,float(strength.max())*.0015)
    zone=(y//tile)*W+x//tile
    ranked=np.argsort(-strength)
    _,one=np.unique(zone[ranked],return_index=True)
    ids=ranked[one]
    return grid[ids[keep[ids]]]

def follow(cv,pictures,xy):
    # 跟踪只使用新旧画面的灰度。不给光流任何由模型或相机推算的移动初值。
    initial=np.ascontiguousarray(xy.reshape(-1,1,2),np.float32)
    current=initial.copy()
    use=np.ones(len(xy),dtype=bool)
    params=dict(winSize=(15,15),maxLevel=3,minEigThreshold=1.e-5,
                criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,20,.01))
    for pass_no,seq in enumerate((pictures,pictures[::-1])):
        for a,b in zip(seq,seq[1:]):
            current,ok,_=cv.calcOpticalFlowPyrLK(a,b,current,None,**params)
            x,y=current[:,0].T
            use&=(ok[:,0]==1)&(x>=8)&(y>=8)&(x<W-8)&(y<H-8)
        if pass_no==0:forward=current[:,0].copy()
    use &= np.linalg.norm((current-initial)[:,0],axis=1)<=1.
    return forward,use

def planar(cv,start,end):
    # 棋盘格交叉检验。只用另一半跟踪点拟合一张平面可产生的投影，不复用该点自己。
    test=((start[:,0]//24+start[:,1]//24)%2==0)
    result=np.empty_like(end)
    for part in (test,~test):
        if part.sum()<8:raise ValueError("跟踪点太少，无法复核透视")
        cv.setRNGSeed(821)
        m,_=cv.findHomography(start[~part],end[~part],cv.RANSAC,1.5)
        if m is None:raise ValueError("这组点无法拟合平面")
        result[part]=cv.perspectiveTransform(start[part,None,:],m)[:,0]
    return result

def row(cv,shot,stage,cache,poses):
    f=shot['mid']
    with np.load(cache/(shot['label']+'.npz')) as packed:
        if (int(packed['start'])!=f or int(packed['end'])!=f+HALF
                or list(packed['size'])!=[W,H] or not np.array_equal(packed['poses'],[poses[f],poses[f+HALF]])):
            raise ValueError('分镜或相机已改动，需重新取网格')
        rays=packed['rays']
        labels=packed['labels']
        motions=packed['motions']
        bodies=packed['bodies']
    seq=picture_sequence(DEST/stage/FILES[stage],f)
    picked=corners(cv,seq[0],rays)
    tracks,use=follow(cv,seq,picked[:,:2])
    if use.sum()<20:raise ValueError(shot['label']+' 有效纹理不足')
    pts=picked[use]
    origin=pts[:,:2].copy()
    dest=tracks[use]
    fit=planar(cv,origin,dest)
    observed=np.linalg.norm(dest-origin,axis=1)
    spatial=np.linalg.norm(dest-pts[:,2:4],axis=1)
    flat=np.linalg.norm(dest-fit,axis=1)
    z=pts[:,4]
    near,far=np.quantile(z,[.25,.75])
    a,b=z<=near,z>=far
    def med(v):return round(float(np.median(v)),3)
    def percent(v):return round(100*float(v.mean()),2)
    values=[stage,shot['label'],f,f+HALF,len(picked),len(pts),med(observed),med(spatial),
            round(float(np.quantile(spatial,.9)),3),percent(spatial<2),med(flat),
            med(z[a]),med(observed[a]),med(spatial[a]),med(z[b]),med(observed[b]),med(spatial[b])]
    details=[[stage,shot['label'],f,labels[int(p[8])],int(p[0]),int(p[1]),
              *[round(float(k),4) for k in (*p[5:8],*p[2:4],*q,err,other)]]
             for p,q,err,other in zip(pts,dest,spatial,flat)]
    return values,details,examine_moving(cv,stage,shot,seq,motions,bodies,pts,dest)

def examine_moving(cv,stage,shot,images,cloud,labels,static_pts,static_dest):
    # 两套取样不可互换。其一重查被遮住的静态点，其二在运动物件的可见表面独立挑角点。
    result=[]
    def median(a,b):
        if not len(a):return ''
        return round(float(np.median(np.linalg.norm(a-b,axis=1))),3)
    for i,name in enumerate(labels):
        grid=cloud[cloud[:,8]==i]
        lookup={(int(p[0]),int(p[1])):p for p in grid}
        ids=[]
        hits=[]
        for k,p in enumerate(static_pts):
            hit=lookup.get((int(p[0]),int(p[1])))
            if hit is not None:
                ids.append(k)
                hits.append(hit)
        behind=static_pts[ids,2:4]
        tracked=static_dest[ids]
        alt=np.asarray(hits,dtype=np.float32).reshape(-1,12)
        old=[len(ids),median(behind,tracked),median(alt[:,9:11],tracked),median(alt[:,2:4],tracked)]
        front=grid[grid[:,11]==1]
        new=[0,0,'','','']
        if len(front):
            pts=corners(cv,images[0],front,tile=12)
            if len(pts):
                target,keep=follow(cv,images,pts[:,:2])
                q,t=pts[keep],target[keep]
                new=[len(pts),len(q),median(q[:,2:4],q[:,9:11]),median(q[:,9:11],t),median(q[:,2:4],t)]
        result.append([stage,shot['label'],name,shot['mid'],shot['mid']+HALF,*old,*new])
    return result

MOVING=['片源','镜头','物件','起帧','止帧','静态点中被挡住的个数','用后景预测','用前景但锁住不动','前景跟随动画',
        '可见表面另选点','往返有效点','自身运动投影量','锁住不动的误差','动画重投误差']

SUMMARY=['片源','镜头','起帧','止帧','入选点','往返有效点','观测位移中位','三维误差中位','三维误差90分位',
         '三维误差小于两像素占比%','单平面误差中位','近组纵深米','近组位移','近组三维误差','远组纵深米','远组位移','远组三维误差']
DETAIL=['片源','镜头','起帧','网格','取样列','取样行','横','高','深','预测列','预测行','跟踪列','跟踪行','三维误差','单平面误差']

def report(output,summary,points,moving):
    lines=['入岭听泉 · 实拍位移与模型复投影','',
           '每镜从定格帧出发跟踪半秒，取实际影片中连续的 13 帧。两部片各测 14 段。画面按面积缩至 960 × 540。像素值指这个尺寸，左上角像素中心为（0，0），横向向右，纵向向下。场景以米计。',
           '一、从 Blender 读回的镜头位置、朝向和焦距确定视锥。起点画幅内每隔 6 像素发一条射线，取游戏实体三角面的第一个交点。把交点投到半秒后的相机，复查遮挡。忽略透明树叶、布、部分绳索、水面和火焰，不取摆动的钟身。',
           '二、每个 24 × 24 像素小区最多取一个有纹理的点。将起点给光流，逐帧向前跟到终点，再倒回起点。途中失去纹理、越出边界或往返偏差超过 1 像素的点不计。跟踪过程中不提供模型推算的终点，也不按终点误差挑点。',
           '三、将画面交错分成两组小区。用一半点估计平面透视变换，检验另一半，再对调。三维误差和单平面误差都是预测终点到实测终点的距离。另按起点沿光轴的纵深排序，最近和最远各取四分之一。',
           '','所有镜头按同一标准保留。跟踪点可能落在遮住实体的树叶、水花和人物上，反光、雾、重复纹样、动态物体和边缘混色也会改变结果。静态网格不包含运行时效果。此项用于发现值得回看的局部，无法单独证明每个物体都正确，还需要打开场景和回看影片。','']
    for tag in ('实机','终渲'):
        data=np.array([p[-2:] for p in points if p[0]==tag])
        if not len(data):continue
        pool=[s for s in summary if s[0]==tag]
        n=sum(s[7]<s[10] for s in pool)
        lines.append(f'{tag}　{len(pool)} 段共 {len(data):,} 个往返有效点，三维误差中位数 {np.median(data[:,0]):.3f} 像素，单平面误差中位数 {np.median(data[:,1]):.3f} 像素。{n} 段的三维误差中位数更低。')
        peak=max(pool,key=lambda s:s[8])
        lines.append(f'九十分位误差最大的一段为{peak[1]}，第 {peak[2]} 至 {peak[3]} 帧，约 {peak[8]:.2f} 像素。')
    lines.append('')
    lines.extend(['动件单独复核','',
          '打开已保存的两份 Blender 总景，只载入铜钟、渡船、水轮及父级，读取起止两帧的完整变换。对实体表面求交，计算同一位置在两帧的世界坐标及投影。仍用影片实际画面复核，未修改上面的原始统计。',
          '《活动物件视差.csv》前一组取原来跟踪过的静态点，找出初始射线被独立物件挡住的点。保持影片中的实测终点，比较忽略遮挡、使用前景但将它固定在初始位置、使用实际运动的三种预测。只看首帧的遮挡，不因末帧发生遮挡而剔除。',
          '后一组只在两个时刻都能看到的活动表面上选点，每个 12 × 12 像素小区最多取一个。记录物件本身运动引起的投影差，以及模型固定、模型运动时分别与画面实测位置相差多少。表内均为像素中位数，空白表示没有可用点。点少或自身运动接近一个像素时，不能只看误差大小判断运动准确程度。',''])
    for r in moving:
        if r[1].startswith(('09-','12-','13-')) and r[10]>=10:
            lines.append(f'{r[0]}　{r[1]}　{r[2]}　另取 {r[10]} 个有效点，锁住物件时相差 {r[12]} 像素，按动画跟随时相差 {r[13]} 像素。')
    lines.extend(['','固定网格逐镜见《半秒视差.csv》。完整点表可用《验视差.py》重建，临时文件不放进游戏。'])
    (output/'半秒视差.txt').write_text('\n'.join(lines)+'\n')
    with (output/'半秒视差.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows([SUMMARY,*summary])
    print('\n'.join(lines[8:12]))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--临时目录',type=Path,default=Path('/private/tmp/stl-art'))
    parser.add_argument('--几何',action='store_true',help='由 Blender 的包围体树取可见面，不运行光流')
    parser.add_argument('--片源',choices=('终渲','实机','灰模'),nargs='+',default=['实机','终渲'])
    parser.add_argument('--镜号',type=int,nargs='+')
    parser.add_argument('--记录',action='store_true')
    opts=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else None)
    cache=opts.临时目录/'视差'
    cache.mkdir(exist_ok=True,parents=True)
    group=[s for i,s in enumerate(PLAN,1) if not opts.镜号 or i in opts.镜号]
    if opts.几何:
        cast(group,cache)
        return
    import cv2 as cv
    cv.setNumThreads(1)
    poses=readcameras()
    summary,points,moving=[],[],[]
    for tag in opts.片源:
        for shot in group:
            result,details,objects=row(cv,shot,tag,cache,poses)
            moving.extend(objects)
            print(*result,flush=True)
            summary.append(result)
            points.extend(details)
    with (cache/'复投影点表.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows([DETAIL,*points])
    if opts.记录:
        if opts.片源!=['实机','终渲'] or len(group)!=len(PLAN):
            raise ValueError('完成两部全片后才能写入影册。')
        report(OUT,summary,points,moving)
    else:
        with (cache/'视差抽查.csv').open('w',encoding='utf-8-sig',newline='') as f:
            csv.writer(f).writerows([SUMMARY,*summary])
    with ((OUT if opts.记录 else cache)/'活动物件视差.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows([MOVING,*moving])

if __name__=='__main__':
    main()
