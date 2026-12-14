"""潮气沿凹面和木纹蓄积；统一近中远处的尺度，供两份总景重建。"""
import bpy,math,os
from mathutils import Vector

def wire(tree,socket,v):
    if isinstance(v,bpy.types.NodeSocket):tree.links.new(v,socket)
    else:socket.default_value=v

class Graph:
    def __init__(self,tree):
        self.t=tree
        self.i=0
    def node(self,kind,title='',settings=None):
        a=self.t.nodes.new(kind)
        if title:a.label=title
        a.location=(-1560+(self.i%6)*280,-630-(self.i//6)*407)
        self.i+=1
        if settings:
            for key,v in settings.items():wire(self.t,a.inputs[key],v)
        return a
    def op(self,name,*values):
        n=self.node('ShaderNodeMath');n.operation=name
        for i,v in enumerate(values):wire(self.t,n.inputs[i],v)
        return n.outputs[0]
    def vec(self,name,x,y):
        n=self.node('ShaderNodeVectorMath');n.operation=name
        wire(self.t,n.inputs[0],x)
        wire(self.t,n.inputs['Scale'] if name=='SCALE' else n.inputs[1],y)
        return n.outputs[1 if name in ('DISTANCE','DOT_PRODUCT') else 0]
    def noise(self,coords,scale,detail=4.,rough=.55,distort=0,title=''):
        n=self.node('ShaderNodeTexNoise',title,{'Vector':coords,'Scale':scale,'Detail':detail,'Roughness':rough,'Distortion':distort})
        return n.outputs[0]
    def remap(self,x,x0,x1,y0,y1):
        n=self.node('ShaderNodeMapRange','',{'Value':x,'From Min':x0,'From Max':x1,'To Min':y0,'To Max':y1})
        n.clamp=True
        return n.outputs[0]
    def mix(self,op,f,a,b):
        n=self.node('ShaderNodeMixRGB')
        n.blend_type=op
        for i,v in enumerate((f,a,b)):wire(self.t,n.inputs[i],v)
        return n.outputs[0]
    def color(self,data,k):
        return self.mix('MULTIPLY',1,data,(*k,1) if isinstance(k,tuple) else k)
    def bump(self,height,amount,distance,normal=None):
        n=self.node('ShaderNodeBump','',{'Height':height,'Strength':amount,'Distance':distance})
        if normal is not None:wire(self.t,n.inputs['Normal'],normal)
        return n.outputs[0]
    def image(self,path,coords=None,box=False):
        a=self.node('ShaderNodeTexImage',path.stem)
        a.image=bpy.data.images.load(str(path),check_existing=True)
        if coords:wire(self.t,a.inputs[0],coords)
        if box:a.projection='BOX';a.projection_blend=.296
        return a.outputs[0]
    def pack(self):
        # 从输出倒推列号，让参数和贴图在节点编辑器里能直接查阅。
        depth={}
        def visit(n,k):
            if k>depth.get(n,-1):
                depth[n]=k
                for a in n.inputs:
                    for l in a.links:visit(l.from_node,k+1)
        for n in self.t.nodes:
            if n.type in {'OUTPUT_MATERIAL','OUTPUT_WORLD','GROUP_OUTPUT'}:visit(n,0)
        counts={}
        for n,k in sorted(depth.items(),key=lambda p:p[1]):
            n.location.x=780-297*k;n.location.y=463-counts.get(k,0)
            counts[k]=counts.get(k,0)+max(254,141+26*len(n.inputs),439 if n.type in {'TEX_IMAGE','TEX_NOISE','TEX_ENVIRONMENT'} else 0)
        for n in list(self.t.nodes):
            if n not in depth and n.type not in ('FRAME','REROUTE'):self.t.nodes.remove(n)

def active(bs,slot):
    t=bs.inputs[slot]
    return t.links[0].from_socket if t.is_linked else None

def flowing(o,dist,speed,start=1,end=1441):
    delta=o.node('ShaderNodeVectorMath','水纹随时间流动')
    delta.operation='ADD';wire(o.t,delta.inputs[0],dist)
    for f in (start,end):
        delta.inputs[1].default_value=Vector(speed)*((f-start)/24)
        delta.inputs[1].keyframe_insert(data_path='default_value',frame=f)
    # 24 帧一秒。两端速度也须与中间一样，首尾不能停水。
    for layer in o.t.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    if curve.data_path==delta.inputs[1].path_from_id('default_value'):
                        for key in curve.keyframe_points:key.interpolation='LINEAR'
    return delta.outputs[0]

def falls(m,key,waterwheel=False):
    t=m.node_tree;g=Graph(t)
    bs=t.nodes.get('Principled BSDF')
    geo=g.node('ShaderNodeNewGeometry')
    p=geo.outputs['Position']
    drift=flowing(g,p,(-.14,.095,6))
    wet=g.vec('MULTIPLY',drift,(3.25,3.25,.391))
    a=g.noise(wet,1.15,2.8,.54,.168,'飞白')
    b=g.noise(wet,4.96,2.4,.562,.066,'垂丝')
    c=g.op('ADD',g.op('MULTIPLY',a,.68),g.op('MULTIPLY',b,.32))
    level={'Drizzle':.235,'Torrent':.431,'Veil':.698,'Falls':.662}[key]
    dense=g.remap(c,.391,.697,.001,level)
    uv=g.node('ShaderNodeSeparateXYZ','水帘渐细',{'Vector':g.node('ShaderNodeTexCoord').outputs['UV']})
    x=uv.outputs[0];y=uv.outputs[1]
    across=g.op('MINIMUM',x,g.op('SUBTRACT',1.,x))
    edge=g.remap(across,.007,.192,.014,1.)
    lower=g.remap(y,.813,1.,1.,.089)
    if key!='Falls':
        dense=g.op('MULTIPLY',dense,g.op('MULTIPLY',edge,lower))
    if waterwheel:
        # 用和运行版相同的相位，沿真实抛物线依次送出水团。叶板过顶一片落一轮。
        def phase(name):
            node=g.node('ShaderNodeAttribute',name)
            node.attribute_name=name
            return node.outputs['Fac']
        timer=flowing(g,(0,0,0),(36/33.6,0,0))
        laps=g.node('ShaderNodeSeparateXYZ','叶板通过次数',{'Vector':timer}).outputs[0]
        delay=g.op('ADD',.43,g.op('MULTIPLY',.772,phase('水团时长')))
        dt=g.op('MULTIPLY',g.op('SQRT',g.op('ADD',y,.012)),delay)
        tick=g.op('SUBTRACT',g.op('SUBTRACT',laps,dt),phase('叶斗相位'))
        beat=g.op('SINE',g.op('MULTIPLY',math.tau,tick))
        chunks=g.remap(g.op('ADD',beat,g.op('MULTIPLY',b,.4286)),-.295,.895,.063,1.37)
        start=g.remap(y,0,.079,.08,1.)
        # 破口随同一股水走。位移越大，水膜越薄，露出叶板与后方的木构。
        uvw=g.node('ShaderNodeCombineXYZ','飞行时刻、横向、叶斗',{'X':g.op('MULTIPLY',tick,3.3),
            'Y':g.op('MULTIPLY',x,.136),'Z':g.op('MULTIPLY',phase('叶斗相位'),8.63)}).outputs[0]
        pattern=g.noise(uvw,10.35,2.91,.543,.243,'水膜撕开')
        tear=g.remap(pattern,.328,.602,.011,1.181)
        strength=g.remap(y,.011,.608,.482,.971)
        density=g.op('ADD',g.op('SUBTRACT',1.,strength),g.op('MULTIPLY',strength,tear))
        dense=g.op('MULTIPLY',dense,g.op('MULTIPLY',density,g.op('MULTIPLY',chunks,start)))
    wire(t,bs.inputs['Alpha'],dense)
    tint=g.mix('MIX',g.remap(c,.321,.645,0,1),(.109,.18,.219,1),(.854,.951,1.,1))
    wire(t,bs.inputs['Base Color'],tint)
    wire(t,bs.inputs['Emission Color'],tint)
    bs.inputs['Emission Strength'].default_value=.358 if key=='Veil' else .193
    bs.inputs['Roughness'].default_value=.284
    wire(t,bs.inputs['Normal'],g.bump(b,.334,.061))
    g.pack()

def pool(m,is_river):
    t=m.node_tree;g=Graph(t)
    bs=t.nodes.get('Principled BSDF')
    geo=g.node('ShaderNodeNewGeometry')
    p=geo.outputs['Position']
    drift=flowing(g,p,(.054,.396,0) if is_river else (.052,.043,0))
    wave=g.vec('MULTIPLY',drift,(.535,1.644,1))
    a=g.noise(wave,1.22,4.2,.496,.319,'顺流')
    b=g.noise(g.vec('ADD',p,g.vec('SCALE',drift,.4)),6.28,3.74,.577,.14,'细浪')
    broad=g.noise(g.vec('MULTIPLY',p,(.607,1.44,1)),.244,3,.58,.146,'宽纹')
    water=g.mix('MIX',broad,(.0014,.0061,.0082,1),(.012,.069,.077,1))
    wire(t,bs.inputs['Base Color'],water)
    wire(t,bs.inputs['Roughness'],g.remap(a,.273,.714,.062,.213 if is_river else .142))
    wire(t,bs.inputs['Metallic'],.292 if is_river else .214)
    wire(t,bs.inputs['IOR'],1.333)
    wire(t,bs.inputs['Coat Weight'],.682)
    wire(t,bs.inputs['Coat Roughness'],.076)
    wire(t,bs.inputs['Coat IOR'],1.333)
    n=g.bump(broad,.332,.214)
    n=g.bump(a,.477 if is_river else .357,.067,n)
    n=g.bump(b,.356,.0097,n)
    if not is_river:
        # 以落水点为轴，波纹沿水面向四周散开，避免在整潭重复平行纹。
        horizontal=g.vec('MULTIPLY',p,(1,1,0))
        d=g.vec('DISTANCE',horizontal,(40.469,146.433,0))
        radius=g.vec('SCALE',(1,0,0),d)
        linear=flowing(g,radius,(-1.68,0,0))
        phase=g.vec('DOT_PRODUCT',linear,(13.7,0,0))
        ripple=g.op('SINE',g.op('ADD',phase,g.op('MULTIPLY',b,6.71)))
        n=g.bump(ripple,g.remap(d,.94,12.2,.375,0),.021,n)
        # 与游戏的同心波使用同一半径、波速和衰减。在真实三维水面的法线上叠加厘米级水波。
        clock=g.node('ShaderNodeValue','自钟响起的秒数').outputs[0]
        for f,v in ((855,0.),(1095,10.)):
            clock.default_value=v
            clock.keyframe_insert(data_path='default_value',frame=f)
        for layer in t.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for cu in bag.fcurves:
                        if cu.data_path==clock.path_from_id('default_value'):
                            for k in cu.keyframe_points:k.interpolation='LINEAR'
        dist=g.vec('DISTANCE',horizontal,(30.16,144.05,0))
        u=g.op('SUBTRACT',dist,g.op('ADD',3.49,g.op('MULTIPLY',3.56,clock)))
        loss=g.op('ADD',g.op('MULTIPLY',-.4,clock),g.op('MULTIPLY',-.51,g.op('MULTIPLY',u,u)))
        envelope=g.op('MULTIPLY',g.remap(clock,0,.31,0,1),g.op('POWER',2,loss))
        pulse=g.op('MULTIPLY',envelope,g.op('SINE',g.op('MULTIPLY',4.81,u)))
        n=g.bump(pulse,1.,.022,n)
        # 斜光落在暗水中的焦散。波峰汇光、波谷发暗，范围和相位都取自同一组同心波。
        focus=g.op('MULTIPLY',envelope,g.op('MULTIPLY',g.remap(a,.34,.62,.50,1.10),g.remap(b,.393,.579,.55,1.25)))
        lift=g.op('MULTIPLY',focus,g.remap(pulse,-.37,.61,0.,1.))
        shadow=g.op('MULTIPLY',focus,g.remap(pulse,-.56,.07,.76,0.))
        water=g.mix('MULTIPLY',shadow,water,(.16,.37,.415,1))
        water=g.mix('MIX',g.op('MULTIPLY',.335,lift),water,(.069,.161,.179,1))
        # 水束落潭处沿水面打散浮沫，近轴连片，外沿顺径向涟漪破碎。
        fringe=g.op('ADD',d,g.op('MULTIPLY',1.63,g.op('SUBTRACT',a,.5)))
        lace=g.noise(g.vec('ADD',p,g.vec('SCALE',drift,.58)),11.6,4.8,.613,.42,'打散的水沫')
        wake=g.op('ADD',g.op('MULTIPLY',ripple,.062),g.op('ADD',lace,g.op('MULTIPLY',b,.384)))
        foam=g.op('MULTIPLY',g.remap(fringe,.38,2.27,1,0),g.remap(wake,.532,.872,.012,1.))
        white=g.mix('MIX',foam,water,(.364,.552,.569,1))
        wire(t,bs.inputs['Base Color'],white)
        wire(t,bs.inputs['Roughness'],g.op('ADD',g.remap(a,.273,.714,.062,.142),g.op('MULTIPLY',.315,foam)))
        wire(t,bs.inputs['Coat Weight'],g.remap(foam,0,1,.682,.065))
        wire(t,bs.inputs['Emission Color'],(.404,.689,.72,1))
        wire(t,bs.inputs['Emission Strength'],g.op('ADD',g.op('MULTIPLY',.022,lift),g.op('MULTIPLY',.227,foam)))
        n=g.bump(lace,g.op('MULTIPLY',foam,.409),.017,n)
    wire(t,bs.inputs['Normal'],n);wire(t,bs.inputs['Coat Normal'],n)
    g.pack()

def metal(g,bs,clr,p,key):
    t=g.t
    texture=g.noise(p,4.81,6.44,.63,.24,'铜绿边界')
    age=g.noise(p,69.147,3.8,.641,.061,'铸砂')
    oxidation=g.remap(g.op('ADD',texture,g.op('MULTIPLY',age,.259)),.527,.785,.061,.889)
    brass=key!='Iron'
    clean=g.color(clr,(.682,.722,.759) if brass else (.514,.573,.577))
    ox=(.027,.077,.062,1) if brass else (.073,.049,.032,1)
    wire(t,bs.inputs['Base Color'],g.mix('MIX',oxidation,clean,ox))
    wire(t,bs.inputs['Metallic'],g.remap(oxidation,0,.71,.795,.26))
    wire(t,bs.inputs['Roughness'],g.remap(texture,.29,.718,.256,.667))
    wire(t,bs.inputs['Normal'],g.bump(age,.417,.0142,g.bump(texture,.371,.0318)))
    bs.inputs['Coat Weight'].default_value=.198
    bs.inputs['Coat Roughness'].default_value=.187

def finish(materials,resources,ridge):
    for key,m in materials.items():
        if key=='Fire':
            # 游戏用的火舌表面在离线场景中让给同位置的体积发光。
            g=Graph(m.node_tree)
            wire(g.t,g.t.nodes.get('Material Output').inputs[0],g.node('ShaderNodeBsdfTransparent','火盆内的空气').outputs[0])
            g.pack()
            continue
        if key in ('Veil','Drizzle','Torrent','Falls'):
            falls(m,key,not ridge and key=='Drizzle');continue
        if key=='CavePool':pool(m,False);continue
        t=m.node_tree;bs=t.nodes.get('Principled BSDF')
        if not bs:continue
        g=Graph(t)
        clr=active(bs,'Base Color')
        if clr is None:continue
        geo=g.node('ShaderNodeNewGeometry')
        # 雕花、铜绿与漆面跟随器物的局部空间，钟摆和水车转动时不会滑纹。
        p=g.node('ShaderNodeTexCoord','器物自身的米制坐标').outputs['Object']
        up=g.node('ShaderNodeSeparateXYZ','朝上面',{'Vector':geo.outputs['Normal']}).outputs['Z']
        norm=active(bs,'Normal')
        stone=key in ('Cavern','Crag','Slate','Silt','Scarp','Layer','Shelf','Rift','Lichen','Cliff','Block','Court','Brick','Mortar','Hill','Root','RootDark')
        wood=key in ('Bark','Pine','Beam','Deck','Planks','CanopyRed','Oak','Cord','Roof','Canopy')
        road=key in ('Slate','Silt','Court','Block')
        ground=road or key in ('Deck','Planks')
        rock=key in ('Cavern','Crag','Scarp','Layer','Shelf','Rift','Lichen','Cliff','Hill')
        leaf=key in ('Grass','Cedar','Fern','Spray','Leaf','Sumac','Thicket')
        if stone or wood:
            if key in ('Crag','Cavern'):
                # 法线在无统一切空间的断面上由三向岩样的真实高低重建。
                src=g.image(resources/'Ward/Shale.jpg',g.vec('SCALE',p,.367),True)
                norm=g.bump(src,.741,.168)
            large=g.noise(p,.68 if ground else .473,4.7,.593,.146,'雨痕范围')
            fine=g.noise(p,7.1 if ground else 3.753,4.26,.618,.187,'材质断续')
            smear=g.op('ADD',large,g.op('MULTIPLY',fine,.463))
            top=g.remap(up,.412,.983,.04,1)
            wet=g.remap(smear,.556,.864,.138,.916)
            colored=g.color(clr, (1.626,1.687,1.724) if wood else (1.667,1.843,1.926))
            if key in {'Scarp','Layer','Shelf','Rift','Cavern','Lichen'}:
                mono=g.node('ShaderNodeRGBToBW','山石本色',{'Color':colored}).outputs[0]
                colored=g.mix('MIX',.636,colored,g.color(mono,(.876,.962,1.037)))
            if key in ('Bark','Pine'):
                colored=g.color(colored,(1.87,1.829,1.651))
            if key in ('Beam','Oak','Cord','CanopyRed'):
                colored=g.color(colored,(1.526,1.381,1.267))
            # 同一岩样的红通道是小缝遮蔽，绿通道是干燥时的粗糙度。三向投影与颜色贴图同尺度。
            surface={'Cavern':'Shale','Crag':'Shale','Slate':'Shale','Silt':'Gravel'}.get(key,key)
            arm=resources/'Ward'/(surface+'A.jpg')
            if (rock or ground) and arm.is_file():
                box=key in ('Crag','Cavern')
                tex=g.image(arm,g.vec('SCALE',p,.174) if box else None,box)
                tex.node.image.colorspace_settings.name='Non-Color'
                channels=g.node('ShaderNodeSeparateColor','缝隙和粗糙度',{'Color':tex}).outputs
                colored=g.color(colored,g.remap(channels[0],.08,.968,.438,1.047))
                wet=g.op('MULTIPLY',wet,g.remap(channels[1],.23,.908,1.226,.822))
            if rock:
                # 顺层断口与纵向渗水交叉。使用物体坐标，转镜时湿痕不会跟着视线漂。
                rift=g.noise(g.vec('MULTIPLY',p,(.81,1.13,3.71)),1.491,4.62,.622,.317,'倾斜的风化层')
                seam=g.op('ABSOLUTE',g.op('SUBTRACT',rift,.467))
                stain=g.noise(g.vec('MULTIPLY',p,(1.89,2.438,.227)),2.11,4.1,.681,.291,'断口下的渗迹')
                colored=g.color(colored,g.remap(seam,.012,.088,.681,1.151))
                colored=g.color(colored,g.remap(stain,.269,.677,1.263,.638))
                wet=g.op('MAXIMUM',wet,g.remap(stain,.516,.786,.118,.932))
                norm=g.bump(g.remap(seam,.008,.061,.0,1.),.412,.0267,norm)
            if rock or key in ('Roof','Bark','Pine','Brick','Mortar','Slate','Oak','Beam','Deck','Planks'):
                moss=g.image(resources/'Ward/Clubmoss.jpg',g.vec('SCALE',p,.862),True)
                growth=g.op('ADD',smear,g.op('MULTIPLY',top,.219))
                limit=1.049 if key in ('Deck','Planks') else .939 if key in ('Slate','Beam','Oak') else .824
                coverage=g.remap(growth,limit,limit+.193,0.,.729 if rock else .589)
                colored=g.mix('MIX',coverage,colored,g.color(moss,(.313,.41,.197)))
            if key in ('Beam','Oak','Deck','Planks','Bark','Pine','Cord','CanopyRed','Roof'):
                # 局部吸水，表层起毛和露出底色的旧漆沿木纹聚集。实体的每个转角仍由几何生成。
                uv=g.node('ShaderNodeTexCoord').outputs['UV']
                grain=g.noise(g.vec('MULTIPLY',uv,(5.79,.417,1)),14.739,3.6,.661,.37,'顺纹剥蚀')
                short=g.noise(p,18.13,4.61,.658,.331,'端面风化')
                chipped=g.op('ADD',g.op('MULTIPLY',grain,.751),g.op('MULTIPLY',short,.593))
                flake=g.remap(chipped,.757,.917,0,.44 if key in ('Oak','Beam','Deck','Planks') else .26)
                colored=g.color(colored,g.remap(chipped,.482,.819,.514,1.293))
                colored=g.mix('MIX',flake,colored,(.112,.085,.056,1) if key!='Roof' else (.088,.088,.091,1))
                norm=g.bump(chipped,.461,.018 if key!='Pine' else .042,norm)
                wet=g.op('MULTIPLY',wet,g.remap(short,.286,.501,.26,1.0))
            if key in ('Deck','Planks'):
                # 浅槽蓄水，露出木纹的高处先干。水膜在每条板缝处被切开。
                pool_noise=g.noise(g.vec('MULTIPLY',p,(1.173,1.917,1)),1.677,4.23,.64,.227,'木板低洼积水')
                puddle=g.op('ADD',pool_noise,g.op('MULTIPLY',grain,.368))
                damp=g.remap(puddle,.601,.773,.068,1.)
                wet=g.op('MULTIPLY',g.op('ADD',g.op('MULTIPLY',wet,.147),g.op('MULTIPLY',damp,.922)),
                         g.remap(grain,.468,.631,1.04,.382))
                wire(t,bs.inputs['Specular IOR Level'],g.remap(damp,.073,.93,.114,.436))
                colored=g.color(colored,g.remap(pool_noise,.282,.673,.916,.464))
                scratch=g.op('ABSOLUTE',g.op('SUBTRACT',grain,.432))
                groove=g.remap(scratch,.003,.032,.158,1.)
                colored=g.color(colored,g.remap(groove,0,1,.496,1.))
                norm=g.bump(groove,.357,.0065,g.bump(pool_noise,.434,.0231,norm))
            if ground:
                wet=g.op('MULTIPLY',wet,top)
            rough=g.remap(wet,.0,.935,.798 if wood else .718,.162 if ground else .338 if rock else .414)
            wire(t,bs.inputs['Roughness'],rough)
            gloss=g.remap(wet,.04,.93,.012,.936 if ground else .358 if rock else .278)
            wire(t,bs.inputs['Coat Weight'],gloss)
            wire(t,bs.inputs['Coat Roughness'],g.remap(wet,.037,.915,.39,.093 if ground else .179))
            bs.inputs['Coat IOR'].default_value=1.34
            wire(t,bs.inputs['Base Color'],g.color(colored,g.remap(smear,.371,1.076,1.051,.591)))
            f=g.noise(p,72 if wood else 31,3.11,.647,.165,'近处纤维与石英')
            relief=g.bump(f,.291 if wood else .418,.0058 if wood else .0168,norm)
            relief=g.bump(fine,.389 if stone else .193,.057 if rock else .014,relief)
            wire(t,bs.inputs['Normal'],relief)
            if ground:
                smooth=g.bump(fine,.251,.033,geo.outputs['Normal'])
                wire(t,bs.inputs['Coat Normal'],g.mix('MIX',g.remap(wet,.527,.872,.0,.741),relief,smooth))
            else:wire(t,bs.inputs['Coat Normal'],relief)
        elif key in ('Iron','Gilt','Gold','Bronze'):
            metal(g,bs,clr,p,key)
        elif leaf:
            cut=active(bs,'Alpha')
            if cut is not None:
                wire(t,bs.inputs['Alpha'],g.op('GREATER_THAN',cut,.337))
            col=g.color(clr,(1.747,2.129,1.524))
            grey=g.node('ShaderNodeRGBToBW','叶色随雨褪去',{'Color':col}).outputs[0]
            col=g.mix('MIX',.43,col,g.color(grey,(.917,.987,.891)))
            wire(t,bs.inputs['Base Color'],col)
            bs.inputs['Specular IOR Level'].default_value=.234
            bs.inputs['Roughness'].default_value=.617
            back=g.node('ShaderNodeBsdfTranslucent','叶背透光',{'Color':col})
            mix=g.node('ShaderNodeMixShader','叶片散射')
            wire(t,mix.inputs[0],g.op('MULTIPLY',active(bs,'Alpha'),.224) if cut else .224)
            wire(t,mix.inputs[1],bs.outputs[0]);wire(t,mix.inputs[2],back.outputs[0])
            wire(t,t.nodes.get('Material Output').inputs[0],mix.outputs[0])
        elif key in ('Paper','Flame','Glint'):
            f=g.noise(p,4.821,3.46,.663,.041,'灯纸纤维')
            b={'Paper':.85 if ridge else .459,'Flame':4.82 if ridge else 4.44,'Glint':2.12}[key]
            flame=g.remap(f,.215,.706,b*.271,b*1.25)
            if key=='Paper':
                # 室内烛火离纸窗远近不同。低频明暗跨过窗格，不让一排窗像整片发光的墙。
                room=g.noise(g.vec('MULTIPLY',p,(.947,1.108,.61)),.721,3.13,.581,.22,'窗下烛影')
                shade=g.remap(room,.414,.657,.072,1.031)
                flame=g.op('MULTIPLY',flame,shade)
                wire(t,bs.inputs['Base Color'],g.color(clr,g.remap(room,.31,.677,.189,.623)))
            wire(t,bs.inputs['Emission Strength'],flame)
            wire(t,bs.inputs['Emission Color'],g.color(clr,(1,.936,.754)))
        elif key in ('FarRiver','Field','Distant'):
            col=g.color(clr,(.944,1.136,1.115))
            if key=='Distant':
                shadow=g.noise(g.vec('MULTIPLY',p,(.935,1.,.561)),.418,5.831,.699,.617,'远坡植被')
                belt=g.remap(shadow,.354,.647,.528,1.322)
                col=g.color(g.color(col,belt),(.781,.927,1.054))
                wire(t,bs.inputs['Normal'],g.bump(shadow,.617,.46))
            wire(t,bs.inputs['Base Color'],col)
            if key=='FarRiver':
                bs.inputs['Roughness'].default_value=.242
                wire(t,bs.inputs['Normal'],g.bump(g.noise(p,2.87),.227,.086))
                bs.inputs['Metallic'].default_value=.62
        elif key in ('Cloth','Sack','Flag','Salt','Silk') or key.startswith('Silk'):
            uv=g.node('ShaderNodeTexCoord').outputs['UV']
            tint=g.noise(uv,4.13,5.72,.699,.287,'褪色经纱')
            fibre=g.noise(g.vec('MULTIPLY',uv,(3.1,.41,1)),58.91,2.6,.641,.18,'麻布')
            weave=g.noise(uv,326,2,.6,.019)
            level=g.op('ADD',tint,g.op('MULTIPLY',fibre,.552))
            faded=g.remap(level,.53,.976,.369,1.271)
            base=g.color(clr,faded)
            wire(t,bs.inputs['Base Color'],g.mix('MIX',g.remap(level,.93,1.17,0,.378),base,(.398,.271,.166,1)))
            bs.inputs['Sheen Weight'].default_value=.147
            bs.inputs['Sheen Roughness'].default_value=.613
            wire(t,bs.inputs['Normal'],g.bump(weave,.325,.006,g.bump(fibre,.396,.018)))
            if key=='Flag':
                wear=g.noise(p,11.36,5.67,.684,.215,'雨洗旧斑')
                nap=g.noise(g.vec('MULTIPLY',p,(9.17,8.24,1.81)),18.93,2.4,.58,.034,'麻经起绒')
                wire(t,bs.inputs['Base Color'],g.color(active(bs,'Base Color'),g.remap(wear,.328,.679,.543,1.226)))
                wire(t,bs.inputs['Roughness'],g.remap(wear,.292,.712,.653,.919))
                wire(t,bs.inputs['Normal'],g.bump(nap,.473,.0031,g.bump(wear,.416,.0113,active(bs,'Normal'))))
                bs.inputs['Sheen Weight'].default_value=.053
                bs.inputs['Specular IOR Level'].default_value=.187
        g.pack()
    if '倒影' in bpy.data.materials:pool(bpy.data.materials['倒影'],True)
