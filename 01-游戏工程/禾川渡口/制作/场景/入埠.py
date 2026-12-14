"""雨后禾川。贴水的纤道和盐行石阶从老树内侧分开，不改变阿衡所在的渡船。"""
from 坊 import *
import 雨山 as M, 埠头 as port
rng=random.Random(49632)
r=rng.uniform;one=rng.choice
slope=-.48
def porch(u,h,t):
    return add((-4.85,.89,1.75),rot((u,h,t),slope))
def stone(g,p,w,d,turn=0,c='93918b',high=.25):
    M.plate(g,p,w,d,turn,high,c=c,q=.063)
def salt_steps(C):
    g=C.group('盐行·靠山长阶')
    # 相邻踏面向内退半寸，中间磨低，立面收进门下的暗部。
    for i in range(19):
        height=(i+1)*.158;t=.43+.354*(i+.5)
        g.box('Mortar',porch(0,height*.5-.087,t),(2.45,height+.089,.36),'908e84',slope,1.68)
        cuts=[-1.23,r(-.734,.645),1.22]
        if i%3==0:cuts=[-1.23,-.614,.26,1.22]
        for u,v in zip(cuts,cuts[1:]):
            stone(g,porch((u+v)*.5,height+r(-.008,.004),t),v-u-.009,.364,slope+r(-.005,.005),
                  tint(one(['8e8982','99a1a7','938f87','7d8079']),r(.814,1.16)),.185)
        for k in range(6):
            x=one([-1,1])*r(.747,1.184)
            M.shard(g,porch(x,height-.003,t+r(.028,.173)),r(.009,.044))
        if i<12:
            stone(g,porch(1.283,height+.192,t),.321,.37,slope,tint('77847b',r(.6,1.2)),.39)
            if i%3==1:M.fern(g,porch(1.214,height+.109,t),r(.18,.41),0,4)
    # 头顶是从岩缝里伸出来的阔叶树，根部掩住临街墙脚，近处不再是光秃的方柱。
    toe=len(g.verts)
    for j,(x,h,z,w,y,d,a) in enumerate([(-5.517,1.03,-1.61,1.936,1.61,1.32,2.61),
             (-6.22,1.03,-.37,1.636,1.74,1.09,1.91),(-5.39,.871,-.537,1.14,.92,.924,1.08),
             (-6.799,1.206,1.568,1.227,1.71,1.14,1.24),(-7.926,2.213,2.68,1.637,1.676,1.929,1.69),
             (-9.251,3.02,4.91,2.446,2.154,1.9,1.231),(-11.262,3.006,6.216,2.611,2.127,1.943,1.88)]):
        M.scan(g,(x,h,z),(w,y,d),['Layer0','Shelf0','Layer1','Shelf1','Layer1','Scarp1','Shelf1'][j],a,'9ba78c',r(-.33,.44))
    for i in range(23):
        z=r(-4.5,6.3);p=(-3.939-max(0,z)*.735+r(-.46,.267),.869+max(0,z-1)*.38,z)
        M.clump(g,p,r(.308,.776),1)
        for j in range(3):M.fern(g,add(p,(r(.126,.438),r(.134,.573),r(-.32,.25))),r(.181,.626),j,4)
    M.scan(g,(-4.338,1.014,-.923),(1.037,.196,.81),'Root0',.63,'bcbfa3',-.234)
    M.scan(g,(-5.16,1.026,-.162),(1.093,.167,.736),'RootDark0',-.083,'bcb793',-.187)
    for j in range(23):
        z=2.82+j*.337
        x=-6.33-.528*z
        M.scan(g,(x,.772+.31*z,z),(.91,.77,.64),'Layer2',r(.91,1.62),'819073',r(-.3,.3))
    # 给楼梯和横穿的河街各留出一条完整的行人通路，石头只在道旁压边。
    for n in range(toe,len(g.verts)):
        u,h,t=rot(sub(g.verts[n],porch(0,0,0)),-slope)
        if t>=-1.776:
            w=clamp((t+1.776)/.52)
            hi=min(u,-1.097)+.063*max(0,u+1.097)
            g.verts[n]=porch(u+(hi-u)*w,h,t)
    for j in range(2):
        # 贴墙的矮石排给行人和摊贩留出两条不同宽度的通道。
        for i in range(7):
            p=porch(1.62,.532+.222*j,2.337+i*.539)
            stone(g,p,.537,.526,slope,tint('858980',r(.766,1.07)),.401)
    for i in range(3):
        p=porch(1.34,.97+.412*i,3.864+i*1.469)
        M.scan(g,p,(.477,.729,.932),'Layer1',1.377,'7f8c6a',-.123)
