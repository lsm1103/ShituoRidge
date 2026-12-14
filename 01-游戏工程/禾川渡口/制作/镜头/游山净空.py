"""从两地实际三角面逐帧计算摄影机能平移的距离，另测两帧之间的净空。"""
import gc, sys, math, json, argparse
from pathlib import Path
import numpy as np
from mathutils import Vector

MAKE = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(MAKE/'场景'))
from 山径复验 import SCAPE, mesh_queries, Reader

# 近裁剪面离镜头 6.2 厘米。为变焦后的四角、幡的摆动和小水纹另留余量。
MARGIN=.32
MAX=3.8
IGNORE={'Spray','Glint','Veil','Flame','Drizzle','Fire','Torrent'}

def vertices(file,target):
    data=Reader(file,b'HC07',True)
    for _ in range(data.number()):
        name,skin,count=data.word(),data.number(),data.number()
        assert not skin
        xyz=data.array(count,8)[:,:3]
        if name==target:return xyz.astype('f8')
        data.take(count*4)
        for j in range(data.number()):
            data.word();data.take(data.number()*4)
    raise ValueError('缺少动态物件 '+target)

def moving(folder,area):
    """逐帧之外还要保证任一别景在整镜时间范围内可以安全拖动。"""
    if area:
        shaft=Vector((14.63,3.108,20.72))
        t=math.radians(51.3)
        axis=Vector((math.sin(t),0,math.cos(t)))
        wheel=vertices(folder/'Wheel.bytes','水碓·木轮')
        radius=np.linalg.norm(wheel[:,:2],axis=1).max()
        lo,hi=wheel[:,2].min(),wheel[:,2].max()
        ship=vertices(folder/'Boat.bytes','渡船')
        # 俯仰、侧倾按各自最大角，任一点位移不超过弧长叠加，再加两路起伏幅度。
        shift=np.linalg.norm(ship,axis=1).max()*math.radians(.431+.917)+.039+.019
        start=Vector((6.315,0,26.41))
        a=start+Vector(ship.min(axis=0));b=start+Vector(ship.max(axis=0))
        print(f'渡船以全船外框另加 {shift:.3f} 米摇摆余量。木轮连轴取整圈半径 {radius:.3f} 米、轴向 {lo:.3f} 至 {hi:.3f} 米的圆柱。')
        def bound(p):
            boat=math.hypot(*(max(0,a[i]-p[i],p[i]-b[i]) for i in range(3)))-shift
            v=p-shaft;z=v.dot(axis)
            rotor=math.hypot(max(0,(v-z*axis).length-radius),max(0,lo-z,z-hi))
            return ('渡船摇摆',boat) if boat<rotor else ('水轮旋转',rotor)
        return bound
    pivot=Vector(json.loads((folder/'Echo.json').read_text())['pivot'])
    bell=vertices(folder/'Ridge.bytes','听泉·九响铜钟')-np.asarray(pivot)
    radius=np.linalg.norm(bell[:,[0,2]],axis=1).max()
    lo,hi=bell[:,1].min(),bell[:,1].max()
    reach=np.linalg.norm(bell[:,1:],axis=1).max()
    # 以吊轴为中心旋转钟身外筒。相邻检查角之间，再扣除半个角距对应的最大弧长。
    angles=[(math.cos(v),math.sin(v)) for v in np.linspace(-math.radians(6.11),math.radians(6.11),27)]
    step=reach*math.radians(6.11)/26
    print(f'钟体以吊轴为中心测正负 6.11 度，半径 {radius:.3f} 米，27 个角度之间另扣 {step:.3f} 米。')
    def bound(p):
        x,y,z=p-pivot
        if max(abs(x),abs(z),abs(y))>MAX+MARGIN+radius+reach:return ('钟体摆动',999)
        d=min(math.hypot(max(0,math.hypot(x,z*c-y*s)-radius),max(0,lo-y*c-z*s,y*c+z*s-hi)) for c,s in angles)
        return ('钟体摆动',d-step)
    return bound

