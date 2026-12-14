"""Blender 后台建模与取景。按原骨架的世界矩阵解出每根编辑骨局部姿势。"""
import bpy, numpy as np, sys, math, json, bmesh
from mathutils import Matrix,Vector,Quaternion
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from 角色库 import *
import 织物
from 实测 import frames, TEST
args=sys.argv[sys.argv.index('--')+1:]
materials={}
scene=None
def collection(name):
    c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
def obj(name,data,col):
    o=bpy.data.objects.new(name,data);col.objects.link(o);return o
def nodes(m):
    if not m.node_tree:m.use_nodes=True
    return m.node_tree.nodes,m.node_tree.links
def pigment(key):
    if key in materials:return materials[key]
    title={'Linen':'纺麻','Mane':'鬃','Fur':'绒毛','Skin':'皮肤','Face':'面部','Cord':'麻绳','Hair':'青丝','Mouth':'口腔','Nail':'指甲','Stitch':'缝线','Brow':'眉睫','Horn':'角质','Glint':'眼神光','Eye':'眼白','Iris':'虹膜','Lid':'眼周','InnerEar':'耳绒','Straw':'竹篾','Shoe':'布鞋','Silk':'提花','Leather':'皮革','Copper':'磨铜','Gold':'鎏铜','Gloss':'釉质','Whisker':'须毛','Wet':'湿布','Lamp':'油灯','Feather':'羽','Paper':'桑皮纸','Wood':'旧木','Onyx':'乌木','Tooth':'牙','Neck':'颈纹','Fleck':'绣线'}.get(key,key)
    mat=bpy.data.materials.new(title)
    nd,lk=nodes(mat);bs=nd.get('Principled BSDF')
    def node(ty,x,y):
        p=nd.new('ShaderNode'+ty);p.location=(x,y);return p
    col=node('VertexColor',-1140,365);col.layer_name='染色'
    cr=col.outputs['Color']
    rough=.591;metal=0
    silk=key in ('Linen','Silk','Shoe','Wet','Straw','Cord','Leather','Paper','Fleck')
    hair=key in ('Fur','Hair','Brow','InnerEar','Mane','Whisker','Feather','Lid')
    skin=key in ('Skin','Face','Horn','Neck')
    glass=key in ('Gloss','Iris','Glint','Eye','Nail','Onyx')
    if key in ('FaceA','FaceB'):
        skin=True
        regions=node('TexImage',-1560,861)
        regions.image=bpy.data.images.load(str(LAB/'原材'/('人面甲.png' if key=='FaceA' else '人面乙.png')),check_existing=True)
        alpha=node('MixRGB',-1160,789)
        lk.new(col.outputs['Alpha'],alpha.inputs[0])
        lk.new(cr,alpha.inputs[1]);lk.new(regions.outputs[0],alpha.inputs[2])
        cr=alpha.outputs[0]
    if silk or hair or skin or key in ('Copper','Gold','Wood','Tooth','IronOxide'):
        tc=node('TexCoord',-1560,0)
        noise=node('TexNoise',-1160,-60);noise.inputs['Scale'].default_value=107 if skin else 58 if silk else 38
        noise.inputs['Detail'].default_value=3;noise.inputs['Roughness'].default_value=.685
        lk.new(tc.outputs['Object'],noise.inputs['Vector'])
        micro=node('TexNoise',-1120,-365);micro.inputs['Scale'].default_value=980 if skin else 625
        micro.inputs['Detail'].default_value=2
        lk.new(tc.outputs['Object'],micro.inputs['Vector'])
        ramp=node('ValToRGB',-863,113);ramp.color_ramp.elements[0].position=.244;ramp.color_ramp.elements[1].position=.75
        lo=.52 if silk else .744 if skin else .667
        if key in ['Copper','Gold']:lo=.34
        ramp.color_ramp.elements[0].color=(lo*.92,lo*.94,lo,1)
        ramp.color_ramp.elements[1].color=(1.21,1.16,1.11,1)
        lk.new(noise.outputs[0],ramp.inputs[0])
        mix=node('MixRGB',-541,285);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.93
        lk.new(cr,mix.inputs[1]);lk.new(ramp.outputs[0],mix.inputs[2]);cr=mix.outputs[0]
        h=micro.outputs['Fac']
        if silk:
            waves=[]
            for i in range(2):
                wav=node('TexWave',-1490,-750-390*i);wav.wave_type='BANDS';wav.bands_direction='XY'[i]
                wav.inputs['Scale'].default_value=49 if i==0 else 61;wav.inputs['Distortion'].default_value=1.8
                wav.inputs['Detail'].default_value=2
                lk.new(tc.outputs['UV'],wav.inputs['Vector']);waves.append(wav.outputs['Fac'])
            weave=node('Math',-973,-748);weave.operation='MULTIPLY'
            for i in range(2):lk.new(waves[i],weave.inputs[i])
            height=node('MixRGB',-701,-479);height.inputs[0].default_value=.48
            lk.new(weave.outputs[0],height.inputs[1]);lk.new(h,height.inputs[2]);h=height.outputs[0]
        if key in ('Linen','Wet','Silk','Shoe','Cord','Leather'):
            brocade=key=='Silk'
            swatch=node('TexImage',-1070,-1550)
            swatch.image=bpy.data.images.load(str(LAB/'原材'/('织锦.png' if brocade else '旧麻.png')),check_existing=True)
            tone=node('RGBToBW',-750,-1440)
            lk.new(swatch.outputs[0],tone.inputs[0])
            mult=node('Math',-553,-1360);mult.operation='MULTIPLY'
            mult.inputs[1].default_value=6 if brocade else 4.31
            lk.new(tone.outputs[0],mult.inputs[0])
            tex=node('MixRGB',-285,-1100);tex.blend_type='MULTIPLY'
            tex.inputs[0].default_value=.71 if brocade else .598
            lk.new(cr,tex.inputs[1]);lk.new(mult.outputs[0],tex.inputs[2]);cr=tex.outputs[0]
            if brocade:
                deco=node('MixRGB',-113,-870);deco.blend_type='ADD';deco.inputs[0].default_value=.582
                lk.new(cr,deco.inputs[1]);lk.new(swatch.outputs[0],deco.inputs[2]);cr=deco.outputs[0]
            thread=node('MixRGB',-470,-685);thread.inputs[0].default_value=.671
            lk.new(h,thread.inputs[1]);lk.new(mult.outputs[0],thread.inputs[2]);h=thread.outputs[0]
        bump1=node('Bump',-353,-302)
        bump1.inputs['Distance'].default_value=.00108 if silk else .00034 if skin else .00059
        bump1.inputs['Strength'].default_value=.54 if silk else .306 if skin else .39
        lk.new(h,bump1.inputs['Height']);lk.new(bump1.outputs[0],bs.inputs['Normal'])
    lk.new(cr,bs.inputs['Base Color'])
    if silk:rough=.782;bs.inputs['Sheen Weight'].default_value=.18
    if skin:
        bs.inputs['Subsurface Weight'].default_value=.074
        bs.inputs['Subsurface Scale'].default_value=.004
        rough=.602 if key in ('Skin','Neck') else .553
    if hair:rough=.553;bs.inputs['Sheen Weight'].default_value=.103
    if glass:rough=.164 if key not in ['Nail','Onyx'] else .36
    if key=='Eye' and globals().get('role_idx',0) not in (0,2):
        rough=.311
        bs.inputs['Specular IOR Level'].default_value=.166
    if key in ('Copper','Gold','IronOxide','Fleck'):metal=.736;rough=.397
    if key=='Wet':rough=.342
    if key in ('Lamp','Glint'):
        lk.new(cr,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=1.77 if key=='Glint' else 3.2
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if key in ('Hair','Mane','Brow','Whisker','Lid','Feather','InnerEar','Fur'):
        bs.inputs['Specular IOR Level'].default_value=.155
        bs.inputs['Sheen Weight'].default_value=.036
        bs.inputs['Roughness'].default_value=.599
    if 'tc' in locals():
        frozen=node('Attribute',-2070,-245);frozen.attribute_name='裁片坐标'
        for ln in list(tc.outputs['Object'].links):lk.new(frozen.outputs['Vector'],ln.to_socket)
        织物.finish(mat,bs,key,cr,frozen.outputs['Vector'])
        织物.beasts(mat,bs,key,role_idx,frozen.outputs['Vector'])
    mat['类别']=key
    materials[key]=mat
    return mat

C=Matrix(((-1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))
T=Matrix(((1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))
def armature(a,col):
    arm=bpy.data.armatures.new(a.name+' · 骨架')
    o=obj(a.name,arm,col)
    bpy.context.view_layer.objects.active=o;o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    rest=[];labels=[];parents=[];bones=[]
    for i,n in enumerate(rig.nodes):
        x,y,z,w=n.get('rotation',[0,0,0,1])
        rot=Quaternion((w,x,y,z))
        loc=Vector(n.get('translation',(0,0,0)))
        M=C@Matrix.LocRotScale(loc,rot,None)@C
        par=rig.parents[i]
        rest.append(rest[par]@M if par>=0 else M)
        labels.append(n['name']);parents.append(par)
    for label,parent,head,tail in a.extra:
        labels.append(label);parents.append(parent);rest.append(Matrix.Translation(T@Vector(head)))
    for i,w in enumerate(rest):
        b=arm.edit_bones.new(labels[i]);b.head=w.translation
        if i>=26:b.tail=T@Vector(a.extra[i-26][3])
        elif i in (0,1,2,3,4,5,7,8,9,11,12,13,14,16,17,18,20,21,22,23):b.tail=rest[i+1].translation
        elif i in (10,19):b.tail=b.head+Vector((.031 if i==19 else -.031,.074,-.064))
        else:b.tail=b.head+Vector((0,0,.037))
        if parents[i]>=0:b.parent=bones[parents[i]]
        b.use_deform=True;bones.append(b)
    bpy.ops.object.mode_set(mode='OBJECT');arm.display_type='STICK'
    width,depth={0:(.902,.959),1:(.893,.945),3:(.902,.95),4:(.957,.97),7:(.925,.948),8:(.936,.954),11:(.914,.943),15:(.924,.944),16:(.935,.975)}.get(a.idx,(1.,1.))
    o.scale=(a.scale*width,a.scale*depth,a.scale)
    o.rotation_mode='QUATERNION'
    o['身份']=a.name;o['换装']='在大纲视图保持〇开启，再任选一套衣装，打开它的显示器与相机。'
    return o,rest,labels,parents

def mesh(part,arm,labels,col):
    data=bpy.data.meshes.new(part.name)
    coords=np.array(part.verts,dtype='f')[:,[0,2,1]]
    n=len(coords);assert np.isfinite(coords).all() and n>0
    faces=[];mats=[]
    # 从规则曲面的两枚三角面还原四边面。手工轮廓仍保留原分片。
    for mat,tri in part.tri.items():
        if not tri:continue
        data.materials.append(pigment(mat))
        i=0;j=len(data.materials)-1
        while i<len(tri):
            a,b,c=tri[i:i+3]
            if i+5<len(tri) and b==a+1 and tri[i+3]==b and tri[i+5]==c and tri[i+4]==c+1 and c>b:
                faces.append((a,c,c+1,b));i+=6
            elif i+5<len(tri) and c==a+1 and tri[i+3]==c and tri[i+4]==b and tri[i+5]==b+1 and b>c:
                faces.append((a,c,b+1,b));i+=6
            elif i+5<len(tri) and tri[i+3]==a and tri[i+4]==c and mat.startswith("Face"):
                faces.append((a,tri[i+5],c,b));i+=6
            else:faces.append((a,c,b));i+=3
            mats.append(j)
    data.from_pydata(coords.tolist(),[],faces);data.update()
    data.polygons.foreach_set('material_index',np.array(mats,'i'))
    data.polygons.foreach_set('use_smooth',np.ones(len(faces),np.bool_))
    loops=np.empty(len(data.loops),'i');data.loops.foreach_get('vertex_index',loops)
    uv=data.uv_layers.new(name='纹理');uv.data.foreach_set('uv',np.asarray(part.uv,'f')[loops].ravel())
    attr=data.color_attributes.new(name='染色',type='BYTE_COLOR',domain='POINT')
    colors=np.clip(np.array(part.col,dtype='f')/255,0,1);colors[:,3]=np.clip(colors[:,3],0,1)
    attr.data.foreach_set('color_srgb',colors.ravel());data.update()
    o=obj(part.name,data,col)
    ids,weights=zip(*part.weights)
    ids=np.array(ids);weights=np.array(weights)
    assert np.isfinite(weights).all() and abs(weights.sum(axis=1)-1).max()<1e-4,part.name
    for b in np.unique(ids):
        ix,slot=np.where((ids==b)&(weights>.000001))
        if not len(ix):continue
        group=o.vertex_groups.new(name=labels[b])
        sub=defaultdict(list)
        for k,w in zip(ix,weights[ix,slot]):sub[round(float(w),6)].append(int(k))
        for w,v in sub.items():group.add(v,w,'REPLACE')
    if part.keys:
        o.shape_key_add(name='原形')
        for label,shape in part.keys.items():
            key=o.shape_key_add(name=label,from_mix=False)
            key.value=0
            key.data.foreach_set('co',np.ascontiguousarray(shape[:,[0,2,1]],dtype='f').ravel())
    # 合并接缝顶点，保留每个面角的纹理坐标与权重。
    if '顺毛' not in part.name and not part.keys:
        bm=bmesh.new();bm.from_mesh(data)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0000013)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(data);bm.free();data.update()
    o.parent=arm
    mod=o.modifiers.new('蒙皮','ARMATURE');mod.object=arm
    uvrest=data.attributes.new('裁片坐标','FLOAT_VECTOR','POINT')
    xyz=np.empty(len(data.vertices)*3,'f');data.vertices.foreach_get('co',xyz)
    uvrest.data.foreach_set('vector',xyz)
    o['装束']=part.slot
    织物.apply(o)
    return o
def pose(arm,rest,labels,parents,matrices):
    dst=[];editor=[arm.data.bones[k].matrix_local.copy() for k in labels]
    for j,label in enumerate(labels):
        b=arm.pose.bones[label];par=parents[j]
        if j>=26:b.matrix_basis=Matrix.Identity(4);continue
        mat=matrices[j]@editor[j]
        if par<0:b.matrix_basis=editor[j].inverted()@mat
        else:b.matrix_basis=editor[j].inverted()@editor[par]@dst[par].inverted()@mat
        dst.append(mat)
def unity_frame(mats):
    return [T@Matrix(m).to_4x4()@T for m in mats[:26]]
def raw_frame(rest,clip='Idle',frame=0):
    anim=next(a for a in rig.j['animations'] if a['name']==clip)
    local=[dict(k) for k in rig.nodes]
    for ch in anim['channels']:
        q=ch['target'];sampler=anim['samplers'][ch['sampler']]
        local[rig.bones.index(q['node'])][q['path']]=rig.read(sampler['output'])[frame]
    world=[]
    for j,b in enumerate(local):
        x,y,z,w=b['rotation'];par=rig.parents[j]
        m1=C@Matrix.LocRotScale(Vector(b['translation']),Quaternion((w,x,y,z)),None)@C
        world.append(world[par]@m1 if par>=0 else m1)
    return [w@rest[i].inverted() for i,w in enumerate(world)]
def aim(o,pt):
    o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
def studio(a,col):
    scene.render.engine='CYCLES'
    if '金属' in args:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='METAL';prefs.get_devices()
        for d in prefs.devices:d.use=d.type=='METAL'
        scene.cycles.device='GPU'
    scene.cycles.samples=12;scene.cycles.max_bounces=4;scene.cycles.diffuse_bounces=2
    scene.cycles.use_denoising=True
    scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.042
    scene.cycles.adaptive_min_samples=4
    scene.render.use_persistent_data=True
    scene.render.image_settings.color_mode='RGB'
    scene.render.filter_size=1.09
    scene.cycles.seed=391
    scene.world=bpy.data.worlds.new('湖蓝天光')
    nd,l=nodes(scene.world);nd['Background'].inputs['Color'].default_value=(.275,.277,.3,1);nd['Background'].inputs['Strength'].default_value=.348
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=-.26
    scale=a.scale
    for name,pos,power,size,hue in [('窗光',(1.93,2.16,3.48),254,1.41,(1,.911,.827)),('漫反射',(-1.86,2.63,1.59),49,2.82,(.828,.848,1)),('檐后轮廓',(1.49,-1.23,2.81),267,1.14,(1,.85,.715)),('冷光',(-1.68,-1.14,2.14),66,1.52,(.734,.811,1))]:
        lamp=bpy.data.lights.new(name,'AREA');lamp.shape='DISK';lamp.size=size*scale;lamp.color=hue;lamp.energy=power*scale**2
        o=obj(name,lamp,col);o.location=Vector(pos)*scale;aim(o,Vector((0,0,1.21))*scale)
    data=bpy.data.meshes.new('弧幕')
    outline=[(8,0),(-1.4,0)]+[(-1.4-1.47*sin(t),1.47*(1-cos(t))) for t in np.linspace(.02,pi/2,20)]+[(-2.87,8)]
    data.from_pydata([(x*scale,y*scale,z*scale-.001)for y,z in outline for x in (-14,14)],[],[(i,i+2,i+3,i+1)for i in range(0,len(outline)*2-2,2)])
    floor=obj('染灰素纸 · 弧形背景',data,col);floor.name="影棚弧幕";mat=bpy.data.materials.new('茶灰');nd,lk=nodes(mat);bs=nd.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(.074,.058,.055,1);bs.inputs['Roughness'].default_value=.87
    bs.inputs['Emission Color'].default_value=(.143,.124,.127,1)
    bs.inputs['Emission Strength'].default_value=.846
    bs.inputs['Specular IOR Level'].default_value=.05
    data.materials.append(mat)
    cam=bpy.data.cameras.new('镜头');o=obj('定妆机位',cam,col);scene.camera=o;cam.clip_start=.012
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.fps=30
    return o
def frame(a,cam,kind,angle,width,height):
    scene.render.resolution_x=width;scene.render.resolution_y=height
    h=max(max(p[1] for p in g.verts)for g in a.parts if a.idx>=15 or g.slot!=2)
    if a.idx==15:h=max(h,2.079)
    focus={'脸':(a.eye[1]+.012,a.eye[2]-.031,.686 if a.idx==0 else .547),'半身':(1.365,.062,1.39),'手':(1.23,.222,.684),'脚':(.311,.01,.81),'全身':(h*.5025,.014,h*1.083)}[kind]
    y,z,span=focus
    theta=radians(angle)
    bpy.data.objects["影棚弧幕"].rotation_euler[2]=-theta
    x=.008 if kind!='手' else .127
    if kind=='脸':
        if a.idx==2:y,z,span=1.412,.306,.677
        elif a.idx in (1,3,4,5,7,8):span=.482
        elif a.idx in (12,13,14):span=.976;y-=.063
        elif a.idx==11:span=.83;y+=.083
        elif a.idx in (9,10,17):span=.682
    if a.idx==11 and kind=='半身':y,span=1.439,1.51
    if a.idx==2 and kind=='半身':y,z,span=1.19,.209,1.146
    if kind=='手' and a.idx>=2 and hasattr(a,'arms'):
        p=(a.lantern_arm if a.idx==3 and getattr(a,"灯下",False) and hasattr(a,"lantern_arm") else a.arms[1])[3]()
        x,y,z,span=p[0]*.766,p[1]-.058,p[2],.65
    if kind=='手' and a.idx<2 and not getattr(a,'active_hand',False):
        skel=bpy.data.objects[a.name]
        bone=skel.pose.bones['RightHand']
        wrist=skel.data.bones[bone.name].matrix_local
        palm=bone.matrix@wrist.inverted()@(wrist.translation+Vector((.2835,.7422,-.6073))*.087+Vector((-.721,-.2524,-.645))*.012)
        x,z,y=palm
        span=.414
    if kind=='手' and a.idx==4:x,y,z,span=0,1.113,.313,.612
    dist=span*2.52
    if kind in ('半身','脸','手'):span*=.897 if width/height>1.29 else 1.
    target=Vector((x,z,y))*bpy.data.objects[a.name].scale
    loc=Vector((sin(theta)*dist,cos(theta)*dist,dist*(.031 if kind=='全身' else .063)))
    cam.location=target+loc*a.scale;cam.data.type='PERSP';cam.data.lens=36*dist/span*min(1,height/width)
    if kind=='全身':
        cam.data.type='ORTHO';cam.data.ortho_scale=a.scale*span*max(1,width/height)
    aim(cam,target)
def render(path,samples):
    scene.cycles.samples=samples
    # 备用造型和全身图的大块幕布尽早停止采样，保留眼睛和手指的采样上限。
    if role_idx>=5:
        scene.cycles.adaptive_threshold=.062 if scene.camera.data.type=='ORTHO' else .047
    scene.render.image_settings.color_mode='RGB'
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
def add_bell(col,arm,scale):
    path=SRC/'铜铃/源文件/缺口铜铃.blend'
    with bpy.data.libraries.load(str(path),link=False) as (source,target):
        target.objects=['Bell','Clapper']
    bell,clapper=target.objects
    for o in (bell,clapper):
        col.objects.link(o)
        for slot in o.material_slots:
            for node in slot.material.node_tree.nodes:
                if node.type=='TEX_IMAGE' and not node.image.packed_file:
                    f=ART/'Foundry'/(node.image.name+'.png')
                    if f.exists():node.image.filepath=str(f)
    center=obj('铃 · 手掌与腰间切换',None,col);center.empty_display_size=.055
    center.parent=arm
    bell.parent=center;bell.scale=(1.026,)*3;bell.location=(0,0,-.0985)
    bell.rotation_euler[2]=pi
    return center

def thread(col,arm):
    handles=[]
    for k in range(2):
        me=bpy.data.meshes.new('铃绳')
        n=20
        vert=[(.003*cos(tau*j/n),.003*sin(tau*j/n),z) for z in (0,1) for j in range(n)]
        me.from_pydata(vert,[],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))])
        mat=bpy.data.materials.new('朱棉');nd,_=nodes(mat)
        nd.get('Principled BSDF').inputs['Base Color'].default_value=(.225,.056,.019,1)
        me.materials.append(mat)
        o=obj('提绳 · '+('左','右')[k],me,col);o.parent=arm
        o.rotation_mode='QUATERNION';handles.append(o)
    return handles
