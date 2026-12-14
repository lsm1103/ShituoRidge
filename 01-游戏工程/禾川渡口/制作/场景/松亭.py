"""悬于瀑前的歇脚亭。接桥处采用三角过渡，扶手只封临渊三面。"""
from 坊 import *

def build(C,M,B,start,end):
    state=M.rand.getstate()
    M.rand.seed(88616)
    def point(x,h,z):
        return (x,7.39+.031*(z-74.18)+h,z)
    g=C.group('听瀑·松亭')
    left=.21
    def edge(z):
        return B.bank(B.length(z),-1,-.147)[0]
    for i in range(20):
        z=71.98+i*.216
        w=edge(z)-left
        g.box('Deck',point(left+w*.5,-.094,z),(w,.186,.211),M.one(['957354','76604e','938267','7b644f']),uvsize=2.06,offset=(M.r(0,1),M.r(.04,.32)))
        for x in (.419,2.71,4.014):
            p=point(x,0,z)
            if x<edge(z)-.087:g.tube('Iron',[p,add(p,(0,.011,0))],.022,'6b5e4b',7,cap=True)
    # 听水台长梁从桥心挑出，榫接到岩石上方的柱础。
    for z in (72.062,74.148,75.983):
        g.beam('Oak',point(-.04,-.315,z),point(6.97,-.315,z),.219,.278,'89694f',1.631)
        g.beam('Oak',point(.47,-.44,z),point(4.102,-3.639,z),.209,c='826851')
        g.beam('Oak',point(3.67,-.47,z),point(.85,-3.128,z),.169,c='6f5848')
        for x in (.491,3.69):
            g.tube('Oak',[point(x,-8.49,z),point(x,-.344,z)],[.178,.154],'6f5544',10,uvsize=1.4)
            g.box('Beam',point(x,-.674,z),(.385,.219,.462),'937451')
    for z in (72.217,75.937):
        for x in (.812,3.573):
            foot=point(x,0,z)
            g.loft('Slate',[(*add(foot,(0,h,0)),r,r) for h,r in [(-.09,.225),(.093,.224),(.145,.177),(.25,.164)]],'898581',10)
            g.tube('Oak',[add(foot,(0,.186,0)),(x,9.71,z)],[.137,.113],'846048',12,uvsize=1.54)
            for h in (.22,1.78,1.893):
                g.tube('Iron',[(x,7.39+h,z),(x,7.439+h,z)],.138,'4d5048',10)
            sx=1 if x<2 else -1
            sz=1 if z<74 else -1
            for dx,dz in [(sx,0),(0,sz)]:
                g.beam('Oak',(x,8.874,z),(x+dx*.533,9.367,z+dz*.533),.116,c='806349')
                for i in range(3):
                    w=.203+i*.145
                    g.box('Beam',(x,9.309+i*.105,z),(.25+w*abs(dx),.092,.25+w*abs(dz)),'79563f')
        g.beam('Oak',(.397,9.527,z),(3.981,9.527,z),.176,.195,'926a4a')
    for x in (.812,3.573):
        g.beam('Oak',(x,9.454,71.784),(x,9.454,76.376),.176,.195,'876140')
    caps(g,C,M)
    side=[(4.689,72.042),(3.38,72.042),(1.902,72.042),(.427,72.042),(.427,73.44),(.427,74.819),(.427,76.018),(1.823,76.018),(3.21,76.018),(4.19,76.018)]
    _rails(g,point,side)
    for i in range(2):
        # 栏内一张长凳，居中留出回身的净空。
        g.box('Planks',point(1.054+.203*i,.446,74.132),(.193,.103,2.102),'896747',uvsize=1.763)
        for z in (73.371,74.906):g.box('Oak',point(1.054+.203*i,.213,z),(.116,.43,.156),'76563f')
    C.lantern(g,(3.575,8.939,75.188),.81,'f7c788',.406,True,True)
    C.spot((3.575,8.939,75.188),.418)
    g=C.group('听瀑·亭下松岩')
    for p,w in [((.446,-6.265,74.643),(4.213,12.707,4.116)),((2.136,-4.026,73.774),(3.087,9.378,4.326)),((-.514,3.979,76.808),(1.753,3.203,2.133))]:
        M.block(g,p,w,-.281,.177,'7b888b','Crag',14)
    M.scan(g,(1.612,3.918,71.621),(3.631,2.67,1.21),'Layer1',2.862,'94a6a1',.127)
    M.pine(g,(-.703,6.004,76.49),5.82,-.682,-.39,2,close=True)
    for i in range(24):
        p=(M.r(-1.63,.12),M.r(5.71,6.73),M.r(72.33,76.184))
        M.clump(g,p,M.r(.41,.96),1)
        M.fern(g,add(p,(0,.31,.04)),M.r(.345,1.011))
    M.rand.setstate(state)

