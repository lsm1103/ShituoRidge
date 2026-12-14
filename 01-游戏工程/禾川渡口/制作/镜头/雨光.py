"""《第九声》实景照明。坐标清单沿用游戏的右、上、前，进入 Blender 时统一换轴。"""
import bpy, math, os, json, random
from mathutils import Vector
from pathlib import Path
import numpy as np
from 雨材 import Graph,wire,finish,flowing

def pos(p):return Vector((p[0],p[2],p[1]))

def sky(scene,ridge,resources):
    t=scene.world.node_tree
    g=Graph(t)
    scene.world.name='雨霁天光' if ridge else '暮江落日'
    bg=t.nodes.get('Background')
    # 原工程的纯天光探针，不含地景。取天顶半球的加权照度，让两份探针可用统一曝光。
    im=bpy.data.images.load(str(resources/'Ward'/('Front.hdr' if ridge else 'Evening.hdr')),check_existing=True)
    a=np.empty(len(im.pixels),'f4');im.pixels.foreach_get(a)
    colors=a.reshape(im.size[1],im.size[0],4)[im.size[1]//2:,:,:3]
    k=np.sin(np.linspace(0,math.pi,len(colors)))
    mean=np.average(colors.mean(1),axis=0,weights=k)
    strength=(1.815 if ridge else 1.166)/max(.0001,.299*mean[0]+.587*mean[1]+.114*mean[2])
    print('天空探针',im.name,'天光均值',mean,'照度系数',strength,flush=True)
    tc=g.node('ShaderNodeTexCoord','场景方向')
    turn=g.node('ShaderNodeMapping','雨云方位',{'Vector':tc.outputs['Generated'],'Rotation':(0.,0.,.48 if ridge else 1.86)})
    tex=g.node('ShaderNodeTexEnvironment','天空采光',{'Vector':turn.outputs[0]});tex.image=im
    col=g.node('ShaderNodeHueSaturation','退色的云层',{'Saturation':.552 if ridge else .473,'Color':tex.outputs[0]}).outputs[0]
    col=g.color(col,(.946,.993,1.) if ridge else (.944,1.014,1.026))
    path=g.node('ShaderNodeLightPath')
    # 实际的球面方向场，低处浓云遮光，风把较高处的阴云吹散。只影响远天。
    place=g.vec('MULTIPLY',turn.outputs[0],(2.741,3.261,5.926))
    layer=g.noise(flowing(g,place,(-.0063,.0014,0)),2.442,5.92,.641,.34,'远处铅云')
    storm=g.remap(layer,.321,.668,.098,1.756)
    base=g.mix('MIX',.273,col,g.color(col,(.521,.661,.744)))
    visible=g.color(base,storm)
    if ridge:
        # 山口朝西北。一条破开的云边同时照亮天空与湿石，方向用世界空间固定。
        dir=tc.outputs['Generated']
        hole=g.remap(g.vec('DOT_PRODUCT',dir,(-.456,.85,.268)),.926,.998,0.,1.)
        opening=g.op('MULTIPLY',g.op('MULTIPLY',hole,hole),g.remap(layer,.405,.675,.14,1.62))
        grey=g.color(visible,(.673,.746,.86))
        visible=g.mix('ADD',opening,grey,(2.316,1.923,1.42,1))
        col=g.mix('MIX',g.op('MULTIPLY',path.outputs['Is Glossy Ray'],.421),col,visible)
    else:
        # 顺河口方位的一小片暖色薄云，周围保持暮蓝。改变相机后透视方向也会变化。
        dir=tc.outputs['Generated']
        elevation=g.vec('DOT_PRODUCT',dir,(0,0,1))
        horizon=g.remap(elevation,.003,.357,.98,.021)
        band=g.op('MULTIPLY',horizon,g.remap(layer,.347,.647,.147,.918))
        above=g.color(visible,(.417,.571,.796))
        visible=g.mix('MIX',band,above,g.color(visible,(1.67,.882,.436)))
        # 桥上游留一线晚霞，亮带随着高云破开。水面反射采用同一个球面方向。
        sunset=g.remap(g.vec('DOT_PRODUCT',dir,(-.322,.932,.166)),.823,.998,.0,1.)
        breakage=g.remap(layer,.412,.618,.04,1.78)
        gap=g.op('MULTIPLY',g.remap(elevation,.091,.341,1.,.0),g.op('MULTIPLY',breakage,sunset))
        visible=g.mix('ADD',gap,visible,(.984,.365,.082,1))
        col=g.mix('MIX',g.op('MULTIPLY',path.outputs['Is Glossy Ray'],.472),col,visible)
    col=g.mix('MIX',path.outputs['Is Camera Ray'],col,visible)
    wire(t,bg.inputs['Color'],col)
    wire(t,bg.inputs['Strength'],g.remap(path.outputs['Is Camera Ray'],0,1,strength,strength*(.476 if ridge else .747)))
    g.pack()

def vapor(collection,name,center,radii,density,anisotropy=.32,moving=False):
    # 法向朝外、封闭的体积边界；椭球边缘按半径平滑归零，体内用三维噪声控制局部湿度。
    m=bpy.data.meshes.new(name)
    m.from_pydata([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],[],
                  [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    o=bpy.data.objects.new(name,m);collection.objects.link(o)
    o.location=pos(center);o.scale=pos(radii);o.display_type='WIRE';o.hide_set(True)
    mat=bpy.data.materials.new(name);m.materials.append(mat)
    if not mat.node_tree:mat.use_nodes=True
    t=mat.node_tree;t.nodes.clear();g=Graph(t)
    if moving:
        tex=g.node('ShaderNodeTexCoord')
        distance=g.vec('DISTANCE',tex.outputs['Generated'],(.5,.5,.5))
        edge=g.remap(distance,.083,.489,1.,0.)
        p=g.node('ShaderNodeNewGeometry').outputs['Position']
        drift=flowing(g,p,(-.223,.134,-.081))
        scale=5.4/max(radii)
        noise=g.noise(g.vec('MULTIPLY',drift,(1,1,1.71)),scale,3.7,.622,.25,'岚气')
        density=g.op('MULTIPLY',g.op('MULTIPLY',edge,edge),g.remap(noise,.235,.71,.003*density,1.71*density))
    elif hasattr(mat.cycles,'homogeneous_volume'):
        mat.cycles.homogeneous_volume=True
    scattering=g.node('ShaderNodeVolumeScatter','雾滴散射',{'Color':(.804,.904,.962,1),'Density':density,'Anisotropy':anisotropy})
    out=g.node('ShaderNodeOutputMaterial')
    wire(t,out.inputs['Volume'],scattering.outputs[0]);g.pack()
    return o

def tea_steam(group):
    # 与檐下.py 第四开间的茶案使用同一组尺寸，茶壶沿屋檐方向伸出 373.5 毫米。
    a=1.42
    u=2.313+.149-.3735
    w=-1.226-.032
    x=35.356+u*math.cos(a)+w*math.sin(a)
    y=11.021+.848+.496
    z=72.73+w*math.cos(a)-u*math.sin(a)
    obj=vapor(group,'壶口茶烟',(x-.018,y+.222,z+.04),(.146,.223,.16),.001,.18)
    obj['壶嘴中心']=(x,y,z)
    mat=obj.active_material
    if hasattr(mat.cycles,'homogeneous_volume'):
        mat.cycles.homogeneous_volume=False
    if hasattr(mat.cycles,'volume_step_rate'):
        mat.cycles.volume_step_rate=.28
    t=mat.node_tree;t.nodes.clear();g=Graph(t)
    field=g.vec('SUBTRACT',g.node('ShaderNodeNewGeometry').outputs['Position'],(x,z,y))
    h=g.vec('DOT_PRODUCT',field,(0,0,1))
    rising=flowing(g,field,(.012,-.032,-.24))
    # 弱风吹向廊外，随高度增加允许气流摆动。壶口处位置固定。
    n1=g.noise(rising,6.83,2.81,.523,.27,'热流中心')
    n2=g.noise(g.vec('ADD',rising,(2.93,1.81,4.22)),5.92,2.39,.558,.28,'茶烟随风')
    lean=g.node('ShaderNodeCombineXYZ','背风侧散开',{
        'X':g.op('MULTIPLY',h,g.remap(n1,.261,.739,-.211,.116)),
        'Y':g.op('MULTIPLY',h,g.remap(n2,.257,.743,-.063,.264)),
        'Z':h}).outputs[0]
    radius=g.remap(h,0,.44,.014,.097)
    r=g.op('DIVIDE',g.vec('DISTANCE',field,lean),radius)
    core=g.remap(r,.09,1,1,0)
    plume=g.noise(g.vec('MULTIPLY',rising,(1.,1.,.84)),23.1,3.8,.548,.36,'水汽凝结')
    fade=g.op('MULTIPLY',g.remap(h,.003,.042,0,1),g.remap(h,.014,.413,1,0))
    cloud=g.op('MULTIPLY',g.op('MULTIPLY',core,g.remap(plume,.304,.691,.086,1.27)),g.op('MULTIPLY',fade,fade))
    d=g.op('MULTIPLY',cloud,9.45)
    steam=g.node('ShaderNodeVolumePrincipled','壶口逆光热气',{'Color':(.833,.822,.746,1),'Density':d,
                     'Anisotropy':.164,'Emission Color':(.844,.79,.665,1),'Emission Strength':g.op('MULTIPLY',d,.25)})
    output=g.node('ShaderNodeOutputMaterial')
    wire(t,output.inputs['Volume'],steam.outputs[0]);g.pack()
    return obj

def embers(group,p):
    x,y,z=p
    obj=vapor(group,'铜门 · 炭火',(x,y+1.462,z),(.491,.466,.491),.001,.184)
    if hasattr(obj.active_material.cycles,'homogeneous_volume'):
        obj.active_material.cycles.homogeneous_volume=False
    t=obj.active_material.node_tree;t.nodes.clear();g=Graph(t)
    uv=g.node('ShaderNodeTexCoord').outputs['Generated']
    height=g.vec('DOT_PRODUCT',uv,(0,0,1))
    center=g.vec('SUBTRACT',uv,(.5,.5,.01))
    coord=g.node('ShaderNodeNewGeometry').outputs['Position']
    rise=flowing(g,coord,(.262,-.087,-1.284))
    field=g.vec('MULTIPLY',rise,(1,1,.672))
    coarse=g.noise(field,4.141,2.91,.561,.371,'上涌火舌')
    fine=g.noise(field,14.811,3.13,.633,.27,'二次涡流')
    radial=g.vec('DISTANCE',g.vec('MULTIPLY',center,(1.,1.,.421)),(0.,0.,0.))
    local=g.op('ADD',g.op('MULTIPLY',coarse,.87),g.op('MULTIPLY',fine,.38))
    heat=g.op('SUBTRACT',local,g.op('ADD',g.op('MULTIPLY',radial,1.041),g.op('MULTIPLY',height,.259)))
    envelope=g.op('MULTIPLY',g.remap(height,.026,.128,0,1),g.remap(radial,.345,.466,1,0))
    glow=g.op('MULTIPLY',envelope,g.remap(heat,.257,.593,0,22.4))
    # 三个发光通道各自随热度变化。5.2 的体积优化不接受旧版混色节点。
    col=g.node('ShaderNodeCombineXYZ','赤焰与金焰',{'X':1.,'Y':g.remap(heat,.281,.716,.059,.697),'Z':g.remap(heat,.417,.724,.002,.173)}).outputs[0]
    cloud=g.node('ShaderNodeVolumePrincipled','火盆中的发光气体',{'Color':(.342,.187,.078,1),'Density':g.op('MULTIPLY',.028,glow),'Emission Color':col,'Emission Strength':glow})
    out=g.node('ShaderNodeOutputMaterial')
    wire(t,out.inputs['Volume'],cloud.outputs[0]);g.pack()

def air(scene,ridge):
    group=bpy.data.collections.new('七 · 谷雾与水汽');scene.collection.children.link(group)
    if ridge:
        vapor(group,'雨后空气',(0,12,65),(199,85,174),.00143,.221)
        # 留一道山腰以上的通透视线。低云沿溪床走，不能把跨谷几道山脊连成亮墙。
        vapor(group,'溪谷下的云带',(-31,-18.41,48),(39,12.84,39),.032,.245,True)
        vapor(group,'岭间断云',(-66,6.41,128),(73,10.91,81),.0139,.368,True)
        vapor(group,'对岸腰云',(-52.13,-5.79,38),(51,4.93,29),.0391,.271,True)
        vapor(group,'破云处的水汽',(-17.6,5.11,40.36),(28.74,18.6,17.67),.00491,.326,True)
        vapor(group,'远峦下的薄雾',(-127.31,16.72,216.9),(101.38,7.71,36.15),.0153,.284,True)
        vapor(group,'涧底水雾',(-2.04,1.18,46.51),(4.41,3.72,3.93),.315,.237,True)
        vapor(group,'跌水第一折',(.823,11.28,92.46),(6.2,3.392,4.37),.391,.287,True)
        vapor(group,'跌水第二折',(-.783,.07,88.843),(7.41,5.821,5.816),.51,.216,True)
        vapor(group,'天井潮气',(36.5,18.8,144.1),(16.5,19.2,18),.0079,.267,True)
        vapor(group,'泉眼飞雾',(40.469,9.193,146.433),(4.39,2.15,4.71),.278,.293,True)
        tea_steam(group)
        braziers=[o for o in scene.objects if o.get('火盆')]
        assert len(braziers)==3,('火盆位置不全',len(braziers))
        for item in braziers:
            xyz=item.location
            embers(group,(xyz.x,xyz.z-1.476,xyz.y))
    else:
        vapor(group,'禾川暮霭',(0,4,30),(155,108,178),.00231,.218)
        vapor(group,'江雾横桥',(23.71,1.37,54.61),(64,5.362,31.54),.056,.316,True)
        vapor(group,'空山烟雨',(9.21,12.4,85.31),(82,16.11,42.31),.0283,.253,True)
        vapor(group,'水碓蒸沫',(15.66,.193,19.13),(3.27,1.77,3.09),.456,.244,True)

def light(rigs,label,at,energy,clr,target=None,size=.3,rect=None):
    l=bpy.data.lights.new(label,'AREA' if target is not None else 'POINT')
    o=bpy.data.objects.new(label,l);rigs.objects.link(o);o.location=pos(at)
    l.color=clr;l.energy=energy
    if target is not None:
        o.rotation_euler=(pos(target)-o.location).to_track_quat('-Z','Y').to_euler()
        l.shape='DISK' if rect is None else 'RECTANGLE';l.size=size
        if rect is not None:l.size_y=rect
    else:l.shadow_soft_size=size
    return o

def setlights(scene,rigs,ridge,resources):
    def crevice(name,at,to,power,angle,color):
        lamp=bpy.data.lights.new(name,'SPOT')
        obj=bpy.data.objects.new(name,lamp);rigs.objects.link(obj);obj.location=pos(at)
        obj.rotation_euler=(pos(to)-obj.location).to_track_quat('-Z','Y').to_euler()
        lamp.energy=power;lamp.color=color
        lamp.spot_size=math.radians(angle);lamp.spot_blend=.696;lamp.shadow_soft_size=.27
    sun=bpy.data.objects['暮光']
    sun.data.energy=2.74 if ridge else 1.83
    sun.data.color=(1.,.917,.783) if ridge else (1.,.683,.393)
    sun.data.angle=math.radians(6.6 if ridge else 5.67)
    sun.rotation_euler=Vector((.605,-.63,-.911) if ridge else (-.74,-.974,-.631)).to_track_quat('-Z','Y').to_euler()
    for l in bpy.data.lights:
        if l.type=='POINT':
            l.color=(1,.358,.079);l.shadow_soft_size=.321;l.energy*=.812 if ridge else 1.085
    if ridge:
        data=json.loads((Path(os.environ.get('STL_SCAPE',resources/'Scape'))/'Echo.json').read_text())
        for i in range(8):
            loc=data['sites'][3*i:3*i+3]
            a=light(rigs,'引灯·第'+str(i+1)+'盏',loc,81,(1.,.334,.066),size=.193)
            for frame in range(1,1035,7):
                a.data.energy=68.5+6.65*math.sin(frame*.249+i*7)+4.32*math.sin(frame*.122+i*3.1)
                a.data.keyframe_insert('energy',frame=frame)
        light(rigs,'飞泉落照',(40.52,22.74,147.32),2823,(.74,.913,1),(32.4,8.8,141.8),4.23)
        light(rigs,'楼下水光',(25.73,10.11,129.94),332,(.487,.683,.754),(21.07,13.544,133.28),4.431)
        light(rigs,'大天窗',(36.11,34.13,130),8953,(.67,.868,1),(30.16,9.7,136.91),6.87)
        light(rigs,'水光映钟',(33.51,11.73,127.13),1322,(.464,.666,.761),(28.5,14.43,140.71),11.67)
        light(rigs,'暗河垂光',(33.76,15.57,114.85),3202,(.426,.66,.816),(26,9,128),9.1)
        light(rigs,'窄隙回光',(25.7,13,114.7),110,(.441,.623,.733),(28.5,11.8,118.5),4.2)
        light(rigs,'洞口漏天',(30.56,18.17,101),998,(.51,.674,.836),(28.14,9,106),6.21)
        light(rigs,'铜门漫返',(28.3,18.4,86),1360,(.512,.685,.856),(29.01,14,93.5),6.4)
        # 转进门内后，灯笼一侧反出暖铜，山谷方向保留一线冷光。光源固定在门廊里。
        light(rigs,'铺首 · 檐口反光',(30.032,16.382,95.618),48,(1.,.626,.338),(31.027,15.511,95.158),1.007,.643)
        light(rigs,'铺首 · 山雾天光',(30.463,15.931,93.79),32,(.631,.826,1.),(31.027,15.511,95.158),.757,1.161)
        light(rigs,'松亭 · 斜照',(3.27,9.424,72.34),106,(1,.818,.679),(1.11,8.472,74.23),3.85,1.756)
        light(rigs,'峡口天光',(-6.62,19.13,10.51),3152,(.734,.86,1.),(0,0,1.42),17.47)
        light(rigs,'松鳞返照',(-1.871,4.324,-4.274),162,(1.,.886,.677),(-4.67,2.046,-.67),3.872)
        light(rigs,'檐外天光',(25.8,16.51,65.09),1923,(.818,.899,1.),(34.91,12.985,72.19),8.727)
        light(rigs,'茶火回光',(32.046,13.264,69.672),136,(1,.584,.247),(34.423,12.23,70.19),3.16,1.171)
        light(rigs,'楼顶漏光',(33.892,22.636,71.163),1756,(.791,.88,.971),(27.141,10.76,64.734),4.6)
        # 雨隙落光在真实空气、树与石壁中散射、投影。画面内没有贴片光柱。
        for x,y,z,d,a,w in [(-37,33,51,0,9.41,497212),(-42,31,54,-9,5.8,326412),(-33,33,48,3,3.43,158063),(-30,37,61,1.6,7.7,112684)]:
            crevice('山雨 · 云隙',(x,y,z),(d,-7.8,z-18),w,a,(1.,.882,.657))
        # 这束光掠过木枋外侧，钟肩受光，钟腹仍吃从水面弹回的青绿散射。
        crevice('天井 · 钟肩',(38.2,20.9,141.7),(30.94,15.83,143.27),5489,14.25,(.827,.926,1.))
        for dx,deg,power in ((0.,11,8697),(-1.18,6.73,5775),(1.,3.96,3571)):
            crevice('天井 · 斜照',(39.34+dx,21.974,146.238),(27.3+dx,10.11,133.86),power,deg,(.816,.939,1.))
        light(rigs,'二楼烛影',(22.13,15.42,135.31),324,(1.,.383,.093),(25.77,13.64,136.77),4.14,1.45)
        for p in [(23.31,17.94,121),(27.64,17.69,141.91),(32.68,17.36,141.67)]:
            light(rigs,'梁上余火',p,141,(1,.406,.124),size=1.86)
        bell=bpy.data.objects.get('听泉·九响铜钟')
        if bell:
            pivot=pos(data['pivot'])
            axle=bpy.data.objects.new('九响铜钟·钟轴',None);axle.location=pivot;rigs.objects.link(axle)
            bell.parent=axle;bell.location=-pivot
            for f in range(855,1034):
                q=(f-855)/24
                # 两个引擎的高轴和纵深轴互换，绕横轴的转角也要反号。
                axle.rotation_euler.x=-math.radians(6.11)*math.exp(-.31*q)*math.sin(q*2.37)
                axle.keyframe_insert('rotation_euler',index=0,frame=f)
    else:
        light(rigs,'江面还光',(18.21,10.16,27.34),2684,(.656,.856,1.),(1,3.41,22.43),21.47)
        light(rigs,'照碓',(9.916,7.95,13.68),861,(.667,.821,1.),(14.6,3.29,20.4),6.71)
        light(rigs,'照船',(12.01,4.274,18.16),547,(.609,.796,1.),(5.91,1.51,24.18),8.748)
        # 从舷外较高处柔和返光。低矮的灯面在侧看时会让河面出现一道笔直的明暗交界。
        light(rigs,'船底散射',(6.316,3.46,16.47),89,(.592,.703,.767),(6.51,.462,21.87),6.73,2.63)
        for title,power,at in [('篷灯透光',54,(.912,1.968,-1.306)),('艏灯水影',68,(.436,2.226,-3.967))]:
            lamp=light(rigs,title,at,power,(1.,.398,.073),size=.238)
            lamp.parent=bpy.data.objects['渡船']
        # 编辑时保留绑定姿势，演员动作在实机演出，纯风景分镜只显示环境。
        for c in scene.collection.children:
            if c.name.startswith('四 · 角色'):c.hide_render=True

def compose(scene):
    t=bpy.data.node_groups.new('雨霁 · 微光与冷暖','CompositorNodeTree')
    scene.compositing_node_group=t
    t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    g=Graph(t)
    rl=g.node('CompositorNodeRLayers','实景光照');rl.scene=scene
    glare=g.node('CompositorNodeGlare','湿空气的轻微泛光',{'Image':rl.outputs['Image'],'Type':'Fog Glow','Quality':'High',
           'Threshold':2.16,'Smoothness':.267,'Strength':.147,'Saturation':.86,'Size':.67})
    color=g.node('CompositorNodeHueSat','保留山石冷色与灯火暖色',{'Image':glare.outputs['Image'],'Saturation':1.066})
    out=g.node('NodeGroupOutput','交片')
    wire(t,out.inputs[0],color.outputs[0]);g.pack()
    scene.render.use_compositing=True
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=-.162

def decorate(scene,brush,rigs,ridge,resources):
    c=scene.cycles;c.samples=48;c.use_adaptive_sampling=True;c.adaptive_threshold=.027
    c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=2;c.transmission_bounces=3
    c.transparent_max_bounces=14;c.volume_bounces=0;c.volume_step_rate=3.1;c.volume_max_steps=72
    c.sample_clamp_indirect=3.7;c.use_denoising=True
    sky(scene,ridge,resources)
    finish(brush,resources,ridge)
    setlights(scene,rigs,ridge,resources)
    air(scene,ridge)
    from 飞珠 import install
    install(scene,ridge)
    from 山风 import install as gusts
    gusts(scene)
    compose(scene)

