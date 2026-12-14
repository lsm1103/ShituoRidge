"""过秤婆。弓背秃鹳，羽领、松喉、计数牌与檀珠各自成件。"""
from 袍服 import *
from 眼羽 import eyes,feather,ruff,claws,beak

def bird(a):
    r=a.r;a.eye=(0,1.508,.322)
    g=a.part('弓背 · 羽下脊',3)
    g.loft('Feather',crv([(0,1.044,-.043,.158,.149),(0,1.168,-.034,.213,.163),(0,1.323,-.038,.253,.184),(0,1.422,-.045,.259,.185),(0,1.524,-.075,.261,.204),(0,1.579,-.081,.153,.135),(0,1.614,-.106,.004,.007)],6),'382d27',67)
    g=a.part('颈根 · 褶肉',4)
    nprof=crv([(0,1.32,-.061,.142,.159),(0,1.38,.008,.131,.152),(0,1.441,.073,.123,.148),(0,1.49,.131,.113,.123),(0,1.54,.184,.102,.115),(0,1.541,.246,.078,.091)],5)
    g.loft('Neck',nprof,'754438',48,lambda p,u,v:add(p,(.003*sin(8*u*tau+3*v),.004*sin(11*tau*u+5*v),.008*sin(v*38+u*tau*5))))
    g=a.part('秃鹳 · 颅骨与斑点',5)
    head=crv([(.136,1.512,.017,.027),(.167,1.522,.107,.081),(.208,1.526,.129,.112),(.254,1.514,.138,.127),(.307,1.502,.126,.114),(.35,1.489,.099,.096),(.389,1.477,.079,.065),(.408,1.47,.033,.037),(.413,1.465,.003,.004)],6)
    def crown(u,v,off=0):
        z,y,w,h=interp(head,v)
        b=u*tau;x=cos(b);t=sin(b)
        eye=bump(abs(x),.876,.185)*bump(z,.336,.042)*bump(t,.18,.226)
        ridge=bump(t,.513,.243)*bump(z,.32,.084)
        k=.0032*sin(16*b+3*v)+.0018*cos(47*b+6*v)+.0017*sin(43*v+3*b)+.0012*sin(31*b+13*v)
        return ((w+k+off-.007*eye+.016*ridge)*x,y+(h+k+off)*t+.018*ridge-.017*bump(z,.395,.05)*t*t,z+.0016*sin(3*b+62*v))
    def skin(u,v):
        b=u*tau
        return tint(mix('533a32','956052',.588+.202*sin(b)+.121*cos(7*b+v*12)),.912+.119*sin(16*b+3*v)+.071*sin(11*b+7*v)+.082*sin(43*v+3*b))
    g.grid('Neck',96,65,crown,skin)
    for j in range(239):
        u=r(.0,.51);v=r(.16,.761);rad=r(.001,.0061);p=crown(u,v,-rad*.33)
        g.ball('Neck',p,(rad,rad*.847,rad),mix('26191a','995f44',r(.01,.779)),7,4)
    for s in (-1,1):
        for j in range(13):
            u=(.139+.0146*j) if s>0 else (.361-.0146*j)
            pts=[crown(u+.008*sin(19*v+j),v,.0006)for v in np.linspace(.235+.086*sin(j*9),.65+.073*cos(j*2),20)]
            g.tube('Neck',pts,[.00024+.00122*sin(pi*k/19)for k in range(20)],tint('905944',.67+.34*sin(j)),5)
        for j in range(73):
            u=r(.027,.238) if s==1 else r(.262,.475)
            v=r(.097,.532);p=crown(u,v,.0005)
            g.strand('Whisker',[p,add(p,(s*.009,r(.012,.024),-.013)),add(p,(s*r(.017,.048),r(.017,.043),r(-.065,-.019)))],r(.00029,.00117),mix('655343','ecceaa',r(.228,.862)),3,3)
        eye=eyes(g,s,(s*.095,1.515,.335),.706,.026,.0114,'765246','7d623e','3a2b22',.092,3)
        # 眉峰覆盖在上眼睑外。
        for j in range(5):
            cr=crv([(s*.037,1.532+.002*j,.38),(s*.077,1.539+.004*j,.373),(s*.105,1.542+.005*j,.34),(s*.124,1.538+.007*j,.311),(s*.134,1.531+.004*j,.271)],8)
            pts=[add(p,(.0015*sin(k*.6+j),.0025*sin(k*.49+j*.6),.0015*cos(k*.5-j*.5)))for k,p in enumerate(cr)]
            g.tube('Neck',pts,[.0016+(.0074-.00095*j)*sin(pi*k/(len(pts)-1))**.61 for k,p in enumerate(pts)],tint('825042',.82+.061*j),7)
        # 眼下两道松弛褶向鼻侧逐渐没入脸颊，避免悬在喙上方。
        for j in range(3):
            p=crv([(s*.067,1.483-.004*j,.347),(s*.098,1.481-.006*j,.332),(s*.121,1.486-.005*j,.303),(s*.135,1.499-.005*j,.278),(s*.129,1.518-.003*j,.243)],7)
            g.tube('Neck',p,[.0002+(.0031-.00053*j)*sin(pi*k/(len(p)-1))**.7 for k in range(len(p))],tint('754537',.93+.084*cos(j)),7)
        for j in range(96):
            u=r(.056,.21) if s>0 else r(.29,.445)
            v=r(.26,.702);w=r(.0013,.0035)
            p=crown(u,v,.00022)
            g.ball('Neck',p,(w,w*.92,w*.68),mix('40291d','bd8a63',r(.02,.77)),6,4)
    g=a.part('喙 · 磨旧的角质',5)
    profile=[(0,1.458,.309,.08,.065),(0,1.459,.358,.084,.073),(0,1.45,.411,.068,.062),(0,1.426,.47,.054,.054),(0,1.387,.526,.042,.044),(0,1.343,.571,.028,.037),(0,1.302,.595,.017,.026),(0,1.268,.603,.007,.012),(0,1.254,.602,.0004,.001)]
    f=beak(g,profile,'554036','ac8257','34251d')
    for s in (1,-1):
        for j in range(27):
            u=r(.021,.339) if s>0 else r(.671,.978)
            h=r(.06,.734)
            g.strand('Horn',[f(u,h,.0002),f(u+.006,h+.107,.0016),f(u-.005,h+r(.126,.249),.0001)],r(.00034,.00123),mix('432e22','d1a068',r(.04,.87)),4,2)
    h=a.joint('喉囊 · 抬落',5,(0,1.452,.272),(0,1.103,.284))
    g=a.part('喉囊 · 垂褶',h)
    pouch=crv([(0,1.112,.277,.007,.009),(0,1.13,.273,.047,.054),(0,1.174,.274,.068,.071),(0,1.248,.27,.064,.071),(0,1.346,.261,.054,.063),(0,1.398,.27,.072,.084),(0,1.457,.267,.097,.097),(0,1.526,.246,.091,.09)],7)
    def throat(u,v,off=0):
        b=u*tau
        x,y,z,w,h=interp(pouch,v)
        w+=.006*bump(v,.255,.119);x+=.004*sin(6.9*v);z+=.009*bump(v,.28,.11)
        f=.00247*sin(16*b+5*v+1.19*cos(25*v)+.83*sin(9*b+6*v))+.00126*sin(53*b+17*v)+.00231*cos(13*b-19*v)+.00156*sin(65*v-4*b)+.0016*cos(37*b+19*v)
        return ((w+f+off)*cos(b),y+.005*cos(5*b+v*21),z-(h+f+off)*sin(b))
    g.grid('Neck',96,78,throat,lambda u,v:tint(mix('5e352e','9a5a46',.48+.24*cos(4*tau*u+7*v)),.965+.122*sin(16*tau*u+4*v+.74*cos(25*v))+.081*cos(13*tau*u-19*v)+.062*sin(65*v-4*tau*u)))
    for j in range(58):
        u=r(0,1);v=r(.13,.68)
        g.strand('Neck',[throat(u+.004*sin(29*k+j),v+k,.001) for k in np.linspace(0,.213,12)],r(.00085,.00267),mix('5a312b','9e6655',r(.16,.879)),5,2,.21)
    g=a.part('领羽 · 灰背和秃颈',3)
    for j in range(3):
        ruff(a,g,(0,1.434+.041*j,-.026),.201-.017*j,-.136+.094*j,.038-.005*j,62-j*6,('463b34','b8a58a'))
    for k in range(273):
        s=r(-1,1);x=s*.253;t=r(.08,.79);y=1.39+.194*t-.054*s*s
        z=-.105-.123*sqrt(1-s*s)
        start=(x*.79,y+.051,z+.122)
        mid=(x*.962,y+.073,z-.031)
        end=(x*1.284,y-.174+r(-.092,.088),z-.086+r(-.061,.039))
        c=mix('362d2b','b1a18b',r(.08,.87))
        feather(g,start,mid,end,X,r(.018,.05),c,tint(c,.46),k%4==0)
    for s in (-1,1):
        for j in range(48):
            p=r(.0,1);q=r(.0,1)
            start=(s*(.056+p*.061),1.473+q*.081,.071)
            mid=(s*(.131+p*.044),1.481+q*.06,.146+.031*q)
            end=(s*(.167+p*.066),1.109+q*.292,.171+.038*q)
            c=mix('2e2520','b9966e',r(.05,.833))
            feather(g,start,mid,end,(1,.24,-.233),r(.012,.034),c,tint(c,.71),j%4==2)

    # 枕后两层灰白的脱绒，长羽沿着驼背往肩后弯，短羽沿颈侧向外长。
    for s in (-1,1):
        for j in range(162):
            k=r(0,1);t=r(0,1);x=.049+.13*k
            z=.065+.154*t
            high=1.553+.046*t-.026*k
            rise=r(.026,.091);dx=r(.033,.09);dip=r(.036,.161)
            root=(s*x*.61,high-.049,z-.061)
            mid=(s*(x+.011),high+rise*.48,z+.004)
            p=(s*(x+dx),high+.025-.105*k-dip*(1-t),z+r(-.076,.026))
            c=mix('625447','d1c2ab',r(.07,.966)**1.25)
            feather(g,root,mid,p,(1,.16,.33),r(.006,.021),c,tint(c,.51),j%6==0)
            for _ in range(3):
                tip=add(p,(s*r(-.007,.039),r(-.019,.066),r(-.023,.026)))
                g.strand('Whisker',[root,add(mid,(0,r(-.02,.017),r(-.023,.028))),tip],r(.00036,.0015),tint(c,r(.91,1.28)),3,4,.19)
        for j in range(240):
            u=r(0,1);v=r(0,1)
            root=(s*(.082+.04*u),1.48+.087*v,.152+.09*u)
            mid=add(root,(s*.039,.042,.022))
            tip=add(mid,(s*r(.006,.082),r(-.157,-.013),r(-.058,.027)))
            g.strand('Feather',[root,mid,tip],r(.00051,.0033),mix('615245','ddc5a1',r(.12,.96)),4,4,.13)

