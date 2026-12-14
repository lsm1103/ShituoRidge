"""渲染实景、全段动画或三点机位表。示例见制作说明。"""
import bpy,sys,os,math,time,re,subprocess,json
from pathlib import Path
import argparse
ap=argparse.ArgumentParser()
ap.add_argument('folder',type=Path)
ap.add_argument('--width',type=int,default=2560)
ap.add_argument('--samples',type=int,default=36)
ap.add_argument('--grey',action='store_true')
ap.add_argument('--metal',action='store_true')
ap.add_argument('--animate',action='store_true')
ap.add_argument('--test',action='store_true')
ap.add_argument('--tour',action='store_true',help='连续镜头的内存和反弹预算，保留相机、水镜、体积与实体粒子')
ap.add_argument('--again',action='store_true')
ap.add_argument('--side',action='store_true',help='从同一时刻的别景相机拍单帧')
ap.add_argument('--frames',nargs='*',type=int,default=[])
ap.add_argument('--shots',nargs='*',type=int,default=[])
ap.add_argument('--start',type=int,default=0)
ap.add_argument('--end',type=int,default=9999)
ap.add_argument('--step',type=int,default=1)
ap.add_argument('--shutter',type=float,default=0,help='以每帧为单位的快门长度，0 表示关闭运动模糊')
arg=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
s=bpy.context.scene
r=s.render
root=arg.folder.resolve()
root.mkdir(parents=True,exist_ok=True)
if arg.tour and arg.animate:
    # 长片按镜头重开工程。留出在两镜之间释放图形设备、检查游戏的空当。
    pause=root/'镜间暂停'
    if pause.is_file():
        print('已在镜间暂停。移走临时帧目录下的「镜间暂停」文件即可继续。',flush=True)
        while pause.is_file():time.sleep(2)
    # 一镜只读取一次。长镜已有前半段时，续拍应使用相同上限。
    limits=root/'逐镜采样.json'
    if limits.is_file() and len(arg.shots)==1:
        key=str(arg.shots[0])
        limit=json.loads(limits.read_text()).get(key,arg.samples)
        if type(limit) is not int or not 1<=limit<=arg.samples:
            ap.error('逐镜采样须为正整数，且不能超过命令行指定的上限')
        arg.samples=limit
        print('本镜采样上限',key,limit,flush=True)