def hanging(g,fn,w,h,cloth,seed):
    # 挂布在四个受力点收褶，边缘的缺口和碎线使用同一条布边。
    def f(u,v):
        rag=.041*max(0,sin(57*u+seed))**6+.093*max(0,cos(19*u-seed))**17
        return fn((u-.5)*w+.037*sin(4*v+u*2)*v,-v*(h-rag-.056*cos(5*u+seed))-.056*(1-v)*abs(sin(3*pi*u)),
                  -.039*sin(u*23+v*3+seed)-.104*v*sin(v*2+u*6+seed)-.146*v)
    g.grid('Flag',48,11,f,lambda u,v:tint(cloth,(.82+.147*abs(sin(32*u+v*3))+.086*cos(u*7+seed))*(1-.367*v**7)),(2,3))
    for j in range(10):
        p=f(r(.04,.96),1)
        g.tube('Flag',[p,add(p,(.015,-r(.019,.132),-.012))],[.009,.002],cloth,3)
def hall(C):
    g=C.group('盐行·上堂和穿廊')
    V=porch
    def b(x,h,t,w,y,d,c='795033',mat='Beam',uv=1.974):
        g.box(mat,V(x,h,t),(w,y,d),c,slope,uv,offset=(r(0,1),r(0,1)))
    def beam(p,q,width=.079,clr='966846',ht=None):
        g.beam('Oak',V(*p),V(*q),width,ht,clr,1.823)
    def jamb(x,h,t,s=1):
        b(x,h+.142*s,t,.364*s,.292*s,.389*s,'a59c87','Block')
        g.tube('Planks',[V(x,h+.181*s,t),V(x,h+3.156*s,t)],[.134*s,.116*s],'966541',11,uvsize=1.237)
        for y in [.319,.403,2.68,2.77]:
            g.tube('Beam',[V(x,h+y*s,t),V(x,h+(y+.071)*s,t)],.151*s,'604433',10)
        for n in range(3):
            b(x,h+(2.741+n*.109)*s,t-(.072+n*.086)*s,(.398+n*.431)*s,.108*s,(.46+n*.25)*s,'926244')
            beam((x,h+2.471*s,t),(x,h+2.927*s,t-.641*s),.099,'815437')
    b(-.17,1.42,10.21,8.8,3.004,6.113,'766c5a','Mortar',3.677)
    b(.153,4.514,13.12,9.16,3.174,.821,'674735','Planks')
    b(1.06,5.929,9.45,10.185,.312,6.922,'856542','Oak')
    for i in range(19):
        t=7.178+i*.164
        b(.07,2.966,t,8.436,.079,.159,one(['976548','a3876c','76604f']),'Planks')
    for x in [-3.83,-1.9,1.85,4.287]:
        jamb(x,3.013,7.67)
        beam((x,5.846,9.9),(x,5.846,6.32),.184,'967354',.224)
    for x in [-3.82,-2.34,-1.12,1.21,2.49,3.58,4.487]:
        b(x,4.41,9.877,.167,2.875,.191,'967659')
    for x in [-3.03,-1.711,1.92,3.053,4.03]:
        b(x,4.619,9.792,1.09,1.86,.056,'b88142','Paper')
        for n in range(9):b(x-.515+n*.129,4.61,9.735,.041,1.964,.074,'60412c')
        for n in range(7):b(x,3.718+n*.279,9.699,1.154,.041,.069,'8b5f3e')
    # 转角处留一扇敞门。灯挂在门后，投光面错开窗格，能看见往仓里走的人。
    for z in [9.954,10.687,11.43,12.172]:
        b(.032,2.948,z,4.857,.114,.73,'755135','Planks')
        for x in (-1.366,1.367):b(x,4.318,z,.146,2.793,.209,'78573c')
    for x in [-.844,.146,1.09]:
        b(x,4.431,12.598,.947,2.328,.09,'ca8941','Paper')
        for j in range(7):b(x-.434+j*.146,4.519,12.496,.039,2.483,.099,'6d4637')
    for j in range(6):b(.053,3.289+j*.41,12.448,3.465,.062,.117,'805141')
    b(.03,5.431,9.811,2.166,.21,.172,'724938')
    for s in (-1,1):
        b(s*.953,4.194,10.466,.061,2.363,1.698,'78513c','Planks')
        for h in [3.175,3.74,4.866,5.163]:b(s*.894,h,10.526,.082,.073,1.665,'76513d')
        C.lantern(g,V(s*.663,5.003,10.652),.667,'ffae41',.497)
        C.lantern(g,V(s*1.117,5.047,8.838),.529,'ffb157',.354)
    for j in range(14):
        x=r(-3.52,-2.241);t=r(7.42,9.58)
        C.sack(g,V(x,3+.439*int(j/6),t),.289)
    for j in range(2):
        C.barrel(g,V(1.899,3,8.256+j*.662),.301,.745)
    # 盐行核账的长案。算盘和秤盘都在向街开的一扇窗后面。
    b(2.885,4.063,5.127,1.958,.079,.552,'c1996f')
    b(2.888,4.279,5.633,1.928,.755,.063,'622d21','Planks')
    C.lantern(g,V(2.299,4.427,4.981),.422,'ff9a31',.156)
    for j in range(7):
        b(3.103,4.107+j*.026,5.052,.281,.023,.197,one(['b1a37e','ceab79','70472d']))
    for u in [1.704,3.831,5.556]:
        for dd in [.414,.266,.088]:
            b(u,5.823-dd,4.581+dd,.33+dd,.122,.714-dd,'905d3d')
    # 台口铺开水切和瓦陇，红幌垂在挑梁上。
    for k in range(23):
        u=1.274+k*.202
        beam((u,5.89,4.739),(u,6.017,3.559),.079,'bf8459',.138)
        g.tube('Roof',[V(u,6.085,3.588),V(u,6.19,4.137)],.099,'695a4d',9,cap=True)
        g.tube('Bark',[V(u,3.03,4.073),V(u,3.251,4.65)],.042,'946842',7,cap=True)
    for x in (-1.474,1.447,3.892,-3.677):
        C.lantern(g,V(x,5.129,7.285),r(.721,1.023),'ffbe6c',.426)
    # 正面向河，左边为楼梯入口，右边下层开着盐柜。屋面和二楼都真正越过挑梁。
    C.roof(g,V(.18,6.073,9.965),11.023,7.937,2.111,slope,1,'898d93','8e7156')
    for j in range(36):
        x=-4.61+j*.267
        for z0 in [6.253,7.16]:
            beam((x,5.946,z0),(x,6.321,z0+1.29),.075,'986f43')
    for y in [3.263,3.881]:
        for x in [-2.889,3.051]:b(x,y,7.315,2.096,.077,.103)
    for m0 in (-3.865,1.942):
        for n in range(12):b(m0+n*.173,3.481,7.318,.042,.804,.049)
    for k in range(2):
        b(3.595,3.921+k*.124,8.578,1.262,.096,.761)
    C.lantern(g,V(3.498,4.267,8.531),.411,'ff8d36',.219)
    # 伸到街侧的加建小铺，底下是盐，二层是核账的窗。
    b(3.61,1.473,6.947,3.927,3.036,.49,'4f392b','Planks')
    b(3.916,3.056,6.061,4.443,.247,3.423,'987a54','Oak')
    b(3.633,4.567,6.994,3.668,2.903,.319,'503b27','Planks')
    for u in [1.79,3.877,5.591]:
        for hh in [0,3.067]:jamb(u,hh,4.931,.969)
    for u in [4.827]:
        b(u,4.584,5.391,1.12,1.81,.114,'ca8a4b','Paper')
        for j in range(9):b(u-.55+.135*j,4.57,5.269,.044,1.901,.074)
        for j in range(7):b(u,3.701+.282*j,5.254,1.182,.043,.072)
    for s in range(4):
        b(3.58,3.127+.156*s,5.208,3.951,.065,.07)
    for i in range(19):b(1.911+i*.187,3.339,5.229,.044,.649,.059)
    C.roof(g,V(3.812,6.095,6.862),5.492,5.927,1.854,slope,1,'757e83')
    # 瓦头沿受雨的单披檐下折，下面能看到错开的杉木椽。
    def edge(u,v):
        return V(1.296+4.536*u,3.192+.752*v+.23*(2*u-1)**6,3.969+1.827*v)
    g.grid('Roof',32,7,edge,'a5a7a4',(2.711,1.29))
    for j in range(27):
        u=j/26
        g.tube('Roof',[edge(u,i/4) for i in range(5)],.047,'888a87',6,cap=True)
        if j%2==0:g.beam('Planks',add(edge(u,0),(0,-.103,0)),add(edge(u,1),(0,-.104,0)),.076,.115,'bc8753')
    g.tube('Beam',[add(edge(j/20,0),(0,-.105,0))for j in range(21)],.095,'755637',7)
    for j,u in enumerate([1.818,3.147,4.483]):
        hanging(g,lambda x,h,z:V(u+x,3.047+h,4.072+z),[.776,1.013,.892][j],[1.19,1.37,.94][j],
                ['973621','913225','722920'][j],j*13+2)
    for u in (1.466,2.624,4.144,5.574):
        C.lantern(g,V(u,2.394,4.508),r(.676,.853),'ffba6d',.38)
    for x in [2.136,2.768,3.384]:
        for y in range(3):C.sack(g,V(x,.647*y,5.71+.056*y),.328)
    b(4.36,.555,5.54,2.109,1.108,.835,'886340','Planks')
    for k in range(96):
        u,v=r(-.91,.91),r(-.342,.342)
        ht=.419*max(.0,1-abs(u)*.94-abs(v)*1.417)
        s=r(.061,.139)
        g.ball('Salt',V(4.3+u,1.11+ht,5.48+v),(s,s*.724,s*.849),one(['ded9cc','fff2d9','e0d9cd']),7,4)

