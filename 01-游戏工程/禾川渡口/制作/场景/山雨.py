"""山口北望。以米为单位，横、高、深与两条可走道路使用同一套坐标。
先替换谷外三列山体和水峡，再沿真实侵蚀面置林，最后处理盐道近处。
"""
from 坊 import *
from 层峦 import grain,band

def _mesh(g,mat,p,col,flip=True):
    """用共享顶点保留地层之间的连续法线，接缝服从同一条脊线。"""
    st=len(g.verts)
    ny,nx=p.shape[:2]
    g.verts.extend(p.reshape(-1,3).tolist())
    g.norm.extend([O]*(nx*ny))
    uv=np.stack((p[:,:,0]+.31*p[:,:,2],p[:,:,1]+.094*p[:,:,2]),axis=-1)*.19
    g.uv.extend(uv.reshape(-1,2).tolist())
    colors=np.broadcast_to(col,p.shape).reshape(-1,3)
    g.col.extend([(*c,255) for c in np.clip(colors,0,255).astype('u1').tolist()])
    g.connect(mat,st,nx-1,ny-1,flip)
    return p

def _ridge(g,seed,guide,width,height,dz,mat,scale=1.):
    """主脊两侧的风化沟汇向山脚。首尾插进谷底，雾中侧看也不露截面。"""
    knots,top,crest=np.asarray(guide).T
    # 靠近脊线加密，顶面之后留一整片背坡。
    levels=np.r_[np.linspace(0,.633,height//2,endpoint=False),np.linspace(.633,1,height-height//2+1),[1.045,1.13,1.35,1.67,2.0]]
    u,t=np.meshgrid(np.linspace(knots[0],knots[-1],width+1),levels)
    h=1-np.abs(1-t)**1.23
    a=grain(u*.041/scale,t*1.37,seed)
    b=grain(u*.093/scale+a*1.137,t*2.42,seed+11)
    c=grain(u*.219/scale-.77*b+t,t*3.17,seed+19)
    d=grain(u*.403/scale+b*.68,t*4.21,seed+21)
    e=grain(u*.881/scale,t*5.17+d*.61,seed+9)
    q=u+scale*(1.79*a+1.38*b+.631*c)
    x=u+scale*(1.91*b+1.13*c+.39*e)
    y=np.interp(q,knots,top)
    y+=scale*(4.71*a+2.421*b+1.43*c+.671*d+.373*e)
    y=-49.+(y+49.)*h
    # 细沟在山脚占据较宽的冲积扇，峰顶只留下狭窄的分水岭。
    ravine=(1-abs(.79*b+.211*c))**3
    z=np.interp(q,knots,crest)+dz*(t-1)*.861
    z+=dz*(.117*a+.07*b+.028*c+.009*d+.005*e-.217*ravine*(1.48-1.29*h))
    fold=grain(.184*q/scale,.437*y/scale-.169*x/scale+.71*b,seed+3)
    z+=scale*(.71*fold+.661*e)
    y+=scale*(.71*fold+.38*d+.27*e)
    # 风化让脊顶横向塌去尖角。只在山顶抑制孤立突刺，崖壁和深谷仍保留尺度变化。
    smooth=band(h,.777,.958)
    for data,amount in ((y,.846),(z,.781)):
        wide=np.pad(data,((0,0),(4,4)),mode='edge')
        avg=sum(weight*wide[:,j:j+data.shape[1]] for j,weight in enumerate((1,4,7,12,16,12,7,4,1)))/64.
        data+=(avg-data)*smooth*amount
    # 风口残留小块节理，沿峰顶逐渐变薄，错开整片长直的剃平轮廓。
    r=grain(x*.42+z*.037,t*4.2,seed+136)
    s=grain(x*1.141+.217*z,t*9.18,seed+151)
    y+=band(h,.78,1.)*(1.431*r+.815*s+1.381*c)
    tone=.64+.13*a+.089*d+.086*e+.11*fold+.11*ravine+.131*h
    p=np.stack((x,y,z),axis=2)
    return _mesh(g,mat,p,tone[...,None]*np.array([127.,144.,155.]))

def _ranges(C):
    # 主要从古松下和桥上看到。三个鞍部错开，河向西北拐时仍能看见水面。
    for k,profile in enumerate([
        [(-422,-37,338),(-381,43,352),(-306,55,318),(-276,39,343),(-212,46,329),(-192,41,328),(-145,54,361),(-127,47,345),(-107,58,348),(-81,51,338),(-63,64,362),(-37,51,342),(-15,54,371),(54,35,331),(97,-37,350)],
        [(-374,-37,257),(-332,54,229),(-298,59,264),(-287,51,252),(-262,73,268),(-251,68,247),(-243,64,235),(-225,59,239),(-213,73,268),(-198,69,257),(-185,63,271),(-177,65,259),(-167,52,247),(-155,51,255),(-137,33,244),(-122,32,226),(-98,23,253),(-77,26,267),(-69,21,261),(-39,38,253),(-26,25,231),(4,36,244),(53,26,273),(86,-39,250)],
        [(-313,-46,181),(-288,53,163),(-266,48,171),(-255,43,162),(-246,48,163),(-237,50,166),(-230,47,167),(-224,53,169),(-220,54,169),(-215,58,170),(-212,59,171),(-208,56,172),(-204,55,172),(-198,50,175),(-191,51,178),(-184,44,182),(-179,43,184),(-170,45,186),(-159,46,184),(-154,51,181),(-146,42,168),(-137,29,182),(-119,25,196),(-99,12,174),(-87,7,171),(-73,11,184),(-62,8,180),(-47,19,183),(-31,14,186),(-26,18,171),(-15,9,182),(-6,16,192),(22,8,177),(57,-38,194)]
    ]):
        g=C.group('层山·叠翠'+str(k+1))
        _ridge(g,184+31*k,profile,(434,421,459)[k],(24,26,31)[k],(94,77,68)[k],'Distant',(1.17,.93,.76)[k])
    g=C.group('峰岭·回溪')
    p=_ridge(g,831,[(-148,-38,148),(-132,4,140),(-102,7,160),(-85,1,135),(-73,-3,138),(-53,1,148),(-41,-5,145),(-35,2,142),(-27,11,133),(-14,12,139),(-4,24,153),(18,13,149),(49,-33,164)],235,34,39,'Distant',.587)

def _cliff(g,guide,seed,nx,ny,base,flare,bend,mat='Crag',rear=32):
    """斜切的断墙。横向断层跟随同一岩脉，竖向凹槽沿冲刷方向连续下切。"""
    ux,high,depth=np.array(guide).T
    u,t=np.meshgrid(np.linspace(ux[0],ux[-1],nx+1),np.r_[np.linspace(0,1,ny+1),[1.023,1.067,1.19,1.39,1.78]])
    h=np.minimum(1,t)-np.maximum(0,(t-1)/.78)**1.434
    a=grain(u*.137,t*2.291,seed)
    b=grain(u*.342+.68*a,t*3.127-a*.39,seed+2)
    c=grain(u*.772+.51*b,t*7.226,seed+3)
    e=grain(u*1.364-a*.327,t*19.61,seed+6)
    x=u-bend*(1-h)+a*.629+b*.486+.173*c+.082*e
    crest=np.interp(u+.81*a+.339*b,ux,high)
    y=base+(crest-base)*h+1.572*a+.741*b+.312*c+.132*e
    axis=y-.457*x+.78*a+.196*b
    shelf=grain(.123*x+.112*t,axis*.513,seed+13)
    line=grain(.211*x,axis*1.341,seed+16)
    trench=(1-abs(.69*b+.39*a))**5
    z=np.interp(u,ux,depth)-flare*(1-h)**1.63+np.maximum(0,t-1)*(flare+rear)
    z+=1.617*a+.815*b+.403*c+.274*e+.617*shelf+.288*line-1.326*trench
    y+=.241*shelf+.202*line+.413*trench
    value=.766+.077*shelf+.093*line+.137*trench+.096*b+.097*e+.081*(h-.5)
    return _mesh(g,mat,np.stack([x,y,z],axis=-1),value[...,None]*np.array([148.,156.,162.]))

def _cataract(C,M):
    g=C.group('峰壁·上峡')
    ridge=_cliff(g,[(-43,-21,108),(-34,2,116),(-26,5,121),(-17,13,109),(-10,21,113),(-7,19,108),(2,27,116),(9,36,115),(12,31,117),(16,36,114),(23,43,143),(33,39,153),(52,-38,168)],512,222,84,-31,12,7.1)
    g=C.group('峰岭·下峡')
    lower=_cliff(g,[(-43,-26,94),(-32,-9,109),(-26,-4,96),(-21,-8,102),(-16,1,94),(-11,1,96),(-8,-2,99),(-5,-3,101),(1,7,103),(6,6,94),(11,12,96),(19,10,102),(24,-15,108)],716,167,58,-32,14,5.)
    g=C.group('峰壁·落水崖')
    falls=_cliff(g,[(-18,-19,100),(-12,6,104),(-8,18,101),(-5,20,101),(-1,22,102),(3,18,101),(10,27,107),(17,14,104),(21,-23,103)],132,113,113,-22,8,3.4)
    _water(C,M)

def _west(C,M):
    """栈桥西北。深处有一列错层山脊，过江后一片绝壁向东偏转，近面收在河心右侧。"""
    # 高谷额外向前伸出较薄的斜脊，近处可见断层，远处看去形成两道明暗交错的边界。
    g=C.group('峰岭·西岚')
    _ridge(g,30491,[(-251,-36,163),(-217,24,149),(-191,37,161),(-177,38,144),(-161,44,166),
            (-153,37,151),(-149,40,154),(-142,32,149),(-135,35,147),(-129,29,146),(-121,36,147),
            (-113,29,145),(-107,31,144),(-102,34,146),(-97,31,146),(-94,32,144),(-91,33,145),
            (-86,30,147),(-81,24,148),(-68,13,158),(-55,10,151),(-38,-37,168)],357,39,43,'Distant',.766)
    g=C.group('峰壁·阴江')
    _cliff(g,[(-181,-32,123),(-169,12,119),(-153,17,121),(-141,13,118),(-129,22,126),(-117,21,121),
            (-112,23,116),(-108,21,125),(-103,23,117),(-92,16,121),(-84,6.4,118),(-80,8.5,133),
            (-76,5,127),(-69,4,123),(-63,1,129),(-51,-22,131)],1351,231,53,-35,17,4.,'Distant',21)
    g=C.group('峰壁·断松台')
    _cliff(g,[(53,-25,23.6),(57,-11,23.),(62,-1.3,21.4),(67,5.2,20.7),(69,6.4,20.3),
            (72,7.06,21.9),(73.5,6.15,23.4),(76,5.13,22.4),(77.3,4.33,22.9),(79,5.01,23.1),
            (81,3.17,20.5),(83,-3.517,21.8),(86,-12.21,22.4),(92,-31.,21.8)],1517,113,81,-33,8.2,.7,rear=1.12)
    pts=np.asarray(g.verts,'f4')
    pts=pts[:,[2,1,0]]
    pts[:,0]*=-1.
    g.verts=pts.tolist()
    # 厚石托住平台。走向一致，但节理和冲刷程度随岩体裂隙改变。
    rng=random.Random(75122);r=rng.uniform
    for i,(x,y,z,w,h,d) in enumerate([
        (-20.5,-4.33,66.1,3.24,9.4,2.21),(-20.31,-3.62,69.42,3.19,9.75,1.77),
        (-20.93,-5.24,73.2,2.93,10.75,1.02),(-21.44,-4.06,75.16,2.61,8.39,1.53),
        (-21.08,-6.27,77.87,2.77,10.57,1.77),(-20.92,-8.3,80.247,2.63,10.39,1.62),
        (-20.34,-15.14,82.47,2.82,10.24,1.23)]):
        az=-1.559+r(-.124,.173)
        _slab(g,(x,y,z),(w,h,d),az,-.273,'717e83',3479+i)
        for j in range(9):
            q=add((x,y,z),(d*r(-.101,1.026),h*r(-.89,.847),w*r(-.93,.823)))
            _slab(g,q,(w*r(.28,.826),h*r(.107,.429),d*r(.41,.89)),az+r(-.174,.081),r(-.47,-.219),'6a7378',1895+33*i+j)
        M.scan(g,(x+d*.74,y-.28,z),(w*.986,h*.93,d*.867),'Scarp1' if i in (1,3,5) else 'Layer1',-1.61,'899a96',-.31)
    pts=np.asarray(g.verts,'f4')
    x,y,z=pts.T
    x+=2.616+.651*np.cos(z*.401)+.316*np.sin(y*.719-z*.427)
    y+=.537*np.sin(x*1.211+z*.776)
    g.verts=pts.tolist()

def _keep(g,points,col,remove):
    """整件替换地标时剔除对应面，压紧顶点索引，避免空顶点拉大包围盒。"""
    used=np.zeros(len(points),bool)
    faces={}
    for key,ids in g.tri.items():
        tri=np.asarray(ids,dtype='i4').reshape(-1,3)
        tri=tri[~remove[tri].any(axis=1)]
        if not len(tri):continue
        used[tri]=True
        faces[key]=tri.ravel()
    rename=np.cumsum(used,dtype='i4')-1
    for name,items in [('verts',points),('col',col),('uv',g.uv),('norm',g.norm)]:
        setattr(g,name,np.asarray(items)[used].tolist())
    g.tri=defaultdict(list,{k:rename[v].tolist()for k,v in faces.items()})

def _retouch(g):
    """让出山口逆光和河谷视线。旧幡和矮绳由带残边的斜幡及榫栏替换。"""
    p=np.asarray(g.verts,'f4').copy()
    col=np.asarray(g.col,'f4').copy()
    rm=np.zeros(len(p),bool)
    x,y,z=p.T
    def mask(*materials):
        sel=np.zeros(len(p),bool)
        for mat in materials:sel[g.tri.get(mat,[])]=True
        return sel
    if g.name=='石门·迎客松':
        rm|=mask('Oak','Cord')&(z<11.32)&(x<3.21)
        rm|=mask('Flag','Beam','Bark')&(z<7.41)&(z>4.62)&(x<-.948)
        # 山口左沿那块方石埋入路肩，草本跟随一起降低。
        sel=mask('Lichen','Leaf','Grass','Fern')&(x<-.63)&(z<5.1)
        y[sel]-=.169+.931*band(z[sel],.22,1.67)
        # 松干逆光。保留树根，老枝向河心探出；小枝随母枝变形。
        sel=mask('Pine','Cedar','Spray','Cloth')&(z<5.41)&(x<3.61)
        a=band(y[sel],.74,2.69)
        b=band(y[sel],1.2,3.43)
        x[sel]+=(-1.144*a+1.141*b)+.413*np.maximum(0,x[sel]+3.136)*b
        y[sel]-=.127*band(y[sel],2.2,3.99)
        col[sel,:3]*=np.array([.742,.761,.79])
        # 沿原先根盘和枝干的连接关系在同一个空间场内风化，保留大小分叉的接缝。
        age=sel&(x<-1.831)
        q,h,d=p[age].T
        low=grain(q*4.71+h*1.39,d*5.24-h*2.711,8764)
        mid=grain(q*11.18+d*4.29,h*8.371+low*.571,1529)
        high=grain(q*18.791-d*6.33,h*15.337+mid,873)
        weight=1.-band(q,-4.13,-1.831)
        x[age]+=weight*(.069*low+.043*mid+.0187*high)
        y[age]+=weight*(.043*mid+.017*high)
        z[age]+=weight*(.084*mid+.027*low-.033*high)
    if g.name=='层山·断崖':
        # 山顶转向右侧峭壁，左面的鞍部保留淡远的天光。
        sel=(z>92)&(x<11)
        y[sel]-=band(y[sel],2,35)*(1-band(x[sel],-9.,11.))*11.5
    if g.name=='峰壁·折岩2':
        # 主瀑前面旧岩样突出的端部浸入深谷。
        sel=(z>74)&(x<23)
        y[sel]-=(1-band(x[sel],5,23))*7.65
    if g.name=='远埠·禾川河谷':
        # 河面透过古松和斜幡，弯道处自然转出近坡。
        t=band(z,31.,49.)*(1-band(z,152.,175.))
        mid=-.511*z-5.433+10.54*np.sin(.08*z-1.182)+.921*np.sin(.222*z-.688)
        edge=x-mid
        dest=_bend(z)
        # 村落与船帆留在下游。上游的田埂埋到重建的河岸下面。
        rm|=mask('Wall','Roof','Bark','Beam','Cloth','Spray')&(z>48)&(z<151)
        x+=((dest-mid)-.234*edge)*t*(1-band(abs(edge),24,68))
        y-=mask('Field')*1.23*t*(1-band(abs(edge),9,29))
    _keep(g,p,col,rm)

def _bend(z):
    return np.interp(z,[42,54,66,77,89,98,111,121,132,145,159],[-24,-26,-32,-34,-40,-48,-54,-57,-63,-74,-84])

def _basin(C):
    # 谷口两侧由同一条河心线放样，上游露水，近岸渐高，最后一段插回既有山体。
    for g in C.allparts:
        if not g.name.startswith('层山·') or g.name=='层山·断崖':continue
        pts=np.asarray(g.verts,'f4').copy()
        x,y,z=pts.T
        yaw=-x/np.maximum(1,z+5)
        valley=band(yaw,.084,.48)*(1-band(yaw,.56,1.02))*band(z,114,169)
        y-=np.maximum(0,y+8.)*.527*valley
        g.verts=pts.tolist()
    g=C.group('峰岭·禾川上游')
    for side in (-1,1):
        u,z=np.meshgrid(np.linspace(0.,1.,24),np.linspace(41,169,198))
        a=grain(u*3.721,z*.079,171+side)
        b=grain(u*6.846+1.87*a,z*.19,831+side)
        c=grain(u*12.3-1.16*b,z*.489,1643+side)
        e=grain(u*21.75,z*1.14,6523+side)
        shore=3.168+.684*a+.326*b+.286*c+.181*e
        dist=shore+u*35.4+1.72*b*u
        # 河口坡度低，露出零碎卵石，根盘高处生密林。
        raised=band(u,.014,.841)*band(z,45,68)*(1-band(z,142,166))
        y=-20.061+.002*z+raised*((13.9 if side<0 else 10.5)+6.18*a+2.61*b)
        y+=.201*c+.209*e+u*(1.153*b+1.235*c+.54*e)-band(u,.848,1)*7.3
        x=_bend(z)+dist*side
        tone=.73+.079*a+.089*b+.076*c+.163*e
        _mesh(g,'Distant',np.stack((x,y,z),axis=-1),tone[...,None]*np.array([118.,131.,128.]),side>0)
    rng=random.Random(3217);r=rng.uniform
    for j in range(65):
        z=r(60,142)
        shift=r(-3.831,3.91)
        k=.114+rng.random()**2*.751
        p=(_bend(z)+shift,-20.456+.002*z,z)
        _pod(g,'Distant',p,(k,k*r(.51,.964),k*r(1.04,2.116)),'777d73',rng)

def _gate(C,M,A):
    g=C.group('石门·风幡')
    # 立在左栏外的驿幡，末端朝谷中撕裂。
    base=(-2.98,-.861,4.85)
    head=(-4.326,3.083,5.267)
    staff=[base,(-3.104,-.353,4.92),(-3.481,.787,5.062),(-3.967,2.024,5.179),head]
    g.tube('Bark',staff,[.079,.071,.057,.049,.041],'8d7254',11,uvsize=.731,cap=True)
    knot=lerp(head,staff[-2],.249)
    g.tube('Oak',[add(knot,(-.568,-.363,.031)),add(knot,(.136,.061,-.029))],[.026,.032],'785336',8,cap=True)
    _tattered(g,knot)
    # 第一段护栏沿实际道路外缘走，与旧绳隔出一个观景缺口。
    prev=None
    for i,z in enumerate([-.418,.701,1.88,3.21,4.38,5.74,7.13,8.62,10.12,11.36]):
        loc=A.length(z)
        foot=A.bank(loc,-1,-.008,-.338)
        tip=add(foot,(-.016+.038*sin(i*3.41),1.315+.078*sin(i*1.86),.031*cos(i*3.23)))
        g.tube('Bark',[foot,lerp(foot,tip,.56),tip],[.101,.083,.091],'886845',9,uvsize=.86,cap=True)
        if i<8:
            for index,t in enumerate((.896,.527)):
                _lash(g,lerp(foot,tip,t),.093,rot(Z,A.aim(loc)),3881+i*73+index)
        if prev:
            for t,s in ((.896,.064),(.527,.046)):
                p=lerp(*prev,t);q=lerp(foot,tip,t)
                g.tube('Bark',[p,add(lerp(p,q,.43),(-.034,-.023,.01)),q],[s,s*.91,s*.963],'987857',8,uvsize=.68)
        prev=foot,tip
    # 道路右沿老崖，按照实际转弯横向退让，给环绕相机留出余量。
    g=C.group('山径1·岩基东壁')
    for z,w,h,d,extra in [(1.61,1.39,1.61,2.23,1.39),(4.85,1.81,3.14,1.85,1.68),(6.94,1.41,2.8,1.67,1.446),(8.74,2.03,4.474,1.51,1.707)]:
        at=A.length(z)
        pt=A.bank(at,1,w+extra,.077)
        M.block(g,add(pt,(.529,0,.331)),(w*.784,h,d),A.aim(at),.574,'88939c','Crag',12)
    g=C.group('石门·盘枝')
    M.pine_arm(g,[(-4.39,3.08,.08),(-4.057,3.176,.532),(-3.506,3.346,.87),(-3.141,3.731,.96),(-2.81,3.928,1.03),(-2.551,3.821,1.159),(-2.07,3.928,1.203),(-1.607,4.129,1.435)],.23,'776347',5,True)
    M.pine_arm(g,[(-2.104,3.93,1.21),(-1.633,3.725,1.395),(-1.336,3.682,1.356),(-.941,3.796,1.411),(-.443,3.761,1.65),(.411,3.973,1.73)],.092,'897452',5,True)

    _old_tree(g,M,A)

def _bridge_wall(C,M,B):
    # 先沿栈桥右缘布置地层，形体随谷道后退，到达听瀑台前止住。
    g=C.group('临渊·岩基右壁')
    for z,w,h,d,extra in [(60.9,1.32,5.85,1.172,.38),(63.6,1.934,6.766,1.988,.94),(65.92,2.111,5.131,1.93,2.34),(68.53,1.96,4.281,1.63,4.25),(70.51,2.1,3.112,1.18,6.82)]:
        at=B.length(z)
        pt=B.bank(at,1,w+extra,-1.091)
        M.block(g,pt,(w*.88,h,d),B.aim(at),.78,'85919c','Crag',12)
        M.scan(g,B.bank(at,1,extra+.78*w,-.074),(d,1.54,.713*w),'Layer1',B.aim(at)-1.571,'a8acb1',-.42)
    g=C.group('峰壁·松涧')
    fold=_cliff(g,[(-11,-23,50),(-7,-11,54),(-3,2.67,49),(-.86,4.6,51),(.56,10.32,51),(2.19,12.17,51),(4.76,13.2,49),(6.01,8.5,51),(7.6,3,52),(8.2,-16,55)],382,79,80,-24,7.,2.41,rear=7.8)

def _pave(g,edges,depth,col,seed,crack=False):
    """沿已经放样的折线砌一块青石。侧面略外倾、缺角、斜切边与板面分开构建。"""
    rg=random.Random(seed)
    edges=np.asarray(edges,'f4')
    axis=edges.mean(0)
    x=edges[3]-edges[0];z=edges[1]-edges[0]
    w=np.linalg.norm(x);span=np.linalg.norm(z)
    if min(w,span)<.084:return
    if crack and w>.782 and span>.399 and rg.random()<.29:
        # 只开裂一次。两边沿同一条断线各自崩角，裂缝内能看到真正的垂直截面。
        t=rg.uniform(.161,.383)
        t2=rg.uniform(.581,.84)
        if rg.random()<.5:t,t2=t2,t
        l0=edges[0]+t*(edges[3]-edges[0])
        l1=edges[1]+t2*(edges[2]-edges[1])
        gap=.0049*unit(x)[0],0.,.0049*unit(x)[2]
        _pave(g,[edges[0],edges[1],l1-gap,l0-gap],depth,col,seed+8413)
        _pave(g,[l0+gap,l1+gap,edges[2],edges[3]],depth,tint(col,.934),seed+1771)
        return
    start=len(g.verts)
    # 非矩形石板同样沿面内方向退台，过窄的台阶不会翻面。
    uv0,uv1=rg.random()*2.1,rg.random()*1.47
    normal=np.cross(z,x);normal/=max(.001,np.linalg.norm(normal))
    if normal[1]<.1:return
    normal=tuple(normal)
    rim=[];lip=min(w,span)
    corners=np.array([[0,0],[0,1],[1,1],[1,0]])
    for i,edge in enumerate(edges):
        here=corners[i]
        width=rg.uniform(.031,.369)*lip
        for step in (-1,1):
            j=(i+step)%4
            delta=edges[j]-edge
            k=min(.289,width*rg.uniform(.481,.989)/max(.001,np.linalg.norm(delta)))
            q=edge+k*delta
            u,v=here+k*(corners[j]-here)
            rim.append((q,u,v,rg.uniform(.009,.027),rg.uniform(-.009,.005)))
        # 偏长的边多一道向内的冲刷切口。
        j=(i+1)%4
        dt=edges[j]-edge
        edge_length=np.linalg.norm(dt)
        samples=3 if edge_length>1.14 else 2 if edge_length>.728 else 1 if edge_length>.41 else 0
        for j0 in range(samples):
            k=(j0+rg.uniform(.68,1.32))/(samples+1.)
            if samples>1:k=.192+.616*k
            u,v=here+k*(corners[j]-here)
            q=edge+k*dt
            off=rg.uniform(-.009,.061)/max(.001,np.linalg.norm(axis-q))
            rim.append((q+(axis-q)*min(.19,off),u,v,rg.uniform(.012,.031),rg.uniform(-.017,.007)))
    n=len(rim)
    for level in range(3):
        for p,u,v,edge,height in rim:
            k=edge/max(.091,np.linalg.norm(axis-p))
            q=p+(axis-p)*(-.28,0,1.07)[level]*k
            dh=(-depth,-1.14*edge,0.)[level]
            q[1]+=dh+height
            shade=(.278,.729,1.)[level]*rg.uniform(.91,1.036)
            g.point(tuple(q),(u*w*.684+uv0,(v*span+dh)*.684+uv1),tint(col,shade),normal if level==2 else None)
    axis[1]+=rg.uniform(.003,.011)
    g.point(tuple(axis),(w*.342+uv0,span*.342+uv1),col,normal)
    f=g.tri['Slate']
    for i in range(n):
        j=(i+1)%n
        for k in (start,start+n):
            f.extend((k+i,k+j,k+n+i,k+j,k+n+j,k+n+i))
        f.extend((start+2*n+i,start+2*n+j,start+3*n))

def _road(C,M,A):
    """每排大石转向路的切线，内弯收短、外弯扇开，露出泥土最少的地方留给脚。"""
    spans=[-9,10.76,22.36,38.33,55.02,66.81,80.74,93.]
    # 段落两端固定，调整一段石路不会改变下一段的落脚高度。
    for part in range(1,8):
        name='山径'+str(part)+'·铺路'
        g=next((g for g in C.allparts if g.name==name),None)
        if not g:continue
        rng=random.Random(12481+part);r=rng.uniform
        old=g
        g=Geo(name)
        d=A.length(spans[part-1])
        end=A.length(spans[part])
        while d<end-.04:
            x,y,z,w=A.pos(d)
            stair=abs(A.gradient(d))>.255 or 60.23<z<67.77
            delta=r(.324,.433)if stair else r(.454,.81)
            if d+delta>end-.177:delta=end-d
            mid=d+.5*delta
            count=rng.choice((1,1,2,2))if stair else rng.choice((2,2,3,3,3,4))
            splits=[-.914]+[.922*(2*k/count-1+r(-.516,.516)/count)for k in range(1,count)]+[.921]
            # 急弯保留楔形泥地，台阶高度用中点而非上沿，避免抬脚时跳变。
            yaw=A.aim(mid)
            def at(off,t,dh):
                s=d+t*delta
                if not stair:
                    # 石缝沿不规则破口走，相邻两排使用同一条边线。
                    seam=d if t<.5 else d+delta
                    s+=.087*sin(seam*2.713+off*2.94)+.043*cos(seam*1.074-off*6.461)
                q=A.point(s,A.pos(s)[3]*off)
                return (q[0],(A.pos(mid)[1] if stair else q[1])+dh,q[2])
            for i,(a,b) in enumerate(zip(splits,splits[1:])):
                if not stair and part>1 and abs(a+b)>.94 and rng.random()<.19:continue
                offset=r(.008,.019)if stair else r(.004,.019)-.009*abs(a+b)
                m0=r(.002,.008);m1=r(.002,.009)
                shrink=r(.039,.12)if not stair and abs(a+b)>1.01 and rng.random()<.31 else 0
                if a<-.84:a+=shrink
                if b>.84:b-=shrink
                e=[at(a+m0,.008,offset),at(a+m0,.996,offset),at(b-m1,.996,offset),at(b-m1,.008,offset)]
                tone=rng.choice(['a6a8a1','979d9f','918c81','b7b3a9','9098a1','919493'])
                _pave(g,e,.304 if stair else .139,tint(tone,r(.76,1.08)),rng.randrange(100000000),not stair and part<5)
            # 路肩冲刷出来的棱片大小按幂律递减，路中只偶尔留几颗碎石。
            for side in (-1,1):
                n=rng.randrange(3,10)
                for j in range(n):
                    pos=d+r(0,delta)
                    lateral=(1-.122*rng.random()**2)*side if j else r(.11,.941)*side
                    q=A.point(pos,A.pos(pos)[3]*lateral,r(-.031,.002)if j else .019)
                    s=.009+.064*rng.random()**2
                    if j==0:s*=.37
                    col=rng.choice(['7c7167','625b50','a3a093','6f6357','4d4338'])
                    st=len(g.verts)
                    an=r(0,tau)
                    for k in range(5):
                        a=an-k*tau/5.
                        v=add(q,rot((s*1.31*cos(a),-.37*s,s*.784*sin(a)),yaw))
                        g.point(v,(v[0],v[2]),tint(col,.631))
                    g.point(add(q,(.171*s,r(.183,.507)*s,0)),(q[0],q[2]),col)
                    for k in range(5):g.tri['Slate'].extend((st+k,st+(k+1)%5,st+5))
            d+=delta
        if len(g.verts):C.allparts[C.allparts.index(old)]=g

def _leaves(C,A):
    """落叶只落在石面朝上的部位，石缝和路肩较多。卷起的叶缘会在近处留下细小阴影。"""
    cr=np.asarray(A.points)
    dr=np.gradient(cr[:,0],cr[:,2])
    for section,count in [(1,397),(2,185),(3,117),(4,97),(5,49)]:
        g=next((g for g in C.allparts if g.name=='山径'+str(section)+'·铺路'),None)
        if g is None:continue
        def weight(x,y,z,nx,ny,nz):
            axis=lambda k:np.interp(z,cr[:,2],k)
            off=abs(x-axis(cr[:,0]))/np.sqrt(1+axis(dr)**2)/axis(cr[:,3])
            damp=grain(x*2.31+.417*z,z*1.336,9373+section)
            return (.016+band(off,.191,.811)**2)*band(ny,.694,.92)*(.63+.561*damp)**2*band(z,-5.31,-1.361)
        rng=random.Random(71841+section);r=rng.uniform
        for j,(p,n) in enumerate(_surface(g,count,1437+section,weight,{'Slate'})):
            p=add(p,m(n,.0027))
            side=unit(cross(n,rot(X,r(0,tau))))
            direct=unit(cross(n,side))
            k=r(.043,.161)
            if j%11==0:
                mid=add(p,add(m(direct,.76*k),m(n,.037*k)))
                tip=add(mid,add(m(side,.163*k),m(direct,1.28*k)))
                g.tube('Bark',[p,mid,tip],[.004,.0037,.0019],'835d38',4)
                g.tube('Bark',[mid,add(mid,m(side,.71*k))],[.0025,.001],'8f6a49',3)
                continue
            tone=rng.choice(['b06531','7e461e','ab6636','b3894f','b5824a','863e20','60371d','af5625','975933'])
            width=r(.063,.255)*k
            bow=r(-.211,.211)*k
            curl=r(.041,.118)*k
            first=len(g.verts)
            for i in range(6):
                t=i*.2
                center=add(p,m(direct,k*(t-.449)))
                center=add(center,m(side,bow*(t*t-.5)))
                center=add(center,m(n,curl*abs(2*t-1)**1.419))
                for sign in (-1,0,1):
                    w=width*(.031+.973*sin(t*pi)**.741)*r(.862,1.138)
                    q=add(add(center,m(side,w*sign)),m(n,abs(sign)*.173*w))
                    g.point(q,(.51+.291*sign,t),tint(tone,1.11 if sign==0 else r(.71,1.036)),n)
            g.connect('Bark',first,2,5)

def _shoulders(C,M,A):
    """山道转弯处露出层理和落石。最大尺度由所在位置到道路的净距离决定。"""
    route=np.asarray(A.points)
    center=route[:,:3]
    for section in (1,2,3,4):
        wall=next((g for g in C.allparts if g.name=='山径'+str(section)+'·岩基'),None)
        if wall is None:continue
        g=C.group('山径'+str(section)+'·崖沿')
        def weight(x,y,z,nx,ny,nz):
            level=np.interp(z,route[:,2],route[:,1])
            # 岩底保留大面，接近路基再加碎块、裂隙和背阴的蕨类。
            return band(y-level,-5.8,-2.6)*(1.-band(y-level,2.61,5.36))*band(z,-2.,1.)*band(-nz-.29*nx+.53*ny,-.29,.73)
        points=_surface(wall,167,8914+section,weight,{'Crag','Lichen'})
        rng=random.Random(8163+section);r=rng.uniform
        count=0
        for j,(p,n) in enumerate(points):
            delta=center-p
            dist=delta[:,0]**2+delta[:,2]**2
            index=int(np.argmin(dist))
            gap=sqrt(dist[index])-route[index,3]
            if gap<.163 or gap>3.126 or n[1]<.094:continue
            scale=min(r(.146,.838),.517*gap)
            across=rot(X,A.aim(A.length(p[2])))
            sign=1 if dot(across,delta[index])<0 else -1
            az=atan2(n[0],n[2])+pi+r(-.437,.331)
            tilt=r(.146,.48)*sign
            if scale>.487 and count<7:
                q=sub(p,m(n,scale*.333))
                M.scan(g,q,(scale,r(.513,1.142)*scale,.51*scale),'Layer2' if count%2==0 else 'Shelf2',az,'92958b',tilt)
                count+=1
            else:
                _slab(g,sub(p,m(n,.213*scale)),(scale,scale*r(.191,.403),.415*scale),az,tilt,
                      rng.choice(['6e7574','68726d','828584','6e726a','746f65']),8916+section*73+j)
            if n[1]>.276 and j%2:
                if j%5==0:_copse(g,M,rng,p,min(.744,scale),1)
                else:M.fern(g,p,min(.559,scale)*r(.773,1.441),rng.choice([0,0,1]),6)

def _wall(C,M):
    """崖面为推覆的叠层岩。沿多个具有相同倾角的侵蚀面逐排并入带纹理的局部扫描断面。"""
    # 从镜头右侧向路内，山体有三段退距。最贴身的几块倾角沿下坡方向延伸。
    for bridge in (False,True):
        g=C.group('临渊·苔痕' if bridge else '石门·斜脉')
        if bridge:
            faces=[(12.83,7.221,66.821,2.163,1.272,.813,-1.926,-.34,'Shelf1'),
                   (12.703,9.035,66.972,1.968,1.877,1.131,-2.144,-.51,'Layer0'),
                   (13.98,11.128,65.837,3.376,1.879,1.416,-1.873,-.26,'Shelf1'),
                   (11.779,8.212,68.047,1.843,1.049,1.021,-2.015,-.381,'Layer1'),
                   (12.147,10.011,68.483,2.392,1.321,.897,-2.136,-.371,'Layer1'),
                   (11.794,6.513,70.472,2.91,2.413,1.243,-2.179,-.291,'Scarp1'),
                   (11.892,9.153,70.538,2.897,1.896,.943,-2.144,-.291,'Shelf1'),
                   (12.437,7.342,66.827,1.778,.861,.738,-2.231,-.439,'Shelf1')]
        else:
            faces=[(2.302,.133,1.22,1.716,1.314,.752,-1.104,-.34,'Shelf0'),
                   (2.913,1.063,1.661,1.284,.892,.773,-1.104,-.34,'Layer1'),
                   (3.321,.469,3.604,1.921,1.634,1.104,-1.298,-.281,'Layer0'),
                   (3.926,1.935,3.784,2.422,1.592,1.021,-1.117,-.267,'Shelf1'),
                   (5.441,1.817,6.05,2.168,2.016,.944,-.962,-.371,'Shelf1'),
                   (5.43,-.728,6.187,2.713,.886,.817,-1.171,-.327,'Layer1'),
                   (7.233,.087,8.478,3.646,2.29,1.269,-1.374,-.471,'Scarp1'),
                   (5.857,3.501,5.847,2.216,2.991,1.061,-1.13,-.47,'Scarp1'),
                   (6.432,5.733,6.67,1.133,2.126,.983,-1.12,-.32,'Shelf1')]
        for i,(x,y,z,w,h,d,a,dip,key) in enumerate(faces):
            M.scan(g,(x,y,z),(w,h,d),key,a,('bdd1ce','adb9b0','afb9bd','979e9d')[i%4],dip)

def _fern_bank(g,M,p,radius,direction,tone,seed):
    """半垂的野姜。带弯曲叶脉的长叶从同一根缘伸出。"""
    rand=random.Random(seed);r=rand.uniform
    for j in range(rand.randint(5,9)):
        angle=direction+(j-3.19)*.494+r(-.151,.174)
        length=radius*r(.537,1.112)
        side=rot((length*r(.063,.112),r(-.043,.041)*length,0),angle)
        d=rot((0,length*r(-.434,.498),length*r(.58,.93)),angle)
        k=rand.choice([.085,.27,.418,.591,.757])
        M.blade(g,'Leaf',p,d,side,(k-.075,.506,k+.075,.998),tint(tone,r(.983,1.472)),length*r(.221,.456),.619)

def _lash(g,anchor,w,dir,seed):
    """横木和柱子间有交叉绞紧的麻绳，尾梢松散下垂。"""
    rng=random.Random(seed)
    u=unit((dir[0],0,dir[2]));v=cross(Y,u)
    rope=rng.choice(['b49a68','9d8856','b7a383'])
    for index in range(2):
        n=38 if index==0 else 27
        def pt(i):
            a=tau*i/12
            k=w*(1.12+.067*sin(7*a+seed))
            j=(i-n*.5)*.00212
            if index==0:
                return add(anchor,add(m(u,cos(a)*k),add(m(v,sin(a)*k),m(Y,j+.083*sin(a)+.014))))
            return add(anchor,add(m(Y,cos(a)*w*.772),add(m(v,sin(a)*w*1.19),m(u,j+.063+.044*cos(a)))))
        g.tube('Cord',[pt(j)for j in range(n+1)],.0126,rope,5,uvsize=.317)
    foot=add(anchor,m(v,w*1.056))
    g.tube('Cord',[foot,add(foot,m(v,.015)),add(foot,add(m(v,.023),m(u,.073))),add(foot,add(m(Y,-.128),m(u,.066)))],[.017,.023,.018,.012],rope,6)
    for j in range(5):
        at=add(foot,add(m(Y,-.125),m(u,.066)))
        tip=add(at,rot((.027,-rng.uniform(.013,.093),.039),j*2.4))
        g.tube('Cord',[at,tip],[.006,.001],rope,3)

def _tattered(g,knot):
    """幡布共用一根缠杆。不规则缺口和透孔是剪开的网格，细丝从实际断边垂下来。"""
    rng=random.Random(638);r=rng.uniform
    def cloth(u,t):
        wave=.164*sin(7.72*u+3.166*t)+.048*sin(18*u+4.71*t)
        xx=-.602*u+(.281-.621*u)*t-.176*t*t+.206*sin(t*6.4+u)*t-.16*sin(t*4.61)*u
        yy=.384*u+2.347*t-.217*sin(5.2*u+.57)*t-.109*sin(12.*u-1.76*t)*t
        zz=.021+wave*t**.552+.173*sin(4.681*t+.4)*t+.064*t
        return add(knot,(xx,-yy,zz))
    tail=[.731,.29,.381,.582,.516,.73,.679,.613,.892,.762,.491,1.062,.871,.593,.691,.363,.626,.484,.295,.16,.461,.361,.216,.414,.42,.121,.203,.123]
    m0=len(tail)-1;n=39
    def t0(i,j):return min(j/n,tail[i])
    ix=np.zeros((m0+1,n+1),dtype=int)
    for i in range(m0+1):
        prev=None
        for j in range(n+1):
            t=t0(i,j)
            if j and t==t0(i,j-1):
                ix[i,j]=prev
                continue
            u=i/m0
            tip=(1 if i in (0,m0)or t>=tail[i] else 0)
            point=cloth(u+r(-.008,.008)*t,t+r(-.007,.007)*t)
            shade=(.862+.135*sin(7.972*u+1.87*t)+.054*sin(u*41.31)+r(-.061,.091))*(1.079 if tip else 1.)
            prev=g.point(point,(u,1-t),tint('a1462f',shade))
            ix[i,j]=prev
    for i in range(m0):
        for j in range(n):
            if ((i-5)/1.36)**2+((j-18)/2.41)**2<1.15 or ((i-15)*.621)**2+((j-12)*.411)**2<.96:continue
            if (i-22)**2+(j-3)**2<3.8 or 21<i<25 and j in (6,7):continue
            if j>9 and rng.random()<.031:continue
            a,b,c,d=ix[i,j],ix[i+1,j],ix[i+1,j+1],ix[i,j+1]
            if d!=a:g.tri['Flag'].extend((a,b,d))
            if b!=c:g.tri['Flag'].extend((b,c,d))
        if i%2==0 or i in (11,21,25):
            a=g.verts[int(ix[i,n])]
            length=r(.047,.359)
            b=add(a,(-.083,-.43*length,.037));c=add(a,(-.109,-length,.017))
            g.tube('Flag',[a,b,c],[r(.008,.024),.008,.001],rng.choice(['8f311e','753221','9e5338']),4,uvsize=.183)
    for i in range(5):
        u=i*.25
        a=cloth(u,0)
        g.tube('Cord',loop(a,.041,(-.602,-.39,0),9),.008,'968460',4,True)

def _pine_hair(g,M,start,angle,length,elevation,seed):
    """近景松的实枝和针束。分枝先下沉再抬升，叶梢从各自的小枝末端长出。"""
    rng=random.Random(seed);r=rng.uniform
    tr=[start,add(start,rot((length*.46,elevation*.37-.101*length,-.068*length),angle)),
        add(start,rot((length*.72,elevation*.51,.061*length),angle)),add(start,rot((length,elevation,0),angle))]
    pts=crv(tr,3)
    g.tube('Pine',pts,[length*(.042*(1-j/9)**.65+.0051) for j in range(10)],'725839',7,uvsize=.473)
    for i in range(5):
        foot=pts[4+i]
        a=angle+(-1 if i%2==0 else 1)*r(.62,1.29)
        tip=add(foot,rot((length*r(.23,.468),length*r(.036,.26),0),a))
        middle=add(lerp(foot,tip,.61),(0,-.057*length,0))
        g.tube('Pine',[foot,middle,tip],[.012,.007,.003],'956f4b',4,uvsize=.461)
        for k in range(4):
            u=a+(k-2)*.714
            root=lerp(middle,tip,.461+.177*k)
            twig=add(root,rot((length*r(.143,.293),length*r(.064,.291),0),u))
            g.tube('Pine',[root,twig],[.0053,.0023],'a97b54',3,uvsize=.244)
            # 轮廓混用少量本项目松针纹理和单片三角针叶。
            h=length*r(.132,.319)
            for j in range(2):
                t=u+j*1.62
                M.blade(g,'Cedar',root,rot((0,h*.708,h),t),rot((h*.216,0,0),t),(.006,.565,.225,.998),tint('a7b37c',r(.986,1.71)),up=.57)
            for j in range(17):
                t=j*2.4+r(-.21,.21)
                h0=r(.43,1.28)*h
                unitdir=unit(add(m(unit(sub(twig,root)),.463),(.861*cos(t),r(-.34,.963),.836*sin(t))))
                p=lerp(root,twig,r(.596,1))
                side=m(unit(cross(unitdir,Z)),r(.0014,.0039))
                q=add(p,m(unitdir,h0))
                g.face('Cloth',[sub(p,side),add(p,side),q],tint('697143',r(.681,1.43)),[(0,0),(1,0),(.5,1)],unit(add(Y,unitdir)))

def _old_tree(g,M,A):
    # 受光小枝从盘曲的老干逐层分开。左下凉湿处附着细根和几束长苔。
    anchors=[((-3.55,3.37,.849),-.886,.717,.326),
        ((-3.09,3.75,.981),1.19,.762,.233),((-2.546,3.815,1.149),-.81,.493,-.163),
        ((-2.077,3.92,1.213),-.93,.631,.283),((-1.72,3.797,1.368),.681,.772,.376),
        ((-1.551,3.714,1.389),-.221,.471,.221),((-1.241,3.689,1.371),-.737,.572,.319),
        ((-.975,3.798,1.407),1.03,.623,.271),((-.616,3.767,1.594),-.619,.761,.259),
        ((-.34,3.781,1.65),-.338,.692,-.119),((.053,3.871,1.713),.156,.63,.427),
        ((.409,3.967,1.73),-.884,.643,.272)]
    for j,(pt,an,w,k) in enumerate(anchors):
        _pine_hair(g,M,pt,an,w,k,6733+j*217)
    M.pine_arm(g,[(-2.178,3.917,1.196),(-1.948,4.086,1.169),(-1.586,4.234,1.284),(-1.274,4.221,1.141),(-.952,4.467,1.08),(-.355,4.546,1.276),(.528,4.458,1.158)],.107,'78613d',4,True)
    for j,(pt,an,w,k) in enumerate([
        ((-1.911,4.092,1.19),.828,.847,.173),((-1.433,4.223,1.26),.671,.69,.29),
        ((-1.055,4.374,1.101),-.311,.919,-.077),((-.612,4.529,1.19),.458,.733,.009),
        ((-.169,4.531,1.249),-.835,.686,-.124),((.367,4.431,1.17),-.457,.773,-.324)]):
        _pine_hair(g,M,pt,an,w,k,8813+j*419)
    # 露根在盘根母体与路肩夹缝中接地。
    for i,(p,w,a) in enumerate([((-3.988,.062,.817),1.086,.517),((-4.432,.442,-.365),1.,.993),((-4.174,-.041,1.511),.847,-.434)]):
        M.scan(g,p,(w,.117*w,.54*w),'Root1' if i%2 else 'RootDark1',a,'9f845f',-.29)
    rng=random.Random(554139);r=rng.uniform
    for i in range(31):
        z=r(-.721,2.77)
        p=A.bank(A.length(z),-1,r(.016,.419),r(-.071,.016))
        if i%5==0:_fern_bank(g,M,p,r(.292,.555),-2.56,'b7bc98',31743+i)
        else:M.fern(g,p,r(.091,.379),rng.choice([0,0,1]),4)
    # 主枝上向阳的沟缘附着苔屑。
    for st,en,k in [((-4.163,3.258,.483),(-3.466,3.536,.872),.058),
                    ((-3.267,3.769,.92),(-2.761,4.031,1.04),.054),
                    ((-2.739,4.03,1.067),(-2.341,3.962,1.14),.049)]:
        for i in range(22):
            t=r(.0,1)
            p=add(lerp(st,en,t),(r(-.037,.037),r(-.073,.023),r(-.063,.044)))
            tone=rng.choice(['696738','665f37','535635','69623a'])
            sz=r(.57,1.61)*k
            _pod(g,'Thicket',p,(sz*.93,sz*.337,sz*.691),tone,rng)

def _loft_samples(a,n,closed=False):
    """沿木纹或截面做三次插值，闭环复用同一组首尾点，变密后不引入纵向开缝。"""
    length=len(a) if closed else len(a)-1
    u=np.linspace(0.,length,n+1)
    ix=np.minimum(length-1,u.astype('i4'))
    t=(u-ix)[:,None,None]
    p,q,r,s=(a[(ix+j)%length if closed else np.clip(ix+j,0,length)] for j in (-1,0,1,2))
    return q+.5*t*((r-p)+t*(2*p-5*q+4*r-s+t*(3*(q-r)+s-p)))

def _pine_skin(g,rings,seed):
    """从原树干和侧枝的实际截面重建一层连续外皮。鳞片之间的裂隙与苔染共享同一表面。"""
    n0=len(rings)-1
    trunk=rings.shape[1]==28
    arm=n0>=23
    nu,nv=(147,184) if trunk else (43,87) if arm else (21,22)
    # 平缓旧的粗棱，保留枝节、盘根的整体轮廓。
    a=rings[:,:-1].astype('f8')
    for _ in range(2):
        a=.242*np.roll(a,1,axis=1)+.516*a+.242*np.roll(a,-1,axis=1)
        a[1:-1]=.164*a[:-2]+.672*a[1:-1]+.164*a[2:]
    base=_loft_samples(_loft_samples(a,nv).swapaxes(0,1),nu,True).swapaxes(0,1)
    centers=base[:,:-1].mean(axis=1)
    delta=base-centers[:,None,:]
    radius=np.linalg.norm(delta,axis=2)
    normal=delta/np.maximum(1.e-6,radius[...,None])
    run=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(centers,axis=0),axis=1))]
    angle,height=np.meshgrid(np.linspace(0.,1.,nu+1),run)
    x,y,z=base.transpose(2,0,1)
    big=grain(x*3.72+.44*z,y*3.17-.23*z,seed)
    seam=grain(x*7.88-z*5.12,y*6.29+2.71*z+big,seed+7)
    fine=grain(x*19.13+z*13.47,y*17.961-z*14.33,seed+19)
    skin=grain(x*31.75-z*28.47,y*31.16+z*8.2,seed+79)
    cell=angle*(29 if trunk else 11 if arm else 6)+.57*big+.247*seam+.092*fine
    # 横断缝在相邻两瓣上错开。主裂隙的两边保留亮褐色的新鲜木质。
    annual=height*(4.31 if trunk else 7.27)+.381*seam+.73*big+.157*fine
    long=(1-np.abs(np.sin(cell*pi)))**1.72
    crack=(1-np.abs(np.cos(annual*pi)))**2.86
    side=(1-np.abs(np.sin((cell*2.+.317*annual+.13*seam)*pi)))**3.74
    trough=np.maximum(long,np.maximum(crack*.831,side*.549))
    failure=.713*big+.361*seam+.283*fine+.171*skin
    thick=np.minimum(radius*.226,.062 if trunk else .039)
    # 鳞片刻入干面，少量剥落处翘起约一至三厘米。
    rel=.582+.38*failure+.236*seam+.162*fine+.101*skin-.911*trough
    p=base+normal*(thick*rel)[...,None]
    p[:,-1]=p[:,0]
    pale=band(.48*big+.31*seam-.56*long+.41*skin,-.31,.36)
    wet=grain(x*3.21+.364*y,z*2.601+y*4.152,seed+58)
    moss=band(normal[...,1]+.733*wet+.472*fine,.294,.954)
    tone=np.array([92.,73.,59.])+pale[...,None]*np.array([112.,73.,34.])
    tone=tone*(1.-moss[...,None])+np.array([163.,165.,67.])*moss[...,None]
    value=.963+.213*fine+.146*skin+.14*big-.646*trough
    col=np.clip(tone*value[...,None],0,255).astype('u1')
    start=len(g.verts)
    g.verts.extend(p.reshape(-1,3).tolist())
    g.norm.extend([O]*p.shape[0]*p.shape[1])
    g.col.extend([(*c,255) for c in col.reshape(-1,3).tolist()])
    uv=np.stack((angle*(3.47 if trunk else 1.38),height*1.37),axis=-1)
    g.uv.extend(uv.reshape(-1,2).tolist())
    g.connect('Pine',start,nu,nv)

