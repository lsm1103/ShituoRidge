"""听泉洞。主路穿过对开的寨门，下到潭边，再沿吊桥登上悬钟台。
几何、灯位和导出路径共用米制坐标。下文所有点均为横向、高度、进深。
"""
from 坊 import *
import 听泉洞钟 as bellsmith, 听泉洞木作 as wood, 听泉洞岩廊 as rock

nodes = [
    (28.914, 13.634, 93.53, 1.876),
    (29.018, 13.589, 96.52, 1.829),
    (29.937, 13.047, 99.34, 2.006),
    (30.359, 12.587, 102.56, 1.927),
    (29.553, 11.884, 106.18, 1.891),
    (27.865, 11.019, 110.47, 2.07),
    (26.118, 10.285, 114.23, 2.126),
    (25.153,  9.718, 117.74, 2.051),
    (25.201,  9.434, 120.46, 1.974),
    (25.854,  9.456, 123.52, 1.936),
    (26.919,  9.718, 127.15, 1.837),
    (28.238, 10.104, 131.81, 1.783),
    (29.361, 10.721, 135.71, 1.765),
    (30.064, 11.269, 138.88, 1.916),
    (30.160, 11.280, 141.20, 2.721),
]
PIVOT = (30.16, 17.82, 144.05)
POOL = 8.59
guide = [(97.61,1),(102.47,-1),(107.89,1),(114.81,-1),
         (124.72,-1),(128.45,1),(132.51,-1),(136.35,1)]

def lamp_sites(A):
    return [A.bank(A.length(z),side,-.038,1.178 if z>120 else 1.568) for z,side in guide]
# 动态发光面和声源共用这些灯芯中心，在生成时核验与路径的间距。
lights = [
    (31.075821,14.978632,96.957535),
    (28.473460,14.169949,102.393341),
    (30.720713,13.107963,108.590190),
    (23.940079,11.750564,114.132096),
    (24.401384,10.703982,125.250582),
    (29.000977,10.992073,127.965941),
    (26.772754,11.371934,132.998556),
    (31.207379,12.011610,135.926434),
]

def ease(lo,hi,t):
    a=clamp((t-lo)/(hi-lo))
    return a*a*(3-2*a)

def _open(C):
    """原铜环、门钉与门板一起绕门轴向内打开。墙、檐和门柱原地保留。"""
    for g in C.allparts:
        if g.name=='寨门·铜环':
            g.name='崖门·对开铜环'
            for key in ('Planks','Gold','Iron'):
                ids=g.tri.get(key,())
                for j in set(ids):
                    x,y,z=g.verts[j]
                    if abs(x-28.914)>2.292 or z<93.055 or z>93.667:continue
                    # 门柱上包铁的内缘在 x=±2.207，留在原位。
                    if key=='Iron' and abs(x-28.914)>2.18 and not 93.335<z<93.441:continue
                    side=1 if x>28.914 else -1
                    turn=side*1.622
                    q=(28.914+2.283*side,13.589,93.515)
                    g.verts[j]=around((x,y+.115,z),q,turn)
                    g.norm[j]=rot(g.norm[j],turn)
        if g.name=='听松楼·外廊':
            for j,(x,y,z) in enumerate(g.verts):
                if y>12.61 and 91.106<z<93.343 and 26.30<x<30.81:
                    g.verts[j]=(x+(-.631 if x<28.914 else 1.117),y,z)
    for j,(x,y,z,k) in enumerate(C.lights):
        if 91.106<z<93.343 and 26.30<x<30.81 and y>12.61 and k>2:
            C.lights[j]=(x+(-.631 if x<28.914 else 1.117),y,z,k)