def elm(C):
    # 河湾的老榆，横枝低于屋脊，掩掉左上角的一小片天空。每个枝端的叶序沿细枝两侧交错。
    g=C.group('榆阴·临水盘根')
    trunk=[(-4.73,.295,-.91),(-4.49,1.34,-.74),(-4.601,2.485,-.71),(-4.253,3.237,-.64),
           (-3.886,4.207,-.137),(-3.218,4.865,-.38),(-2.62,5.498,-.497),(-2.411,6.108,-.859)]
    M.pine_arm(g,trunk,.708,'8f805d',6)
    for j in range(13):
        a=j*2.4;side=cos(a);along=sin(a)
        M.pine_arm(g,[trunk[2],add(trunk[1],(.42*side,.291,.33*along)),(-4.481+side*.73,1.337,-.71+along*.543),
                    (-4.49+side*1.18,1.056,-.678+.89*along),(-4.61+1.76*side,.794,-.71+1.37*along)],r(.121,.244),'8b7255',4,True)
    def shoot(p,vec,n,scale):
        end=add(p,vec)
        mid=add(lerp(p,end,.533),(r(-.112,.106)*scale,.104*scale,r(-.119,.128)*scale))
        g.tube('Pine',[p,mid,end],[.031*scale,.019*scale,.009*scale],'70513c',6,uvsize=.341)
        for j in range(n):
            tip=add(lerp(mid,end,r(.06,1)),(r(-.473,.379)*scale,r(-.4,.318)*scale,r(-.446,.412)*scale))
            foot=lerp(p,mid,.732+.266*j/n)
            bend=add(lerp(foot,tip,.573),(0,.071*scale,0))
            g.tube('Bark',[foot,bend,tip],[.0097*scale,.0073*scale,.0032*scale],'865c36',4)
            for z in range(9):
                a=2.392*z+.03*j;u=sin(a);v=cos(a)
                start=lerp(bend,tip,z/8)
                rim=unit((u,r(-.48,.32),v))
                length=r(.086,.206)*scale
                d=m(unit(add(m(rim,.583),(0,r(-1.22,.56),0))),length)
                side=unit(cross(d,rim if abs(d[1])>.083 else Y))
                c=tint(one(['94944b','778444','90a354','a4a74e','708742','977238']),r(.71,1.293))
                # 有叶柄、主脉和弯曲的叶面，避免成排的方片。
                stem=add(start,m(d,.13));toe=add(start,d)
                centre=add(lerp(stem,toe,.518),m(Y,length*.146))
                st=len(g.verts)
                for i,width in enumerate((.006,.192,.224,.134,.003)):
                    at=lerp(stem,centre,i/2) if i<=2 else lerp(centre,toe,(i-2)/2)
                    for w in (-1,0,1):
                        k=add(at,m(side,width*length*w))
                        g.point(add(k,m(Y,-abs(w)*width*.434*length)),(.261+.061*w,.643+i*.061),tint(c,1.21 if w==0 else .826))
                g.connect('Elm',st,2,4)
    for arm,base in [([trunk[3],(-3.442,4.231,-.871),(-2.414,4.608,-.789),(-1.48,4.639,-.617),(-.478,4.844,-.616),(.402,5.162,-.141),(.886,5.488,.34)],.251),
             ([trunk[3],(-4.81,4.241,.29),(-4.672,5.631,1.328),(-4.415,6.522,2.816),(-3.414,6.29,4.413)],.326),
             ([trunk[4],(-3.711,5.347,1.354),(-2.465,5.641,2.14),(-1.784,5.483,3.37),(-1.177,5.823,4.35)],.211),
             ([trunk[5],(-2.927,5.617,-1.514),(-2.211,6.782,-2.341),(-1.395,6.896,-2.432)],.233)]:
        M.pine_arm(g,arm,base,'8b805c',4,True)
        for i in range(1,len(arm)):
            p=arm[i]
            for k in range(4):
                a=k*1.48+r(-.34,.31)
                vec=(r(.37,.85)*cos(a),r(-.338,.46),r(.451,.792)*sin(a))
                shoot(lerp(arm[i-1],p,r(.29,.998)),vec,rng.randint(3,7),r(.762,1.136))
    for j in range(11):
        p=trunk[rng.randrange(1,4)]
        M.fern(g,add(p,(r(.27,.361),r(-.267,.21),r(-.19,.26))),r(.227,.486),2,6)

    # 树根与枝冠分别让出挑夫通道和仰望廊檐的天光。
    g.verts=[(x-.827-.127*clamp((4.32-y)/3),y+.159*clamp((y-1.3)/2),z) for x,y,z in g.verts]

