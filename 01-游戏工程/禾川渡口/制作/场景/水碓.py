"""禾川的沿河盐道、木排架、引水槽和水碓。行船留出中央水路。"""
from 坊 import *
import 雨山 as M, 崖楼
from 雨山 import r,one,clump,scan,block,shard,plate,pine,fern,scrub

def quay(C):
    M.rand.seed(100925)
    # 用相同的级高和落脚里程，独立刻出踩磨的青石、砂土和驳岸。
    cuts=[-16,-9,-5,-2,1.5]+[1.5+.52*j for j in range(1,7)]+[5.8,7.25]+[7.25+j*.53 for j in range(1,7)]+[12.5,15.2,17.65,20.7,23.5,26.5,29.5,32,34,36,40,44,48,54,61,72,85]
    for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
        if j in [0,5,13,20,25,31]:g=C.group('水阶·青石'+str(j));bush=C.group('庇岸·苔石'+str(j))
        p=C.bank(a);q=C.bank(b)
        h=C.height((a+b)*.5)
        steps=b-a<.89
        left=-7.58;length=b-a
        nx=26 if a<39 else 6;ny=ceil(length/.272)if a<39 else 2
        # 内缩的泥基不会从石板上穿出；地表的深色凹处蓄水。
        st=len(g.verts)
        for iz in range(ny+1):
            z=a+length*iz/ny
            for ix in range(nx+1):
                x=left+(C.bank(z)-left)*ix/nx
                y=h-.037+.009*sin(2.59*x+z*4.62)+r(-.012,.01)
                g.point((x,y,z),(x*.487,z*.487),tint('8c7b6b',r(.635,.913)),Y)
        g.connect('Silt',st,nx,ny,True)
        g.quad('Mortar',(left,h-.04,a),(p,h-.04,a),(p,h-.585,a),(left,h-.585,a),'727677',3.11)
        g.quad('Mortar',(p,-.85,a),(p,h-.052,a),(q,h-.052,b),(q,-.85,b),'858984',3.477,(r(0,1),r(0,1)))
        g.quad('Mortar',(left,h-.592,b),(q,h-.592,b),(q,h-.05,b),(left,h-.05,b),'82867c',3.18)
        if a>42:continue
        rows=max(1,round(length/r(.448,.759)))
        zsplit=[a]+[a+length*(i+r(-.134,.134))/rows for i in range(1,rows)]+[b]
        for lo,hi in zip(zsplit,zsplit[1:]):
            depth=hi-lo;z=(lo+hi)*.5
            xr=C.bank(z)-.375
            n=round((xr-left)/(r(1.14,1.811) if steps else r(.779,1.327)))
            xs=[left]+[left+(xr-left)*(i+r(-.306,.306))/n for i in range(1,n)]+[xr]
            for k,(x0,x1) in enumerate(zip(xs,xs[1:])):
                x=(x1+x0)*.5
                if not steps and (r(0,1)<.041 or x<-5.99):continue
                if k>0 and r(0,1)<.134 and not steps:
                    end=x0+(x1-x0)*r(.283,.617)
                    plate(g,((x0+end)/2,h-.013,z),end-x0-.021,depth-.023,r(-.055,.055),.211,c=tint('acb1b3',r(.713,1.1)),q=.316)
                    x0=end;x=(x1+x0)*.5
                tint0=tint(one(['8b9197','969697','adafbb','a7a6ad','8b8c8f','828794','a6a6a8','838994']),r(.911,1.146))
                gap=r(.009,.047) if not steps else r(.007,.019)
                plate(g,(x,h+r(-.011,.006),z),max(.124,x1-x0-gap),depth-r(.005,.03),r(-.014,.014) if steps else r(-.053,.053),.311 if steps else .212,c=tint0,q=r(.048,.214))
            if -6.3<z<37.1:
                # 河水漫过留下的盐粒、砂砾、小片烂叶。集中在缝里，给中间留出磨光的路径。
                for k in range(23):
                    x=r(-4.68,xr);t=lo+r(-.052,.019)
                    shard(g,(x,h-.006,t),r(.009,.046)*(1.4 if x<-3 else .86))
                for k in range(3):
                    x=one([r(-4.961,-3.03),r(xr-.33,xr+.112)])
                    if 20<z<29 and x>-1:continue
                    if r(0,1)<.48:fern(bush,(x,h-.047,z),r(.108,.273),2,3)
        n=max(1,round(length/1.173))
        for k in range(n):
            z=a+(k+.5)*length/n
            plate(g,(C.bank(z)-.145,h+.024,z),.493,length/n-.012,atan2(q-p,b-a),.29,c=tint('afb0a6',r(.78,1.08)),q=.081)
        if a>27.8 or (b<20.6 and a>7.2) or b<-.5:
            for _ in range(ceil(1.66*length)):
                z=r(a,b);x=C.bank(z)+r(-.128,.319)
                if r(0,1)<.421:fern(bush,(x,h-.109,z),r(.21,.446),one([0,1,2]),5)
                clump(bush,(x+.23,r(-.2,.13),z),r(.213,.623),2)
    g=C.group('纤道·缆桩')
    # 桩之间是自然下垂的麻绳，系缆和上货的位置留开。
    posts=[-7.797,-5.668,-3.114,7.652,11.986,16.141,18.498,20.04,29.847,32.114,35.02]
    for j,z in enumerate(posts):
        x=C.bank(z)-.16;h=C.height(z)
        p=(x,h,z);q=(x+r(-.046,.043),h+r(.671,.992),z+r(-.043,.027))
        bottom=add(p,(0,-.492,0))
        g.tube('Planks',[bottom,lerp(p,q,.63),q],[.158,.143,.137],tint('8d8277',r(.73,1.11)),11,uvsize=.91,cap=True)
        for k in (.061,.859):
            pt=lerp(p,q,k)
            g.tube('Iron',[pt,add(pt,(0,.049,0))],.154,'594e44',11)
        knot=lerp(p,q,.651)
        C.rope(g,knot,.151,5,'968162',.024)
        g.tube('Iron',loop(add(knot,(.008,-.088,-.158)),.101,X,14),.022,'715539',6,True)
        if j>0 and (z<20.7 or z>30) and j not in (3,9):
            tight=add(lerp(prev,knot,.5),(.057,-.226,.056))
            for k in range(2):
                pts=crv([prev,add(tight,(.023*k,-.094*k,0)),knot],7)
                g.tube('Cord',pts,.031,'8d7256',6,uvsize=.273)
            for k in range(8):
                start=pts[M.rand.randint(2,len(pts)-3)]
                g.tube('Cord',[start,add(start,(.012,-r(.014,.069),.026))],[.0027,.0004],'b49061',3)
        prev=knot
    for z in (11.487,19.753,31.66):
        p=(C.bank(z)-.528,C.height(z)+.044,z)
        for i in range(5):
            tr=loop(add(p,(0,.031*i,0)),.287-.021*i,Y,22)
            g.tube('Cord',tr,.019,'9d805a',6,True)
    # 石阶左侧的苔石护岸，近景能见蕨叶和木铺的落脚。
    g=C.group('近岸·石墙')
    for i in range(26):
        z=r(-7.861,-1.72);x=r(-6.616,-4.614)
        k=r(.393,.882)
        p=(x,C.height(z)+r(-.191,.449),z)
        clump(g,p,(k,k*1.176,k*1.314),0 if k>.667 else 1)
        for j in range(3):
            fern(g,add(p,(k*.69,.328*k,r(-.425,.326))),r(.336,.896),one([0,1]),5)
    M.grove(g,g,74,.569,0,keys=('Lichen',))
    # 青苔水塔和木槽上的旧瓦。
    M.rand.seed(64122)

