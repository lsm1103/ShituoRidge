"""听松楼、偏殿、洞前吊脚栈房的檐下木作。米制，横轴顺开间，负纵深面向外廊。
在山路与原建筑生成完毕、环境遮蔽烘焙之前调用 build(C, M, A, B)。
"""
from collections import defaultdict
from math import sin, cos, pi, tau, exp
from random import Random

import numpy as np
import 茶案
from 坊 import X, Y, Z, add, sub, rot, unit, loop, crv, tint, mix, clamp

H = 3.124
# 与狮驼岭.teahouse 各开间、柱网和墙体的基准一致。楼下中央木门及洞门保持原状。
HOUSES = (
    ('听松楼·外廊', (35.356, 11.021, 72.73), 1.42, 5, 2.313, 4.43, 2),
    ('听松楼·偏殿', (43.16, 10.46, 66.61), .56, 3, 2.22, 4.205, 1),
    ('洞前·吊脚栈房', (25.592, 11.314, 81.712), -.376, 3, 2.03, 3.77, 1),
)
# 每扇的透光色和开度。低照度房间的窗纸仍应显出微弱的暖灰层次。
WINDOWS = (
    (('56463b', 'b27746', None, 'ffb365', 'db964d'),
     ('342e28', '6e5239', '8b5a33', 'c58043', '5c4939')),
    (('533828', None, '895b39'),),
    (('dd934b', None, '754933'),),
)
OPEN = ({(0, 3), (1, 3)}, set(), {(0, 2)})
# 各层原有灯位从左到右，横移、悬高、灯体大小、灯芯亮度、灯罩色。
LAMPS = (
    (((1.49,2.21,.82,.54,'ff9e45'),(-.51,2.245,.825,.61,'ffa749'),(-.691,2.16,.93,.86,'ffbf69')),
     ((.24,2.19,.81,.22,'ef7836'),(.32,2.08,.88,.61,'ff8d3e'),(.19,2.27,.92,.78,'ffad51'))),
    (((.11,2.12,.81,.43,'ff9a3a'),(-.04,2.23,.77,.18,'ee8133')),),
    (((.18,2.18,.75,.26,'ff9646'),(.47,2.11,.74,.50,'ffad58')),),
)


