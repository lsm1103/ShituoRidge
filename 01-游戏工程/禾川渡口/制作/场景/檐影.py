"""把檐下、墙脚、石阶和货摊的环境遮蔽烘入顶点色，运行时不另读体积纹理。
体素只覆盖能走到的河街。动态人物和船不参与，避免物体离开时地上还有影子。
"""
import numpy as np

ORIGIN=np.array([-8.0,-.46,-8.0],np.float32)
STEP=np.float32(.102)
SHAPE=(158,98,514)
SKIP={'Elm','Leaf','Sumac','Grass','Cedar','Fern','Glint','Flame','Paper','Falls','Gilt','SilkTea','SilkFerry','SilkSalt','SilkWine'}
def cover(density,points):
    # 按三角形最长边分档采样。连大块木板也烘得到中间。
    ok=(points.max(1)>=0).all(1)&(points.min(1)<np.array(SHAPE)-1).all(1)
    p=points[ok]
    if not len(p):return
    edge=np.max(np.abs(p-np.roll(p,1,1)),(1,2))
    def paint(q):
        k=np.floor(q.reshape((-1,3))+.5).astype(np.int32)
        k=k[(k>=0).all(1)&(k<SHAPE).all(1)]
        density[tuple(k.T)]=1
    prev=0
    for n in (1,2,4,8,16,32,64,128,256):
        ix=np.flatnonzero((edge>prev)&(edge<=n*.93))
        prev=.93*n
        if not len(ix):continue
        a,b=np.tril_indices(n+1)
        uv=np.stack([n-a,a-b,b],1).astype(np.float32)/n
        batch=max(1,116000//len(uv))
        for i in range(0,len(ix),batch):
            paint(uv@p[ix[i:i+batch]])
def spread(v,r):
    # 可分离的帐篷滤波，近距离保留檐柱和凳脚，远距离只取体量。
    for axis in (1,0,2):
        a=np.zeros_like(v)
        x=np.moveaxis(a,axis,0)
        b=np.moveaxis(v,axis,0)
        x[:]=b*(r+1)
        for i in range(1,r+1):
            x[i:]+=b[:-i]*(r+1-i)
            x[:-i]+=b[i:]*(r+1-i)
        v=a/((r+1)**2)
    return v
def sample(data,q):
    idx=q.astype(np.int32)
    t=q-idx
    out=np.zeros(len(idx),np.float32)
    for k in range(8):
        shift=np.array([k&1,(k>>1)&1,(k>>2)&1],np.int32)
        out+=data[tuple((idx+shift).T)]*np.prod(np.where(shift,t,1-t),1)
    return out
def bake(groups,layer=None):
    occ=np.zeros(SHAPE,np.float32)
    sources=[]
    for g in groups:
        flat=(np.asarray(g.verts,np.float32)-ORIGIN)/STEP
        inside=(flat>=1).all(1)&(flat<np.array(SHAPE)-6).all(1)
        if not inside.any():continue
        for key,faces in g.tri.items():
            if key in SKIP:continue
            cover(occ,flat[np.asarray(faces,np.int32).reshape(-1,3)])
        sources.append((g,flat,inside))
    small=spread(occ,2);large=spread(small,5)
    count=0
    for g,pts,inside in sources:
        for key,faces in g.tri.items():
            if key in SKIP or key.startswith('Board'):
                inside[faces]=False
        if not inside.any():continue
        # 小半径向表面外退开，大半径沿上半球取样，减轻平坦地面的自遮蔽。
        q=pts[inside];n=g.arrays()[0][inside,3:6]
        near=sample(small,q+n*.73+[0,.97,0])
        far=sample(large,q+n*1.27+[0,3.32,0])
        a=np.clip((near-.124)*1.173,0,1)*.403+np.clip((far-.037)*2.36,0,1)*.328
        falloff=np.minimum(q,np.asarray(SHAPE)-q).min(1)
        a=np.minimum(.483,a)*np.clip((falloff-4)/12,0,1)
        # 长路的相邻采样区有重叠，同一顶点只用遮蔽最强的一次，避免拼接带。
        if layer is not None:
            if g.name not in layer:layer[g.name]=(np.asarray(g.col,float),np.zeros(len(g.verts),'f4'))
            src,old=layer[g.name]
            old[inside]=np.maximum(old[inside],a);a=old[inside]
            c=np.asarray(g.col,float)
            c[inside]=src[inside]
        else:c=np.asarray(g.col,float)
        c[inside,:3]*=1-a[:,None]*[.986,1.0,.93]
        g.col=c.tolist()
        count+=len(q)
    print('环境遮蔽',count,'顶点')
