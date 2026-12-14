"""洞内的水成岩、暗河石岸、两道天窗与飞瀑。"""
from 坊 import *
from 层峦 import grain,band
from 听泉洞木作 import timber,bind

def fissure(stone):
    """在同一空间坐标采样两组相交的节理，洞顶合缝处不留下断开的法线。"""
    v=np.asarray(stone.verts)
    x,y,z=v.T
    u=x-.672*z+.193*y
    v0=y-.208*x+.176*z
    a=grain(u*.618,v0*.133,53)
    b=grain(u*1.29+a*.367,v0*.548,391)
    c=grain(u*.371,v0*2.328-.271*a,534)
    d=grain(u*3.27,v0*2.412+.418*a,216)
    fault=(1-abs(.691*b+.311*a))**5
    layer=(1-abs(c))**4
    deep=band(z,94,115)*(.51+.49*band(y,5,13))
    extent=.72+.51*deep
    v[:,0]+=extent*(.299*a+.194*b+.128*c+.097*d+.137*layer)
    v[:,1]+=extent*(.196*b+.121*c+.158*d-.183*layer)
    v[:,2]+=extent*(.174*a+.082*b+.123*c-.212*fault)
    tone=np.clip(.748+.133*a+.168*d+.09*b-.282*layer-.073*fault,.37,1.237)
    color0=np.asarray(stone.col,dtype='f4')
    color0[:,:3]*=tone[:,None]*[.91,.94,.97]
    stone.verts=v.tolist()
    stone.col=color0.tolist()

def hanging_rock(g,o,h,r,seed,n=8):
    """从裂隙沿渗流线生成非圆截面的钟乳石，根部共生、末梢分叉。"""
    base=len(g.verts)
    axes=[(-.129,1.05),(.169,.901),(.291,.697),(.566,.521),(.814,.317),(.964,.138),(1.,.044)]
    # 泉口滴蚀掉一部分末梢，留下钝的、不齐的断面。最小一圈用来闭合石芯。
    worn=o[0]>32 and o[2]>139
    if worn:
        h*=.736+.105*sin(seed*3.449)
        r*=1.118
        axes=[(-.129,1.05),(.169,.943),(.338,.784),(.596,.655),(.839,.443),(.962,.274),(1.,.061)]
    for j,(f,w) in enumerate(axes):
        offset=.11*sin(f*3.03+seed)
        for i in range(n+1):
            a=tau*i/n
            k=1+.17*sin(a*3+seed)+.126*cos(a*4+seed+f*.731)+.098*sin(a*2-6.17*f+seed)
            x=r*(w*k*cos(a)+f*offset)
            z=r*(w*k*.753*sin(a)+f*.127*cos(seed))
            y=-f*h+r*w*.177*cos(5*a+seed)
            col=tint('999482',.526+.298*f+.153*k+.064*cos(2*a+f*3+seed))
            if worn:
                y+=r*.099*f*sin(3*a+seed)
                col=tint(col,.664+.083*cos(seed+a*2))
            g.point(add(o,(x,y,z)),(i/n*r,f*h*.28),col)
    g.connect('Cavern',base,n,len(axes)-1)
    # 只封向下的末圈，保留七圈顶点供石隙继续风化。截面偶有凹角，
    # 取朝下面积最小值最大的扇心，避免从洞底看见反面或细长裂隙。
    j=base+(n+1)*(len(axes)-1)
    rim=list(range(j,j+n))*2
    def clearance(k):
        root=g.verts[rim[k]]
        rays=[sub(g.verts[i],root) for i in rim[k+1:k+n]]
        return min(-cross(a,b)[1] for a,b in zip(rays,rays[1:]))
    k=max(range(n),key=clearance)
    for i in range(k+1,k+n-1):
        g.tri['Cavern'].extend((rim[k],rim[i],rim[i+1]))

def vine(g,p,length,seed,leaves=True):
    path=[]
    for j in range(11):
        u=j*.1
        path.append(add(p,(.067*sin(u*5+seed)+u*.21*cos(seed),-length*u,.083*cos(u*8+seed)-u*.14)))
    g.tube('Bark',path,[.014*(1.37-.101*j) for j in range(11)],'5f582e',4)
    if not leaves:return
    for j,q in enumerate(path[1:-2]):
        a=j*2.399+seed
        l=.137+.053*sin(3*j+seed)
        d=rot((0,-l*.496,l),a)
        s=rot((l*.282,0,0),a)
        c=tint('859140',.691+.169*sin(a))
        m0=add(lerp(q,add(q,d),.461),(0,.061,0))
        g.face('Cloth',[q,add(m0,s),add(q,d),sub(m0,s)],c)