def _bark(C,M):
    rng=random.Random(215187);r=rng.uniform
    g=C.group('石门·苍松鳞裂')
    for src in [a for a in C.allparts if a.name in ('石门·迎客松','石门·盘枝')]:
        uv=np.asarray(src.uv)
        pts=np.asarray(src.verts)
        pine=np.zeros(len(pts),bool)
        pine[src.tri['Pine']]=True
        remove=np.zeros(len(pts),bool)
        # 松干的每圈从零到同一纹理周长。识别母枝后把表面附着的十二根旧圆棱一起移除。
        first=np.nonzero(pine&(uv[:,0]==0)&(uv[:,1]==0)&(pts[:,0]<1.3)&(pts[:,2]<3.16))[0]
        for offset in first:
            if offset+28>len(pts) or remove[offset]:continue
            size0=next((n for n in (27,16) if abs(uv[offset+n,0]-1.771)<.001 and uv[offset+n,1]==0),None)
            if not size0:continue
            stride=size0+1
            nr=1
            while offset+(nr+1)*stride<=len(pts) and abs(uv[offset+nr*stride,1]-.092*nr)<.001:
                nr+=1
            if nr<6:continue
            end=offset+nr*stride
            rings=pts[offset:end].reshape(nr,stride,3)
            centers=rings[:,:-1,:].mean(axis=1)
            if centers[:,1].min()>5.41 or centers[:,1].max()<.36:continue
            _pine_skin(g,rings,2151+int(offset))
            for _ in range(12):
                if end+14>len(uv) or not pine[end] or uv[end,1]!=0 or uv[end,0]!=0:break
                if uv[end+6,1]!=0 or uv[end+7,1]<=0 or uv[end+7,0]!=0:break
                end+=7
                while end+7<=len(uv) and pine[end] and uv[end,1]>0 and uv[end,0]==0:end+=7
            remove[offset:end]=True
        if remove.any():_keep(src,pts,src.col,remove)
    # 穿过松枝的光照亮苔边。细叶直接依附高分辨率树皮，背光底部只留暗痕。
    def moist(x,y,z,nx,ny,nz):
        pockets=grain(x*2.71+z*.891,y*4.36,869)
        return band(ny+.371*nx-.33*nz,.11,1.03)*band(y,.16,.51)*(1-band(y,4.1,5.04))*band(pockets,-.3,.65)
    for point,n in _surface(g,651,3441,moist,{'Pine'}):
        s=r(.016,.084)
        base=sub(point,m(n,.117*s))
        tone=rng.choice(['8a8f4e','77853d','8f8849','737f39','9e9346'])
        a=r(0.,tau)
        for j in range(2):
            b=a+j*1.83
            direction=add(m(n,s*r(.257,.781)),rot((0,.14*s,s*.718),b))
            M.blade(g,'Spray',base,direction,rot((s*.924,0,0),b),(0,0,1,1),tint(tone,r(1.153,1.693)),.091*s,.68)
        if r(0,1)<.351:
            for j in range(5):
                b=a+j*2.4
                w=rot((.116*s,0,0),b)
                top=add(point,add(m(n,s*r(.281,.835)),rot((0,.18*s,.39*s),b)))
                g.face('Cloth',[sub(base,w),add(base,w),top],tint(tone,r(.611,1.147)),[(0,0),(1,0),(.5,1)],n)

