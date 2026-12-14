"""两地使用同一张连续时间表。位置和注视点均使用三维二次曲线，不对图片作任何变换。"""
import bpy,json,math
from mathutils import Vector
from pathlib import Path

def positions(xyz):
    return Vector((xyz[0],xyz[2],xyz[1]))

def add_extra_views(scene):
    """设置驻足时的独立机位。相片借用主镜中间帧的钟、云、幡和水车姿态。"""
    alternate=json.loads(Path(__file__).with_name('别景.json').read_text())
    collection=bpy.data.collections.new('别景 · 选中相机按 Control + 数字键盘 0 取景')
    scene.collection.children.link(collection)
    for mark in sorted(scene.timeline_markers,key=lambda k:k.frame):
        main=mark.camera
        if not main or '首帧' not in main:continue
        k=int(main.name[:2])
        pose=alternate[k-1]
        assert main.name[3:]==pose['shot']
        title=f"{k:02d}-"+pose['title']
        lens=bpy.data.cameras.new(title)
        lens.lens=pose['lens'];lens.sensor_width=36;lens.sensor_fit='HORIZONTAL'
        lens.clip_start=.043;lens.clip_end=920
        if pose['focus']>0:
            lens.dof.use_dof=True
            lens.dof.focus_distance=pose['focus']
            lens.dof.aperture_fstop=pose['stop']
            lens.dof.aperture_blades=8
        eye=bpy.data.objects.new(title,lens)
        collection.objects.link(eye)
        eye.location=positions(pose['eye']);eye.rotation_mode='QUATERNION'
        eye.rotation_quaternion=(positions(pose['aim'])-eye.location).to_track_quat('-Z','Y')
        eye['别景']=k;eye['定景']=main['定景'];eye['原镜']=main.name
        lens.display_size=.28
    scene['另一个角度']='别景相机不占用主时间线。先跳到相机属性中的定景帧，再切换相机，或用取景脚本一次渲染。'
    return collection

def evaluate(data,u):
    return Vector((1-u)**2*data[i]+2*(1-u)*u*data[3+i]+u*u*data[6+i] for i in (0,2,1))

def arrange(scene,rigs,ridge,resources):
    route=json.loads((resources/'Scape/Journey.json').read_text())
    scene.render.fps=rate=route['rate']
    scene.render.resolution_x=2560
    scene.render.resolution_y=1440
    scene.render.resolution_percentage=100
    scene['时间表']='按 24 帧取样，两个工程顺接。镜头轨迹位于同源游戏工程 Scape/Journey.json。'
    scene.timeline_markers.clear()
    f=1
    cameras=[]
    for i,shot in enumerate(route['shots']):
        start=f
        count=round(shot['seconds']*rate)
        f+=count
        if shot['place']!=int(not ridge): continue
        label=f"{i+1:02d}-"+shot['name']
        if not cameras:scene.frame_start=start
        scene.frame_end=f-1
        data=bpy.data.cameras.new(label)
        data.lens=shot['lens'];data.sensor_width=36;data.clip_start=.043;data.clip_end=920
        cam=bpy.data.objects.new(label,data)
        cam.rotation_mode='QUATERNION'
        rigs.objects.link(cam)
        cam['首帧']=start;cam['定景']=start+count//2;cam['尾帧']=f-1
        prev=None
        speed=turn=0
        for index in range(count):
            t=index/(count-1)
            u=.48*t+.52*t*t*(3-2*t)
            p=evaluate(shot['path'],u);target=evaluate(shot['aim'],u)
            view=target-p
            q=view.to_track_quat('-Z','Y')
            if prev:
                if q.dot(prev[1])<0:q.negate()
                speed=max(speed,rate*(p-prev[0]).length)
                turn=max(turn,rate*math.degrees(q.rotation_difference(prev[1]).angle))
            prev=p,q
            cam.location=p;cam.rotation_quaternion=q
            cam.keyframe_insert('location',frame=start+index,group='镜头位移')
            cam.keyframe_insert('rotation_quaternion',frame=start+index,group='光轴')
        for lay in cam.animation_data.action.layers:
            for strip in lay.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for pt in curve.keyframe_points:pt.interpolation='LINEAR'
        cam['峰值移速']=speed;cam['峰值角速度']=turn
        print(label,start,f-1,'最大移速 %.2f 米/秒，最大转速 %.2f 度/秒'%(speed,turn),flush=True)
        marker=scene.timeline_markers.new(label,frame=start);marker.camera=cam
        cameras.append(cam)
    add_extra_views(scene)
    scene.camera=cameras[0]
    scene.frame_set(cameras[0]['定景'])
    scene.render.filepath='//../实机记录/入岭听泉/终渲/'+cameras[0].name+'.png'
    # 渡口从第 43 秒才上镜，必须保证第一圈后连续转动。水车与船均从统一的零秒算起。
    if not ridge:
        wheel=bpy.data.objects.get('水碓·木轮')
        for curve in wheel.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for pt in curve.keyframe_points:
                pt.co[0]=1+(pt.co[0]-1)*rate/30
            curve.extrapolation='LINEAR'
            curve.update()
        ship=bpy.data.objects['渡船']
        # 游戏先绕纵轴侧倾，再绕横轴俯仰。交换了高度与纵深后，纵轴对应这里的 Y。
        ship.rotation_mode='YXZ'
        for frame in range(scene.frame_start-1,scene.frame_end+2):
            seconds=(frame-1)/rate
            ship.location.z=.039*math.sin(seconds*1.827)+.019*math.sin(seconds*.622)
            # 游戏的竖直轴和纵深轴在这里互换，同时反向转角以维持同一手性。
            ship.rotation_euler.x=-math.radians(.431)*math.sin(seconds*1.087)
            ship.rotation_euler.y=-math.radians(.917)*math.sin(seconds*1.553)
            ship.keyframe_insert('location',index=2,frame=frame,group='江水起伏')
            ship.keyframe_insert('rotation_euler',index=0,frame=frame,group='俯仰')
            ship.keyframe_insert('rotation_euler',index=1,frame=frame,group='侧倾')
        scene.frame_set(cameras[0]['定景'])
    scene['阅读']='空格播放分镜。时间线上切换相机，数字键盘 0 回取景。所有镜位与游戏的游览模式共用曲线。'

