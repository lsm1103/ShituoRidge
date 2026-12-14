"""用 Blender 5.2 生成缺耳手中的旧铜铃，单位米。无插件、无外部模型。"""
from pathlib import Path
import bpy, numpy as np, math, json, time, sys
from math import pi, sin, cos, exp, atan2
from mathutils import Vector
t0=time.monotonic()
root=Path(__file__).resolve().parent.parent
out=root/'交付'; out.mkdir(exist_ok=True); (root/'验证').mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='CENTIMETERS'
# 环向无缝的多尺度铸造斑、指间磨亮区和刻纹。贴图由程序从零产生。
n=1024
R=np.random.default_rng(7409)
V,U=np.mgrid[:n,:n].astype(np.float32)
U=(U+.5)/n; V=(V+.5)/n
def clip(q):return np.clip(q,0.,1.)
def field(nx,ny):
    grid=R.uniform(-1,1,(ny,nx)).astype('f')
    X=U*nx;Y=V*ny
    i=X.astype(int);j=Y.astype(int)
    x=X-i;y=Y-j
    x=x*x*(3-2*x);y=y*y*(3-2*y)
    a=grid[j,i]*(1-x)+grid[j,(i+1)%nx]*x
    b=grid[(j+1)%ny,i]*(1-x)+grid[(j+1)%ny,(i+1)%nx]*x
    return (a*(1-y)+b*y).astype('f')
def stratum(a,b):
    return sum(field(a*2**k,b*2**k)*v for k,v in enumerate([.55,.32,.23,.17,.14,.10]))
def smoothstep(a,b,v):
    x=clip((v-a)/(b-a));return x*x*(3-2*x)
def line(z,w): return np.exp(-((V-z)/w)**2)
macro=stratum(8,4); mid=stratum(26,14)
fine=field(430,270);grain=R.normal(0,.35,U.shape).astype('f')
edge=line(.065,.026)+line(.146,.007)+line(.247,.007)+line(.491,.008)+line(.742,.022)
zone=smoothstep(.151,.16,V)*smoothstep(.242,.232,V)
tide=2*pi*U*18
flow=line(.196+.016*np.sin(tide)+.006*np.sin(2*tide+.25),.0026)
wave=zone*(flow+line(.167,.002)+line(.226,.002))
inset=(.72*wave+line(.260,.004)+line(.474,.005))
inside=smoothstep(.884,.903,V)
rust=smoothstep(.14,.49,macro*.44+mid*.84+fine*.12+grain*.1+inset*.35-edge*.16)
wear=clip(.43+macro*.45+mid*.23+edge*.48-inset*.52+fine*.065+grain*.038-inside*.42)
pits=clip((.55-fine*.44-grain*.44-1.)*2.6)
def mix(a,b,x): return a+(np.float32(b)-a)*x[...,None]
rgb=mix(np.float32([.19,.109,.067]),[.98,.735,.39],wear)
rgb=mix(rgb,[.098,.26,.226],rust*.92)
rgb*=1.-.57*pits[...,None]
metal=clip(.93-rust*.60-pits*.27)
rough=clip(.47+.10*mid+.09*grain+.26*rust-.23*edge+.06*inside)
height=.23*macro+.12*mid+.036*fine+.022*grain-.26*pits-.48*inset+.072*rust
dy,dx=np.gradient(height)
norm=np.stack((-dx*2.1,-dy*2.9,np.ones_like(dy)),axis=-1)
norm=norm/np.linalg.norm(norm,axis=2,keepdims=True)
def texture(name,rgb,alpha=None,linear=True):
    im=bpy.data.images.new(name,width=n,height=n,alpha=alpha is not None,float_buffer=False,is_data=linear)
    if linear:im.colorspace_settings.name='Non-Color'
    else:im.colorspace_settings.name='sRGB'
    a=np.ones_like(U) if alpha is None else alpha
    if alpha is not None:im.alpha_mode='CHANNEL_PACKED'
    im.pixels.foreach_set(np.dstack([clip(rgb),a]).astype('f').ravel())
    im.filepath_raw=str(out/(name+'.png'));im.file_format='PNG';im.save()
    return im
