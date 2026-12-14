"""双人镜头按世界坐标检查。只比较不同部件，不对同一个部件内部的相邻面计数。"""
import bpy,sys,tempfile,subprocess,ctypes as ct,numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent
def check(S,arms,full=False):
    data=[];names=[];tri=[];n=0
    for arm in arms:
        for ob in arm.users_collection[0].objects:
            if ob.type!='MESH':continue
            me=ob.data;me.calc_loop_triangles()
            t=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',t)
            data.append((ob,n,n+len(me.vertices)))
            names.append((arm.name,ob.name));tri.append(t.reshape(-1,3)+n);n+=len(me.vertices)
    flat=np.ascontiguousarray(np.concatenate(tri),'i')
    offset=np.cumsum([0]+[len(t) for t in tri],dtype='i')
    points=np.empty((n,3),'f')
    pairs=[]
    def test(a,b):
        if '前臂与手' in a:
            if a[0]==b[0] and ('通袖' in b or '收口袖' in b or '广袖' in b or '袖山' in b):return False
            return True
        return '檀珠' in a and any(t in b for t in ('旧铜计数牌','羽下脊','外袍','垂尾','结带','领羽','垂褶','袖','褪金袍','穿绳','腰'))
    for i,(person,a) in enumerate(names):
        for j,(p,b) in enumerate(names[:i]):
            if person!=p or test(a,b) or test(b,a):pairs.append((i,j))
    idx=np.ascontiguousarray(pairs,'i');frames=range(1,49) if full else (1,24,48)
    hits=np.zeros((len(frames),len(idx)),'i')
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'joint.dylib'
        subprocess.run(['c++','-std=c++17','-O3','-dynamiclib',str(HERE/'相交.cpp'),'-o',str(p)],check=True)
        lib=ct.CDLL(str(p));test=lib.inspect
        test.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_void_p];test.restype=None
        for k,frame in enumerate(frames):
            S.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            for o,a,b in data:
                q=o.evaluated_get(graph);v=points[a:b]
                q.data.vertices.foreach_get('co',v.ravel())
                w=np.asarray(q.matrix_world,'f');v[:]=v@w[:3,:3].T+w[:3,3]
            assert np.isfinite(points).all()
            test(points.ctypes.data,flat.ctypes.data,len(data),offset.ctypes.data,len(idx),idx.ctypes.data,hits[k].ctypes.data)
    reports=[f'双人镜头　复核 {len(frames)} 帧　每帧 {len(idx)} 对　检出相交 {int((hits.max(1)>0).sum())} 帧',
      '按最终姿势查两人之间的网格、每人前臂和手与其他部位、檀珠与袖袍和铜牌。未查同侧袖筒包住的前臂、绒毛实例、布层之间和场景物件。']
    for w,(a,b) in enumerate(idx):
        if hits[:,w].max():reports.append(names[a][1]+' × '+names[b][1]+'　'+str(int((hits[:,w]>0).sum()))+'帧，峰值 '+str(hits[:,w].max()))
    print('\n'.join(reports),flush=True)
    if full:(HERE.parent/'校验/对稿/双人复核.txt').write_text('\n'.join(reports)+'\n')
    S.frame_set(1)
    return not hits.max()
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(HERE.parent/'模型/照面.blend'),load_ui=False,use_scripts=False)
    S=bpy.context.scene
    assert all(Path(bpy.path.abspath(lib.filepath)).exists() for lib in bpy.data.libraries)
    arms=[ob for ob in S.objects if ob.type=='ARMATURE']
    assert len(arms)==2 and S.camera and S.frame_end==48
    if not check(S,arms,True):raise SystemExit(1)
    if '出图' in sys.argv:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='METAL';prefs.get_devices()
        for d in prefs.devices:d.use=d.type=='METAL'
        S.cycles.device='GPU';S.cycles.adaptive_threshold=.035
        S.render.use_persistent_data=True
        for fr,label,width,quality in [(1,'照面',1792,36),(24,'半程',1280,21),(48,'近景',1440,26)]:
            S.frame_set(fr);S.render.resolution_x=width;S.render.resolution_y=width*9//16;S.cycles.samples=quality
            S.render.filepath=str(HERE.parent/'校验/对稿'/(label+'.png'))
            bpy.ops.render.render(write_still=True)
