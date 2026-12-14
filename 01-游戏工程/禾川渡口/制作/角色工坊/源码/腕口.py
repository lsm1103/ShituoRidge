"""按试玩的动作逐帧检查手腕与手指的非相邻面，测量伸手时指尖、衣袖和道具的最小间距。"""
from 覆面 import *
from collections import defaultdict
def prepare(g):
    ids,w=zip(*g.weights)
    g.ids=np.array(ids);g.w=np.array(w,'f')
    g.rest=np.array(g.verts,'f');g.closed=g.keys.get('拢指提铃')
    g.active=np.ascontiguousarray(getattr(g,'skin_faces',np.concatenate(list(g.tri.values()))),'i').reshape(-1,3)
    return g
def posed(g,M,w):
    h=M
    if g.ids.max()>=26:
        r=10 if g.name[0]=='左' else 19
        h=np.concatenate([M[:26],np.repeat(M[None,r],g.ids.max()-25,0)],0)
    p=g.rest if g.closed is None else g.rest*(1-w[4])+g.closed*w[4]
    for key in ('扶担','握伞'):
        if key in g.keys:
            n=1 if key=='握伞' and '扶担' in g.keys else 0
            if n<len(w) and w[n]:p=g.rest*(1-w[n])+g.keys[key]*w[n]
    return np.ascontiguousarray(skin(g,p,h),'f')
def measure(lib,hand,pt,prop,t):
    tri=hand.tips
    data=np.ascontiguousarray(np.concatenate([pt,prop]),'f')
    indices=np.ascontiguousarray(t+len(pt),'i')
    return 1000*lib.gap(data.ctypes.data,tri.ctypes.data,len(tri),indices.ctypes.data,len(indices))
def walk(lib):
    lib.gap.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_int];lib.gap.restype=ct.c_float
    directory=TEST/'新版'
    run=defaultdict(list)
    for f in sorted(directory.glob('*.bin')):
        r,M,W=frames(f)
        run[r].append((f.stem,M,W))
    results=[];issues=0
    for role in sorted(run):
        for high in ([True,False] if role<2 else [False]):
            a=create(role,high) if role<2 else guest(role,'河工',True)
            hands=[prepare(g)for g in a.parts if hasattr(g,'skin_faces')]
            for g in hands:
                g.tips=np.ascontiguousarray(g.active[g.active.min(1)>g.structure[0][0][-1]],'i')
            patch=[prepare(g) for g in a.parts if '蓝补丁' in g.name and g.slot==1]
            for move,M,W in run[role]:
                for g in hands:
                    tri=g.active
                    out=np.zeros((4096,2),'i')
                    hits=[];gaps=[];side=g.name[0]
                    data=raw=None
                    if move=='撑篙':data=propfile(directory/'竹篙.prop')
                    if move=='核账':data=propfile(directory/'工钱册.prop')
                    if move=='举铃' and side=='右':
                        raw=np.fromfile(directory/'举铃.bin.cord','f').reshape(len(M),3,3,4)
                        data=propfile(directory/'棉绳.prop')
                    for i,(pose,w) in enumerate(zip(M,W)):
                        pts=posed(g,pose,w)
                        n=lib.folds(pts.ctypes.data,tri.ctypes.data,len(tri),out.ctypes.data,len(out))
                        if n:
                            marks=tri[out[:n]]
                            hits.append((i+1,n,int(marks.min()),int(marks.max())))
                        if patch and move=='蓝补丁' and side=='左' and 72<=i<=156 and i%4==0:
                            p=patch[0];gaps.append(measure(lib,g,pts,posed(p,pose,w),p.active))
                        if data and i%3==0:
                            p,t=data
                            if raw is not None:
                                if w[4]<.99:continue
                                gaps.append(min(measure(lib,g,pts,p@m[:,:3].T+m[:,3],t)for m in raw[i,:2]))
                            else:gaps.append(measure(lib,g,pts,p@pose[-1,:,:3].T+pose[-1,:,3],t))
                    details=[];issues+=len(hits)
                    if hits:details.append('首末 '+str(hits[0][0])+' 至 '+str(hits[-1][0])+'　峰值与位置 '+str(max(hits,key=lambda x:x[1])))
                    if gaps:details.append(f'最近点间隙 {min(gaps):.2f} 至 {max(gaps):.2f} 毫米')
                    row='　'.join([move,side+'手','制作' if high else '实机',str(len(M)),str(len(hits))]+details)
                    print(row,flush=True);results.append(row)
    (LAB/'校验/手腕动态.txt').write_text('动作　手别　网格　检查帧数　有自交的帧数　抽样参考\n逐帧复核从前臂至指尖的整片皮肤，不计饰带、指甲。间距按局部坐标测算，姿势保持期间抽测。\n'+'\n'.join(results)+'\n')
    if issues:raise SystemExit(1)
if __name__=='__main__':build(walk)