base=texture('Bell_BaseColor',rgb,linear=False)
normal=texture('Bell_Normal',norm*.5+.5)
urp=texture('Bell_MetallicSmoothness',np.dstack([metal,metal,metal]),1-rough)
mr=texture('Bell_OcclusionRoughnessMetallic',np.dstack([np.ones_like(U),rough,metal]))
mat=bpy.data.materials.new('OldBronze');mat.use_nodes=True
nodes=mat.node_tree.nodes
links=mat.node_tree.links
bs=nodes.get('Principled BSDF')
def imnode(im,y):
    m=nodes.new('ShaderNodeTexImage');m.location=(-740,y);m.image=im;return m
col=imnode(base,500);nm=imnode(normal,-300);mt=imnode(mr,100)
nn=nodes.new('ShaderNodeNormalMap');nn.location=(-335,-290)
sep=nodes.new('ShaderNodeSeparateColor');sep.location=(-340,40)
links.new(col.outputs['Color'],bs.inputs['Base Color'])
links.new(nm.outputs['Color'],nn.inputs['Color']);links.new(nn.outputs[0],bs.inputs['Normal'])
links.new(mt.outputs[0],sep.inputs[0]);links.new(sep.outputs[1],bs.inputs['Roughness']);links.new(sep.outputs[2],bs.inputs['Metallic'])
# 在真实三维表面上制作铜铃和内部铃舌。开口处最大破损约 14 毫米。
class Mesh:
    def __init__(self): self.p=[];self.f=[];self.t=[]
    def shell(self,count,profile,point):
        base=len(self.p)
        for j,val in enumerate(profile):
            for i in range(count):
                self.p.append(tuple(c*.001 for c in point(val,2*pi*i/count+pi/2)))
            if not j:continue
            for i in range(count):
                a=base+(j-1)*count+i;b=base+(j-1)*count+(i+1)%count
                self.f.append((a,b,b+count,a+count))
                self.t.extend(((i/count,profile[j-1][-1]),((i+1)/count,profile[j-1][-1]),((i+1)/count,val[-1]),(i/count,val[-1])))
    def make(self,name):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.p,[],self.f);mesh.update()
        uv=mesh.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv',np.array(self.t,dtype='f').ravel())
        for f in mesh.polygons:f.use_smooth=True
        obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj);obj.data.materials.append(mat)
        return obj
def chip(t):
    a=atan2(sin(t+pi/2+.24),cos(t+pi/2+.24))
    k=max(0,1-(abs(a)/.66)**2)
    return (13.6*k**.58+3.9*exp(-((a-.52)/.045)**2)+3.6*exp(-((a+.49)/.073)**2)+2.8*exp(-((a-1.34)/.09)**2)+.38*sin(t*14)+.25*cos(t*23)+.19*sin(t*31))
def wall(q,t):
    r,z,v=q
    r+=min(r/40,1.)*(.21*sin(5*t+.3)+.17*cos(8*t-.5)+.08*sin(15*t+z*.17))
    h=chip(t);z+=h*max(0,1-z/23)**1.46
    return r*cos(t),r*sin(t),z
def lathe(q,t):
    r,z,v=q;return r*cos(t),r*sin(t),z
