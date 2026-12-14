"""从指定的两份官方素材中截取头颈拓扑，保留顶点编号，只收入游戏用到的部分。
用法见角色目录来源文档。日常再制直接读取同目录的头坯.npz，无须下载。
"""
import sys,hashlib,numpy as np
from pathlib import Path
def verify(path,expected):
    data=Path(path).read_bytes()
    if hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()!=expected:
        raise ValueError('素材摘要与记录不符')
    return data.decode()
def extract(obj,tgt):
    obj=verify(obj,'d26635e9326e3cca30778fd7b9c00062b03cce09')
    tgt=verify(tgt,'8cd3ef3e9ddb06ee2d166f75f9ac10871251f938')
    model=np.array([list(map(float,i.split()[1:])) for i in obj.splitlines() if i.startswith('v ')])
    shape=np.loadtxt(tgt.splitlines())
    model[shape[:,0].astype(int)]+=shape[:,1:]
    faces=[];key=None
    for line in obj.splitlines():
        if line.startswith('g '):key=line[2:]
        if key=='body' and line.startswith('f '):
            f=[int(x.split('/')[0])-1 for x in line.split()[1:]]
            if model[f,1].min()>5.24:faces.append(f)
    ids,F=np.unique(np.asarray(faces,dtype='i4'),return_inverse=True)
    np.savez_compressed(Path(__file__).with_name('头坯.npz'),ids=ids,V=model[ids].astype('f4'),F=F.reshape(-1,4).astype('i4'))
    print('头颈',len(ids),'点',len(faces),'四边面')
if __name__=='__main__':extract(*sys.argv[1:])
