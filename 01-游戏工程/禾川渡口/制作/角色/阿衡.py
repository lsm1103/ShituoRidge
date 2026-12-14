"""阿衡的头部与束发。局部解剖网格经塑形、四边面细分和顶点着色。
长度除头坯空间外均为米。衣领的里层遮住颈根。"""
from 坊 import *
rnd=random.Random(227618)
R=rnd.uniform
def smooth(x):
    x=clamp(x);return x*x*(3-2*x)
def bell(x,y,s,t):return exp(-(x/s)**2-(y/t)**2)
def divide(V,F):
    # Catmull-Clark 平滑面，眼眶内壁和唇内壁共用边，不在五官处造裂缝。
    n=len(V);m=len(F);center=V[F].mean(1)
    e=np.stack((F,np.roll(F,-1,axis=1)),axis=2).reshape(-1,2)
    edges,rev,count=np.unique(np.sort(e,axis=1),axis=0,return_inverse=True,return_counts=True)
    rev=rev.reshape(-1)
    total=V[edges].sum(1)
    np.add.at(total,rev,np.repeat(center,4,axis=0))
    ev=total/(2+count[:,None])
    freq=np.bincount(F.ravel(),minlength=n)[:,None].clip(1)
    M=np.zeros_like(V)
    np.add.at(M,F.ravel(),np.repeat(center,4,axis=0))
    np.add.at(M,e[:,0],V[e].sum(1))
    new=(M/freq+(freq-3)*V)/freq
    new[edges[count==1]]=V[edges[count==1]]
    q=rev.reshape(-1,4)+n
    cent=np.repeat((np.arange(m)+n+len(edges))[:,None],4,axis=1)
    f=np.stack([F,q,cent,np.roll(q,1,axis=1)],axis=-1).reshape(-1,4)
    return np.vstack([new,ev,center]),f

def transform(a,b,c):
    x=abs(a);side=1 if a>=0 else -1
    front=smooth((c-.61)/.47)
    eye=bell(x-.302,b-7.015,.163,.117)*front
    lip=bell(x,b-6.287,.25,.118)*front
    chin=bell(x-.41,b-6.146,.196,.251)
    x1=x+.019*chin+.022*bell(x-.341,b-6.34,.17,.14)+(x-.306)*.263*eye
    y1=b+(b-7.005)*.247*eye-(b-6.287)*.198*lip
    y1+=.008*bell(x-.206,b-6.284,.104,.114)*front
    y1+=.013*bell(x-.37,b-6.851,.15,.13)*front
    c1=c-.063*lip+.062*bell(a,b-6.666,.102,.225)*front
    c1+=.017*bell(x-.384,b-6.759,.127,.165)*front
    c1-=.03*bell(x-.295,b-7.018,.196,.092)*front
    c1+=.013*bell(x-.208,b-7.179,.192,.07)*front
    c1-=.012*bell(x-.24,b-6.296,.073,.134)*front
    # 颈部顺着原骨架落入交领，不改头骨的旋转原点。
    neck=smooth((5.968-b)/.57)
    px=side*.1084*x1*(1-.093*neck)
    py=1.5996+.103*(y1-7.015)-.031*neck+.0042*bell(a,b-5.976,.41,.185)*front
    pz=.1037*c1-.002+(b-7)*.0017-.004*neck
    return (px,py,pz)