def _section(g,nu,nv,u,v,p,tone,flip=False,mat='Cavern'):
    start=len(g.verts)
    q=p.reshape(-1,3)
    g.verts.extend(q.tolist())
    g.norm.extend([O]*len(q))
    g.uv.extend(np.stack((u*.152,v*.183),axis=-1).reshape(-1,2).tolist())
    cols=tone[...,None]*np.array([135.,142.,144.])
    g.col.extend([(*c,255) for c in np.clip(cols.reshape(-1,3),0,255).astype('u1').tolist()])
    g.connect(mat,start,nu,nv,flip)

def retaining_rock(g,start,end,profile,lower,upper,nu,nv,seed,wall):
    """用走廊尺度的褶皱面承托悬楼和渗水石，避免单块岩样悬在水面。"""
    u,v=np.meshgrid(np.linspace(start,end,nu+1),np.linspace(lower,upper,nv+1))
    s=v+.244*u
    a=grain(u*.327,v*.139,seed)
    b=grain(u*.781+a*.31,v*.215+.28*a,seed+17)
    c=grain(u*.391,s*.86,seed+4)
    d=grain(u*1.791+.19*b,s*2.41+1.71*c,seed+28)
    joint=(1-np.abs(.631*a+.419*b))**4
    layer=(1-np.abs(c))**5
    p=np.interp(u,*np.array(profile).T)
    rock=.713*a+.413*b+.31*c+.109*d-.437*joint-.171*layer
    y=v+.254*a+.126*b+.27*c+.083*d+.127*joint
    tone=.673+.138*b+.074*a+.122*d-.126*layer-.271*joint
    if wall=='west':
        x=p+rock-.46*band(v,10,12)-1.16*band(v,11,14)-1.899*band(v,15,23)
        z=u+.318*b+.174*d
    elif wall=='east':
        x=p-rock+1.47*band(v,15,23)
        z=u+.136*c-.074*a+.122*d
    else:
        x=u+.22*a+.16*d
        z=p-rock+.697*band(v,10,19)
        # 后壁在泉眼处沿缺口降到岩台，给水流和天光留出空间。
        y-=band(u,36.6,40.62)*(1-band(u,43.62,46.7))*band(y,17,29)*9.74
    _section(g,nu,nv,u,v,np.stack([x,y,z],axis=-1),tone,wall!='east')

