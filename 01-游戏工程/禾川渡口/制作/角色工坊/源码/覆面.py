"""核对前臂至指尖的连续皮肤，网格应当形成没有边界的整体，且不存在非相邻三角形自交。"""
from 实测 import *
from 手臂 import hand,Actor
from 作坊 import LAB
from 角色库 import create,guest
def topo(g):
    tri=np.ascontiguousarray(g.skin_faces,'i')
    edges=np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]])
    ids,count=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    distinct=np.unique(edges,axis=0)
    p=np.unique(tri)
    assert count.min()==count.max()==2, '存在开放边或多余面'
    assert len(distinct)==len(edges),'法线方向不一致'
    assert len(p)-len(ids)+len(tri)==2,'表面未完全连通'
    # 从腕口任一点沿边遍历，应能到达每根手指的末节。
    lookup={i:[] for i in p}
    for x,y in edges:lookup[x].append(y)
    seen=set();pending=[p[0]]
    while pending:
        nxt=pending.pop()
        if nxt in seen:continue
        seen.add(nxt);pending.extend(lookup[nxt])
    assert len(seen)==len(p)
    return tri
def check(lib,a,g,verbose=False):
    tri=topo(g)
    v=np.ascontiguousarray(g.verts,'f')
    out=np.zeros((8000,2),'i')
    n=101 if '拢指提铃' in g.keys else 1
    summary=[];details=[]
    for i in range(n):
        pts=np.ascontiguousarray(v*(1-i*.01)+g.keys['拢指提铃']*(i*.01),'f') if n>1 else v
        hits=lib.folds(pts.ctypes.data,tri.ctypes.data,len(tri),out.ctypes.data,len(out))
        if hits:
            summary.append((i,hits))
            if verbose and (i in (0,25,50,75,100) or not details):
                q=out[:hits];p0,p1=q.T
                ids=tri[q]
                places=pts[ids].mean((1,2))
                st=g.structure[0][0][0]
                details.append((i,hits,ids.min(),ids.max(),np.round(np.mean(places,0),3).tolist(),st,[k[0] for k in g.fingers]))
    if details:print(details,flush=True)
    row='　'.join([a.name,g.name[0]+'手'+('（提灯）' if '提灯' in g.name else ''),'制作' if a.high else '实机',str(len(tri)),str(n),str(len(summary))]+(['峰值 '+str(max(n for i,n in summary))+'，首末 '+str(summary[0][0])+' 至 '+str(summary[-1][0])] if summary else []))
    print(row,flush=True)
    return row
def scan(lib,full=False):
    rows=[]
    def hands(a):
        result=[check(lib,a,g,not full) for g in a.parts if hasattr(g,'skin_faces')]
        assert len(result)==(3 if a.name=='阿蓠' and a.high else 2)
        rows.extend(result)
    if full:
        for idx in range(18):hands(create(idx))
        for i in range(2):hands(create(i,False))
        for i,title in enumerate(['撑篙客','脚夫','盐号账房','老纤夫','青巾客','竹笠客'],2):hands(guest(i,title,True))
        (LAB/'校验/连续皮肤.txt').write_text('人物　手别　用途　三角面数　检查姿势数　自交的姿势数\n每只手从前臂至五指尖为一个封闭表面。逐边检验两面反向共享，排除同一三角面和共顶点的相邻三角面。\n'+'\n'.join(rows)+'\n')
    else:
        for high in (True,False):
            for i in (0,1,2,3,4,9,15):
                a=Actor(i,high)
                a.handgrip=i in (2,3);a.serving=i==9;a.iscrowd=i==15;a.paperhand=1 if i==4 else None
                g=hand(a,1,grip=i in (0,2,3,4,15),armwrap=i==0,slender=.93 if i==2 else 1)
                rows.append(check(lib,a,g,True))
    if not all(row.endswith('　0') for row in rows):raise SystemExit(1)
def build(fn):
    with tempfile.TemporaryDirectory() as d:
        file=Path(d)/'tool.dylib'
        subprocess.run(['c++','-std=c++17','-O3','-dynamiclib',str(HERE/'相交.cpp'),'-o',str(file)],check=True)
        lib=ct.CDLL(str(file))
        lib.folds.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_int];lib.folds.restype=ct.c_int
        fn(lib)
if __name__=='__main__':build(lambda lib:scan(lib,'全员' in sys.argv))