def tint_skin(a,y,z):
    x=abs(a)
    front=smooth((z-.72)/.49)
    c=mix('b47b59','c78862',.6+.16*sin(y*11+x*5)+.09*cos(x*17-11*z))
    blood=.4*bell(x-.388,y-6.79,.25,.17)+.33*bell(x-.084,y-6.586,.18,.11)
    c=mix(c,'b85537',blood*front)
    eye=bell(x-.302,y-7.004,.19,.106)
    crease=bell(x-.314,y-6.947,.138,.042)
    c=mix(c,'613826',front*(.541*eye+.147*crease))
    brow=bell(x-.308,y-7.153,.218,.062)
    c=mix(c,'6b4031',front*brow*.531)
    c=mix(c,'723d30',front*bell(x-.213,y-6.315,.07,.041)*.54)
    # 下颌和人中的青色胡碴，耳内、鼻翼和唇线落阴。
    beard=bell(x-.218,y-6.047,.381,.214)*.302+.286*bell(x-.071,y-6.433,.12,.047)
    c=mix(c,'584d43',clamp(beard+.103*bell(x-.461,y-6.314,.143,.27))*front)
    mouth=clamp(1-(x/.23)**3)
    tintLip=exp(-((y-6.293)/(.121-.058*clamp(x/.23)))**4)
    c=mix(c,'904532',mouth*front*tintLip*(.915 if y>6.288 else .744))
    inner=clamp((1.287-z)*19)*bell(x,y-6.28,.309,.206)
    c=mix(c,'341819',clamp(inner*2.1)*front)
    c=mix(c,'451f1b',mouth*front*exp(-((y-6.285)/.014)**2)*.887)
    nostril=bell(x-.087,y-6.55,.037,.022)*clamp((1.464-z)*22)*front
    c=mix(c,'3c201b',clamp(nostril*1.15))
    c=mix(c,'93452d',smooth((x-.654)/.132)*.713)
    shade=1-.29*smooth((6.21-y)/.43)-.24*bell(x-.436,y-6.99,.127,.083)*front
    shade*=1-.115*bell(x-.229,y-6.339,.061,.07)*front
    shade*=1-.17*smooth((y-7.34)/.281)
    shade*=1-.183*bell(x-.587,y-6.568,.14,.412)
    return tint(c,shade*(.983+.037*rnd.random()))

def head(g,with_hair=True,crowd=False):
    d=np.load(Path(__file__).with_name('头坯.npz'))
    # 群演直接沿用同一份头颈拓扑和眼睛落点。镜头主角再细分一级。
    V,F=d['V'].astype(float),d['F']
    if not crowd:V,F=divide(V,F)
    start=len(g.verts)
    for x,y,z in V:
        p=transform(x,y,z)
        s=smooth((p[1]-1.448)/.064)
        j=smooth((p[1]-1.386)/.039)
        wt=((5,4,3,0),(s,(1-s)*j,(1-s)*(1-j),0))
        g.point(p,(x*.53,y*.48+z*.26),tint_skin(x,y,z),bone=wt)
    g.tri['Face'].extend((F[:,[0,1,2,0,2,3]]+start).ravel().tolist())
    # 暗色口腔位于唇内，开口时不会透到脖颈。
    g.bone=5
    g.ball('Mouth',(0,1.5236,.132),(.021,.0072,.0048),'371817',19,8)
    for side in (-1,1):
        def local(x,y,z):return transform(x*side,y,z)
        # 对话中视线向缺耳偏转。虹膜、瞳孔、巩膜和角膜反光均附于弧面。
        def sphere(u,v):
            a=(u-.5)*pi;b=(v-.5)*pi
            x=.304+.1542*sin(a)*cos(b)
            y=7.013+.147*sin(b)
            z=1.186+.159*cos(a)*cos(b)-.077*(x-.302)
            return x,y,z
        def iris(u,v):
            x,y,z=sphere(u,v)
            s=sqrt(((x-.304-.005*side)/.985)**2+(y-7.009)**2)
            c=mix('694937','c0ab94',smooth((.132-s)/.08))
            if s<.052:
                q=clamp((s-.011)/.036)
                c=mix('281714','724825',.74*sin(pi*q)**.62+.09)
                if s<.023:c='130f0c'
            return tint(c,1-.381*smooth((y-7.009)/.041))
        g.grid('Eye',23 if crowd else 48,16 if crowd else 34,lambda u,v:local(*sphere(u,v)),iris)
        def eyez(x,y):return 1.186+.159*sqrt(max(0,1-((x-.304)/.1542)**2-((y-7.013)/.147)**2))-.077*(x-.302)
        for shift,sz in [(.0,.000914),(.023,.000397)]:
            x=.304+(.011-.014+shift)*side;y=7.025+shift*.33
            g.ball('Glint',local(x,y,eyez(x,y)+.0008),(sz,sz*.91,sz*.43),'eed293',7,4)
        # 沿内外眼角埋入一条窄睫线。眉由底色与短毛叠出，尾部自然收尖。
        for upper in (0,1):
            if upper:
                edge=[(.201,6.99,1.319),(.221,7.013,1.339),(.26,7.035,1.364),(.322,7.043,1.372),(.379,7.032,1.345),(.415,7.017,1.299)]
            else:
                edge=[(.204,6.987,1.322),(.236,6.976,1.344),(.3,6.977,1.346),(.352,6.982,1.338),(.385,6.994,1.32),(.414,7.018,1.296)]
            path=crv([local(*q)for q in edge],4)
            g.tube('Brow',path,[(.00069 if upper else .000338)*(.158+.84*sin(pi*i/(len(path)-1))**.5) for i in range(len(path))],'392117' if upper else '6c3629',5)
        arch=[(.099,7.143,1.428),(.191,7.151,1.423),(.319,7.174,1.405),(.411,7.182,1.353),(.506,7.173,1.253),(.577,7.127,1.118)]
        path=crv(arch,6)
        def bp(t,k=0,d=0):
            v=t*(len(path)-1);j=min(len(path)-2,floor(v))
            x,y,z=lerp(path[j],path[j+1],v-j)
            return local(x,y+k*(.004+.025*sin(pi*t)**.7),z+d)
        g.grid('Brow',30,4,lambda u,v:bp(u,v*2-1,.005*sin(pi*v)),lambda u,v:mix('564435','35281d',sin(v*pi)))
        for i in range(14 if crowd else 78):
            v=R(.013,.935);q=R(-1,.61)
            strand=[bp(v,q,.0061),bp(min(.989,v+.046),q+.349,.009),bp(min(1,v+R(.075,.114)),q+R(.377,.76),.007)]
            g.tube('Brow',strand,[.00032,.00029,.000038],mix('201a15','483125',R(0,1)),3)
        # 太阳晒出来的散斑。按面层点位放置，不在脸部上方悬浮。
        candidates=V[(side*V[:,0]>.263)&(side*V[:,0]<.511)&(V[:,1]>6.54)&(V[:,1]<6.9)&(V[:,2]>1.209)]
        for i in range(0 if crowd else 33):
            q=transform(*candidates[rnd.randrange(len(candidates))])
            k=R(.00017,.00069)
            g.ball('Skin',q,(k,k*.77,k*.51),mix('814732','ae6244',R(.014,.814)),5,3)
    if with_hair:hair(g)

