"""图二首行，验帖。手掌持物面、折帖折线与落肩长袍以同一把尺构造。"""
from 袍服 import *
from 手臂 import hand

def take(a):
    # 先摆好肘、腕，使前臂和持帖的掌骨连续；双手不以镜像网格替代。
    for s in (-1,1):
        joint(a,s,(s*.285,1.139,.019),(s*.208,1.111,.237),(-.984*s,.1,.12),(-s*.12,.094,-.946),(.165*s,1.359,.003))
        a.paperhand=s
        g=hand(a,s,'9c694d',grip=True)
        for j,(st,en,joints) in enumerate(g.fingers):
            for i in range(st,en):
                p=g.verts[i]
                distance=size(sub(p,joints[-1]))
                stain=(.29,.525,.514,.86,.96)[j]*ss(.034,.012,distance)
                if not stain:continue
                point=tuple(g.col[i][:3])
                fade=.91+.066*sin(p[0]*1750+p[1]*430)+.056*sin(p[1]*1141+p[2]*346)
                g.col[i]=(*mix(point,tint('902916',fade),stain),255)
    a.paperhand=1

def page(a):
    g=a.part('户帖 · 两掌验缝',3)
    # 按掌侧指腹找出左右翼与书脊的交线。图的左右边缘分别落在左右拇指内侧。
    r=random.Random(124).uniform
    def P(x,v,h=0):
        s=1 if x<=0 else -1
        u=abs(x)
        w=(v-.323)*.205
        depth=.0465+h
        outer=anchor(a,s,.087,w,depth)
        ray=sub(anchor(a,s,.187,w,depth),outer)
        t=-outer[0]/ray[0]
        core=lerp(outer,add(outer,ray),t)
        # 纸边的磨钝、角翘与波形只分布在远离虎口和指腹的位置。
        outer=add(outer,(0,.0022*sin(v*9+2*s),.0011*sin(v*5)*ss(.41,.97,v)))
        xyz=lerp(core,outer,u)
        return add(xyz,(0,.001*sin(9*x+.8)+.0024*sin(4*x),(.0026*sin(4*x-2*v)+.003*cos(11*x))*ss(.516,.994,v)))
    cols=('9f815c','c4a376','8d7358','bda378','b99a68')
    for j in range(5):
        h=.00145*(j-2);c=cols[j]
        def plane(u,v):
            return P(u*2-1,v,h)
        def shade(u,v):
            tone=.74+.085*cos(12*u+v*18)+.093*sin(23*u-v*13)+.067*sin(61*u+28*v)+.053*cos(17*v-8*u)
            wear=(ss(.1,.007,min(v,1-v))+.8*ss(.11,.011,min(u,1-u)))*.275
            return tint(c,tone+wear)
        g.grid('Paper',48,42 if j==0 else 18,plane,shade,(.79,.83))
        for v in [0,1]:
            g.tube('Paper',[P(u,v,h)for u in np.linspace(-1,1,42)],.00061,tint(c,.984),5)
            g.tube('Paper',[P(2*v-1,u,h)for u in np.linspace(0,1,28)],.00059,tint(c,.816),5)
    for u in (-.5,.5,0):
        g.tube('Paper',[P(u,v,-.0033) for v in np.linspace(.012,.983,24)],.00067,'715137',4)
    for v in (.538,):
        g.tube('Paper',[P(u,v,-.0034) for u in np.linspace(-.998,.998,47)],.00068,'855f47',4)
    # 户籍一式两页，骑缝红印有磨损。印泥、手写墨列用细线盖在折合面上。
    for j in range(17):
        x=.889-j*.109
        for k in range(12):
            y=.908-k*.071+r(-.012,.012)
            if .149<abs(x) and y<.567:continue
            def stroke(path,w=.0005):
                g.tube('Paper',[P(x+u*.056,y+v*.023,-.00335)for u,v in path],w,tint('503627',r(.765,1.21)),4)
            stroke([(-.5,0),(.31,r(-.2,.0)),(.5,.06)],r(.00025,.00057))
            if r(0,1)<.62:stroke([(r(-.5,.45),.77),(.06,0),(-.02,-.71),(-.33,-.68)])
            else:stroke([(0,.62),(.42,.54),(.46,-.31),(-.46,-.47)])
    for band in range(2):
        for k in range(2):
            h=-.00381
            def stamp(x,y):
                return P((.325-.037*k)*x,.515+band*.19+(.093-.018*k)*y,h)
            for w in [-1,1]:
                for dir in [0,1]:
                    for j in range(9):
                        if r(0,1)<.17:continue
                        g.tube('Paper',[stamp(u,w) if dir else stamp(w,u)for u in np.linspace(-1+(j+.02)/4.5,-1+(j+1)/4.5,5)],r(.00067,.00103),'903c24',4)
        for j in (-1,1):
            for k in range(4):
                x=j*(.1+.196*k)
                g.tube('Paper',[stamp(x,y)for y in np.linspace(-.77,.76,4)],r(.00082,.00151),tint('9f4328',r(.76,1.156)),5)
                g.tube('Paper',[stamp(x+.122*j*u,.31-.31*k)for u in np.linspace(0,1,3)],.0009,'973422',4)
    bound(g,a,1)