def wheel(C):
    # 所有转动件都以轴心为原点，安装时再整体旋转。横轴沿本地深度方向。
    g=Geo('水碓·木轮');n=36
    def q(a,rad,z=0):return (rad*cos(a),rad*sin(a),z)
    R=3.272
    # 轮毂、双侧轮辋、辐条、卡箍与方榫。
    for t in (-1,1):
        z=t*.461
        for k in range(n):
            a=tau*k/n;b=tau*(k+1)/n
            g.beam('Planks',q(a,R,z),q(b,R,z),.158,.21,one(['9c8262','7b6c5c','826953','756456']),1.371,up=Z)
            g.beam('Oak',q(a,R-.296,z),q(b,R-.296,z),.129,.134,'795642',1.91,up=Z)
            g.beam('Iron',q(a,R-.08,z+t*.096),q(b,R-.08,z+t*.096),.036,.058,'55483f',up=Z)
            if k%3==0:
                g.beam('Planks',q(a,.17,z*.89),q(a,R+.117,z),.182,.191,'936d4a',1.186,up=Z)
                g.beam('Oak',q(a,1.186,z),q(b+2*tau/n,1.186,z),.091,.112,'986244',up=Z)
                for d in (.64,1.186,2.961,3.208):
                    g.tube('Iron',[q(a,d,z+.066*t),q(a,d,z+.168*t)],.036,'514038',8,cap=True)
                for s in (-1,1):
                    g.beam('Planks',q(a,1.862,z),q(a+s*tau/n,R-.186,z),.074,.114,'a18f7f',1.42,up=Z)
            else:
                g.beam('Planks',q(a,R-.36,z),q(a,R+.142,z),.117,.13,'968372',up=Z)
        for radius,z0,d,mat,c in [(.557,.417,.186,'Planks','996346'),(.493,.579,.088,'Iron','5b4537'),(.362,.648,.054,'Oak','a98a66')]:
            g.tube(mat,[(0,0,z0*t),(0,0,(z0+d)*t)],radius,c,18,cap=True)
        g.tube('Iron',loop((0,0,.681*t),.427,Z,22),.029,'72533f',6,True)
    for k in range(n):
        a=tau*k/n
        g.box('Planks',q(a,R+.061),(.57,.089,1.109),tint('a29678',r(.61,1.07)),uvsize=1.289,axes=(q(a,1),q(a+pi/2,1),Z))
        g.beam('Oak',q(a,R-.316,-.432),q(a,R-.316,.432),.096,.124,'725042')
        for t in (-1,1):
            g.tube('Iron',[q(a,R+.169,.248*t),q(a+.032,R+.169,.248*t)],.028,'654735',7,cap=True)
    g.tube('Planks',[(0,0,-1.624),(0,0,2.18)],.286,'876146',32,uvsize=.953,cap=True)
    for t in (-1,1):
        for v in (1.436,1.546):
            g.tube('Iron',[(0,0,(v+d)*t) for d in (0,.006,.055,.062)],
                   [.303,.312,.312,.304],'644f3b',32,cap=True)
        # 轮毂的榫销与抱箍随轴同转。上、下游两个接头错开，水锈在凹里深些。
        for k in range(12):
            a=tau*(k+.5)/12
            g.tube('Iron',[q(a,.424,z*t)for z in (.629,.681,.706,.712)],
                   [.045,.045,.035,.029],'776451',8,cap=True)
            if k%2==0:
                g.tube('Iron',[q(a,d,1.574*t)for d in (.306,.320,.329)],
                       [.021,.021,.015],'987c53',7,cap=True)
        for k in range(n):
            a=tau*(k+.5)/n
            g.tube('Iron',[q(a,3.191,h*t) for h in (.564,.593,.603)],
                   [.023,.023,.015],'866d53',7,cap=True)
    # 向河心露出的端木。用不等宽生长圈、干缩裂隙与一枚木楔表现横截面。
    def end(a,d,h):
        return (.016*(1-d)+.265*d*cos(a),.022*(d-1)+.265*d*sin(a),-1.624-h)
    def bark(u,v):
        a=u*tau
        d=(.163+.837*v)*(1+.017*sin(5*a+v*2)+.013*cos(8*a-v*7)+.006*sin(17*a))
        return end(a,d,.009+.0009*sin(a*7+v*3)+.002*sin(102*d+a*.1))
    def fibre(u,v):
        f=.18+.4*(.5+.5*sin(v*102+sin(v*28)*1.22))+.139*cos(7.14*v+.06*sin(u*tau))
        return mix('5b3822','a17c58',clamp(f))
    g.grid('Oak',56,44,bark,fibre,(.881,.383))
    for k in range(7):
        a=k*2.38+.138
        g.face('Oak',[end(a,.22+.31*abs(sin(k)),.013),end(a+.015,.978,.013),
                      end(a-.017,.978,.013)],'372720')
    g.tube('Iron',loop((0,0,-1.623),.275,Z,42),.014,'71563b',7,True)
    g.tube('Oak',[(0,0,-1.625),(0,0,-1.666),(0,0,-1.673)],[.087,.087,.079],'916339',8,cap=True)
    g.box('Planks',(0,0,-1.676),(.129,.015,.009),'b88b5c',.0,.367)
    save('Wheel',[g])

