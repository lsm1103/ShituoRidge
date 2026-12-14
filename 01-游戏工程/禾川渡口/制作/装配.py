"""把与游戏相同的网格、配色、贴图和骨骼装配为可编辑的 Blender 总景。
执行示例见《制作说明》。这里只装配编辑用原始姿势，走路、回头和举铃留在引擎里。
"""
import bpy, numpy as np, io, zlib, struct, math, sys, os
from mathutils import Matrix,Quaternion,Vector
from pathlib import Path
from collections import defaultdict
D=Path(__file__).resolve().parent
RES=D.parent/'Hechuan/Assets/Resources'
SCAPE=Path(os.environ.get('STL_SCAPE',RES/'Scape'))
OUT=Path(os.environ.get('STL_OUTPUT',D))
if '--试装' in sys.argv:
    # 试光单独输出。未指定临时目录、目录指回工程或目标已存在时不覆写任何总景。
    if 'STL_OUTPUT' not in os.environ or (D.parent in OUT.resolve().parents or OUT.resolve()==D.parent):
        raise ValueError('试装需要工程外的独立临时目录')
    if not OUT.is_dir() or not OUT.is_absolute():
        raise ValueError('试装目录必须是存在的绝对路径')
sys.path.insert(0,str(D/'镜头'))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
ridge='--' in sys.argv and '山口' in sys.argv[sys.argv.index('--')+1:]
title='初见狮驼岭' if ridge else '禾川渡口'
scene.name=title+' · 第九声'
scene.render.fps=30
scene.frame_start=1;scene.frame_end=1009
scene.unit_settings.system='METRIC'
scene.render.engine='CYCLES'
scene.cycles.samples=8
scene.render.resolution_x=1280;scene.render.resolution_y=720
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.world=bpy.data.worlds.new('暮色')
if not scene.world.node_tree:scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.221,.292,.391,1)
scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.78
def group(name):
    c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
blocks=group('一 · 松楼与洞门' if ridge else '一 · 街市房舍')
nature=group('二 · 峰岭与林木' if ridge else '二 · 岸树与山崖')
boats=group('三 · 河谷与瀑布' if ridge else '三 · 渡船与水车')
cast=group('四 · 石路与栈桥' if ridge else '四 · 角色和骨架')
rigs=group('五 · 取景与灯火')
if ridge:
    trails=group('六 · 行走路线')
    trails.hide_render=True
