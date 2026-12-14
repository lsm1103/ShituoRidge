"""从独立的 Blender 角色源文件提取转台用网格和骨骼动作，可在本地打开。"""
import bpy,sys,json,base64,zlib,io,struct,os
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from 作坊 import LAB,names
from mathutils import Matrix,Vector
TARGET=LAB/'查看/转台'
TARGET.mkdir(parents=True,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:]
def chroma(x):
    return np.where(x<.00313,x*12.92,1.055*np.power(np.maximum(0,x),1/2.4)-.055)
def arr(collection,name,dtype= 'f',cols=1):
    a=np.empty((len(collection),cols),dtype=dtype)
    collection.foreach_get(name,a.ravel())
    return a if cols!=1 else a[:,0]
cache={}
def sample(im,uv):
    if im.name not in cache:
        w,h=im.size
        pixels=np.empty(w*h*4,dtype='f')
        im.pixels.foreach_get(pixels)
        cache[im.name]=pixels.reshape(h,w,4)[:,:,:3]
    t=cache[im.name];h,w=t.shape[:2]
    i,j=np.floor(uv[:,0]*w).astype('i')%w,np.floor(uv[:,1]*h).astype('i')%h
    return t[j,i]
def surface(mesh,title):
    n=len(mesh.vertices)
    attr=mesh.color_attributes.get('染色')
    rgb=arr(attr.data,'color','f',4) if attr else np.full((n,4),.21,'f')
    tex=mesh.uv_layers.active
    vertices=arr(mesh.loops,'vertex_index','i')
    uv=np.zeros((n,2),'f')
    if tex:uv[vertices]=arr(tex.data,'uv','f',2)
    mats=np.zeros(n,'i')
    mats[vertices]=arr(mesh.polygons,'material_index','i')[np.repeat(np.arange(len(mesh.polygons)),arr(mesh.polygons,'loop_total','i'))]
    kind=np.zeros(n,'u1')
    # 浏览器只保存顶点处采样的色值，细密织纹和皮肤的高频信息以离线实渲为准。
    for j,mat in enumerate(mesh.materials):
        if not mat:continue
        tag=mat.get('类别','')
        take=mats==j
        if not take.any():continue
        if tag in ('Linen','Silk','Straw','Cord','Shoe','Leather','Wet','Paper'):k=1
        elif tag in ('Hair','Brow','Lid','Feather','Whisker','Mane','Fur','InnerEar'):k=2
        elif tag in ('Skin','Neck','Face','FaceA','FaceB','Nail','Horn'):k=3
        elif tag in ('Iris','Gloss','Eye','Onyx'):k=4
        elif tag in ('Gold','Copper','IronOxide','Fleck'):k=5
        elif tag in ('Glint','Lamp'):k=6
        elif title in ('Bell','Clapper'):k=5
        else:k=0
        kind[take]=k
        images=[o.image for o in mat.node_tree.nodes if o.type=='TEX_IMAGE' and o.image] if mat.node_tree else []
        if images:
            im=next((x for x in images if 'BaseColor' in x.name),images[0])
            color=sample(im,uv[take])
            if tag in ('FaceA','FaceB'):
                weight=rgb[take,3,None]
                rgb[take,:3]=rgb[take,:3]*(1-weight)+color*weight
            elif k==1:
                lit=(color@np.array([.232,.674,.094]))[:,None]
                rich=tag=='Silk'
                rgb[take,:3]*=.45+.55*np.clip(lit*(6 if rich else 4.31),.19,2.24)
                if rich:rgb[take,:3]+=color*.455
            elif not attr:rgb[take,:3]=color
        if '提绳' in title:rgb[take,:3]=(.225,.056,.019)
    out=np.empty((n,4),'u1')
    out[:,:3]=(chroma(rgb[:,:3]).clip(0,1)*255+.5).astype('u1')
    out[:,3]=kind
    return out