body=Mesh()
outer=[(48,.4,.041),(49,0,.049),(50.3,.3,.058),(51.3,1.2,.066),(51.55,2,.073),(51.2,3.3,.084),(50,4,.093),(48.5,5.8,.11),(47.6,8.7,.133),(47.8,10.1,.146),(47.3,11,.15),(46.4,13.5,.164),(45.6,17,.201),(45,20.3,.23),(45.3,21.7,.246),(44.9,22.4,.251),(44.5,23.7,.262),(43.7,30,.32),(42.9,39,.39),(42.1,46,.455),(41.6,48,.473),(41.9,49,.482),(41.7,50,.492),(40.8,51,.501),(38.7,54.6,.534),(35.2,58.5,.56),(29.8,62.1,.595),(23.5,65,.618),(16.2,67.2,.64),(9.3,68.7,.654),(1,69.2,.663),(.1,69.2,.664)]
inner=[(.1,65.2,.904),(8,65,.912),(18,63,.92),(29,58,.931),(37,51,.94),(39.1,45,.95),(41,25,.96),(44,10,.974),(47.1,1.3,.985),(48,.4,.99)]
body.shell(104,outer+inner,wall)
body.shell(36,[(.2,65,.60),(11,67,.626),(10.3,69,.638),(8.8,70.5,.645),(6,71,.65),(5,73,.66),(.1,74,.67)],lathe)
def loop(q,t):
    a,v=q;r=14+3.65*cos(a);return r*cos(t),-3.8*sin(a),83+r*sin(t)
body.shell(48,[(i*pi/7,.68+i*.0077) for i in range(15)],loop)
bell=body.make('Bell')
tongue=Mesh()
tongue.shell(24,[(.1,-66,.82),(4,-65.5,.83),(8,-62,.84),(9,-58,.845),(8.5,-55,.85),(6,-51.6,.855),(2.3,-48,.862),(2.2,-9,.874),(4,-7,.879),(4,-2,.881),(.2,0,.884)],lathe)
tongue=tongue.make('Clapper');tongue.parent=bell;tongue.location.z=.064
for ob in (bell,tongue):ob.select_set(True)
bpy.context.view_layer.objects.active=bell
bpy.context.view_layer.update()
bpy.ops.export_scene.fbx(filepath=str(out/'NightBell.fbx'),use_selection=True,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',object_types={'MESH'},add_leaf_bones=False,bake_anim=False,path_mode='STRIP',mesh_smooth_type='OFF',use_tspace=True)
bpy.ops.export_scene.gltf(filepath=str(out/'NightBell.glb'),use_selection=True,export_format='GLB',export_tangents=True,export_animations=False)
meta={o.name:{'三角面':sum(len(f.vertices)-2 for f in o.data.polygons),'包围盒毫米':[round(x*1000,2) for x in o.dimensions]} for o in (bell,tongue)}
for ob in (bell,tongue):ob.select_set(False)
def pointat(ob,pt):ob.rotation_euler=(Vector(pt)-ob.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,power,sz,col):
    dl=bpy.data.lights.new(name,'AREA');dl.energy=power;dl.shape='RECTANGLE';dl.size=sz;dl.size_y=sz*2.5;dl.color=col
    o=bpy.data.objects.new(name,dl);scene.collection.objects.link(o);o.location=loc;pointat(o,(0,0,.04))
def stage():
    scene.world=bpy.data.worlds.new('夜色');scene.world.color=(.018,.032,.043)
    light('渡口日光',(-.118,-.125,.16),.62,.068,(1,.80,.62))
    light('水面天光',(.126,.05,.078),1.04,.065,(.51,.73,1))
    light('近岸灯火',(-.064,.115,.024),.54,.036,(1,.49,.18))
    light('雾光',(.096,-.11,.145),.18,.081,(.87,.91,1))
    cam=bpy.data.cameras.new('验收机位');cam.lens=72;cam.clip_start=.001
    c=bpy.data.objects.new('验收机位',cam);scene.collection.objects.link(c);c.location=(.077,-.282,-.025);pointat(c,(0,0,.046));scene.camera=c
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=10;scene.cycles.use_denoising=True
    scene.render.resolution_x=960;scene.render.resolution_y=960;scene.render.resolution_percentage=100
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.filepath=str(root/'验证'/'铜铃-材质检查.png')
stage()
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'源文件'/'缺口铜铃.blend'))
meta['制模及导出秒']=round(time.monotonic()-t0,2)
bpy.ops.render.render(write_still=True)
meta['含预览秒']=round(time.monotonic()-t0,2)
(root/'验证'/'生成记录.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
print(meta)