def architecture(C,M,water_y):
    g=C.group('听泉·洞西悬崖')
    retaining_rock(g,111.1,157.32,[(111.1,17.23),(116.11,19.3),(120.24,20.74),(124.72,20.351),
        (127.47,22.083),(129.9,21.167),(132.63,20.71),(135.48,20.64),(138.86,19.655),
        (143.41,19.831),(148.51,21.413),(151.833,23.642),(157.32,25.682)],3.54,26.88,116,61,725,'west')
    g=C.group('听泉·东壁')
    retaining_rock(g,108.36,154.38,[(108,39.5),(115,43.01),(119,45.04),(126,47.92),
        (131.29,46.147),(138.8,45.88),(144.51,46.41),(149,45.31),(154.38,42.11)],4.24,27.4,81,55,621,'east')
    g=C.group('听泉·钟后断崖')
    retaining_rock(g,14.91,50.27,[(14.91,145.89),(22.31,149.349),(27.51,152.92),
        (31.41,153.21),(35.68,151.48),(38.72,150.851),(42.82,149.72),
        (46.83,147.74),(50.27,143.04)],4.36,28.33,113,67,843,'back')
    # 岩脉依建筑墙脚和落水位置排布。扫描件各自按岩层走向斜切。
    g=C.group('听泉·断层与石阶')
    for p,s,key,turn,tilt in [
        ((19.82,9.04,119.62),(6.113,4.196,2.042),'Scarp2',1.554,-.128),
        ((21.25,11.95,126.61),(4.09,6.38,1.847),'wall1',1.276,-.473),
        ((20.86,9.032,130.61),(3.49,2.062,1.192),'Layer1',1.789,.061),
        ((20.48,8.129,135.246),(5.23,2.447,1.264),'Scarp1',1.49,-.172),
        ((19.932,9.912,140.428),(4.69,4.627,1.583),'wall1',1.568,-.179),
        ((19.511,10.371,147.342),(5.397,4.208,2.044),'Scarp2',2.123,-.227),
        ((20.73,13.67,147.577),(3.176,.972,1.846),'Shelf1',2.033,-.042),
        ((22.731,13.78,150.25),(4.616,6.19,2.283),'wall2',2.66,.207),
        ((29.221,14.11,153.58),(6.84,7.688,2.048),'wall1',3.083,.276),
        ((35.923,12.44,152.194),(5.756,7.156,2.213),'wall2',3.349,.034),
        ((37.402,17.8,150.13),(3.346,4.623,1.638),'Scarp2',3.341,.117),
        ((45.676,10.838,144.983),(6.14,5.11,1.73),'Scarp2',4.579,-.03),
        ((45.043,19.307,141.746),(7.918,6.776,1.911),'wall1',4.642,-.335),
        ((45.9,9.3,135.1),(6.724,3.769,2.362),'wall2',4.812,.176),
        ((45.281,14.012,126.82),(6.326,3.079,1.647),'Layer2',4.803,.569),
    ]:
        M.scan(g,p,s,key,turn,'a5aa9b',tilt)
    # 泉眼背后的石槽，跌落边缘擦亮，后方伸入看不到的暗渠。
    for x,h,z,w,d in [(41.794,13.044,149.849,3.624,1.583),(44.874,14.176,148.37,1.289,1.614),
                      (39.413,16.471,150.533,1.469,1.312),(46.529,11.04,145.381,1.933,1.013)]:
        M.scan(g,(x,h,z),(w,6.978,d),'Scarp2',3.674,'8b9494',.044)
    for p,s in [
        ((42.116,20.147,149.31),(2.661,.743,1.37)),((41.019,19.913,149.052),(1.236,.528,.938)),
        ((39.216,20.569,148.916),(1.621,1.036,1.559)),((43.923,20.072,146.675),(1.867,1.282,1.802)),
        ((43.117,14.55,147.977),(1.09,2.52,1.25)),((44.611,8.872,145.559),(2.236,2.451,1.653))]:
        M.clump(g,p,s,1)
    # 涌水从暗槽汇入斜切的石唇。出水断面与下方三簇水束共用同一条岩坎。
    def channel(u,v):
        x=(u-.5)*(1.826-.391*v)+.092
        h,d=_spillway(x)
        return add(FALL,rot((x,h+.126*v,d+2.69*v),.541))
    g.grid('Veil',18,8,channel,'789493',(1,1))
    g=C.group('听泉·岸根')
    for j in range(48):
        z=M.r(118,152)
        side=M.one([-1,1])
        if side>0:
            x=45.61-1.762*max(0,(z-140)/11)+M.r(-1.681,.61)
        else:
            x=(20.344 if z<141 else 22.71)+M.r(-.131,1.771)
        w=M.r(.454,1.362)
        M.clump(g,(x,water_y+.412-.584*w,z),(w,w*M.r(.823,1.743),w*1.327),1 if j%4==0 else 2)