def _excavate(C):
    """剔掉与洞腔相交的旧山芯和封门，没有改变山体远眺时的外沿。"""
    keep=[]
    for g in C.allparts:
        if not g.name.startswith(('幽窟·','崖门·洞顶','层山·','峰壁·','峰岭·','崖冠·','岭·')):
            keep.append(g)
            continue
        points=np.asarray(g.verts,dtype='f4')
        if points[:,2].max()<92 or points[:,0].max()<6 or points[:,0].min()>56:
            keep.append(g)
            continue
        for key,indices in g.tri.items():
            if not indices:continue
            tris=np.asarray(indices,dtype='i4').reshape(-1,3)
            p=points[tris]
            lo=p.min(axis=1)
            hi=p.max(axis=1)
            def within(x0,x1,y0,y1,z0,z1):
                return ((hi[:,0]>x0)&(lo[:,0]<x1)&(hi[:,1]>y0)&(lo[:,1]<y1)&
                        (hi[:,2]>z0)&(lo[:,2]<z1))
            inside=within(23.1,35.8,8,22.65,94.68,111.7)|within(8,55,2,39,109.2,162.2)
            inside|=within(28,44,30,85,120,140)|within(34,49,17,90,140,157)
            if g.name=='幽窟·深处' and key!='Cavern':
                inside=within(26.51,31.32,11,19.2,93.43,94.83)
            else:
                inside|=within(26.05,31.624,12,18.814,91.145,97.616)
            if inside.any():
                g.tri[key]=tris[~inside].ravel().tolist()
        # 去掉没有面引用的点，让剔除范围与实际保留下来的几何一致。
        refs=np.zeros(len(g.verts),dtype=bool)
        for ids in g.tri.values():refs[ids]=True
        if not np.any(refs):continue
        if not np.all(refs):
            mask=refs.nonzero()[0].tolist()
            remap=np.cumsum(refs,dtype='i4')-1
            for name in ('verts','norm','col','uv'):
                rows=getattr(g,name)
                setattr(g,name,[rows[i] for i in mask])
            for k,ids in g.tri.items():
                g.tri[k]=remap[ids].tolist()
        keep.append(g)
    C.allparts[:]=keep

# 洞顶沿天然断层先低后高，在盐场上方裂为天井。断面为 进深、轴心、半宽、基脚、冠高。
sections=crv([
    (93.55,28.914,4.474,10.14,20.47),
    (98.36,29.25,4.897,9.04,20.33),
    (102.81,30.24,5.816,8.92,20.95),
    (107.69,29.02,5.451,7.78,19.74),
    (111.93,29.16,8.727,5.33,21.25),
    (115.64,31.22,14.86,3.34,25.16),
    (121.31,32.09,18.49,3.09,29.76),
    (129.61,32.58,20.93,2.58,33.69),
    (136.28,32.98,19.67,2.84,31.38),
    (142.93,32.24,17.89,3.19,26.48),
    (149.15,32.81,15.81,3.04,23.83),
    (153.82,33.65,12.55,3.23,22.18),
    (158.14,32.48,8.03,3.27,19.38),
    (160.61,31.83,3.84,2.65,14.27),
    (162.61,31.83,.61,2.68,5.39),
],10)

def ceiling(C):
    g=C.group('崖门·龙脊暗河')
    shafts=[(36.1,130.,4.559,6.73),(41.36,148.34,4.089,6.147)]
    rims=[[],[]]
    for side in (-1,1):
        arcs=[[],[]]
        rows=70
        base=len(g.verts)
        for j,(z,center,w,bottom,top) in enumerate(sections):
            factor=ease(107,119,z)
            choice=0 if z<138.9 else 1
            cx,cz,rx,rz=shafts[choice]
            edge=(z-cz)/rz
            split=abs(edge)<1
            half=rx*sqrt(max(0,1-edge*edge))
            shift=factor*(1-ease(154,159,z))*(36.1+5.26*ease(137,142,z)-center+.416*sin(z*1.07))
            shift=clamp(shift,-w*.87+half,w*.87-half)
            a0=asin((shift+side*half)/w)
            for i in range(rows+1):
                u=i/rows
                a=a0+(side*pi*.5-a0)*u
                x=center+w*sin(a)
                y=bottom+(top-bottom)*max(0,cos(a))**.72
                # 两组节理的走向固定在世界坐标，斜交层压出的暗缝沿纵向贯通。
                t=x-.34*z
                k=y-.237*x+.16*z+.72*sin(t*.387+y*.43)
                cleft=.36*sin(.817*t+.177*y)+.226*sin(1.291*t-.681*y)+.19*cos(k*1.427)
                strata=.371*abs(sin(k*1.37+.177*t))+.221*abs(sin(k*3.292))
                amount=(.53+.94*factor)*(.21+cleft-strata+.124*sin(t*3.176-y*1.11+z))
                q=(x+amount*sin(a),y+amount*cos(a),z+.535*amount)
                light=.846+.229*cleft-.295*strata+.079*sin(k*.33)
                g.point(q,(a*w*.193,z*.194),tint('9d9e9a',light))
                if i==0 and split:arcs[choice].append(q)
        g.connect('Cavern',base,rows,len(sections)-1,side<0)
        for rim,arc in zip(rims,arcs):rim.extend(arc if side<0 else reversed(arc))
    # 井口沿不规则自然断面向上收口，再展开到山脊。光从实际留空的截面落入。
    for rim,(cx,cz,rx,rz) in zip(rims,shafts):
        base=len(g.verts);n=len(rim)
        for j in range(8):
            for i,p in enumerate(rim+[rim[0]]):
                x,y,z=p
                d=(x-cx,z-cz)
                h=[0,1.02,2.11,4.37,7.4,11.7,16.3,25.4][j]
                f=1+(sin(i/n*tau*7+j*.49)*.11-.093*sin(j*.76)+.0131*h)*min(1,h)
                g.point((cx+f*d[0],y+h,cz+f*d[1]),(i/n*6,h*.211),tint('97998e',.824+.13*sin(i*.8+j)))
        g.connect('Cavern',base,n,7)
    g.box('Cavern',(31.883,4.345,162.58),(2.527,4.673,1.557),'524e4a')
    g.box('Cavern',(32.43,2.17,135.72),(46.98,1.48,56.64),'4d544f')
    return g