coord=Matrix(((1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))
brush={}
def material(key):
    if key in brush:return brush[key]
    m=bpy.data.materials.new(key)
    if not m.node_tree:m.use_nodes=True
    nt=m.node_tree
    bs=nt.nodes.get('Principled BSDF')
    def node(n,x,y):
        a=nt.nodes.new(n);a.location=x,y;return a
    def tex(path,x,y,linear=False):
        if not path.is_file():return None
        t=node('ShaderNodeTexImage',x,y)
        t.image=bpy.data.images.load(str(path),check_existing=True)
        if linear:t.image.colorspace_settings.name='Non-Color'
        return t
    col=node('ShaderNodeVertexColor',-845,420);col.layer_name='染色'
    src={'Sack':'Wall','Sumac':'Leaf','Oak':'Beam','Mane':'','Fur':'','Hair':'','Linen':'','Face':'','Skin':'','Eye':'','CanopyRed':'Beam','Cord':'Beam','Canopy':'Deck','Hill':'Cliff','Thicket':'Bark','Salt':'Wall',
        'Slate':'Shale','Crag':'Shale','Cavern':'Shale','Distant':'Shale','Field':'Clubmoss','Silt':'Gravel'}.get(key,key)
    path=RES/'Ward'/(src+'.jpg')
    if key=='Spray':path=RES/'Ward/Spray.png'
    if key.startswith('Base'):path=RES/'People'/(key+'.png')
    if key.startswith('Ink'):path=RES/'Ink'/(key[3:]+'.png')
    texture=tex(path,-802,132)
    clr=col.outputs['Color']
    if key=='FaceA':
        face=tex(RES/'Costume/FaceA.png',-847,137)
        assert face is not None,'缺少人脸贴图'
        mix=node('ShaderNodeMixRGB',-472,335)
        nt.links.new(col.outputs['Alpha'],mix.inputs[0])
        nt.links.new(clr,mix.inputs[1]);nt.links.new(face.outputs['Color'],mix.inputs[2]);clr=mix.outputs[0]
    elif key=='Linen':
        weave=tex(RES/'Costume/Weft.png',-1296,115)
        assert weave is not None,'缺少布纹贴图'
        luma=node('ShaderNodeRGBToBW',-941,121)
        nt.links.new(weave.outputs['Color'],luma.inputs[0])
        gain=node('ShaderNodeMath',-708,128);gain.operation='MULTIPLY';gain.inputs[1].default_value=4.21
        nt.links.new(luma.outputs[0],gain.inputs[0])
        mix=node('ShaderNodeMixRGB',-412,314);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.9
        nt.links.new(clr,mix.inputs[1]);nt.links.new(gain.outputs[0],mix.inputs[2]);clr=mix.outputs[0]
    elif texture is not None:
        mul=node('ShaderNodeMixRGB',-401,339);mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1
        nt.links.new(clr,mul.inputs[1]);nt.links.new(texture.outputs['Color'],mul.inputs[2]);clr=mul.outputs[0]
        if key.startswith(('Ink','Base')):nt.links.new(texture.outputs['Alpha'],bs.inputs['Alpha'])
        cut=tex(RES/'Ward'/(src+'Cut.jpg'),-502,-365,True)
        if key=='Spray':cut=tex(RES/'Ward/SprayCut.png',-502,-365,True)
        if cut:nt.links.new(cut.outputs['Color'],bs.inputs['Alpha'])
        norm=tex(RES/'Ward'/(src+'N.jpg'),-815,-240,True)
        if key in ('Crag','Cavern','Distant','Field'):
            # 洞壁与远岭使用世界坐标盒投影，转角的粗糙度不会被拉成条纹。
            obj=node('ShaderNodeNewGeometry',-1742,36)
            size=node('ShaderNodeVectorMath',-1460,71);size.operation='SCALE'
            size.inputs['Scale'].default_value=.174 if key in ('Crag','Cavern') else .061
            nt.links.new(obj.outputs['Position'],size.inputs[0])
            for source in (texture,norm):
                if source is None:continue
                source.projection='BOX';source.projection_blend=.271
                nt.links.new(size.outputs[0],source.inputs['Vector'])
        if norm:
            bump=node('ShaderNodeNormalMap',-442,-150);bump.inputs[0].default_value=.48
            nt.links.new(norm.outputs['Color'],bump.inputs['Color']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
    if key.startswith(('Board','Silk')):
        # 文字覆盖在同一张木板或布面上，避免双层几何导致的闪烁。
        board=key.startswith('Board')
        word=key[5:] if board else key[4:]
        ink=tex(RES/'Ink'/(word+'.png'),-668,108)
        assert ink is not None,key
        ratio={'Bridge':2.184/.792,'Nine':.538/.345,'Ferry':.606/1.523 if board else 1.03/2.651,'Wine':1.026/1.87,'Tea':1.026/1.87,'Salt':.285/.32 if board else 1.17/1.432}.get(word,1.63/.581)
        k=ink.image.size[0]/ink.image.size[1]/ratio
        w0,h0=(.915,.96) if board else (.836,.848)
        w,h=min(w0,h0*k),min(h0,w0/k)
        uv=node('ShaderNodeTexCoord',-1247,156)
        remap=node('ShaderNodeVectorMath',-957,167);remap.operation='MULTIPLY_ADD'
        remap.inputs[1].default_value=(1/w,1/h,1)
        remap.inputs[2].default_value=(.5-.5/w,.5-.5/h,0)
        ink.extension='CLIP'
        nt.links.new(uv.outputs['UV'],remap.inputs[0]);nt.links.new(remap.outputs[0],ink.inputs['Vector'])
        overlay=node('ShaderNodeMixRGB',-332,442)
        overlay.inputs[2].default_value=(.415,.065,.023,1) if board and word=='Salt' else (.918,.604,.269,1)
        nt.links.new(ink.outputs['Alpha'],overlay.inputs[0]);nt.links.new(clr,overlay.inputs[1])
        clr=overlay.outputs[0]
    nt.links.new(clr,bs.inputs['Base Color'])
    if key in ('Veil','Torrent','Drizzle'):
        bs.inputs['Alpha'].default_value={'Veil':.149,'Torrent':.171,'Drizzle':.238}[key]
    if key in ('Paper','Flame','Glint','Fire'):
        nt.links.new(clr,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value={'Paper':1.1,'Flame':4.3,'Glint':1.9,'Fire':2.4}[key]
    bs.inputs['Roughness'].default_value=.347 if key in ('Gold','Gloss','Roof','Court','Block','Slate','FarRiver','Silt')else .745
    brush[key]=m
    return m
def handshapes(parts):
    """形态键沿用实机同一份局部位移。竹笠客的两种手型都从自然手起算。"""
    people={go.name:go for go,_,_ in parts}
    with (SCAPE/'Grip.bytes').open('rb') as f:
        def uint():return struct.unpack('<I',f.read(4))[0]
        def text():return f.read(uint()).decode('utf8')
        def add(title,pose):
            go=people[title]
            size,changes=uint(),uint()
            assert size==len(go.data.vertices) and 0<changes<=size,(title,pose)
            entries=np.fromfile(f,dtype=[('i','<u4'),('v','<f4',3)],count=changes)
            assert len(entries)==changes and entries['i'].max()<size
            if not go.data.shape_keys:go.shape_key_add(name='自然手')
            key=go.shape_key_add(name=pose,from_mix=False)
            points=np.empty(size*3,dtype='f')
            key.data.foreach_get('co',points)
            points.reshape(size,3)[entries['i']]+=entries['v'][:,[0,2,1]]
            key.data.foreach_set('co',points)
        add('缺耳','拢指提铃')
        count=f.read(4)
        if count:
            for _ in range(struct.unpack('<I',count)[0]):add(text(),text())
        assert not f.read(1)
def read(name):
    buf=io.BytesIO(zlib.decompress((SCAPE/(name+'.bytes')).read_bytes(),-15))
    assert buf.read(4)==b'HC07'
    def num():return struct.unpack('<i',buf.read(4))[0]
    def word():return buf.read(num()).decode()
    def array(n,fmt):return np.frombuffer(buf.read(n*np.dtype(fmt).itemsize),dtype=fmt)
    parts=[]
    for k in range(num()):
        title=word();sk=num();n=num()
        raw=array(n*8,'<f4').reshape((-1,8));c=array(n*4,'u1').reshape((-1,4)).astype(np.float32)/255
        if not sk:c[:,3]=1
        if sk:
            bones=array(n*4,'u1').reshape((-1,4));weights=array(n*4,'<f4').reshape((-1,4))
        else:bones=weights=None
        m=bpy.data.meshes.new(title);tris=[];ids=[]
        for j in range(num()):
            key=word();m.materials.append(material(key));indices=array(num(),'<i4').reshape((-1,3))
            # 游戏实时火焰网格在离线渲染中替换为发光体积。保留炭块、火盆和铁箍。
            if key=='Fire' and '--灰模' not in sys.argv:continue
            tris.append(indices[:,[0,2,1]]);ids.append(np.full(len(indices),j,dtype=np.int32))
        faces=np.concatenate(tris).astype(np.int32).ravel()
        m.vertices.add(n);m.vertices.foreach_set('co',np.ascontiguousarray(raw[:,[0,2,1]]).ravel())
        m.loops.add(len(faces));m.loops.foreach_set('vertex_index',faces)
        total=len(faces)//3;m.polygons.add(total)
        m.polygons.foreach_set('loop_start',np.arange(0,len(faces),3,dtype=np.int32))
        m.polygons.foreach_set('material_index',np.concatenate(ids))
        m.polygons.foreach_set('use_smooth',np.ones(total,dtype=np.bool_))
        m.update(calc_edges=True)
        # 三角形换轴并反转了绕序，保留扫描表面、圆柱接缝和倒角的原始顶点法线。
        if not sk:
            m.normals_split_custom_set_from_vertices(np.ascontiguousarray(raw[:,[3,5,4]]))
        layer=m.uv_layers.new(name='纹理');layer.data.foreach_set('uv',np.ascontiguousarray(raw[faces,6:8]).ravel())
        color=m.color_attributes.new(name='染色',type='BYTE_COLOR',domain='POINT');color.data.foreach_set('color_srgb',c.ravel())
        if title=='盐碓·接水与抛水':
            # 游戏的顶点红绿通道控制出水时刻与飞行时间，不经过颜色空间变换。
            for slot,label in enumerate(('叶斗相位','水团时长')):
                attr=m.attributes.new(name=label,type='FLOAT',domain='POINT')
                attr.data.foreach_set('value',np.ascontiguousarray(c[:,slot]))
        m.update()
        if name in ('Boat','Wheel') or title.startswith(('瀑·','远埠·','盐碓·','下峡·','谷外·溪口')):parent=boats
        elif ridge and title.startswith(('临渊','问水台','听瀑','山径','石径')):parent=cast
        elif title.startswith(('岭·','谷外','峰壁','崖门','峰岭','崖冠','幽窟','石门','峰·','悬壁')):parent=nature
        elif sk or name=='Props' or title=='行人·雨伞与挑担':parent=cast
        elif title.startswith(('古树','层山','火窟','近岭','苔堤','云岭','峡外','临河岩','悬崖','叠岭','飞瀑','溪谷','石峡','岭下','石笋','林间','山林','峡口','侧峰','临江','两峡','山城水岸')):parent=nature
        else:parent=blocks
        go=bpy.data.objects.new(title,m);parent.objects.link(go)
        parts.append((go,bones,weights))
    lamps=[]
    if name=='Travelers':
        data=[]
        for j in range(num()):
            label=word();parent=num();x,y,z,a,b,c,d=struct.unpack('<7f',buf.read(28))
            world=coord@Matrix.LocRotScale(Vector((x,y,z)),Quaternion((d,a,b,c)),Vector((1,1,1)))@coord
            if parent>=0:world=data[parent][2]@world
            data.append((label,parent,world))
        for k in range(num()):
            clip=word();n=num();sec=struct.unpack('<f',buf.read(4))[0];buf.read(n*(3+4*len(data))*4)
        for i,(go,ids,wts) in enumerate(parts):
            transforms=[((-2.037,-.211,2.858),.956,-8),((5.44,24.382,.621),1.025,165),
                        ((5.696,30.529,.943),.937,77),((-5.047,6.146,1.874),.935,-83),
                        ((-2.931,15.68,.89),.989,-101),((-4.976,13.216,.89),1.037,-112),
                        ((-4.324,22.556,.89),.962,-82),((-2.512,27.942,.89),1.011,-147)]
            dataBone=bpy.data.armatures.new(go.name+'骨架')
            rig=bpy.data.objects.new(go.name+'骨架',dataBone);cast.objects.link(rig)
            bpy.context.view_layer.objects.active=rig
            bpy.ops.object.mode_set(mode='EDIT')
            edit=dataBone.edit_bones;allBones=[]
            for label,parent,world in data:
                b=edit.new(label);b.head=world.translation;b.tail=b.head+world.to_3x3()@Vector((0,0,.094))
                b.align_roll(world.to_3x3()@Vector((1,0,0)))
                if parent>=0:b.parent=allBones[parent]
                allBones.append(b)
            bpy.ops.object.mode_set(mode='OBJECT');dataBone.display_type='STICK'
            for b,(label,parent,world) in enumerate(data):
                indices,slots=np.where((ids==b)&(wts>.0001))
                subset=defaultdict(list)
                for v,j in zip(indices.tolist(),slots.tolist()):subset[round(float(wts[v,j]),6)].append(v)
                group=go.vertex_groups.new(name=label)
                for w,verts in subset.items():group.add(verts,w,'REPLACE')
            go.parent=rig
            mod=go.modifiers.new('骨骼蒙皮','ARMATURE');mod.object=rig
            loc,s,r=transforms[i];rig.location=loc;rig.scale=(s,s,s);rig.rotation_euler.z=math.radians(r)
            rig['说明']='基础绑定姿势，游戏中另有步态、视线与双臂动作。'
            if i in (0,1):
                go['角色源文件']='//角色工坊/模型/'+go.name+'.blend'
        handshapes(parts)
    elif name in ('Hechuan','Ridge'):
        for k in range(num()):
            x,y,z,r=struct.unpack('<4f',buf.read(16))
            if not ridge and (abs(x)>27 or z>61 or z<-8):continue
            lamp=bpy.data.lights.new('山灯' if ridge else '渡火','POINT');lamp.color=(1,.42,.146);lamp.energy=96*r;lamp.shadow_soft_size=.45
            a=bpy.data.objects.new(lamp.name,lamp);rigs.objects.link(a);a.location=(x,z,y)
            if ridge and abs(r-2.14)<.0001 and 85<z<94 and 25<x<35:
                a['火盆']=True
    elif name=='Wheel':
        axle=bpy.data.objects.new('水碓·轴心',None);boats.objects.link(axle)
        axle.location=(14.63,20.72,3.108);axle.rotation_euler.z=math.radians(-51.3)
        wheel=parts[0][0];wheel.parent=axle
        # 旋转在局部轴上完成。整圈 33.6 秒，首尾姿态相同。
        for frame,a in [(1,0),(1009,2*math.pi)]:
            wheel.rotation_euler.y=a;wheel.keyframe_insert(data_path='rotation_euler',index=1,frame=frame)
        for layer in wheel.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for pt in curve.keyframe_points:pt.interpolation='LINEAR'
        scene.frame_set(1)
    elif name=='Props':
        parts[0][0].location=(5.27,30.616,2.15);parts[0][0].rotation_euler.y=.194
        parts[1][0].location=(-2.618,15.614,2.094);parts[1][0].rotation_euler.z=math.radians(-101)
    elif name=='Boat':
        parts[0][0].location=(6.315,26.41,0)
    assert not buf.read(1)
    print('网格已载入',name,len(parts),flush=True)
if ridge:
    read('Ridge')
    f=io.BytesIO((SCAPE/'Paths.bytes').read_bytes())
    assert f.read(4)==b'LR01'
    for direction in ('主径 · 山口到悬钟','支径 · 松下到听瀑台'):
        count=struct.unpack('<I',f.read(4))[0]
        pts=np.frombuffer(f.read(count*16),'<f4').reshape(count,4)
        for side,suffix in [(0,'中线'),(-1,'左界'),(1,'右界')]:
            curve=bpy.data.curves.new(direction+' · '+suffix,type='CURVE')
            curve.dimensions='3D'
            span=curve.splines.new('POLY');span.points.add(count-1)
            for i,((x,y,z,w),q) in enumerate(zip(pts,span.points)):
                line=pts[min(count-1,i+1)]-pts[max(i-1,0)]
                fac=side*w/math.hypot(line[2],line[0])
                q.co=(x+line[2]*fac,z-line[0]*fac,y+.091,1)
            o=bpy.data.objects.new(curve.name,curve);trails.objects.link(o)
            o.hide_render=True;o.show_in_front=True;o.hide_set(True)
            o['说明']='行走区参考虚线。为避免与石阶重叠，仅显示时抬高 9.1 厘米。'
    assert not f.read(1)
else:
    read('Hechuan');read('Boat');read('Wheel');read('Travelers');read('Props')
    m=bpy.data.meshes.new('河');m.from_pydata([(-5,-65,0),(45,-65,0),(45,141,0),(-5,141,0)],[],[(0,1,2,3)])
    water=bpy.data.materials.new('倒影')
    if not water.node_tree:water.use_nodes=True
    n=water.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(.036,.083,.096,1);n.inputs['Roughness'].default_value=.196;n.inputs['Metallic'].default_value=.66
    m.materials.append(water);river=bpy.data.objects.new('河面',m);boats.objects.link(river)
sun=bpy.data.lights.new('暮光','SUN');sun.energy=2.1;sun.color=(1,.84,.627);sun.angle=math.radians(11)
s=bpy.data.objects.new('暮光',sun);rigs.objects.link(s);s.rotation_euler=Vector((.71,-.687,-.58) if ridge else (-.371,-.818,-.566)).to_track_quat('-Z','Y').to_euler()
def camera(title,loc,look,lens):
    data=bpy.data.cameras.new(title);data.lens=lens;data.clip_end=910;data.clip_start=.062
    cam=bpy.data.objects.new(title,data);rigs.objects.link(cam);cam.location=loc
    cam.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return cam
def lens(title,place,heading,tilt):
    x,y,z=place
    a=math.radians(heading);b=math.radians(tilt)
    focal=36./(2*(16/9)*math.tan(math.radians(46.81 if ridge else 47.18)*.5))
    return camera(title,(x,z,y),(x+math.sin(a)*math.cos(b),z+math.cos(a)*math.cos(b),y-math.sin(b)),focal)
if ridge:
    scene.camera=lens('甲一 · 山口',(.08,2.64,-5.84),1.11,6.181)
    lens('机一 · 松下岔路',(22.34,8.67,46.18),-2.291,1.41)
    lens('石阶望楼',(21.76,8.54,53.02),29.67,-4.432)
    lens('临渊栈桥',(12.33,8.85,64.07),-26.4,-3.458)
    lens('听瀑台',(11.50,9.12,77.02),-36.13,-3.2)
else:
    scene.camera=lens('甲四 · 禾川渡口',(-.78,4.88,-6.20),5.1,2.23)
    lens('盐行转角',(-2.17,3.43,3.04),27.26,1.337)
    lens('机二 · 水碓近景',(-1.61,2.74,8.27),36.2,1.625)
    lens('木轮与船头',(-3.09,2.83,14.90),57.519,2.651)
    camera('渡牌',(1.78,19.581,3.38),(6.46,26.2,1.847),28)
    camera('回首桥',(2.213,20.77,2.99),(9.84,42.44,4.634),29)
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        v=a.spaces.active;v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False;v.clip_end=1124
        v.shading.light='STUDIO';v.shading.color_type='VERTEX'
        v.shading.show_cavity=True;v.shading.cavity_type='WORLD';v.shading.show_shadows=True
scene['阅读']='同源装配稿。按数字键盘零切换取景。运行版本的动态水、动画、雾、灯光与人物手势在 Unity 中完成。'
scene['版权']='人体和环境来源见制作文件夹下的角色、材质说明。'
bpy.context.preferences.filepaths.save_version=0
from 行镜 import arrange
arrange(scene,rigs,ridge,RES)
if '--灰模' not in sys.argv:
    from 雨光 import decorate
    decorate(scene,brush,rigs,ridge,RES)
out=OUT/(title+'.blend')
if '--试装' in sys.argv and (out.exists() or out.is_symlink()):
    raise FileExistsError('试装只写新文件，请另选临时目录')
for im in bpy.data.images:
    if im.source=='FILE' and im.filepath:
        im.filepath='//'+os.path.relpath(im.filepath,OUT)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
print('已写入',out.name,out.stat().st_size,'字节',len(bpy.data.meshes),'网格',len(bpy.data.armatures),'套骨架')
