"""真人近景梳发。由头皮、发束、束带、后髻和零散绒发组成，绕头骨真实生长。"""
from 作坊 import *

def scalp(a):
    i=a.idx;cap=i in (4,5,6);gray=i in (5,7);wet=i==8;scarf=i==3
    g=a.part('顺毛 · 发根、鬓角、拢束与浮丝',5)
    r=random.Random(50827+137*i).uniform
    low='1d1715' if not gray else '2a2421'
    mid='332822' if not gray else '645b50'
    tip='68513c' if not gray else 'd0c6af'
    def tintHair(extra=.0):
        power=r(.0,1)**(2.03 if not gray else 1.18)
        return mix(mix(low,mid,r(.1,.7)),tip,clamp(power*(.57 if i not in (7,5) else .821)+extra))
    def capline(t,b,h=0):
        c=cos(t);s=sin(t)
        part=.094 if i==1 else -.15 if i==8 else .034
        hairline=1.615+.039*ss(.18,.92,c)-.083*ss(.137,-.81,c)-.018*bump(c,.512,.122)
        hairline+=.0035*sin(3*t+.4)+.0027*sin(9*t-.6)+.0011*sin(19*t+.5)-.001*bump(t,part,.21)
        if i==7:hairline+=.013*ss(.41,.89,c)
        if i==8:hairline-=.009*ss(.29,.94,c)
        if cap:hairline+=.0095*ss(.583,.91,c)-.0074*ss(.559,.398,c)
        top=1.709 if cap or scarf else 1.738
        y=hairline+(top-hairline)*sin(b*pi*.5)
        zrad=.112 if c>=0 else .102
        radius=.082+.005*max(0,-c)+.007*ss(.66,.99,c)
        if i==5:radius+=.006
        if cap:radius-=.006
        if scarf:radius-=.0026;zrad-=.007
        shape=cos(pi*.5*b)**.774
        shift=.00 if cap or scarf else .0076
        wave=.00138*sin(13*t+2*b)+.0013*cos(8*t-4*b)
        x=(radius+h+wave+shift*sin(pi*b))*s*shape
        z=(.032-.042*b)+(zrad+wave+h+.009*sin(pi*b))*c*shape
        if cap:z+=.003*ss(0,.43,c)
        if scarf:z+=.009*ss(0,.45,c)*sin(pi*b)
        if not cap and not scarf:z+=.0064*ss(0,.43,c)*sin(pi*b)
        if b<.16:z+=ss(.163,0,b)*.0049*ss(.5,.9,c)
        if not cap and not scarf:z+=.009*ss(.44,.8,c)*sin(1.5*pi*b)
        if c<0:z+=.0135*ss(.18,.0,b)*abs(c)
        return x,y+.25*h,z
    g.grid('Hair',103,34,lambda u,v:capline((u-.5)*tau,v),lambda u,v:tint(mid,.62+.019*sin(v*9)+.055*cos(tau*u*18+3*v)),(3,1.3))
    # 侧边贴着头骨向后束拢，分缝两侧留出有厚度的弧线，发梢不在额上齐刷刷截断。
    for j in range(43 if cap or scarf else 73):
        t=(j+.2)*tau/(43 if cap or scarf else 73)-pi
        c=cos(t)
        if (cap or scarf) and c>.547:continue
        arc=(.6*np.tanh((t-.053)*3.5)+.14)*r(.783,1.17)*ss(-.48,.866,c)+.213*sin(t+.3)
        loose=r(.0006,.0021) if cap or scarf else r(.002,.008)
        dist=r(.82,1.2)
        def path(extra=0,d=0,bias=0):
            pts=[]
            for k in range(9):
                v=k/8
                off=sin(pi*v)
                angle=t+extra+arc*v+(.15 if i==7 else .057)*sin(v*3+t)
                h=d+loose*off+.0035*sin(7*v+3*t)*off+bias*.5
                point=capline(angle,v,h)
                if k==0:point=add(point,(-.006*sin(angle),-.0007-bias,-.006*cos(angle)))
                pts.append(point)
            return pts
        if not cap and not scarf:
            rib(g,'Hair',path(.0,-.0058),[.0007,.0051,.0055,.005,.0051,.0057,.0042,.0032,.0007],[.0004,.0034,.0029,.0031,.0034,.0032,.0039,.0018,.00061],mix(low,mid,r(.011,.56)),(cos(t),.004,-sin(t)),6,2)
        for j1 in range(8 if cap or scarf else 14):
            d=r(-.0019,.0047)
            strand=path(r(-.066,.066),d,r(-.0018,.0029))
            if cap or scarf:strand=strand[:4]
            g.strand('Hair',strand,r(.000123,.00061 if not cap else .00041),tintHair(),3,2,.058)
    if not cap and not scarf:
        # 发际线处缩短部分毛发，让额发向左右分开。中缝随头骨弯曲，以不同的生长角度覆盖两侧。
        for _ in range(344):
            t=r(-.69,.71)
            slip=r(.73,1.12)
            h=r(.001,.006)
            arc=.354*np.tanh((t-.053)*3.5)+.172
            pts=[]
            for j in range(8):
                b=j/8*slip
                p=capline(t+arc*b+.059*sin(4*b),b,h+.003*sin(pi*b))
                if j==0:p=add(p,(0,-r(.0001,.007),-.005))
                pts.append(p)
            g.strand('Hair',pts,r(.000124,.00051),tintHair(),3,2,.058)
        for _ in range(153):
            t=r(-1.09,1.09)
            rise=r(.0012,.007)
            pts=[add(capline(t,0),(.001,-rise,-.004)),capline(t,.035,.002),capline(t+.037,.137,.004),capline(t+.093,.27,.003)]
            g.strand('Hair',pts,r(.000081,.00028),tintHair(),3,2,.052)
    # 有垂度的鬓角。外圈鬓发贴着耳前走，后脑散发从耳后向颈背内收。
    for s in (-1,1):
        for j in range(116 if cap else 134):
            u=r(0,1);h=r(-.006,.006)
            x0=.07 if i!=5 else .077
            length=r(.022,.081)
            d=r(-.004,.004)
            z=.094-u*.036+h
            start=(s*(x0-.014),1.663,z-.027)
            p1=(s*(x0+.006+h),1.627+d,z+.008)
            p2=(s*(x0+.007+h),1.601+d,z+.006)
            p3=(s*(x0+.004+d),1.603-length*.66,z+.002+u*.014)
            tip0=(s*(x0-.001+h),1.612-length-.0045*sin(u*8),z-.003+d)
            g.strand('Hair',[start,p1,p2,p3,tip0],r(.00011,.00068),tintHair(),3,3)
        for j in range(77 if cap else 124):
            t=s*r(1.881,3.16)
            loose=r(.004,.019)
            drop=r(.003,.064 if not cap else .041)
            p=capline(t,.07)
            q=capline(t+.2*s,.01,.003)
            g.strand('Hair',[capline(t,.38),capline(t+.093*s,.19,loose),add(p,(.012*s*sin(t*4),.006,-loose)),q,add(q,(.016*s,-drop*.67,-.004)),add(q,(.005*s,-drop,r(-.017,.012)))],r(.000104,.00039),tintHair(),3,2)
    if cap:return
    # 发髻分成内卷和外卷。束带与竹簪跨过发根，发尾不共享一条轮廓线。
    if i in (1,3,7,8):
        x,y,z={1:(-.007,1.739,-.045),3:(-.001,1.696,-.06),7:(.013,1.742,-.041),8:(.012,1.725,-.04)}[i]
        rad=.034 if wet else .051 if i==3 else .054
        bun=a.part('顺毛 · 后髻、散丝和发带',5)
        if i==3:
            bun.ball('Hair',(x,y-.022,z+.024),(.044,.041,.066),low,32,28)
            # 巾顶裸露的小片盘发，由耳后和额顶两侧收进髻底。
            for j in range(213):
                t=tau*(j+r(0,.91))/213
                off=r(.0001,.0047)
                path=[]
                for l in range(8):
                    u=l/7
                    alpha=-.82+1.88*u
                    a0=t+.374*u
                    path.append((x+(.044+off)*sin(a0)*cos(alpha),y-.022+(.041+off)*sin(alpha),z+.024+(.066+off)*cos(a0)*cos(alpha)))
                bun.strand('Hair',path,r(.00024,.00088),tintHair(),3,2)
            for j in range(145):
                t=r(-1.76,1.76)
                off=r(.001,.007)
                path=[capline(t,.129),capline(t,.293,.004),capline(t,.45,off),capline(t,.63,off),
                      (.042*sin(t),1.711+off,.024+.027*cos(t)),(.029*sin(t),1.716+off,-.007),(.025*sin(t),1.711,-.048)]
                bun.strand('Hair',path,r(.00016,.00068),tintHair(),3,2)
        bun.ball('Hair',(x,y+.014,z),(rad*.92,rad*.734,rad*.91),low,28,22)
        for j in range(22):
            phi=tau*j/22
            off=r(-.012,.009)
            grain=r(.62,1.22)
            slope=r(-.34,.38)
            def coil(u,h=0,slip=0):
                b=phi+u*(2.58+slope)+slip
                k=(.049+.014*sin(u*pi)+off*.51-.023*u**3+h)
                sx=sin(b);f=cos(b)
                alt=rad/.06
                return (x+k*sx*alt,y+(-.002+.067*u+.009*sin(phi*7+u)*u+.007*sin(u*6+b)+.006*f*sin(u*pi))*alt,z+k*f*alt-u*.008)
            pts=[coil(k/8,-.003)for k in range(9)]
            bun.tube('Hair',crv(pts,2),r(.001,.0028),mix(low,mid,r(.01,.44)),5)
            for _ in range(14):
                h=r(-.002,.0065)
                slip=r(-.122,.124)
                path=[coil(k/8,h,slip)for k in range(9)]
                path.append(add(path[-1],(r(-.028,.014),r(-.029,.007),r(-.026,.025))))
                bun.strand('Hair',path,r(.00013,.00049),tintHair(.011),3,2)
        if i!=3:
            dye='978262' if i==1 else '41342a'
            for j in range(3):
                def tie(u,v,h=0):
                    t=tau*u
                    k=.057+.0042*sin(t*6+v*2+j)+h-.002*v-.002*j
                    if wet:k*=.63
                    return (x+k*sin(t),y-.019+.0081*j+.013*v+.008*cos(t*2+j*.62)+.008*sin(t),z+k*cos(t))
                bun.grid('Linen',71,9,tie,tint(dye,1-.075*j),(.93,.131))
                bun.tube('Linen',[tie(k/72,.976,.0003)for k in range(73)],.0012,tint(dye,1.26),5,True)
            if i==7:bun.tube('Wood',[(-.141,y-.039,z-.021),(.124,y+.023,z)],[.0034,.0067],'9a764a',11,cap=True)
            if i==1:
                for j in range(2):
                    start=(.049,1.72,-.061)
                    path=[start,(.068,1.713,-.072),(.083,1.668,-.051),(.099,1.622,-.046),(.108-.023*j,1.583-.027*j,-.014-j*.056)]
                    f=stripe(bun,path,.021+.006*j,tint(dye,.926+.132*j),lambda v:unit((.6,-.16,-.4)),trim='b39c7b')
                    for _ in range(11):
                        p=f(r(.05,.93),1)
                        bun.strand('Linen',[p,add(p,(r(-.002,.001),.0,-.002)),add(p,(r(-.004,.004),r(-.012,-.005),.003))],.00041,'94755e',3,1)
    for s in (-1,1):
        # 散发从分缝沿额前弯下，长束贴到脸侧；靠近中线只留少数细丝。
        for k in range(6 if wet else 5):
            q=k*.2
            t=s*(.114+q*.883)
            offset=(.036 if s<0 else .018)+q*.012
            drop=(.016,.03,.061,.099,.137,.153)[k]
            drop*=1.193 if wet else .763 if i==7 else 1.
            d=1.645
            width=.0044
            xend=(.022+.052*q+.012*sin(pi*q))*(1.22 if i==7 else .91 if wet else 1)
            if i==3:xend=.034+.043*q
            if i==7 and k<2:continue
            n=6 if k==0 else 16 if i in (3,8) else 12
            for h in range(n):
                bias=r(-.004,.004);w=r(-width*1.48,width*1.48);angle=t+r(-.05,.041)
                lift=r(.001,.008)
                lean=r(-.003,.024)
                p=capline(angle,.37)
                p1=capline(angle,.157,lift)
                p2=(s*(xend*.18+w),d+.027+bias,.152+bias-.018*q*q)
                p3=(s*(xend*.69+w),d+.005+bias,.156+lift-.024*q*q)
                p4=(s*(xend+.004+w),d-drop*.34+bias,.154+lift-.047*q*q)
                p5=(s*(xend+lean+w),d-drop*.731+bias,.156+lift-.069*q*q)
                p6=(s*(xend+lean*.32+w),d-drop+r(-.018,.021),.156+lift-.057*q*q-.006)
                if i==3:
                    p2=(s*(xend*.45+w),1.665,.137+bias-.009*q*q)
                    p3=(s*(xend*.7+w),1.647+bias,.148+lift-.027*q*q)
                    lean+=r(-.016,.017)
                    p4=(s*(xend*.94+w),1.636-drop*.44+bias,.148+lift-.053*q*q)
                    p5=(s*(xend+lean+w),1.645-drop*.93+bias,.139+lift-.04*q*q)
                    p6=(s*(xend+lean*.49+w),1.625-drop+r(-.023,.01),.142+lift-.058*q*q)
                g.strand('Hair',[p,p1,p2,p3,p4,p5,p6],r(.000089,.00036 if not wet else .00047),tintHair(),3,3,.037)
        for j in range(75 if i!=8 else 120):
            t=s*r(.11,2.65);v=r(.012,.544)
            h=r(.001,.009 if scarf else .021 if not wet else .031)
            g.strand('Hair',[capline(t,v,-.0011),capline(t+s*.036,v+.107,h),capline(t+s*.127,v+.226,h*.67),capline(t+s*.264,v+.367,.003)],r(.000081,.00024),tintHair(.046),3,3)

