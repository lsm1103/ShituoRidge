"""甲二对稿。相机、角色骨架、雨后街角、薄雾和落屑全部在同一个米制场景内。"""
import bpy as B,sys,math,random
from math import sin,cos,pi,radians,tau
from mathutils import Vector,Matrix
from pathlib import Path
LAB=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:]
r=random.Random(318).uniform
B.ops.wm.read_factory_settings(use_empty=True)
S=B.context.scene
S.name='禾川 · 过秤前'
S.unit_settings.system='METRIC'
def group(name):
    c=B.data.collections.new(name);S.collection.children.link(c);return c
def obj(name,data=None,where=None):
    o=B.data.objects.new(name,data);(where or world).objects.link(o);return o
def face(o,p):
    o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def actor(name,x,y,yaw,k):
    c=group(name)
    path=LAB/'模型'/(name+'.blend')
    with B.data.libraries.load(str(path),link=True) as (source,target):
        target.collections=[t for t in source.collections if t.startswith(('〇 ·','甲 ·'))]
    # 源模型保持可编辑。先为镜头建立本地姿态，顶点、骨架数据、约束和贴图保留链接。
    old=[o for col in target.collections for o in col.objects]
    root=obj('站位 · '+name,None,c);root.location=(x,y,-.0058);root.rotation_euler[2]=radians(yaw);root.scale=(k,)*3
    maps={o:o.copy() for o in old}
    for o,q in maps.items():
        c.objects.link(q)
        if o.parent:q.parent=maps.get(o.parent,root)
        else:q.parent=root
        for mod in q.modifiers:
            if mod.type=='ARMATURE':mod.object=maps[mod.object]
        if q.type=='ARMATURE':arm=q
    return arm
world=group('街角 · 石墙与货栈')
mule=actor('缺耳',1.136,.253,62,1.)
bird=actor('过秤婆',-.259,-.124,-63,.768)
S.frame_start=1;S.frame_end=48;S.render.fps=24
# 一个短移镜，只播放起手前的六帧，保留骨架的细微动作。
S.render.frame_map_old=S.render.frame_map_new=1
for arm,turns in [(mule,{5:9.}),(bird,{1:-17.,2:-14.,4:14.,5:12.})]:
    # 保留原有换气和侧望，再在各自的骨骼局部空间叠加屈身与抬头。
    bones=list(arm.pose.bones)
    history=[];original=[]
    for frame in range(1,7):
        S.frame_set(frame);B.context.view_layer.update()
        history.append([b.matrix_basis.copy() for b in bones])
        original.append([b.matrix.copy() for b in bones])
    arm.animation_data_clear()
    for f,mats in enumerate(history,1):
        S.frame_set(f)
        for i,mat in enumerate(mats):
            pb=bones[i]
            if i in turns:
                local=pb.bone.matrix_local.to_3x3().normalized().to_4x4()
                mat=local.inverted()@Matrix.Rotation(radians(turns[i]),4,'X')@local@mat
            if arm is bird and pb.name in ('LeftArm','RightArm'):
                # 复原肩到腕的重力方向。父骨向前俯，肩关节随胸移动，檀珠仍自然垂下。
                basis=original[f-1][i]
                delta=Matrix.Translation((0,.174,-.068))
                target=delta@basis
                B.context.view_layer.update()
                mat=pb.bone.matrix_local.inverted()@pb.parent.bone.matrix_local@pb.parent.matrix.inverted()@target
            pb.matrix_basis=mat
            for k in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=k,frame=f)
S.render.frame_map_old=6;S.render.frame_map_new=48
def material(name,dark,light,scale,rough=.652,height=.015):
    mat=B.data.materials.new(name)
    if not mat.node_tree:mat.use_nodes=True
    tree=mat.node_tree;n=tree.nodes.new;L=tree.links.new
    p=tree.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=rough
    tc=n('ShaderNodeTexCoord');tc.location=(-960,100)
    t=n('ShaderNodeTexNoise');t.location=(-720,160);t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=5.;t.inputs['Roughness'].default_value=.73
    L(tc.outputs['Object'],t.inputs['Vector'])
    tint=n('ShaderNodeValToRGB');tint.location=(-476,338);R=tint.color_ramp
    R.elements[0].color=(*dark,1);R.elements[0].position=.284;R.elements[1].color=(*light,1);R.elements[1].position=.707
    L(t.outputs[0],tint.inputs[0]);L(tint.outputs[0],p.inputs['Base Color'])
    bump=n('ShaderNodeBump');bump.location=(-269,-222)
    bump.inputs['Distance'].default_value=height;bump.inputs['Strength'].default_value=.566
    L(t.outputs[0],bump.inputs['Height']);L(bump.outputs[0],p.inputs['Normal'])
    return mat