def robe_bird(a,slot):
    rich=slot==1
    col=('302934','5b392e','b5864c') if rich else ('574235','403339','906946')
    main,inside,edge=col
    shape=[(.36,.334,.245,-.028),(.603,.301,.226,-.017),(.889,.25,.213,-.007),(1.065,.218,.186,.0)]
    under=shell(a,slot,inside,'805b40','49352c',[(.216,.286,.223,-.041),(.444,.257,.217,-.018),(.718,.241,.188,0),(.984,.203,.168,.011)],'麻裳 · 垂尾',False,.021,.067,.017,emb=False)
    outer=shell(a,slot,main,edge,inside,shape,'外袍 · 破边',rich,.013,.053,.015,emb=True)
    body=shell(a,slot,main,edge,inside,[(.971,.22,.191,.001),(1.061,.229,.199,.002),(1.223,.255,.241,-.028),(1.357,.292,.252,-.044),(1.469,.293,.258,-.051),(1.509,.259,.214,-.047),(1.528,.115,.112,.001)],'褪金袍 · 驼背',rich,0,0,.009,3,False,.004)
    for s in (-1,1):
        g=a.part('领口 · 双层缝边',3,slot)
        path=[(s*.081,1.526,.073),(s*.159,1.423,.166),(s*.153,1.302,.206),(s*.098,1.205,.232),(-s*.017,1.099,.237),(-s*.132,.984,.163)]
        f=stripe(g,path,.077,inside,normal=lambda v:unit((s*(1.018-v),.321*(1-v),1)),mat='Silk' if rich else 'Linen',trim=edge,steps=9)
        ruche(g,lambda v:f(.852,v),53,.0013,edge)
        settle(a,body,g)
        layers(a,s,slot,col,rich,not rich,.219,.119)
    waist(a,slot,'642e27','895840',.038,False,1.001,'结')
    g=a.part('束袍 · 后腰红绢',0,slot)
    for j in range(5):
        s=1 if j%2 else -1
        p=[(s*.012,1.028,-.211),(s*(.021+.038*j),.881,-.253),(s*.138,.544,-.277),(s*(.111+.037*j),.1+.114*j,-.291)]
        stripe(g,p,.092-j*.009,'6e3128' if j%2 else '55352f',normal=m(Z,-1),mat='Linen',trim='855844')
