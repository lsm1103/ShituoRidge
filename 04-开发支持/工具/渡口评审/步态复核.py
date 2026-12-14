"""从首版交付包里的角色数据复算缺耳匀速直行时的鞋底运动。
只读。速度、角色缩放和步幅取自禾川渡口首版，不模拟楼梯调整或动态转身。
"""
import io,zlib,struct,zipfile,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[3]
# 以后主工程还会继续改骨骼和材质，历史对照固定读取首轮验收的快照。
asset=root/'03-交付包/狮驼岭-第九声-禾川渡口-完整工程及试玩.zip'
if not asset.is_file():
    raise SystemExit('这是首版步态复算工具，本机未保留首版压缩包。当前步态结果请看 01-游戏工程/禾川渡口/实机记录/双端验收.md。')
with zipfile.ZipFile(asset) as archive:
    [entry]=[s for s in archive.namelist() if s.endswith('/Hechuan/Assets/Resources/Scape/Travelers.bytes')]
    f=io.BytesIO(zlib.decompress(archive.read(entry),-15))
def u():
    return struct.unpack('<I',f.read(4))[0]
def title():
    return f.read(u()).decode()
def floats(n):
    return np.frombuffer(f.read(n*4),'<f4').astype(float)
assert f.read(4)==b'HC07'
meshes={}
for _ in range(u()):
    name=title(); sk=u(); n=u()
    data=floats(8*n).reshape(n,8)
    f.read(4*n)
    ids=np.frombuffer(f.read(4*n),np.uint8).reshape(n,4)
    weights=floats(4*n).reshape(n,4)
    mats={}
    for __ in range(u()):
        mat=title()
        mats[mat]=np.frombuffer(f.read(4*u()),'<i4').reshape(-1,3)
    meshes[name]=(data,ids,weights,mats)
    if name=='阿衡':print('阿衡发束三角面数',len(mats['Mane']),'全身裸露皮肤三角面数',len(mats['Base0']))
def rot(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w],[2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],[2*x*z-2*y*w,2*y*z+2*w*x,1-2*x*x-2*y*y]])
N=u();bones=[(title(),struct.unpack('<i',f.read(4))[0],floats(3),floats(4)) for i in range(N)]
def fk(hips,qs):
    mats=[]
    for k,(name,parent,pos,q0) in enumerate(bones):
        mat=np.eye(4);mat[:3,:3]=rot(qs[k]);mat[:3,3]=(hips if k==0 else pos)
        mats.append(mats[parent]@mat if parent>=0 else mat)
    return np.array(mats)
bind=fk(bones[0][2],[v[3] for v in bones]);inv=np.linalg.inv(bind)
clips={}
for _ in range(u()):
    name=title();n=u();length=floats(1)[0];data=floats(n*(3+4*N)).reshape(n,-1)
    clips[name]=data
    if name=='Walk': print('行走原片段',n,'帧，原长',round(length,3),'秒')
assert not f.read()

# 步幅、缩放和变速阈值见 Traveller、FerryStage、FerryWalk。
walk_scale=0.956
walk_metres=1.392
walk_speed=2.026
D,J,W,M=meshes['缺耳']
# 去掉循环末帧，与运行时重复的首帧相同。
poses=np.array([fk(a[:3],a[3:].reshape(-1,4)) for a in clips['Walk'][:-1]])
skin=poses@inv
phase=np.arange(len(poses))/len(poses)
source=D[:,:3]
allpts=np.unique(M['Base16'])
print('手动匀速走路时，每分钟约 %.1f 步'%(walk_speed*120/walk_metres))
print('两脚踝平均横向间距 %.1f 厘米'%(np.mean(abs(poses[:,13,0,3]-poses[:,22,0,3]))*walk_scale*100))
for label,side in [('左',-1),('右',1)]:
    # 只取鞋底贴地的最低圈，排除鞋面。按骨骼权重还原每帧全部采样点。
    p=allpts[(side*source[allpts,0]>0)&(source[allpts,1]<.003)]
    world=np.einsum('tnlab,nb,nl->tna',skin[:,J[p]],np.c_[source[p],np.ones(len(p))],W[p])[:,:,:3]*walk_scale
    world[:,:,2]+=phase[:,None]*walk_metres
    fore=world[:,source[p,2]>.144].mean(1)
    heel=world[:,source[p,2]<-.02].mean(1)
    head=fore-heel
    angle=np.degrees(np.arctan2(side*head[:,0],head[:,2]))
    # 前后平均高度同时在地面上下 1 厘米内时，作为平贴近似，排除脚尖离地、脚跟滚动。
    num=np.flatnonzero((np.abs(fore[:,1])<.01)&(np.abs(heel[:,1])<.01))
    if not num.size:print(label+'脚没有接近平贴的样本');continue
    for span in np.split(num,np.where(np.diff(num)>1)[0]+1):
        centre=world[span].mean(1)
        print('%s脚，第 %d 至 %d 个采样点，脚尖外偏 %.1f 至 %.1f 度，鞋底中心前后位移范围 %.1f 厘米'%
            (label,span.min()+1,span.max()+1,angle[span].min(),angle[span].max(),np.ptp(centre[:,2])*100))
print('仅供首版平地动作评审，实际表现还需要用实机逐帧复核。')
