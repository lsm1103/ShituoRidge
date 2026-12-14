"""铜门至盐栈的近景石隙。沿原有实心岩块劈开层理，保持岩样的贴图和灯位。"""
import numpy as np
from 层峦 import band,grain


def _area(v,boxes):
    """内区保持完整深度，向外一圈平滑接回母岩。六个面在空间中同时限制。"""
    x,y,z=v.T
    weight=np.zeros(len(x))
    for a,b,c,rx,ry,rz in boxes:
        d=np.maximum(np.maximum(abs(x-a)/rx,abs(y-b)/ry),abs(z-c)/rz)
        weight=np.maximum(weight,1-band(d,.57,1))
    return weight


def _divide(p,uv,col,t,boxes,step,limit):
    """按米制边长二分，同一条边两侧同时补点，保留原先断开的纹理接缝。"""
    old=len(p)
    for _ in range(6):
        edges=np.stack([t,np.roll(t,-1,axis=1)],axis=2).reshape(-1,2)
        ends,ids=np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True)
        a,b=ends.T
        dist=np.linalg.norm(p[a]-p[b],axis=1)
        w=_area(p,boxes)
        active=np.maximum(w[a],w[b])
        active=np.maximum(active,_area((p[a]+p[b])*.5,boxes))
        split=(active>.002)&(dist>step*(1.77-.77*active))
        if not split.any() or len(p)-old+int(split.sum())>limit:break
        mid=np.full(len(a),-1,dtype='i4')
        mid[split]=np.arange(len(p),len(p)+split.sum())
        m=mid[ids.ravel()].reshape(-1,3)
        a,b=a[split],b[split]
        p,uv,col=[np.concatenate([x,(x[a]+x[b])*.5]) for x in (p,uv,col)]
        n=(m>=0).sum(axis=1)
        result=[t[n==0]]
        for k in (1,2,3):
            sel=n==k
            if not sel.any():continue
            # 旋转索引使第一条分割边在前，两条分割边时未分割的边在末尾。
            order=m[sel]
            lead=order.argmax(1) if k==1 else (order.argmin(1)+1)%3
            take=(lead[:,None]+np.arange(3))%3
            x,y,z=np.take_along_axis(t[sel],take,axis=1).T
            u,v,w=np.take_along_axis(order,take,axis=1).T
            if k==1:
                rows=[(x,u,z),(u,y,z)]
            elif k==2:
                shorter=np.linalg.norm(p[x]-p[v],axis=1)<np.linalg.norm(p[z]-p[u],axis=1)
                i,j=np.where(shorter,x,u),np.where(shorter,v,z)
                rows=[(u,y,v),(x,u,j),(i,v,z)]
            else:
                rows=[(x,u,w),(u,y,v),(w,v,z),(u,v,w)]
            result.extend(np.column_stack(row) for row in rows)
        t=np.concatenate(result)
    return p,uv,col,t