def wrap(a,slot):
    """阿蓠的两股交叠布巾，绕过发根；每一层保留内外翻折与竹簪。"""
    g=a.part('赭巾 · 旧布与竹簪',5,slot)
    r=random.Random(5004).uniform
    main='713c2f';light='ab6c51'
    def cloth(u,v,h=0,bias=0):
        t=tau*u;s=sin(t);f=cos(t)
        base=1.606+.046*f-.006*cos(2*t)-.009*sin(t+.61)+.0027*cos(5*t)
        base+=.010*bump(f,.969,.157)-.008*bump(f,.27,.28)
        y=base+v*(.067+.009*f)+.009*sin(3*t+4*v)+.0037*cos(7*t+3*v)
        p=ss(1.684,1.744,y)
        k=.095-.033*p+.004*sin(pi*v)+.0017*sin(15*t+2*v)+.0021*cos(11*t-4*v)
        k+=.0028*sin(9*v+2*t)+.0014*cos(18*v+13*t)+h
        return ((k+.008*f*f)*s,y+.0051*sin(v*pi+bias),.021+(.031+k)*f-.023*p)
    g.grid('Linen',132,31,cloth,lambda u,v:tint(main,.716+.063*sin(22*u+11*v)),(1.92,.38))
    for j in range(4):
        tilt=(.13,-.14,.101,-.111)[j]
        def layer(u,v,d=0):
            p=u*tau
            vz=.079+.143*j+.304*v+tilt*sin(p+.417*j)+.033*cos(4*p+5*j)
            off=.004+.0021*j+.0028*sin(v*pi)+.0014*sin(13*v+p*3+j)
            return cloth(u,vz,off+d,j*.625)
        g.grid('Linen',148,17,layer,lambda u,v:tint(main,.789+.15*sin(v*pi)+.077*sin(21*u+j)+.175*cos(44*u+j*3)*sin(pi*v)),(2.1,.159))
        for e in (.033,.969):
            g.tube('Linen',[layer(k/138,e,.00056)for k in range(139)],.00139,tint(main,1.2),5,True)
        if j%2==1:ruche(g,lambda u:layer(u,.803,.00074),104,.00043,tint(light,.938))
    knot=(.062,1.576,-.079)
    g.ball('Linen',knot,(.023,.025,.022),tint(main,.587),26,14)
    for j in range(4):
        def rolled(u,v,h=0):
            theta=tau*u
            r=.024+.0019*sin(5*theta+j)+.0034*sin(v*pi)+h
            return add(knot,(r*sin(theta)+.003*j,.01*v+.006*j-.016+.007*sin(theta-j),r*cos(theta)))
        g.grid('Linen',39,9,rolled,tint(main,.786+.084*j),(.32,.062))
        g.tube('Linen',[rolled(k/40,.95,.00035) for k in range(41)],.00125,tint(main,1.09),5,True)
    for j in [0,1]:
        path=[knot,(.088,1.573,-.099),(.116-.015*j,1.545,-.081),(.131-.019*j,1.491,-.062),(.142-.028*j,1.448+.028*j,-.063)]
        f=stripe(g,path,lambda t:.041+.012*sin(pi*t)-j*.013,tint(main,.986+j*.144),normal=lambda v:unit((.68+.21*cos(6*v),.1,-.351)),trim=tint(main,1.34),steps=8,fold=.0034)
        for k in range(46):
            p=f(r(.021,.984),1)
            g.strand('Linen',[p,add(p,(r(-.004,.004),-.008,.001)),add(p,(r(-.004,.004),-r(.011,.031),r(-.007,.005)))],r(.00016,.00054),mix(main,light,r(.08,.793)),4,2)
    path=[(-.159,1.754,-.068),(-.128,1.748,-.068),(-.089,1.74,-.064),(.127,1.699,-.05),(.175,1.688,-.047)]
    g.tube('Wood',path,[.0056,.0054,.0054,.0036,.00033],'a37c56',11,cap=True)
    v=unit(sub(path[1],path[0]))
    for t in (0,.03,.062,.101,.849):g.hoop('Copper',lerp(path[0],path[-1],t),.00565,v,.00131,'907245',17)
    g.ball('Wood',path[0],(.0058,.0063,.0068),'b99575')