def entrance(C,M,A):
    """排水沟与岩丘顺着石径两侧变化，朝门回望时能见到旧寨木墙。"""
    g=C.group('崖门·盐道两侧')
    for side in (-1,1):
        for j in range(9):
            z=95.7+j*2.943+M.r(-.36,.447)
            d=A.length(z)
            p=A.bank(d,side,M.r(1.821,2.416),M.r(.099,1.491))
            w=M.r(2.267,3.115)
            turn=A.aim(d)-side*pi*.5
            key=M.one(['Layer2','Scarp2','wall2'])
            M.scan(g,p,(w,M.r(1.873,3.869),M.r(1.372,2.009)),key,turn,tint('939994',M.r(.82,1.11)),M.r(-.177,.331))
            if z<112:
                M.block(g,A.bank(d,side,3.925,.962),(2.749,M.r(3.87,5.699),3.181),
                        A.aim(d),.166,'817e76','Cavern',9)
            for _ in range(4):
                dist=M.r(.291,1.72)
                q=A.bank(d+M.r(-1.245,1.277),side,dist,-M.r(.216,.831))
                h=M.r(.397,1.431)
                M.clump(g,q,(min(.196+dist,h),h,h*1.24),2)
        for j in range(34):
            d=A.length(M.r(94.63,120.09))
            p=A.bank(d,side,M.r(-.062,.292),M.r(-.181,-.043))
            a=M.r(.16,.512)
            M.clump(g,p,(a*.876,a*.803,a*1.312),2)
            for k in range(4):
                u=A.bank(d+M.r(-.31,.33),side,M.r(-.41,-.019),M.r(-.024,.012))
                M.shard(g,u,M.r(.014,.081))
    # 路宽按寻路中心线量取，内侧突石与门扇之间留出肩宽。
    pts=np.asarray(g.verts)
    curve=np.asarray(A.points)
    x,y,z=pts.T
    cx,cy,width=[np.interp(z,curve[:,2],curve[:,k]) for k in (0,1,3)]
    dx=np.abs(x-cx)
    margin=width+.174+.093*np.abs(np.sin(z*.647))
    pull=np.maximum(0,margin-dx)*band(y-cy,-1.31,-.536)
    pts[:,0]+=np.sign(x-cx)*pull
    # 第二道木架的左柱紧贴内壁。沿岩面凿出一处浅槽，让横过柱身的石棱退到柱背。
    wall=np.unique(g.tri.get('Scarp',[])).astype(np.intp)
    cuts=wall[(x[wall]>26.25)&(x[wall]<27.10)]
    dy,dz=y[cuts]-13.41,z[cuts]-106.91
    fade=1-(dy/.75)**2-(dz/.78)**2
    inside=fade>0
    cuts,dy,dz,fade=(v[inside] for v in (cuts,dy,dz,fade))
    ramp=np.minimum((x[cuts]-26.25)*1.83,1.)
    pts[cuts,0]-=.21*ramp*fade**2
    # 保存扫描细节。按这次位移的逆转置矩阵同步弯曲法线。
    if len(cuts):
        normal=np.asarray([g.norm[i] for i in cuts],dtype=float)
        normal[:,0]/=1-.21*1.83*fade**2*(ramp<1)
        slope=.84*ramp*fade*normal[:,0]
        normal[:,1]-=slope*dy/.75**2
        normal[:,2]-=slope*dz/.78**2
        normal/=np.maximum(1.e-10,np.linalg.norm(normal,axis=1,keepdims=True))
        for i,n in zip(cuts,normal):g.norm[i]=tuple(n)
    g.verts=pts.tolist()
    g=C.group('听泉·岩缝蕨草')
    for j in range(47):
        d=A.length(M.r(95.92,120.289))
        side=M.one([-1,1])
        p=A.bank(d,side,M.r(-.083,.016),-.073)
        M.fern(g,p,M.r(.179,.516),M.one([0,0,1]),M.one([3,4,5]))
    # 木门后缘留有夹板，门扇转开后仍看得到两侧老木板和洞顶的横撑。
    g=C.group('崖门·穿堂背板')
    for side in (-1,1):
        for i in range(9):
            x=28.914+side*(2.43+.337*i)
            g.box('Deck',(x,15.617,94.217),(.332,6.188,.218),M.one(['765038','865d3d','64412e']),uvsize=1.723)
        for h in (13.781,16.7,18.391):
            g.box('Beam',(28.914+side*3.566,h,94.38),(2.414,.199,.213),'744c2c')
    g.box('Deck',(28.914,19.232,94.213),(9.331,1.835,.233),'614632',uvsize=2.143)
    g.box('Oak',(28.914,18.117,94.392),(9.692,.29,.353),'7b563c')
    M.plate(g,(28.914,13.659,93.558),4.551,.441,t=.149,c='877d71',q=.046)
    # 三架撑木共担两道顺山枋。横梁有轻微沉降，斜撑与立柱分别收在梁底和楔座下。
    seats=[]
    for i,(z,h,cant) in enumerate(((100.89,4.677,.018),(107.81,4.624,-.026),(114.18,4.692,.019))):
        d=A.length(z)
        span=A.pos(d)[3]+.367
        def beam(x):return A.point(d,x,h+cant*x)
        a=beam(-span-.471);b=beam(span+.394)
        timber(g,a,b,.317,.349,('644832','634b39','594431')[i],cuts=7)
        seats.append({})
        for side in (-1,1):
            x=side*span
            center=beam(x)
            seats[i][side]=add(center,(0,.281,0))
            if i==2 and side>0:
                # 末架右枋垫高，给入洞抬眼看钟的视线让出梁下空隙。
                seats[i][side]=add(seats[i][side],(0,.095,0))
                timber(g,add(beam(x-.25),(0,.205,0)),add(beam(x+.191),(0,.205,0)),
                       .361,.138,'654b34',lean=.849)
            foot=A.bank(d,side,.876,-.779)
            crown=A.bank(d,side,.367,4.817)
            tip=lerp(foot,crown,(center[1]-.268-foot[1])/(crown[1]-foot[1]))
            timber(g,foot,tip,.317,.288,'664e3a',cuts=5)
            timber(g,add(beam(x-side*.421),(0,-.227,0)),add(beam(x+side*.29),(0,-.227,0)),
                   .396,.164,'715237',lean=.69)
            height=.743+.018*side-.005*i
            brace=lerp(foot,tip,height)
            timber(g,add(brace,rot((-side*.056,0,0),A.aim(d))),
                   add(beam((1.061+.081*i)*side),(0,-.174,0)),.177,.186,'684c34',cuts=4)
            # 旧铁箍扣紧柱头，双头穿销从斜撑的柱榫处露出。
            timber(g,lerp(foot,tip,.953),lerp(foot,tip,.974),.335,.315,'554637','Iron',.997,1)
            for p in (brace,lerp(foot,tip,.964)):
                g.tube('Iron',[add(p,(0,0,-.186)),add(p,(0,0,.177))],[.037,.032],'70583c',7,cap=True)
            bind(g,foot,tip,height+.046,.306,.28,3,.022,'917451',tail=i==0 and side<0)
            bind(g,a,b,(x-side*.556+span+.471)/size(sub(b,a)),.293,.322,3,.017,'927755',tail=i==1 and side>0)

    for i in range(2):
        for side in (-1,1):
            a,b=seats[i][side],seats[i+1][side]
            along=unit(sub(b,a))
            # 首尾出挑，中间的枋头落在同一道横梁上。
            timber(g,sub(a,m(along,.321 if i==0 else .018)),add(b,m(along,.023 if i==0 else .276)),
                   .243,.271,'5d4936',cuts=8)
            bind(g,a,b,.912 if i==0 else .069,.226,.247,3,.018,'887054')

    # 支在裂隙岩壳的实测岩肩上。远端右侧正对天井，留空透光。
    for i,side,rock in ((0,-1,(26.74,18.904,101.724)),(0,1,(33.272,18.658,100.524)),
                        (1,-1,(25.778,17.675,106.617)),(1,1,(32.568,17.83,109.155)),
                        (2,-1,(21.702,16.735,112.398))):
        p=add(seats[i][side],(0,.092,0))
        n=unit(sub(rock,p))
        timber(g,p,add(rock,m(n,.071)),.21,.199,'5e4431',cuts=4)
        pad=sub(rock,m(n,.088))
        v=unit(cross(n,Y))
        timber(g,sub(pad,m(v,.417)),add(pad,m(v,.346)),.258,.216,'574431',lean=.81)

    # 两三块一组的挡石短木，只在有石台可搭接处横铺。
    for i,side,t,rock in ((0,-1,.28,(25.748,17.786,102.623)),(0,-1,.367,(25.685,17.695,103.234)),
                          (0,1,.54,(33.722,17.324,105.224)),(0,1,.659,(33.553,17.105,106.252)),
                          (1,-1,.497,(23.9,15.998,109.312)),(1,-1,.565,(23.444,15.851,109.91))):
        p=add(lerp(seats[i][side],seats[i+1][side],t),(0,.181,0))
        n=unit(sub(rock,p))
        timber(g,sub(p,m(n,.35+.17*sin(53*t))),add(rock,m(n,.149)),
               .283+.055*cos(76*t),.137,'6a5138',lean=.826,cuts=4)
        g.tube('Iron',[p,add(p,(0,.091,0))],[.024,.02],'574837',6,cap=True)