def caps(g,C,M):
    # 脊瓦压在木胎上，半圆瓦当向檐口出挑。斜光能照到瓦间的弧形滴水。
    rng=random.Random(90641)
    for side in (-1,1):
        def eave(u,t,off=0):
            x=(u-.5)*4.911*(1-.09*t)
            k=abs(2*u-1)**4
            h=.861*(t*.59+t*t*.41+k*(.24-.174*t))
            return (2.19-side*2.1035*(1-t),9.661+h+off,74.063+x)
        _joinery(g,eave,side)
        for i in range(22):
            u=i/21
            a=eave(u,0)
            # 筒瓦分节，中下坡棱处能看到一块块压住的瓦口。
            nodes=[];rad=[]
            for j in range(9):
                t=j/9
                nodes.extend([eave(u,t,.015),eave(u,t+.008,.015),eave(u,t+.058,.014)])
                rad.extend([.041,.048,.043])
            nodes.append(eave(u,1,.012));rad.append(.04)
            g.tube('Roof',nodes,rad,tint('90948c',.89+.072*cos(i*6.916)),8,uvsize=.771,cap=True)
            axis=unit(sub(a,eave(u,.082)))
            cap=add(a,m(axis,.084))
            g.tube('Roof',[add(a,(0,.009,0)),cap],[.056,.049],'84867f',9,uvsize=.691,cap=True)
            g.tube('Roof',loop(cap,.041,axis,10),.007,'99927a',5,True)
            if i==21:continue
            for j in range(9):
                t=j/9.12
                v=(j+1.37)/9.12 if j<8 else 1
                shift=rng.uniform(-.002,.003)
                def tile(f,s):
                    return eave((i+f)/21,t+(v-t)*s,.026-.011*s-.018*sin(pi*f)+shift)
                clay=tint('77817c',rng.uniform(.721,.979))
                g.grid('Roof',5,1,tile,clay,(.237,.257),flip=side<0)
                g.grid('Roof',5,1,lambda f,l:add(tile(f,0),(0,-(.051 if j==0 else .014)*l,0)),tint(clay,.69),(.237,.023),flip=side>0)
                if j==0:
                    # 滴水瓦悬出木檐，底边略成弧形。
                    g.grid('Roof',6,3,lambda f,l:eave((i+f)/21,-.004*l,.018-.018*sin(pi*f)-l*(.039+.047*sin(pi*f))),
                           tint(clay,1.04),(.23,.082),flip=side>0)
            if i%7==1:
                p=eave((i+.5)/21,0,-.092)
                for k in range(3):
                    origin=add(p,(0,0,.033*k))
                    points=[add(origin,(-side*.052*sin(q/2.6),-.077*q+.023*sin(q+i),.026*cos(q*.66+k))) for q in range(rng.randint(4,7))]
                    g.tube('Bark',points,.004,'524831',4)
                    for j,a in enumerate(points):
                        M.fern(g,a,.139 if j else .205)
    g.tube('Oak',[(2.19,10.395,71.905),(2.19,10.395,76.217)],.12,'856446',12,uvsize=1.59,cap=True)
    # 屋脊留一道压瓦灰背。每块筒瓦相互搭接，收在两端的翘脊下。
    g.tube('Roof',[(2.19,10.593,71.806),(2.19,10.593,76.32)],.136,'676d68',12,uvsize=1.174,cap=True)
    for i in range(20):
        z=71.829+i*.222
        g.tube('Roof',[(2.19,10.594,z+q) for q in (-.004,.012,.037,.228)],
               [.151,.158,.152,.146],tint('939083',rng.uniform(.829,.982)),14,uvsize=.719)
    for d in (-1,1):
        points=[(2.19,10.594+h,74.063+d*z) for z,h in ((2.162,-.017),(2.267,.025),(2.363,.125),(2.41,.263),(2.393,.385))]
        g.tube('Roof',crv(points,3),[.165,.165,.157,.152,.148,.136,.107,.092,.081,.071,.056,.041,.019],
               '85867a',12,uvsize=.637,cap=True)
        for side in (-1,1):
            # 两道灰陶的回纹贴着翘脊，拉开近处和背光处的外轮廓。
            line=[(2.19+side*x,10.594+h,74.063+d*z) for z,h,x in ((2.12,-.011,.143),(2.219,.009,.15),(2.29,.078,.132),(2.359,.189,.095),(2.384,.31,.054))]
            g.tube('Roof',crv(line,3),[.012+.018*sin(pi*k/12) for k in range(13)],'979482',7,cap=True)
    for x in (.812,3.573):
        for z in (72.217,75.937):
            C.rope(g,(x,7.77,z),.152,4,'936a48',.031)
            for j in (-1,1):
                p=(x+j*.39,9.413,z)
                g.tube('Iron',[add(p,(0,0,-.107)),add(p,(0,0,.107))],.031,'61513d',8,cap=True)