def drip(C,place):
    g=C.group('盐碓·接水与抛水')
    state=M.rand.getstate();M.rand.seed(713)
    # 对应每片木叶经过同一点的周期，材质沿抛物线推进水团。
    for i in range(72):
        theta=r(-1.014,1.173) if i<41 else r(.97,1.31) if i<63 else r(2.784,3.877)
        rad=r(3.279,3.633)
        y0=rad*sin(theta);x0=rad*cos(theta);z0=r(-.541,-.248)
        velx=r(.57,1.141)*sin(theta);vely=-.76*cos(theta);velz=r(-.733,-.167)
        life=(vely+sqrt(vely*vely+19.62*(3.212+y0)))/9.81
        thick=r(.022,.093) if i<41 or i>=63 else r(.057,.166)
        phase=(r(.21,.98)+theta*1.627)%1
        def node(u,v):
            t=sqrt(v)*life
            w=thick*(u-.5)*(1+v*1.07)
            return place(x0+t*velx+.031*sin(23*t+theta)+w,y0+t*vely-4.905*t*t,z0+velz*t+.023*sin(t*37+i)-w*.248)
        g.grid('Drizzle',3,16,node,(int(phase*255),r(136,245),r(162,243)),(1,1))
    for j in range(28):
        x0=r(.634,1.49)
        z0=r(-.53,-.38);v0=r(.2,1.45);vz=r(-1.865,-.634)
        w=r(.032,.146);vx=r(-.437,1.467)
        def node(u,v):
            t=.912*sqrt(v)
            return place(x0+vx*t+(u-.5)*w*(1+v)+.016*sin(t*17+j),3.25+v0*t-4.905*t*t,z0+vz*t+.22*v)
        g.grid('Drizzle',3,11,node,(r(0,255),168,189),(1,1))
    M.rand.setstate(state)

