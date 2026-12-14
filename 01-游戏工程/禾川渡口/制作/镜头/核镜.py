"""读取重新打开的总景，按实际曲线逐帧复核位置、视轴、光学焦距和动画，不需要再执行装配脚本。"""
from pathlib import Path
import bpy,sys,csv,json,math
from mathutils import Vector,Quaternion

def curves(obj):
    return [fc for layer in obj.animation_data.action.layers for strip in layer.strips
            for bag in strip.channelbags for fc in bag.fcurves]

def travel(values,u):
    return Vector([(1-u)**2*values[i]+2*(1-u)*u*values[i+3]+u*u*values[i+6] for i in (0,2,1)])

def check_eaves(scene,cam):
    """沿松亭主镜验风铎绦带的自由端。用求值后的真实网格排除整座亭子一起移动。"""
    import numpy as np
    obj=scene.objects['听瀑·松亭']
    mesh=obj.data
    points=len(mesh.vertices)
    freedom=np.empty(points,'f4')
    mesh.attributes['幡尾'].data.foreach_get('value',freedom)
    mov=freedom>0
    kinds=np.empty(len(mesh.polygons),'i4')
    mesh.polygons.foreach_get('material_index',kinds)
    verts=np.empty(len(mesh.loops),'i4')
    mesh.loops.foreach_get('vertex_index',verts)
    cloth=np.zeros(points,bool)
    cloth[verts.reshape(-1,3)[kinds==mesh.materials.find('Flag')]]=True
    assert np.all(cloth[mov]) and np.any(mov),'请复核亭子上的风绦权重'
    def read(v):
        xyz=np.empty(3*points,'f4')
        v.foreach_get('co',xyz)
        return xyz.reshape(-1,3)
    rest=read(mesh.vertices)
    frames=[]
    for number in range(cam['首帧'],cam['尾帧']+1,6):
        scene.frame_set(number)
        sample=read(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices)
        assert np.max(np.abs(sample[~mov]-rest[~mov]))<1e-5,'风吹动了不该摆动的顶点'
        frames.append(sample[mov])
    spans=np.linalg.norm(np.ptp(np.array(frames),axis=0),axis=1)
    for side in (rest[mov,0]<2.19,rest[mov,0]>2.19):
        assert side.any() and spans[side].max()>.009,'檐铎飘带未摆动'
    print('松亭檐铎',len(frames),'个时刻，',int(mov.sum()),'个绦带顶点受风，位置包围盒最大对角线 %.2f 毫米。梁柱和挂点固定。'%(1000*spans.max()))

