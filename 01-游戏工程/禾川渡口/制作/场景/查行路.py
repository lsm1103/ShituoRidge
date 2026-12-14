"""在 Blender 后台复查视线和净空。只取实心部件，忽略枝叶与烟。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import 狮驼岭 as L
from 坊 import *
from mathutils.bvhtree import BVHTree
import bisect
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def build(key,strict):
    exclude={'Leaf','Cedar','Grass','Fern','Spray','Flag','Glint','Flame','Paper','Cloth'}
    out=io.BytesIO(zlib.decompress((ART/'Scape'/(key+'.bytes')).read_bytes(),-15))
    assert out.read(4)==b'HC07'
    def I():return struct.unpack('<I',out.read(4))[0]
    def word():return out.read(I()).decode()
    pts=[];idx=[];labels=[];ends=[]
    for _ in range(I()):
        name=word();assert I()==0;n=I()
        p=np.frombuffer(out.read(n*32),'<f4').reshape(-1,8)[:,:3]
        out.read(4*n)
        offset=len(pts);pts.extend(p.tolist())
        for _ in range(I()):
            mat=word();count=I()
            f=np.frombuffer(out.read(4*count),'<i4').reshape(-1,3)
            if mat in exclude or (strict and mat in ['Gilt','Gold','Cord']):continue
            idx.extend((f+offset).tolist())
            labels.append(name+'·'+mat);ends.append(len(idx))
    tree=BVHTree.FromPolygons(pts,idx,all_triangles=True)
    def trace(p,d,maxDistance):
        hit,n,i,dist=tree.ray_cast(p,d,maxDistance)
        if hit is None:return None,None,None
        return tuple(hit),labels[bisect.bisect_right(ends,i)],dist
    return trace
def fmt(p):return str(tuple(round(float(t),2) for t in p)) if p is not None else '无'
def mountain():
    trace=build('Ridge',True)
    for a,b in [((-.15,2.52,-6.24),(-1.97,1.01,0)),((-.15,2.52,-6.24),(-3.6,21.872,96.36)),
            ((20.3,8.61,46.72),(-3.61,13,96.36)),((11.8,8.78,64.16),(-3.61,13,96.36)),
            ((7.6,9.18,79.71),(-4,9,96.36)),((3.7,.1,11.74),(32,22.9,81.71))]:
        p=a;k=[];length=size(sub(b,a));d=unit(sub(b,a))
        for _ in range(11):
            hit,key,t=trace(p,d,length)
            if not key:break
            k.append((fmt(hit),key));p=add(hit,m(d,.056));length-=t+.056
            if length<=0:break
        print(fmt(a),'向',fmt(b),str(k[:3]))
    for a in [(31,13,70),(31,13,73),(31,13,76),(27,12,67)]:
        v,key,t=trace(a,X,10.)
        print(fmt(a),key,fmt(v))
    for path in (L.A,L.B):
        groups={}
        for u in (0,-.73,.73):
            for d in np.arange(0,path.l,.15):
                x,y,z=path.point(d,u,0.)
                p=(x,y+.18,z);v,key,t=trace(p,Y,2.188)
                if not key:continue
                if key not in groups:groups[key]=[]
                groups[key].append((x,y,z))
        for name,hits in groups.items():print(name,len(hits),fmt(hits[0]),fmt(hits[len(hits)//2]),fmt(hits[-1]))
def probe():
    trace=build('Ridge',True)
    for eye,yaw,pitch in [((.08,2.64,-5.84),1.11,6.181),((22.34,8.67,46.18),-2.291,1.41)]:
        a=radians(pitch);b=radians(yaw);f=tan(radians(46.81/2))
        names=[];print('视线',fmt(eye))
        for y in [.052,.097,.147,.199,.241,.331,.424,.512,.581,.642]:
            cells=[]
            for x in [.112,.171,.227,.302,.37,.43,.564,.611,.68,.741,.796,.851,.916,.959]:
                u=(2*x-1)*f*16/9;v=(1-2*y)*f
                depth=v*sin(a)+cos(a)
                q=unit((u*cos(b)+depth*sin(b),v*cos(a)-sin(a),depth*cos(b)-u*sin(b)))
                hit,label,t=trace(eye,q,750)
                if label is None:cells.append(' -- ');continue
                if label not in names:names.append(label)
                cells.append(chr(65+names.index(label))+'%3d'%round(t))
            print('%d'%(y*100),' '.join(cells))
        print(' '.join(chr(65+i)+v for i,v in enumerate(names)))
if __name__=='__main__':
    if '视线' in args:probe()
    else:mountain()