def _timber(g,line,width,depth,tone,bevel=.015,mat='Oak'):
    """顺木纹放样，四棱削角。每一段共用相同的断面，斜看时檐条仍然连在一起。"""
    w=width*.5;h=depth*.5
    k=min(w*.7,h*.7,bevel)
    profile=[(-w+k,-h),(w-k,-h),(w,-h+k),(w,h-k),(w-k,h),(-w+k,h),(-w,h-k),(-w,-h+k)]
    last=None
    u=0
    for j,point in enumerate(line):
        direction=unit(sub(line[min(j+1,len(line)-1)],line[max(j-1,0)]))
        right=unit(cross(Y,direction))
        up=cross(direction,right)
        ring=[add(point,add(m(right,a),m(up,b))) for a,b in profile]
        if last is not None:
            length=size(sub(point,line[j-1]))
            v0=0.
            for i,a in enumerate(last):
                j1=(i+1)%8
                v1=v0+size(sub(last[j1],a))
                g.face(mat,[a,last[j1],ring[j1],ring[i]],tint(tone,1.09 if i%2 else .94 if i==0 else 1),
                       [(u,v0),(u,v1),(u+length,v1),(u+length,v0)])
                v0=v1
            u+=length
        else:g.face(mat,ring[::-1],tint(tone,.77),profile[::-1])
        last=ring
    g.face(mat,last,tint(tone,.81),profile)

