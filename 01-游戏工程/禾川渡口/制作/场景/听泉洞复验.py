"""在 Blender 后台验证洞内净空。默认读取运行网格，--局部 则直接用生成器试样。
在禾川渡口目录执行 blender -b --factory-startup --python-exit-code 1 -P 制作/场景/听泉洞复验.py
可在命令最后追加 -- --局部 或 -- --网格目录 临时目录。全程只读，结果写入终端。
"""
import json,io,struct,sys,zlib,os
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]
import 狮驼岭 as S
import 听泉洞 as G
from 坊 import ART

# 对应 RidgeRoute.LimitPath 的纵向终点，以及主路两侧预留的半身宽度。
END_LIMIT=.107
MARGIN=.509
scape=Path(os.environ.get('STL_SCAPE',ART/'Scape'))
if '--网格目录' in sys.argv:
    scape=Path(sys.argv[sys.argv.index('--网格目录')+1]).resolve()

def read():
    if '--局部' in sys.argv:
        S.M.rand.seed(55);S.C.rng.seed(68);S.teahouse()
        S.M.rand.seed(233);S.C.rng.seed(246);S.grotto()
        S.M.rand.seed(12731);S.C.rng.seed(12744);S.carved()
        S.M.rand.seed(925);S.breadthway(S.A,S.A.length(80.74),S.A.length(93.),'山径7')
        G.build(S.C,S.M,S.A,S.B)
        for g in S.C.allparts:
            yield g.name,np.asarray(g.verts,dtype='f4'),g.tri
        return
    info=json.loads((scape/'Echo.json').read_text())
    assert np.allclose(info['pivot'],G.PIVOT,atol=.00001,rtol=0),'悬点坐标没有同步'
    assert abs(info['level']-G.POOL)<.00001,'潭面高度没有同步'
    assert np.allclose(np.asarray(info['sites']).reshape(-1,3),G.lights,atol=.00001,rtol=0),'引灯位置没有同步'
    buf=io.BytesIO(zlib.decompress((scape/'Ridge.bytes').read_bytes(),-15))
    assert buf.read(4)==b'HC07','山岭网格签名错误'
    def num():return struct.unpack('<I',buf.read(4))[0]
    def word():return buf.read(num()).decode('utf-8')
    for _ in range(num()):
        title=word()
        assert num()==0
        n=num()
        pos=np.frombuffer(buf.read(n*32),'<f4').reshape(-1,8)[:,:3]
        buf.seek(n*4,1)
        faces={}
        for _ in range(num()):
            mat=word()
            faces[mat]=np.frombuffer(buf.read(num()*4),'<i4')
        yield title,pos,faces
    with (scape/'Paths.bytes').open('rb') as f:
        assert f.read(4)==b'LR01'
        n=struct.unpack('<I',f.read(4))[0]
        route=np.frombuffer(f.read(n*16),'<f4').reshape(-1,4)
        assert np.allclose(route,S.A.points,atol=.0001,rtol=0),'主路与网格不是同一版'

def tree():
    verts=[];tris=[];names=[]
    lamps={};bell=None;water=None
    skip={'Leaf','Grass','Cedar','Spray','Fern','Cloth','Veil','Torrent','Drizzle','Flag','Flame','Fire','Paper','CavePool','FarRiver'}
    for title,points,faces in read():
        if title.startswith('听泉·引灯'):
            lamps[int(title[len('听泉·引灯'):])]=(points.min(0)+points.max(0))*.5
        if title=='听泉·九响铜钟':
            bell=points
        if title=='听泉·伏流':
            water=points
        if (points.max(0)<[14.,7.,79.]).any() or (points.min(0)>[51.,28.,155.]).any():continue
        blocks=[]
        for mat,indices in faces.items():
            if mat in skip or not len(indices):continue
            ids=np.asarray(indices,dtype='i4').reshape(-1,3)
            body=points[ids]
            test=((body.max(1)>[14,7,79])&(body.min(1)<[51,28,155])).all(1)
            if test.any():blocks.append(ids[test])
        if not blocks:continue
        faces=np.concatenate(blocks)
        compact,indices=np.unique(faces.ravel(),return_inverse=True)
        tris.extend((indices.reshape(-1,3)+len(verts)).tolist())
        verts.extend(points[compact].tolist())
        names.extend([title]*len(faces))
    assert sorted(lamps)==list(range(1,9)),'缺引灯'
    lamp_error=max(np.linalg.norm(lamps[i+1]-np.array(q)) for i,q in enumerate(G.lights))
    assert lamp_error<.00007,'引灯位置与交互配置不一致'
    assert water is not None and np.max(np.abs(water[:,1]-G.POOL))<.00001,'潭面与设定不一致'
    assert bell is not None,'未装配铜钟'
    print('八盏引灯中心最大误差 %.3f 毫米，潭面 %.3f 米'%(lamp_error*1000,G.POOL))
    x,y,z=(bell-np.array(G.PIVOT)).T
    clearance=min((G.PIVOT[1]+y*np.cos(a)-z*np.sin(a)).min()-S.A.pos(S.A.l)[1]
                  for a in np.radians(np.linspace(-8.,8.,65)))
    player_gap=min((G.PIVOT[2]+y*np.sin(a)+z*np.cos(a)).min()-S.A.pos(S.A.l)[2]
                   for a in np.radians(np.linspace(-8.,8.,65)))
    print('摆动 ±8 度，钟口最低离台 %.3f 米，面向终点的最小水平间隔 %.3f 米'%(clearance,player_gap))
    print('计入手动行走的末端余量后，保守水平净距为 %.3f 米'%(player_gap-END_LIMIT))
    assert clearance>.8 and player_gap-END_LIMIT>.31
    print('净空核验网格包含 %d 个三角形'%len(tris))
    return BVHTree.FromPolygons(verts,tris,all_triangles=True),names