def rim(C,M,roof):
    g=C.group('听泉·悬石')
    pts=np.asarray(roof.verts)
    x,y,z=pts.T
    anchors=pts[(z>95.1)&(z<151.76)&(y>18.36)&(y<31.45)&(x>14.4)&(x<47.2)]
    for i in range(79):
        p=tuple(anchors[M.rand.randrange(len(anchors))])
        h=M.r(.755,3.368)
        if p[2]<116:h=min(h,1.758)
        r=M.r(.186,.431)*h
        hanging_rock(g,p,h,r,i*.319,9)
        for j in range(3):
            a=M.r(0,tau)
            origin=add(p,(r*.574*cos(a),-h*M.r(.007,.192),r*.396*sin(a)))
            drop=h*M.r(.231,.779)
            radius=r*M.r(.219,.566)
            # 远处保留主石和两支小簇，省下的面数用于天窗近景。
            if j==2 and (p[2]<110 or p[1]>25 or p[0]>39):continue
            hanging_rock(g,origin,drop,radius,a,6)
    # 跨过盐道的一整道岩脊。两头深入岸壁，上缘回嵌到外部拱顶。
    # 这里直接给出连续的下缘，再从这条边线回折生成前后两侧。
    nu=126;nv=44
    x,t=np.meshgrid(np.linspace(13.4,46.915,nu+1),np.linspace(-2.47,2.47,nv+1))
    low=np.interp(x,[13.4,18.34,21.7,23.9,26.32,28.454,30.35,33.81,37.47,44.36,46.915],
                  [9.41,12.83,14.33,15.181,16.25,16.86,15.87,15.473,14.688,12.39,9.47])
    a=grain(x*.536,t*.947,127)
    b=grain(x*1.424+t*.5,t*1.792-a*.422,93)
    c=grain(x*.936+t*1.483,t*4.12+.634*b,351)
    trench=(1-abs(.693*b+.317*a))**6
    z=124.94+1.364*np.sin(t)*(1+.296*t*t)+1.022*np.sin(.294*x-.23)
    z+=.463*a+.274*b+.223*c+.247*trench
    y=low+(1-np.cos(t))*11.68+.387*a+.313*b+.214*c+.452*trench
    u=x+.381*a+.192*b+.084*c
    rock=np.stack([u,y,z],axis=-1)
    _section(g,nu,nv,x,t*8.3,rock,.724+.163*a+.133*c-.271*trench)
    for j in range(72):
        k=M.rand.randrange(9,nu-9)
        q=tuple(rock[nv//2+M.rand.randrange(-2,3),k])
        length=M.r(.264,1.047)
        r=M.r(.089,.249)
        hanging_rock(g,q,length,r,j*.23)
        if j%3==1:
            hanging_rock(g,(q[0]+r*.61,q[1],q[2]),length*.679,r*.513,j,6)
    # 一侧的母岩露出叠层，尾端深入整面山壁。
    for p,s,k,angle,tilt in [
        ((19.91,15.182,126.323),(3.73,3.251,2.037),'Scarp1',1.651,-.265),
        ((19.521,21.624,125.828),(5.416,4.63,2.466),'wall2',1.713,-.181),
        ((44.73,18.611,128.027),(6.52,4.38,2.012),'wall2',4.981,.126)]:
        M.scan(g,p,s,k,angle,'758082',tilt)
    g=C.group('听泉·水草和井口树')
    # 接近泉口的矮树从受光岩肩长出，主干伸展到侧壁上缘。
    for j,(x,y,z,s) in enumerate([(39.72,20.736,149.39,2.371),(43.431,20.92,147.68,2.019),
                                  (42.691,20.69,148.868,1.728),(37.796,20.181,147.771,2.268)]):
        p=(x,y,z)
        M.pine(g,p,s,.341*(-1 if j%2 else 1),M.r(-1.41,1.477),0)
        M.scrub(g,p,s*.787,1)
    for j in range(23):
        x=M.r(38.21,44.107)
        z=148.218-.413*(x-41.163)+M.r(-.619,.384)
        y=20.787+M.r(-.281,.461)
        if 40.17<x<42.09:continue
        vine(g,(x,y,z),M.r(.296,2.742),j*.627)
        M.fern(g,(x,y-.08,z),M.r(.48,.813),0,4)
    for j in range(19):
        y=M.r(13.418,16.681)
        x=M.r(19.884,21.89)
        z=M.r(123.174,128.13)
        vine(g,(x,y,z),M.r(.786,2.369),j*.682)

def footing(C,M,A):
    """钟台迎水面用错缝石块，台沿和索桥交接处补两层暗色托板。"""
    g=C.group('听泉·钟台石座')
    for corner,axis,depth,length in [((25.79,0,138.66),X,0,8.75),
                         ((34.51,0,138.66),Z,-pi*.5,9.671),((25.81,0,138.66),Z,-pi*.5,9.671)]:
        for j in range(8):
            y=7.478+j*.489
            u=0
            while u<length-.066:
                w=M.r(.804,1.58)
                w=min(length-u,w*.641 if j%2 and u==0 else w)
                if 0<length-u-w<.31:w=length-u
                p=add(add(corner,m(axis,u+w*.5)),(0,y+M.r(-.033,.036),0))
                if not (axis==X and 2.1<u<6.46 and j>5):
                    M.plate(g,p,w-.019,M.r(.479,.743),depth+M.r(-.032,.03),.527,
                            c=tint('82807a',M.r(.643,.992)),mat='Slate',q=.148)
                u+=w
    # 钟台的逐级磨损石面与桥端接合，托板略低于路面的缝隙。
    g.box('Deck',(30.051,11.151,138.665),(4.13,.137,1.21),'684832',.116,1.282)
    for sign in (-1,1):
        for j in range(16):
            z=M.r(138.21,147.88)
            x=30.16+sign*M.r(4.247,5.311)
            r=M.r(.553,1.422)
            M.clump(g,(x,M.r(6.946,8.718),z),(r*.897,r*M.r(.796,1.499),r*1.27),2 if j>8 else 1)
        for j in range(12):
            z=M.r(139.162,146.582)
            x=30.16+sign*M.r(4.319,4.559)
            s=M.r(.278,.696)
            M.fern(g,(x,10.917+M.r(-.16,.25),z),s,0,5)
            if j%2==0:vine(g,(x,11.159,z),M.r(.757,2.049),j)
        for j in range(7):
            p=(30.16+sign*M.r(2.3,4.026),M.r(9.317,11.101),138.28)
            M.fern(g,p,M.r(.241,.613),0,5)
            if j%2==0:vine(g,p,M.r(.415,1.406),j+.714)

FALL=(41.312,20.968,147.836)
def _spillway(x):
    """沿石唇从左到右，窄浅缺口、主槽、右侧渗口依次后退。"""
    return (.213*x-.046*cos(7*x)+.021*sin(14*x),
            .324+.227*x+.074*cos(5*x)-.055*sin(9*x))

def cataract(C,M,water_y):
    """水束越过岩坎，先收颈再扯开。潭面前五排保留原有落点和飞沫。"""
    g=C.group('听泉·石隙落水')
    r=M.r
    a=.541
    for j in range(27):
        seed=r(.3,21.4)
        center=r(-1.13,-.201) if j%3!=1 else r(.038,.853)
        width=r(.074,.327)
        if j<2:
            center=(-.613,.317)[j]
            width=(.878,.646)[j]
        drift=r(-.261,.269)
        reach=r(1.135,2.145)
        depth=r(-.271,.391)
        height=FALL[1]-water_y+r(.396,1.426)
        # 右侧缺口靠后，主槽向左切。沿落水时间放样，最上面半米也有连续的弧线。
        lane=0 if center<-.73 else 2 if center>.52 else 1
        root=(-.565,.089,.667)[lane]
        origin=root+.108*sin(3.73*seed)+.067*cos(1.72*seed)
        if j<2:origin=(-.159,.321)[j]
        speed=(.153,-.436,-.221)[lane]+.218*sin(seed)
        def stream(u,t):
            s=sqrt(t)
            w=width*(u-.5)
            # 保留在原水面散开的各条水线，防止灯影、涟漪与飞珠错开。
            spread=1-.36*sin(t*pi)+.477*t*t
            x=center+w*spread+drift*t+.134*sin(t*12+seed)*t+.032*sin(37*t+seed)
            y=-height*t+.12*sin(seed+u)
            z=-reach*s+.077*cos(seed+t*21)+depth-.164*sin(pi*t)+.124*sin(u*6+t*3)
            if t<.82:
                h,d=_spillway(origin+.72*w)
                neck=.598+.223*exp(-s*13)+.341*t
                fold=.036*sin(11*u+2*seed+23*s)+.025*sin(17*s+seed)
                sx=origin+speed*s+w*neck+.14*s*sin(seed+12*s)+s*fold
                sy=h-height*t+.068*s*sin(seed+u)
                sz=d-(reach+.239)*s+.419*s*depth+fold-.374*sin(pi*s)
                join=clamp((t-.038)/.782)
                x,y,z=lerp((sx,sy,sz),(x,y,z),join*join*(3-2*join))
            return add(FALL,rot((x,y,z),a))
        def color(u,t):
            tone=.687+.103*sin(u*17+seed)+.105*sin(t*12.543+seed)
            return tint('bbd8e4',tone)
        n=5 if j<2 else 3
        start=len(g.verts)
        rows=[.0006,.0021,.0047,.0084,.0135,.0206,.0279]
        rows=[0.]+rows+[k/28 for k in range(1,29)]
        for t in rows:
            for k in range(n+1):
                u=k/n
                g.point(stream(u,t),(u,t),color(u,t))
        g.connect('Veil' if j<18 else 'Drizzle',start,n,len(rows)-1)
        # 撞在凸石上的细股短暂离开主流，末端由飞白材质自然消隐。
        if j in (3,6,8,10,13,16,19,21,24,25):
            x0,y0,z0=stream(.5,.009+.024*abs(sin(seed)))
            side=-1 if lane==0 else 1
            def fringe(u,v):
                s=sqrt(v)
                cut=(u-.5)*(.035+.054*abs(cos(seed)))*(1+.69*v)
                dx=side*s*(.156+.242*abs(cos(1.87*seed)))+cut
                dy=-(1.85+3.39*abs(sin(seed)))*v-.389*s
                dz=-(.53+.862*abs(cos(seed)))*s+.037*sin(19*s+seed)
                return add((x0,y0,z0),rot((dx,dy,dz),a))
            g.grid('Drizzle',2,14,fringe,'a5bfca')
    # 水花从不同落点抛出，仰角、方向、落点均有偏移。
    g=C.group('听泉·碎沫')
    for j in range(64):
        b=r(-pi,pi)
        d=r(.451,1.796)
        h=r(.146,.486)
        w=r(.036,.238)
        p=add((40.469,water_y+.011,146.437),rot((r(-.984,.847),0,r(-.373,.367)),a))
        def splash(u,t):
            q=((u-.5)*w*(.45+t),-.049+h*4*t*(1-t),d*t)
            return add(p,rot(q,b))
        g.grid('Drizzle',2,7,splash,tint('a8dceb',r(.577,.968)))

def weathered_rim(C,M,roof):
    """泉口冻裂成横向石唇，滴水线下沿只在背光处留下几缕垂根。"""
    # 洞壳和既有的右壁共用浸水深度。只在泉口下缘加深，井道上半部仍接收日光。
    for wall in (roof,next(g for g in C.allparts if g.name=='听泉·断层与石阶')):
        x,y,z=np.asarray(wall.verts).T
        wet=np.exp(-((x-37.1)/1.52)**2-((y-23.2)/2.72)**2-((z-147.1)/2.46)**2)
        wet+=np.exp(-((x-44.2)/2.27)**2-((y-19.66)/6.91)**2-((z-142.82)/4.16)**2)
        tinting=np.asarray(wall.col,dtype='f4')
        tinting[:,:3]*=1-wet[:,None]*[.465,.417,.421]
        wall.col=tinting.tolist()
    state=M.rand.getstate()
    M.rand.seed(35947)
    g=C.group('听泉·泉口石唇和垂根')
    # 每块石唇都向后插进原来的断面，配一枚较薄的层理石。井心和瀑布落点留空。
    ledges=[
        ((36.86,23.17,146.73),(1.016,1.119,1.027), .329,-.227),
        ((36.91,22.65,147.89),(.72,.569,1.121), .816,.348),
        ((43.76,20.88,143.97),(1.051,.695,1.451),-.25,.16),
        ((44.38,21.08,141.79),(.83,1.134,1.213),-.49,-.226),
        ((44.47,19.67,142.25),(.793,1.019,1.389),-.229,-.396),
        ((44.41,18.57,141.87),(.968,.683,1.089),-.56,.275),
        ((44.33,15.57,144.36),(.716,.881,1.167),.317,.259),
        ((43.44,14.62,146.57),(.833,.52,1.036),-.28,.35),
    ]
    for i,(p,s,a,tilt) in enumerate(ledges):
        w,h,d=s
        M.scan(g,p,s,'m'+str((3*i+1)%7)+'1',a,'666d60' if i<2 else '818478',tilt)
        side=1 if i<2 else -1
        lip=add(p,(side*w*.409,-h*.28,-d*.281))
        M.clump(g,lip,(w*.739,h*.517,d*.84),2,turn=a+.198,c='707458')
        if i in (1,2,4,6,7):
            q=add(lip,(side*w*.287,h*.25,-d*.33))
            M.fern(g,q,.635+.149*sin(2.061*i),0,6)
            M.fern(g,add(q,(.056,-.043,.054)),.453,1,4)
            for j in range(2):
                r=add(q,(side*.093,-.148,-.063+.172*j))
                vine(g,r,.924+.492*cos(3*i+j*1.26),1.73*i+.917*j,j==0)
    # 水道的两侧向外翻出，内沿几枚薄片埋入下层岩台，分水脊只切开水束的根部。
    # 坐标以泉眼为零点，最后一轴向内。逐块指定样本，避免改变井口植被的随机序列。
    for p,s,key,turn,tilt in [
        ((-1.427,-.023,.196),(.798,.524,.808),'m51',.41,-.246),
        ((-1.231,-.311,-.026),(.514,.208,.579),'m21',.68,-.072),
        ((-1.093,.018,.977),(.516,.439,.647),'m41',.87,-.331),
        ((1.694,.042,.627),(.969,.681,.947),'m31',.53,.321),
        ((1.293,.076,.171),(.489,.347,.469),'m61',.42,.206),
        ((1.472,-.359,-.017),(.603,.197,.647),'m01',.73,.153),
        ((.284,-.684,.819),(1.336,.545,.791),'m11',.521,.118),
        ((-.371,-.398,.31),(.357,.239,.336),'m61',.74,.344),
        ((.557,-.215,.573),(.196,.452,.521),'m21',.21,-.192),
    ]:
        M.scan(g,add(FALL,rot(p,.541)),s,key,turn,'525e59',tilt)
    # 潭边潮线受浪花冲刷，只有高出水面的几处裂口适宜长蕨。
    for p in ((35.68,9.39,139.35),(34.23,9.054,138.63),(25.81,11.2,139.35),
              (34.51,11.242,139.24),(34.37,11.225,141.97),(26.21,11.27,143.064)):
        M.fern(g,p,M.r(.318,.621),0,6)
        M.fern(g,p,M.r(.189,.348),1,4)
    M.rand.setstate(state)

def build(C,M,A,roof,water_y):
    M.rand.seed(78137)
    fissure(roof)
    architecture(C,M,water_y)
    entrance(C,M,A)
    rim(C,M,roof)
    footing(C,M,A)
    cataract(C,M,water_y)
    weathered_rim(C,M,roof)