def preset(a,rest,time=0):
    # 在垂臂的基础上留出袖、腰饰和手提物的空间。其余人物的转头与呼吸在绑定位上叠加。
    mat=[Matrix.Identity(4) for _ in rest]
    for s,j in ((1,17),(-1,8)):
        angle=getattr(a,'abduction',{}).get(s,25)
        first=Matrix.Rotation(radians(angle*s),4,'Y')
        elbow=Matrix.Rotation(radians(-36),4,'X')
        wrist=Matrix.Rotation(radians(-12),4,'X')
        for k,turn in enumerate([first,elbow,wrist]):
            pivot=rest[j+k].translation
            mat[j+k]=mat[j+k-1]@Matrix.Translation(pivot)@turn@Matrix.Translation(-pivot)
        if s==1:mat[25]=mat[19].copy()
    if hasattr(a,'pose'):
        frame=a.pose
        for k,p in frame.items():mat[k]=T@Matrix(p)@T
    # 轻微呼吸即可，避免手持物在静态姿势上摆动过量。
    shift=sin(time*tau)
    turn=sin(time*tau)*radians(5.7 if a.idx!=2 else 3.6)
    z=Vector((0,0,.0048*shift))
    for j in (2,3,4,5,6,7,8,9,10,16,17,18,19,25):
        mat[j]=Matrix.Translation(z*(.39 if j==2 else 1))@mat[j]
    pivot=rest[5].translation
    for j in (5,6):mat[j]=mat[j]@Matrix.Translation(pivot)@Matrix.Rotation(turn,4,'Z')@Matrix.Translation(-pivot)
    return mat