def hair(g):
    g.bone=5
    def strand(points,root,c=.45,n=4,subd=3,tip=.0001):
        path=crv(points,subd)
        g.tube('Hair',path,[tip+root*(1-(j/(len(path)-1))**2.8) for j in range(len(path))],mix('1d1918','503e34',c),n,uvsize=.133)
    def cap(a,t,addWidth=0):
        fr=cos(a);s=sin(a)
        y0=1.594+.071*max(0,fr)**.64-.085*max(0,-fr)**.87+.00142*sin(a*12)+.00152*cos(17*a)
        ahead=smooth((fr-.186)/.598)
        nape=smooth((.113-fr)/.5)
        side=exp(-((fr-.185)/.28)**2)
        y0-=side*.018+.006*exp(-(a/.21)**2)
        y0+=.004*sin(5*a+.7)
        w=.081+.004*side-.004*nape
        z0=.039+fr*(.1087-.0095*ahead)-.004*nape
        x0=w*s
        r=1+.145*sin(pi*t)-.862*t**2.57
        h0=1.749+.008*sin(a)+.003*cos(a*7)
        y=lerpn(y0,h0,1-(1-t)**1.73)+.002*sin(17*a+t*3)*sin(pi*t)
        x=x0*r+.012*sin(t*3.1)*fr+.006*t+.018*nape*sin(pi*t)*s
        z=lerpn(z0,-.012,max(0,t)**(2.076 if fr>.06 else 2.981))+.008*sin(pi*t)*fr
        return (x+s*addWidth,y+addWidth*.31,z+addWidth*fr)
    g.grid('Hair',84,17,lambda u,v:cap((u-.5)*tau,v),lambda u,v:mix('1d1919','312922',.259+.13*sin(v*21)+.17*sin(u*22)),(2.1,1.2))
    # 发缘由浅入深的短绒，交错打破规整的边线。
    for i in range(174):
        a=R(-1.48,1.48);reach=R(.0021,.0105)
        p=cap(a,.028,.00022)
        q=cap(a-.031,.0,.00052)
        d=add(cap(a-.044,.0,-.001),(-reach*.23,-reach,-.00037))
        strand([p,q,d],R(.00011,.00039),R(.213,.895),3,2)
    for i in range(310):
        a=R(-pi,pi)
        dist=R(.00025,.0036)
        pts=[cap(a+.046*sin(k/6*pi)+.058*(k/6)**2,k/6,dist+.00069*sin(k*1.67))for k in range(7)]
        strand(pts,R(.00016,.00074),R(.05,.72),3,2)
    # 绕髻一圈一圈压住头发，布绳的尾端搭到耳后。
    g.ball('Hair',(.004,1.773,-.019),(.054,.044,.057),'25201e',33,17)
    for i in range(105):
        angle=tau*i/105
        h=R(.82,1.022)
        pts=[]
        for j in range(7):
            t=j/6;f=angle+1.684*t
            w=.031+.0253*sin(t*pi)-.019*t**7
            pts.append((.004+w*cos(f),1.735+.082*h*t+.011*sin(angle)*sin(t*pi),-.018+w*1.088*sin(f)))
        strand(pts,R(.00041,.00213),R(.07,.59),4,2)
    g.tube('Cord',[(-.088,1.764,.009),(.092,1.778,-.038)],[.0031,.0046],'a17c48',8,cap=True)
    for i in range(4):
        def p(a):return (.006+.052*sin(a),1.738+.005*i+.009*sin(a+.55*i),-.011+.052*cos(a))
        g.tube('Cord',[p(k*tau/34) for k in range(35)],.0056,'b7a07a',7,True,uvsize=.085)
    for side in (-1,1):
        path=[(side*.034,1.763,-.044),(side*.054,1.71,-.072),(side*.067,1.659,-.082),(.092*side,1.581,-.086),(.076*side,1.558,-.11)]
        g.tube('Cord',crv(path,4),.0058,'ae9170',7)
        for k in range(12):
            t=R(-.01,.01)
            strand([(.072*side+t,1.6,-.094),(.077*side+t,1.56,-.111),(.068*side+t,1.544+R(-.021,.008),-.119+R(0,.024))],.00084,.81,3)
        # 贴耳散发和鬓角。
        for i in range(33):
            a=R(.007,.026)
            strand([((.062+.51*a)*side,1.669,.082),((.071+a*.37)*side,1.618,.057+a),((.072+.231*a)*side,1.575,.055+a),((.073+.123*a)*side,1.549+R(-.016,.029),.065+a)],R(.00017,.000641),R(.071,.612))
        for i in range(14):
            a=R(.012,.047);last=R(1.613,1.656)
            q=R(-.009,.005)
            strand([(a*side,1.694,.104),((a-.013)*side,1.673,.137+q),((a+.013)*side,1.645,.142+q),((a+.029)*side,last,.127+q)],R(.000168,.000539),R(.03,.62),3)
        for i in range(18):
            a=R(-.007,.022)
            length=R(.013,.093)
            strand([((.061+.22*a)*side,1.684,.092),((.075+.367*a)*side,1.657,.104+a),((.078+.26*a)*side,1.629,.093+a),((.071+.323*a)*side,1.637-length,.073+a)],R(.00017,.000621),R(.08,.84),3)
    # 少量偏分的额发，随头骨转动。
    for i in range(15):
        t=R(-.004,.007)
        strand([(-.027+t,1.708,.095),(-.038+t,1.687,.135),(-.024+t,1.655,.149),(-.008+t,1.633,.151),(.0007+t,R(1.615,1.628),.146+t*.48)],R(.000181,.000621),R(.11,.665),4)
    # 日光下只在轮廓上能读出这些飞丝。
    for i in range(67):
        a=R(-pi,pi);v=R(.17,.81)
        strand([cap(a,v,.0004),cap(a+.052,v+.079,.0091),cap(a+.166,v+.147,.012),cap(a+.272,v+.175,.0019)],R(.000146,.000444),R(.287,.89),3)
def lerpn(a,b,x):return a+(b-a)*x
