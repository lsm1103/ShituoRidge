"""加载正式角色数据以及 Unity 实际输出的蒙皮矩阵，逐帧检查非相邻部位。"""
from pathlib import Path
from types import SimpleNamespace
import ctypes as ct, io, numpy as np, struct, sys, zlib, subprocess,tempfile
HERE=Path(__file__).resolve().parent
BASE=HERE.parents[2]
TEST=BASE/'实机记录/角色复核'
ART=BASE/'Hechuan/Assets/Resources/Scape'
def load(path):
    f=io.BytesIO(zlib.decompress(path.read_bytes(),-15))
    def num():return struct.unpack('<i',f.read(4))[0]
    def word():return f.read(num()).decode()
    def read(n,typ='f'):return np.frombuffer(f.read(np.dtype(typ).itemsize*n),typ)
    assert f.read(4)==b'HC07'
    actors=[]
    for k in range(num()):
        name=word();skin=num();n=num()
        v=read(8*n).reshape(n,8);c=read(4*n,'u1').reshape(n,4)
        ids=read(4*n,'u1').reshape(n,4) if skin else None
        w=read(4*n).reshape(n,4) if skin else None
        tri={}
        for _ in range(num()):
            key=word()
            tri[key]=read(num(),'i').reshape(-1,3)
        actors.append(SimpleNamespace(name=name,v=v,p=v[:,:3],ids=ids,w=w,col=c,tri=tri))
    return actors
def frames(path):
    with path.open('rb') as fp:
        role,n,b,k=struct.unpack('<4i',fp.read(16));x=np.fromfile(fp,'f').reshape(n,-1)
        return role,x[:,:12*(b+1)].reshape(n,b+1,3,4),x[:,12*(b+1):]
def classify(a):
    bones=a.ids[np.arange(len(a.p)),a.w.argmax(1)]
    groups=['衣身','左手','右手','左小臂','右小臂','左袖','右袖','左腿','右腿','头颈','背负']
    cls=np.array([0,0,0,0,9,9,9,5,5,3,1,7,7,7,7,7,6,6,4,2,8,8,8,8,8,2])[bones]
    x,y,z=a.p.T
    cls[(cls==0)&(z<-.145)&(y>.84)]=10
    tri=np.concatenate(list(a.tri.values()))
    tags=np.sort(cls[tri],axis=1)[:,1]
    # 手指和袖身相互独立，肩缝、肘、胯等真实接缝不做手部相交统计。
    faces=[tri[tags==i] for i in range(len(groups))]
    pairs=[(1,2),(1,4),(2,3),(3,4),(3,6),(4,5),(7,8)]
    for i in (1,2):
        pairs.extend((i,k) for k in (0,5,6,7,8,9,10))
    for i in (3,4):pairs.extend((i,k) for k in (0,7,8,9,10))
    pairs.remove((7,8))
    # 跨两腿的环形下摆、腰臀相接的裤裆不应按两件分离的物体测试。
    # 仅比较裤裆以下分离的裤腿与鞋。手对腿仍算整个腿部。
    groups+=['左裤腿','右裤腿']
    for t in (7,8):
        fi=faces[t]
        faces.append(fi[a.p[fi,1].max(axis=1)<.609])
    pairs.append((11,12))
    return groups,faces,pairs
def skin(a,p,m):
    out=np.zeros_like(p)
    for k in range(4):
        t=m[a.ids[:,k]]
        out+=(np.einsum('ijk,ik->ij',t[:,:,:3],p)+t[:,:,3])*a.w[:,k,None]
    return out
def readkeys(path):
    keys=[]
    with path.open('rb') as h:
        def n():return struct.unpack('<i',h.read(4))[0]
        for k in range(n()):
            delta=np.fromfile(h,np.dtype([('idx','i'),('dv','3f')]),n())
            keys.append((delta['idx'],delta['dv']))
    return keys
def deform(a,p,w,keys=None):
    if keys:
        assert len(w)==len(keys)
        moved=p.copy()
        for amt,(ids,delta) in zip(w,keys):
            if amt!=0:moved[ids]+=amt*delta
        return moved
    if a.name!='缺耳':return p
    x,y,z=p.T
    f=np.clip((z+.122)/(-.29+.122),0,1)*((y>=.84)&(y<=1.51))
    f=f*f*(3-2*f)
    d=np.array([.014+.039*(1.46-y),.024*x,np.zeros_like(x)]).T*(w[1]-w[2])
    return p+f[:,None]*(d+np.array([np.zeros_like(x),-.026-.027*(1.43-y),np.full_like(x,-.013)]).T*w[3])
