import bpy,os
from pathlib import Path
images=[im for im in bpy.data.images if im.source=='FILE' and im.filepath]
missing=[i.name for i in images if not Path(bpy.path.abspath(i.filepath)).is_file()]
outside=[i.name for i in images if not i.filepath.startswith('//')]
print('装配核查',len(bpy.data.meshes),'网格',sum(len(m.polygons) for m in bpy.data.meshes),'面',len(bpy.data.armatures),'骨架',len(images),'有路径贴图')
print('缺少的文件',missing[:6],'使用绝对路径',outside[:6])
print('蒙皮',[(o.name,len(o.vertex_groups))for o in bpy.data.objects if o.type=='MESH' and o.vertex_groups])
ridge='初见狮驼岭' in bpy.context.scene.name
assert not missing and not outside and len(bpy.data.armatures)==(0 if ridge else 8)
assert all(len(a.bones)==26 for a in bpy.data.armatures)
assert len(bpy.data.meshes)>=(56 if ridge else 67) and len(images)>30
assert len(bpy.data.cameras)>=5
# 两地石壁共用纹理，裂谷材质用于山岭，渡口改用临河石崖。
expected={'Crag','Lichen','Slate','Spray','Silt'}|({'Rift'} if ridge else {'Cliff','Scarp'})
assert expected<={m.name for m in bpy.data.materials}
if ridge:
    assert len(bpy.data.curves)==6
    assert len([a for a in bpy.data.objects if a.type=='CURVE' and a.hide_render])==6
    assert len(bpy.data.lights)>=23
else:
    poses={o.name:[k.name for k in o.data.shape_keys.key_blocks] for o in bpy.data.objects if o.type=='MESH' and o.data.shape_keys}
    print('手势',poses)
    assert poses=={'缺耳':['自然手','拢指提铃'],'脚夫':['自然手','扶担'],'青巾客':['自然手','握伞'],'竹笠客':['自然手','扶担','握伞']}
    o=bpy.data.objects['水碓·木轮'];assert o.parent.name=='水碓·轴心'
    bpy.context.scene.frame_set(202,subframe=.6);assert abs(o.rotation_euler.y-1.570796)<.001
    bpy.context.scene.frame_set(1);assert abs(o.rotation_euler.y)<.001
signs=[m for m in bpy.data.materials if m.name.startswith(('Board','Silk'))]
# 核对游戏里实际使用的字面。渡船的九字牌和街边匾额分属两份网格。
expectedSigns={'BoardShop2'} if ridge else {'BoardBridge','BoardFerry','BoardSalt','BoardShop2','BoardShop3','BoardNine','SilkFerry','SilkTea','SilkWine'}
assert {m.name for m in signs}==expectedSigns,({m.name for m in signs}^expectedSigns)
for m in signs:
    ink=[n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and '/Ink/' in n.image.filepath]
    assert len(ink)==1 and ink[0].outputs['Alpha'].is_linked and ink[0].inputs['Vector'].is_linked,m.name
print('核对牌匾和布旗',len(signs),'种材质')
assert bpy.context.scene.camera and bpy.context.scene.camera.data.clip_end>=400
assert len([o for o in bpy.data.objects if o.type=='MESH' and len(o.vertex_groups)==26])==(0 if ridge else 8)
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/'镜头'))
from 核镜 import check
check(bpy.context.scene,ridge,here)
print('重新打开后装配核查通过')