def _chime(g,hook,sign):
    """两个外檐各悬一枚空腹的旧铜铎。铎口折返至内壁，舌下垂一束掉色的绛绦。"""
    def at(h,x=0,z=0):
        return add(hook,(sign*x,-h,z))
    g.tube('Iron',loop(at(.028),.042,Z,14),.009,'534937',5,True)
    g.tube('Cord',[at(.054),at(.136,.006),at(.171)],.009,'8e572b',6)
    g.tube('Gilt',loop(at(.177),.031,X,12),.008,'c39961',6,True)
    profile=[(.204,.012),(.209,.037),(.238,.059),(.312,.071),(.371,.097),(.384,.114),
             (.404,.116),(.405,.102),(.372,.084),(.312,.059),(.248,.045),(.224,.027),(.221,.012),(.204,.012)]
    def shell(u,v):
        drop,r=profile[round(v*(len(profile)-1))]
        a=tau*u
        return at(drop+.009*sin(4*a)*clamp((drop-.34)*25),r*cos(a),-r*sin(a))
    def color(u,v):
        return tint('b78b50' if v<.53 else '645238',.86+.12*cos(6*tau*u)+.08*sin(tau*(u+.2)))
    g.grid('Gilt',24,len(profile)-1,shell,color,(.561,.193),flip=(sign>0))
    for h,r in ((.252,.062),(.269,.065),(.353,.09)):
        g.tube('Gilt',loop(at(h),r,Y,18),.005,'d7ac62',6,True)
    g.tube('Iron',[at(.206),at(.377),at(.468,.019)],[.013,.011,.007],'6d5835',7)
    g.tube('Gilt',[at(.398+dh,.004) for dh in (-.036,-.027,-.01,.013,.027,.035)],
           [.008,.015,.022,.021,.015,.008],'c78c4d',10,cap=True)
    for k in (0,1):
        length=.243 if k else .313
        def strip(u,t):
            r=(u-.5)*(.047-.014*t)
            return at(.448+length*t+.016*sin(7*u+2*k)*t*t,.018+.062*t*t+.024*sin(6*t)*t+r+.047*k*t,
                      .046*t+.023*sin(2*pi*t+u)*t+r*.78-.053*k*t)
        g.grid('Flag',4,13,strip,lambda u,t:tint('a12e14' if k else '9d3722',.71+.46*t+.08*sin(t*23)),(.21,1.2))

def _joinery(g,edge,side):
    # 相邻两道椽架由脊檩、金檩和檐枋承托。瓦下有木望板，封山板按侧缘曲线开料。
    def at(u,t,h=0):return edge(u,t,h)
    g.grid('Beam',21,10,lambda u,t:at(u,t,-.048),'956e4b',(3.856,1.794),flip=(side>0))
    _timber(g,[at(i/28,0,-.107) for i in range(29)],.185,.167,'865936')
    _timber(g,[at(i/28,0,-.026) for i in range(29)],.199,.067,'765739',mat='Beam')
    for i in range(11):
        u=(2*i+.5)/21
        _timber(g,[at(u,k/9,-.098) for k in range(10)],.087,.11,'815738',.011)
    for t in (.343,.692):
        # 横檩露在板下，圆头落入山墙，收在垂脊的背面。
        line=[at(.029+i*.942/16,t,-.169) for i in range(17)]
        g.tube('Beam',line,.078,'805d3b',10,uvsize=1.147,cap=True)
    for u in (0,1):
        front=1 if u else -1
        def ridge(t,d,oz):
            return add(at(u,t,d),(0,0,front*oz))
        line=[ridge(k/18,.041,0) for k in range(19)]
        g.tube('Roof',line,.096,'929489',12,uvsize=1.046,cap=True)
        _timber(g,[ridge(k/18,-.101,.012) for k in range(19)],.172,.219,'745138',.017,'Beam')
        _timber(g,[ridge(k/18,-.178,.102) for k in range(19)],.034,.041,'a26c3c',.008)
        _timber(g,[ridge(k/18,-.053,.101) for k in range(19)],.026,.033,'956336',.007)
        for i in range(6):
            t=.089+i*.169
            a=ridge(t,-.109,.084)
            g.tube('Iron',[a,add(a,(0,0,front*.038))],[.028,.02],'9e764b',9,cap=True)
        # 角梁搭在柱上。落檐之外悬铎，两只沿对角错开。
        x=.812 if side>0 else 3.573
        z=75.937 if u else 72.217
        _timber(g,[(x,9.566,z),ridge(.041,-.138,0)],.128,.128,'855736')
        if side*front<0:_chime(g,ridge(.018,-.175,-.009),-side)
        # 低处的雀替留透空，高处让短柱接住脊檩。
        if side>0:
            z=76.116 if u else 72.012
            _timber(g,[(.526,9.642,z),(3.861,9.642,z)],.149,.166,'784c32')
            g.tube('Oak',[(2.19,9.656,z),(2.19,10.464,z)],[.093,.076],'88613f',11)
            for dx in (-1,1):
                pts=[(2.19+dx*a,9.639+b,z) for a,b in ((.96,.01),(.51,.143),(.25,.339),(.052,.628))]
                _timber(g,pts,.101,.102,'8a5736')
                g.tube('Gilt',[(2.19+dx*.803,9.644,z),(2.19+dx*.803,9.644,z+front*.092)],.023,'967146',7,cap=True)
            g.box('Oak',(2.19,10.329,z),(.415,.118,.233),'835b42')

