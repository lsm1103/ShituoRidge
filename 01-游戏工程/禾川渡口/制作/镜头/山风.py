"""幡布的绳端固定在横杆上，风压与离杆距离相关。用几何节点移动真实顶点。"""
import bpy
import numpy as np
from 雨材 import Graph,wire

def make():
    t=bpy.data.node_groups.new('山风 · 系绳与幡尾','GeometryNodeTree')
    t.interface.new_socket(name='布和横杆',in_out='INPUT',socket_type='NodeSocketGeometry')
    t.interface.new_socket(name='风中布面',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    g=Graph(t)
    geo=g.node('NodeGroupInput')
    real=g.node('GeometryNodeInputSceneTime','流逝秒数').outputs['Seconds']
    p=g.node('GeometryNodeInputPosition','局部坐标').outputs[0]
    pin=g.node('GeometryNodeInputNamedAttribute','离杆高度')
    pin.data_type='FLOAT';pin.inputs['Name'].default_value='幡尾'
    freedom=pin.outputs['Attribute']
    phase=g.op('ADD',g.vec('DOT_PRODUCT',p,(1.47,.693,.826)),g.op('MULTIPLY',g.op('SUBTRACT',real,1/24),1.21))
    roll=g.op('SINE',g.op('ADD',g.op('MULTIPLY',phase,2.237),g.vec('DOT_PRODUCT',p,(0,0,1))))
    wind=g.op('ADD',g.op('SINE',phase),g.op('MULTIPLY',roll,.446))
    xz=g.vec('SCALE',(.062,.049,0),wind)
    lift=g.vec('SCALE',(0,0,.012),g.op('MULTIPLY',wind,wind))
    delta=g.vec('SCALE',g.vec('ADD',xz,lift),freedom)
    move=g.node('GeometryNodeSetPosition','横杆保持不动',{'Geometry':geo.outputs[0],'Selection':g.op('GREATER_THAN',freedom,0.),'Offset':delta})
    out=g.node('NodeGroupOutput')
    wire(t,out.inputs[0],move.outputs[0]);g.pack()
    return t

def weights(data,indices):
    # 取真实连通布面的挂点。连续的长布和断丝用同一把尺，避免各自漂走。
    count=len(data.vertices)
    slot=np.empty(len(data.polygons),'i4');data.polygons.foreach_get('material_index',slot)
    if not np.isin(slot,indices).any():return None
    loops=np.empty(len(data.loops),'i4');data.loops.foreach_get('vertex_index',loops)
    ids=loops.reshape(-1,3)[np.isin(slot,indices)]
    xyz=np.empty((count,3),'f4');data.vertices.foreach_get('co',xyz.ravel())
    rows=np.unique(ids.ravel())
    parent={i:i for i in rows.tolist()}
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    for i,j,k in ids.tolist():
        h=root(i)
        for e in (j,k):
            if root(e)!=h:parent[root(e)]=h
    pieces={}
    for i in rows.tolist():pieces.setdefault(root(i),[]).append(i)
    out=np.zeros(count,'f4')
    for patch in sorted(pieces.values(),key=len,reverse=True):
        if len(patch)<55:continue
        a=xyz[patch]
        lo=a.min(0);hi=a.max(0)
        length=hi[2]-lo[2]
        if data.name=='听瀑·松亭' and .205<length<.364 and max((hi-lo)[:2])<.19:
            # 风铎的短绦比旗面窄，逐条按根部到绦末的距离摆动，舌下绳扣不离开金属环。
            along=np.clip((hi[2]-a[:,2]-.031)/max(.18,length-.031),0.,1.)
            out[patch]=np.maximum(out[patch],.39*along**1.6)
            continue
        if length<.28 or max((hi-lo)[:2])<.143:continue
        # 每根断纱一起摆动。几何上临近的飘带末端可能从主体网格分离。
        f=xyz[rows]
        near=rows[np.all((f>=lo-(.115,.101,.374))&(f<=hi+(.111,.087,.041)),axis=1)]
        z=xyz[near,2];x=xyz[near,0]
        height=hi[2]-.019-z
        if hi[1]<6 and hi[1]>4. and hi[0]<-3.8:
            height-=np.clip(-4.238-x,0.,.634)*.615
        sway=np.clip(height/max(.32,length),0.,1.08)**1.27
        out[near]=np.maximum(out[near],sway*min(1.38,length*.742))
    return out if np.max(out)>0 else None

def install(scene):
    group=None;used=0;total=0
    for obj in list(scene.objects):
        if obj.type!='MESH' or obj.find_armature() is not None:continue
        data=obj.data
        flags=[i for i,m in enumerate(data.materials) if m and (m.name=='Flag' or m.name.startswith('Silk'))]
        if not flags:continue
        v=weights(data,flags)
        if v is None:continue
        if not group:group=make()
        a=data.attributes.new('幡尾','FLOAT','POINT')
        a.data.foreach_set('value',v)
        obj.modifiers.new('山风吹幡','NODES').node_group=group
        used+=1;total+=np.count_nonzero(v)
    print('系幡',used,'组，受风顶点',total,flush=True)