def check(scene,ridge,here):
    route=json.loads((here.parent/'Hechuan/Assets/Resources/Scape/Journey.json').read_text())
    rate=route['rate'];assert scene.render.fps==rate and scene.render.fps_base==1
    assert (scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage)==(2560,1440,100)
    assert scene.render.engine=='CYCLES' and scene.render.use_compositing and scene.cycles.use_denoising
    t=scene.compositing_node_group
    assert t and any(n.type=='GLARE' for n in t.nodes) and any(n.type=='GROUP_OUTPUT' and n.inputs[0].is_linked for n in t.nodes)
    vol=[o for o in scene.objects if o.name and o.type=='MESH' and any(c.name.startswith('七 ·') for c in o.users_collection)]
    assert len(vol)>=(8 if ridge else 4)
    for o in vol:
        assert not o.hide_render and any(n.type=='OUTPUT_MATERIAL' and n.inputs['Volume'].is_linked for n in o.active_material.node_tree.nodes)
    particles=[o for o in scene.objects if '粒数' in o]
    flags=[o for o in scene.objects if o.modifiers.get('山风吹幡')]
    assert len(particles)>=(7 if ridge else 3) and len(flags)>0
    for o in particles:
        kinds={n.bl_idname for n in o.modifiers[0].node_group.nodes}
        assert {'GeometryNodeInputSceneTime','GeometryNodeSetPosition','GeometryNodeInstanceOnPoints'}<=kinds
    print('空间检查',len(vol),'团体积雾',len(flags),'组风幡',sum(o['粒数'] for o in particles),'个三维粒子发射点')
    # 查询依赖图中真实求值过的实例，任意两次取样都须存在且发生位移。
    def positions(f):
        scene.frame_set(f)
        deps=bpy.context.evaluated_depsgraph_get()
        hairs={}
        for d in deps.object_instances:
            if d.is_instance and d.parent and '粒数' in d.parent.original:
                key=d.parent.original.name
                if key not in hairs:hairs[key]=d.matrix_world.translation.copy()
        return hairs
    a=positions(scene.frame_start);b=positions(scene.frame_start+3)
    common=a.keys()&b.keys()
    assert len(common)==len(particles),(len(a),len(b),len(particles))
    assert all((a[x]-b[x]).length>1e-6 for x in common)
    print('实测随时间移动的粒子组',len(common))
    marker={m.frame:m.camera for m in scene.timeline_markers if m.camera}
    assert len(marker)==(10 if ridge else 4)
    if ridge and scene.objects.get('听瀑·松亭') and scene.objects['听瀑·松亭'].modifiers.get('山风吹幡'):
        check_eaves(scene,next(c for c in marker.values() if c.name.endswith('松亭侧影')))
    cursor=1;rows=[]
    for i,s in enumerate(route['shots']):
        start=cursor;count=round(s['seconds']*rate);cursor+=count
        if s['place']!=int(not ridge):continue
        o=marker[start]
        assert o and o.name==f"{i+1:02d}-"+s['name']
        assert (o['首帧'],o['定景'],o['尾帧'])==(start,start+count//2,cursor-1)
        assert abs(o.data.lens-s['lens'])<1e-4 and o.data.sensor_width==36
        channels={(c.data_path,c.array_index):c for c in curves(o)}
        assert len(channels)==7 and all(len(c.keyframe_points)==count for c in channels.values())
        maxerr=maxangle=0.
        for f in range(start,cursor):
            v=Vector([channels['location',k].evaluate(f)for k in range(3)])
            q=Quaternion([channels['rotation_quaternion',k].evaluate(f)for k in range(4)])
            direction=q@Vector((0,0,-1))
            j=(f-start)/(count-1);u=.48*j+.52*j*j*(3-2*j)
            p=travel(s['path'],u);target=travel(s['aim'],u)
            maxerr=max(maxerr,(v-p).length)
            maxangle=max(maxangle,math.degrees((direction-(target-p).normalized()).length))
            fx=math.degrees(2*math.atan(18/o.data.lens))
            fy=math.degrees(2*math.atan(18*9/16/o.data.lens))
            rows.append([f,s['name'],f'{(f-1)/rate:.6f}',*[f'{d:.7f}' for d in (v.x,v.z,v.y,direction.x,direction.z,direction.y,o.data.lens,fx,fy)]])
        assert maxerr<.0001 and maxangle<.0003,(o.name,maxerr,maxangle)
        for frame in (start,start+count//2,cursor-1):
            scene.frame_set(frame);assert scene.camera==o,(frame,o.name,scene.camera.name)
        print(o.name,count,'帧，位置最大误差 %.7f 米，光轴误差上限 %.7f 度'%(maxerr,maxangle))
    assert cursor==1441 and len(rows)==scene.frame_end-scene.frame_start+1
    assert rows[0][0]==scene.frame_start and rows[-1][0]==scene.frame_end
    if ridge:
        for o in scene.objects:
            if o.get('火盆'):
                assert any(v.name.startswith('铜门 · 炭火') and (v.location-o.location).length<.02 for v in vol)
        pivot=bpy.data.objects['九响铜钟·钟轴'];bell=bpy.data.objects['听泉·九响铜钟']
        assert bell.parent==pivot
        for f in (1,854,855,871,918,996,1032):
            scene.frame_set(f)
            s=max(0,(f-855)/rate)
            # 用钟口实际位置检验手性。运行版正角将下方钟口向纵深负方向推。
            swing=math.radians(6.11)*math.exp(-.31*s)*math.sin(2.37*s)
            lip=bell.matrix_world@(pivot.location-Vector((0,0,5.23)))
            expected=pivot.location-5.23*Vector((0,math.sin(swing),math.cos(swing)))
            assert (lip-expected).length<.0001,(f,lip,expected)
    else:
        wheel=bpy.data.objects['水碓·木轮']
        ship=bpy.data.objects['渡船']
        hand=bpy.data.objects['行人·雨伞与挑担']
        assert hand.users_collection and all(col.hide_render for col in hand.users_collection)
        print('空街复核：挑担和伞归入演员组，离线空景同步收起。')
        for f in (1033,1129,1177,1224,1273,1440):
            scene.frame_set(f)
            s=(f-1)/rate
            assert abs(wheel.rotation_euler.y-s*math.tau/33.6)<1e-5
            assert abs(ship.location.z-.039*math.sin(s*1.827)-.019*math.sin(s*.622))<1e-6
    dest=here.parent/'实机记录/入岭听泉/测量'
    points=[]
    extra=json.loads((here/'镜头/别景.json').read_text())
    for cam in sorted((o for o in scene.objects if o.type=='CAMERA' and '别景' in o),key=lambda o:o['别景']):
        i=cam['别景']
        alt=extra[i-1]
        assert cam['原镜']==f"{i:02d}-"+alt['shot'] and cam.name==f"{i:02d}-"+alt['title']
        main=scene.objects[cam['原镜']]
        assert cam['定景']==main['定景'] and not cam.animation_data
        eye=cam.matrix_world.translation;front=cam.matrix_world.to_quaternion()@Vector((0,0,-1))
        def pos(k):return Vector(alt[k][n] for n in (0,2,1))
        assert (eye-pos('eye')).length<.0001 and (front-(pos('aim')-eye).normalized()).length<.00001
        assert abs(cam.data.lens-alt['lens'])<.0001 and cam.data.sensor_width==36
        assert cam.data.dof.use_dof==(alt['focus']>0)
        if alt['focus']>0:
            assert abs(cam.data.dof.focus_distance-alt['focus'])<.0001
            assert abs(cam.data.dof.aperture_fstop-alt['stop'])<.0001
        points.append([i,alt['shot'],cam['定景'],*[f'{v:.7f}' for v in (eye.x,eye.z,eye.y,front.x,front.z,front.y,cam.data.lens)],alt['title']])
    assert len(points)==len(marker)
    print('别景相机',len(points),'个，焦距、位置、视线和焦点与分镜一致。')
    if '--导出轨迹' in sys.argv:
        dest.mkdir(parents=True,exist_ok=True)
        with (dest/('山岭机位.csv' if ridge else '渡口机位.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.writer(f)
            writer.writerow(('帧','场名','时间秒','横向','高度','纵深','朝右','朝上','朝前','焦距毫米','水平视角','垂直视角'))
            writer.writerows(rows)
        with (dest/('山岭别景.csv' if ridge else '渡口别景.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.writer(f)
            writer.writerow(('编号','原镜','定格帧','横向','高度','纵深','朝右','朝上','朝前','焦距毫米','标题'))
            writer.writerows(points)
    scene.frame_set(scene.frame_start)
    print('重开复核',len(rows),'帧，动画、镜头和真实三维粒子通过')

