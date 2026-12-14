"""弧幕下的实物表面。布纹在静置空间采样，起毛随变形后的表面移动。"""
import bpy, math
from mathutils import Vector
def scatter(obj,kind,scale=1):
    # 种子落在基础网格上。线头保持实例，避免把几十万根绒毛并入可编辑的人体网格。
    stages={'麻':(18600,.0028,.000149,(.245,.156,.087,1)),
            '绒':(164000,.0107,.00029,(.084,.047,.029,1)),
            '霜':(9400,.0071,.00022,(.376,.277,.182,1)),
            '狮鬃':(12920,.0138,.000399,(.042,.049,.043,1)),
            '颊毛':(175000,.00869,.00032,(.083,.058,.031,1)),
            '羽绒':(88900,.0098,.00023,(.031,.022,.018,1)),
            '棕':(3180,.023,.00045,(.249,.141,.064,1))}
    dens,length,w,color=stages[kind]
    label='绒屑 · '+kind
    group=bpy.data.node_groups.get(label)
    if not group:
        group=bpy.data.node_groups.new(label,'GeometryNodeTree')
        group.interface.new_socket(name='几何',in_out='INPUT',socket_type='NodeSocketGeometry')
        group.interface.new_socket(name='几何',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        link=group.links.new
        def n(code,x,y):
            a=group.nodes.new(code);a.location=(x,y);return a
        given=n('NodeGroupInput',-850,280);out=n('NodeGroupOutput',764,250)
        distribute=n('GeometryNodeDistributePointsOnFaces',-560,150)
        link(given.outputs[0],distribute.inputs['Mesh']);distribute.inputs['Density'].default_value=dens
        distribute.inputs['Seed'].default_value=71
        if kind in ('颊毛','羽绒','狮鬃'):
            sel=n('GeometryNodeMaterialSelection',-884,5)
            ty={'颊毛':'Fur','羽绒':'Feather','狮鬃':'Mane'}[kind]
            sel.inputs['Material'].default_value=next(x for x in obj.data.materials if x.get('类别')==ty)
            link(sel.outputs[0],distribute.inputs['Selection'])
        # 有穗尖的锥束，弯向重力方向。每根穗的尺度受分布种子控制。
        tip=n('GeometryNodeMeshCone',-850,-270);tip.inputs['Vertices'].default_value=3
        tip.inputs['Radius Bottom'].default_value=w;tip.inputs['Radius Top'].default_value=.000012;tip.inputs['Depth'].default_value=length
        mat=bpy.data.materials.new('纤维 · '+kind)
        if not mat.node_tree:mat.use_nodes=True
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=color;bs.inputs['Roughness'].default_value=.79
        bs.inputs['Sheen Weight'].default_value=.106;bs.inputs['Specular IOR Level'].default_value=.155
        mat.diffuse_color=color
        setmat=n('GeometryNodeSetMaterial',-556,-236);setmat.inputs['Material'].default_value=mat
        link(tip.outputs[0],setmat.inputs[0])
        direction=n('ShaderNodeVectorMath',-322,121);direction.operation='ADD'
        link(distribute.outputs['Normal'],direction.inputs[0])
        direction.inputs[1].default_value=(0,-1.21 if kind=='绒' else .196,-.37 if kind=='绒' else -.53)
        if kind in ('狮鬃','颊毛','羽绒'):
            direction.inputs[1].default_value=(0,-1.65,-1.37 if kind=='狮鬃' else -.77)
        align=n('FunctionNodeAlignRotationToVector',-91,120);align.axis='Z'
        link(direction.outputs[0],align.inputs['Vector'])
        rand=n('FunctionNodeRandomValue',-287,-296);rand.data_type='FLOAT'
        lo,hi=[s for s in rand.inputs if s.enabled and s.name in ['Min','Max']]
        lo.default_value=.25;hi.default_value=1.19
        points=n('GeometryNodeInstanceOnPoints',149,166)
        link(distribute.outputs[0],points.inputs['Points']);link(align.outputs[0],points.inputs['Rotation'])
        link(setmat.outputs[0],points.inputs['Instance']);link(next(s for s in rand.outputs if s.enabled),points.inputs['Scale'])
        join=n('GeometryNodeJoinGeometry',485,250);link(given.outputs[0],join.inputs[0])
        link(points.outputs[0],join.inputs[0]);link(join.outputs[0],out.inputs[0])
    mod=obj.modifiers.new(label,'NODES');mod.node_group=group
    mod.show_viewport=False;mod.show_render=True
def apply(obj):
    name=obj.name
    if '鬃 · 青黑与石绿' in name:scatter(obj,'狮鬃')
    elif '狮面 · 抬眉' in name:scatter(obj,'颊毛')
    elif '鹰首 · 金瞳' in name:scatter(obj,'羽绒')
    elif '驴首 · 颧骨' in name or '项颈 · 短绒' in name:scatter(obj,'绒')
    elif '蓑衣 · 草骨' in name:scatter(obj,'棕')
    elif any(s in name for s in ('收口袖','斜衩短摆','斜裁裤','交领短衣','束腰 ·','围裳 ·','大襟','外袍','褪金袍','广袖','通袖','肩背 ·','旧棉','直裰','青袍','麻布','袍身','旧褶')):scatter(obj,'麻')
    elif '领羽 ·' in name:scatter(obj,'霜')
def finish(mat,bs,key,cr,t):
    tr=mat.node_tree
    L=tr.links.new
    def n(kind,x,y):
        a=tr.nodes.new('ShaderNode'+kind);a.location=(x,y);return a
    # 织物褪色、纱结、磨白、泥点。纹理仅作随网格的粗糙度、色斑和凹凸。
    cloth=key in ('Silk','Wet','Linen','Shoe','Leather','Paper','Straw','Cord')
    skin=key in ('FaceA','FaceB','Skin','Neck','Fur','Horn')
    metal=key in ('Gold','Copper','IronOxide','Fleck')
    if not(cloth or skin or metal):return
    def noise(scale,x,y,detail=3.):
        p=n('TexNoise',x,y)
        p.inputs['Scale'].default_value=scale;p.inputs['Detail'].default_value=detail;p.inputs['Roughness'].default_value=.704
        L(t,p.inputs[0]);return p.outputs[0]
    def mapcolor(inp,at,x,y):
        p=n('ValToRGB',x,y);R=p.color_ramp
        for j,(pos,col) in enumerate(at):
            elem=R.elements[j] if j<2 else R.elements.new(pos);elem.position=pos
            elem.color=(*col,1)
        L(inp,p.inputs[0]);return p.outputs[0]
    def over(a,b,mode,f,x,y):
        p=n('MixRGB',x,y);p.blend_type=mode;p.inputs[0].default_value=f
        L(a,p.inputs[1]);L(b,p.inputs[2]);return p.outputs[0]
    fine=noise(718 if cloth else 841,-520,-1910,2)
    salt=noise(131 if cloth else 288,-524,-1530,4)
    dirty=noise(18 if cloth else 47,-548,-2220,4)
    if cloth:
        # 明暗尺度分别对应压褶、擦痕与毛羽。斑驳集中在纱组织的断口。
        colors=[(.291,(.093,.079,.071)),(.461,(.713,.691,.653)),(.56,(1.05,1.02,.994)),(.665,(1.71,1.47,1.27)),(.705,(3.64,2.78,1.96))]
        if key=='Silk':colors=[(.28,(.18,.165,.133)),(.47,(.749,.706,.647)),(.6,(1.14,1.077,.974)),(.705,(1.99,1.55,1.22))]
        lac=mapcolor(salt,colors,-234,-1571)
        base=over(cr,lac,'MULTIPLY',.489,60,-1326)
        lint=mapcolor(fine,[(.21,(.198,.158,.129)),(.486,(.884,.842,.804)),(.666,(1.5,1.44,1.37)),(.745,(4.7,3.57,2.74))],-238,-1920)
        base=over(base,lint,'MULTIPLY',.522,281,-1400)
        age=mapcolor(dirty,[(.28,(.24,.183,.147)),(.415,(.64,.573,.52)),(.552,(1.17,1.095,1.042)),(.673,(1.45,1.28,1.16))],-246,-2220)
        base=over(base,age,'MULTIPLY',.395,489,-1410)
        spots=mapcolor(salt,[(.655,(0,0,0)),(.702,(.033,.021,.011)),(.734,(.384,.27,.143))],38,-1778)
        base=over(base,spots,'ADD',.623 if key!='Paper' else .304,691,-1410)
        bs.inputs['Sheen Weight'].default_value=.086
        bs.inputs['Specular IOR Level'].default_value=.222 if key!='Wet' else .35
    elif skin:
        dye=mapcolor(salt,[(.283,(.172,.097,.05)),(.388,(.657,.552,.473)),(.474,(.948,.908,.841)),(.653,(1.236,1.196,1.174))],-246,-1583)
        base=over(cr,dye,'MULTIPLY',.744 if key in ('Neck','Horn') else .254,105,-1350)
        spot=mapcolor(dirty,[(.264,(.186,.078,.047)),(.465,(.77,.67,.611)),(.606,(1.18,1.107,1.018))],-246,-2220)
        base=over(base,spot,'MULTIPLY',.253,319,-1370)
        bs.inputs['Specular IOR Level'].default_value=.215
    else:
        rust=mapcolor(dirty,[(.204,(.15,.175,.12)),(.418,(.315,.339,.307)),(.488,(.621,.572,.511)),(.705,(1.31,1.28,1.09))],-243,-2080)
        base=over(cr,rust,'MULTIPLY',.874,81,-1200)
        patina=mapcolor(salt,[(.306,(.057,.082,.065)),(.399,(.013,.017,.011)),(.469,(0,0,0))],-232,-1526)
        base=over(base,patina,'ADD',.592,311,-1293)
    L(base,bs.inputs['Base Color'])
    rough=bs.inputs['Roughness'].default_value
    pat=mapcolor(salt,[(.25,(rough+.136,)*3),(.685,(rough-.113,)*3)],108,-2120)
    L(pat,bs.inputs['Roughness'])
    old=bs.inputs['Normal'].links
    mid=n('Bump',525,-1832)
    if old:L(old[0].from_socket,mid.inputs['Normal'])
    mid.inputs['Distance'].default_value=.00158 if cloth else .00053 if skin else .00072
    mid.inputs['Strength'].default_value=.366 if cloth else .229 if skin else .527
    L(salt if key!='Neck' else dirty,mid.inputs['Height'])
    pore=n('Bump',753,-1867)
    L(mid.outputs[0],pore.inputs['Normal'])
    pore.inputs['Strength'].default_value=.362 if skin else .228
    pore.inputs['Distance'].default_value=.000384 if skin else .00051
    L(fine,pore.inputs['Height']);L(pore.outputs[0],bs.inputs['Normal'])
    bs.location=(1064,-833);tr.nodes.get('Material Output').location=(1423,-844)

def beasts(mat,bs,key,idx,t):
    # 皱褶和羽枝固定在原裁片上，随象鼻弯曲或振翅一起改变位置。
    if (idx,key) not in ((13,'Neck'),(14,'Feather'),(12,'Mane'),(12,'Fur')):return
    tree=mat.node_tree
    L=tree.links.new
    def node(name,x,y):
        n=tree.nodes.new('ShaderNode'+name);n.location=(x,y);return n
    def op(kind,v1,v2,x,y):
        b=node('Math',x,y);b.operation=kind;L(v1,b.inputs[0])
        if isinstance(v2,float):b.inputs[1].default_value=v2
        elif v2 is not None:L(v2,b.inputs[1])
        return b.outputs[0]
    before=bs.inputs['Base Color'].links[0].from_socket
    if idx==13:
        tiny=node('TexNoise',-2246,-3164);tiny.inputs['Scale'].default_value=97.;tiny.inputs['Detail'].default_value=4.1
        L(t,tiny.inputs[0])
        distort=node('VectorMath',-1999,-3068);distort.operation='SCALE'
        L(tiny.outputs['Color'],distort.inputs[0]);distort.inputs['Scale'].default_value=.019
        add=node('VectorMath',-1791,-3020);add.operation='ADD';L(distort.outputs[0],add.inputs[0]);L(t,add.inputs[1])
        cell=node('TexVoronoi',-1589,-2955);cell.feature='DISTANCE_TO_EDGE';cell.inputs['Scale'].default_value=103
        L(add.outputs[0],cell.inputs['Vector'])
        relief=cell.outputs['Distance']
        col=[(.003,(.194,.192,.189)),(.049,(.751,.797,.821)),(.118,(.891,1.,1.121)),(.25,(1.22,1.24,1.31))]
        grey=node('HueSaturation',-501,-2812);grey.inputs['Saturation'].default_value=.598;grey.inputs['Value'].default_value=.948;L(before,grey.inputs['Color']);before=grey.outputs[0]
    elif idx==14:
        uv=node('TexCoord',-2332,-2972)
        xy=node('SeparateXYZ',-2123,-2980);L(uv.outputs['UV'],xy.inputs[0])
        # 羽片以羽轴为中线，羽枝向外斜上方展开。
        offset=op('SUBTRACT',xy.outputs[0],.28,-1930,-2831)
        edge=op('ABSOLUTE',offset,None,-1761,-2805)
        slope=op('MULTIPLY',edge,.486,-1579,-2872)
        line=op('SUBTRACT',xy.outputs[1],slope,-1418,-2779)
        phase=op('MULTIPLY',line,299.,-1220,-2686)
        n=node('TexNoise',-1544,-3110);n.inputs['Scale'].default_value=42.;n.inputs['Detail'].default_value=2.1;L(t,n.inputs[0])
        micro=op('MULTIPLY',n.outputs[0],8.,-1276,-3031)
        relief=op('SINE',op('ADD',phase,micro,-1031,-2981),None,-815,-2922)
        col=[(.0,(.54,.508,.479)),(.438,(1.16,1.11,1.07)),(.89,(2.32,2.16,1.87))]
    else:
        p=node('VectorMath',-2016,-2887);p.operation='MULTIPLY';L(t,p.inputs[0]);p.inputs[1].default_value=(3.18,1.33,.56)
        n=node('TexNoise',-1729,-2824);n.inputs['Scale'].default_value=159.;n.inputs['Detail'].default_value=3.;L(p.outputs[0],n.inputs[0])
        relief=n.outputs[0]
        col=[(.333,(.117,.156,.156)),(.521,(.72,.81,.837)),(.65,(2.77,2.61,2.14)),(.753,(4.67,4.14,3.251))]
    ramp=node('ValToRGB',-531,-3181);L(relief,ramp.inputs[0])
    R=ramp.color_ramp
    for j,(pp,c) in enumerate(col):
        elem=R.elements[j] if j<2 else R.elements.new(pp);elem.position=pp;elem.color=(*c,1)
    mix=node('MixRGB',-84,-2847);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.696
    L(before,mix.inputs[1]);L(ramp.outputs[0],mix.inputs[2]);L(mix.outputs[0],bs.inputs['Base Color'])
    depth=node('Bump',-33,-3220);depth.inputs['Distance'].default_value=.00024 if idx==14 else .00131;depth.inputs['Strength'].default_value=.562
    L(bs.inputs['Normal'].links[0].from_socket,depth.inputs['Normal']);L(relief,depth.inputs['Height']);L(depth.outputs[0],bs.inputs['Normal'])

