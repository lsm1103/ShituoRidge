"""检查 Blender 高精度网格。按实际手、臂、衣装和道具逐件排查，接缝除外。"""
from 作坊 import *
from 角色库 import create
from 实测 import skin,frames,TEST,HERE
import ctypes as ct,subprocess,tempfile
from types import SimpleNamespace
def groups(a,slot):
    vert=[];ids=[];weights=[];tri=[];name=[];classes=[];n=0;keys=defaultdict(list)
    for g in a.parts:
        if g.slot not in (0,slot):continue
        tag=g.name
        j=g.bone
        ss,ww=zip(*g.weights)
        ids.extend(ss);weights.extend(ww);vert.extend(g.verts)
        for k,b in g.keys.items():keys[k].append((n,n+len(g.verts),b))
        raw=np.concatenate(list(g.tri.values())).reshape(-1,3)
        def insert(tag,region,indices):
            if not len(indices):return
            name.append(tag);classes.append(region);tri.append(indices+n)
        if '前臂与手' in tag:
            side=tag[0]
            bj=9 if side=='左' else 18
            belong=np.array(ss)[np.arange(len(ww)),np.argmax(ww,axis=1)]
            fore=(belong[raw]==bj).sum(1)>=2
            insert(side+'小臂',side+'臂',raw[fore]);insert(side+'手',side+'手',raw[~fore])
        else:
            insert(tag,('左袖' if j in (8,9) else '右袖' if j in (17,18) else '头' if j in (4,5) else '身'),raw)
        n+=len(g.verts)
    ip=[]
    for i,q in enumerate(classes):
        for t,r in enumerate(classes):
            if q not in ('左臂','右臂','左手','右手') or i==t:continue
            if r in ('左臂','右臂','左手','右手') and (r[0]==q[0] or i>t):continue
            if q[1]=='臂' and r==q[0]+'袖':continue
            ip.append((i,t))
    def compare(tags,others):
        for i,left in enumerate(name):
            if left.startswith(tags):
                for j,right in enumerate(name):
                    if right.startswith(others) and j!=i:ip.append((i,j))
    if a.idx==13:
        compare(('象鼻','象首'),('清水碗','左 · 通袖','右 · 通袖','象牙珠','披帛'))
        compare('象鼻',('左耳','右耳','鎏金腰扣','左象牙','右象牙'))
        compare(('左象牙','右象牙'),('清水碗','左 · 通袖','右 · 通袖','披帛'))
        compare('清水碗',('象牙珠','披帛','左 · 通袖','右 · 通袖'))
    if a.idx in (12,14):
        compare('酒盏',('狮面','鬃 ·','鹰首','钩喙','冠羽','左 · 通袖','右 · 通袖','礼服','鎏金腰扣'))
    if a.idx in (9,17):compare(('托盘','破碗'),('兽面','左 · 收口袖','右 · 收口袖','围裙'))
    return SimpleNamespace(v=np.array(vert,'f'),ids=np.array(ids),w=np.array(weights,'f'),name=name,group=classes,key=keys,idx=np.ascontiguousarray(np.concatenate(tri),'i'),off=np.cumsum([0]+[len(f) for f in tri],dtype='i'),ip=np.array(ip,dtype='i'))
def calc(a,slot,inspect,quiet=False):
    g=groups(a,slot);m=np.repeat(np.eye(4)[None,:,:],26+len(a.extra),0)
    poses=[]
    if a.idx in (0,1):
        for title,fr in (('举铃',[0,14,22,35,51,61]),('步行与起跳',[13,89,132,155,175])) if a.idx==0 else (('蓝补丁',[0,48,65,88,140,194]),('挥手',[30,68,91])):
            _,M,w=frames(TEST/'新版'/(title+'.bin'))
            if '--逐帧' in sys.argv:fr=range(len(M))
            for index in fr:
                mat=m.copy();mat[:26,:3]=M[index,:26]
                poses.append((title+str(index),mat,w[index]))
    else:
        for b,mat in a.pose.items():m[b]=mat
        for time in (np.linspace(0,1,97) if '--逐帧' in sys.argv else (0,.25,.75)):
            mat=m.copy()
            t=sin(time*tau)
            for j in (2,3,4,5,6,7,8,9,10,16,17,18,19,25):
                mat[j,1,3]+=t*.0048*(.39 if j==2 else 1)
            yaw=radians(3.6 if a.idx==2 else 5.7)*t
            R=np.array([rot(vec,yaw) for vec in (X,Y,Z)]).T
            center=np.array([0,1.54,.018])
            for j in (5,6):mat[j,:3,:3]=R;mat[j,:3,3]+=center-R@center
            poses.append(('正' if not time else '右' if t>0 else '左',mat,None))
    results=defaultdict(list)
    hits=np.zeros(len(g.ip),'i')
    for key,pose,amount in poses:
        for i,(_,parent,_,_) in enumerate(a.extra):pose[i+26]=pose[parent]
        v=g.v.copy()
        if amount is not None:
            for lbl,entries in g.key.items():
                ix={'朝后听':0,'拢指提铃':4,'眨眼':0,'忍笑':1,'开口':2,'挑眉':3}.get(lbl)
                if ix is not None:
                    for st,en,b in entries:v[st:en]+=amount[ix]*(b-g.v[st:en])
        p=np.ascontiguousarray(skin(g,v,pose[:,:3,:]),'f')
        inspect(p.ctypes.data,g.idx.ctypes.data,len(g.name),g.off.ctypes.data,len(g.ip),g.ip.ctypes.data,hits.ctypes.data)
        for j in np.flatnonzero(hits):
            u,w=g.ip[j]
            results[g.name[u]+' × '+g.name[w]].append((key,int(hits[j])))
    if not quiet:
        print(a.name,slot,len(g.v),'顶点',len(g.ip),'组',len(poses),'姿势','，'.join(str(k)+' '+str(len(v))+'次、峰值'+str(max(h[1] for h in v)) for k,v in results.items()) or '通过',flush=True)
    return results
def examine(indices):
    with tempfile.TemporaryDirectory() as d:
        lib=Path(d)/'intersect.dylib'
        subprocess.run(['c++','-std=c++17','-O3','-dynamiclib',str(HERE/'相交.cpp'),'-o',str(lib)],check=True)
        inspect=ct.CDLL(str(lib)).inspect
        inspect.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_void_p];inspect.restype=None
        for idx in indices:
            a=create(idx)
            for slot in range(1,len(a.suits)+1):calc(a,slot,inspect)
if __name__=='__main__':examine([int(k) for k in sys.argv[1:] if not k.startswith('--')] or range(18))