def scale_apron(a):
    g=a.part('牌裙 · 穿绳',0)
    for j in range(3):
        g.arc('Cord',[(-.2,.985+j*.014,.123),(-.117,.964+.017*j,.212),(0,.949+j*.011,.224),(.133,.964+.021*j,.205),(.214,.976+j*.017,.119)],.009,'704626',8,5)
    # 牌身以镂空圆头和铆扣分件，沿裙摆错落四层。每排设一根单独转轴。
    for row in range(4):
        n=[8,9,10,9][row]
        y=.988-.136*row
        key=a.joint('计数牌·第'+str(row+1)+'排',0,(0,y,.204+row*.019),(0,y-.168,.222+row*.019))
        g=a.part('旧铜计数牌 · '+str(row+1),key)
        for i in range(n):
            t=(i-(n-1)*.5)/(n-1)
            b=t*1.544
            x=(.251+.031*row)*sin(b)
            h=y-.032*cos(2*b)+a.r(-.023,.019)
            z=.018+(.218+.019*row)*cos(b*.946)
            length=a.r(.151,.196);w=.0234
            tilt=a.r(-.094,.094)
            p=(x,h,z);side=unit((cos(b*.77),tilt,-sin(b*.77)))
            fwd=unit((sin(b*.77),.173,cos(b*.77)))
            down=unit(cross(side,fwd));nrm=unit(cross(down,side))
            def q(u,v,d=0):return add(p,add(m(side,u),add(m(down,v),m(nrm,d))))
            bronze=mix('735339','b08c5d',a.r(.041,.871))
            g.box('Copper',q(0,length*.526),(.045,length-.009,.008),bronze,axes=(side,down,nrm))
            for j in (0,1):
                center=q(0,.019+j*(length-.039),.005)
                g.ball('Onyx',center,(.0066,.0066,.0015),'271a13',10,6,(side,down,nrm))
                g.hoop('Gold',center,.0076,nrm,.00196,tint(bronze,1.42),11)
            for k in (-1,1):g.tube('Gold',[q(.019*k,v,.005) for v in (.017,length-.014)],.00154,tint(bronze,1.22),5)
            g.hoop('Copper',q(.0,.004,.003),.0163,side,.0037,'977248',14)
            for k in range(10):
                p0=q(a.r(-.017,.017),a.r(.022,length-.022),.00438)
                g.ball('Copper',p0,(a.r(.001,.0031),a.r(.0013,.0048),.00081),mix('42311e','597062',a.r(.0,.597)),6,4,(side,down,nrm))
            g.tube('Cord',[q(0,-.062,-.014),q(0,.018,-.014)],.0053,'543020',5)
            for l in range(4):
                v=.043+l*.014
                if i%3==2 and l==2:continue
                g.tube('Gold',[q(-.007,v,.0044),q(.005,v-(.006 if l==1 else .002),.0046)],.00165,tint(bronze,.597),4)

