"""从两次采样读取同一时刻的游戏人物。按统一相机坐标和灯光在 Blender 并排渲染。"""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from 同帧数据 import views,compare
from 实测 import load,frames,ART,TEST,skin,deform,readkeys,propfile
import bpy,numpy as np
from mathutils import Vector
HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'校验'/'同帧'
OUT.mkdir(exist_ok=True)
def add(name,data):
    obj=bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(obj)
    return obj

def pigment():
    m=bpy.data.materials.new('网格原色')
    m.use_nodes=True;nd=m.node_tree.nodes
    attr=nd.new('ShaderNodeVertexColor');attr.layer_name='原色'
    main=nd['Principled BSDF'];main.inputs['Roughness'].default_value=.61
    main.inputs['Specular IOR Level'].default_value=.29
    m.node_tree.links.new(attr.outputs[0],main.inputs['Base Color'])
    return m

def flat(name,c):
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes.new('ShaderNodeEmission');p.inputs[0].default_value=(*c,1)
    m.node_tree.links.new(p.outputs[0],m.node_tree.nodes['Material Output'].inputs['Surface'])
    return m
def front(data,mat):
    o=add(data.name,data);data.materials.append(mat)
    o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False
    return o
def rule(x0,x1,y0,y1,mat,z=3.91):
    data=bpy.data.meshes.new('栏')
    data.from_pydata([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[],[(0,1,2,3)])
    front(data,mat)
def title(font,body,x,y,size,mat,align='LEFT'):
    data=bpy.data.curves.new(body,'FONT')
    data.font=font;data.body=body;data.size=size
    data.align_y='CENTER';data.align_x=align
    o=front(data,mat);o.location=(x,y,3.93)
def geometry(label,p,tri,col,side,mat):
    # 只剪掉横跨画面分栏的面，在各自的画幅内保留实际蒙皮位置。
    inside=side*p[:,0]>=0
    mask=inside[tri]
    valid=tri[mask.all(1)]
    boundary=tri[mask.any(1)&~mask.all(1)]
    if len(boundary):
        extra=[];dyes=[];edges={};new=[]
        def split(i,j):
            key=(min(i,j),max(i,j))
            if key not in edges:
                t=p[i,0]/(p[i,0]-p[j,0])
                edges[key]=len(p)+len(extra)
                extra.append((1-t)*p[i]+t*p[j])
                if not isinstance(col,tuple):dyes.append((1-t)*col[i]+t*col[j])
            return edges[key]
        for triad in boundary:
            points=[]
            for i,j in zip(triad,triad[[1,2,0]]):
                if inside[i]:points.append(i)
                if inside[i]!=inside[j]:points.append(split(i,j))
            for i in range(2,len(points)):new.append([points[0],points[i-1],points[i]])
        p=np.vstack([p,extra])
        if dyes:col=np.vstack([col,dyes])
        valid=np.vstack([valid,new])
    ix,faces=np.unique(valid,return_inverse=True)
    if len(ix)==0:return
    faces=faces.reshape(-1,3)[:,[0,2,1]].astype('i')
    data=bpy.data.meshes.new(label)
    data.from_pydata(p[ix].tolist(),[],faces.tolist());data.update()
    data.polygons.foreach_set('use_smooth',np.ones(len(faces),np.bool_))
    rgba=data.color_attributes.new(name='原色',type='BYTE_COLOR',domain='POINT')
    c=np.ones((len(ix),4),'f')
    if isinstance(col,tuple):c[:,:3]=np.array(col)/255.
    else:c[:,:3]=col[ix,:3]/255.
    rgba.data.foreach_set('color_srgb',c.ravel())
    data.materials.append(mat);add(label,data)
def setup(quick):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.samples=4 if quick else 18
    sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=2;sc.cycles.use_denoising=True
    sc.render.resolution_x=960 if quick else 1920
    sc.render.resolution_y=452 if quick else 904
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.world=bpy.data.worlds.new('暖灰');sc.world.use_nodes=True
    sc.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.164,.172,.191,1)
    for key,v,power,color,r in [('面光',(-.643,.811,.92),4.9,(1,.88,.77),.69),
                                 ('侧光',(.7,.35,.55),1.96,(.71,.827,1),.83),
                                 ('轮廓',(.343,.64,-.69),4.3,(1,.781,.580),.59)]:
        sun=bpy.data.lights.new(key,'SUN');sun.energy=power;sun.angle=r;sun.color=color
        o=add(key,sun);o.rotation_euler=Vector(v).to_track_quat('Z','Y').to_euler()
    c=bpy.data.cameras.new('相同正交机位');c.type='ORTHO';c.ortho_scale=2.
    cam=add(c.name,c);cam.location=(0,0,5);sc.camera=cam
    return sc
def make(spec,actors,quick):
    clip,name,pair,k,center,span,yaw,tilt=spec
    _,_,_,no,n,old,new,h0,h1=compare(spec)
    sc=setup(quick);mat=pigment()
    t=math.radians(yaw);u=math.radians(tilt)
    s,c=math.sin(t),math.cos(t);a,b=math.sin(u),math.cos(u)
    R=np.array([[-c,0,s],[-s*a,b,-c*a],[s*b,a,c*b]])
    font=bpy.data.fonts.load('/System/Library/Fonts/STHeiti Medium.ttc')
    ink=flat('墨',(.019,.016,.014));paper=flat('牙白',(1.36,1.22,.988))
    rule(-1,1,.347,.48,ink)
    rule(-.006,.006,-.48,.48,ink)
    for j,(tag,library) in enumerate(actors.items()):
        root=TEST/tag;role,M,weights=frames(root/(clip+'.bin'))
        body=library[role];m=M[k];side=2*j-1
        morph=root/(body.name+'.delta')
        keys=readkeys(morph) if morph.is_file() else None
        p=skin(body,deform(body,body.p,weights[k],keys),m)
        def point(v):
            return (v-np.array(center))@R.T/span+np.array([side*.5,-.061,0])
        geometry(tag,point(p),np.concatenate(list(body.tri.values())),body.col,side,mat)
        def prop(label,transform,c):
            v,tri=propfile(TEST/'新版'/(label+'.prop'))
            geometry(tag+label,point(v@transform[:,:3].T+transform[:,3]),tri,c,side,mat)
        if clip in ['举铃','步行与起跳']:
            prop('铜铃',m[-1],(175,122,54))
            cords=root/(clip+'.bin.cord')
            if cords.is_file():
                line=np.fromfile(cords,'f').reshape(-1,3,3,4)[k]
                for r in [0,1]:prop('棉绳',line[r],(211,164,97))
                prop('铃舌',line[2],(146,91,42))
        elif clip=='撑篙':prop('竹篙',m[-1],(152,107,63))
        elif clip=='核账':prop('工钱册',m[-1],(162,157,139))
        accent=flat('分栏',(1.4,.674,.314) if not j else (.548,1.247,.857))
        rule(j-.971,j-.966,.383,.437,accent,3.92)
        title(font,('修前' if not j else '修后')+'  ·  '+name,j-.943,.412,.047,paper)
        title(font,'第 '+str(no)+' 帧',j-.04,.411,.037,accent,'RIGHT')
    sc.render.filepath=str(OUT/(clip+('·试拍' if quick else '')+'.png'))
    bpy.ops.render.render(write_still=True)
    print(name,no,h0,h1,flush=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    actors={'初版':load(TEST/'初版'/'Travelers.bytes'),'新版':load(ART/'Travelers.bytes')}
    for sample in views:
        if '全部' in args or sample[0] in args:make(sample,actors,'试拍' in args)