def _pod(g,mat,center,scale,tone,rng):
    """六瓣的闭合石粒或苔丘。上下极各只留一个顶点。"""
    start=len(g.verts)
    w,h,d=scale
    phase=rng.uniform(0,tau)
    g.point(add(center,(0,-h,0)),(.5,0),tint(tone,.31))
    for j in range(2):
        for i in range(6):
            a=phase+tau*i/6+.171*j
            k=rng.uniform(.876,1.151)*(1-.293*j)
            p=add(center,(cos(a)*w*k,h*(-.25+.913*j+rng.uniform(-.181,.109)),-sin(a)*d*k))
            g.point(p,(.486+.441*cos(a),.527+.438*sin(a)),tint(tone,.719+.24*j))
    g.point(add(center,(0,h,0)),(.5,1),tint(tone,1.167))
    for i in range(6):
        j=start+1+i;k=start+1+(i+1)%6
        g.tri[mat].extend((k,j,start,j,k,j+6,k,k+6,j+6,j+6,k+6,start+13))

def _slab(g,p,half,angle,tilt,col,seed):
    """块状页岩的台阶和折角。崖面顺层走，单块岩体在垂直层面上错开。"""
    rng=random.Random(seed);r=rng.uniform
    w,h,d=half
    rim=[(-1,-.57),(-.87,.78),(-.47,1),(.617,.964),(.975,.63),(1,-.52),(.718,-.87),(-.14,-1),(-.841,-.88)]
    rim=[(x+r(-.061,.075),z+r(-.106,.065),r(-.146,.129))for x,z in rim]
    sx=r(-.233,.161);sz=r(-.171,.106)
    base=len(g.verts)
    n=len(rim)
    for j,(rise,stretch,f) in enumerate(((-1,.78,.45),(-.83,1.02,.623),(.631,.963,.839),(.876,.932,.912),(1,.806,1.))):
        for i,(x,z,drop) in enumerate(rim):
            u=(x*stretch+rise*sx+r(-.026,.029))*w
            v=(z*stretch+rise*sz+r(-.045,.047))*d
            y=(rise+drop+r(-.037,.048))*h+tilt*u
            g.point(add(p,rot((u,y,v),angle)),(.291*u,.26*(v+y)),tint(col,f*r(.841,1.126)))
    g.point(add(p,rot((sx*w,1.023*h+sx*w*tilt,sz*d),angle)),(.11,.017),tint(col,1.071))
    g.point(add(p,rot((-sx*w,-1.013*h-sx*w*tilt,-sz*d),angle)),(.11,.017),tint(col,.38))
    faces=g.tri['Crag']
    for i in range(n):
        k=(i+1)%n
        for j in range(4):
            a=base+j*n
            faces.extend((a+i,a+k,a+n+i,a+n+i,a+k,a+n+k))
        faces.extend((base+4*n+i,base+4*n+k,base+5*n,base+k,base+i,base+5*n+1))