def assignments(parts,a):
    assignments=[]
    for o in parts:
        if o.data.shape_keys:
            for k in list(o.data.shape_keys.key_blocks)[1:]:
                idx={'朝后听':0,'拢指提铃':4,'眨眼':0,'忍笑':1,'开口':2,'挑眉':3}.get(k.name)
                if idx!=None:assignments.append((k,idx))
    return assignments

def viewer(cam,arm,light,a):
    scene.render.image_settings.color_mode='RGB';scene.render.resolution_percentage=100
    scene.render.filepath='//'+a.name+'·定妆.png';scene.cycles.samples=80
    frame(a,cam,'全身',21,1280,1680)
    bpy.context.view_layer.update()
    for col in light.objects:col.hide_set(True)
    arm.select_set(False);arm.show_in_front=False
    bpy.context.view_layer.objects.active=arm
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active;sp.shading.type='SOLID';sp.shading.color_type='VERTEX'
                sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH';sp.shading.show_shadows=False
                sp.overlay.show_overlays=False;sp.region_3d.view_rotation=cam.matrix_world.to_quaternion()
                sp.region_3d.view_location=(0,0,.936*a.scale);sp.region_3d.view_distance=3.41*a.scale
                sp.region_3d.view_perspective='ORTHO'
            if area.type=='OUTLINER':
                area.spaces.active.show_restrict_column_viewport=True
                area.spaces.active.show_restrict_column_render=True
    scene['人物']=a.name
    scene['衣装切换']='〇为共用形体和骨架。以下各组选一套开启显示器和相机。'+'　'.join(variants[k]+' · '+v for k,v in enumerate(a.suits))
    scene['骨架']='开启叠加显示后选择骨架进入姿态模式。左右五指均有三段，请从近到远弯曲。'
    scene['镜头']='数字键盘 0 看构图，F12 渲染，空格播放。'
    scene['动作来源']='渡口实机骨骼采样' if a.idx in (0,1) else '造型预览 · 呼吸与转头'
    # 默认打开文件即能看到完整人物，原材嵌入文件，移动目录后仍可出图。
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    for im in bpy.data.images:
        if im.type=='IMAGE' and im.source=='FILE' and im.users and not im.packed_file:
            raise RuntimeError('未内嵌贴图 '+im.name+' '+im.filepath)
    bpy.context.preferences.filepaths.save_version=0
    report={'人物':a.name,'装束':a.suits,'帧':scene.frame_end,'骨':len(arm.data.bones),'部件':len([o for o in scene.objects if o.type=='MESH' and o.name!="影棚弧幕"]),'贴图':[im.name for im in bpy.data.images if im.packed_file],
        '网格':[sum(len(o.data.vertices) for o in scene.objects if o.type=='MESH' and o.name!='影棚弧幕' and o.get('装束',0) in (0,k))for k in range(1,len(a.suits)+1)]}
    (LAB/'校验'/(a.name+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2))
    bpy.ops.wm.save_as_mainfile(filepath=str(LAB/'模型'/(a.name+'.blend')),compress=True)
    print('保存',report,flush=True)

