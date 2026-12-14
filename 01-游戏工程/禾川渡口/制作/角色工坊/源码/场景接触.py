"""以 Unity 角色根坐标为准，检查真实场景中手、前臂、袖口与固定物的接触。"""
from 实测 import *
from 覆面 import build
from functools import lru_cache

@lru_cache(None)
def geometry(file):
    return load(ART/(file+'.bytes'))
def surface(fn,full=False):
    job=fn.stem
    m=np.fromfile(str(fn)+'.space','f').reshape(3,4)
    path=Path(str(fn)+'.route')
    if path.exists():m=np.fromfile(path,'f',12).reshape(3,4)
    boat=job.startswith(('船客','蓝补丁','挥手','撑篙'))
    target='Boat' if boat else 'Hechuan'
    world=geometry(target)
    holding=job.startswith(('挑担','撑伞'))
    if not full and holding:world=[g for g in world if '盖头·鱼摊油布'==g.name]
    out={}
    for g in world:
        p=g.p@m[:,:3].T+m[:,3]
        low,high=np.array([-1.19,-.11,-.88]),np.array([1.19,2.36,1.05])
        if job.startswith('过桥'):
            low-=(17,4,17);high+=(17,4,17)
            if '石拱桥' not in g.name:
                # 桥上的行走范围包括石面、两侧栏杆及邻近的油纸伞。
                mp=g.p
                if mp[:,0].max()<1.96 or mp[:,0].min()>17.31 or mp[:,2].max()<41.29 or mp[:,2].min()>44.66:continue
        if np.any(p.min(0)>high) or np.any(p.max(0)<low):continue
        allfaces=[]
        for label,tri in g.tri.items():
            if not len(tri):continue
            if not full and holding and label not in (('Beam','Cord') if '挑担' in job else ('Planks','Beam','Sack','Bark')):continue
            faces=p[tri]
            mask=((faces.max(1)>low)&(faces.min(1)<high)).all(1)
            if job.startswith('过桥'):
                fixed=g.p[tri]
                mask&=((fixed.max(1)>(1.95,3.8,41.37))&(fixed.min(1)<(17.33,8.877,44.67))).all(1)
            if not np.any(mask):continue
            f=tri[mask]
            if not full and holding:
                if '挑担' in job:f=f[p[f,1].min(1)>1.26] if label=='Beam' else f[p[f,1].max(1)>1.35]
                elif label=='Planks':f=f[p[f,1].max(1)>1.83]
            if not len(f):continue
            if full or boat or not holding:allfaces.append(f);continue
            tag={'Planks':'伞柄','Beam':'扁担' if '挑担' in job else '伞缘','Cord':'担绳','Bark':'伞骨','Sack':'伞面'}.get(label,label)
            ids,mesh=np.unique(f.ravel(),return_inverse=True)
            out[tag]=(p[ids],mesh.reshape(-1,3))
        if allfaces:
            ids,mesh=np.unique(np.concatenate(allfaces).ravel(),return_inverse=True)
            out[g.name]=(p[ids],mesh.reshape(-1,3))
    if not full and holding:
        assert ('扁担' if '挑担' in job else '伞柄') in out,job
    return out