def ground(C,M,A):
    g=C.group('崖门·落泉石径')
    start=A.length(92.92)
    end=A.length(120.32)
    n=ceil((end-start)/.315)
    lateral=[-3.2,-1.34,-1,-.77,-.36,.07,.43,.844,1,1.452,4.1]
    for j in range(n+1):
        t=j/n
        d=start+(end-start)*t
        x,y,z,w=A.pos(d)
        for f in lateral:
            cliff=ease(1.01,2.97,abs(f))
            p=A.point(d,f*w,-.043-cliff*(7.31+.41*sin(z)))
            g.point(p,(f*.923,d*.418),tint('76695a',.914+.076*sin(d*2+f)))
    g.connect('Silt',0,len(lateral)-1,n,True)
    for j in range(n):
        d=start+(j+.5)*(end-start)/n
        x,y,z,w=A.pos(d)
        rise=A.gradient(d)
        a=A.aim(d)
        cuts=2 if j%3==0 else 3
        borders=[-w]+[w*(2*i/cuts-1+M.r(-.12,.12)) for i in range(1,cuts)]+[w]
        for p,q in zip(borders,borders[1:]):
            m0=(p+q)*.5
            turn=(A.aim(d+.15)-A.aim(d-.15))
            sz=max(.185,.317-turn*m0)
            M.plate(g,A.point(d,m0,.006),q-p-.009,sz,a,.202,rise*cos(a)*.49,q=.193,side=rise*sin(a)*.49)
    wood.trestle(C,M,A,end,A.length(138.76))
    g=C.group('崖门·钟台')
    g.box('Mortar',(30.16,8.136,143.519),(8.733,6.076,9.776),'75726d',uvsize=3.81)
    g.box('Slate',(30.16,11.189,143.387),(8.872,.123,9.516),'58534c',uvsize=2.361)
    for j in range(13):
        for k in range(6):
            x=30.16+(k-2.5)*1.472
            z=138.946+j*.72
            M.plate(g,(x,11.274,z),1.462,.714,t=.357,q=.089)

def pool(C):
    g=C.group('听泉·伏流')
    levels=np.asarray(sections)
    for j in range(208):
        z=109.63+j*.252
        x=np.interp(z,levels[:,0],levels[:,1]);w=np.interp(z,levels[:,0],levels[:,2])+.28
        for i in range(173):
            u=x+w*(i/86-1)
            g.point((u,POOL,z),(u*.171,z*.171),'2d5359',Y)
    g.connect('CavePool',0,172,207,True)

def build(C,M,A,B):
    _open(C)
    _excavate(C)
    M.rand.seed(314305)
    C.rng.seed(707917)
    roof=ceiling(C)
    ground(C,M,A)
    pool(C)
    assert np.allclose(lights,lamp_sites(A),atol=.002,rtol=0), "灯芯需要依新路径更新"
    wood.lights_and_posts(C,M,A,lights,guide)
    bellsmith.casting(C.group('听泉·九响铜钟'),PIVOT)
    wood.rack(C,M,PIVOT)
    wood.stalls(C,M)
    rock.build(C,M,A,roof,POOL)