def _stream(g,source,splash,width,count,seed):
    """每条水脉分别从岩唇抛出。等时间取点，纵向纹理仍用归一化落差，供游戏按重力滚动。"""
    rand=random.Random(seed);r=rand.uniform
    drop=source[1]-splash[1]
    seconds=sqrt(2.*drop/9.81)
    nx=4;ny=max(15,min(31,round(12*seconds)))
    # 岩唇比水面低一掌，向后延伸到上一跌的落点。即使从侧面看也有完整的上游。
    _slab(g,add(source,(0,-1.034,1.471)),(max(.742,width*.689),.877,1.835),.026,.037,'73858e',seed+87)
    for j in range(3):
        side=1 if j%2 else -1
        x=source[0]+side*width*(.447+.093*j)
        _slab(g,(x,source[1]-.667+.13*j,source[2]+.722),
              (min(.22*width,.541),.725,.949),side*.271,.131,'76858c',seed+451*j)
    for j in range(count):
        central=j<3
        offset=(-.24+j*.224 if central else r(-.563,.556))*width
        span=width*(.408 if central else r(.026,.196))
        depth=r(-.244,.31) if not central else .04*j
        phi=r(0,tau)
        y0=r(-.087,.164)
        fall=drop*(r(1.021,1.099) if central else r(.804,1.169))
        drift=r(-.133,.174)*width
        wind=r(-.383,.336)
        reach=r(.946,1.047) if central else r(.862,1.19)
        start=len(g.verts)
        for k in range(-4,ny+1):
            t=max(k/ny,0.)
            upstream=max(-k*.25,0.)
            h=.068*t+.932*t*t
            # 上段收细，下段被气流吹散，雾化程度随落差增长。
            spread=(.96-.244*sin(pi*t)+.327*t*t)*(1.+(.103 if central else .327)*sin(9.89*t+phi))
            dx=offset*(1+.123*t)+drift*t*t+.154*upstream
            dz=depth+.191*t*sin(7.276*t+phi)+wind*t*t+upstream*3.08
            y=source[1]+y0-fall*h+.303*upstream
            x=source[0]+(splash[0]-source[0])*t+dx
            z=source[2]+(splash[2]-source[2])*t*reach+dz
            for i in range(nx+1):
                u=i/nx
                swirl=.074*sin(phi+11.41*t+5.34*u)+.052*sin(21.117*t-phi+7.91*u)
                v=(u-.5)*span*spread
                point=(x+v+swirl*t,y+r(-.041,.041),z+swirl+.09*v+.042*t*cos(12.73*u+phi))
                brightness=(.89 if central else .99)+.127*sin(phi+u*4.46+t*2)+r(-.083,.082)
                g.point(point,(u,.084+.872*h-.083*upstream),tint('d5e3e9',brightness))
        g.connect('Veil',start,nx,ny+4)
    # 岩台回溅成短弧。只在两次跌水之间生成，入谷末段由水雾收住。
    if splash[1]<-12:return
    for j in range(23):
        a=r(0,tau)
        q=add(splash,(r(-.48,.49)*width,r(.046,.531),r(-.34,.31)))
        leap=r(.32,.923)
        start=len(g.verts)
        for k in range(8):
            t=k/7
            vel=leap*t
            y=leap*t*(1.892-2.674*t)
            for side in (-1,1):
                p=add(q,rot((side*leap*(.127-.101*t),y,vel),a))
                g.point(p,(.5+.471*side,t),tint('dbe9ec',r(.877,1.083)))
        g.connect('Veil',start,1,7)