def point(shot, t):
    p=shot['path']
    a,b,c=(Vector(p[k:k+3]) for k in (0,3,6))
    u=.48*t+.52*t*t*(3-2*t)
    return (1-u)**2*a+2*u*(1-u)*b+u*u*c

def survey(folder,area,plan,alternates):
    title='山岭' if not area else '渡口'
    sweep=moving(folder,area)
    ray,near,info=mesh_queries(folder/('Hechuan.bytes' if area else 'Ridge.bytes'),IGNORE)
    def probe(p):
        key,d=near(p,MAX+MARGIN)
        if area and p.y<d:key,d='河面',p.y
        obj,limit=sweep(p)
        if limit<d:return obj,limit
        return key or '半径上限',d
    results=[]
    lengths=[]
    for i,s in enumerate(plan['shots'],1):
        if s['place']!=area:continue
        n=round(s['seconds']*plan['rate'])
        base=[point(s,f/(n-1)) for f in range(n)]
        data=[probe(p) for p in base]
        r=[max(0,math.floor((d-MARGIN)*1000)) for _,d in data]
        # 在 96 赫兹补测中间点。运行时最近一帧的净空要扣除中心点的移动距离。
        lowest=999
        for sub in range(4*(n-1)+1):
            p=point(s,sub/(4*(n-1)))
            k=(sub+2)//4
            allowed=max(0,r[k]*.001-(p-base[k]).length)
            clearance=probe(p)[1]-allowed
            lowest=min(lowest,clearance)
            if clearance<MARGIN-.0002:
                raise ValueError((s['name'],sub,clearance))
        short=min(range(n),key=r.__getitem__)
        print(f"{i:02d} {s['name']}  {n} 帧，最小、中帧、最大半径为 {r[short]*.001:.3f}、{r[n//2]*.001:.3f}、{max(r)*.001:.3f} 米。最近 {data[short][0]}。补测后最小余量 {lowest:.3f} 米。",flush=True)
        other=alternates[i-1]
        eye=Vector(other['eye'])
        if other['shot']!=s['name'] or (Vector(other['aim'])-eye).length<.1 or not 16<=other['lens']<=120:
            raise ValueError('请核对别景机位 '+s['name'])
        obj,room=probe(eye)
        limit=math.floor(1000*min(room-MARGIN,other['limit'],MAX))
        if limit<50:
            raise ValueError(f"{other['title']} 离 {obj} 只有 {room:.3f} 米，请换位")
        print(f"   别景 {other['title']}，离 {obj} {room:.3f} 米，可移动 {limit*.001:.3f} 米。",flush=True)
        results.append({'name':s['name'],'path':s['path'],'rangeMm':r,
                        'eye':other['eye'],'aim':other['aim'],'lens':other['lens'],'roomMm':limit})
        lengths.append(4*(n-1)+1)
    print(f'{title}共 {len(results)} 镜，含帧间复查 {sum(lengths)} 个位置。')
    return results

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--场景',type=Path,default=SCAPE)
    parser.add_argument('--输出',type=Path)
    opts=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    folder=opts.场景
    plan=json.loads((folder/'Journey.json').read_text())
    alternates=json.loads((MAKE/'镜头/别景.json').read_text())
    if len(alternates)!=len(plan['shots']):raise ValueError('别景数量与分镜不符')
    rows=survey(folder,0,plan,alternates)
    gc.collect()
    rows.extend(survey(folder,1,plan,alternates))
    if [s['name'] for s in rows]!=[s['name'] for s in plan['shots']]:
        raise ValueError('分镜顺序有变化，请复查两地的拍摄范围。')
    dest=opts.输出 or folder/'VistaRoom.json'
    temp=dest.with_name('.'+dest.name+'.tmp')
    temp.write_text(json.dumps({'shots':rows},ensure_ascii=False,separators=(',',':'))+'\n')
    temp.replace(dest)
    print('按毫米保存。实景中的街上行人另由游戏留出距离。')

if __name__=='__main__':main()