def storehouse_back(g,p,angle):
    # 小仓靠水一侧原来只有两面整墙。补出贴墙木排架和临河的窗，不把楼板悬在空中。
    edge=3.52+4.211*1.038-.092
    def bar(key,x,y,z,size,col):
        g.box(key,p(x,y,edge+z),size,col,angle,1.76)
    for k in range(7):
        x=(k-3)*2.28
        bar('Oak',x,3.134,.052,(.189,6.346,.22),'644535')
        if k%2==0:
            g.tube('Oak',[p(x,-4.416,edge-.31),p(x,.131,edge-.31)],[.191,.168],'584330',10,uvsize=1.972)
            bar('Beam',x,-.067,-1.231,(.286,.373,3.166),'694937')
            for sign in (-1,1):
                if abs(x+sign*1.971)>6.88:continue
                g.beam('Oak',p(x,-2.237,edge-.31),p(x+sign*1.971,-.09,edge-.31),.181,.216,'806044',1.931)
        if k==6:continue
        x+=1.14
        for j in (0,1):
            y=.133+j*3.124
            for n in range(8):
                u=x+.253*(n-3.5)
                bar('Deck',u,y+.415,.021,(.248,.784,.062),['836146','805c47','775238'][n%3])
            for h in (.826,2.33,2.865):
                bar('Beam',x,y+h,.061,(2.261,.102,.151),'74402b')
            if (j,k) in ((0,0),(1,1),(0,4),(1,5)):
                bar('Paper',x,y+1.566,.025,(1.677,1.409,.083),'c3783e' if j else 'eaa455')
                for i in range(9):
                    bar('Beam',x+.204*(i-4),y+1.566,.09,(.064 if i%4==0 else .032,1.419,.079),'593725')
                for h in (1.03,1.216,1.952,2.124):
                    bar('Beam',x,y+h,.092,(1.687,.041,.061),'5e3526')
            else:
                for i in range(6):
                    u=x+.282*(i-2.5)
                    bar('Planks',u,y+1.582,.044,(.275,1.425,.112),'765440' if (i+k)%2 else '775239')
                for h in (1.087,2.059):
                    bar('Oak',x,y+h,.126,(1.732,.07,.083),'6c4b34')
    for y in (-.019,3.118,6.104):
        bar('Beam',0,y,.057,(14.345,.264,.304),'774d36')
    y=3.445
    bar('Beam',0,y-.132,.319,(14.395,.144,.152),'674637')
    for i in range(32):
        x=(i-15.5)*.442
        g.beam('Oak',p(x,y+.102,edge-.2),p(x,y-.093,edge+.592),.086,.118,'755138',.844)
        for off in (-.112,.112):
            g.tube('Roof',[p(x+off,y+.164,edge-.211),p(x+off,y-.044,edge+.619)],
                   .034,'8a9299',6,cap=True)
    g.beam('Roof',p(-7.272,y+.083,edge-.197),p(7.272,y+.083,edge-.197),
           .262,.124,'59636b',2.134)
    g.quad('Roof',p(-7.28,y+.164,edge-.211),p(-7.28,y-.044,edge+.619),
           p(7.28,y-.044,edge+.619),p(7.28,y+.164,edge-.211),'838d95',1.762)