def _rails(g,point,side):
    rng=random.Random(512901)
    prev=None
    for i,(x,z) in enumerate(side):
        b=point(x,-.092,z);t=point(x,.995+rng.uniform(-.024,.023),z)
        # 不规则的倒棱与一边稍低的桩顶。只有转角与入口的栏桩包一圈熟铁。
        t=add(t,(rng.uniform(-.012,.013),0,rng.uniform(-.014,.016)))
        v=unit(sub(t,b))
        pts=[b,lerp(b,t,.259),lerp(b,t,.653),add(t,m(v,-.032)),add(t,m(v,-.011)),t]
        g.tube('Oak',pts,[.093,.087,.082,.08,.074,.062],tint('957353',rng.uniform(.83,1.05)),13,uvsize=.945,cap=True)
        if i in (0,3,6,9):
            g.tube('Iron',[add(t,(0,-.119,0)),add(t,(0,-.067,0))],.083,'745e48',13)
            for n in (X,Z,m(X,-1),m(Z,-1)):
                p=add(t,(0,-.092,0))
                g.tube('Gilt',[add(p,m(n,.073)),add(p,m(n,.09))],[.013,.009],'aa8c59',8,cap=True)
        p=lerp(b,t,.805)
        center=add(p,(0,-.032,0))
        color=rng.choice(['ac8551','927045','9b815b'])
        def make(j):
            a=j*tau/14+.42*i
            return add(center,(.091*cos(a),.00179*j+.011*sin(2*a+j*.052),.091*sin(a)))
        coil=[make(j)for j in range(46)]
        g.tube('Cord',coil,.013,color,6,uvsize=.45,cap=True)
        # 绳结放在栏内，尾端分成几股。
        n=X if 3<=i<=6 else Z if i<3 else m(Z,-1)
        right=cross(Y,n)
        def loc(d,h,w=0):return add(p,add(m(n,d),add(m(Y,h),m(right,w))))
        g.tube('Cord',crv([coil[-1],loc(.103,.059,.018),loc(.107,.014),loc(.09,-.038,-.038),loc(.094,-.082),loc(.126,-.158)],3),.011,color,5)
        for k in range(3):
            g.tube('Cord',[loc(.126,-.156),loc(.126+rng.uniform(-.023,.027),rng.uniform(-.22,-.177),.014*(k-1))],[.005,.001],color,4)
        if prev:
            for u in (.425,.805):
                a,c=lerp(*prev,u),lerp(b,t,u)
                s=rng.uniform(-.012,.011)
                curve=[add(lerp(a,c,k/8),(0,s*sin(pi*k/8),.003*sin(k))) for k in range(9)]
                g.tube('Bark',curve,[.053+.002*cos(k*2+i) for k in range(9)],tint('a0896d',rng.uniform(.92,1.09)),11,uvsize=.932)
                # 将横木嵌入柱子，楔钉朝向亭内。
                for q in ((a,c) if i==1 else (c,)):
                    axis=X if abs(c[2]-a[2])>.6 else Z
                    g.tube('Iron',[sub(q,m(axis,.092)),add(q,m(axis,.092))],.014,'866544',7,cap=True)
        prev=b,t

