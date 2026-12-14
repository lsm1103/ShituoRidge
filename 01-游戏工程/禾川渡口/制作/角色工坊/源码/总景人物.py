"""只读对照当前总景和游戏使用的网格、骨架与手势。不写入场景。"""
from pathlib import Path
import sys,struct,bpy,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from 实测 import ART,load
actors=load(ART/'Travelers.bytes')
assert len(actors)==8
def read_points(v):
    pos=np.empty((len(v),3),'f');v.foreach_get('co',pos.ravel())
    return pos[:,[0,2,1]]
refs={}
for a in actors:
    obj=bpy.data.objects[a.name];mesh=obj.data
    assert obj.parent.type=='ARMATURE' and len(obj.parent.data.bones)==26
    assert sorted(g.name for g in obj.vertex_groups)==sorted(b.name for b in obj.parent.data.bones)
    assert any(m.type=='ARMATURE' and m.object==obj.parent for m in obj.modifiers)
    assert np.array_equal(read_points(mesh.vertices),a.p),a.name+' 形体有差别'
    tri=np.empty(len(mesh.loops),'i')
    mesh.loops.foreach_get('vertex_index',tri)
    assert np.array_equal(tri.reshape(-1,3)[:,[0,2,1]],np.concatenate(list(a.tri.values()))),a.name+' 面有差别'
    refs[a.name]=a.p
    print('形体',a.name,len(a.p),'顶点',len(tri)//3,'面，26 根骨骼，网格与实机数据一致。')
with (ART/'Grip.bytes').open('rb') as f:
    def n():return struct.unpack('<I',f.read(4))[0]
    def word():return f.read(n()).decode()
    def verify(name,pose):
        length,count=n(),n()
        v=refs[name].copy()
        assert len(v)==length
        change=np.fromfile(f,np.dtype([('idx','<u4'),('xyz','<f4',3)]),count=count)
        v[change['idx']]+=change['xyz']
        actual=read_points(bpy.data.objects[name].data.shape_keys.key_blocks[pose].data)
        assert np.array_equal(v,actual),(name,pose,float(np.abs(v-actual).max()))
        print('手势',name,pose,count,'个顶点，形态键与实机数据一致。')
    verify('缺耳','拢指提铃')
    total=n();assert total==4
    for _ in range(total):verify(word(),word())
    assert not f.read(1)
missing=[im.name for im in bpy.data.images if im.source=='FILE' and im.filepath and not im.packed_file and not Path(bpy.path.abspath(im.filepath)).is_file()]
assert not missing,missing
print('总景人物只读核对通过，八套网格、五个手势，未发现丢失的外部贴图。')