def _water(C,M):
    # 石舌切开上游的水幕。每股水落到下一处被冲刷的台阶后再次溢出。
    g=C.group('瀑·冲蚀台')
    ledges=[(2.3,17.805,99.16,4.376,2.32,2.91,.113),
            (-1.741,15.273,99.764,1.896,2.151,2.814,.049),
            (4.904,14.551,98.078,2.433,2.81,2.531,.074),
            (1.761,10.006,96.279,3.532,2.381,2.597,.094),
            (-3.282,8.401,96.941,2.831,2.415,2.346,.131),
            (-6.544,6.526,97.103,2.931,1.877,2.927,.098),
            (4.653,10.417,96.482,2.42,3.007,1.948,.051),
            (5.064,4.07,94.191,2.943,1.53,2.601,.111),
            (-.339,-1.367,93.03,6.322,2.021,2.593,.05),
            (-4.747,-1.641,93.73,3.791,2.029,3.548,-.103),
            (-.13,-6.113,94.41,8.554,5.659,3.91,-.08)]
    random0=random.Random(87348);r=random0.uniform
    for i,(x,y,z,w,h,d,k) in enumerate(ledges):
        _slab(g,(x,y,z),(w,h,d),r(-.19,.19),k,'89969b',i*1901+71)
        for j in range(4):
            t=r(-.97,.97)
            _slab(g,(x+t*w,y-.32*h+k*w*t,z-.74*d),(r(.39,.783)*w,h*r(.563,1.231),d*.411),r(-.29,.31),k+r(-.09,.09),'92989c',i*1731+j)
    # 断崖从两股水之间探出，水流只能从结构较低的位置汩出。
    for i,(x,y,z,w,h,d) in enumerate([(-1.423,10.089,94.61,.926,4.534,1.68),(-5.29,5.067,92.437,.726,3.998,1.281),
                         (-6.817,7.716,96.681,1.052,3.086,2.317),(3.436,7.232,92.891,.966,4.392,1.473),
                         (1.914,3.333,91.32,.53,4.122,1.387),(-2.434,-.135,90.1,1.151,3.461,1.88)]):
        _slab(g,(x,y,z),(w,h,d),.103,.177,'77878d',i*5192+734)
        M.scan(g,(x,y-.15*h,z-.527*d),(w*1.131,h*.841,d*.759),'Shelf2',3.22,'8f9b99',-.181)
    for k,rows in enumerate([
        [((2.177,20.381,96.873),(.924,11.749,93.43),3.64,22),
         ((-1.399,17.967,97.739),(-3.117,10.463,94.46),1.073,11),
         ((4.925,17.871,95.942),(4.166,12.893,94.047),1.126,7)],
        [((1.186,12.992,93.901),(-.547,-.063,89.849),3.364,25),
         ((-3.196,11.495,94.873),(-4.191,-.21,90.163),1.59,15),
         ((-5.928,8.973,94.017),(-6.583,.017,90.708),.927,9),
         ((4.367,14.06,94.845),(4.394,4.617,91.362),1.577,12),
         ((4.384,5.882,91.371),(3.771,-.241,89.947),1.335,8)],
        [((-.422,1.116,90.422),(-2.23,-24.94,85.47),5.29,22),
         ((-4.614,.864,90.947),(-6.415,-25.41,86.97),1.873,9)]
    ]):
        g=C.group('瀑·'+('石梁飞练','高崖分珠','跌水入谷')[k])
        for j,(source,landing,width,count) in enumerate(rows):
            _stream(g,source,landing,width,count,89031+1731*k+381*j)
    g=C.group('瀑·前涧')
    for i,(x,y,z,w,h,d) in enumerate([(-1.95,.938,49.847,2.016,1.684,1.61),(-2.751,-5.236,48.609,1.77,1.524,1.49),(-.902,-2.664,48.347,.962,2.191,1.479),(-4.219,-7.536,47.462,1.076,3.308,1.271)]):
        _slab(g,(x,y,z),(w,h,d),.143,.231,'859597',3191+i)
    _stream(g,(-1.676,2.98,48.527),(-2.66,-4.27,46.447),1.133,15,217)
    _stream(g,(-2.57,-3.381,46.926),(-4.11,-19.778,43.471),1.314,15,8938)
    _stream(g,(-2.373,2.829,48.421),(-3.496,-3.746,46.473),.386,6,2153)