def cargo(C):
    g=C.boat(True);g.name='交缆·短篷盐船'
    a=.125;org=(2.81,.04,3.408)
    def point(p):return add(org,rot(m(p,.877),a))
    g.verts=[point(p)for p in g.verts];g.norm=[rot(n,a)for n in g.norm]
    C.allparts.append(g)
    # 小船上挂黄灯，九号客船依旧在前方的木跳板外。
    for i in range(3):
        C.sack(g,point((.446,.627,-3.658+i*.537)),.282)
    p=point((-.624,2.028,-1.439))
    C.lantern(g,p,.751,'ffb558',.312)
    g.tube('Beam',[point((-.75,2.393,-1.609)),point((-.75,2.378,-1.046))],.042,'885331',6)
    # 舱口的竹帘只放下一半。窗前一根细缆正在递进船工手心。
    g.box('Planks',point((.01,1.257,-.314)),(2.403,1.19,.058),'70503b',a,1.72)
    g.box('Paper',point((.26,1.574,-.39)),(1.431,.67,.071),'b67745',a)
    for j in range(12):
        x=-.639+.166*j
        g.box('Beam',point((x,1.551,-.46)),(.043,.91,.045),'633a27',a)
    for h in [.967,1.249,1.74,2.016]:
        g.box('Planks',point((0,h,-.491)),(2.31,.067,.062),'926645',a)
    for k in range(17):
        h=2.389-.022*k
        g.tube('Bark',[point((-.87,h,-1.319)),point((.053,h-.026,-1.258)),point((.928,h,-1.346))],.012,one(['8b5d3d','75523d','be8d61']),5)
    for x in [-.803,.676,0]:
        g.tube('Cord',[point((x,2.512,-1.352)),point((x,1.996,-1.351))],.012,'86684a',5)
    g.tube('Cord',crv([(.359,1.25,2.023),(1.082,1.025,1.722),(1.375,1.036,1.296),(1.495,.861,1.19),(1.548,.573,.761),(1.853,.579,.143)],5),.037,'bd4d2f',8)
    g=C.group('乌篷·泊缆')
    p=(C.bank(2.03)+.067,1.426,2.03);q=point((-1.226,1.018,-2.472))
    g.tube('Planks',[(p[0],-.356,p[2]),p,add(p,(.015,.156,-.019))],[.196,.148,.153],'b09b7c',14,cap=True,uvsize=1.056)
    C.rope(g,add(p,(0,-.219,0)),.168,5,'a63724',.048)
    for j in range(3):
        a0=j*2.09
        track=[]
        for i in range(39):
            t=i/38
            track.append(add(lerp(p,q,t),(0,-.135*sin(pi*t)+.012*sin(a0+t*47)-.061,.012*cos(a0+t*47))))
        g.tube('Cord',track,.016,'b4432a',5)
    for i in range(6):
        end=add(p,(r(-.397,.054),-.548,r(-.203,.1)))
        g.tube('Flag',crv([add(p,(-.117,-.14,-.063)),add(p,(-.274,-.236,-.109)),lerp(p,end,.763),end],3),.018,'b7382c',5)
    for k in range(3):
        x=C.bank(3.76+k*3.782)-.45
        z=3.76+k*3.782
        g.tube('Iron',loop((x,.986,z),.094,X,21),.023,'594b37',6,True)
        g.tube('Iron',loop((x,.904,z),.072,Z,19),.023,'5b4835',6,True)
        stone(g,(x,.909,z),.249,.312,r(.342,.454),'5b605c',.066)
    # 连续盘绕成椭圆，松散的一端回到缆桩根部。
    coil=[]
    for j in range(173):
        a=j*.237;rad=.443-.00163*j
        coil.append((-.449+rad*cos(a),.937+.00034*j+.0089*sin(6*a),2.673+.724*rad*sin(a)+.043*cos(2*a)))
    g.tube('Cord',crv([add(p,(0,-.127,0)),(-.147,.959,2.231),(-.04,.946,2.493),coil[0]],4)+coil[1:],.029,'c7b188',7,uvsize=.238)