def beads(a):
    s=1
    start,end=anchor(a,s,w=-.091),anchor(a,s,w=.091)
    g=a.part('檀珠 · 二十七颗',19)
    mid=anchor(a,s)
    p=[end,add(end,(-.01,-.084,.047)),add(mid,(-.101,-.223,.042)),add(mid,(-.057,-.334,.044)),add(mid,(.043,-.337,.047)),add(mid,(.103,-.216,.023)),add(start,(.009,-.072,.015)),start]
    path=crv(p,12)
    g.tube('Cord',path,.0041,'663622',6)
    clasp(a,1,g,.0053,'663622',.091,'Cord')
    ts=np.cumsum([0]+[size(sub(b,c))for b,c in zip(path,path[1:])])
    for j in range(27):
        t=(j+.38)/27
        v=np.interp(t*ts[-1],ts,np.linspace(0,1,len(ts)))
        pt=interp(path,v)
        rad=a.r(.016,.0193)
        g.ball('Onyx' if j%9 else 'Copper',pt,(rad,rad,rad),mix('170e0d','46302a',a.r(.097,.73)) if j%9 else '986632',17,9)
    bound(g,a,s)
def feet(a):
    for s in (-1,1):
        g=a.part(('左' if s<0 else '右')+' · 胫节',12 if s<0 else 21)
        g.tube('Horn',crv([(.198*s,.041,.047),(.186*s,.123,.018),(.172*s,.291,-.056),(.145*s,.495,.006),(.133*s,.692,.013),(.118*s,.929,.0)],7),np.linspace(.031,.064,36),'644638',19)
        for j in range(20):
            h=j/20
            p=((.193-.021*h)*s,.079+.259*h,.032-.093*h)
            g.hoop('Horn',p,.034+.011*h,(.042*s,1,-.312),.0054,tint('795744',.96+.117*cos(j*5)),19)
        g=a.part(('左' if s<0 else '右')+' · 足爪',13 if s<0 else 22)
        claws(a,g,(s*.198,.0,.049),s,'6d4c39','35291e')
def make(a):
    bird(a)
    for s in (-1,1):
        joint(a,s,(s*.322,1.138,.218),(s*.151,1.014,.387),(-.354,-.92,.219) if s>0 else (.571,-.78,.173),(.0,-.281,-.97),(.233*s,1.353,.044))
    arms(a,'82604a',.93,holds=(1,))
    for k in (1,2):robe_bird(a,k)
    scale_apron(a);beads(a);feet(a)
    return a