# 十余年日晒把靛布褪成灰紫，在纱线断处露出土色。所有磨痕沿裁片取点。
def abrade(g,f,r,n,span,fringe=False,fabric='Linen',edge='99806b'):
    for j in range(n):
        u=r(0,1)
        v=r(.005,.052) if j<n*.63 and fringe else r(.008,.99)
        w=r(.0004,.0037)/span[0]
        h=r(.001,.007)/span[1]
        dye=tint(edge,r(.6,1.27))
        u0=r(-.009,.009)/span[0]
        off=r(.00048,.0017)
        g.face(fabric,[f(u-w,v,off),f(u+w*.68,v-h*.46,off),f(u+w+u0,v+h*.6,off),f(u+u0,v+h,off)],dye)
        if j%6==0:
            g.strand(fabric,[f(u,v,.0001),f(u+w,v+h,.0012),f(u+w+u0,v+h*2,.0013)],.00059,tint(dye,.923),3,1)
    if not fringe:return
    for j in range(n//2):
        u=r(0,1);v=r(.0,.014)
        p=f(u,v,.0008);q=f(u+.001,v,.0011)
        drop=r(.0017,.021)*(.62+.42*sin(14*tau*u))
        g.strand(fabric,[p,q,add(q,(.0011,-drop,.0016))],r(.0003,.00091),mix(edge,'262433',r(.0,.85)),3,1)
def faded(base,b,v,t):
    return tint(base,.89+.103*sin(7*b+3*v)+.085*sin(12*b+v*4)+.06*cos(4*b-v*12)+.051*sin(13*b+31*v)+.071*t)
def overskirt(a,slot,c,inner=False,patch=True):
    g=a.part('长褶衬裙 · 旧麻' if inner else '下袍 · 侧襟压褶与脱线',0,slot)
    r=a.r
    # 高、宽、深、中心偏移。暗褶自腰头发散，外衫在右脚上方露出内层。
    n=248 if a.high else 109
    if inner:
        profile=[(.229,.244,.159,.011),(.267,.251,.166,.011),(.336,.247,.169,.01),
                 (.363,.245,.165,.008),(.404,.241,.163,.009),(.467,.239,.162,.009)]
    else:
        profile=[(.355,.282,.201,.004),(.397,.279,.20,.004),(.512,.274,.192,.003),
                 (.747,.249,.185,.003),(.914,.225,.162,.003),(1.018,.179,.142,.013),(1.076,.171,.126,.012)]
    curve=crv(profile,9)
    def f(u,v,h=0):
        y,w,d,z=interp(curve,v)
        b=tau*u
        line=(25 if inner else 17)*b+.7*sin(5*b+v)+.395*sin(7*b-3*v)+1.36*v-.453*v*cos(6*b)
        cr=.89*cos(line)+.31*cos(2*line+1.1)+.22*sin(3*line-.7)
        pleat=(.0138 if inner else .0124)*(1-.5*v)*cr+.0041*sin(31*b+v*5)+.0021*sin(9*b+v*26)
        pleat+=.00172*sin(24*b+3*v-1.9*sin(4*b+1.87*v))+.00226*cos(48*b-v*7)+.00341*sin(v*18-3*b)
        if inner:pleat*=1-.81*ss(.362,.511,v)
        hem=(.009*sin(4*b+1)+.012*cos(7*b+v)+.005*sin(21*b)+.008*cos(53*b)+.004*sin(95*b))*ss(.3,.0,v)
        hem+=.011*sin(2*b+v*3)+.0016*cos(v*19+4*b)
        if not inner:hem+=ss(.41,.0,v)*(.031*bump(modangle(b),.27,.44)+.007*sin(b*31))
        # 两条裤腿的最外切椭圆。膝上的回褶在接近裤面处逐渐向外转弯。
        if inner:
            side=ss(.415,.788,abs(sin(b)))
            stop=max(.253-w,.166-d)-.021*(1-side)
            space=pleat-stop
            pleat=stop+.5*(space+sqrt(space*space+.000026))
            pleat=min(pleat,.014)
        else:
            pleat=max(pleat,-.014)
            w+=.005*ss(.57,.454,y)
            d+=.007*ss(.57,.454,y)
        if not inner:
            squeeze=ss(.961,1.005,y+hem)
            w+=squeeze*(.175-w-.872*pleat)
            d+=squeeze*(.132-d-.872*pleat)
            z+=squeeze*(.009-z)
        return ((w+h+pleat)*sin(b),y+hem,z+(d+h+pleat)*cos(b))
    def color(u,v):
        b=tau*u
        base=faded(c,b,v,sin((25 if inner else 17)*b+v))
        return mix(base,'96826a',(.30 if inner else .229)*ss(.119,.0,v)*(.4+.31*sin(21*b)+.25*sin(33*b)+.203*sin(12*b)))
    g.grid('Linen',n,len(curve)-1,f,color,(2.71,.614 if inner else 1.35))
    def edge(u,v):return f(u,.026*v,.0012+.0015*sin(v*pi))
    g.grid('Linen',n,4,edge,lambda u,v:tint(color(u,v*.03),.88+.23*sin(v*pi)),(2.71,.072))
    for k in (0,1):ring(g,edge,k,.00118,tint(c,.79 if k==1 else 1.27),'Linen',n)
    if not inner:
        def lap(u,v):
            return f(-.062+.025*v+u*.076+.009*sin(v*4),v,.004+.003*sin(u*pi))
        g.grid('Linen',22,len(curve)-1,lap,tint(c,1.092),(.298,1.389))
        for u in (.002,.021):g.tube('Linen',[lap(u,v) for v in np.linspace(0,1,61)],.00145,tint(c,1.161),5)
        if patch:
            for k,(u0,v0,w,q) in enumerate([(.125,.053,.065,.22),(-.271,.015,.071,.111),(.348,.091,.046,.103)]):
                def mend(u,v):
                    return f(u0+w*u+.002*sin(v*13)+.001*cos(v*13),v0+q*v+.004*cos(19*u)+.004*cos(5*u),.0038+.003*sin(u*pi))
                g.grid('Linen',21,16,mend,lambda u,v:tint('514140' if not k else '39343a',.797+.172*sin(u*6+.8)+.18*cos(4*v)),(.321,.384))
                for side in [0,1]:
                    ruche(g,lambda u:mend(u,.048+side*.886),13,.00066,'a1876d','Linen')
                    ruche(g,lambda v:mend(.046+side*.925,v),14,.00067,'99785b','Linen')
    if a.high:abrade(g,f,r,441 if inner else 920,(1.53,.898),True)
    g.weight(0,lambda x,y,z:skinweight(0,1,(y-.968)/.073))
    return f
def chest(a,slot,base,lining):
    # 领口两条边从后颈随肩坡折到胸骨，不让交叠襟片堵住脖子。
    g=a.part('差袍 · 落肩前身',3,slot)
    path=crv([(1.019,.162,.126,.008),(1.071,.169,.135,.009),(1.105,.181,.159,.008),
              (1.184,.191,.152,.019),(1.301,.195,.145,.014),(1.374,.206,.123,.013),
              (1.401,.191,.107,.009),(1.428,.134,.092,.011),(1.454,.073,.077,.011)],7)
    r=a.r
    def f(u,v,h=0):
        b=tau*u
        y,w,d,z=interp(path,v)
        # 在颈前让领口顺喉结下降，腰带上方有挤褶。
        p=.0053*sin(14*b-6*v+.716*sin(7*b+v*6))+.0023*sin(25*b+v*5+.83*sin(29*v))
        p+=.0053*sin(35*v+.32*sin(b*21)+1.2*cos(b*5+v*5))*ss(.46,.16,v)
        p+=.0022*cos(18*b+16*v)+.0017*cos(63*v+2.6*sin(3*b+v*7))+.0012*sin(33*b-v*29)
        dd=(ss(.346,.0,abs(modangle(b))))*.012
        y-=ss(.54,1,v)*(.086*ss(.978,.0,abs(modangle(b)))+dd)
        squeeze=ss(1.133,1.091,y)
        # 吸气时躯干与腰带的相对位移，留出两毫米活动余量。
        p-=.0022*squeeze
        return (sin(b)*(w+p+h-.013*squeeze),y+.0032*cos(4*b+v),z+cos(b)*(d+p+h-.017*squeeze))
    g.grid('Linen',150,len(path)-1,f,lambda u,v:faded(base,u*tau,v,.3),(2.401,1.15))
    if a.high:abrade(g,f,r,372,(1.16,.475))
    # 贴颈的里衣。错开两边卷口，让原有颈根在交领深处收住。
    for sign in (-1,1):
        ridge=crv([(.058,1.438,.063),(.039,1.428,.087),(.019,1.412,.092),(-.003,1.398,.099),(-.028,1.372,.117),(-.048,1.358,.121)],7)
        def inner(u,v):
            x,y,z=interp(ridge,v)
            return (sign*(x+.019*u),y-.046*u,z+.021*u-.004*sign+.0022*cos(4*pi*u+v)+.005*sin(1.5*pi*u))
        g.grid('Linen',12,len(ridge)-1,inner,lambda u,v:tint('766458',.83+.141*sin(4*pi*u+1.12*v)),(.176,.49),sign>0)
        for k in (.009,.129):g.tube('Linen',[inner(k,v)for v in np.linspace(0,1,47)],.00149 if k<.1 else .00103,'917966',6)
    settle(a,f,g)
    # 内衫的白麻与外襟的双折边各有厚度。
    for s in [-1,1]:
        g=a.part('斜襟 · '+('被襟' if s<0 else '面襟'),3,slot)
        top=[(0,1.488,-.059),(.049,1.481,-.043),(.07,1.461,.009),(.067,1.452,.065),
             (.046,1.421,.103),(.017,1.374,.139),(-.027,1.321,.166),
             (-.09,1.257,.164),(-.159,1.156,.123),(-.174,1.062,.054)]
        outer=[(0,1.43,-.093),(.082,1.439,-.069),(.118,1.428,.001),(.118,1.414,.068),
               (.103,1.387,.121),(.078,1.335,.155),(.027,1.266,.18),
               (-.051,1.196,.186),(-.106,1.126,.16),(-.123,1.066,.125)]
        left=crv(top,9);right=crv(outer,9)
        def lap(u,v,h=0):
            p=interp(left,v);q=interp(right,v)
            x,y,z=lerp(p,q,u)
            n=unit((s*x*5,.3,min(1,z*9)))
            bumping=.004*sin(2*pi*u)+.0011*sin(18*pi*u+.733*sin(v*7))+.0015*sin(43*v+3*u)
            bumping+=.003*cos(v*18+u*11)*ss(.23,.99,v)+h+.011*ss(.069,.624,v)
            bumping+=(.011 if s<0 else -.002)*ss(.312,.58,v)
            return add((s*x,y,z),m(n,bumping))
        g.grid('Linen',9,76,lambda u,v:lap(.247*u,v),lambda u,v:tint(lining,.831+.128*sin(4*pi*u+v*6)+.05*sin(v*20)),(.144,1.349))
        g.grid('Linen',20,76,lambda u,v:lap(.177+.823*u,v,.0025),lambda u,v:tint(base,.924+.089*sin(3*u+v)+.067*sin(v*22)),(.281,1.635))
        for t in (.009,.194,.233,.951):
            points=[lap(t,v,.0031 if t>.112 else .0015)for v in np.linspace(0,1,98)]
            g.tube('Linen',points,.00168 if t>.18 else .00121,tint(base,1.29) if t>.19 else lining,6)
        ruche(g,lambda t:lap(.226,t,.0052),74,.00057,tint(lining,.69),'Linen')
        settle(a,f,g)
def sleeve(a,s,slot,base,lining):
    # 大袖下沿有向下的余量，袋口随腕旋转。分开内袖与外衫，盖住肩峰。
    shade=(base,tint(base,1.15),tint(lining,.784))
    drape(a,s,slot,shade,.117,.073,False)
    g=a.parts[-1]
    r=a.r
    shoulder,elbow,wrist,_=a.arms[s]
    # 从上臂伸往掌侧的是一整片裁片。增加袖袋向腕部的布量，稍稍压住手腕。
    i0=17 if s>0 else 8
    t=np.asarray([w[1][1] for w in g.weights])
    first,second=a.pose[i0][:3],a.pose[i0+1][:3]
    transforms=first[None,:,:]+(second-first)[None,:,:]*t[:,None,None]
    xyz=np.einsum('ijk,ik->ij',transforms[:,:,:3],np.asarray(g.verts))+transforms[:,:,3]
    arm_axis=unit(sub(wrist,elbow))
    falls=(xyz-elbow)@arm_axis
    factor=np.clip((falls-.042)/.12,0,1)
    xyz+=np.outer(.035*factor*factor*(3-2*factor),arm_axis)
    # 以腰间绞绳的椭圆为界，内袖向外平滑绕开腰身，不影响肩峰或持帖的指位。
    x,y,z=xyz.T
    flare=np.clip((1.033-y)/.176,0,1)
    bound_x=(.220-.021*s+.044*flare)*np.sqrt(np.clip(1-((z-.009)/.199)**2,0,1))
    gap=bound_x-s*x
    spread=.5*(gap+np.sqrt(gap*gap+.000009))
    weight=np.clip((.228-np.abs(y-.981))/.072,0,1)
    x+=s*spread*weight*weight*(3-2*weight)
    g.verts=list(map(tuple,np.linalg.solve(transforms[:,:,:3],(xyz-transforms[:,:,3])[:,:,None]).reshape(-1,3)))
    # 浅色内衬绕过手腕，留下腕横纹前的间隙。
    g=a.part(('右' if s>0 else '左')+' · 通袖里口',i0+1,slot)
    tangent=unit(cross(Y,arm_axis));normal=unit(cross(arm_axis,tangent))
    def turn(u,v,h=0):
        k=tau*u
        base=lerp(elbow,wrist,.615+.301*v-.021*cos(2*k))
        rad=.054+.006*(1-v)+.0034*cos(k*5+v*2)+.002*sin(k*12+v)+.0033*cos(11*v+sin(5*k))+h
        return add(add(base,m(tangent,cos(k)*rad)),m(normal,sin(k)*rad-.019*(1-sin(k))**1.7))
    g.grid('Linen',68,18,turn,lambda u,v:tint(lining,.848+.12*cos(v*11+sin(u*5*tau))),(.91,.264))
    for k in (.076,.894,.985):ring(g,turn,k,.00147,'716357','Linen')
    ruche(g,lambda t:turn(t,.886,.0011),41,.0006,'b09675','Linen')
    bound(g,a,s,1)
    # 双层袖山从领口下方放量，到肱骨中段收毛边。
    g=a.part(('右' if s==1 else '左')+' · 袖山及披肩',17 if s==1 else 8,slot)
    def f(u,v,h=0):
        b=u*tau
        y,offset,w,d=interp(seam,v)
        xtr=(.0044*sin(6*b+4*v)+.0036*sin(11*b+v*6)+.002*cos(17*b-3*v)+.0032*sin(21*v+2.3*sin(b*3+v)))*ss(.032,.38,v)
        x=offset+(w+xtr+h)*cos(b)
        y-=.288*(x-offset)+.0036*cos(4*b+v*6)
        y+=(.008*sin(8*b)+.006*cos(13*b)+.005*cos(41*b))*v**3+.005*sin(3*b+v*3)
        return (s*x,y,.013+.022*v-(d+xtr+h)*sin(b))
    seam=crv([(1.416,.126,.025,.042),(1.435,.149,.049,.066),(1.418,.167,.072,.094),
              (1.396,.187,.081,.104),(1.357,.206,.087,.113),(1.291,.228,.091,.115),(1.246,.248,.098,.115),(1.212,.253,.099,.119)],4)
    g.grid('Linen',96,28,f,lambda u,v:faded(base,u*tau,v,-.18),(.968,.684),s<0)
    for k in (.948,.991):ring(g,f,k,.00121,tint(base,1.24),'Linen',110)
    if a.high:
        for _ in range(106):
            u=r(0,1);p=f(u,.996,.001)
            g.strand('Linen',[p,add(p,(.001,-.002,.0014)),add(p,(r(-.006,.006),r(-.028,-.007),r(-.004,.005)))],r(.00034,.00081),tint(lining,r(.315,.873)),3,1)
        abrade(g,f,r,224,(.651,.244))
    bound(g,a,s,0)
def outfit(a,slot):
    c='31303c' if slot==1 else '302f3b'
    under='81705f' if slot==1 else '796958'
    overskirt(a,slot,'796b63',True)
    overskirt(a,slot,c,False,slot==2)
    chest(a,slot,c,'a18b7a')
    for s in [-1,1]:sleeve(a,s,slot,c,under)


def clipped(a):
    """束袍以旧棉缎打底，搓三股麻绳收紧。验籍铃完好，铃下沿无缺口。"""
    g=a.part('交绳束带 · 前结和侧垂',1)
    r=a.r
    def loc(t,h,w=0):
        b=t*tau
        fold=.0039*sin(5*b+2*h)+.0023*cos(12*b-2*h)+.0016*sin(b*9+13*h)
        size=.191+fold+.0051*sin(3*pi*h)+w
        return (size*sin(b),1.011+.073*h+.0051*sin(b*2)+.0048*cos(b*3+2*h),.016+(size-.037)*cos(b))
    g.grid('Linen',113,21,loc,lambda u,v:tint('4e392d',.764+.121*cos(6*tau*u+13*v)+.19*sin(3*pi*v)),(2.95,.42))
    for t in (.039,.38,.94):
        g.tube('Leather',[loc(u,t,.0014) for u in np.linspace(0,1,139)],.0019,'8e7155',5,True)
    for layer in range(3):
        def strand(u,rot):
            twist=u*tau*29+rot
            return loc(u,.26+.224*layer+(.176 if layer==0 else .099)*sin(u*tau*2-1.46*layer)+.039*sin(twist),.0091+.003*cos(twist))
        for j in range(3):
            g.tube('Cord',[strand(u,j*tau/3)for u in np.linspace(0,1,284)],.0036,tint('8b6647',.72+.19*j),5,True)
    knot=loc(-.054,.422,.018)
    g.ball('Leather',knot,(.022,.017,.012),'5b4230',14,10)
    for k in [-1,1]:
        path=[knot,add(knot,(.019*k,.015,.012)),add(knot,(.041*k,.021,.017)),add(knot,(.052*k,.009,.021)),add(knot,(.037*k,-.007,.021)),add(knot,(.026*k,-.005,.019)),add(knot,(.006*k,-.008,.017))]
        g.arc('Cord',path,.0057,'936944',7,6)
        end=path[-1]
        tip=.436+.021*k
        route=[end,(-.069+.014*k, .987,.192),(-.066+.013*k,.881,.202),(-.063+.019*k,.741,.208),(-.064+.015*k,.591,.206),(-.06+.023*k,tip,.231)]
        stripe(g,route,.024-.005*k,tint('785741',1+.13*k),lambda v:unit((-.35+.32*cos(7*v),.11*sin(4*v),1)),trim='977755',fold=.0021)
        for j in range(18):
            p=add(route[-1],(r(-.014,.014),.015,r(-.004,.004)))
            g.strand('Cord',[p,add(p,(-.002,-.009,.0001)),add(p,(r(-.011,.013),r(-.093,-.043),.003))],r(.00052,.0018),tint('a1886b',r(.691,1.279)),4,2,.49)
    # 腰牌挂在左手下方。
    for s in [-1,1]:
        p=loc(.091*s,.32,.015)
        g.hoop('Copper',p,.019,unit((s*.59,.0,.914)),.00366,'a97d4d',29)
        if s<0:
            # 双股挂绳自左袖内缘绕开，包边顺牌身收圆，刻印位于皮套正面。
            for sign in (-1,1):
                path=[p,(-.117,.963,.181),(-.127,.858,.184),(-.146,.772,.183),(-.176,.693,.168),(-.211,.649,.163)]
                g.arc('Cord',[add(k,(sign*.0022,0,sign*.0015))for k in path],.00232,tint('946f4a',1+.137*sign))
            c=(-.214,.606,.164)
            def plate(x,y,z):
                return add(c,rot((x,y-.106*x,z),-.584))
            def rim(t,depth=.008):
                def rounded(x):return (1 if x>0 else -1)*abs(x)**.312
                return plate(.034*rounded(sin(t*tau)),.041*rounded(cos(t*tau)),depth)
            def frame(t,v):
                x,y,z=sub(rim(t,0),c)
                f=.951+.057*sin(pi*v)
                return add(c,add((x*f,y*f,z*f),rot((0,0,.016*(v-.5)),-.584)))
            g.grid('Leather',64,6,frame,lambda u,v:tint('5c4031',.88+.174*sin(pi*v)),(.57,.061))
            for sign in (-1,1):
                def front(u,v):return lerp(plate(0,0,.0094*sign),frame(u,(sign+1)/2),v)
                g.grid('Leather',64,4,front,'59402f',flip=sign<0)
                g.tube('Cord',[front(t,.966)for t in np.linspace(0,1,72)],.00193,'926844',6,True)
            g.tube('Copper',[front(t,.765)for t in np.linspace(0,1,72)],.00113,'a67a4d',6,True)
            g.hoop('Copper',plate(0,.039,.009),.0065,rot(Z,-.584),.0023,'b7834b',24)
            for step in (-1,1):
                g.beam('Copper',plate(-.014,.017*step,.01),plate(.014,.017*step,.01),.002,.002,'85603f')
                g.beam('Copper',plate(.012*step,.018,.01),plate(.012*step,-.006,.01),.002,.002,'a87c50')
            g.beam('Copper',plate(0,.019,.01),plate(0,-.017,.01),.002,.002,'b78c62')
            continue
        g.arc('Cord',[p,(.123,.989,.167),(.132,.971,.168),(.133,.949,.198)],.0038,'6f432c')
    g=a.part('验籍铃 · 旧铜与铃舌',1)
    where=(.133,.919,.205)
    g.hoop('Copper',where,.014,Z,.00346,'b58449',31)
    centre=add(where,(0,-.046,0))
    shape=crv([(.039,.003),(.037,.012),(.034,.018),(.024,.023),(.003,.028),(-.018,.033),(-.023,.037),(-.025,.036),(-.021,.032),(-.013,.027),(.023,.017),(.027,.003)],3)
    def bronze(u,v):
        h,radius=interp(shape,v)
        return add(centre,(radius*sin(u*tau),h+.00065*cos(3*tau*u+v),radius*cos(u*tau)))
    g.grid('Copper',61,len(shape)-1,bronze,lambda u,v:mix(tint('b58b59',.762+.193*cos(v*11+u*16)), '557064',.37*ss(.8,1,sin(43*u+11*v)*cos(23*v))),(.56,.41),True)
    for k in (1.1,3.8,5.6):
        ring(g,bronze,k/11,.00075,'b89156','Gold',48)
    g.ball('Copper',add(centre,(0,.026,0)),(.006,.005,.006),'84562f')
    g.tube('IronOxide',[add(centre,(0,.029,0)),add(centre,(0,-.034,0))],.002,'492a19',8)
    g.ball('Copper',add(centre,(.001,-.036,.001)),(.006,.008,.006),'835a2d')
    for s in [-1,1]:
        g.arc('Cord',[(.133,.951,.198),(.134+s*.006,.94,.204),(.131,.933,.206)],.0025,'8a5f45')
def heel(a):
    # 麻底外沿留浅线，两根绊带交叉压住布鞋。只旋转鞋部，不改裤面拓扑。
    for s in (-1,1):
        boot=next(g for g in a.parts if g.name==('右' if s==1 else '左')+' · 布履')
        start=len(boot.verts)
        for d in [-1,1]:
            x=.186*s
            points=[(x+.051*d,.028,.118),(x+.043*d,.05,.096),(x+.031*d,.063,.075),(x+.003*d,.078,.047),(x-.037*d,.094,.025),(x-.052*d,.082,.006),(x-.046*d,.046,-.036)]
            stripe(boot,points,.013,'463930',normal=Y,trim='996f4e',fold=.0017)
            edge=[(x+.012*s,.048,.198),(x+.047*d,.046,.181),(x+.062*d,.038,.154),(x+.058*d,.039,.105),(x+.049*d,.04,.038),(x+.049*d,.049,-.028),(x+.024*d,.05,-.061),(x,.051,-.06)]
            boot.arc('Cord',edge,.0025,'946a3f',6,4)
        for k in range(start,len(boot.verts)):
            boot.weights[k]=((22 if s>0 else 13,0,0,0),(1,0,0,0))
        boot.change(lambda x,y,z:around((x,y,z),(.186*s,0,0),s*.269))

def align(a):
    # 在肩胛和腰带之间形成轻微反向偏转。两手和纸帖始终沿同一个坐标系移动。
    g=a.part('咽下 · 衣领内肌肤',3)
    g.loft('Neck',crv([(0,1.319,.041,.026,.022),(0,1.354,.049,.043,.039),(0,1.376,.044,.064,.053),(0,1.394,.031,.072,.049),(0,1.417,.014,.064,.044)],4),lambda u,v:tint('654534',.851+.086*cos(5*tau*u+4*v)+.078*sin(7*v)),45)
    # 雨披下层有遮蔽草梗的暗面，沿蓑衣边缘收短，露出长短不齐的草丝。
    cape=next(g for g in a.parts if g.name.startswith('蓑衣'))
    for j,(x,y,z) in enumerate(cape.verts):
        if y>.72:continue
        b=atan2(x,.012-z)
        lift=.062 if j<92*30 else 0
        cut=.018*sin(7*b)+.022*sin(32*b)+.014*cos(17*b)+.008*sin(61*b)
        cape.verts[j]=(x,y+(lift+cut)*ss(.72,.442,y),z)
    d=.061
    pivot=np.array([0,1.38,.15])
    offset=np.eye(4)
    offset[:3,:3]=np.array([(cos(d),-sin(d),0),(sin(d),cos(d),0),(0,0,1)])
    offset[:3,3]=pivot-offset[:3,:3]@pivot
    for bone in [8,9,10,17,18,19,25]:
        a.pose[bone]=offset@a.pose[bone]