def umbrella(g,p,R=.789,a=.1):
    # 湿油纸沿每道竹骨微微下垂。
    def v(t,u):
        t=t*tau
        h=.266*(1-u*u)-.036*(.5+.5*cos(t*24))*u*u
        return add(p,(cos(t)*R*u,h+.08*cos(t)*u,sin(t)*R*u))
    g.grid('Sack',96,6,v,lambda t,u:tint('d8b473',(.81+.113*cos(24*t*tau)+.097*cos(18*t))*(.93 if u>.89 else 1)),(5,2))
    for i in range(24):
        k=i/24
        g.tube('Bark',[add(v(k,j/4),(0,-.014,0))for j in range(5)],.009,'765432',4)
        g.beam('Bark',add(p,(0,-.174,0)),v(k,.61),.012,c='a1784a')
    for v0 in (.957,1):
        g.tube('Beam',[v(j/96,v0)for j in range(97)],.012,'573725',5,True)
    g.tube('Planks',[add(p,(0,-.976,0)),add(p,(0,.323,0))],.021,'98643b',7,cap=True)
    g.ball('Iron',add(p,(0,.321,0)),(.05,.066,.05),'564334',9,5)

def shoulder(g,p,yaw):
    def q(x,y,z):return add(p,rot((x,y,z),yaw))
    g.tube('Beam',[q(-1.114+j*.10127,1.434-.077*((j-11)/11)**2,-.062)for j in range(23)],.033,'a78158',6,uvsize=.423)
    for side in (-1,1):
        x=side*.848
        port.basket(g,q(x,.351,-.043),.249,.478)
        for j in (-1,1):
            g.tube('Cord',[q(x+j*.195,.829,-.126),q(x,1.437,-.07),q(x-j*.087,.829,.135)],.011,'b08b59',5)