def build(idx):
    global role_idx
    role_idx=idx
    global scene
    bpy.ops.wm.read_factory_settings(use_empty=True);materials.clear()
    scene=bpy.context.scene
    scene.name='第九声 · '+names[idx]
    scene.unit_settings.system='METRIC'
    a=create(idx,'简' not in args)
    shared=collection('〇 · 共用骨架与形体')
    wardrobes=[collection(variants[k]+' · '+name) for k,name in enumerate(a.suits)]
    light=collection('景 · 影棚')
    arm,rest,labels,parents=armature(a,shared)
    if hasattr(a,'lantern_bind'):
        x,y,z=a.lantern_bind
        arm['提灯掌心']=[float(x),float(z),float(y)]
    parts=[mesh(g,arm,labels,([shared]+wardrobes)[g.slot]) for g in a.parts]
    cam=studio(a,light)
    bell=add_bell(shared,arm,a.scale) if idx==0 else None
    def switch(alt=0):
        for k,col in enumerate(wardrobes):
            col.hide_render=col.hide_viewport=k!=alt
    switch()
    strings=thread(shared,arm) if bell else []
    keys=assignments(parts,a)
    captures=[]
    for move in {0:['举铃','步行与起跳'],1:['蓝补丁','挥手']}.get(idx,[]):
        whom,mats,shape=frames(TEST/'新版'/(move+'.bin'))
        assert whom==idx
        captures.append((move,mats,shape))
    if bell:
        # 游戏把两股棉线和铃舌单独挂接。沿用实际矩阵，避免在这里另算一次伸手的时机。
        trails=[np.fromfile(TEST/'新版'/(move+'.bin.cord'),'f').reshape(len(mats),3,3,4) for move,mats,_ in captures]
        cylinder=Matrix(((1/.006,0,0,0),(0,0,2,-1),(0,1/.006,0,0),(0,0,0,1)))
        mirror=Matrix.Diagonal(Vector((-1,1,1,1)))
        shell=bpy.data.objects['Bell'];tongue=bpy.data.objects['Clapper']
        assert tongue.parent==shell
        tongue.rotation_mode='QUATERNION'
        root=Matrix(captures[0][1][0,26]).to_4x4()
        tongue0=Matrix(trails[0][0,2]).to_4x4()
        shell.matrix_basis=T@root.inverted()@tongue0@mirror@tongue.matrix_basis.inverted()
    before={}
    def register(target,frame_id,scale=False):
        if not frame_id:return
        key=target.name;prev=before.get(key)
        quat=target.rotation_quaternion.copy()
        if prev and prev.dot(quat)<0:quat.negate();target.rotation_quaternion=quat
        before[key]=quat
        for prop in ['location','rotation_quaternion']+(['scale'] if scale else []):
            target.keyframe_insert(data_path=prop,frame=frame_id,group=key)
    def place(fr,clip=0,frame_id=None):
        if captures:
            move,mats,shape=captures[clip]
            frame_pose=unity_frame(mats[fr])
            # 在自然站姿收回小臂。伸手之前连续放开，触物段保持采样矩阵。
            if clip==0:
                relax=(1-ss(0,9,fr)+.46*ss(71,83,fr)) if idx==0 else (1-ss(27,53,fr)+.44*ss(180,212,fr))
                if relax>0:
                    for side,start in ((-1,8),(1,17)):
                        for j,deg in [(start,2.73 if idx==0 else 4.62),(start+1,10.36),(start+2,-11.35)]:
                            pt=frame_pose[j]@rest[j].translation
                            turn=Matrix.Translation(pt)@Matrix.Rotation(radians(deg*side*relax),4,'Y')@Matrix.Translation(-pt)
                            for child in range(j,start+3):frame_pose[child]=turn@frame_pose[child]
                        if start==17:frame_pose[25]=frame_pose[19]
            pose(arm,rest,labels,parents,frame_pose)
            for key,i in keys:
                key.value=shape[fr,i]
                if frame_id:key.keyframe_insert(data_path='value',frame=frame_id)
            if bell:
                bell.rotation_mode='QUATERNION'
                ref=T@Matrix(mats[fr,26]).to_4x4()@T
                bell.matrix_basis=ref
                register(bell,frame_id)
                motion=trails[clip][fr]
                for k,o in enumerate(strings):
                    o.matrix_basis=T@Matrix(motion[k]).to_4x4()@cylinder
                    register(o,frame_id,True)
                tongue.matrix_basis=shell.matrix_basis.inverted()@ref.inverted()@T@Matrix(motion[2]).to_4x4()@mirror
                register(tongue,frame_id)
        else:
            pose(arm,rest,labels,parents,preset(a,rest,fr/96))
        if frame_id:
            for label in labels[:26]:register(arm.pose.bones[label],frame_id)
    place(0)
    bpy.context.view_layer.update()
    if '交付' in args:
        scene.frame_start=1;scene.render.fps=30
        cur=1
        if captures:
            for i,(move,mats,_) in enumerate(captures):
                scene.timeline_markers.new(move,frame=cur)
                for fr in range(len(mats)):place(fr,i,cur+fr)
                cur+=len(mats)
            scene.frame_end=cur-1
        else:
            scene.timeline_markers.new('换气 · 侧望',frame=1)
            for fr in range(0,97,4):place(fr,0,fr+1)
            scene.frame_end=97
        scene.frame_set(1)
        if '复拍' not in args:viewer(cam,arm,light,a)
    shots=list(args[1:])
    if '群像' in shots:
        for prefix in variants[2:len(a.suits)]:
            shots.extend(prefix+t for t in ('全身/-29/750/1100/15','全身/0/706/1060/14','全身/90/706/1060/13','全身/180/706/1060/13','半身/-22/824/895/15','手/25/765/736/14'))
    for shot in shots:
        if '/' not in shot:continue
        kind,angle,w,h,quality=shot.split('/')
        active=variants.index(kind[0]) if kind[0] in variants else 0
        if active>=len(a.suits):continue
        switch(active)
        if idx in (0,1):
            fr=(35 if idx==0 else 88) if '动' in kind else 0
            clip=int('换' in kind)
            if clip:fr=155 if idx==0 else 68
            if '交付' in args:scene.frame_set((len(captures[0][1]) if clip else 0)+fr+1)
            else:place(fr,clip)
        elif '交付' in args:scene.frame_set(22 if '动' in kind else 1)
        else:place(21 if '动' in kind else 0)
        a.active_hand='动' in kind;a.灯下=active==1
        bpy.context.view_layer.update()
        view=float(angle)
        # 文件编号沿用角色册入口，两位主角的手部近景取对指缝和提绳最清楚的方向。
        if idx==1 and kind=='脸':view=-view
        if idx<2:
            view={'手17':47,'乙手25':-41,'动手17':32,'乙动手17':-19}.get(kind+angle,view)
        frame(a,cam,kind.replace('动','').replace('换','').lstrip(variants),view,int(w),int(h))
        bpy.context.view_layer.update()
        render(LAB/'实渲'/f'{a.name}·{kind}{angle}.png',int(quality))
    if '转台' in args:
        from 转台 import archive
        archive(idx)
    return a
if __name__=='__main__':
    for arg in args[0].split(','):build(int(arg))