def mesh(name,verts,faces,m,bevel=0,smooth=False):
    data=B.data.meshes.new(name)
    data.from_pydata(verts,[],faces);data.materials.append(m);data.update()
    if smooth:
        for f in data.polygons:f.use_smooth=True
    o=obj(name,data)
    if bevel:
        mod=o.modifiers.new('磨角','BEVEL');mod.width=bevel;mod.segments=3
        norm=o.modifiers.new('石面','WEIGHTED_NORMAL')
    return o
def box(label,p,d,m,b=0):
    w,h,l=[v*.5 for v in d]
    v=[(x*w,y*h,z*l) for z in (-1,1) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    o=mesh(label,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,b)
    o.location=p;return o
def bulb(name,pos,power,size,hue,look=None):
    d=B.data.lights.new(name,'AREA' if look else 'POINT');d.color=hue;d.energy=power
    o=obj(name,d,shots);o.location=pos
    if look:d.size=size;face(o,look)
    else:d.shadow_soft_size=size
    return o
stone=material('灰石',(.006,.009,.012),(.071,.066,.065),9.6,.43,.027)
wood=material('老木',(.007,.004,.003),(.095,.051,.019),12,.572,.012)
wet=material('雨脚',(.004,.005,.007),(.103,.092,.075),5.6,.233,.028)
water=material('积水',(.009,.014,.016),(.031,.027,.023),18,.09,.00145)
moss=material('檐角的苔',(.01,.014,.004),(.106,.119,.036),29,.491)
bag=material('粗麻口袋',(.051,.032,.02),(.298,.224,.139),79,.715,.004)
box('积水',(0,0,-.012),(16,14,.015),water)
for j in range(24):
    for i in range(-7,8):
        w=.57
        p=((i+.46*(j%2))*w,2.3-j*.31,-.074+r(-.009,.004))
        o=box('铺石',p,(w-r(.006,.022),r(.296,.307),.146),wet,r(.011,.023))
        o.rotation_euler=(r(-.018,.018),r(-.01,.01),r(-.012,.012))
# 石缝里混有砂砾和半浸水的碎瓦。把小石片合在同一个网格中。
def rubble():
    verts=[];faces=[]
    for j in range(2160):
        x=r(-3.61,3.48);y=r(-2.64,2.31)
        if j%2==0:y=2.145-.31*round((2.145-y)/.31)+r(-.035,.031)
        size=.0014+.017*r(0,1)**4
        if -.33<y<.55 and -.91<x<1.58:continue
        st=len(verts);depth=r(-.006,.002)
        for i in range(6):
            t=i*pi/3
            verts.append((x+size*cos(t)*r(.53,1.13),y+size*sin(t),depth))
            faces.append((st+i,st+(i+1)%6,st+6))
        verts.append((x+.21*size,y-.27*size,depth+size*.88))
    mesh('青灰碎瓦',verts,faces,stone)
rubble()
for j in range(16):
    for i in range(17):
        x=(i-9.6+.47*(j%2))*.54
        h=.164+.34*j+r(-.021,.021)
        o=box('墙垛',(x,-4.48+.44*x+r(-.066,.064),h),(.609,.556,.328),stone,r(.014,.036))
        o.rotation_euler=(r(-.044,.044),r(-.038,.038),.417+r(-.057,.057))
        if x<-.81:
            o.location.y+=r(-.033,.078)
            o.scale=(r(.918,1.053),r(.833,1.171),r(.873,1.09))
        if x>-.54:o.hide_render=True;o.hide_viewport=True
        if j<6 and r(0,1)<.434:
            o=box('洇湿的墙脚',(x,-4.22+.44*x,h-.13),(.58,.09,.069),moss,.031);o.rotation_euler[2]=.417
for j in range(12):
    x=-4.9+.58*j
    box('石阶',(x,-2.91+.24*x,.066),(.58,.44,.18),stone,.026).rotation_euler[2]=.234
for x in (-3.25,-1.85):
    box('栈柱',(x,-2.21,1.223),(.154,.16,2.61),wood,.011)
for j in range(12):
    box('板壁',(-2.64+.139*(j-5.5),-2.51,1.25),(.137,.077,2.5),wood,.0041)
for z in (.26,1.75,2.19):
    box('横梁',(-2.58,-2.06,z),(2.3,.156,.139),wood,.009)
for j in range(25):
    box('檐椽',(-2.67+.108*(j-12),-2.06,2.216),(.106,1.31,.083),wood,.01).rotation_euler[0]=-.208
def sack(x,y,z):
    P=[];F=[];N=48;H=33
    for j in range(H+1):
        v=j/H
        for i in range(N):
            t=i*tau/N
            a=(.035+.259*max(0,sin(pi*v))**.352)*(1+.046*sin(5*t+3*v)+.029*cos(13*t+41*v)+.017*sin(31*t+2*v))
            P.append((a*cos(t),.69*a*sin(t),.329*v+.019*sin(3*t)*sin(v*pi)))
            if j:
                q=(j-1)*N+i;f=(j-1)*N+(i+1)%N
                F.append((q,f,f+N,q+N))
    o=mesh('盐袋',P,F,bag,smooth=True);o.location=(x,y,z)
    o.rotation_euler=(r(-.084,.081),r(-.128,.136),r(-.62,.46));o.scale=(r(.89,1.23),r(.91,1.06),r(.925,1.07))
for j in range(4):
    for k in range(2):sack(-2.64+k*.466+r(-.044,.074),-1.87+r(-.048,.05),j*.257+.037)
# 原木屋面有错缝叠瓦，柱脚留出水印；灯笼吊索与门栓均有厚度。
for j in range(17):
    x=-3.594+.114*j
    for k in range(3):
        p=(x,-1.509-.281*k,2.299+.069*k+r(-.004,.01))
        o=box('檐瓦',p,(.112,.346,.046),stone,.018)
        o.rotation_euler=(r(-.32,-.228),.042*sin(x*13),r(-.055,.055))
for j in range(6):
    box('栈架',(-2.092-.182*j,-1.941,1.769),(.089,.623,.128),wood,.009).rotation_euler[0]=.51
for j in range(21):
    x=-2.347+j*.05
    if j%2==0:box('墙隙 · 木格',(x,-2.009,1.775),(.018,.038,.826),wood,.002)
for j in range(62):
    x=r(-3.53,-1.71);y=r(-1.846,-1.43)
    box('墙脚堆料',(x,y,.102),(.189,.164,r(.112,.332)),stone,.021).rotation_euler[2]=r(0,pi)
for i in range(83):
    x,y=r(-2.85,2.75),r(.64,2.3);length=r(.028,.103)
    o=mesh('湿叶',[(-length,0,.0),(0,-length*.395,0),(.003,0,.012),(length,0,.006),(0,length*.353,.004)],[(0,1,2),(2,1,3),(2,3,4),(0,2,4)],moss if i%3==0 else wood)
    o.location=(x,y,.009);o.rotation_euler[2]=r(0,tau)
def medium(label,kind):
    m=B.data.materials.new(label)
    if not m.node_tree:m.use_nodes=True
    tr=m.node_tree;tr.nodes.clear();out=tr.nodes.new('ShaderNodeOutputMaterial');out.location=(312,0)
    sh=tr.nodes.new('ShaderNode'+kind);tr.links.new(sh.outputs[0],out.inputs['Volume' if 'Volume' in kind else 'Surface'])
    return m,sh
flame,f=medium('烛光','Emission');f.inputs[0].default_value=(1,.372,.09,1);f.inputs[1].default_value=8.9
box('栈灯',(-2.431,-1.934,1.421),(.095,.102,.185),flame)
for z in (1.31,1.532):box('灯檐',(-2.431,-1.934,z),(.17,.158,.035),wood,.004)
for x in (-2.49,-2.372):box('灯骨',(x,-1.871,1.421),(.016,.016,.218),wood,.004)
fog,v=medium('渡口的冷雾','VolumeScatter')
v.inputs['Color'].default_value=(.679,.768,.906,1);v.inputs['Anisotropy'].default_value=.27
tree=fog.node_tree;tex=tree.nodes.new('ShaderNodeTexNoise');tex.location=(-570,0)
tex.inputs['Scale'].default_value=4.9;tex.inputs['Detail'].default_value=4.;tex.inputs['Roughness'].default_value=.773
ramp=tree.nodes.new('ShaderNodeValToRGB');ramp.location=(-312,0)
R=ramp.color_ramp;R.elements[0].position=.312;R.elements[0].color=(.025,.025,.025,1)
R.elements[1].position=.715;R.elements[1].color=(.297,.297,.297,1)
tree.links.new(tex.outputs[0],ramp.inputs[0]);tree.links.new(ramp.outputs[0],v.inputs['Density'])
mist=box('沿街的雾',(0,-3.86,2.39),(13.3,6.01,5.4),fog);mist.display_type='WIRE'
# 雨停后，檐下还有稀疏的滴水。各自有初始位置、速度和重力。
drip,sh=medium('檐滴反光','Emission');sh.inputs[0].default_value=(.611,.708,.832,1);sh.inputs[1].default_value=.754
def motes():
    pts=[];vel=[]
    for _ in range(210):
        x=r(-3.42,2.952);z=r(.14,2.93)
        pts.append((x,r(-2.42,-.684),z));vel.append((r(-.049,.008),r(-.026,.013),r(-1.31,-.54)))
    q=mesh('滴水 · 粒子',pts,[],drip)
    q.shape_key_add(name='初始位置')
    for frame in range(2,7):
        time=(frame-1)/24
        key=q.shape_key_add(name='滴下 · '+str(frame))
        for v,p,speed in zip(key.data,pts,vel):v.co=Vector(p)+Vector(speed)*time+Vector((0,0,-4.9*time*time))
        for t,amount in ((frame-1,0.),(frame,1.),(frame+1,0.)):
            key.value=amount;key.keyframe_insert(data_path='value',frame=t)
    nodes=B.data.node_groups.new('檐下雨滴 · 轻重与长短','GeometryNodeTree')
    nodes.interface.new_socket(name='粒子位置',in_out='INPUT',socket_type='NodeSocketGeometry')
    nodes.interface.new_socket(name='水滴',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def node(t,x,y):
        n=nodes.nodes.new(t);n.location=(x,y);return n
    L=nodes.links.new
    a=node('NodeGroupInput',-718,0);b=node('NodeGroupOutput',442,0)
    seed=node('GeometryNodeMeshIcoSphere',-715,-179);seed.inputs['Radius'].default_value=.0027
    seed.inputs['Subdivisions'].default_value=1
    color=node('GeometryNodeSetMaterial',-460,-159);color.inputs['Material'].default_value=drip
    L(seed.outputs[0],color.inputs[0])
    vary=node('FunctionNodeRandomValue',-397,-356);vary.data_type='FLOAT_VECTOR'
    vary.inputs[0].default_value=(.071,.071,.243);vary.inputs[1].default_value=(.405,.405,2.618)
    inst=node('GeometryNodeInstanceOnPoints',91,89)
    L(a.outputs[0],inst.inputs['Points']);L(color.outputs[0],inst.inputs['Instance']);L(vary.outputs[0],inst.inputs['Scale'])
    L(inst.outputs[0],b.inputs[0])
    q.modifiers.new('檐滴','NODES').node_group=nodes
motes()
shots=group('镜头与灯')
bulb('高窗',(1.91,-.83,3.63),291,1.32,(.783,.864,1.),(.11,0,1.23))
bulb('檐前',(-.34,2.87,3.19),202,1.859,(1.,.82,.689),(.16,0,1.08))
bulb('天光',(-2.83,-.49,4.15),249,2.634,(.719,.817,1.),(-.41,.23,1.15))
bulb('栈灯',(-2.42,-1.719,1.46),12,.095,(1.,.493,.157))
bulb('雾里的光',(3.47,-3.04,2.31),28,2.124,(.672,.779,.931))
bulb('檐间漏光',(.92,-.58,1.811),79,.658,(.935,.898,.824),(.54,.22,1.45))
bulb('冷天井',(-.11,2.93,1.981),64,2.6,(.68,.802,1.),(.35,.29,1.36))
S.world=B.data.worlds.new('阴天')
if not S.world.node_tree:S.world.use_nodes=True
bg=S.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.115,.144,.184,1);bg.inputs[1].default_value=.49
cam=obj('铺石上的低机位',B.data.cameras.new('定焦'),shots);S.camera=cam;cam.data.lens=56
cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=3.74
for frame,p,target in [(1,(.121,6.902,.652),(-.071,.0,1.085)),(6,(-.242,5.977,.855),(.124,.0,1.314))]:
    cam.location=p;face(cam,target);cam.data.dof.focus_distance=(cam.location-Vector(target)).length-.208
    for k in ('location','rotation_euler'):cam.keyframe_insert(data_path=k,frame=frame)
    cam.data.dof.keyframe_insert(data_path='focus_distance',frame=frame)
S.render.engine='CYCLES';S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG'
S.cycles.samples=80;S.cycles.max_bounces=5;S.cycles.volume_bounces=1;S.cycles.use_denoising=True
S.cycles.adaptive_threshold=.026;S.cycles.volume_step_rate=2.6
S.cycles.volume_max_steps=192
S.render.resolution_x=1920;S.render.resolution_y=1080
S.view_settings.exposure=-.25;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
prefs=B.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='METAL';prefs.get_devices()
for d in prefs.devices:d.use=d.type=='METAL'
S.cycles.device='GPU'
def finish():
    tree=B.data.node_groups.new('雾中亮部','CompositorNodeTree')
    S.compositing_node_group=tree
    tree.interface.new_socket(name='画面',in_out='OUTPUT',socket_type='NodeSocketColor')
    layers=tree.nodes.new('CompositorNodeRLayers');layers.scene=S;layers.location=(-366,0)
    gl=tree.nodes.new('CompositorNodeGlare');gl.location=(0,0)
    for socket in gl.inputs:
        if socket.type=='MENU':
            for token in (['FOG_GLOW','Fog Glow'] if socket.name=='Type' else ['HIGH','High']):
                try:socket.default_value=token;break
                except (TypeError,ValueError):pass
            print(socket.name,socket.default_value,flush=True)
    for key,value in [('Threshold',1.72),('Size',.337),('Strength',.171)]:
        if gl.inputs.get(key):gl.inputs[key].default_value=value
    out=tree.nodes.new('NodeGroupOutput');out.location=(339,0)
    tree.links.new(layers.outputs['Image'],gl.inputs[0]);tree.links.new(gl.outputs[0],out.inputs[0])
finish()
S.frame_set(1);B.context.view_layer.update()
for screen in B.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False
B.context.preferences.filepaths.save_version=0
S.render.filepath='//../校验/对稿/照面.png'
if '检查' in args:
    sys.path.insert(0,str(LAB/'源码'))
    from 照面检查 import check
    check(S,(mule,bird))
if '交付' in args:
    S.frame_set(1)
    S['镜头说明']='第 1 至 48 帧，相机推近，时间重映射将开始动作的六帧放慢。源模型保留链接，勿单独移动本文件。'
    for lib in B.data.libraries:lib.filepath='//'+Path(lib.filepath).name
    S.timeline_markers.new('全身与足爪',frame=1);S.timeline_markers.new('手与檀珠',frame=24);S.timeline_markers.new('视线相接',frame=48)
    B.ops.wm.save_as_mainfile(filepath=str(LAB/'模型/照面.blend'),compress=True,relative_remap=False)
for data in args:
    if '/' not in data:continue
    label,frame,width,quality=data.split('/')
    S.frame_set(int(frame));S.render.resolution_x=int(width);S.render.resolution_y=int(width)*9//16;S.cycles.samples=int(quality)
    S.render.filepath=str(LAB/'校验/对稿'/(label+'.png'));B.ops.render.render(write_still=True)
if '丈量' in args:
    import numpy as np
    from bpy_extras.object_utils import world_to_camera_view
    for n in (1,48):
        S.frame_set(n);B.context.view_layer.update()
        dg=B.context.evaluated_depsgraph_get()
        for arm in (mule,bird):
            if n==1:print(arm.name,'身高标记',[(p.name,list(round(x,2) for x in p.head))for p in list(arm.pose.bones)[:6]],flush=True)
            for q in arm.users_collection[0].objects:
                if not any(t in q.name for t in ('足爪','驴首 ·','秃鹳 ·','喙 ·','麻履','领羽 · 灰背')):continue
                e=q.evaluated_get(dg);v=np.empty(len(e.data.vertices)*3,'f');e.data.vertices.foreach_get('co',v)
                w=np.array(e.matrix_world)
                pts=v.reshape(-1,3)@w[:3,:3].T+w[:3,3];foot=any(t in q.name for t in ('足爪','麻履'))
                def screen(pt):
                    m=world_to_camera_view(S,cam,Vector(pt))
                    return [round(m.x*800),round((1-m.y)*450)]
                if foot:
                    print(n,q.name,'离地',round(pts[:,2].min(),4),screen(pts[pts[:,2].argmin()]))
                else:
                    print(n,q.name,'左右顶底',[screen(pts[i]) for i in (pts[:,0].argmax(),pts[:,0].argmin(),pts[:,2].argmax(),pts[:,2].argmin())])
