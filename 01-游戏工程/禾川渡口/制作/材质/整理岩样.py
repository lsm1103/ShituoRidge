"""在 Blender 中把两组公开扫描件整理为三档带纹理坐标的地貌样本。"""
from pathlib import Path
import numpy as np, sys, bpy, json, hashlib
D=Path(__file__).resolve().parent
source=Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else D/'目录'
shore='--崖岸' in sys.argv
meta=json.loads((D/('崖岸清单.json' if shore else '雨后清单.json')).read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
collection={}
def gltf(k):
    def get(f):
        b=(source/(k+f)).read_bytes()
        assert hashlib.md5(b).hexdigest()==meta[k]['文件'][k+f]['md5']
        return b
    index=json.loads(get('.gltf'));buffer=get('.bin')
    def array(i):
        a=index['accessors'][i];view=index['bufferViews'][a['bufferView']]
        assert 'byteStride' not in view
        size={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
        dt={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        return np.frombuffer(buffer,dt,a['count']*size,view.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,size)
    for mesh in index['meshes']:
        prim=mesh['primitives'][0]
        a=prim['attributes']
        xyz=array(a['POSITION']);uv=array(a['TEXCOORD_0']).copy();uv[:,1]=1-uv[:,1]
        tr=array(prim['indices']).astype('i4').reshape(-1,3)
        yield xyz,uv,tr
def produce(key,points,uv,t,levels):
    mesh=bpy.data.meshes.new(key)
    mesh.vertices.add(len(points));mesh.vertices.foreach_set('co',points.ravel())
    mesh.loops.add(t.size);mesh.loops.foreach_set('vertex_index',t.ravel())
    mesh.polygons.add(len(t));mesh.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype='i4'))
    mesh.update();mesh.uv_layers.new(name='岩色').data.foreach_set('uv',uv[t.ravel()].ravel())
    o=bpy.data.objects.new(key,mesh);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
    # 合并原始纹理岛接缝上的重合顶点，保留每个面角各自的纹理坐标。
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.00001)
    bpy.ops.object.mode_set(mode='OBJECT')
    center=(points.max(0)+points.min(0))*.5;radius=np.maximum(.01,(points.max(0)-points.min(0))*.5)
    for li,target in enumerate(levels):
        dec=o.modifiers.new('随距离减面','DECIMATE')
        dec.ratio=min(1.,target/len(o.data.polygons));dec.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=dec.name)
        a=o.data
        v=np.empty(len(a.vertices)*3,'f4');a.vertices.foreach_get('co',v);v=v.reshape(-1,3)
        n=np.empty(len(a.vertices)*3,'f4');a.vertices.foreach_get('normal',n);n=n.reshape(-1,3)
        ix=np.empty(len(a.loops),'i4');a.loops.foreach_get('vertex_index',ix)
        tx=np.empty(len(ix)*2,'f4');a.uv_layers.active.data.foreach_get('uv',tx);tx=tx.reshape(-1,2)
        _,sel,inverse=np.unique(np.column_stack((ix,np.rint(tx*1e5).astype('i4'))),axis=0,return_index=True,return_inverse=True)
        coord=v[ix[sel]]
        norm=n[ix[sel]]
        if not li:print(key,'尺寸',radius*2,'朝向',norm.mean(0),'三角面',len(inverse)//3,flush=True)
        collection[key+str(li)]=np.column_stack(((coord-center)/radius,norm*radius,tx[sel])).astype('f4')
        collection[key+str(li)+'t']=inverse.reshape(-1,3).astype('i4')
    o.select_set(False);bpy.data.objects.remove(o,do_unlink=True)
if shore:
    for ref,names,tiers in [('mountainside',['Scarp'],[21500,5200,1280,370]),('rock_face_01',['Shelf'],[8500,1700,464,140]),
                          ('rock_face_02',['Layer'],[8200,2100,526,171]),('pine_roots',['Root','RootDark'],[8400,1850,574])]:
        for i,g in enumerate(gltf(ref)):produce(names[i],*g,tiers)
    with (D/'崖岸.bin').open('wb') as out:
        out.write(b'CS01')
        for k,v in collection.items():
            out.write((k+'\n').encode('ascii'))
            np.save(out,v,allow_pickle=False)
    print('断壁、石台和松根',len(collection)//2,'组采样')
else:
    for i,g in enumerate(gltf('coastal_cliff_02')):produce('wall',*g,[19500,4700,1200])
    for i,g in enumerate(gltf('rock_moss_set_02')):produce('m'+str(i),*g,[1180,284,75])
    np.savez_compressed(D/'岩样.npz',**collection)
    print('三档岩样已完成',len(collection))