def probe(bvh,names):
    A=S.A
    gaps=[];walls=[];route=[];vertical=[];crowd=[]
    d0=A.length(93.1)
    def samples():
        last=A.pos(A.l)
        for d in np.linspace(d0,A.l,round((A.l-d0)/.057)+1):
            width=A.pos(d)[3]-MARGIN
            for f in np.linspace(-1.,1.,11):
                at=Vector(A.point(d,width*f,0))
                if at.z<=last[2]+END_LIMIT:yield at,f
        # 路线终点的水平边线也可以由玩家手动推到。
        x,y,z,w=last
        half=np.sqrt((w-MARGIN)**2-END_LIMIT**2)
        for f in np.linspace(-1.,1.,35):
            yield Vector((x+f*half,y,z+END_LIMIT)),f
    for at,f in samples():
        p=at+Vector((0,.108,0))
        hit=bvh.ray_cast(p,(0.,-1.,0.),.251)
        if hit[0] is None:
            gaps.append((tuple(at),f))
        else:
            route.append(abs(.108-hit[-1]))
        top=bvh.ray_cast(p,(0.,1.,0.),12.)
        if top[0] is not None:
            vertical.append(.108+top[-1])
            if top[-1]<2.064:
                walls.append((names[top[2]],round(at.z,3),round(f,2),round(top[-1],3)))
        # 在路线中轴和边界探测手臂、胸前、头部的横向余量。
        if abs(f)<.99 and abs(f)>.01:continue
        for h in (.45,1.05,1.751):
            near=bvh.find_nearest(at+Vector((0,h,0)),.207)
            if near[0] is not None:
                crowd.append((names[near[2]],round(at.z,3),round(f,2),h,round(near[-1],3)))
    print('抽样 %d 处。踏面高度差中位 %.2f 厘米，99 分位 %.2f 厘米，最大 %.2f 厘米。最低顶高 %.3f 米'%(
        len(route)+len(gaps),100*np.median(route),100*np.percentile(route,99),100*max(route),min(vertical)))
    print('无支撑 %d，头顶或身体遮挡 %d，侧向小于 20.7 厘米 %d'%(len(gaps),len(walls),len(crowd)))
    for items in (gaps,walls,crowd):
        if items:print('首末样本',items[:4],items[-3:])
    return len(gaps)+len(walls)+len(crowd)

def lens(bvh,names):
    route=json.loads((ART/'Scape/Journey.json').read_text())
    rate=route['rate']
    def evaluate(values,u):
        return Vector((1-u)**2*values[i]+2*(1-u)*u*values[3+i]+u*u*values[6+i] for i in range(3))
    issues=0
    for shot in route['shots']:
        if int(shot['place'])!=0 or min(shot['path'][2::3])<80:continue
        count=round(shot['seconds']*rate)
        spaces=[];focal=[]
        for i in range(count):
            t=i/(count-1)
            u=.48*t+.52*t*t*(3-2*t)
            p=evaluate(shot['path'],u)
            target=evaluate(shot['aim'],u)
            n=bvh.find_nearest(p)
            spaces.append(n[-1])
            q=bvh.ray_cast(p,(target-p).normalized(),8.)
            if q[0] is not None:focal.append((q[-1],i,names[q[2]]))
        print(shot['name'],count,'帧，摄影机最小净距 %.3f 米；光轴 8 米内最近处'%min(spaces),
              ('%.3f 米，第 %d 帧，%s'%min(focal)) if focal else '无')
        issues+=sum(d<.09 for d in spaces)+sum(d<1.24 for d,_,_ in focal)
    return issues

if __name__=='__main__':
    bvh,names=tree()
    count=probe(bvh,names)+lens(bvh,names)
    if count:raise ValueError('需复查 %d 个接近或交叠样本'%count)
    print('洞内净空复核通过')