def mill(C):
    wheel(C)
    # 水车斜对石阶。槽口高于叶板扫过的圆柱，水帘落到前后轮辋之间。
    g=C.group('盐碓·支架和水槽');a=radians(51.3);origin=(14.63,3.108,20.72)
    def p(x,y,z=0):return add(origin,rot((x,y,z),a))
    def b(mat,pt,sz,c='96785e',uv=1.81):g.box(mat,p(*pt),sz,c,a,uv)
    def rod(pt,to,w=.19,h=.184,col='947050'):g.beam('Planks',p(*pt),p(*to),w,h,col,1.671)
    for z in (-1.143,1.143):
        b('Mortar',(0,-2.77,z),(1.621,2.03,.986),'aea89c',2.92)
        b('Slate',(0,-1.783,z),(1.781,.287,1.086),'9a9791')
        b('Oak',(0,-.937,z),(.487,1.632,.51),'997150')
        b('Planks',(0,-.398,z),(1.287,.243,.53),'9a7953')
        for side in (-1,1):
            rod((.601*side,-1.816,z),(0,-.164,z),.174,.202)
            b('Iron',(.303*side,-.343,z),(.081,.271,.536),'574439')
        for y in (-1.445,-.78):C.rope(g,p(0,y,z),.306,4,'81674e',.024)
    for x in (-4.46,4.488):
        # 外沿与柱脚不动。平台和石墩内沿退出十八厘米，避开整圈叶尖。
        pad=x+copysign(.09,x)
        b('Mortar',(pad,-2.437,1.382),(1.969,2.55,4.29),'9ea7a4',2.54)
        b('Planks',(pad,-1.089,1.382),(2.021,.212,4.42),'9d8162')
        b('Oak',(x,1.876,1.314),(.237,6.015,.238),'78593b')
        for z in (.113,2.618):
            b('Planks',(x,1.754,z),(.302,5.795,.282),'976d42')
            for y in (1.467,3.3,4.176):
                b('Oak',(x,y,z),(.46,.178,.448),'754733')
            rod((x,2.816,z),(x,4.127,z-1.476),.175)
        rod((x,4.231,-1.68),(x,4.231,3.128),.238,.261)
        if x<0:
            C.lantern(g,p(x,3.288,-1.346),.978,'ffbc63',.464)
            C.barrel(g,p(x,-1.022,-.14),.406,.953,1)
    rod((-4.973,4.267,1.261),(5.08,4.267,1.261),.343,.327)
    for x in (-4.442,-1.89,1.496,4.48):
        rod((x,4.476,-1.524),(x,4.51,2.174),.234,.243)
    C.roof(g,p(0,4.62,.941),10.844,5.312,1.148,a,1,'8c9aaa','735338')
    for x in (.46,1.551):
        rod((x,3.989,-.08),(x,4.463,6.304),.114,.483,'856749')
        rod((x,4.274,-.161),(x,4.692,6.306),.094,.128,'a98a6c')
    rod((1.006,3.733,-.159),(1.006,4.261,6.304),1.244,.127,'6d4637')
    # 引水沿木槽落在右上叶板。窄流先扑上轮缘，再顺着旋转中接水的叶斗向外抛。
    M.falls(C,p(1.012,3.89,.062),.779,1.053,a,.224,True)
    drip(C,p)
    
    g=C.group('盐碓·水线')
    # 不让水车基座的石墩像新砌的水泥台，接水线散落块石，板下覆一层藤条。
    import 埠头
    for x in (-4.49,4.52):
        for k in range(16):
            q=p(x+r(-.84,.891),r(-3.284,-2.573),r(-.969,.496))
            clump(g,q,r(.284,.76),2)
        for k in range(9):
            q=p(x+r(-.98,.966),-1.021,-.836)
            埠头.vine(g,q,r(.524,1.373),.513)
    for j in range(19):
        q=p(r(-4.67,4.703),4.459,-1.773)
        if j%4==1:埠头.vine(g,q,r(.237,1.0),.212)
    g=C.group('盐碓·小仓')
    崖楼.gallery(C,g,p(0,.133,3.52),a,6,4.211,2.28,2,5.18,1,'73422c',False)
    storehouse_back(g,p,a)
    for side in (-1,1):
        for i in range(14):
            x=side*r(4.8,7.1);z=r(1.77,4.728)
            clump(g,p(x,-2.929,z),r(.571,1.531),1)
        for j in range(6):
            C.sack(g,p(side*(5.512+.512*(j%2)),.178,2.982-j//2*.594),.28)
    # 下游闸口以三扇木闸收束河道。船行到桥下止画后才会抵近。
    g=C.group('下峡·堰闸')
    for x in (-2.1,5.247,12.75,20.23):
        g.box('Mortar',(x,1.516,73.37),(1.753,5.563,4.014),'979e9a',uvsize=3.836)
        g.box('Slate',(x,4.318,73.37),(2.017,.326,4.366),'969d9d')
        for z in (71.77,74.93):g.tube('Beam',[(x,4.42,z),(x,7.541,z)],.206,'744a37',9)
        C.lantern(g,(x,6.491,71.42),.931)
        if x<17:
            g.box('Planks',(x+3.68,.79,74.086),(6.324,5.12,.348),'785742',uvsize=3.22)
            for k in range(8):
                h=.42+k*.448
                g.box('Oak',(x+3.68,h,73.76),(6.899,.143,.324),'674534')
            M.falls(C,(x+3.654,3.38,73.434),6.84,3.76,0,1.96,True)
    C.roof(g,(8.983,7.252,73.45),25.77,6.146,1.395,0,0)

def gorge(C):
    M.rand.seed(730923)
    M.ranges(C,(2,0,27),.908)
    # 禾川从山口汇到盐行。两岸高差不同，屋檐之上依次是树梢、岩壁和穿行的云。
    import 层峦
    层峦.estuary(C)
    # 对岸靠水处以成片的苔岩托住水碓，盐行后半隐的仓房与转角露台相接。
    for row in range(3):
        g=C.group('悬壁·驳岸'+str(row))
        for i in range(44):
            z=-9+i*1.863+r(-.429,.531);x=23.47+3.5*cos((z-8)*.093)+row*.51
            y=r(-.213,.791)+row*.626
            if 13.17<z<27.94:x-=2.137
            k=r(.746,1.928)
            clump(g,(x,y,z),(k,k*.659,k*.971),1 if row==0 else 2)
            if i%2:scrub(g,(x,y+.476*k,z),r(.72,1.269),0)
            if i%5==0 and row==2:pine(g,(x,y+.384*k,z),r(3.11,5.533),r(-.536,.28),r(-.114,.319),1)
    g=C.group('山城·堰上路')
    崖楼.gallery(C,g,(17.88,4.267,54.113),1.974,5,4.1,2.392,1,5.2,0,'7d4029')
    崖楼.gallery(C,g,(-3.343,2.438,52.86),-1.15,4,3.878,2.64,2,4.076,0,'804633')
    for j in range(27):
        s=r(1.182,2.673);z=r(50.641,69);clump(g,(17.974+sin(z*.476),r(-.276,.977),z),s,1)
    # 出水岩坎与下段湿壁比落水宽，水从岩缝出来，跌到贴河的碎石上。
    g=C.group('下峡·跌水石坎')
    point=(26.841,17.31,61.568)
    M.scan(g,(29.84,7.917,62.276),(9.18,11.623,4.282),'Scarp1',-1.83,'a5abb4',-.128)
    for k in range(13):
        x=one([-1,1])*r(3.09,6.317)
        p=add(point,rot((x,r(-13.22,-.641),r(.87,2.24)),1.116))
        M.scan(g,p,(r(2.2,4.8),r(1.683,4.64),r(1.836,2.7)),'Shelf2',-1.83+r(-.288,.21),'999ea3',-.319)
    for i in range(14):
        p=add(point,rot((r(-3.87,4.63),r(-17.33,-16.829),r(-3.297,-1.98)),1.116))
        clump(g,p,r(.541,1.743),1)
    M.grove(g,g,171,1.47,.163,keys=("Scarp","Shelf"))
    M.falls(C,point,3.67,17.91,1.116,3.427)

def riverside(C):
    g=C.group('挑担街·货栈')
    # 消耗掉的铺地材料堆放在盐号的后墙。
    for i in range(16):
        z=r(10.63,14.8)
        C.crate(g,(r(-5.69,-4.83),.914,z),(.723,.596,.526),one(['947155','947457','916d53']),i%4==1)
    # 前景几条倒垂的藤和老树的侧梢，视线从枝下穿过。
    g=C.group('巷口·雨枝')
    for x,z in [(-5.07,15.812),(-4.93,25.541),(-3.679,36.553),(18.933,39.317),(24.16,9.52),(1.03,52.15)]:
        y=C.height(z) if x<3 else .56
        pine(g,(x,y-.442,z),r(6.638,9.217),r(-.573,.517),r(-1.48,.47),1)
    # 傍河的老藤沿墙面下垂，末端疏密不一。
    import 埠头
    for j in range(34):
        z=r(12.8,38.3);x=-4.239 if z<9.127 else -4.711
        埠头.vine(g,(x,C.height(z)+r(3.993,5.024),z),r(.556,1.786),.427)
