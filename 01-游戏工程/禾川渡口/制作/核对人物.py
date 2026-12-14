"""更换角色后，只读检查与现有动作、贴地和镜头脚本的接口。默认读工作区，也可传候选数据文件。"""
from pathlib import Path
from hashlib import sha256
import io,struct,zlib,sys
import numpy as np

roles=['缺耳','阿衡','撑篙客','脚夫','盐号账房','老纤夫','青巾客','竹笠客']
joints='Hips Spine Spine1 Spine2 Neck Head HeadTop_End LeftShoulder LeftArm LeftForeArm LeftHand LeftUpLeg LeftLeg LeftFoot LeftToeBase LeftToe_End RightShoulder RightArm RightForeArm RightHand RightUpLeg RightLeg RightFoot RightToeBase RightToe_End WeaponR'.split()
parents=[-1,0,1,2,3,4,5,3,7,8,9,0,11,12,13,14,3,16,17,18,0,20,21,22,23,19]
path=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'Hechuan/Assets/Resources/Scape/Travelers.bytes'
raw=path.read_bytes()
f=io.BytesIO(zlib.decompress(raw,-15))

def u():return struct.unpack('<I',f.read(4))[0]
def word():return f.read(u()).decode()
def floats(n):
    a=np.frombuffer(f.read(n*4),dtype='<f4')
    assert len(a)==n and np.isfinite(a).all(),'数据截断或出现非有限数值'
    return a
assert f.read(4)==b'HC07' and u()==len(roles),'文件版本或角色数不匹配'
for expected in roles:
    name=word()
    assert name==expected and u()==1,expected+' 的顺序、名称或蒙皮开关不匹配'
    n=u();xyz=floats(n*8).reshape(n,8)[:,:3];f.read(n*4)
    ids=np.frombuffer(f.read(4*n),dtype='u1')
    weights=floats(4*n).reshape(n,4)
    assert n>0 and ids.max()<len(joints) and weights.min()>=0 and np.max(abs(weights.sum(axis=1)-1))<.001,name+' 的骨骼索引或四项权重需要复查'
    tri=0;sub=u()
    for _ in range(sub):
        key=word();indices=u();a=np.frombuffer(f.read(indices*4),dtype='<u4')
        assert key and indices and indices%3==0 and len(a)==indices and a.max()<n,name+' 的三角形索引错误'
        tri+=indices//3
    assert tri>0
    print(f'{name}　{n} 顶点　{tri} 面　静置包围盒高 {np.ptp(xyz[:,1]):.3f} 米　进深 {np.ptp(xyz[:,2]):.3f} 米')
assert u()==len(joints)
for i,n in enumerate(joints):
    key=word();pid=struct.unpack('<i',f.read(4))[0]
    assert (key,pid)==(n,parents[i]),f'第 {i} 号骨骼名称或父级已改变'
    bind=floats(7)
    assert abs(np.linalg.norm(bind[3:])-1)<.002,n+' 的静置旋转有误'
motions=set()
for _ in range(u()):
    key=word();count=u();period=float(floats(1)[0])
    assert count>1 and period>0 and key not in motions
    motions.add(key);values=floats(count*(3+len(joints)*4)).reshape(count,-1)
    assert np.max(abs(np.linalg.norm(values[:,3:].reshape(-1,4),axis=1)-1))<.002,key+' 动作旋转异常'
    print(key,count,'帧',round(period,3),'秒')
assert motions.issuperset(('Idle','Walk','Run','Wave')) and not f.read(1)
print('角色接口核对通过，仍需在实机检查衣物、脚底和手的接触。')
print('数据摘要',sha256(raw).hexdigest())
