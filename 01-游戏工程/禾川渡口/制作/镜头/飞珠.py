"""水珠与浮尘。每粒由位置、初速、寿命和相位决定，场景时间可倒放、跳转或逐帧重算。"""
import bpy,math,random
from 雨材 import Graph,wire

def tint(name,rgb,rough,emit):
    m=bpy.data.materials.new(name)
    if not m.node_tree:m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*rgb,1)
    b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=.614
    b.inputs['IOR'].default_value=1.333
    b.inputs['Emission Color'].default_value=(*rgb,1)
    b.inputs['Emission Strength'].default_value=emit
    return m

def rig(name,material,dust=False,wheel_rate=0,impact=False):
    t=bpy.data.node_groups.new(name,'GeometryNodeTree')
    t.interface.new_socket(name='发射点',in_out='INPUT',socket_type='NodeSocketGeometry')
    t.interface.new_socket(name='三维实例',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    g=Graph(t)
    def attr(key,vec=False):
        a=g.node('GeometryNodeInputNamedAttribute',key)
        a.data_type='FLOAT_VECTOR' if vec else 'FLOAT'
        a.inputs['Name'].default_value=key
        return a.outputs['Attribute']
    input=g.node('NodeGroupInput','发射点与初始条件')
    clock=g.node('GeometryNodeInputSceneTime','实秒')
    second=clock.outputs['Seconds']
    life=attr('寿命')
    cycle=life
    if wheel_rate:
        # 木轮的首帧是 1，炉火、水槽与倒放取景均使用同一条时间线。
        second=g.op('DIVIDE',g.op('SUBTRACT',clock.outputs['Frame'],1.),wheel_rate)
        cycle=33.6/18
    phase=g.op('FRACT',g.op('ADD',attr('相位'),g.op('DIVIDE',second,cycle)))
    age=g.op('MULTIPLY',phase,cycle)
    # 从真实重力加速度积分。水滴回落到它的发射面后才允许发出下一粒。
    v=attr('初速',True)
    travel=g.vec('SCALE',v,age)
    if dust:
        angle=g.op('MULTIPLY',phase,math.tau)
        motion=g.vec('SCALE',v,g.op('SINE',angle))
        drift=g.vec('SCALE',(.033,.027,.134),g.op('COSINE',angle))
        offset=g.vec('ADD',motion,drift)
    else:
        down=g.op('MULTIPLY',age,age)
        offset=g.vec('ADD',travel,g.vec('SCALE',(0,0,-4.905),down))
    if wheel_rate:
        # 一滴可飞过相邻叶板的间隔，触水后等同组的下一块，不让水滴在半空折返。
        cover=g.op('MULTIPLY',g.remap(age,0,.022,0,1),g.remap(g.op('SUBTRACT',life,age),0,.038,0,1))
        radius=g.op('MULTIPLY',attr('半径'),cover)
        vz=g.op('SUBTRACT',g.vec('DOT_PRODUCT',v,(0,0,1)),g.op('MULTIPLY',9.81,age))
        stretch=g.op('ADD',1.08,g.op('MULTIPLY',.043,g.op('ABSOLUTE',vz)))
        scale=g.node('ShaderNodeCombineXYZ','下落拉长',
                     {'X':radius,'Y':radius,'Z':g.op('MULTIPLY',radius,stretch)}).outputs[0]
    elif impact:
        # 小水珠沿当前速度方向留下短迹。顶点处竖向速度过零，不能始终朝上。
        velocity=g.vec('ADD',v,g.vec('SCALE',(0.,0.,-9.81),age))
        speed=g.op('SQRT',g.vec('DOT_PRODUCT',velocity,velocity))
        turn=g.node('FunctionNodeAlignRotationToVector','沿瞬时速度方向',{'Vector':velocity})
        turn.axis='Z'
        cover=g.remap(g.op('SINE',g.op('MULTIPLY',phase,math.pi)),0,.37,.024,1.)
        radius=g.op('MULTIPLY',attr('半径'),cover)
        trail=g.op('ADD',radius,g.op('MULTIPLY',.0038,g.op('MULTIPLY',speed,cover)))
        scale=g.node('ShaderNodeCombineXYZ','微滴的曝光长度',{'X':radius,'Y':radius,'Z':trail}).outputs[0]
    else:
        diameter=g.op('MULTIPLY',attr('半径'),g.remap(g.op('SINE',g.op('MULTIPLY',phase,math.pi)),0,.51,.015,1))
        scale=g.vec('SCALE',(1,1,1.18 if dust else 1.61),diameter)
    emit=g.node('GeometryNodeSetPosition','随时间位移',{'Geometry':input.outputs[0],'Offset':offset})
    droplet=g.node('GeometryNodeMeshIcoSphere','水滴',{'Radius':1.,'Subdivisions':1})
    shape=droplet.outputs[0]
    if wheel_rate or impact:
        smooth=g.node('GeometryNodeSetShadeSmooth','连续水面')
        wire(t,smooth.inputs[0],shape)
        shape=smooth.outputs[0]
    coat=g.node('GeometryNodeSetMaterial','表面反射',{'Geometry':shape,'Material':material})
    spray=g.node('GeometryNodeInstanceOnPoints','保留实例，避免为每粒复制网格',
        {'Points':emit.outputs[0],'Instance':coat.outputs[0],'Scale':scale})
    if impact:wire(t,spray.inputs['Rotation'],turn.outputs['Rotation'])
    if wheel_rate:wire(t,spray.inputs['Selection'],g.op('LESS_THAN',age,life))
    out=g.node('NodeGroupOutput','空间粒子')
    wire(t,out.inputs[0],spray.outputs[0])
    g.pack()
    return t

def specks(c,name,group,seed,at,extent,amount,diameter,vel,dust=False):
    rng=random.Random(seed);u=rng.uniform
    pts=[];vels=[];life=[];phase=[];rad=[]
    for i in range(amount):
        a=u(0,math.tau);r=math.sqrt(u(.0001,.999))
        pts.append((at[0]+extent[0]*r*math.cos(a),at[2]+extent[2]*r*math.sin(a),at[1]+u(-.5,.5)*extent[1]))
        angle=a+u(-.956,.956)
        radius=u(.148,1)*vel
        height=u(.19,.97)*vel
        vels.append((radius*math.cos(angle),radius*math.sin(angle),height))
        life.append(u(3.5,8.1) if dust else 2*height/9.81)
        phase.append(rng.random())
        rad.append(u(.31,1)**2*diameter)
    return emit_points(c,name,group,pts,vels,life,phase,rad,dust)

def emit_points(c,name,group,pts,vels,life,phase,rad,dust=False):
    m=bpy.data.meshes.new(name)
    o=bpy.data.objects.new(name,m);c.objects.link(o)
    m.from_pydata(pts,[],[])
    for key,data in [('初速',vels),('相位',phase),('寿命',life),('半径',rad)]:
        attr=m.attributes.new(key,'FLOAT_VECTOR' if key=='初速' else 'FLOAT','POINT')
        if key=='初速':attr.data.foreach_set('vector',[x for v in data for x in v])
        else:attr.data.foreach_set('value',data)
    m.update()
    mod=o.modifiers.new('浮尘' if dust else '弹道水珠','NODES');mod.node_group=group
    o.visible_shadow=False;o['粒数']=len(pts)
    o['运动']='随时间起伏的透光浮尘' if dust else '重力 9.81 米每二次方秒，碰到水面后再生'
    return o

def wheel_drops(count=1120):
    """两套引擎共用这组整数取样。坐标按木轮的横、高、轴深排列，最后交换后两轴。"""
    seed=0x5c53fd19
    def draw():
        nonlocal seed
        seed=(1664525*seed+1013904223)&0xffffffff
        return (seed>>8)/16777216
    yaw=math.radians(51.3)
    c,s=math.cos(yaw),math.sin(yaw)
    omega=math.tau/33.6
    for i in range(count):
        # 水槽先浇到右上叶斗。余水沿轮缘向下带，逐滴从前端面离开。
        upper=i%8<5
        theta=(.97+.338*draw()) if upper else (-.87+1.93*draw())
        r=3.18+(.321 if upper else .209)*draw()
        t=(draw()-.5)*.088
        a,b=math.cos(theta),math.sin(theta)
        x,y,z=r*a-t*b,r*b+t*a,-.5545
        outward=.038+(.48 if upper else .165)*draw()
        spread=(draw()-.39)*(.80 if upper else .38)
        vx=omega*y+outward*a+spread*b
        vy=-omega*x+outward*b-spread*a
        vz=-.32-draw()*(1.02 if upper else .78)
        life=(vy+math.sqrt(vy*vy+19.62*(3.108+y)))/9.81
        phase=(theta*18/math.tau+.5*(i&1))%1
        u=draw()
        radius=.00115+.00382*u*u
        yield ((14.63+c*x+s*z,20.72+c*z-s*x,3.108+y),
               (c*vx+s*vz,c*vz-s*vx,vy),life,phase,radius)

def install(scene,ridge):
    c=bpy.data.collections.new('八 · 飞珠与微尘');scene.collection.children.link(c)
    spray=rig('飞珠 · 重力与生灭',tint('飞珠 · 映天',(.571,.792,.867),.158,.216))
    dust=rig('浮尘 · 微风扬落',tint('浮尘 · 返照',(.831,.682,.444),.58,.315),True)
    if ridge:
        mist=tint('听泉 · 水珠',(.454,.645,.714),.12,.14)
        mist.node_tree.nodes.get('Principled BSDF').inputs['Transmission Weight'].default_value=.37
        impact=rig('听泉 · 瀑脚水沫',mist,impact=True)
        plumes=[
            ('听泉落水',(40.47,8.617,146.44),(.82,.21,.694),5700,.0105,5.36),
            ('第一道崖瀑',(.924,11.74,93.43),(2.984,.487,.866),2174,.0233,5.728),
            ('第二道崖瀑',(-.547,.083,89.85),(3.763,.491,1.418),2923,.0256,6.318),
            ('山口前涧',(-2.66,-4.07,46.45),(1.50,.298,.613),1207,.024,4.859)]
        quiet=[
            ('照钟',(31.82,15.4,141.17),(6.72,6.05,5.246),594,.0106,.191),
            ('灯桥',(26.833,11.633,129.04),(3.09,3.72,6.84),319,.0081,.126),
            ('茶烟',(32.62,13.91,69.12),(2.34,3.11,4.15),148,.0071,.099)]
    else:
        finish=tint('飞珠 · 轮缘',(.395,.558,.637),.144,.182)
        finish.node_tree.nodes.get('Principled BSDF').inputs['Transmission Weight'].default_value=.36
        group=rig('飞珠 · 叶斗接水与脱水',finish,wheel_rate=scene.render.fps/scene.render.fps_base)
        obj=emit_points(c,'飞珠·叶斗脱水',group,*zip(*wheel_drops()))
        obj['运动']='顺时针 33.6 秒一圈，奇偶叶板轮流放水，碰到江面后停发至下轮'
        plumes=[
            ('轮下破水',(14.68,.035,20.29),(1.963,.081,1.981),1740,.017,2.931),
            ('碓边落珠',(15.97,.21,18.82),(.594,.33,.872),1228,.021,4.571)]
        quiet=[('檐下',(1.14,2.89,15.16),(4.63,4.29,12.73),483,.0082,.142)]
    for n,(label,where,size,num,radius,vel) in enumerate(plumes):
        group=impact if ridge and label=='听泉落水' else spray
        specks(c,'飞珠·'+label,group,5517+n,where,size,num,radius,vel)
    for n,(label,where,size,num,radius,vel) in enumerate(quiet):
        specks(c,'浮尘·'+label,dust,11231+n,where,size,num,radius*.66,vel,True)
    print('空间粒子',sum(o['粒数'] for o in c.objects),'发射点',len(c.objects),'组',flush=True)