class House:
    def __init__(self,C,index):
        self.C=C
        self.index=index
        self.name,self.p,self.a,self.n,self.bay,self.d,self.floors=HOUSES[index]
        self.w=self.n*self.bay
        self.source=next(g for g in C.allparts if g.name==self.name)
        self.rng=Random(9821+index*2029)
        self.r=self.rng.uniform
        self.pick=self.rng.choice
        self.g=C.group(('檐下·茶楼门面','檐下·偏殿门面','檐下·吊脚栈房')[index])

    def q(self,x,y,z):
        return add(self.p,rot((x,y,z),self.a))

    def x(self,bay):
        return self.bay*(bay+.5-self.n*.5)

    def box(self,key,p,dimensions,c='916f53',uv=1.78,angle=0,skip=()):
        self.g.box(key,self.q(*p),dimensions,c,self.a+angle,uv,skip=skip,offset=(self.r(.01,.94),self.r(.01,.86)))

    def stick(self,p,b,w,c='95714f',h=None,key='Beam',uv=1.71):
        self.g.beam(key,self.q(*p),self.q(*b),w,h,c,uv)

    def tube(self,mat,points,r,c,segments=6,cap=False,uv=.48):
        self.g.tube(mat,[self.q(*p) for p in points],r,c,segments,uvsize=uv,cap=cap)

    def ring(self,key,p,r,w,c,axis=Y,n=12,sides=4):
        self.g.tube(key,loop(self.q(*p),r,rot(axis,self.a),n),w,c,sides,True)

    def profile(self,mat,p,shape,c,n=12,scale=1.,uv=(1,1)):
        x,y,z=p
        self.g.loft(mat,[(*self.q(x,y+h*scale,z),radius*scale,radius*scale) for h,radius in shape],c,n,uvsize=uv)

    def adjust_light(self,old,new,k):
        """只移动此楼原本的灯，不影响路边和洞门的照明。"""
        o=self.q(*old)
        for j,source in enumerate(self.C.lights):
            if all(abs(x-y)<1.e-5 for x,y in zip(o,source[:3])):
                self.C.lights[j]=(*self.q(*new),k)
                return
        raise ValueError(f'{self.name} 缺少局部灯位 {old}')

    def refit(self):
        """拆掉原有齐高的亮片、短裙与笼灯。保留承重框架与门，给柜架留出真实进深。"""
        removed=self.curve_roofs()
        g=self.source
        P=np.asarray(g.verts)-self.p
        ca,sa=cos(self.a),sin(self.a)
        x,y,z=P[:,0]*ca-P[:,2]*sa,P[:,1],P[:,0]*sa+P[:,2]*ca
        marked=defaultdict(lambda: np.zeros(len(x),bool))
        def mask(keys,v):
            for key in keys.split():marked[key]|=v

        # 旧的横向布幅和同一条下缘绳，改作少量分开的、缺角的旧招布。
        mask('Flag Cord',(abs(x)<self.w/2+.05)&(y>H*self.floors-.81)&(z<-2.43)&(z>-2.91))
        for floor in range(self.floors):
            h=y-H*floor
            if any(j==floor for j,_ in OPEN[self.index]):
                # 原背墙是分面立方体，只把朝廊的四个点退后，侧墙与后墙维持不变。
                faces=np.unique(g.tri['Wall'])
                front=np.asarray([g.norm[v] for v in faces])@rot((0,0,-1),self.a)
                plane=faces[(front>.99)&(abs(z[faces]-(.038*self.d+.092))<.001)&(abs(h[faces]-1.53)<1.54)]
                if len(plane)!=4:raise ValueError(self.name+' 墙面基准已变动')
                for v in plane:g.verts[v]=self.q(x[v],y[v],2.37)
            for i,shade in enumerate(WINDOWS[self.index][floor]):
                if shade is None:continue
                a=self.x(i)
                # 只替换窗格、紧贴其后的封板和下裙板。穿过多开间的通枋保留。
                mask('Paper Iron Deck Beam CanopyRed',(abs(x-a)<self.bay*.5-.01)&
                     (h>.12)&(h<2.82)&(z>-.225)&(z<.14))
                if (i+floor)%2==0:
                    self.adjust_light((a,H*floor+1.34,-.29),(a,H*floor+1.48,.02),
                                      (.21 if self.index==2 else .31)*int(shade[:2],16)/192)
                if self.index==0 and (floor,i)==(0,3):
                    # 茶摊的前栏腾开，只撤该开间内原有的一只散盐桶。
                    mask('Beam CanopyRed',(abs(x-a)<self.bay*.5+.002)&(h>.025)&(h<.95)&(abs(z+1.78)<.08))
                    mask('Beam Deck Salt',(abs(x-a+.375)<.355)&(abs(z+.735)<.355)&(h>=-.001)&(h<1.006))
            # 旧柱身只有首尾两圈。换成局部剥漆和收分的多段柱，柱头斗口仍用原件。
            radial=np.hypot((x+self.w*.5+self.bay*.5)%self.bay-self.bay*.5,z+1.632)
            # 两处弯道挨着原柱，沿用原件，挑梁不再向路面加长。
            clear=(x>-self.w*.5+.58 if self.index==0 else x<self.w*.5-.58 if self.index==2 else True)
            mask('CanopyRed',clear&(abs(x)<self.w*.5+.14)&(radial<.116)&(radial>.102)&
                 ((abs(h-.092)<.0001)|(abs(h-(H-.207))<.0001)))
            for i,lamp in enumerate(LAMPS[self.index][floor]):
                a=-self.w*.5+2*i*self.bay+.215
                dx,h1,s,glow,col=lamp
                mask('Flame Flag Beam Cord Gold',(abs(x-a)<.149)&(abs(z+2.114)<.149)&(h>1.665)&(h<2.672))
                self.adjust_light((a,H*floor+2.098,-2.114),(a+dx,H*floor+h1,-2.05),s*glow*.79)
        # 侧窗靠山比面向街道的窗暗。通过四角色差让相邻房间的照明各自独立。
        for v in set(g.tri.get('Paper',())):
            if abs(x[v])<self.w*.5 or z[v]<.15:continue
            side=int(x[v]>0)
            f=int(y[v]/H)
            u=int(z[v]>self.d*.5)
            strength=(.61,.28,.35,.73)[(2*u+side+f+self.index)%4]
            g.col[v]=(*tint('dc9b57',strength*(1.17-.14*(y[v]%H))),255)
        if not self.index:
            self.cargo=茶案.stock(self,x,y,z,mask)
        self.trim(g,marked,removed)

    @staticmethod
    def trim(g,marked,removed=None):
        # 按三角形整片移除并压紧索引，防止废点进入碰撞网格和遮蔽烘焙。
        keep=np.zeros(len(g.verts),bool)
        for mat,tr in tuple(g.tri.items()):
            t=np.asarray(tr,np.int32).reshape(-1,3)
            if mat in marked:t=t[~marked[mat][t].all(axis=1)]
            if removed is not None:t=t[~removed[t].all(axis=1)]
            keep[t]=True
            if len(t):g.tri[mat]=t.ravel()
            else:del g.tri[mat]
        idx=np.cumsum(keep,dtype=np.int32)-1
        for key,tr in g.tri.items():g.tri[key]=idx[tr].tolist()
        for field in ['verts','norm','uv','col']:
            data=getattr(g,field)
            setattr(g,field,[data[i] for i in np.flatnonzero(keep)])

    def lattice(self,center,width,height,angle,grade=1):
        """以扇心为基准。窗纸在内侧，榫框与挑开的扇面有独立厚度。"""
        x,y,z=center
        def bar(dx,dy,w,h,depth,c,off=0):
            u,v,t=rot((dx,dy,off),angle)
            self.box('Beam',(x+u,y+v,z+t),(w,h,depth),c,1.31,angle)
        for side in (-1,1):
            bar(side*(width*.5-.019),0,.039,height,.077,'9e7052')
            bar(0,side*(height*.5-.028),width,.056,.074,'a5805c')
        n=3 if width<.57 else 4
        for k in range(1,n):
            bar(width*(k/n-.5),0,.024,height-.101,.042,'835a3e')
        for side in (-1,1):
            bar(0,side*(height*.5-.296),width-.05,.037,.056,'ab835b')
            if grade:
                bar(0,side*(height*.5-.145),width-.05,.022,.035,'895d43')
                # 交错小回纹，保留中间较大的透光区。
                for k in range(n):
                    bar((k+.5-n*.5)*width/n,side*(height*.5-(.216 if k%2 else .104)),.019,
                        .135 if k%2 else .087,.032,'ac7651')
        if grade==2:
            for s in (-1,1):
                bar(s*width*.237,.035,.025,.172,.05,'956744')
                bar(s*width*.237,.035,.121,.028,.05,'956744')

    def paper(self,p,w,h,colour,phase):
        x,y,z=p
        def colour_at(u,v):
            hotspot=exp(-4.2*(u-.26-.16*sin(phase))**2-9*(v-.36)**2)
            shade=.376+.68*hotspot+.083*sin(14*u+phase)*cos(10*v+phase)
            shade*=1-.26*exp(-65*(u-.14-v*.32)**2)
            return tint(colour,shade)
        self.g.grid('Paper',10,7,lambda u,v:self.q(x+(u-.5)*w,y+(.5-v)*h,z),colour_at)

    def window(self,j,i,c):
        x=self.x(i);y=j*H;w=self.bay-.215;active=(j,i) in OPEN[self.index]
        counter=(self.index,j,i)==(0,0,3)
        if not counter:
            # 未上漆的下裙板和过梁。窗台伸出墙面，切断连片高光。
            for k in range(8):
                self.box('Planks',(x+(k-3.5)*w/8,y+.541,.026),(w/8-.007,.673,.106),
                         tint('98765c',self.r(.72,1.11)),1.82,skip=(2,-2,3))
            self.box('Oak',(x,y+.877,-.033),(w+.106,.115,.304),'99745d')
            self.box('Beam',(x,y+.292,-.067),(w,.083,.107),'7a4d34')
        self.box('Deck',(x,y+2.583,.046),(w,.42,.15),'8f674a',1.62)
        self.box('Oak',(x,y+2.409,-.031),(w+.104,.109,.24),'956547')
        for sign in (-1,1):
            self.box('Oak',(x+sign*(w*.5-.016),y+1.54,-.026),(.088,2.507,.184),'805137')
        if not active:
            self.paper((x,y+1.648,.128),w-.034,1.47,c,i+2*j)
            for sign in (-1,1):
                self.box('Deck',(x+sign*(w*.5-.039),y+1.63,.116),(.038,1.48,.176),'654935')
            grade=0 if self.index==1 else 1
            count=3 if self.index else 4
            span=(w-.119)/count
            for k in range(count):
                self.lattice((x+(k+.5-count*.5)*span,y+1.64,-.074),span-.007,1.414,0,grade)
            if not self.index and (i+j)%2==0:
                for sign in (-1,1):
                    self.box('Iron',(x+sign*.066,y+1.556,-.124),(.026,.175,.024),'71523a')
        else:
            # 三面封边的深房间。打开左右两扇，近看能直接越过窗沿看到背柜与灯。
            self.box('Deck',(x,y-.04,1.19),(w+.134,.09,2.38),'826852')
            self.box('Planks',(x,y+2.79,1.11),(w+.31,.134,2.62),'7d593e')
            for z in (.268,1.038,1.831):
                self.box('Beam',(x,y+2.626,z),(w+.102,.204,.142),'a07248')
            for side in (-1,1):
                self.box('Deck',(x+side*w*.496,y+1.42,1.15),(.102,2.71,2.374),'845538')
                self.box('Oak',(x+side*w*.458,y+1.416,1.58),(.133,2.768,.155),'6f4734')
                theta=side*(1.29 if counter else .88+(side*.19))
                width=.395 if counter else .565
                p=(x+side*((w-.151)*.5-cos(theta)*width*.5),y+1.672,-.116-abs(sin(theta))*width*.5)
                self.lattice(p,width,1.385,-theta,2)
                for dy in (1.214,2.079):
                    self.box('Iron',(x+side*(w-.145)*.5,y+dy,-.117),(.056,.093,.07),'826244')
            self.backroom((x,y,0),w,c,counter)

    def jar(self,p,s,c,lid=True):
        """带卷沿的陶罐，口、肩和底圈分别收分。"""
        x,y,z=p
        body=((0,.083),(.022,.099),(.071,.118),(.148,.123),(.183,.112),(.207,.081),
              (.238,.062),(.244,.074),(.259,.073),(.263,.057),(.237,.053))
        self.profile('Gloss',p,body,lambda u,v:tint(c,.48+.52*sin(v*pi*.85)),10,s)
        if lid:
            self.profile('Oak',p,((.255,.077),(.268,.076),(.271,.045),(.274,.006)),'a87743',9,s)
            self.profile('Cord',p,((.221,.077),(.23,.073)),'c3a477',9,s)
        else:self.profile('Iron',p,((.221,.06),(.218,.001)),'30231d',9,s)

    def kettle(self,p):
        """以案面上方两毫米为原点，剖面用毫米。流嘴与壶腔、风眼与炉膛都共用开孔边线。"""
        x,y,z=p
        g=self.g

        def world(u,v,w):
            return self.q(x+u*.001,y+v*.001,z+w*.001)

        def put(q,col):
            u,h,w=q
            return g.point(world(u,h,w),((u+w*.72)*.002,(h-.36*w)*.002),col)

        def join(mat,a,b):
            # 各圈首尾共享一个点。旋转轴上收成一枚顶点，避免壶底出现零面积面。
            out=g.tri[mat]
            for i in range(max(len(a),len(b))):
                l,r=a[i%len(a)],a[(i+1)%len(a)]
                m,n=b[i%len(b)],b[(i+1)%len(b)]
                if None in (l,r,m,n):continue
                if l!=r:out.extend((l,r,m))
                if m!=n:out.extend((r,n,m))

        def turn(mat,rows,count,tone,holes=(),reverse=False,trim=()):
            # 取剖面的五排与圆周上的五列。中心挖空，四边的十六个点收成椭圆。
            cut={}
            loops=[]
            for row,col,height,width in holes:
                edge=[]
                for j in range(-1,2):
                    for i in range(-1,2):cut[row+j,(col+i)%count]=None
                for i in range(16):
                    a=tau*i/16
                    u,v=-sin(a),cos(a)
                    extent=2/max(abs(u),abs(v))
                    key=row+round(v*extent),(col+round(u*extent))%count
                    edge.append(key)
                    h=rows[row][0]+v*height
                    radius=float(np.interp(h,*zip(*rows[row-2:row+3])))
                    tangent=u*width
                    radial=(radius*radius-tangent*tangent)**.5
                    t=tau*col/count
                    cut[key]=(radial*cos(t)-tangent*sin(t),h,-radial*sin(t)-tangent*cos(t))
                loops.append(edge)
            bands=[]
            for j,(h,r) in enumerate(rows):
                ring=[]
                for i in range(count if r else 1):
                    a=tau*i/count
                    # 细小的锤痕在相邻横纹之间延续，壶底和翻边不受影响。
                    k=r
                    if mat=='Iron' and 210<h<465 and not reverse:
                        k+=.54*sin(5*a+h*.014)+.26*cos(9*a-h*.018)
                    q=cut.get((j,i),(k*cos(a),h,-k*sin(a)))
                    ring.append(None if q is None else put(q,tone(j,a,q[1])))
                if bands:
                    key='Gold' if j in trim else mat
                    if reverse:join(key,ring,bands[-1])
                    else:join(key,bands[-1],ring)
                bands.append(ring)
            return bands,[[bands[j][i] for j,i in edge] for edge in loops]

        # 低圈足、略收的腹底、缓肩与两道窄压筋。内壁从壶底一直转到卷口。
        body=((184,0),(184,95),(185,103),(191,121),(204,149),(220,172),
              (237,188),(252,199),(267,205),(294,213),(322,217.5),(350,217),
              (377,214),(396,208),(409,202),(422,194),(434,184),
              (439,178.5),(441,178.8),(443,177.5),(445,174),(448,170),
              (450,169.5),(452,168),(454,163),(461,148),(472,129),
              (479,120),(484,117),(487,118),(490,123),(493,125),(496,124),(498,120))
        def copper(j,a,h):
            wear=.79*clamp((h-187)/254)+.055*sin(7*a+.012*h)+.026*cos(11*a)
            if j in (17,18,19,21,22,23):return tint('b88651',.82+.086*cos(6*a))
            return mix('392d23','b8865c',clamp(wear))
        shell,outer=turn('Iron',body,48,copper,((10,24,54.8,52),),trim=(19,23))
        inner=((194,0),(194,99),(213,142),(241,180),(267,198),
               (294,206),(322,210.5),(350,210),(377,207),(411,193),
               (445,164),(472,118),(484,110),(494,109),(498,113))
        lining,bore=turn('Iron',inner,48,lambda j,a,h:'50382a',((6,24,48,42),),True)
        join('Iron',shell[-1],lining[-1])

        # 鸭嘴流的截面随弯曲逐次转向，近口微微压扁，唇部向上卷回暗色内膛。
        # 每行是伸出量、高度、与竖直的夹角、纵向和横向半径、截口侧倾角。
        pipe=((222,322,89,53.8,48,0),(227,323,86,55,49,0),(231,324,83,53,47,0),
              (238,326,77,49,44,0),(250,331,65,44,40,0),(264,341,51,40,36,0),
              (277,355,39,37,33,0),(288,373,29,34,30,0),(297,393,24,31,28,0),
              (305,412,28,29,26,0),(315,428,41,27,25,0),(329,440,55,26,24,0),
              (344,449,61,25,23,0),(357,457,51,24,22,1),(366,467,35,24,22,4),
              (371,477,20,25,22,6),(373,485,10,27,23,9),(373.5,491,3,30,25,11.5),
              (373.5,494,1,30,25,11.5),(373.5,496,0,28,23,11.5),(373.5,496,0,25,20,11.5),
              (373.5,494,1,23.5,18.5,11.5))
        last=outer[0]
        def section(row,wall,col):
            d,h,b,rx,rz,t=row
            b*=pi/180
            t*=pi/180
            ring=[]
            for i in range(16):
                a=tau*i/16
                u,v=(rx-wall)*cos(a),(rz-wall)*sin(a)
                q=(-d+cos(b)*u+sin(b)*sin(t)*v,h+sin(b)*u-cos(b)*sin(t)*v,-cos(t)*v)
                ring.append(put(q,tint(col,.88+.12*cos(a))))
            return ring
        for j,row in enumerate(pipe):
            lip=j>=16 or j in (1,2)
            tone='523626' if j==len(pipe)-1 else ('b88850' if lip else '957052')
            ring=section(row,0,tone)
            join('Gold' if lip else 'Iron',last,ring)
            last=ring
        for row in reversed(pipe[:17]):
            ring=section(row,5.5,'35261e')
            join('Iron',last,ring)
            last=ring
        join('Iron',last,bore[0])

        # 套入壶口的盖沿、薄圆盖和缩颈铜纽，纽顶的小气孔通往盖内。
        cap=((493,105),(496,108),(497.6,119),(501,123),(504,124),(507,122),
             (509,116),(511,115),(513,113),(515,106),(520,94),(525,76),(530,50),
             (532,32),(533,25),(535,24),(538,19),(541,15),(545,15),(549,22),
             (554,27),(560,27),(566,22),(571,14),(572,7),(571,4),(525,4),
             (525,32),(521,63),(514,89),(505,99),(493,100))
        lid,_=turn('Iron',cap,32,lambda j,a,h:tint('bf8957' if 14<=j<=24 else '966845',
                    (.93+.06*cos(8*a)) if j<25 else .38),trim=(4,8,15,*range(17,26)))
        join('Iron',lid[-1],lid[0])

        # 铆座随壶肩起伏。扁圆压片先埋入外壁，再翻出包住提梁轴销。
        def mount(dx,dz,h,grip):
            def station(d,u,w):
                return (dx*d-dz*w,h+u,dz*d+dx*w)
            last=None
            radius=29 if grip else 21
            for r,offset in ((1,-4),(.995,1),(.91,4),(.57,6),(0,7)):
                ring=[]
                for i in range(16 if r else 1):
                    a=tau*i/16
                    u=radius*r*cos(a)
                    w=radius*1.13*r*sin(a)
                    shell_r=float(np.interp(h+u,*zip(*body)))
                    d=(shell_r**2-w**2)**.5+offset
                    ring.append(put(station(d,u,w),tint('ad7b49',.91+.09*cos(a))))
                if last:join('Gold',last,ring)
                last=ring
            if not grip:return
            for d,r in ((196,11),(207,13),(209,20),(213,21),(223,20),
                        (225,14),(226,12),(229,11),(232,8),(233,0)):
                ring=[put(station(d,r*cos(tau*i/14),r*sin(tau*i/14)),
                          '77533c' if d<=225 else 'c6935c') for i in range(14 if r else 1)]
                if d>196:join('Iron' if d<=225 else 'Gold',last,ring)
                last=ring
        for h in (417,305):mount(1,0,h,False)
        side=crv([(182,414,0),(225,421,0),(256,421,0),(282,412,0),(296,393,0),
                  (298,359,0),(289,329,0),(265,313,0),(203,304,0)],3)
        g.tube('Iron',[world(*q) for q in side],[.016+.003*cos(pi*j/(len(side)-1))**8
               for j in range(len(side))],'78553e',10,uvsize=.28,cap=True)

        # 隔热握处是一根绕过弧形铁芯的连续藤皮，端头压进两端的束箍。
        ux,uz=sin(.155),cos(.155)
        for s in (-1,1):mount(s*ux,s*uz,419,True)
        def bail(t,r=0,a=0):
            c,b=cos(pi*t),sin(pi*t)
            nx,ny=253*c,217*b
            scale=r*cos(a)/(nx*nx+ny*ny)**.5
            d=217*c+nx*scale
            return world(ux*d-uz*r*sin(a),419+253*b+ny*scale,uz*d+ux*r*sin(a))
        g.tube('Iron',[bail(i/32) for i in range(33)],.012,'634b3a',10,uvsize=.41,cap=True)
        g.tube('Cord',[bail(.333+.334*i/16) for i in range(17)],.0195,'956239',12,uvsize=.19)
        wrap=[bail(.332+.336*i/130,13+7.7*min(i,130-i,2)/2,tau*i/10) for i in range(131)]
        g.tube('Cord',wrap,.0055,'cc9858',5,uvsize=.11)
        for t in (.333,.667):
            g.tube('Gold',[bail(t+i*.006) for i in (-2,-1,1,2)],[.013,.023,.023,.013],
                   '96683d',12,uvsize=.33)

        # 砂炉有内外两层胎壁，八个风眼穿透到炭床。卷边落在案板上。
        clay=((-2.3,0),(-2.3,129),(1,141),(8,146),(17,147),(22,142),
              (29,141),(40,138),(57,134),(69,132),(81,130),(93,127.5),
              (105,125),(116,124),(121,128),(126,132),(131,131),
              (140,140),(148,156),(154,161),(160,161),(166,156),(168,146))
        inside=((16,0),(16,111),(31,122),(57,118),(69,116),(81,114),
                (93,112),(105,109),(119,107),(136,116),(153,125),(165,127),(168,133))
        holes=lambda j,w:tuple((j,5*i+2,20,w) for i in range(8))
        stove,vents=turn('Brick',clay,40,lambda j,a,h:tint('9a513a',
                       .81+.092*cos(a*3)+.126*cos(h*.1)),holes(10,29))
        hollow,ducts=turn('Brick',inside,40,lambda j,a,h:'57352a',holes(5,25),True)
        join('Brick',stove[-1],hollow[-1])
        for face,back in zip(vents,ducts):
            # 炉眼外沿向内收成陶胎圆角，过渡圈跟随每个洞口的倾斜度。
            a=np.array([g.verts[k] for k in face])
            b=np.array([g.verts[k] for k in back])
            edge=a*.8+b*.2
            throat=[]
            uv=np.array([g.uv[k] for k in face])*.8+np.array([g.uv[k] for k in back])*.2
            for q,tex in zip(edge*.86+edge.mean(0)*.14,uv*.86+uv.mean(0)*.14):
                throat.append(g.point(tuple(q),tuple(tex),'824231'))
            join('Brick',face,throat)
            join('Brick',throat,back)
        # 铁支座沿用原来的三次方料取样。上沿斜托住圆腹，炉口留出明缝。
        for i in range(3):
            a=i*tau/3
            u,w=cos(a),sin(a)
            self.box('Iron',(x+.137*u,y+.168,z+.137*w),(.036,.056,.045),'695342',angle=-a)
            g.tube('Iron',[world(u*d,h,w*d) for d,h in ((121,186),(133,192),(151,202))],
                   .0085,'805e43',8,cap=True)
        # 余火从陶胎后透出，暗炭顶端明灭不一，壶底与炭床之间留缝。
        ember=((38,0),(38,94),(65,100),(98,98),(125,107),(142,103),(145,0))
        turn('Glint',ember,24,lambda j,a,h:tint('df5924',.61+.17*sin(5*a)+.19*cos(8*a+j)))
        for i in range(10):
            a=tau*i/10
            size=.92+.125*cos(3*a+.48)
            lift=4*sin(7*a+.4)-2
            last=None
            for j,(h,r) in enumerate(((125,0),(143,30),(164,25),(173,13),(176,0))):
                ring=[]
                for k in range(7 if r else 1):
                    b=tau*k/7+.27*i
                    d=81+size*r*cos(b)
                    w=r*sin(b)*(1-.13*cos(a*4))
                    q=(d*cos(a)-w*sin(a),h+lift+3*sin(7*a+b+j),d*sin(a)+w*cos(a))
                    glow='df5724' if j<3 else '521f15'
                    ring.append(put(q,tint(glow,.78+.19*sin(5*b+i))))
                if last:join('Glint',ring,last)
                last=ring

    def backroom(self,p,w,colour,counter):
        x,y,_=p
        self.box('Planks',(x,y+1.326,2.296),(w,2.65,.092),'96684b',2.4)
        self.box('Beam',(x,y+1.956,2.212),(w+.053,.104,.094),'8e6641')
        self.box('Oak',(x,y+.782,1.626),(w-.142,.107,.65),'96724e')
        for sign in (-1,1):
            self.box('Beam',(x+sign*w*.372,y+.375,1.544),(.109,.79,.147),'784933')
        self.paper((x-w*.227,y+1.67,2.219),w*.387,1.316,colour,1)
        self.lattice((x-w*.227,y+1.67,2.128),w*.40,1.355,0)
        for u in (.013,.417):
            self.box('Beam',(x+u*w,y+1.49,1.718),(.06,1.341,.42),'987552')
        for k in range(3):
            h=.897+k*.39
            self.box('Oak',(x+w*.218,y+h,1.696),(w*.425,.058,.48),'876340')
            for t in range(3 if counter or k!=2 else 1):
                s=self.r(.61,1.136)
                self.jar((x+w*.218+(t-1)*.256,y+h+.031,1.63+self.r(-.076,.072)),s,
                         self.pick(('96603a','605044','625f4c','85694d','82907d')),k<2)
        # 小灯在内墙前，照见窗后横梁与陶器，外玻璃不加额外面片。
        lamp=(x-.46,y+1.872,.94)
        self.profile('Flame',lamp,((-.143,.079),(-.111,.124),(.114,.129),(.143,.082)),
                     lambda u,v:tint(colour,.49+.41*sin(pi*v)),12)
        for h in (-.152,.152):
            self.tube('Beam',[(x-.46,y+1.86+h,.94),(x-.46,y+1.884+h,.94)],.103,'825234',10,True)
        for i in range(4):
            u=x-.46+.112*cos(i*pi/2)
            z=.94+.112*sin(i*pi/2)
            self.tube('Beam',[(u,y+1.73,z),(u,y+2.01,z)],.009,'6f482d',4)
        self.tube('Cord',[(x-.46,y+2.02,.94),(x-.46,y+2.801,.94)],.009,'725337',4)
        self.C.spot(self.q(*lamp),.47 if counter else .21)
        if counter:
            self.table(x)
        else:
            self.box('Deck',(x,y+.91,.188),(w-.121,.082,.57),'896b4a')
            for offset in (-.41,-.19,.12):
                self.jar((x+offset,y+.951,.135),self.r(.65,.88),self.pick(('90745b','8d8166','675344')))

    def table(self,x):
        z=-1.226
        for i in (-1,1):
            for k in (-1,1):
                self.stick((x+i*.80,.017,z+k*.31),(x+i*.745,.786,z+k*.27),.093,'916546',.116,'Oak')
            self.box('Oak',(x,.685,z+i*.274),(1.486,.16,.068),'85533e')
            self.box('Planks',(x+i*.75,.26,z),(.073,.103,.64),'835338')
            self.box('Beam',(x,.264,z+i*.272),(1.54,.078,.065),'855538')
            for k in (-1,1):
                self.stick((x+.747*i,.44,z+.269*k),(x+.49*i,.661,z+.269*k),.053,'835433')
        for k in range(4):
            self.box('Planks',(x,.804,z+(k-1.5)*.21),(1.876+self.r(-.02,.025),.084,.206),
                     tint('b17c4e',self.r(.81,1.13)),1.72)
        self.box('Oak',(x,.319,z),(1.398,.046,.496),'885b37')
        scales=[self.r(.86,1.17) for _ in range(3)]
        self.kettle((x+.149,.848,z-.032))
        self.box('Deck',(x-.539,.866,z-.062),(.55,.04,.46),'98663e',angle=.06)
        sizes=[self.r(.88,1.13) for _ in range(4)]
        # 新茶具自行取样，保留后面几开间的瓦色、破布边缘和柱漆分布。
        state=self.rng.getstate()
        茶案.service(self,x,z,scales,sizes)
        self.rng.setstate(state)
        # 跨过桌边的旧布巾。与桌边接触，末端经线长短不同。
        def towel(u,v):
            t=max(0,v-.48)
            return self.q(x+.525+(u-.5)*.212+.013*sin(6*v),.854-.586*t+.008*sin(19*u)+.019*t*sin(27*u),
                          z-.121-.65*min(v,.48)-.026*sin(3*t)-.015*sin(14*u)*t)
        self.g.grid('Sack',17,13,towel,lambda u,v:tint('435a5d' if round(v*13) in (10,12)
                    else 'c6bdaa',.88+.13*cos(19*u)),(.44,.82))
        for i in range(13):
            q=towel((i+.43)/13,1)
            self.g.tube('Sack',[q,add(q,(.004,-.013-.007*sin(i*4),.002))],[.0034,.0015],'bbaf93',3)
        # 桌下矮凳，留空对着楼梯的这一面。
        self.box('Planks',(x-.722,.443,-.433),(.716,.094,.289),'b48759',angle=.091)
        for i in (-1,1):
            self.stick((x-.722+i*.25,0,-.433),(x-.722+i*.217,.404,-.433),.078,'956846',.187,'Oak')
        self.C.spot(self.q(x+.149,1.084,z-.032),.143)

    def pillar(self,x,j,i):
        y=H*j
        dark='614631'
        # 老漆磨耗与木纹方向一致，柱脚受潮，肩高露底，檐下保留较多暗红。
        phase=3.24*i+8.73*j+self.index
        def point(u,v):
            a=tau*u
            rad=.133-.014*v+.0021*sin(3*a+phase)+.0014*cos(5*a+v*23)
            return self.q(x+rad*cos(a),y+.077+2.846*v,-1.632-rad*sin(a))
        def pigment(u,v):
            a=tau*u
            dye=.51+.26*sin(7*a-v*5+phase)+.26*sin(13*a+v*9+phase)+.16*cos(17*a-14*v+phase)
            dye+=.44*v-.27-.13*cos(9.1*v)+.124*sin(29*a-42*v)+.132*cos(33*a-72*v)
            tone=mix('ddc9ab','b53020',clamp(3*dye-.63))
            return tint(tone,(.84+.13*sin(a*14+phase)+.14*sin(a*19+v*3))*(.67+.33*clamp(4*v)))
        fine=not self.index and not j
        self.g.grid('CanopyRed',32 if fine else 22,39 if fine else 24,point,pigment,(.42,1.31))
        if fine:
            # 柱面弧长方向有断续薄漆和纵向露木。每条单独收尖，光照中保留真实边缘。
            wear=Random(315+113*i)
            for k in range(37):
                u0=wear.uniform(-.052,.503);v0=wear.uniform(.113,.731)
                width=wear.uniform(.004,.039);height=wear.uniform(.016,.133)
                col=wear.choice(('f5dfc1','dfa97b','c8402b','ab351f','7c2e24','da5941'))
                def flake(s,t):
                    u=u0+(s-.5)*width*(.25+.75*sin(t*pi))+.003*cos(t*12+k)
                    v=v0+height*(t+.032*sin(12*s+k))
                    return add(point(u,v),rot((.0028*cos(u*tau),0,-.0028*sin(u*tau)),self.a))
                self.g.grid('CanopyRed',2,5,flake,lambda u,v:tint(col,.81+.147*sin(v*18+u*4+k)),(.044,.237))
        if not j:
            self.profile('Slate',(x,0,-1.632),((.004,.244),(.068,.249),(.091,.226),(.198,.213),
                         (.246,.173),(.274,.145)),lambda u,v:tint('9b8b78',.86+.18*v+.07*sin(31*u)),10,1,(.91,.3))
            self.profile('Iron',(x,0,-1.632),((.259,.146),(.294,.148),(.302,.133)),'645749',11)
        else:
            self.box('Beam',(x,y+.145,-1.632),(.316,.102,.313),'956d4c')
        for a in (.748,1.277,1.776,2.447,3.04):
            h=self.r(.34,2.27)
            u=x+.131*cos(a); v=-1.632-.131*sin(a)
            self.tube('Oak',[(u,y+h,v),(u+.001,y+h+.121,v),(u+.003,y+h+self.r(.16,.37),v)],
                      [.001,.004,.001],dark,3)
        for side in (-1,1):
            # 斗口向两侧挑出，逐级收进。留出枋下暗缝，靠角多加一根短托木。
            for k in range(2):
                self.box('Oak',(x+side*(.211+k*.185),y+2.736+.096*k,-1.871),
                         (.216+.094*k,.103,.287),'9b714c' if k else '734a37',1.21)
            self.stick((x+side*.10,y+2.383,-1.728),(x+side*.588,y+2.878,-1.728),
                       .076,'a97848',.158,'Oak')
            self.box('Beam',(x+side*.36,y+2.801,-1.98),(.11,.091,.22),'9f7451')
        for k in range(3):
            self.box('Beam',(x,y+2.69+.112*k,-1.96-.143*k),(.164+.057*k,.111,.452),'79543c')
            self.box('Oak',(x,y+2.703+.112*k,-2.197-.143*k),(.125+.051*k,.079,.034),'af845b')
        self.stick((x,y+2.241,-1.667),(x,y+2.803,-2.432),.123,'81593d',.165,'Oak')

    def lamp(self,j,i,params):
        dx,h,s,glow,col=params
        u=-self.w*.5+i*2*self.bay
        x=u+.215+dx;y=j*H+h;z=-2.05
        def at(a,b,d):return x+s*a,y+s*b,z+s*d
        # 上弦落在挑梁上。由内笼、斜编篾、束圈和穗帽组成。
        self.stick(((x if dx>1 else u),j*H+2.844,-1.638),(x,j*H+2.841,z-.087),.076,'8c6244',.121,'Oak')
        self.tube('Cord',[(x,j*H+2.849,z),at(0,.34,0)],.011,'815e43',5)
        self.ring('Gold',at(0,.325,0),.045*s,.008,'ac8344',Z,9)
        shell=((- .266,.117),(-.229,.158),(-.191,.179),(-.077,.183),(.076,.183),(.197,.171),(.249,.139),(.26,.113))
        self.profile('Flame',(x,y,z),shell,lambda a,t:tint(mix('ac4422',col,sin(pi*t)**.67),
                     (.215+.841*glow)*(.847+.136*cos(4*pi*a))),16,s)
        for k in (-1,1):
            self.tube('Beam',[at(0,k*.238,0),at(0,k*.292,0)],[s*.159,s*.132],'6c4b33',12,True)
            self.tube('Gold',[at(0,k*.254,0),at(0,k*.268,0)],.16*s,'b88642',12)
            self.ring('Beam',at(0,k*.198,0),.176*s,.009*s,'896341',Y,15)
        for lane in range(8):
            a=tau*lane/8
            self.tube('Beam',[at(cos(a)*(r+.002),h,sin(a)*(r+.002)) for h,r in shell],.007*s,'714029',4)
        if not self.index:
            for sign in [-1,1]:
                for k in range(6):
                    def braid(t):
                        a=tau*(k/6+sign*t*.234)
                        r=.176+.015*sin(pi*t)
                        return at(cos(a)*r,-.212+.427*t,sin(a)*r)
                    self.tube('Cord',[braid(i/8) for i in range(9)],.004*s,'794d2c',3)
        self.tube('Gold',[at(0,-.289,0),at(0,-.355,0)],[.019*s,.031*s],'b48541',7)
        for k in range(4):
            a=k*tau/4
            self.tube('Flag',[at(0,-.33,0),at(.015*cos(a),-.416,.017*sin(a)),
                      at(.03+.022*cos(a),self.r(-.547,-.485),.025*sin(a))],[.006,.01,.004],'973526',3)

    def front(self):
        for j,row in enumerate(WINDOWS[self.index]):
            for i,colour in enumerate(row):
                if colour:self.window(j,i,colour)
            for k in range(self.n+1):
                if (self.index==0 and not k) or (self.index==2 and k==self.n):continue
                self.pillar(k*self.bay-self.w*.5,j,k)
            for k,params in enumerate(LAMPS[self.index][j]):self.lamp(j,k,params)

    def roofs(self):
        yield (False,self.w+1.896,self.d+3.93,H*self.floors+.015,self.d*.5-1.11,1.664)
        if self.floors>1:
            yield (True,self.w+.984,3.763,H-.007,-.82,.75)

    def lift(self,x,z,low,w,d,pz):
        """坡道两侧抬高翘檐。过渡回到原脊线，背坡和墙顶保持相接。"""
        a=abs(x)/(w*.5)
        edge=.101*a**5
        if low:
            edge+=.803*clamp((-x-3.21)/3.07)**1.31
            return edge*(.658+.342*clamp((pz-z)/(d*.5)))
        elif self.index==2:
            edge+=.598*clamp((x-1.427)/2.52)**1.36
        return edge*clamp((pz-z)/(d*.5))**1.43

    def curve_roofs(self):
        """用原屋面坐标辨认屋顶所属顶点，原檐木和瓦面一起抬起，不牵动门、灯和路边物件。"""
        from 坊 import Geo
        g=self.source
        removed=None
        for low,w,d,py,pz,h in self.roofs():
            check=Geo('放样')
            self.C.roof(check,self.q(0,py,pz),w,d,h,self.a,int(self.index!=2))
            # 屋顶在崖楼里按层分别生成。校验完整坐标序列后才能修改该层。
            start=g.verts.index(check.verts[0])
            if g.verts[start:start+len(check.verts)]!=check.verts:
                raise ValueError(self.name+' 的檐口坐标已发生变化')
            if low:
                # 旧腰檐套用了双坡屋顶，后坡穿过栏杆和二楼走道。改成栏外单坡披檐。
                removed=np.zeros(len(g.verts),bool)
                removed[start:start+len(check.verts)]=True
                continue
            for offset,p in enumerate(check.verts):
                x,y,z=rot(sub(p,self.p),-self.a)
                dy=self.lift(x,z,low,w,d,pz)
                if dy<.00001:continue
                g.verts[start+offset]=add(p,(0,dy,0))
                # 榫条、瓦筒的法线随抬角一起转向。
                n=rot(g.norm[start+offset],-self.a)
                if n[1]:
                    a=(self.lift(x+.001,z,low,w,d,pz)-dy)*1000
                    b=(self.lift(x,z+.001,low,w,d,pz)-dy)*1000
                    g.norm[start+offset]=rot(unit((n[0]-n[1]*a,n[1],n[2]-n[1]*b)),self.a)

        return removed

    def drip(self,p,k,tone,close):
        """瓦当有凹环与乳钉，板瓦雨舌从两排筒瓦之间垂下。"""
        x,y,z=p
        tone=tint(tone,.76)
        r=self.r(.074,.084)
        x+=self.r(-.007,.007);y+=.018;z-=self.r(.192,.237)
        # 以屋檐朝外为正。瓦沿厚，凹入的瓦心留暗，间或有缺角。
        edge=self.r(.66,.87) if k%17==6 else 1
        rings=[(1.,-.123),(.998,.001),(.82,.013),(.72,-.001),(.12,.006),(.025,.016)]
        if not close:rings.pop(3)
        def cap(u,v):
            a=u*tau
            radius,off=rings[round(v*(len(rings)-1))]
            radius*=r*(edge if .46<u<.69 else 1)
            return self.q(x+radius*cos(a),y+radius*sin(a),z-off)
        self.g.grid('Roof',9 if close else 7,len(rings)-1,cap,
                    lambda u,v:tint(tone,(.59+.36*sin(pi*v)+.18*v)*(.93+.19*sin(tau*u))),(.36,.174),True)
        if close:
            # 浮花与素瓦间杂，近看能辨出压模边。小轮廓直接出几何。
            def flower(u,v):
                a=tau*u
                radius=(.023+.009*cos(5*a))*(1-.36*v)
                return self.q(x+radius*cos(a),y+radius*sin(a),z-.004-.009*v)
            self.g.grid('Roof',11,1,flower,tint(tone,.84),(.16,.028),True)
        width=self.r(.113,.125)
        drop=.054 if k%19==3 else self.r(.097,.123)
        def tongue(u,v):
            t=abs(2*u-1)
            return self.q(x+(u-1)*2*width,y+.01+.039*t*t-v*drop*(1-.39*t),
                          z+.132-.105*min(1,2*v)-.034*t)
        self.g.grid('Roof',4,2,tongue,lambda u,v:tint(tone,.65-.13*sin(u*pi)+.26*v),(.27,.16))
        if close and k%11 in (2,5,6):
            self.raindrops((x-width,y+.012-drop,z+.027))

    def ridge(self,v,w,d,h,low):
        """主脊承接两坡，向两端收进再上翘。转角设包边瓦与浅色灰缝。"""
        if not low:
            n=round(w/.376)
            def line(u):
                x,y,z=v(u,1)
                return x,y+.159+.099*abs(2*u-1)**5,z
            for i in range(n):
                a=i/n;b=(i+1.016)/n
                p=line(a);q=line(b)
                c=tint('8a979b',self.r(.81,1.09))
                self.stick((p[0],p[1]-.059,p[2]),(q[0],q[1]-.059,q[2]),.297,c,.208,'Roof',1.29)
                self.tube('Roof',[p,q],[.164,.15],tint(c,1.12),6)
            for side in (-1,1):
                x,y,z=line(1 if side>0 else 0)
                p=[(x-side*.175,y-.02,z),(x+side*.085,y+.05,z),(x+side*.295,y+.283,z),
                   (x+side*.32,y+.52,z),(x+side*.206,y+.61,z),(x+side*.155,y+.528,z)]
                self.tube('Roof',crv(p,2),[.172,.181,.19,.178,.143,.105,.072,.052,.048,.036,.019],
                          '8f9491',7,True)
                self.ring('Roof',(x+side*.113,y+.246,z-.095),.09,.028,'acaa97',Z,11,4)
        for u in (0,1):
            # 抹角随逐排瓦当翘起，边缘小段搭接留出一线暗缝。
            n=8 if low else 14
            for i in range(n):
                p=add(v(u,i/n),(0,.064,0));q=add(v(u,(i+1.033)/n),(0,.064,0))
                self.tube('Roof',[p,q],[.146,.131],tint('97a1a6',self.r(.78,1.12)),7)
            x,y,z=v(u,0);s=u*2-1
            self.tube('Roof',[(x,y+.042,z+.07),(x+.021*s,y+.083,z-.132),
                              (x+.103*s,y+.167,z-.324),(x+.159*s,y+.245,z-.392)],
                      [.149,.128,.079,.027],'a1a6a1',7,True)

    def tiling(self,v,w,d,low):
        """从滴水到正脊，筒瓦压着板瓦，越近檐口越能看到每片上下相叠的断口。"""
        count=round(w/.234)
        near=(self.index!=1)
        rows=4 if low else 12 if near else 7
        # 上下重叠盖瓦。坡口各行错缝，外露断面和透雨带色差明显。
        for i in range(count+1):
            u=i/count
            close=low or self.index==2
            c=tint(self.pick(('8e9caa','83939b','959da0','98a2a5','8d979b')),self.r(.86,1.11))
            if i:self.drip(v(u,0),i,c,close)
            t0=-.161/(d*.5)
            for j in range(rows):
                t1=(j+1)/rows if j==rows-1 else (j+self.r(.866,1.099))/rows
                if j and not near and j%2:continue
                if i and (j<4 or near):
                    # 凹板瓦。雨舌内侧的第一片上翘，遮住旧檐条。
                    def pan(a,b):
                        t=t0+(t1-t0+.014)*b
                        x,y,z=v((i-1+a)/count,t)
                        return self.q(x,y+.023+.031*(2*a-1)**2+.019*(1-b)+.042*clamp(1-15*t),z)
                    self.g.grid('Roof',2,1,pan,tint(c,self.r(.64,.87)),(.254,.379),True)
                # 筒瓦抬头小，尾端窄，横截面为拱券。
                m0=self.r(.91,1.067)
                def top(a,b):
                    t=t0+(t1-t0+.013)*b
                    x,y,z=v(u,t)
                    rad=.084*(1-.122*b)*m0
                    return self.q(x-rad*cos(pi*a),y+.044+.044*clamp(1-15*t)+rad*.83*sin(pi*a)+.011*(1-b),z)
                self.g.grid('Roof',4 if near else 3,1,top,
                            tint(c,self.r(.847,1.12)),(.232,.346),True)
                t0=t1

    def woodwork(self,v,w,d,low):
        # 檐前短椽、铣削端头和连檐。路弯处原柱受力已足，不再下探。
        n=round(w/.283)
        for i in range(n+1):
            u=i/n
            x,y,z=v(u,0)
            if (low and x< -3.289) or (self.index==2 and x>1.771):continue
            c=tint(self.pick(('996f56','a6825a','8d694a')),self.r(.73,1.12))
            p=x,y-.226,z-self.r(.098,.159)
            q=add(v(u,.245 if not low else .413),(0,-.178,0))
            self.stick(p,q,.134,c,.125,'Oak')
            self.box('Beam',(x,p[1]-.006,p[2]-.012),(.123,.099,.037),tint(c,1.1),.49,skip=(1,-1,2,3))
            if i:
                for dy,off,height in [(-.14,-.103,.17),(-.232,.14,.079)]:
                    self.stick(add(v(u,0),(0,dy,off)),add(v((i-1)/n,0),(0,dy,off)),.093,
                               tint('8e674d',self.r(.78,1.13)),height,'Beam')
        if low:
            # 二楼板底旧的平整方盒，用真正的望板、穿枋与挑出端头分层。
            for j in range(13):
                z=-.181-.196*j
                start=-3.385 if z<-2.35 else -4.23 if z<-1.99 else -4.87 if z<-1.58 else -5.705
                for k in range(3):
                    dx=(5.857-start)/3
                    self.box('Planks',(start+(k+.5)*dx,H-.185+self.r(-.008,.007),z),
                             (dx-.009,.058,.192),tint('977459',self.r(.69,1.17)),1.83,skip=(1,-1,2))
            for j in range(-7,13):
                x=j*.46
                self.box('Beam',(x,H-.259,-1.327),(.114,.104,2.448),tint('875d42',self.r(.84,1.14)),
                         1.61,skip=(2,3))
            for j in range(-7,11):
                x=j*.534+.126
                self.box('Beam',(x,H-.265,-2.468),(.518,.167,.173),tint('865d40',self.r(.81,1.16)),
                         1.18,skip=(2,))
        else:
            # 山墙上露出的三角区分板拼合，梁架从中柱逐级接向脊檩。
            for s in (-1,1):
                if self.index==2 and s==1:continue
                x=self.w*.5*s
                y=H*self.floors
                mid=self.d*.5-1.11
                for j in range(-12,13):
                    z=mid+j*.198
                    ht=1.498-.517*abs(z-mid)
                    self.box('Deck',(x,y+ht*.5,z),(.098,ht,.192),tint('886548',self.r(.77,1.08)),1.356,skip=(2,-2,-s))
                self.box('Oak',(x+.103*s,y+.058,mid),(.19,.214,5.146),'946447')
                for j in (-1,0,1):
                    height=1.709-.661*abs(j)
                    self.box('Beam',(x+.114*s,y+.5*height,mid+j*.966),(.211,height,.189),'80583d')
                for j in (-1,1):
                    self.stick((x+.185*s,y+1.598,mid),(x+.185*s,y+.217,mid+j*2.385),.221,'977755',.162,'Oak')

    def banner(self,p,width,length,angle,base,seed):
        """布条从杆上折下来。裂缝和掉纱是真实缺口，下端吸水更深。"""
        x,y,z=p
        def at(x0,y0,z0):
            return x+x0,y+y0+x0*angle,z+z0
        self.tube('Beam',[at(-.651*width,0,0),at(.657*width,0,0)],.042,'976646',8,True)
        self.tube('Flag',[at(-.504*width,0,0),at(.502*width,0,0)],.049,tint(base,.78),11)
        for side in (-1,1):
            u=side*.568*width
            for off in (-.021,0,.021):
                self.ring('Cord',at(u+off,0,0),.046,.011,'ac8a57',X,9,3)
            self.tube('Gold',[at(side*.626*width,0,0),at(side*.653*width,0,0)],.047,'9f793f',7,True)
            self.tube('Cord',[at(u,0,0),at(u,.187,.023),at(u,.354,.251),at(u,.572,.266)],.012,'a57e4a',4)
            self.stick(at(u,.341,.046),at(u,.325,1.013),.085,'866045',.118,'Oak')
            self.stick(at(u,.332,.129),at(u,.027,.93),.055,'74563f')
        n,m=62,32
        tears=[(a+self.r(-.026,.026),self.r(.021,.041),self.r(.069,.196)) for a in (.063,.27,.334,.692,.897)]
        hem=[]
        for i in range(n+1):
            u=i/n
            edge=.91+.047*cos(11*u+seed)+.032*sin(16*u+seed)+self.r(-.034,.033)
            edge-=sum(height*exp(-.838*((u-center)/width)**2) for center,width,height in tears)
            hem.append(edge)
        def sheet(u,v):
            sway=.052*sin(u*13+2.02*v+seed)+.017*cos(u*33-v*1.41+seed)+.012*sin(43*u+1.708*v)
            return at((u-.5)*width+v*(.051+.018*sin(11*v+37*u)), -v*length-.025*sin(u*pi),
                      -.038-.072*v+v*sway-.019*sin(7*v+seed)*v)
        # 只有保留的三角形才建顶点。破洞周围有少许褪色经纬。
        index={}
        def vid(i,j):
            key=i,j
            if key in index:return index[key]
            u=i/n;v=j/m*hem[i]
            wrinkle=.11*cos(25*u-9*v)+.052*sin(81*u+7*v)+self.r(-.042,.073)
            stain=clamp((v-.53)*2.14)
            fade=self.r(.08,.49) if j>=m-1 or i in (0,n) else self.r(.013,.167)
            c=tint(mix(base,'c78f70',fade),.83+wrinkle-.26*stain+.092*sin(37*v-61*u))
            index[key]=self.g.point(self.q(*sheet(u,v)),(u,v),c)
            return index[key]
        holes=[(self.r(0,1),self.r(.42,.931),self.r(.009,.021),self.r(.019,.054)) for _ in range(17)]
        for i in range(n):
            for j in range(m):
                u=(i+.5)/n;v=(j+.5)/m
                if any(((u-a)/w)**2+((v-b)/h)**2<1 for a,b,w,h in holes):continue
                if (i in (0,n-1) or j>=m-2) and self.r(0,1)<.112:continue
                a,b,c,d=vid(i,j),vid(i+1,j),vid(i,j+1),vid(i+1,j+1)
                self.g.tri['Flag'].extend((a,b,c,b,d,c))
        for i in range(1,n):
            if self.r(0,1)>.416 or (i,m) not in index:continue
            u=i/n;v=hem[i]
            self.tube('Flag',[sheet(u,v),sheet(u+.004,v+.032),sheet(u+.011,v+self.r(.057,.126))],
                      [.007,.004,.001],self.pick((base,'753c2f','af6a53')),3)

    def blind(self,p,width,count):
        """半卷竹帘，竹篾略微下垂，缀绳穿过卷帘两头。"""
        x,y,z=p
        for k in range(count):
            h=y-.023*k
            self.tube('Oak',[(x-width*.5,h,z),(x,h-.012,z-.009),(x+width*.5,h-.009,z-.025)],
                      .012,tint('be8c54',self.r(.747,.966)),4)
        roll=y-count*.023-.056
        self.tube('Beam',[(x-width*.5,roll,z-.04),(x+width*.5,roll-.009,z-.065)],.069,'875d3d',11,True)
        for k in range(6):
            a=tau*(k+.35)/12
            self.tube('Oak',[(x-width*.5,roll+.068*cos(a),z-.04-.068*sin(a)),
                             (x+width*.5,roll-.009+.068*cos(a),z-.065-.068*sin(a))],
                      .014,tint('c08c56',self.r(.653,.938)),4)
        for s in (-1,1):
            u=x+.353*width*s
            self.tube('Cord',[(u,y+.061,z),(u,roll+.063,z-.075),(u,roll-.062,z-.102),
                      (u,roll-.074,z+.018),(u,y+.06,z+.025)],.009,'805435',4)
            self.ring('Cord',(u,roll-.006,z-.05),.088,.009,'ab8753',X,10,4)

    def baskets(self,x,y,z,r):
        """竹匾内收口，交错篾心、斜篾骨、包扎的圈沿。"""
        self.profile('Sack',(x,y,z),((0,r*.89),(.024,r*.956),(.115,r),(.124,r*.945),
                     (.038,r*.89),(.038,.001)),tint('b88d58',.86),17)
        self.ring('Oak',(x,y+.124,z),r*.986,.014,'b08a53',Y,22)
        for k in range(18):
            a=tau*k/18
            self.tube('Cord',[(x+.941*r*cos(a),y+.009,z+.941*r*sin(a)),
                      (x+.975*r*cos(a+.12),y+.058,z+.975*r*sin(a+.12)),
                      (x+r*cos(a+.18),y+.119,z+r*sin(a+.18))],.008,'93713f',3)
        for k in range(6):
            self.ring('Cord',(x,y+.025+k*.014,z),(.957+.011*k)*r,.008,
                      tint('ab7848',self.r(.83,1.25)),Y,18,3)

    def racks(self):
        # 长凳、竹匾与蒸笼靠在不通行的窗下，杯盏放在茶炉的另一侧。
        x=self.x(1);z=-.911
        for p in (-1,1):
            self.box('Oak',(x+.566*p,.331,z),(.087,.639,.397),'8c684b')
            self.box('Beam',(x,.479,z+.174*p),(1.352,.122,.098),'80563a')
            self.box('Planks',(x,.676,z+.13*p),(1.62,.093,.25),'926a46')
        self.baskets(x+.365,.723,z,.245)
        for j in range(2):
            self.baskets(x-.312,.723+.133*j,z,.274)
        for _ in range(27):
            a=self.r(0,tau);r=self.r(.015,.173)
            self.g.loft('Gloss',[(*self.q(x+.365+r*cos(a),.761+(.147-r)*.396+h,z+r*sin(a)),s,s)
                                 for h,s in ((0,.029),(.026,.039),(.049,.024),(.056,.004))],
                        self.pick(('935622','a96137','9c7438','9a4a26')),6)

    def hanging(self,p,s):
        x,y,z=p
        # 翘角下的旧铜铃。外沿乌青，边磨亮，细链和铃舌相连。
        self.tube('Cord',[(x,y+.223,z),(x,y-.286*s,z)],.008,'8d6745',4)
        self.ring('Gold',(x,y-.296*s,z),.053*s,.01,'a17d4f',Z,10)
        self.profile('Iron',(x,y-.561*s,z),((0,.147),(.018,.15),(.041,.139),(.079,.108),(.186,.071),
                     (.203,.052),(.211,.025),(.221,.006)),lambda u,v:mix('b58d4d','536051',v),12,s)
        self.tube('Gold',[(x,y-.54*s,z),(x,y-.558*s,z)],.149*s,'96804a',11)
        self.tube('Gold',[(x,y-.421*s,z),(x+.027*s,y-.635*s,z-.013*s)],[.021*s,.032*s],'a17c4e',7,True)
        self.tube('Cord',[(x+.024*s,y-.603*s,z-.012*s),(x+.043*s,y-.756*s,z-.061*s)],.006,'8a6846',5)
        self.g.grid('Flag',4,6,lambda a,b:self.q(x+(.044+(a-.5)*.125+.11*b*b)*s,y-(.742+.27*b)*s,
                    z+s*(-.061+.026*sin(7*a+b*2)+.032*b)),lambda u,v:tint('803d2d',.84+.17*cos(5*u)))

    def raindrops(self,p):
        x,y,z=p
        self.tube('Gloss',[(x,y,z),(x,y-.021,z-.002),(x,y-.046,z-.001),(x,y-.057,z)],
                  [.004,.005,.011,.002],'9caeb6',5)

    def rails(self):
        """楼上手扶横杆叠压在竖档上，楼板条铺到栏内的泄水缝为止。"""
        for i in range(self.n):
            x=self.x(i)
            for j in range(9):
                if i==0 and j<3:continue
                self.box('Deck',(x+(j-4)*self.bay/9,H+.012,-.914),(self.bay/9-.006,.035,1.72),
                         tint('a48868',self.r(.65,1.12)),1.607,skip=(1,-1,-2,3))
            self.box('Oak',(x,H+.938,-1.791),(self.bay-.068,.091,.183),'a37b5d')
            self.box('CanopyRed',(x,H+.533,-1.798),(self.bay-.052,.062,.072),'81442a')
            trim=.576 if i==0 else 0
            self.box('Beam',(x+trim*.5,H+.267,-1.779),(self.bay-.051-trim,.053,.064),'815734')
            for k in (1,3,5,7):
                dx=(k/9-.5)*self.bay
                self.box('Oak',(x+dx,H+.576,-1.809),(.112,.083,.108),'846343')
            for s in (-1,1):
                if i==0 and s<0:continue
                self.box('Beam',(x+s*self.bay*.46,H+.542,-1.793),(.114,.942,.116),'75553a')

    def spare_hook(self):
        # 近茶炉的转运索已卸货，只留一只滑车和收起的钩。另一处吊点留给竹提篮。
        g=next((p for p in self.C.allparts if p.name=='松楼·吊篮与栈板'),None)
        if g is None or not g.tri.get('Sack'):return
        x,z=3.691,-2.487
        px,py,pz=np.array([rot(sub(p,self.p),-self.a) for p in g.verts]).T
        selected=(abs(px-x)<.32)&(abs(pz-z)<.331)&(py>.256)&(py<2.838)
        if not selected[np.unique(g.tri['Sack'])].any():return
        self.trim(g,{'Sack':selected,'Cord':selected})
        # 槽轮、双耳、铜轴。两条受力绳从轮缘向下，短端绕桩收紧。
        self.ring('Beam',(x,2.627,z),.087,.033,'9a7c55',Z,14,6)
        self.tube('Iron',[(x,2.627,z-.082),(x,2.627,z+.082)],.043,'79684b',8,True)
        for side in (-1,1):
            self.box('Iron',(x,2.695,z+.056*side),(.068,.229,.032),'775f40')
            self.tube('Cord',[(x+side*.093,2.626,z),(x+side*.064,2.2,z),
                     (x+.064*side,2.088,z-.024)],.013,'b18e57',5)
        self.ring('Gold',(x,2.068,z-.025),.056,.012,'a07341',Z,11,4)
        for j in range(3):
            self.tube('Cord',[(x-.076,2.074+.019*j,z-.046),(x+.076,2.074+.019*j,z-.046)],
                      .013,'917347',5)
        self.tube('Iron',[(x,2.027,z-.021),(x+.035,1.942,z-.018),(x+.004,1.899,z-.017),
                  (x-.053,1.905,z-.019),(x-.07,1.967,z-.023)],[.014,.018,.021,.016,.005],
                  '847459',6,True)

    def side_wall(self):
        x=self.w*.5
        # 近山墙每一扇格窗有外挑窗台、楣板、下裙板和边框。横向板缝与柱网收边对齐。
        for j in range(self.floors):
            y=j*H
            for k in range(20):
                z=(k+.5)*self.d/20+.111
                c=tint(self.pick(('9c7356','7f573e','966d54','997a5c')),self.r(.84,1.12))
                for dy,height in ((.466,.787),(2.657,.721)):
                    self.box('Planks',(x+.038,y+dy,z),(.083,height,self.d/20-.009),c,1.124,skip=(-1,2,-2))
                if abs(z-self.d*.219)>.171*self.d and abs(z-self.d*.698)>.171*self.d:
                    self.box('Deck',(x+.061,y+1.583,z),(.061,1.406,self.d/20-.011),c,1.83,skip=(-1,2,-2))
            for k in (.219,.698):
                z=self.d*k
                for h in (.825,2.287):
                    self.box('Oak',(x+.126,y+h,z),(.382,.134,self.d*.367),'926b49')
                    self.box('Beam',(x+.181,y+h-.068,z),(.228,.064,self.d*.372),'68402d')
                for side in (-1,1):
                    self.box('Beam',(x+.147,y+1.589,z+side*self.d*.163),(.141,1.419,.095),'87583c')
                    for iz in range(6):
                        dz=self.d*.334*((iz+.5)/6-.5)
                        self.box('Oak',(x+.156,y+1.584+.484*side,z+dz),(.044,.191,.026),'a57b55')
                    self.box('Oak',(x+.157,y+1.584+.569*side,z),(.063,.038,.334*self.d),'a8815f')
            self.box('Oak',(x+.127,y+2.907,self.d*.463),(.32,.158,self.d*1.166),'855237')
            self.box('Deck',(x+.107,y+.179,self.d*.473),(.214,.123,self.d*1.127),'8f6649')
            for k in (0,.404,.936):
                z=k*self.d+.051
                self.box('Beam',(x+.103,y+1.572,z),(.156,2.83,.158),'6c472e')
                for h in (.432,2.671):
                    self.box('Iron',(x+.185,y+h,z),(.023,.174,.141),'886442')
                    self.tube('Gold',[(x+.181,y+h,z),(x+.207,y+h,z)],.027,'b28d57',6,True)

    def props(self):
        self.g=self.C.group(('檐下·雨过茶楼','檐下·偏殿幽帘','檐下·山栈帘幕')[self.index])
        if not self.index:
            self.banner((4.947,2.644,-2.768),1.109,1.282,.026,'782c26',1.3)
            self.banner((-4.041,H+2.681,-2.824),1.071,1.369,-.026,'783327',4.7)
            self.blind((self.x(3),2.526,-.245),1.813,7)
            self.blind((self.x(1),H+2.521,-.191),1.718,19)
            self.blind((self.x(0),2.527,-.237),1.913,9)
            self.hanging((6.691,H*2+.256,-3.056),.84)
            self.hanging((-6.694,H*2+.256,-3.053),.915)
            self.racks()
            self.rails()
            self.side_wall()
            self.spare_hook()
            茶案.finish(self)
        elif self.index==1:
            self.blind((self.x(2),2.531,-.187),1.816,17)
            self.hanging((-4.243,H+.201,-3.063),.817)
        else:
            self.blind((self.x(0),2.518,-.207),1.595,13)
            self.hanging((-3.931,H+.254,-3.101),.715)
            self.baskets(self.x(2)-.341,.032,-.415,.244)
            self.jar((self.x(2)+.223,.021,-.735),1.689,'6d6151')

    def roof(self):
        self.g=self.C.group(('檐下·听松楼瓦作','檐下·偏殿瓦作','檐下·栈房瓦作')[self.index])
        for low,w,d,py,pz,h in self.roofs():
            if low:
                d,pz,h=1.756,-1.835,.216
            def v(u,t):
                x=(u-.5)*w*(1-(.037 if low else .09)*t)
                y=py+h*(t*.59+t*t*.41)+abs(2*u-1)**4*h*(.24-.174*t)
                z=pz-(1-t)*d*.5
                return x,y+self.lift(x,z,low,w,d,pz),z
            if low:
                self.source.grid('Roof',32,4,lambda u,t:self.q(*v(u,t)),'838f9a',(5.68,.492),True)
                for k in range(32):
                    a=add(v(k/32,0),(0,-.068,0));b=add(v((k+1)/32,0),(0,-.068,0))
                    self.stick(a,b,.18,'916a4e',.16,'Beam')
            self.tiling(v,w,d,low)
            self.ridge(v,w,d,h,low)
            self.woodwork(v,w,d,low)


def build(C,M,A,B):
    for i in range(len(HOUSES)):
        h=House(C,i)
        h.refit()
        h.front()
        h.roof()
        h.props()