def propfile(f):
    with f.open('rb') as h:
        v=[];tri=[];start=0
        for i in range(struct.unpack('<I',h.read(4))[0]):
            count,length=struct.unpack('<II',h.read(8))
            v.append(np.fromfile(h,'f',count*3).reshape(-1,3))
            tri.append(np.fromfile(h,'i',length).reshape(-1,3)+start)
            start+=count
    return np.concatenate(v),np.concatenate(tri)

def check(src,dense=False):
    src=TEST/src
    actors=load((src if (src/'Travelers.bytes').exists() else ART)/'Travelers.bytes')
    result=[]
    with tempfile.TemporaryDirectory() as d:
        lib=Path(d)/'intersect.dylib'
        subprocess.run(['c++','-std=c++17','-O3','-dynamiclib',str(HERE/'相交.cpp'),'-o',str(lib)],check=True)
        inspect=ct.CDLL(str(lib)).inspect
        inspect.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_void_p];inspect.restype=None
        files=sorted(src.glob('*.dense' if dense else '*.bin'))
        assert len(files)>=(2 if dense else 14)
        for fn in files:
            role,mats,shape=frames(fn)
            a=actors[role];groups,faces,pairs=classify(a)
            keyfile=src/(a.name+'.delta')
            keys=readkeys(keyfile) if keyfile.exists() else None
            prop={'撑篙':'竹篙','核账':'工钱册','举铃':'铜铃','步行与起跳':'铜铃'}.get(fn.stem)
            special=prop and (src/(prop+'.prop')).is_file()
            props=[]
            if special:
                offset=len(a.p)
                def part(tag,file,matrix):
                    nonlocal offset
                    xyz,idxprop=propfile(src/(file+'.prop'))
                    pairs.extend((k,len(groups)) for k in range(11));groups.append(tag)
                    faces.append(idxprop+offset);offset+=len(xyz)
                    props.append((xyz,matrix))
                part(prop,prop,mats[:,-1])
                hanging=Path(str(fn)+'.cord')
                if prop=='铜铃' and hanging.is_file():
                    raw=np.fromfile(hanging,'f').reshape(len(mats),3,3,4)
                    for k,key in enumerate(('提绳甲','提绳乙','铃舌')):
                        part(key,'铃舌' if k==2 else '棉绳',raw[:,k])
                    pairs.append((groups.index('铜铃'),groups.index('铃舌')))
            idx=np.ascontiguousarray(np.concatenate(faces),'i')
            off=np.cumsum([0]+[len(f) for f in faces],dtype='i')
            ip=np.asarray(pairs,'i')
            hits=np.zeros((len(mats),len(pairs)),dtype='i')
            for i,m in enumerate(mats):
                if len(m)!=27:raise ValueError("采样骨架不匹配")
                pos=np.ascontiguousarray(skin(a,deform(a,a.p,shape[i],keys),m),'f')  # 游戏根节点局部空间
                if props:pos=np.concatenate([pos]+[xyz@mat[i,:,:3].T+mat[i,:,3] for xyz,mat in props])
                inspect(pos.ctypes.data,idx.ctypes.data,len(groups),off.ctypes.data,len(ip),ip.ctypes.data,hits[i].ctypes.data)
            row=[fn.stem,a.name,str(len(mats)),str((hits.sum(1)>0).sum())]
            for k,(s,t) in enumerate(pairs):
                where=np.flatnonzero(hits[:,k])
                if len(where):row.append(f'{groups[s]}×{groups[t]} {len(where)}帧[{where.min()}~{where.max()}] 峰{hits[:,k].max()}@{hits[:,k].argmax()}')
            np.savetxt(src/(fn.stem+('·加密' if dense else '')+'.tsv'),hits,fmt='%d',delimiter='\t',header='\t'.join(groups[i]+'×'+groups[j] for i,j in pairs),comments='')
            line='　'.join(row);result.append(line);print(line,flush=True)
    suffix='加密采样.txt' if dense else '穿插.txt'
    (src/suffix).write_text(('每秒 120 次，检查举铃与扯袖过渡。\n' if dense else '')+'动作　角色　采样数　有交叉的帧数　分组明细（从零计帧，峰值为相交三角对数）\n'+'\n'.join(result)+'\n')
    return sum(int(row.split('　')[3]) for row in result)
if __name__=='__main__':
    found=check(sys.argv[1],'加密' in sys.argv)
    if found and '严格' in sys.argv:raise SystemExit(1)