def stalls(C):
    g=C.group('盖头·鱼摊油布')
    # 低篷下看得见鱼货、夹在竹筐间的油灯和卸下来的木担。
    def cover(u,v):
        return (-5.391+2.611*u,3.135+.547*(1-u)-.245*sin(v*pi)+.088*cos(6*u+v)+.034*cos(33*v+2*u),4.632+3.475*v)
    g.grid('Sack',21,39,cover,lambda u,v:tint('c8ad88',.673+.193*cos(42*v+u*.31)+.189*sin(9*u+14*v)),(4,3))
    for side in (0,1):
        q=cover(1,side)
        g.tube('Pine',[(q[0],.854,q[2]),add(q,(0,.174,0))],.042,'997057',9,cap=True)
        C.rope(g,add(q,(0,-.066,0)),.052,4,'ba945c',.018)
        g.beam('Oak',cover(0,side),q,.061,c='ab8663')
    for k in (.013,.32,.68,.992):
        g.tube('Cord',[add(cover(u/15,k),(0,.019,0))for u in range(16)],.012,'795739',5)
    g.tube('Oak',[cover(1,j/20)for j in range(21)],.048,'977857',7)
    for i in range(71):
        q=cover(1,i/70)
        g.tube('Cord',[q,add(q,(r(.016,.051),r(-.127,-.046),.03))],[.012,.002],'ae8f66',4)
    p=(-3.597,1.934,5.806)
    C.lantern(g,add(p,(.117,.155,0)),.483,'ffb452',.179)
    g.tube('Beam',[add(p,(.117,.378,0)),add(p,(.117,1.115,0))],.014,'654429',5)
    for i,(x,z,w,h) in enumerate([(-3.399,4.219,.371,.746),(-3.396,5.021,.254,.551),(-3.492,4.817,.193,.599),(-3.929,4.127,.252,.486)]):
        port.basket(g,(x,.896,z),w,h,i%2)
    for k in range(6):
        port.fish(g,(-3.956+r(-.072,.087),2.049,4.984+k*.081),r(-.76,.43),r(.352,.583))
    # 行人手里的物件单独分组。空街风景镜头撤下演员时一同撤下雨伞和挑担。
    hand=C.group('行人·雨伞与挑担')
    umbrella(hand,(-.014,2.728,11.287),.798)
    umbrella(hand,(1.75,6.14,42.222),.821)
    # 送盐脚夫靠石级上行，赶船的人挤在行栈和桥市之间。
    shoulder(hand,porch(.781,8*.158,3.082),slope)
    shoulder(hand,(-2.059,.89,18.083),.03)
    for i in range(9):
        a=one([-1,1])*r(.31,1.083)
        p=porch((3.51 if a>0 else -2.89)+a,3.004,8.177+r(-.351,.682))
        C.sack(g,p,r(.237,.311))
    # 湿石路肩，用小块缺口和紧贴地面的细草遮掉长直轮廓。
    for j in range(39):
        z=r(3.15,17.2);x=C.bank(z)+r(-.103,.107)
        if j%4==0:M.fern(g,(x,.819,z),r(.122,.328),2,4)
        if j%3==0:
            M.clump(g,(x,.513,z),(r(.204,.381),r(.181,.35),r(.313,.624)),2,r(0,1.67),'789065')
def build(C):
    M.rand.seed(52377)
    salt_steps(C);hall(C);stalls(C);cargo(C);elm(C)
