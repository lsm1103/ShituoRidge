"""按实机场景的三角面预检，列出避开摊棚、栏杆等固定物的邻近落脚点。"""
from 场景接触 import *
origin=TEST/'新版'
def space(name):
    return np.linalg.inv(np.vstack((np.fromfile(origin/(name+'.bin.space'),'f').reshape(3,4),[0,0,0,1])))
def body(name):
    fn=origin/(name+'.bin')
    role,mats,shapes=frames(fn)
    a=geometry('Travelers')[role]
    keys=readkeys(origin/(a.name+'.delta'))if (origin/(a.name+'.delta')).exists() else None
    tr=np.ascontiguousarray(np.concatenate(list(a.tri.values())),'i')
    T=space(name)
    points=np.asarray([skin(a,deform(a,a.p,w,keys),m)@T[:3,:3].T for m,w in zip(mats,shapes)],'f')
    return T[:3,3],points,tr
def world(p,file='Hechuan',radius=2.6):
    low=p-(radius,.41,radius);high=p+(radius,2.29,radius)
    objs=[]
    for g in geometry(file):
        if np.any(g.p.min(0)>high) or np.any(g.p.max(0)<low):continue
        tri=g.p[np.concatenate(list(g.tri.values()))]
        visible=((tri.max(1)>low)&(tri.min(1)<high)).all(1)
        objs.append(tri[visible])
    return np.ascontiguousarray(np.concatenate(objs),'f')
def height(tri,at,base):
    # 只向下寻找落脚处上下约十厘米以内的实体，不能把附近桌面误认为地面。
    good=(tri[:,:,1].min(1)<base+.094)&(tri[:,:,1].max(1)>base-.12)
    p=tri[good]
    result=np.full(len(at),-20.,'f')
    for a,b,c in p:
        k=np.cross(b-a,c-a)
        if abs(k[1])<.0001:continue
        bb=b-a;cc=c-a
        du=at[:,0]-a[0];dv=at[:,2]-a[2]
        u=(dv*cc[0]-du*cc[2])/k[1];v=(du*bb[2]-dv*bb[0])/k[1]
        h=u*bb[1]+v*cc[1]+a[1]
        take=(u>=0)&(v>=0)&(u+v<=1)&(h<base+.094)&(h>result)
        result[take]=h[take]
    return result
def probe(lib,name):
    ref,poses,tr=body(name)
    env=world(ref)
    others=[space(p.name.split('.')[0])[:3,3] for p in origin.glob('*.bin.space') if p.name.split('.')[0]!=name and not p.name.startswith(('船客','挥手','蓝补丁','过桥','撑篙'))]
    grid=np.arange(-1.38,1.397,.092)
    candidate=np.array([ref+(x,.034,z) for x in grid for z in grid if x*x+z*z<1.39**2],'f')
    avail=np.ones(len(candidate),'i')
    for p in others:avail[np.linalg.norm(candidate-p,axis=1)<.821]=0
    candidate=np.ascontiguousarray(candidate[avail>0])
    # 先剔除悬空、阶沿及脚下高度变化太大的位置。
    bottom=[]
    for side in [-1,1]:
        T=space(name)
        for x,z in [(0,.036),(.034,.145),(-.034,.116),(0,-.049)]:
            pt=candidate+T[:3,:3]@np.array([x+side*.135,0,z])
            bottom.append(height(env,pt,ref[1]))
    floor=np.array(bottom)
    avail=np.array((floor.min(0)>ref[1]-.092)&(np.ptp(floor,axis=0)<.051),'i')
    candidate[:,1]=floor.max(0)+.0129
    lib.candidates.argtypes=[ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p];lib.candidates.restype=None
    # 按距原位的距离分段找空处，有三个选择即可。先用稀疏表面排除明显侵入的点。
    possible=candidate[avail>0]
    possible=possible[np.argsort(np.linalg.norm(possible-ref,axis=1))]
    partial=np.ascontiguousarray(tr[::16])
    picks=[]
    for j in range(0,len(possible),24):
        subset=np.ascontiguousarray(possible[j:j+24])
        ok=np.ones(len(subset),'i')
        for i in [-1,18,len(poses)//2,len(poses)-1,0,36,72]:
            p=poses[max(0,min(i,len(poses)-1))]
            shape=tr if i>=0 else partial
            lib.candidates(env.ctypes.data,len(env),p.ctypes.data,shape.ctypes.data,len(shape),subset.ctypes.data,len(subset),ok.ctypes.data)
            if not ok.sum():break
        picks.extend(subset[ok>0].tolist())
        if len(picks)>5:break
    good=np.asarray(picks,'f').reshape(-1,3)
    score=np.linalg.norm(good-ref,axis=1)+np.abs(good[:,1]-ref[1]-.03)*3
    print(name,'原站位',ref.round(3),len(good),'处可选',flush=True)
    kept=[]
    for x in good[np.argsort(score)]:
        if any(np.linalg.norm(k-x)<.271 for k in kept):continue
        kept.append(x)
        print(' ',x.round(4),'盐行',((x[[0,2]]-[-4.85,1.75])@np.array([[.886995,-.461779],[.461779,.886995]])).round(4),flush=True)
        if len(kept)>=3:break
def inspect_all(lib):
    for name in (sys.argv[1:] or ['交谈丙','交谈甲','摆摊丙','摆摊甲','摆摊乙','街客3','街客5','街客6','街客7']):
        probe(lib,name)
if __name__=='__main__':build(inspect_all)