def _crags(C,M):
    """把主脊和高瀑的折面接到近山。大块承重，较薄的岩层压碎外轮廓。"""
    for bank in (0,1):
        if bank==0:
            g=C.group('峰壁·松涧断口')
            veins=[(-5.194,-5.281,49.817,2.61,6.067,2.668),(-.167,-.486,49.374,1.542,4.973,1.734),
                   (1.131,5.116,50.372,2.371,5.91,2.637),(3.227,6.038,49.327,2.474,6.926,2.817),
                   (5.32,6.894,47.833,2.23,6.722,2.371),(6.002,2.117,48.026,3.291,6.148,3.331),
                   (2.61,-6.743,48.456,4.136,7.464,2.637)]
        else:
            g=C.group('峰壁·听泉岸')
            veins=[(-10.674,1.607,101.712,4.122,7.123,2.454),(-8.107,9.21,99.246,2.14,5.334,2.413),
                   (-5.68,13.747,99.875,2.574,4.116,2.134),(-2.38,16.878,103.69,3.393,5.398,2.969),
                   (3.512,20.311,103.925,3.367,4.863,3.468),(9.029,12.617,98.816,2.671,6.37,3.073),
                   (9.239,19.137,102.717,3.188,6.418,3.319)]
        rand=random.Random(11134+bank);r=rand.uniform
        for j,(x,y,z,w,h,d) in enumerate(veins):
            a=r(-.13,.24)
            k=r(.226,.531)
            _slab(g,(x,y,z),(w,h,d),a,k,'77858c',711+93*j)
            for i in range(9):
                side=r(-.911,.83)
                yy=r(-.846,.841)
                size=r(.482,1.076)
                q=(x+side*w,y+side*w*k+yy*h,z-d*r(.433,.952))
                _slab(g,q,(w*size,h*r(.088,.252),d*r(.341,.571)),a+r(-.146,.136),k+r(-.132,.11),'8b9297',3673*j+71*i)
            M.scan(g,(x,y-.1*h,z-.81*d),(w*.922,h*.891,d*.62),'Scarp1' if j in (1,3) else 'Layer2',pi+a,'a1abaa',-k)
    # 近涧的槽口被水蚀穿。按高度收拢两壁，在主瀑与前涧之间露出一道纵向缺口。
    for g in C.allparts:
        if g.name not in ('峰壁·松涧','峰壁·松涧断口'):continue
        pts=np.asarray(g.verts,'f4')
        x,y,z=pts.T
        chute=-1.74+.128*(y-2.98)
        dist=abs(x-chute)
        n=(1-band(dist,.633,1.661))*(1-band(y,3.15,5.86))
        z+=np.maximum(0.,48.861+(y-2.98)*.209-z)*n
        x+=band(y,1.81,6.6)*band(x,-3.,-.378)*(1.-band(x,.72,5.61))*1.516
        # 在西眺禾川的弯道前保留一处鞍部。沟心先落，后侧只留一线可挂松的低脊。
        rise=np.maximum(0.,y-3.019)
        k=.091+.223*band(z,47.635,54.416)
        shoulder=1.261*(1.-np.exp(-.78*rise))+rise*k
        folds=.479*np.sin(z*1.383-.471*x)+.381*np.cos(.857*x+.239*z)+.217*np.sin(2.136*z+.819*x)
        y+=shoulder-rise+folds*band(rise,.43,4.194)
        normals=np.asarray(g.norm,'f4')
        normals[:,1]/=(.984*np.exp(-.78*rise)+k)
        normals/=np.maximum(.001,np.linalg.norm(normals,axis=1,keepdims=True))
        g.norm=normals.tolist()
        g.verts=pts.tolist()
    # 正面的折岩经水流切出一道道窄台阶。避免数米长的光整薄板从土里斜插出来。
    for g in C.allparts:
        if g.name not in ('峰壁·松涧断口','峰壁·听泉岸','瀑·冲蚀台'):continue
        pts=np.asarray(g.verts,'f4')
        x,y,z=pts.T
        plate=np.zeros(len(pts),bool)
        plate[g.tri['Crag']]=True
        joint=grain(x*1.163+z*.38,y*1.014-x*.47,3311)
        line=grain(x*.921+z*.911,(y-.432*x)*4.23+.683*joint,1917)
        rock=grain(x*2.416+y*.707,z*2.28+y*3.64,7611)
        k=plate*(.46 if g.name=='瀑·冲蚀台' else 1.)
        z+=k*(.284*joint+.127*line+.087*rock)
        y+=k*(.168*joint+.051*line+.065*rock)
        x+=k*(.121*joint-.074*line+.058*rock)
        c=np.asarray(g.col,'f4')
        c[:,:3]*=(1.+k*(-.076+.117*joint+.079*rock+.128*line))[:,None]
        g.col=c.tolist()
        g.verts=pts.tolist()

def _surface(g,count,seed,rule,materials=None):
    """对实际三角面按面积与坡度抽样。重心坐标使每根枝条恰好接在凹凸表面上。"""
    vert=np.asarray(g.verts,'f4')
    ids=[np.asarray(f,'i4').reshape(-1,3) for k,f in g.tri.items() if len(f) and (materials is None or k in materials)]
    if not ids:return []
    tri=vert[np.concatenate(ids,axis=0)]
    a=tri[:,0];u=tri[:,1]-a;v=tri[:,2]-a
    normal=np.cross(u,v)
    area=np.linalg.norm(normal,axis=1)
    normal/=np.maximum(area[:,None],1.e-7)
    p=tri.mean(axis=1)
    w=area*rule(*p.T,*normal.T)
    weight=np.cumsum(w,dtype='f8')
    if weight[-1]<=1.e-5:return []
    rng=np.random.default_rng(seed)
    ix=np.searchsorted(weight,rng.uniform(0,weight[-1],count))
    alpha,beta=rng.random((2,count,1))
    alpha=np.sqrt(alpha)
    points=a[ix]+u[ix]*(1-beta)*alpha+v[ix]*beta*alpha
    return list(zip(points.tolist(),normal[ix].tolist()))

def _copse(g,M,rng,p,scale,level,normal=Y):
    """各枝从同一处泥缝伸出，内侧的暗枝低伏，边缘枝尖抬起。根端收拢以免露出矩形轮廓。"""
    r=rng.uniform
    h=r(.743,1.419)*scale
    w=r(.482,.969)*scale
    d=r(.571,.99)*scale
    a=r(0,tau)
    tone=rng.choice(['647558','70805e','61694e','536347','83935b','405944','647452','748464','7e7e48'])
    lean=add((r(-.274,.231)*w,0,r(-.311,.27)*d),m(normal,.188*scale))
    for j in range((3,5,7)[level]):
        an=a+2.399*j
        span=r(.472,1.039)*w
        root=add(p,m(normal,-.037*scale))
        direct=add(lean,rot((0,h*r(.53,1.126),d*r(.426,1.139)),an))
        side=rot((span,r(-.274,.287)*span,0),an)
        # 高低错开的弯枝共用三角带，根端不漂离挂壁处。
        curved=(j<(0,2,5)[level])
        steps=2 if curved else 1
        first=len(g.verts)
        light=r(.821,1.436)
        for step in range(steps+1):
            t=step/steps
            center=add(root,m(direct,t))
            if step==1 and curved:
                center=add(center,add(m(Y,.136*h),m(side,.178)))
            normal0=unit(add(m(Y,.852),unit(cross(side,direct))))
            radius=(.227 if step==0 else .984 if step==1 and curved else .741 if curved else 1.)
            for sign in (-1,1):
                q=add(center,m(side,radius*sign))
                g.point(q,(.5+.49*sign,t),tint(tone,light*(.538+.611*t)),normal0)
        g.connect('Spray',first,1,steps)