def _joint(g,mat,boxes,step,limit,A):
    indices=np.asarray(g.tri.get(mat,()),dtype='i4').reshape(-1,3)
    if not len(indices):return
    keys,local=np.unique(indices.ravel(),return_inverse=True)
    t=local.reshape(-1,3)
    p,uv,col=[np.asarray(q,dtype='f8')[keys] for q in (g.verts,g.uv,g.col)]
    p,uv,col,t=_divide(p,uv,col,t,boxes,step,limit)
    weight=_area(p,boxes)
    take=np.flatnonzero(weight>0)
    if not len(take):return
    x,y,z=p[take].T
    # 两族不平行的断层。一组随沉积层偏斜，另一组在流水方向倾斜后逐渐消失。
    u=.819*z-.432*x+.109*y
    h=y+.185*z-.117*x
    broad=grain(u*.934,h*.753,119)
    slab=grain(u*1.53+broad*.364,h*3.287+.253*broad,217)
    vein=grain(u*4.77+.511*slab,h*.96,191)
    chip=grain(u*6.263,h*8.97+.291*vein,373)
    bed=(1-abs(.71*slab+.29*broad))**6
    crack=(1-abs(.829*vein+.171*chip))**7
    f=weight[take]
    curve=np.asarray(A.points)
    cx,w=[np.interp(z,curve[:,2],curve[:,k]) for k in (0,3)]
    side=np.sign(x-cx)
    scale={'Cavern':1.19,'Rift':.647,'Lichen':.417}.get(mat,.857)
    # 右侧岩背后退一掌，留足望向钟架的空间。其余岩面仅在原有厚度内起伏。
    recess=.186*band(x,26,27.45)*band(z,113.7,116)
    erosion=.142*broad+.09*slab+.057*vein+.034*chip+.092*bed+.047*crack-.062
    dx=recess+scale*erosion
    dy=.037*slab-.037*bed+.016*chip+.033*broad
    dz=.073*vein+.031*chip-.047*slab
    # 被挖开的路边不允许向内越过原来的净空界线。
    beyond=abs(x-cx)-w-.143
    dx=np.maximum(dx,-np.maximum(0,beyond))
    p[take]+=f[:,None]*np.column_stack((side*dx,dy,dz))
    tint=1+f*(.046*chip+.067*slab-.203*bed-.124*crack)
    col[take,:3]*=tint[:,None]
    # 原扫描件的重复边顶点只共享平滑法线，仍然分开取 UV。
    a,b,c=p[t].transpose(1,0,2)
    face=np.cross(b-a,c-a)
    normal=np.zeros_like(p)
    for k in range(3):np.add.at(normal,t[:,k],face)
    _,at=np.unique(np.round(p[take],5),axis=0,return_inverse=True)
    at=at.ravel()
    avg=np.zeros((at.max()+1,3))
    np.add.at(avg,at,normal[take])
    avg/=np.maximum(1.e-12,np.linalg.norm(avg,axis=1)[:,None])
    normal[take]=avg[at]
    normal/=np.maximum(1.e-12,np.linalg.norm(normal,axis=1)[:,None])
    extra=np.arange(len(g.verts),len(g.verts)+len(p)-len(keys))
    ids=np.concatenate((keys,extra))
    for dst,src in ((g.verts,p),(g.uv,uv),(g.col,col),(g.norm,normal)):
        dst.extend(src[len(keys):].tolist())
    for i in take[take<len(keys)]:
        key=keys[i]
        g.verts[key]=p[i].tolist()
        g.col[key]=col[i].tolist()
        g.norm[key]=normal[i].tolist()
    g.tri[mat]=ids[t].ravel().tolist()


def _calcite(g):
    """只磨蚀独立的短钟乳柱。拱腹、泉眼与钟厅保留原状。"""
    tri=np.asarray(g.tri['Cavern']).reshape(-1,3)
    p=np.asarray(g.verts,dtype='f8')
    # 生成器依次写入每个石笋的截面，三个索引均越过上一件就是新石笋。
    cuts=np.flatnonzero(tri.min(1)[1:]>np.maximum.accumulate(tri.max(1))[:-1])+1
    for t in np.split(tri,cuts):
        lo=int(t.min());hi=int(t.max())+1
        n=(hi-lo)//7
        if n not in (7,9,10) or hi-lo!=n*7:continue
        rings=p[lo:hi].reshape(7,n,3)
        anchor=rings[0,:-1].mean(0)
        if not (95<anchor[2]<127.41 and 18<anchor[0]<35.97 and anchor[1]<22.7):continue
        h=anchor[1]-rings[-1,:-1,1].mean()
        if h<=.12:continue
        phase=anchor[0]*3.27+anchor[2]*4.592+h*3.114
        # 长短错落，只有最细的两截向轴心收拢。钝口避免整齐的锥体轮廓。
        shrink=.168+.18*(1+np.sin(phase))
        if np.linalg.norm(anchor[[0,2]]-[27.6,99.8])<.82:shrink=.61
        theta=np.linspace(0,2*np.pi,n)
        for j,ring in enumerate(rings[1:],1):
            center=ring[:-1].mean(0)
            s=j/6
            rag=.146*np.sin(phase+j*1.91+theta*3)+.12*np.sin(phase-4.17*s+theta*2)
            width=1+rag+s**4*2.97
            for k in (0,2):
                ring[:,k]=center[k]+(ring[:,k]-center[k])*width+s*h*.083*np.cos(phase+1.3*k)
            ring[:,1]+=(anchor[1]-ring[:,1])*shrink+h*.083*s*rag
            ring[-1]=ring[0]
        g.verts[lo:hi]=rings.reshape(-1,3).tolist()
        for i in range(lo,hi):
            r,b,c,a=g.col[i]
            f=.798+.113*np.cos(phase+i*.926)
            g.col[i]=(r*f,b*f,c*f,a)