def compare(lib,fn,a=None,inc=1,full=False,targets=None):
    who,mats,shape=frames(fn)
    if a is None:a=geometry('Travelers')[who]
    keyfile=fn.parent/(a.name+'.delta')
    keys=readkeys(keyfile) if keyfile.exists() else None
    env=surface(fn,full) if targets is None else targets
    groups,faces,_=classify(a)
    tags=groups[:11]
    faces=faces[:11];pts=[];pairs=[];n=len(a.p)
    for label,(v,idx) in env.items():
        pairs.extend((k,len(tags))for k in range(11))
        tags.append(label);faces.append(idx+n);pts.append(v);n+=len(v)
    if not pairs:return [fn.stem,0,0,'空']
    idx=np.ascontiguousarray(np.concatenate(faces),'i')
    off=np.cumsum([0]+[len(f)for f in faces],dtype='i')
    ip=np.asarray(pairs,'i')
    hands=[(k,tags.index(t))for t in ['扁担','伞柄'] if t in tags for k in ((1,2) if t=='扁担' else (1,))]
    gaps=[[]for _ in hands]
    samples=list(range(0,len(mats),inc))
    hits=np.zeros((len(samples),len(pairs)),dtype='i')
    route=Path(str(fn)+'.route')
    motion=None
    if route.exists():
        seq=np.fromfile(route,'f').reshape(-1,3,4)
        assert len(seq)==len(mats)
        world=np.repeat(np.eye(4,dtype='f')[None],len(mats),0);world[:,:3]=seq
        motion=world[0]@np.linalg.inv(world)
    for row,i in enumerate(samples):
        p=skin(a,deform(a,a.p,shape[i],keys),mats[i])
        if motion is not None:p=p@motion[i,:3,:3].T+motion[i,:3,3]
        pos=np.ascontiguousarray(np.concatenate([p]+pts),'f')
        lib.inspect(pos.ctypes.data,idx.ctypes.data,len(tags),off.ctypes.data,len(ip),ip.ctypes.data,hits[row].ctypes.data)
        if '位置' in sys.argv and inc>1 and row==0:
            local=world[0,:3] if motion is not None else np.fromfile(str(fn)+'.space','f').reshape(3,4)
            for k in np.flatnonzero(hits[row]):
                i0,i1=pairs[k]
                one,two=idx[off[i0]:off[i0+1]],idx[off[i1]:off[i1+1]]
                marks=np.zeros(len(one),'i')
                lib.contacts(pos.ctypes.data,one.ctypes.data,len(one),two.ctypes.data,len(two),marks.ctypes.data)
                ids=one[marks>0].ravel()
                worldpos=(pos[ids]-local[:,3])@np.linalg.inv(local[:,:3]).T
                print('位置',fn.stem,tags[i0],tags[i1],worldpos.min(0).round(3),worldpos.max(0).round(3),end=' ')
                print('角色本地',pos[ids].min(0).round(3),pos[ids].max(0).round(3),flush=True)
        for k,(left,right) in enumerate(hands):
            lo=idx[off[left]:off[left+1]];hi=idx[off[right]:off[right+1]]
            gaps[k].append(1000*lib.gap(pos.ctypes.data,lo.ctypes.data,len(lo),hi.ctypes.data,len(hi)))
    detail=[]
    for k,(s,t) in enumerate(pairs):
        where=np.flatnonzero(hits[:,k])
        if len(where):detail.append(f'{tags[s]}×{tags[t]} {len(where)} 帧，峰值 {hits[:,k].max()} 于 {samples[hits[:,k].argmax()]}')
    for (s,t),gap in zip(hands,gaps):detail.append(f'{tags[s]}距{tags[t]} {min(gap):.2f} 至 {max(gap):.2f} 毫米')
    return [fn.stem,a.name,len(samples),int((hits.sum(1)>0).sum()),*detail]
def setup(lib):
    lib.contacts.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p];lib.contacts.restype=None
    lib.inspect.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_void_p];lib.inspect.restype=None
    lib.gap.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_int];lib.gap.restype=ct.c_float
def run(lib,root,inc=1,full=False):
    setup(lib)
    results=[]
    for path in sorted(root.glob('*.bin')):
        if not Path(str(path)+'.space').exists():continue
        if not full and not path.stem.startswith(('撑伞','挑担')):continue
        if '过桥' in sys.argv and not path.stem.startswith('过桥'):continue
        if '船客' in sys.argv and not path.stem.startswith('船客'):continue
        row=compare(lib,path,inc=inc,full=full);results.append(row)
        print('　'.join(map(str,row)),flush=True)
    if full and inc==1 and '过桥' not in sys.argv and '船客' not in sys.argv:
        assert len(results)>=32
        out=Path(__file__).resolve().parents[1]/'校验/场景与站位.txt'
        out.write_text('按游戏中的站位和朝向，比较人物与近旁的渡船、桥面、摊位和街景。含鞋底与地面，移动镜头与角色之间另计。缺耳由玩家自由操作，不在本表中。\n动作　角色　检查帧数　相交帧数　分组\n'+'\n'.join('　'.join(map(str,x)) for x in results)+'\n')
        if any(row[3] for row in results):raise SystemExit(1)
    if not full and inc==1:
        assert len(results)==4
        (root/'挑担与撑伞.txt').write_text('采自试玩站位，使用场景里的扁担、担绳、伞面、伞骨、伞缘与伞柄网格。手到握杆的距离在本地坐标中测量。\n动作　角色　帧数　检出相交的帧数　明细\n'+'\n'.join('　'.join(map(str,row))for row in results)+'\n')
        if any(row[3] for row in results):raise SystemExit(1)
if __name__=='__main__':build(lambda lib:run(lib,TEST/'新版',int(sys.argv[1]) if len(sys.argv)>1 else 1,'全部' in sys.argv))