def _fir(g,M,rng,p,h):
    """幼松一般在向阳侧支出下垂的老枝，细碎针簇沿着小枝末端展开。"""
    r=rng.uniform
    a=r(-.591,.557)
    o=rot((h*r(-.273,.243),0,-h*r(.09,.377)),a)
    lean=add(o,m(Y,h))
    trunk=[add(p,m(Y,-.069*h)),add(lerp(p,add(p,lean),.19),m(o,.271)),add(p,m(lean,.476)),
           add(add(p,m(lean,.724)),m(o,-.29)),add(p,lean)]
    g.tube('Pine',trunk,[h*t for t in (.049,.031,.021,.013,.005)],'726047',5,uvsize=1.21)
    tone=rng.choice(['93a461','65744a','808d54','748552','717953'])
    for i in range(7):
        t=a+i*2.42
        v=r(.202,.383)*h*(1.-.5*i/7.)
        foot=trunk[1+i//2]
        q=add(foot,rot((0,r(.063,.19)*h,v),t))
        if i==6:q=foot
        else:
            joint=add(lerp(foot,q,.563),rot((.161*v,-.053*h,0),t))
            g.tube('Pine',[foot,joint,q],[h*.013,h*.008,.003],'594d3d',3,uvsize=1.33)
        for j in range(5):
            b=t+j*2.399
            w=h*r(.063,.176)
            root=add(q,rot((0,-.183*w,.126*w),b))
            M.blade(g,'Spray',root,rot((0,w*r(.63,1.161),w*r(.78,1.56)),b),rot((w*1.19,0,0),b),(0,0,1,1),tint(tone,r(.919,1.517)),up=.84)

def _woods(C,M):
    # 每片林子的种子只属于该山头。透过树间空隙仍能看见水脉和岩层。
    patches=[
        ('层山·叠翠2',435,2.32,0,0),('层山·叠翠3',1124,2.048,0,1),
        ('峰岭·回溪',917,1.918,0,2),('峰岭·禾川上游',1563,1.297,1,5),
        ('峰壁·上峡',901,1.72,1,6),('峰岭·下峡',496,1.232,1,5),
        ('峰壁·落水崖',476,1.21,1,7),('峰壁·听泉岸',389,.961,2,9),
        ('峰壁·松涧',262,1.071,1,7),('峰壁·松涧断口',418,.887,2,11),
        ('峰岭·西岚',701,1.491,0,3),('峰壁·阴江',808,1.476,1,7),
        ('峰壁·断松台',711,.966,2,15)]
    for k,(name,count,scale,level,trees) in enumerate(patches):
        seed=59176+131*k
        ground=next(g for g in C.allparts if g.name==name)
        g=C.group(name+'林')
        def weight(x,y,z,nx,ny,nz):
            shade=grain(x*.113+z*.134,y*.219,seed)
            f=np.clip(.21+.739*ny+.414*shade,.0,1)**2*band(ny,.038,.461)
            # 背坡和洞穴占地不投放，面向谷心留有旱松。
            f*=1-band(nz if k!=12 else -nx,.12,.58)
            if k<3:
                f*=band(y,-19,4 if k<2 else -4)*(1-band(x,0,14))
                f*=band(x,-303 if k<2 else -122,-173 if k<2 else -78)
            if k==3:
                f*=band(y,-20.13,-18.69)*band(z,52,66)*(1-band(z,143,163))
                f*=1-band(abs(x-_bend(z)),22.,36.)
            if 4<=k<=9:
                f*=band(y,-14,-3)*(1-band(x,9.,22.))
                f*=(1-band(z,106,111)*band(x,3.,8.))
                f*=1.-band(x,-9,-6)*(1.-band(x,4.5,7.))*band(z,80,88)*(1-band(z,96,99))*(1.-band(y,16,22))
                f*=1.-band(x,-5.7,-3.7)*(1-band(x,-.4,.51))*band(z,39,43)*(1-band(z,49,52))*(1.-band(y,1.2,3.8))
            if k in (10,11):f*=band(y,-4,11 if k==10 else 6)
            if k==12:f*=band(y,-16,-2)*(.31+.69*band(y,-1,6.31))
            return f
        samples=_surface(ground,count+trees,seed,weight)
        rng=random.Random(seed);r=rng.uniform
        for j,(q,n) in enumerate(samples):
            size0=scale*(.463+.874*rng.random()**.73)*(.719+.291*clamp(n[1]))
            p=sub(q,m(n,size0*.086))
            if j<trees and q[1]>-7:
                _fir(g,M,rng,p,r(1.64,4.18)*sqrt(scale)*(.702 if k in (8,9) else 1.))
            else:_copse(g,M,rng,p,size0,level,n)
        if name=='层山·叠翠3':
            def crest(x,y,z,nx,ny,nz):
                return band(y,36,51)*band(ny,.18,.68)*band(x,-258,-234)*(1.-band(x,-158,-138))*(1.-band(z,181,198))
            for p,n in _surface(ground,141,72109,crest):
                _copse(g,M,rng,sub(p,m(n,.113)),r(.784,1.784),0,n)

def _leaf(g,p,d,side,col,variety,bend):
    """近景阔叶的中肋高于两缘。叶片按原纹理的轮廓缩进，卷曲后仍能看见叶柄。"""
    u0,um,u1,v0,v1,span=[
        (.09,.082,.088,.603,.979,.079),(.273,.251,.274,.604,.976,.091),
        (.412,.424,.398,.635,.963,.066),(.596,.579,.573,.636,.956,.076),
        (.751,.752,.709,.586,.977,.067)][variety]
    base=len(g.verts)
    for j in range(6):
        t=j*.2
        k=sin(t*pi)**.643
        center=add(p,add(m(d,t),m(Y,bend*sin(t*pi))))
        central=(1-t)*u0+t*u1+k*(um-(u0+u1)*.5)
        for i in (-1,0,1):
            shift=m(side,i*(.069+.948*k))
            q=add(add(center,shift),m(Y,-.238*size(side)*abs(i)*k))
            uv=(central+i*span*(.213+.839*k),v0+t*(v1-v0))
            g.point(q,uv,tint(col,(.673+.371*t)*(1.068 if i==0 else .917)))
    g.connect('Leaf',base,2,5)

def _twig(g,rng,a,b,length,count):
    r=rng.uniform
    mid=add(lerp(a,b,.583),(.026,.047,.018))
    vec=unit(sub(b,a))
    lateral=unit(cross(Y,vec))
    g.tube('Bark',[a,mid,b],[.011,.006,.0025],'947347',5,uvsize=.49)
    for i in range(count):
        t=(i+r(.345,.843))/count
        leaf=lerp(a,mid,t/.583) if t<=.583 else lerp(mid,b,(t-.583)/.417)
        long=length*r(.734,1.22)
        side=1 if i%2 else -1
        forward=add(m(vec,r(.437,1.116)),m(lateral,r(.491,1.263)*side))
        forward=unit(add(forward,m(Y,r(-1.561,-.028))))
        stem=add(leaf,m(forward,long*.153))
        wide=unit(add(unit(cross(forward,Y)),m(Y,r(-.541,.493))))
        g.tube('Pine',[leaf,stem],[.0021,.0015],'9a8453',3)
        tone=rng.choice(['d5cb94','b9c58d','ced6aa','ada669','988365','c0be89'])
        _leaf(g,stem,m(forward,long),m(wide,long*r(.139,.226)),tone,rng.randrange(5),long*r(.12,.294))

def _overhang(C):
    """栈桥上沿的一枝野桂从裂隙伸向沟心。最长的枝条在走道上方保持两米以上净空。"""
    rng=random.Random(98463)
    g=C.group('临渊·垂叶')
    raw=[(12.372,10.143,68.914),(11.961,10.287,68.854),(11.683,10.667,68.461),
         (11.056,10.696,68.347),(10.728,10.851,68.056),(10.183,10.772,67.682),
         (9.869,10.688,67.639),(9.217,10.667,67.551),(8.919,10.538,67.754),(8.614,10.594,67.689)]
    pts=crv(raw,6)
    g.tube('Pine',pts,[.071*(1-j/(len(pts)-1))**1.377+.0058 for j in range(len(pts))],'917450',10,uvsize=.769)
    stem=np.array(g.verts).reshape(len(pts),-1,3)
    x,y,z=stem.transpose(2,0,1)
    scale=grain(x*24.1-z*14.6,y*14.17+z*16.9,5749)
    knots=grain(x*6.29+z*3.88,y*5.86-z*2.94,5713)
    stem+=(stem-np.asarray(pts)[:,None,:])*(.257*scale+.181*knots)[...,None]
    g.verts=stem.reshape(-1,3).tolist()
    g.col=[(*tint('917450',float(k)),255) for k in (.973+.413*knots+.291*scale).ravel()]
    for a,b,k,n in [(raw[8],(8.397,10.701,67.846),.237,9),
                    (raw[9],(8.232,10.486,67.742),.196,6),
                    (raw[7],(9.066,10.531,67.297),.227,7),
                    (raw[7],(8.931,10.648,67.959),.144,7),
                    (raw[6],(9.678,10.749,67.809),.189,5),
                    (raw[6],(9.313,10.626,67.638),.201,9),
                    (raw[5],(10.091,10.614,67.459),.214,6),
                    (raw[4],(10.412,10.385,67.734),.272,8),
                    (raw[3],(10.867,10.322,67.654),.248,7),
                    (raw[2],(11.362,10.447,68.313),.24,6),
                    (raw[1],(11.69,10.05,68.795),.196,6)]:
        _twig(g,rng,a,b,k,n)
    for path in [[raw[3],(10.937,10.517,68.113),(10.968,10.241,67.642),(10.816,10.106,67.636)],
            [raw[2],(11.452,10.501,68.361),(11.278,9.97,68.134),(11.106,9.718,67.972)],
            [(12.118,8.632,67.937),(11.961,8.63,67.668),(11.711,8.448,67.573),(11.427,8.38,67.749)],
            [(11.721,9.191,68.111),(11.549,9.144,67.864),(11.46,9.141,67.693),(11.365,9.047,67.535)]]:
        g.tube('Pine',crv(path,3),[.021-.00171*i for i in range(10)],'705037',6,uvsize=.464)
        _twig(g,rng,path[1],add(path[1],(-.189,-.207,-.211)),.173,7)
        _twig(g,rng,path[-2],path[-1],.183,9)
    g=C.group('石门·石楠')
    for path in [[(3.832,1.691,3.596),(3.484,1.638,3.276),(3.348,1.703,3.024),(3.184,1.459,2.919)],
                 [(3.01,1.312,1.491),(2.839,1.375,1.417),(2.468,1.289,1.316),(2.127,1.019,1.407)],
                 [(2.66,.644,1.518),(2.531,.704,1.255),(2.217,.701,1.09),(2.043,.558,1.118)],
                 [(4.842,3.553,5.652),(4.625,3.427,5.372),(4.33,3.442,5.367),(4.224,3.263,5.13)]]:
        g.tube('Pine',crv(path,3),[.029-.00247*i for i in range(10)],'7a5344',7,uvsize=.648)
        for i in range(1,4):
            a=path[i]
            q=add(a,(-rng.uniform(.152,.337),rng.uniform(-.273,.158),rng.uniform(-.381,.242)))
            _twig(g,rng,a,q,.247,8)

def _split_lips(g,step,limit):
    """按真实边长局部细分，旧纹理沿边插值。每条共享边只切一次，邻面共用相同的切点。"""
    p=np.asarray(g.verts,'f4')
    triangles=np.concatenate([np.asarray(f,'i4').reshape(-1,3) for f in g.tri.values()])
    edges=triangles[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
    a,b=p[edges[:,0]],p[edges[:,1]]
    x,y,z=((a+b)*.5).T
    length=np.linalg.norm(a-b,axis=1)
    active=(length>step)&(x>11.13)&(x<13.11)&(y>6.95)&(y<10.67)&(z>65.16)&(z<69.27)
    if not np.any(active):return 0
    keys=np.sort(edges[active],axis=1)
    order=np.lexsort((keys[:,1],keys[:,0]))
    pairs=keys[order]
    pairs=pairs[np.r_[True,np.any(pairs[1:]!=pairs[:-1],axis=1)]]
    if len(pairs)>limit:
        lengths=np.linalg.norm(p[pairs[:,0]]-p[pairs[:,1]],axis=1)
        pairs=pairs[np.argsort(-lengths,kind='stable')[:limit]]
    first=len(g.verts)
    for values in (g.verts,g.norm,g.col,g.uv):
        data=np.asarray(values,'f4')
        values.extend(((data[pairs[:,0]]+data[pairs[:,1]])*.5).tolist())
    cuts={}
    for i,(a,b) in enumerate(pairs.tolist()):
        cuts[a,b]=cuts[b,a]=first+i
    for key,faces in g.tri.items():
        out=[]
        for a,b,c in np.asarray(faces,'i4').reshape(-1,3).tolist():
            x=cuts.get((a,b));y=cuts.get((b,c));z=cuts.get((c,a))
            if x and y and z:
                out.extend((a,x,z,x,b,y,z,y,c,x,y,z))
            elif not (x or y or z):
                out.extend((a,b,c))
            else:
                while x is None or z is not None:
                    a,b,c=b,c,a
                    x,y,z=y,z,x
                if y:out.extend((x,b,y,a,x,y,a,y,c))
                else:out.extend((a,x,c,x,b,c))
        g.tri[key]=out
    return len(pairs)

def _rind(wall):
    """找出扫描面真正外露的边，朝山体内折两次。先按坐标合并纹理接缝，保留岩层断口。"""
    p=np.asarray(wall.verts,'f4')
    _,mapping=np.unique(p,axis=0,return_inverse=True)
    faces=np.concatenate([np.asarray(f,'i4').reshape(-1,3) for f in wall.tri.values()])
    raw=faces[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
    _,ix,counts=np.unique(np.sort(mapping[raw],axis=1),axis=0,return_index=True,return_counts=True)
    edges=raw[ix[counts==1]]
    x,y,z=(p[edges].mean(axis=1)).T
    keep=(x>11.5)&(x<13.075)&(y>7.247)&(y<10.169)&(z>65.16)&(z<68.8)
    edges=edges[keep]
    if not len(edges):return
    ids,index=np.unique(edges.ravel(),return_inverse=True)
    x,y,z=p[ids].T
    a=grain(x*3.17-z*2.71,y*4.37+1.49*z,7287)
    b=grain(z*8.719+y*.772,x*11.93+2.281*y,8161)
    c=grain(x*21.39-z*13.21,y*27.8,8714)
    depth=.153+.064*a+.043*b+.021*c
    tone=np.asarray(wall.col,'f4')[ids]
    start=len(wall.verts)
    for j,t in enumerate((.224,1.)):
        ox=depth*(.79*t+.127*b)
        oy=depth*(-.38*t-.089+.128*c)
        oz=depth*(.516*t+.152*a)
        wall.verts.extend(np.stack([x+ox,y+oy,z+oz],axis=1).tolist())
        wall.norm.extend([O]*len(ids))
        wall.uv.extend(np.stack([.719*z-.312*x+.817*oz,.843*y+.744*oy],axis=1).tolist())
        col=tone.copy()
        col[:,:3]*=(.912-.167*j+.161*b+.138*c)[:,None]*[1.03,.941,.823]
        wall.col.extend(col.tolist())
    for (a,b),(i,j) in zip(edges.tolist(),index.reshape(-1,2).tolist()):
        m,n=start+i,start+j
        u,v=m+len(ids),n+len(ids)
        wall.tri['Crag'].extend((b,a,m,m,n,b,n,m,u,u,v,n))

def _chisel(wall,M):
    """近瀑崖层的风化节理。主断面的厚度递减，旧剥离面之间露出带锈色的较薄夹层。"""
    for x,y,z,w,h,d,az,tilt,source,tone in [
        (12.648,8.907,67.189,.813,.381,.419,-2.232,-.437,'Layer2','a39983'),
        (12.191,8.861,67.748,.953,.484,.468,-2.176,-.393,'Shelf2','928974'),
        (12.968,9.434,67.238,1.167,.325,.402,-2.091,-.381,'Layer2','a5a397'),
        (12.782,7.944,66.231,.973,.467,.473,-2.043,-.473,'Shelf2','ad8465'),
        (12.437,7.548,66.277,.923,.417,.398,-2.264,-.336,'Layer2','9e927b'),
        (11.934,7.511,67.189,1.251,.527,.394,-2.194,-.288,'Shelf2','878775')]:
        M.scan(wall,(x,y,z),(w,h,d),source,az,tone,tilt)
    capacity=11200
    for step in (.153,.103,.079,.065):
        capacity-=_split_lips(wall,step,capacity)
        if capacity<16:break
    p=np.asarray(wall.verts,'f4')
    x,y,z=p.T
    axial=y-.548*x+.239*z
    a=grain(x*1.479-z*.79,axial*2.11,4127)
    b=grain(x*2.87-z*2.34,axial*5.96+.739*a,6843)
    c=grain(x*7.28+z*1.73,axial*13.164+b*.541,7733)
    d=grain(x*13.41-z*5.61,axial*27.39+a*1.177,8213)
    seams=np.tanh((b+.481*c)*3.1)
    softness=band(z,64.8,65.76)*(1.-band(z,69.44,70.44))
    wear=softness*(.073*a+.037*seams+.029*c+.017*d)
    # 按空间位置位移，断面两侧即使纹理坐标不同也保持连续。
    x+=.54*wear
    y+=softness*(.037*a+.029*b+.013*c+.009*d)
    z+=wear
    wall.verts=p.tolist()
    col=np.asarray(wall.col,'f4')
    oxide=band(a+.469*c+.319*d,.034,.891)*softness
    lichen=band(b+.376*c-.243*a,.23,.937)*softness
    rust=band(y-.446*x+.341*z+.148*a,24.41,24.81)*(1.-band(y-.446*x+.341*z+.122*d,25.09,25.39))
    oxide=np.maximum(oxide,softness*rust*band(.761*a+.348*c+.419*d,-.57,.77))
    col[:,:3]*=(1.+oxide[:,None]*[.49,-.221,-.341]+lichen[:,None]*[-.163,.048,-.371])
    col[:,:3]*=np.clip(.951+.176*d+.103*seams+.113*c,.567,1.144)[:,None]
    wall.col=col.tolist()
    # 只在细分过的区域重算法线，保留远处扫描面的法线细节。
    norm=np.asarray(wall.norm,'f4')
    norm[softness>.32]=0.
    wall.norm=norm.tolist()
    _rind(wall)

def _damp(C,M):
    """岩层横向断口更冷更暗，草本集中在能积水的上缘。每根小草都在扫描表面的三角形上落根。"""
    for bridge in (False,True):
        wall=next(g for g in C.allparts if g.name==('临渊·苔痕' if bridge else '石门·斜脉'))
        if bridge:_chisel(wall,M)
        pts=np.asarray(wall.verts,'f4')
        x,y,z=pts.T
        strata=.637*z+y+.26*x
        a=grain(x*2.01+.63*z,strata*4.16,3113)
        b=grain(x*5.37-z*2.14,strata*11.03+1.28*a,7141)
        c=grain(.76*y+z*.932+.353*x,y*1.163,4534)
        col=np.asarray(wall.col,'f4')
        shade=np.clip(.743+.127*c+.13*a+.149*b,.361,1.06)
        col[:,:3]*=shade[:,None]
        wall.col=col.tolist()
        if not bridge:
            pts+=np.asarray(wall.norm,'f4')*(.044*a+.019*b+.021*c)[:,None]
        wall.verts=pts.tolist()
        def select(x,y,z,nx,ny,nz):
            if bridge:
                area=band(y,6.6,7.21)*(1-band(y,10.48,11.683))*band(z,64.9,66.)*(1.-band(z,70.37,71.86))
                area*=(1.-band(x,12.321,12.94))*band(x,10.32,10.84)
            else:
                area=band(y,-.227,.37)*(1.-band(y,4.91,5.762))*band(z,-.49,.296)*(1.-band(z,5.681,6.78))
                area*=(1.-band(x,2.51+.454*z,3.27+.453*z))*band(x,1.214,1.573)
            pocket=grain(z*.846+y*.327,x*1.11+1.46*y,8671)
            return area*band(-.496*nz-.619*nx+.538*ny,-.231,.691)*(.561+.421*pocket)**2
        rng=random.Random(38417+int(bridge));r=rng.uniform
        g=C.group('临渊·石隙' if bridge else '石门·湿壁')
        for j,(p,n) in enumerate(_surface(wall,633,714+int(bridge),select)):
            if j<84:
                length=.064+(.217 if bridge else .468)*rng.random()**1.69
                ang=(-2.144 if bridge else -1.186)+r(-.183,.223)
                _slab(g,sub(p,m(n,.166*length)),(length,r(.138,.331)*length,r(.223,.442)*length),
                      ang,r(-.532,-.331) if bridge else r(-.413,-.24),rng.choice(['707771','626869','777f76','706256']),2347+j)
            s=(.015+.106*rng.random()**2)*(.793 if bridge else 1.091)
            tone=rng.choice(['535833','605e37','61613b','726c44','807243'])
            # 根点在真实的三角面上，叶尖向上拱起。泥缝处的短绒不能像卵石那样在暗处凸起。
            if n[1]>-.063:
                root=sub(p,m(n,.047*s))
                for i in range(2):
                    a=r(0,tau)
                    leaf=add(m(n,.399*s),rot((0,s*r(.49,.747),s*r(.69,1.131)),a))
                    M.blade(g,'Spray',root,leaf,rot((s*.683,.058*s,0),a),(0,0,1,1),tint(tone,r(.977,1.387)),s*.108,.749)
            if n[1]<-.193 or j%3==2:continue
            if j<111:
                if j%2==0:_fern_bank(g,M,p,r(.186,.531),-2.113,'bbb883',8581+j)
                else:M.fern(g,p,r(.167,.458),rng.choice([0,0,1]),6)
            elif j%6==0:
                length=r(.096,.287);a=r(0,tau)
                for i in range(5):
                    t=a+i*2.399
                    M.blade(g,'Grass',p,rot((0,length*r(.61,1.037),length*r(.131,.498)),t),
                            rot((.317*length,0,0),t),(.036,.009,.153,.092),tint('afa565',r(.775,1.041)),up=.826)
            else:
                for i in range(3):
                    a=r(0,tau)
                    direction=rot((0,s*r(.427,1.594),s*r(.217,1.37)),a)
                    side=rot((.111*s,0,0),a)
                    g.face('Cloth',[sub(p,side),add(p,side),add(p,direction)],tint(tone,r(.963,1.49)),[(0,0),(1,0),(.5,1)],unit(add(n,Y)))
        if bridge:
            # 朝上的窄缝截留软草和湿叶。根部嵌进原断面，不挂在碎片的阴面。
            def nook(x,y,z,nx,ny,nz):
                pocket=grain(x*1.58-z*.83,y*3.08+z*.71,5147)
                return band(ny,.31,.73)*band(.13+pocket,-.141,.516)*band(y,7.56,8.13)*(1.-band(y,9.37,9.81))*band(x,11.54,11.94)*(1.-band(x,12.77,12.99))*band(z,65.57,65.86)*(1.-band(z,67.59,68.04))
            for j,(p,n) in enumerate(_surface(wall,59,2763,nook,{'Layer','Shelf'})):
                a=r(0,tau)
                if j%4==0:
                    k=r(.066,.157)
                    side=unit(cross(n,rot(X,a)))
                    direct=unit(cross(n,side))
                    _leaf(g,add(p,m(n,.0024)),m(direct,k),m(side,.206*k),rng.choice(['ba863c','a15a27','b18853']),rng.randrange(5),k*.057)
                    continue
                root=sub(p,m(n,.0017))
                for i in range(4):
                    t=a+2.39*i
                    k=r(.027,.117)
                    side=rot((k*.048,0,0),t)
                    bend=add(p,add(m(n,.277*k),rot((0,.383*k,.267*k),t)))
                    tip=add(p,add(m(n,.233*k),rot((0,k*r(.282,.671),.839*k),t)))
                    normal=unit(add(n,Y))
                    tone=tint('807e43',r(.736,1.172))
                    st=len(g.verts)
                    for q,v,width,light in [(root,0,1.,.693),(bend,.57,.724,1.)]:
                        for s in (-1,1):
                            g.point(add(q,m(side,s*width)),(.5+.5*s,v),tint(tone,light),normal)
                    g.point(tip,(.5,1),tint(tone,1.106),normal)
                    g.tri['Cloth'].extend((st,st+1,st+2,st+1,st+3,st+2,st+2,st+3,st+4))

def _root_rock(C,source,x,z):
    """只在两棵老松的岩座取样。以实际三角面为准，避免用树脚的名义标高。"""
    src=next(q for q in C.allparts if q.name==source)
    v=np.asarray(src.verts,dtype='f8')
    faces=np.concatenate([np.asarray(src.tri.get(k,()),'i4').reshape(-1,3) for k in ('Lichen','Crag')])
    a=v[faces]
    lo,hi=a.min(1),a.max(1)
    local=(lo[:,0]<x+2)&(hi[:,0]>x-2)&(lo[:,2]<z+2)&(hi[:,2]>z-2)
    p,b,c=a[local].transpose(1,0,2)
    b=b-p
    c=c-p
    det=b[:,0]*c[:,2]-b[:,2]*c[:,0]
    inv=np.divide(1.,det,out=np.zeros_like(det),where=abs(det)>1.e-9)
    def stone(u,w):
        dx,dz=u-p[:,0],w-p[:,2]
        r=(dx*c[:,2]-dz*c[:,0])*inv
        s=(dz*b[:,0]-dx*b[:,2])*inv
        ok=(inv!=0)&(r>=0)&(s>=0)&(r+s<=1)
        if not ok.any():return None
        return float(np.max(p[ok,1]+r[ok]*b[ok,1]+s[ok]*c[ok,1]))
    return stone

def _grip(C,M):
    """树皮沿原干分出板根，越过岩肩，再从裂隙入石。只增加外露层。"""
    state=M.rand.getstate()
    rng=random.Random(126257)
    r=rng.uniform
    def root(start,trail,seed):
        # 起始截面埋入原干或上一条粗根。沿石面行走的高度按根径给出，末梢反扣。
        knots=list(start)
        for x,z,rad,lift in trail:
            h=stone(x,z)
            if h is None:return
            knots.append((x,h+rad*lift,z,rad))
        path=crv(knots,3)
        shell=Geo('盘根截面')
        shell.tube('Pine',[p[:3] for p in path],[p[3] for p in path],sides=14)
        rings=np.asarray(shell.verts).reshape(-1,15,3)
        _pine_skin(g,rings,seed)

    def bank(sites):
        # 裂隙里密、岩脊上疏。碎砾、苔珠和蕨心分别投到所在的斜面上。
        for i,(x,z,scale) in enumerate(sites):
            y=stone(x,z)
            if y is None:continue
            for j in range(32):
                a=r(0,tau)
                d=r(.03,.78)*scale
                u,w=x+cos(a)*d,z+sin(a)*d*.61
                h=stone(u,w)
                if h is None or abs(h-y)>.188:continue
                k=scale*r(.072,.304)*(1-.53*d/scale)
                if j%5==0:
                    _pod(g,'Crag',(u,h-.084*k,w),(1.19*k,.72*k,.83*k),
                         rng.choice(['727674','777667','73685b','686659']),rng)
                else:
                    _pod(g,'Thicket',(u,h+.027*k,w),(1.32*k,.43*k,.87*k),
                         rng.choice(['66703d','73753f','616137','555d32','83854c']),rng)
            M.fern(g,(x,y-.012,z),scale*r(.69,1.19),0,6)
            if i%2==0:_fern_bank(g,M,(x,y-.009,z),scale*.76,-2.79,'8c945a',7521+i)

    try:
        M.rand.seed(125447)
        stone=_root_rock(C,'石门·迎客松',-4.68,-.24)
        g=C.group('石门·松根抱石')
        # 近路一面绕过石块前缘，一条短根落入侧缝，较粗的根沿石肩向右延伸。
        root([(-4.69,1.19,-.49,.164),(-4.47,.95,-.704,.181)],
             [(-4.27,-.804,.162,.68),(-4.07,-.862,.117,.56),
              (-3.79,-.79,.093,.48),(-3.63,-.873,.063,.28),
              (-3.56,-.982,.048,.06),(-3.51,-1.024,.026,-3.63)],453)
        root([(-4.16,.632,-.834,.066),(-3.996,.655,-.798,.061)],
             [(-3.79,-.671,.059,.39),(-3.59,-.627,.043,.66),
              (-3.486,-.481,.031,.28),(-3.408,-.327,.019,-2.74)],1648)
        # 朝前的这一条贴近直立断面，沿深度轴进入石缝。
        root([(-4.79,1.042,-.617,.143),(-4.683,.811,-.851,.126),
              (-4.594,.593,-.927,.115),(-4.419,.429,-.965,.086),
              (-4.32,.264,-.973,.063),(-4.189,.143,-.992,.046),
              (-4.081,.119,-.924,.028)],[],8773)
        root([(-4.787,1.058,-.254,.203),(-4.263,.864,-.338,.151)],
             [(-4.017,-.324,.122,.74),(-3.849,-.231,.088,.58),
              (-3.747,-.096,.083,.39),(-3.589,-.073,.047,.54),
              (-3.365,-.204,.021,-3.1)],9231)
        root([(-4.91,.964,-.47,.144),(-5.144,.738,-.603,.119)],
             [(-5.302,-.706,.119,.47),(-5.49,-.673,.082,.48),
              (-5.665,-.59,.051,.12),(-5.708,-.466,.031,-2.49)],6721)
        bank([(-4.374,-.847,.24),(-4.076,-.477,.214),(-3.65,-.862,.167),
              (-3.428,-.317,.217),(-3.852,.054,.288),(-5.217,-.759,.235),
              (-5.611,-.419,.284),(-4.077,-.938,.129)])

        stone=_root_rock(C,'听瀑·亭下松岩',-.703,76.49)
        g=C.group('崖冠·亭松盘根')
        # 树干从左侧斜出，根盘向相反方向抓住高处的岩缝。前侧有一道沿水沟下探的主根。
        root([(-1.052,7.461,76.676,.137),(-.868,7.258,76.514,.165)],
             [(-.721,76.36,.151,.57),(-.638,76.235,.118,.52),
              (-.505,76.149,.085,.63),(-.428,75.977,.065,.37),
              (-.485,75.788,.043,.21),(-.579,75.706,.024,-2.61)],12489)
        root([(-.668,7.071,76.295,.076)],
             [(-.727,76.147,.062,.39),(-.879,75.993,.051,.67),
              (-.922,75.823,.039,.27),(-.875,75.687,.022,-2.26)],6118)
        root([(-.949,7.313,76.672,.129),(-.728,7.202,76.629,.133)],
             [(-.511,76.55,.102,.64),(-.368,76.43,.086,.61),
              (-.245,76.461,.057,.38),(-.118,76.589,.041,.25),
              (.002,76.639,.021,-2.1)],4336)
        root([(-1.068,7.477,76.672,.121),(-1.041,7.224,76.483,.112)],
             [(-1.118,76.319,.108,.57),(-1.309,76.213,.081,.72),
              (-1.413,76.089,.061,.44),(-1.609,76.071,.037,-1.9)],14876)
        root([(-.905,7.294,76.683,.107)],
             [(-.962,76.806,.086,.61),(-1.189,76.902,.071,.58),
              (-1.253,77.077,.056,.22),(-1.482,77.161,.032,-2.1)],12734)
        bank([(-.957,76.289,.278),(-.341,76.279,.249),(-1.266,76.466,.217),
              (-1.517,76.009,.303),(-.678,75.911,.171),(-.261,76.74,.274),
              (-1.328,76.937,.216),(-1.016,75.771,.267)])
    finally:
        M.rand.setstate(state)

def _raincolor(C):
    # 叶尖保留湿润的青灰色。降低明黄饱和度，亮处仍能与岩石区分。
    for g in C.allparts:
        if not g.name.startswith(('层山·','峰壁·','峰岭·','谷外·','山径','石门·','临渊·','问水台·','岭·','崖冠·')):continue
        ids=[np.asarray(tri,'i4').ravel() for k,tri in g.tri.items() if k in ('Spray','Grass','Fern','Leaf','Cedar','Thicket') and len(tri)]
        if not ids:continue
        ix=np.unique(np.concatenate(ids))
        col=np.asarray(g.col,'f4').copy()
        c=col[ix,:3]
        grey=np.mean(c,axis=-1,keepdims=True)
        col[ix,:3]=(.771*c+.229*grey)*np.array([.749,.751,.964])
        g.col=np.clip(col,0.,255.).astype('u1').tolist()

def build(C,M,A,B):
    """在主场景几何完成、烘焙之前调用。保留人物、木构、桥面和行走曲线。"""
    state=M.rand.getstate()
    before=sum(len(g.verts) for g in C.allparts)
    try:
        M.rand.seed(712851)
        C.allparts[:]=[g for g in C.allparts if not g.name.startswith(('层山·谷外脊','峰岭·层林','峰岭·林坡','峰壁·折岩1','瀑·背岩','瀑·乱云','瀑·进水峡'))]
        for g in C.allparts:
            if g.name in ('石门·迎客松','层山·断崖','峰壁·折岩2','远埠·禾川河谷'):_retouch(g)
        _ranges(C)
        _basin(C)
        _west(C,M)
        _cataract(C,M)
        _gate(C,M,A)
        _bridge_wall(C,M,B)
        _crags(C,M)
        _road(C,M,A)
        _wall(C,M)
        _woods(C,M)
        _bark(C,M)
        _overhang(C)
        _damp(C,M)
        _leaves(C,A)
        _shoulders(C,M,A)
        _grip(C,M)
        _raincolor(C)
    finally:
        M.rand.setstate(state)
    print('山雨·顶点变化',sum(len(g.verts) for g in C.allparts)-before,flush=True)
