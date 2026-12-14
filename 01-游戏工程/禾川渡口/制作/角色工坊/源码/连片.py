"""检查静置姿势。把手到物件的最短顶点-面距离与远离主体的部件分别列出。"""
from 姿态检查 import *
def space(a,g):
    m=np.repeat(np.eye(4)[None,:,:],26+len(a.extra),0)
    if a.idx<2:
        _,mat,_=frames(TEST/'新版'/('举铃.bin' if not a.idx else '蓝补丁.bin'));m[:26,:3]=mat[0,:26]
    else:
        for b,mat in a.pose.items():m[b]=mat
    for i,(_,parent,_,_) in enumerate(a.extra):m[i+26]=m[parent]
    return np.ascontiguousarray(skin(g,g.v,m[:,:3,:]),'f')
def nearest(lib,p,g,one,two):
    ids=[]
    for s in (one,two):
        j=g.name.index(s)
        ids.append(g.idx[g.off[j]:g.off[j+1]])
    return lib.gap(p.ctypes.data,ids[0].ctypes.data,len(ids[0]),ids[1].ctypes.data,len(ids[1]))
def test(a,slot,lib):
    g=groups(a,slot)
    p=space(a,g)
    # 笔杆等很长的三角形只有两端带顶点。测试时加密边线与面心，避免把中段接触误报为悬空。
    tr=g.idx
    pts=[p];indices=[tr]
    stride=.015
    a0,b0,c0=tr.T
    sides=np.maximum.reduce([np.linalg.norm(p[i]-p[j],axis=1)for i,j in ((a0,b0),(b0,c0),(c0,a0))])
    old=len(p)
    for k in range(2,33):
        use=tr[(sides>stride*(k-1)) & ((sides<=stride*k) if k!=32 else True)]
        if len(use)==0:continue
        P,Q,R=use.T
        for f in range(1,k):
            x=f/k
            for i,j in ((P,Q),(Q,R),(R,P)):
                pts.append((1-x)*p[i]+x*p[j])
                indices.append(np.stack([i,j,np.arange(old,old+len(use))],1));old+=len(use)
            if f%2==0 and k>3:
                for h in range(1,k-f,2):
                    pts.append((1-x-h/k)*p[P]+x*p[Q]+h/k*p[R])
                    indices.append(np.stack([P,Q,np.arange(old,old+len(use))],1));old+=len(use)
    dense=np.ascontiguousarray(np.concatenate(pts),'f');tr=np.ascontiguousarray(np.concatenate(indices),'i')
    labels=np.zeros(len(dense),'i')
    lib.islands(dense.ctypes.data,len(dense),tr.ctypes.data,len(tr),.022,labels.ctypes.data)
    labels=labels[:len(p)]
    keys,count=np.unique(labels[labels>=0],return_counts=True)
    other=(labels!=keys[np.argmax(count)])&(labels>=0)
    result={}
    for j,n in enumerate(g.name):
        t=g.idx[g.off[j]:g.off[j+1]].ravel()
        if other[t].any():
            isolated=np.unique(t[other[t]])
            result[n]=(len(isolated),p[isolated].mean(0).round(3).tolist())
    props=[g.name[j] for j,k in enumerate(g.group) if k=='身' and g.name[j].startswith(('船缆','灯笼','酒壶','酒盏','户帖','线订','提笔','檀珠','信绳','破碗','托盘','清水碗','厚盏','菜篮','手中工筹','竹篙','背绳','食篮'))]
    hold=[]
    for n in props:
        for h in ['右手','左手']:
            dist=nearest(lib,p,g,h,n)
            if dist<.056:hold.append(h+'距'+n.split(' ·')[0]+f' {1000*dist:.2f} 毫米')
    print(a.name,slot,'　'.join(hold),{n:(v,','.join(f'{x:.3f}'for x in pos)) for n,(v,pos) in result.items()} if result else '通过',flush=True)
def measure(indices):
    with tempfile.TemporaryDirectory() as d:
        file=Path(d)/'contact.dylib'
        subprocess.run(['c++','-std=c++17','-O3','-dynamiclib',str(HERE/'相交.cpp'),'-o',str(file)],check=True)
        lib=ct.CDLL(str(file))
        V,I=ct.c_void_p,ct.c_int
        lib.islands.argtypes=[V,I,V,I,ct.c_float,V];lib.islands.restype=None
        lib.gap.argtypes=[V,V,I,V,I];lib.gap.restype=ct.c_float
        for i in indices:
            a=create(i)
            for s in range(1,len(a.suits)+1):test(a,s,lib)
if __name__=='__main__':measure([int(s)for s in sys.argv[1:]] or range(18))
