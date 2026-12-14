"""核验游戏里所有人物的裤面，另量八名船客的手掌到膝盖。分离缝线与绷带，仅看连成一片的主布。"""
from 场景接触 import *
from 作坊 import Actor, LAB
from types import SimpleNamespace
from 下装 import legs
@lru_cache(None)
def fabric(crowd=True):
    a=Actor(15,False);a.iscrowd=crowd
    legs(a)
    parts=[g for g in a.parts if hasattr(g,'pants_faces')]
    coords=np.concatenate([g.verts for g in parts]).astype('f')
    faces=np.concatenate([g.pants_faces+sum(len(q.verts) for q in parts[:j])for j,g in enumerate(parts)])
    # 前后缝的两端使用不同纹理坐标。同位点合并，防止把接缝算作两层衣料。
    ids,idx=np.unique(np.round(coords[faces].reshape(-1,3),6),axis=0,return_inverse=True)
    tri=idx.reshape(-1,3)
    keep=((tri[:,0]!=tri[:,1])&(tri[:,0]!=tri[:,2])&(tri[:,1]!=tri[:,2]))
    return np.ascontiguousarray(tri[keep],'i'),ids
def match(mesh,xyz):
    d={tuple(p):i for i,p in enumerate(np.round(mesh.p,6))}
    return np.array([d[tuple(q)] for q in xyz])
def run(lib):
    setup(lib)
    out=[];error=0;lookup={}
    for fn in sorted((TEST/'新版').glob('*.bin')):
        seat=fn.stem.startswith('船客')
        who,mats,shapes=frames(fn);a=geometry('Travelers')[who]
        groups,faces,pairs=classify(a)
        gaps=[[],[]];found=[];hits=np.zeros((8192,2),'i')
        tri,xyz=fabric(who>=2)
        if who not in lookup:
            ids=match(a,xyz)
            mask=np.isin(ids,np.unique(np.concatenate(list(a.tri.values()))));assert mask.all()
            lookup[who]=SimpleNamespace(p=a.p[ids],w=a.w[ids],ids=a.ids[ids])
        clothpiece=lookup[who]
        fast='抽看' in sys.argv
        for k,m in enumerate(mats[::24] if fast else mats):
            cloth=np.ascontiguousarray(skin(clothpiece,clothpiece.p,m),'f')
            n=lib.folds(cloth.ctypes.data,tri.ctypes.data,len(tri),hits.ctypes.data,len(hits))
            if n:
                if not found:
                    bad=xyz[tri[hits[:n]]]
                    print(fn.stem,k,n,bad.min((0,1,2)).round(3),bad.max((0,1,2)).round(3),bad[:1].round(3) if fast else '',flush=True)
                found.append(n)
            if not seat or not fast and k%8:continue
            p=np.ascontiguousarray(skin(a,a.p,m),'f')
            for i in range(2):
                palm=np.ascontiguousarray(faces[1+i],'i')
                thigh=np.ascontiguousarray(faces[7+i],'i')
                gaps[i].append(1000*lib.gap(p.ctypes.data,palm.ctypes.data,len(palm),thigh.ctypes.data,len(thigh)))
        labels=[f'{side}手 {min(g):.2f} 至 {max(g):.2f}' for side,g in zip('左右',gaps)] if seat else []
        if seat and int(fn.stem[2:])%3==2:labels[1]='右手抬起'
        result='　'.join([fn.stem,a.name,str(len(mats)),str(len(found))]+labels)
        error+=len(found)
        print(result,flush=True);out.append(result)
    if not fast:
        (LAB/'校验/落座与屈膝.txt').write_text('逐帧检查游戏动作的主裤面自身交叉，不计缝线和绑腿。坐姿时手与同侧裤腿的最小距离每 8 帧取一次，以人物局部毫米计。手与腿的碰撞另见各组动作。\n动作　角色　帧数　主裤面交叉的帧数　间隙\n'+'\n'.join(out)+'\n')
    if error:raise SystemExit(1)
if __name__=='__main__':build(run)