def _ledges(g,M,mat,embed,rows):
    """沿现有表面找岩层断口，附生的小石片中心直接嵌在三角面内。"""
    tri=np.asarray(g.tri[mat]).reshape(-1,3)
    points=np.asarray(g.verts)[tri].mean(1)
    for i,(q,s,a,dip) in enumerate(rows):
        k=np.argmin(((points-q)**2).sum(1))
        if np.linalg.norm(points[k]-q)>.43:continue
        p=points[k]+np.asarray(embed)*s[2]
        M.scan(g,p,s,'m'+str((3*i+2)%7)+'1',a,
               ('808578','6e7962','7e8276','696f64')[i%4],dip)


def build(C,M,A):
    groups={g.name:g for g in C.allparts}
    side=groups['崖门·盐道两侧']
    arch=groups['听泉·悬石']
    rock=groups['听泉·断层与石阶']
    _calcite(arch)
    _joint(side,'Cavern',[(26.22,16.5,99.74,2.21,2.96,3.31),
                          (32.8,15.3,107.71,1.56,2.43,3.54)],.139,12800,A)
    _joint(side,'Scarp',[(27.93,11.74,118.2,1.55,2.38,2.63)],.095,14200,A)
    _joint(side,'Scarp',[(27.02,14.36,99.58,1.44,1.37,2.33)],.134,3150,A)
    _joint(side,'Lichen',[(26.82,13.79,95.44,1.04,.96,1.64),
                          (31.1,14.,95.5,1.12,.84,1.42)],.094,1870,A)
    _joint(arch,'Scarp',[(21.29,12.9,124.98,1.42,2.15,2.69)],.107,6500,A)
    _joint(rock,'Rift',[(22.64,12.55,124.43,1.71,3.34,2.62)],.113,9800,A)
    _ledges(side,M,'Cavern',(-.37,0,.44),[
        ((26.22,16.61,99.55),(.531,.231,.273),-.46,.38),
        ((26.48,16.84,99.79),(.361,.194,.213),-.48,.33),
        ((26.62,15.73,99.93),(.447,.173,.282),-.65,.29),
        ((26.15,15.29,99.33),(.622,.251,.325),-.61,.37)])
    _ledges(side,M,'Scarp',(.54,0,.45),[
        ((28.01,12.47,118.57),(.438,.132,.187),1.43,-.33),
        ((28.04,12.33,118.33),(.326,.101,.163),1.38,-.26),
        ((28.13,11.94,118.06),(.499,.206,.182),1.35,-.37),
        ((28.01,11.45,117.94),(.273,.087,.11),1.09,-.41),
        ((28.12,11.22,117.86),(.374,.127,.13),1.24,-.29)])
    _ledges(rock,M,'Rift',(-.432,0,.408),[
        ((22.7,13.8,123.28),(.496,.271,.376),.745,.274),
        ((23.2,12.3,124.1),(.352,.193,.288),1.01,.38),
        ((23.1,12.11,123.99),(.457,.168,.189),1.14,.369)])
