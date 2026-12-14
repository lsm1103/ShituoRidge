"""从项目既有的角色中读取人体、皮肤和基础动作，不改原文件。"""
from pathlib import Path
import struct as S,json,math
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'Hechuan/Assets/Resources/People'
class Rig:
 def __init__(self,name):
    self.name=name
    f=Path(__file__).parent/(name+'.glb');b=f.read_bytes()
    size=S.unpack_from('<I',b,12)[0]
    self.j=d=json.loads(b[20:20+size])
    self.buff=b[28+size:]
    self.p=d['meshes'][0]['primitives']
    self.geom=[self.read(self.p[0]['attributes'][k]) for k in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]
    self.bones=d['skins'][0]['joints']
    self.nodes=[d['nodes'][i] for i in self.bones]
    self.parents=[-1]*len(self.bones)
    self.index={n['name']:i for i,n in enumerate(self.nodes)}
    for i,n in enumerate(self.nodes):
      for a in n.get('children',[]):
        if a in self.bones:self.parents[self.bones.index(a)]=i
 def read(self,idx):
    a=self.j['accessors'][idx];v=self.j['bufferViews'][a['bufferView']]
    q=S.Struct('<'+{'VEC4':'4','VEC3':'3','VEC2':'2','SCALAR':'1','MAT4':'16'}[a['type']]+{5126:'f',5123:'H',5125:'I',5121:'B'}[a['componentType']])
    off=a.get('byteOffset',0)+v.get('byteOffset',0)
    return [q.unpack_from(self.buff,off+i*v.get('byteStride',q.size)) for i in range(a['count'])]
 def tex(self,idx):
    t=self.j['textures'][idx]
    im=self.j['images'][t['source']]
    v=self.j['bufferViews'][im['bufferView']]
    return self.buff[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
 def summary(self):
    print(self.name,len(self.geom[0]))
    for i,p in enumerate(self.p):
        r=self.j['materials'][p['material']];a=r['pbrMetallicRoughness'];v=[self.geom[0][j[0]] for j in self.read(p['indices'])]
        print(i,r['name'],len(v)//3,' '.join('%.3f~%.3f'%(min(y),max(y)) for y in zip(*v)),a.get('baseColorTexture',{}).get('index'))
    print('骨骼')
    import numpy as np
    for i,k in enumerate(self.read(self.j['skins'][0]['inverseBindMatrices'])):
        loc=np.linalg.inv(np.asarray(k).reshape(4,4).T)[:3,3]
        print(i,self.nodes[i]['name'],','.join('%.3f'%f for f in loc))
if __name__=='__main__':
  Rig('player').summary()