def archive(idx):
    name=names[idx];source=LAB/'模型'/(name+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    arm=next(o for o in scene.objects if o.type=='ARMATURE')
    labels=[p.name for p in arm.data.bones]
    assert len(labels)>=56 and sum('·近节' in n for n in labels)>=10
    assert all(t.packed_file for t in bpy.data.images if t.type=='IMAGE' and t.source=='FILE' and t.users)
    assert len(set(n for n in labels))==len(labels)
    B=len(labels);cache.clear()
    lookup={n:j for j,n in enumerate(labels)}
    for col in scene.collection.children:
        if col.name[0] in '甲乙丙丁戊己庚辛壬癸':col.hide_viewport=col.hide_render=False
    scene.frame_set(1)
    objs=[o for o in scene.objects if o.type=='MESH' and o.name!='影棚弧幕']
    objs.sort(key=lambda o:(o.get('装束',0),o.name))
    static=[o for o in objs if not any(k.type=='ARMATURE' for k in o.modifiers)]
    size=len(static)+B
    keys=['朝后听','拢指提铃'] if idx==0 else ['眨眼','忍笑','开口','挑眉'] if idx==1 else []
    skeys={};curves=[];geometry=[];faces=[[] for _ in range(1+max(o.get('装束',0) for o in objs))]
    n0=0;bounds=[1e3,-1e3]
    for o in objs:
        mesh=o.data
        n=len(mesh.vertices);mesh.calc_loop_triangles()
        slot=o.get('装束',0)
        if not n:raise RuntimeError(o.name)
        tris=arr(mesh.loop_triangles,'vertices','i',3)
        faces[slot].append(tris+n0)
        co=arr(mesh.vertices,'co','f',3)
        norm=arr(mesh.vertices,'normal','f',3)
        if np.max(abs(co))>3:raise RuntimeError((o.name,'模型尺寸异常',np.max(abs(co))))
        assert np.isfinite(co).all() and np.isfinite(norm).all()
        colors=surface(mesh,o.name)
        joints=np.zeros((n,4),'u1');weight=np.zeros((n,4),'f')
        if o in static:
            joints[:,0]=B+static.index(o);weight[:,0]=1
        else:
            mapping=np.array([lookup[v.name]for v in o.vertex_groups])
            for k,v in enumerate(mesh.vertices):
                for j,g in enumerate(v.groups):
                    if j>3:raise RuntimeError(o.name+' 权重超过四个')
                    joints[k,j]=mapping[g.group]
                    weight[k,j]=g.weight
            if abs(weight.sum(axis=1)-1).max()>.001:
                raise RuntimeError((o.name,'骨骼权重异常',weight.sum(axis=1).min(),weight.sum(axis=1).max()))
        delta=np.zeros((n,3*len(keys)),'<i2')
        bent=norm.copy()
        if mesh.shape_keys:
            for k in list(mesh.shape_keys.key_blocks)[1:]:
                if k.name not in keys:continue
                skeys[k.name]=k
                which=keys.index(k.name)
                diff=arr(k.data,'co','f',3)-co
                delta[:,3*which:3*which+3]=np.rint(diff*75000).clip(-32766,32766)
                if k.name=='拢指提铃':
                    bent=np.asarray(k.normals_vertex_get(),dtype='f').reshape(-1,3)
        geometry.append((np.rint(co*9900).astype('<i2'),np.rint(norm*127).astype('i1'),colors,joints,np.rint(weight*255).astype('u1'),delta,np.rint(bent*127).astype('i1')))
        n0+=n
    assert len(skeys)==len(keys)
    mats=[];palms=[]
    # 两侧掌心跟随实际腕骨，浏览时可追看一只手从垂放到提铃或拉袖的完整过程。
    hands=[]
    for side,label in ((-1,'LeftHand'),(1,'RightHand')):
        restpt=arm.data.bones[label].matrix_local.translation
        pt=restpt+Vector((side*.2835,.7422,-.6073))*.082+Vector((-side*.721,-.2524,-.645))*.012
        hands.append((lookup[label],pt))
    if idx==3 and '提灯掌心' in arm:hands.append((lookup['RightHand'],Vector(arm['提灯掌心'])))
    rest=[arm.data.bones[n].matrix_local.inverted() for n in labels]
    step=1 if idx<2 else 4
    scale=arm.scale.z
    from mathutils import Matrix as Mat
    fit=Mat.Diagonal(Vector((arm.scale.x/scale,arm.scale.y/scale,1,1)))
    clips=[(m.name,m.frame) for m in sorted(scene.timeline_markers,key=lambda m:m.frame)]
    for frame in range(1,scene.frame_end+1,step):
        scene.frame_set(frame)
        pose=[arm.pose.bones[n].matrix@rest[i] for i,n in enumerate(labels)]
        palms.append([[round(x,5),round(z,5),round(y,5)] for x,y,z in (fit@pose[j]@p for j,p in hands)])
        pose.extend(arm.matrix_world.inverted()@o.matrix_world for o in static)
        matrices=np.array([tuple(map(tuple,fit@m))for m in pose],dtype='<f4')
        assert np.isfinite(matrices).all()
        mats.append(matrices[:,:3,:].copy())
        curves.append([skeys[n].value for n in keys])
    out=io.BytesIO()
    # 按通道连续保存，索引差分使相邻三角面更紧凑。
    for j in range(7 if idx==0 else 6):
        a=np.concatenate([g[j] for g in geometry])
        out.write(np.ascontiguousarray(a.T).tobytes())
    counts=[]
    for family in faces:
        if not family:raise ValueError('缺少一套换装 '+name)
        f=np.concatenate(family).ravel()
        assert f.min()>=0 and f.max()<n0
        counts.append(f.size)
        delta=np.diff(f,prepend=0).astype('<i4')
        out.write(delta.tobytes())
    out.write(np.asarray(mats,'<f4').tobytes())
    out.write(np.asarray(curves,'<f4').tobytes())
    meta={'idx':idx,'name':name,'v':n0,'n':counts,'bones':size,'scale':round(scale,4),'clips':clips,'frames':scene.frame_end,'step':step,'shapes':len(keys),'ms':len(mats),'palms':palms}
    raw=out.getvalue()
    src=base64.b64encode(zlib.compress(raw,6)).decode('ascii')
    dst=TARGET/(name+'.js')
    dst.write_text('window.上台('+json.dumps(meta,ensure_ascii=False)+',"'+src+'");\n')
    print(name, '模型重开通过',n0,'顶点',B,'骨',scene.frame_end,'帧','预览',round(len(src)/1048576,2),'兆',flush=True)
    cache.clear()
if __name__=='__main__':
    for x in args[0].split(','):archive(int(x))