r.resolution_percentage=100
r.resolution_x=arg.width
r.resolution_y=round(arg.width*9/16)
r.use_file_extension=True
r.use_persistent_data=not arg.grey
r.image_settings.color_mode='RGB'
r.image_settings.file_format='JPEG' if arg.animate or arg.grey or arg.test else 'PNG'
r.image_settings.quality=93 if arg.grey else 97
r.image_settings.color_depth='8'
if arg.grey:
    r.engine='BLENDER_WORKBENCH';s.display.render_aa='FXAA' if arg.animate else '5'
    r.use_compositing=False
    v=s.display.shading
    v.light='STUDIO';v.studio_light='paint.sl'
    v.color_type='SINGLE';v.single_color=(.58,.58,.58)
    v.show_cavity=True;v.cavity_type='WORLD';v.show_shadows=False
    s.display.matcap_ssao_distance=.46
    s.display.matcap_ssao_samples=8
    s.display.matcap_ssao_attenuation=.62
    s.view_settings.view_transform='Standard'
    # 针叶与细枝带透明裁片，工作台灰模去掉叶片底板，保留枝干。
    import numpy as np
    for o in list(s.objects):
        if o.type!='MESH':continue
        if any(c.name.startswith(('七 ·','八 ·')) for c in o.users_collection):
            o.hide_render=True
            continue
        m=o.data
        hide=[i for i,a in enumerate(m.materials) if a and a.name in {'Grass','Fern','Leaf','Cedar','Spray','Sumac','Glint','Drizzle','Veil'}]
        if not hide:continue
        keys=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('material_index',keys)
        show=~np.isin(keys,hide)
        if not show.any():
            o.hide_render=True;continue
        if show.all():continue
        xyz=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',xyz)
        tri=np.empty(len(m.loops),'i4');m.loops.foreach_get('vertex_index',tri)
        tri=tri.reshape(-1,3)[show].ravel()
        new=bpy.data.meshes.new(o.name+'·素面')
        new.vertices.add(len(xyz)//3);new.vertices.foreach_set('co',xyz)
        new.loops.add(len(tri));new.loops.foreach_set('vertex_index',tri)
        new.polygons.add(len(tri)//3);new.polygons.foreach_set('loop_start',np.arange(0,len(tri),3,dtype='i4'))
        new.update(calc_edges=True);o.data=new
else:
    r.engine='CYCLES';s.cycles.samples=arg.samples
    s.cycles.use_denoising=True
    s.cycles.use_adaptive_sampling=True
    r.use_motion_blur=arg.shutter>0
    r.motion_blur_shutter=max(.0,min(arg.shutter,1.))
    if arg.tour:
        c=s.cycles
        r.use_simplify=True
        c.texture_limit_render='2048'
        c.max_bounces=3;c.glossy_bounces=2;c.diffuse_bounces=1
        c.caustics_reflective=c.caustics_refractive=False
        c.volume_max_steps=44;c.volume_step_rate=4.2;c.transparent_max_bounces=10
        c.denoising_prefilter='FAST';c.denoising_quality='HIGH'
        c.use_animated_seed=False;c.light_sampling_threshold=.016
        c.adaptive_threshold=.065;c.adaptive_min_samples=5
        if hasattr(s.world.cycles,'sample_map_resolution'):
            s.world.cycles.sampling_method='MANUAL'
            s.world.cycles.sample_map_resolution=512
    if arg.metal:
        p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL'
        p.get_devices_for_type('METAL')
        for d in p.devices:d.use=d.type=='METAL'
        s.cycles.device='GPU'
        print('启用设备',[(d.name,d.use) for d in p.devices],flush=True)
    else:s.cycles.device='CPU'
plan=[]
if arg.side:
    if arg.animate or arg.test or arg.frames:ap.error('别景仅取各镜中间时刻')
    # 临时解绑主轨切镜标记，防止求值时把静物相机切回主镜。未保存改动到总景文件。
    for m in s.timeline_markers:m.camera=None
    for cam in sorted((o for o in s.objects if o.type=='CAMERA' and '别景' in o),key=lambda c:c['别景']):
        if arg.shots and cam['别景'] not in arg.shots:continue
        dest=root/(cam.name+('.jpg' if arg.grey else '.png'))
        plan.append((cam['定景'],cam,dest))
for marker in sorted(s.timeline_markers,key=lambda m:m.frame):
    cam=marker.camera
    if cam is None or '首帧' not in cam:continue
    no=int(cam.name[:2])
    if arg.shots and no not in arg.shots:continue
    a,b,c=cam['首帧'],cam['定景'],cam['尾帧']
    if arg.frames:frames=[f for f in arg.frames if a<=f<=c]
    elif arg.animate:frames=range(a,c+1,arg.step)
    else:frames=(a,b,c) if arg.test else [b]
    for frame in frames:
        if not arg.start<=frame<=arg.end:continue
        name=(f'{frame:05d}' if arg.animate else f'{cam.name}'+(f'-{frame:04d}' if arg.test or arg.frames else ''))
        plan.append((frame,cam,root/(name+('.jpg' if r.image_settings.file_format=='JPEG' else '.png'))))
assert plan,'选定的镜头不在本段时间线上'

def wait_for_power():
    """笔记本渲染长片时，在帧间保护已经完成的工作。不改系统电源设置。"""
    if sys.platform!='darwin' or arg.grey or not (arg.tour or arg.metal):return
    waiting=False
    while True:
        try:
            state=subprocess.check_output(['/usr/bin/pmset','-g','batt'],text=True,timeout=4)
        except (OSError,subprocess.SubprocessError):return
        value=re.search(r'(\d+)%;\s*([^;]+)',state)
        if not value:return
        level,mode=int(value[1]),value[2].strip()
        charging="'AC Power'" in state and mode in ('charging','charged')
        # 高采样定景有时持续数分钟，比动画帧多留一段退出余量。
        stop=7 if arg.animate else 10
        if level>(stop+3 if waiting else stop) or (charging and level>=(5 if waiting else 3)):
            if waiting:print('电量已恢复，接着取景。',flush=True)
            return
        if not waiting:print(f'电量仅剩 {level}%，已在完整帧之间暂停，等待充电。',flush=True)
        waiting=True
        time.sleep(15)

for frame,cam,path in plan:
    if not arg.again and path.is_file() and path.stat().st_size>1000:continue
    wait_for_power()
    start=time.monotonic()
    s.frame_set(frame);s.camera=cam
    # 先写临时图再替换，崩溃续渲时跳过的只能是已保存完成的画面。
    temp=path.with_name('.取景-'+path.name)
    r.filepath=str(temp)
    status=bpy.ops.render.render(write_still=True)
    if 'FINISHED' not in status or not temp.exists():raise SystemExit('渲染中断，保留已完成的画面')
    temp.replace(path)
    print('取景',frame,cam.name,'%.3f 秒'%(time.monotonic()-start),flush=True)
