"""初见狮驼岭。从山口湿石路到瀑前栈桥和洞前茶楼。"""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from 坊 import *
import 雨山 as M, 禾川 as C
from 雨山 import r,one,plate,block,scan,shard,clump,fern,scrub,pine
from 禾川 import group
# 曲线上每点的单位是米。横向、高度、进深、路面半宽。
ridge=[
 (-2.85,.68,-9,2.1),(-2.72,.3,-5,2.23),(-1.97,.0,0,2.08),(-.71,-.66,4.8,1.897),
 (3.77,-1.56,11.74,1.787),(3.47,-1.31,14,1.763),(.92,-.64,18.9,1.946),
 (2.44,-.06,21.8,1.678),(9.82,1.42,26.77,1.656),(10.16,2.21,29.65,1.61),(7.88,2.86,34.1,1.78),
 (9.6,3.89,37.56,1.77),(16.2,5.038,41.7,1.718),(20.3,6.608,47.66,1.851),
 (20.01,6.585,52.3,2.137),(20.34,6.717,55.71,2.566),(22.03,6.986,58.23,2.632),
 (25.51,7.336,60.483,2.116),(28.64,8.922,63.29,1.735),(30.26,10.213,65.84,1.839),
 (30.81,10.916,68.04,2.12),(30.27,11.07,71.25,2.094),(29.86,11.177,75.5,2.073),
 (30.55,11.638,78.54,2.163),(31.81,12.379,81.27,2.121),(31.35,12.72,85,2.517),
 (29.07,13.19,88.36,2.41),(28.96,13.577,91.1,2.308)]
bridge=[
 (20.34,6.717,55.71,1.452),(18.236,6.92,58.88,1.855),(15.23,7.13,61.44,1.374),
 (11.7,7.11,64.16,1.365),(7.05,7.25,69.48,1.367),(5.61,7.42,74.92,1.461),
 (6.36,7.617,78.11,1.947),(7.588,7.65,79.87,2.081)]
class Pathway:
    def __init__(self,nodes):
        self.points=crv(nodes,18)
        self.zs=[a[2]for a in self.points]
        assert all(y>x for x,y in zip(self.zs,self.zs[1:]))
        self.ds=np.cumsum([0]+[hypot(q[0]-p[0],q[2]-p[2]) for q,p in zip(self.points[1:],self.points)])
        self.l=self.ds[-1]
    def pos(self,d):
        k=max(1,min(len(self.points)-1,int(np.searchsorted(self.ds,d))))
        a=self.points[k-1];b=self.points[k];f=(d-self.ds[k-1])/(self.ds[k]-self.ds[k-1])
        return tuple(x+f*(y-x) for x,y in zip(a,b))
    def length(self,z):return float(np.interp(z,self.zs,self.ds))
    def aim(self,d):
        a=self.pos(d-.31);b=self.pos(d+.31)
        return atan2(b[0]-a[0],b[2]-a[2])
    def point(self,d,x=0,h=0):
        q=self.pos(d)
        return add(q[:3],rot((x,h,0),self.aim(d)))
    def bank(self,d,sign,extra=0,h=0):
        return self.point(d,sign*(self.pos(d)[3]+extra),h)
    def gradient(self,d):return (self.pos(d+.16)[1]-self.pos(d-.16)[1])/.32
    def export(self,out):
        u32(out,len(self.points))
        for p in self.points:out.write(struct.pack('<4f',*p))
import 听泉洞
A=Pathway(ridge+听泉洞.nodes); B=Pathway(bridge)

def breadthway(path,start,finish,name):
    g=group(name+'·岩基');bed=group(name+'·铺路');wild=group(name+'·坡草')
    # 泥石带落至断崖下方，与石阶分开塑形。路边的陡坎提供行走边界。
    n=ceil((finish-start)/.27)
    offs=[-7,-4.8,-3.4,-2.4,-1.5,-.96,-.64,-.27,0,.36,.72,.96,1.38,2.3,3.5,5.3,7]
    deep=[-60,-26,-10,-3.2,-.676,-.095,-.032,-.028,-.053,-.028,-.046,-.11,-.724,-3.136,-9,-20,-43]
    b=len(g.verts)
    for i in range(n+1):
        d=start+(finish-start)*i/n; w=path.pos(d)[3]
        for j,(x,drop) in enumerate(zip(offs,deep)):
            rim=max(0,abs(x)-.92);k=sin(x*4.6+1.89*d)+.513*sin(d*.891+x*2.179)+.32*sin(x*7.23+d*5.38)
            off=clamp(rim*1.167)*.38*k
            h=drop+.012*k+min(2,rim)*.32*k
            p=path.point(d,(x+off)*w,h)
            g.point(p,(x*w*.586+off+.12*sin(d*.311+x),d*.495-drop*.214),tint('8c7b65' if rim<.08 else '8d9088',(.925-.35*clamp(rim*.56))*(1+k*.175)))
    width=len(offs)
    for i in range(n):
        for j in range(width-1):
            k=b+i*width+j;l=k+width
            g.tri['Silt' if 5<=j<11 else 'Crag'].extend([k,l,k+1,k+1,l,l+1])
    # 碎石沿干砌路肩分布，路中央随行脚磨出青石。
    d=start
    while d<finish:
        x,y,z,w=path.pos(d);s=path.gradient(d);a=path.aim(d)
        steps=abs(s)>.258 or 60.23<z<67.77
        inc=r(.367,.474) if steps else r(.371,.81)
        mid=d+inc*.5
        turn=abs(path.aim(d+inc)-a);wn=w*(.88 if steps else r(.71,.921))
        na=one([1,2,2]) if steps else M.rand.randint(3,6)
        edges=[-wn]+[wn*(i*2/na-1+r(-.55,.55)/na)for i in range(1,na)]+[wn]
        for k in range(na):
            off=.5*(edges[k]+edges[k+1])
            if not steps and r(0,1)<.376+.134*abs(off):continue
            depth=inc-min(.204,.56*turn*off* (1 if path.aim(d+inc)>a else -1))
            shrink=r(.46,1) if not steps else r(.96,1)
            tile=(edges[k+1]-edges[k])*shrink
            pv=path.point(mid,off,(.018 if steps else r(-.018,.033)) - (0 if steps else .019*abs(off)))
            sl=0 if steps else s
            plate(bed,pv,tile-.01,max(.216,depth*r(.939,1.062)),a+r(-.152,.152)*(.265 if steps else 1),.315 if steps else .164,sl*cos(a),q=.057 if steps else r(.17,.407),side=sl*sin(a))
        for sign in (-1,1):
            for j in range(M.rand.randrange(2,9)):
                lateral=w*r(.048,1.01);h=.001-.055*(lateral/w)**2
                pt=path.point(d+r(0,inc),lateral*sign,h)
                shard(bed,pt,r(.019,.081)*(.55+.69*lateral/w))
            opening=path==A and ((sign==-1 and 52<z<61.6) or (sign==1 and 66<z<81))
            if path==B and (d<2.65 or (d<6 and sign==1)):opening=True
            if opening:continue
            radius=r(.264,.793)*(1.28 if sign==1 else .898)
            if r(0,1)<.83:
                center=path.bank(d,sign,radius*.496,-r(.216,.56)*radius-.122)
                clump(g,center,(radius,radius*r(.519,1.126),radius*r(.788,1.36)),1 if radius>.58 and r(0,1)<.35 else 2)
            if r(0,1)<.16:
                j=path.bank(d,sign,r(.096,.32),-.158)
                scrub(wild,j,r(.54,1.22))
            if r(0,1)<.64:
                pt=path.bank(d,sign,r(-.369,.101),-.067)
                fern(wild,pt,r(.267,.847),one([0,0,1,2,2]),one([4,5,7]))
            if r(0,1)<.26:
                pt=path.bank(d,sign,r(-.469,-.18),-.038);fern(wild,pt,r(.136,.306),2,3)
        d+=inc
    # 裸露的斜层岩壁。以整段路基托底，碎断面和实扫岩脉叠置。
    d=start+.4
    while d<finish:
        a=path.aim(d);x,y,z,w=path.pos(d)
        if path==B and d<2:d+=1;continue
        for sign in (-1,1):
            first=sign==1
            xoff=r(.31,1.4)
            block(g,path.bank(d,sign,xoff,-9.032),(r(2.14,3.47),r(6.71,8.224),r(2.91,5.142)),a,.451*sign,one(['a7bac5','8a9ba8','8f9ba1']),N=12)
            if r(0,1)<.83:
                block(g,path.bank(d,sign,r(2.84,5.1),-23.135),(r(4.13,6.16),r(12.66,18.97),r(6.12,10.676)),a,.327*sign,'838e97',N=11)
            if r(0,1)<.31 and z>9 and (not first or z<40):
                pine(wild,path.bank(d,sign,.68,-1.917),r(1.51,3.761),sign*r(.42,.94),a,1 if r(0,1)>.5 else 0)
        d+=r(1.648,3.092)

def standard(g,base,s=1,angle=0,tilt=.153):
    def v(u,h,z=0):return add(base,rot(((u+tilt*h)*s,h*s,z*s),angle))
    g.tube('Bark',[v(0,-.496),v(0,1.65),v(-.052,3.247),v(.015,3.846)],[.076*s,.057*s,.049*s,.026*s],'baa789',9,uvsize=.63,cap=True)
    g.tube('Beam',[v(-.278,3.234),v(1.137,3.081)],[.028*s,.038*s],'b8956b',8,cap=True)
    for t in (.22,.43,3.072,3.16):
        C.rope(g,v(0 if t<1 else -.048,t),s*.077,3,'a1805e',.025*s)
    g.tube('Cord',[v(.98,3.097),v(-.045,3.378),v(-.149,3.251)],.017*s,'b3966d',5)
    color0=one(['87402b','974325','7c3324','7b3426'])
    for a,b,length in [(0,.56,1.918),(.568,.806,2.14),(.811,1,1.589)]:
        def f(u,y):
            k=a+(b-a)*u;t=1-y
            tail=.33*(.88+.24*sin(u*20+k))*max(0,1-4*y)
            return v(.109+k*.763-.521*t*t+.055*sin(7*k+8*t)*t,3.201-.101*k-length*t+tail+.084*sin(k*8)*t,.096*sin(10*k+2*t)+.142*t*sin(4*k+7*t)+.146*t)
        g.grid('Flag',9,16,f,lambda u,j:tint(color0,.633+.302*j+.119*sin(14*u+5*j)),(.96,2.07))
        for _ in range(7):
            u=r(0,1)
            g.tube('Flag',[f(u,0),add(f(u,0),(-.081*s,-r(.046,.347)*s,.08*s))],[r(.004,.022)*s,.002*s],color0,3)
    for h in (.764,1.25):
        g.tube('Cord',[v(0,h),v(-.42,h-.13),v(-.827,-.041)],.012*s,'a98664',4)

def landmarks():
    g=group('石门·迎客松')
    M.old_pine(g,(-4.864,.014,-.24),1.347,-.083)
    pine(g,(20.153,6.793,62.64),5.283,-.935,-.017,2)
    for p,s in [((-5.85,-.193,1.03),(1.41,1.297,1.886)),((-4.381,-.184,-.237),(1.126,1.026,1.481)),
               ((-4.84,-.292,3.026),(1.575,1.194,1.571)),((1.53,-.26,1.193),(1.197,.746,1.725)),
               ((19.98,6.41,61.48),(1.84,1.128,1.858)),((19.238,6.72,61.89),(1.152,.887,1.48))]:
        clump(g,p,s,0)
        for i in range(9):
            fern(g,add(p,rot((0,.255*s[1],s[0]*r(.667,.931)),r(0,tau))),r(.35,.861),one([0,1,2]),6)
    for z in (4.861,24.42,40.16,64.1,81.9):
        d=A.length(z);pt=A.bank(d,-1,-.03,-.143)
        standard(g,pt,.91 if z<8 else r(.571,.893),-.953 if z==4.861 else r(-1.07,.416),r(-.31,.28) if z>8 else .241)
    for z in (4,15.3,21.3,35.07,41,47,53,56.25,60.1,64.99,82.8):
        d=A.length(z);h=r(3.33,6.87)
        cen=A.bank(d,1,7.37 if 10<z<25 else 4.76 if z>10 else 3.168,-2.11-(1.92 if z<24 else .33 if z<45 else 0))
        block(g,cen,(2.041+.396*sin(z*2.381),2.127+.491*sin(z*.31),2.923+.541*cos(z)),A.aim(d)-.316,.241+.165*sin(z*.142),'8799a8',N=15)
        clump(g,add(cen,(0,1.186,-.59)),(2.365,1.119,2.086),1)
        if z not in (4,15.3,21.3,47,53,56.25,64.99,60.1):pine(g,cen,h,r(-.73,.36),A.aim(d),1)
        for j in range(6):
            q=add(cen,(r(-1,1),r(.263,1.577),r(-1.62,1.684)))
            scrub(g,q,r(.793,1.316),1)
    # 路畔残损的旧索和楔钉。
    for z,span,sign in [(5.61,3.563,-1),(17.6,4.946,-1),(30.1,4.114,-1),(32.7,5.21,1),(41.5,6.155,-1),(46.68,5.213,1),(61.49,6.715,-1),(67.74,10.37,-1),(81.3,5.022,-1)]:
        last=None;count=round(span/1.18)
        for i in range(count+1):
            d=A.length(z)+span*i/count
            p=A.bank(d,sign,-.119,-.22);q=add(p,(r(-.126,.137),r(.868,1.311),r(-.08,.08)))
            g.tube('Oak',[p,q],[.071,.053],'8a755f',7,cap=True)
            t=lerp(p,q,.856)
            C.rope(g,t,.069,3,'ad9466',.023)
            if last:
                pts=crv([t,add(lerp(t,last,.5),(0,-r(.094,.217),.063)),last],5)
                g.tube('Cord',pts,.021,'bc9e69',6)
            last=t

def trestle():
    import 桥工
    g=group('临渊·悬空栈桥');j0=B.length(60.56);j1=B.length(77.67)
    n=round((j1-j0)/.258)
    def support(u,t):
        d=j0+(j1-j0)*t
        return B.point(d,(2*u-1)*(B.pos(d)[3]-.043),-.062)
    g.grid('Deck',4,n,support,'352b23',(1.2,7.04),True)
    for i in range(n+2):
        d=j0+(j1-j0)*(i-.5)/n;a=B.aim(d);w=B.pos(d)[3]
        shift,h=r(-.052,.05),-.094+r(-.007,.007)
        width=w*2+r(.036,.16);step=(j1-j0)/n
        col=one(['916f59','b7a794','9d876e','736357','957461'])
        桥工.decking(g,B,d-.5*step,d+.5*step,width,shift,h,col,3436+i)
        for t in (-1,1):
            if i%2==0:
                p=B.point(d,t*.86,-.008)
                g.tube('Iron',[p,add(p,(0,.024,0))],.025,'625448',6,cap=True)
    for t in (-1,1):
        last=None
        for i in range(13):
            d=j0+(j1-j0)*i/12;u=(B.pos(d)[3]-.069)*t
            p=B.point(d,u,-.467);top=add(p,(r(-.068,.068),r(1.447,1.714),r(-.069,.069)))
            if i%2==0:
                foot=B.point(d,.984*t,-r(14,21))
                g.tube('Oak',[foot,p],[.291,.186],'735948',9,uvsize=2.115)
                for z in (-.446,-2.268,-5.726):
                    g.beam('Oak',B.point(d,-1.64,z),B.point(d,1.64,z),.22,.242,'896d54',2.117)
                g.beam('Oak',B.point(d,-.94*t,-5.718),B.point(d,.94*t,-2.116),.186,c='966748')
                if i<12:
                    next=d+(j1-j0)/6
                    for h,mh in ((-.437,-.449),(-2.11,-5.641),(-2.36,-2.36)):
                        g.beam('Oak',B.point(d,.963*t,h),B.point(next,.963*t,mh),.212,c='795744')
            if t<0 and i==10:
                last=None
                continue
            桥工.old_post(g,p,top,i+14*(t+1))
            桥工.lashing(g,p,top,i+14*(t+1))
            if last is not None and not (t<0 and i in (10,11)):
                prev,prevtop=last
                for f in (.422,.803):
                    a=lerp(prev,prevtop,f);b=lerp(p,top,f)
                    桥工.rail(g,a,add(lerp(a,b,.46),(0,-.023,.01)),b,i+29*(t+1)+int(f*137))
                g.tube('Cord',crv([lerp(prev,prevtop,.627),add(lerp(prev,p,.5),(0,.834,.012)),lerp(p,top,.627)],4),.024,'b19366',6)
            last=p,top
            if t<0 and i==5:standard(g,add(p,(-.306,.933,-.076)),.387,-.69,-.314)
    for j in [0,3]:
        prev=None
        for d in np.linspace(j0+.46,j1-.81,6):
            p=B.point(d,-1.99 if not j else 1.91,-4.54)
            if prev:g.tube('Cord',crv([prev,add(lerp(p,prev,.5),(0,-.524,0)),p],4),.041,'65543d',6)
            prev=p
    import 松亭
    松亭.build(C,M,B,j0,j1)
    g=group('听瀑·断崖')
    block(g,(8.84,-2.246,80.71),(5.39,8.643,4.857),-.073,.22,'9aaeb9','Crag',16)
    block(g,(9.348,-14.73,81.88),(7.927,15.623,6.438),.583,.41,'8796ac','Crag',17)
    scan(g,(10.26,-.864,78.457),(4.95,7.764,2.432),'wall1',3.57,'949993',-.67)
    M.grove(g,g,74,1.156,.121)
    for i in range(11):
        a=-1.86+i*.331
        p=add((7.457,7.52,78.703),rot((0,0,2.426),a))
        q=add(p,(0,1.187,0))
        root=add(p,(0,-2.47,0))
        g.tube('Bark',[root,p,q],[.119,.092,.063],'a88c6e',8,cap=True)
        g.beam('Oak',add(p,(0,-.199,0)),(7.38,7.28,78.44),.16,.26,'71412a')
        C.rope(g,add(q,(0,-.218,0)),.075,3,'b99d73',.017)
        if i:
            g.beam('Beam',add(p,(0,-.176,0)),add(prev,(0,-.176,0)),.214,.324,'734633')
            g.beam('Beam',add(p,(0,-1.83,0)),add(prev,(0,-.211,0)),.162,c='805743')
        if i:
            for h in (.365,.913):
                g.beam('Beam',add(p,(0,h,0)),add(prev,(0,h,0)),.094,c='a17759')
        prev=p
    # 依崖伸出半圆挑台。端板收在栏杆外侧，支柱与崖边榫梁相接。
    here=(7.457,7.52,78.703)
    for i in range(17):
        a=-1.894+i*.216
        b=a+.212
        def pt(t,rad,h):return add(here,rot((0,h,rad),t))
        for y in (0,-.152):
            g.quad('Deck',pt(a,.76,y),pt(b,.76,y),pt(b,2.56,y),pt(a,2.56,y),'836858',1.223)
        g.quad('Deck',pt(a,2.56,-.152),pt(a,2.56,0),pt(b,2.56,0),pt(b,2.56,-.152),'805741',1.31)
        g.tube('Iron',[pt(a,2.331,0),pt(a,2.331,.017)],.019,'745141',6,cap=True)
    pine(g,(10.49,6.98,80.445),5.86,.612,.25,1,close=True)
    for i in range(8):
        a=r(.33,2.9)
        clump(g,add((7.74,6.921,79.02),rot((0,0,3.27),a)),r(.767,1.32),1)

def teahouse():
    from 崖楼 import gallery
    g=group('听松楼·外廊')
    gallery(C,g,(35.356,11.021,72.73),1.42,5,4.43,2.313,2,10.38,1,col='643e2e')
    gallery(C,group('听松楼·偏殿'),(43.16,10.46,66.61),.56,3,4.205,2.22,1,9.02,1,col='745140')
    gallery(C,group('洞前·吊脚栈房'),(25.592,11.314,81.712),-.376,3,3.77,2.03,1,9.134,0)
    C.roof(g,(31.61,16.31,82.96),8.126,4.29,1.07,.103,1)
    # 洞前的亭界
    for i in (-1,1):
        for j in (-1,1):
            p=(31.61+i*2.77,11.27,82.96+j*1.328)
            g.tube('CanopyRed',[p,add(p,(0,5.038,0))],.171,'92432f',12,cap=True)
            g.box('Slate',add(p,(0,1.303,0)),(.542,.85,.542),'84817c')
            g.beam('Beam',add(p,(0,4,0)),add(p,(-i*.869,4.947,0)),.154,c='8f5733')
        g.box('CanopyRed',(31.61,16.067,82.96+i*1.328),(6.887,.334,.317),'915137')
        C.lantern(g,(31.61+i*2.23,15.121,81.59),1.31,'ffac49',.332)
    for z in (64.21,69.37,74.83,80.86,86.73,90.27):
        d=A.length(z)
        p=A.bank(d,1,-.22)
        for j in range(M.rand.randint(2,5)):
            q=add(p,(r(-.132,.384),.008,r(-.54,.53)))
            if j==0:C.barrel(g,q,.397,.818,1)
            else:C.sack(g,q,r(.221,.301))
    for k in (84.256,86.49,89.327):
        d=A.length(k)
        for i in (-1,1):
            p=A.bank(d,i,.113)
            g.tube('Oak',[p,add(p,(0,2.789,0))],.081,'91633d',9)
            C.lantern(g,add(p,(0,2.016,0)),.856,'ff7b32',.44)
    # 三只烧炭火盆，不经墙面反射也要能在远处辨出入口。
    for p in [(27.03,13.474,91.94),(30.14,13.29,92.63),(33.884,12.28,86.396)]:
        x,y,z=p;g.loft('Iron',[(x,y+h,z,r0,r0)for h,r0 in ((0,.42),(.19,.396),(.31,.177),(.72,.148),(.91,.46),(1.091,.492))],'665043',12)
        coals=random.Random(round(z*8829))
        g.ball('Flame',add(p,(0,1.057,0)),(.426,.033,.426),'c5370f',18,6)
        for h,rad in ((.901,.451),(1.004,.488),(1.08,.503)):
            g.tube('Iron',loop((x,y+h,z),rad,Y,27),.019,'65544a',6,True)
        for i in range(29):
            a=tau*i/29
            start=add(p,(.483*cos(a),1.003,.483*sin(a)))
            g.tube('Iron',[start,add(start,(.027*cos(a),.001,.027*sin(a)))],[.017,.012],'986e4c',6,cap=True)
        for j in range(36):
            k=.336*coals.random()**.52
            a=tau*coals.random()
            p0=add(p,(cos(a)*k,1.079+coals.random()*.029,sin(a)*k))
            g.ball('Bark',p0,(coals.uniform(.054,.12),coals.uniform(.036,.079),coals.uniform(.047,.106)),
                   coals.choice(['39322b','654337','4a3831','a04b24']),6,4)
        for i in range(7):
            org=add(p,(r(-.233,.233),1.096,r(-.233,.233)))
            turn=r(.175,.302);side=r(-.113,.143);height=r(.31,.62)
            for b in (0,1):
                lo=len(g.verts)
                for j in range(15):
                    k=j/14;f=i*2.657+k*9+b*1.219
                    w=(1-k)**.733*(.139-.045*b)*(.917+.158*sin(f+1.1))
                    q=add(org,(.064*sin(f*.7)*k+side*k+.061*b*cos(i), k*height*(1+.261*b),.049*sin(f)*k+.032*b))
                    for l in range(9):
                        a=l*tau/8
                        g.point(add(q,(max(.001,w)*cos(a),.014*sin(a+f)*k,max(.001,w)*sin(a))),
                                (l/8,k),tint('fb811b',.775+.195*sin(a+f)))
                g.connect('Fire',lo,8,14,True)
        C.spot(add(p,(0,1.476,0)),2.14)

def riverbend(t):
    return -.511*t-5.433+10.54*sin(.08*t-1.182)+.921*sin(.222*t-.688)
def valley():
    # 山口向西俯看的禾川。水绕数道薄田，远处的炊烟与山下的渡头遥相呼应。
    g=group('远埠·禾川河谷')
    def river(t):
        return (riverbend(t),-20.532+.002*t,t)
    def point(t,d=0,h=0):return add(river(t),(d,h,0))
    g.grid('FarRiver',6,246,lambda u,v:point(-138+461*v,(u-.5)*47.46),'9eb4c1',(3,48),True)
    for sign in (-1,1):
        def land(u,v):
            t=-138+461*v
            return point(t,sign*(4.84+u*133+1.091*sin(t*.169)+1.14*sin(t*.064+sign)),.43+4.216*u+9*u*u+1.316*u*sin(t*.0643+sign))
        g.grid('Field',15,340,land,lambda u,v:tint('87854e',.648+.211*sin(v*108+u*16)+r(.028,.28)),(9,26.2),sign>0)
        for i in range(184):
            t=r(60.265,221.311);d=r(.011,.313)
            v=(t+138)/461
            a=land(d,v)
            if i<132:
                k=r(.025,.078);h=r(.004,.021)
                g.grid('Field',2,4,lambda x,y:add(land(d+k*x,v+h*y),(0,.407,0)),one(['aaa766','959351','beb074','bda565','83864e','cab671']),(1,1),sign>0)
            if r(0,1)<.814:
                s=r(1.169,3.016)
                M.crown(g,add(a,(0,.64*s,0)),s,0)
                g.tube('Bark',[a,add(a,(0,.59*s,0))],.17,'574731',3)
        for k in range(66):
            t=one([93,106,136,155,169,188])+r(-8.71,8.5); d=r(.045,.143)
            x,y,z=land(d,(t+138)/461)
            w=r(1.621,2.486);h=r(1.314,1.941)
            g.box('Wall',(x,y+h*.428,z),(w,h,w*.814),one(['8a8276','aea68b','9f968a','756d62']))
            for s in (-1,1):
                g.quad('Roof',(x-w*.61,y+h*.874,z+s*w*.54),(x+w*.61,y+h*.874,z+s*w*.54),(x+w*.61,y+h+.74,z),(x-w*.61,y+h+.74,z),'454b4e',3)
    # 薄田间的土埂和两岸林带沿河走向生长。小舟只有近处可见一角旧帆。
    state=M.rand.getstate()
    for sign in (-1,1):
        for j in range(234):
            t=r(4,186)
            d=r(5.93,20.4) if t<68 else r(6.75,10.171)
            pos=point(t,sign*d,.487+(d-6)*.097)
            h=r(.62,2.23)
            if r(0,1)<(.97 if t<68 else .41):M.crown(g,add(pos,(0,.36*h,0)),h,0)
        for i in range(27):
            t=50+i*5.21
            dev=sign*r(9.36,18.71)
            pts=[point(t+.54*k,dev+.67*sin(k*.183),.515+.041*(abs(dev)-6.))for k in range(9)]
            g.tube('Field',pts,.138,'968657',3,uvsize=3)
        for j in range(5):
            for i in range(86):
                t=52+i*1.94
                d=(6.3+j*8.33)+1.673*sin(t*.123+.5*j)
                if r(0,1)<.41:continue
                a=point(t,sign*d,.64+.11*(d-6.24))
                if t<81 or j>=3:M.crown(g,a,r(.58,2.16),0)
    M.rand.setstate(state)
    for t in (68.134,82.31,87.524,108.51,116.63,125.31,139.623,154.621,174.11):
        a=point(t,r(-3,3),.12)
        turn=atan2(riverbend(t+1)-riverbend(t-1),2)
        g.box('Beam',a,(1.061,.471,3.931),'6b5945',turn)
        g.tube('Bark',[a,add(a,(0,2.684,0))],.058,'997246',4)
        g.face('Cloth',[add(a,(0,.93,0)),add(a,(1.43,.86,0)),add(a,(.246,2.39,0)),add(a,(0,2.59,0))],'aca18a')
    def rockspur(base):
        # 亭下这段岩脊和近坡相接。沿旧岩的横圈和竖肋插值，迎水面错出斜层。
        from 层峦 import band,grain,drape,canopy
        rings=np.asarray(base.verts).reshape(-1,base.tri['Distant'][2],3)
        grid=np.array([crv(row.tolist(),3) for row in rings])
        grid=np.array([crv(col.tolist(),3) for col in grid.swapaxes(0,1)]).swapaxes(0,1)
        grid[:,-1]=grid[:,0]
        x,y,z=grid.transpose(2,0,1)
        face=band(y,-23,-14)*(1-band(z,109,124))*(1-band(x,-16,-8))
        bend=grain(.21*x+.07*z,.18*y+.06*z,1421)
        joint=grain(.46*x-.16*z,.73*y-.18*x+.07*z+.7*bend,3715)
        chip=grain(.67*x-.19*z,.83*y,3435)
        shelf=np.tanh(2.6*joint)
        y+=face*(-1.68+.86*bend+.31*chip+.22*shelf)
        x-=face*(.44*bend+.16*chip)
        z-=face*(.36*shelf+.32*bend+.19*chip)
        shade=(.78+.12*bend+.17*joint+.13*chip)*(.69+.31*band(y,-18,-5))
        start=len(g.verts)
        first=len(g.tri['Crag'])
        drape(g,grid,shade[:,:,None]*[126,129,119],'Crag',True)
        # 从真实上坡面抽取树根，让成片的矮林沿岩台生长，凹口留出深色石纹。
        ids=np.asarray(g.tri['Crag'][first:]).reshape(-1,3)-start
        pts=grid.reshape(-1,3)[ids]
        normals=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
        area=np.linalg.norm(normals,axis=1)
        normals/=np.maximum(area[:,None],1e-7)
        mid=pts.mean(axis=1)
        x,y,z=mid.T
        grove=band(grain(.24*x,.26*z,9107),-.61,.44)
        density=area*np.maximum(normals[:,1]-.13,0)*(.08+grove)
        density*=band(y,-19,-10)*(1-band(z,110,121))*(1-band(x,-16,-10))
        if not density.any():return
        pick=np.random.default_rng(801).choice(len(ids),min(117,np.count_nonzero(density)),replace=False,p=density/density.sum())
        state=M.rand.getstate()
        leaves=len(g.tri['Spray'])
        try:
            M.rand.seed(82722)
            for j in pick:
                h=r(.46,1.23)*(.74+.37*grove[j])
                root=tuple(mid[j]-normals[j]*h*.15)
                canopy(g,root,h,one(['4c5946','5b6449','53604d','646c4e']),h>.93)
        finally:
            M.rand.setstate(state)
        # 谷底的旧杂树会随旧田岸一并清理，岩生树梢单独用针叶图集。
        tips=g.tri['Spray'][leaves:]
        del g.tri['Spray'][leaves:]
        for k in set(tips):
            u,v=g.uv[k]
            g.uv[k]=(.007+.223*u,.571+.422*v)
        g.tri['Cedar'].extend(tips)
    for i in range(32):
        z=r(-15,71) if i<16 else r(115,173)
        x=r(-134,-94) if i<16 else r(-26,-9)
        p=(x,-28.37,z);w=r(7,17)
        # 保留河谷原有的随机序列，仅重建亭前临河的第 23 块基岩。
        base=Geo('亭下迎水坡') if i==22 else g
        # 第 23 块只作插值用的侧壁母线，交给 rockspur 重建完整外形。
        block(base,p,(w,r(5,16)*(1.75 if i>16 else 1.06),w*1.58),r(-.45,.45),.324,'749dab','Distant',15,cap=base is g)
        if base is not g:rockspur(base)
    # 河的外侧用几道林岸衬托，不让水纹连成一片。
    for i in range(379):
        t=r(68,199);side=one([-1,1])
        p=land(r(.004,.11),(t+138)/461) if side==1 else point(t,-r(5,16),.478)
        s=r(.53,1.43)
        M.crown(g,add(p,(0,s*.49,0)),s,0)
    # 绕山深处填满，不让广角俯看时露出天底。
    g.grid('Distant',12,12,lambda u,v:((u-.5)*1211,-62.9,(v-.5)*1211),'667f8a',(7,7),True)

def grotto():
    # 洞口与主岩层共享内外边线。洞内逐段收紧偏转，退到谷口仍有厚实的坡眉。
    g=group('崖门·洞顶褶皱')
    center=(40.46,8.12,86.14)
    def ring(u,v):
        a=pi*(u-.084)*1.184
        k=.073*sin(5*a+.6)+.038*sin(16*a-1.3)+.017*sin(44*a+.811)
        k+=.044*sin(13*a+v*15)+.014*cos(41*a+v*41)
        inner=max(0,-v);outer=max(0,v)
        R=1-.473*inner+.59*outer+.13*(1-exp(-2.95*outer))
        x=cos(a)*(1+k)*20.171*R+.937*sin(a)-7.62*inner**2
        y=sin(a)*(1+.76*k)*16.51*R+.186*x+1.832*inner
        z=1.914*sin(a+.566)+1.307*sin(3*a+1.31)+.917*sin(7*a-.4)+.77*k*9.13+inner*29.45+outer*10.31-5.18*sin(outer*4.75)
        xx,yy,zz=add(center,(max(x,-24.84+.235*outer),y,z+max(0,1.81*cos(a))-1.02))
        # 从崖面进深处抬高天然拱腹，让候门灯笼和火盆上方有排烟的空间。
        # 内外两层使用同一高度函数，避免沿洞口剪出裸露的三角断边。
        edge=abs(xx-28.87)
        if edge<8.24 and 80<zz<102:
            wt=听泉洞.ease(8.24,3.82,edge)*听泉洞.ease(80,87,zz)*(1-听泉洞.ease(98,102,zz))
            arch=20.683-.064*edge**2+.119*sin(xx*3.417+zz)+.174*cos(1.962*zz-xx)
            yy+=max(0,arch-yy)*wt
        return xx,yy,zz
    for sign in (-1,1):
        n=28;k=84;st=len(g.verts)
        for j in range(n+1):
            t=sign*j/n
            for i in range(k+1):
                a=i/k
                p=ring(a,t)
                f=(.136*exp(12.27*t)+.016 if t<0 else .321+.641*(1-exp(-14*t)))
                g.point(p,(a*12.51+.26*sin(t*11+a*18),t*6.31+.097*sin(23*a+t*6)),tint('acbdd1',f*(.899+.112*sin(42*a+t*7)+.182*cos(9*a+t*4)+.087*sin(87*a+t*11))))
        g.connect('Cavern' if sign<0 else 'Crag',st,k,n,sign>0)
    for i in range(84):
        a=r(.126,.872)
        p=ring(a,r(.291,.99))
        s=r(1.071,4.243)
        block(g,p,(s*r(1.071,2.323),s*r(.281,.847),s*1.037),r(-.409,.218),r(.213,.534),'738499','Crag',12)
        if i%2:scrub(g,add(p,(0,s*.743,-s*.362)),s*.928,0)
    M.grove(g,g,204,1.557,.141,clip=lambda x,y,z:y>22 and z<104)
    state=M.rand.getstate()
    M.rand.seed(735648)
    for i in range(24):
        side=1 if i%2 else -1
        q=side*r(2.93,5.384)
        z=r(87.46,94.41)
        p=(28.87+q,19.811-.0571*q*q+.139*sin(2*z),z)
        block(g,p,(r(.694,1.096),r(.69,1.438),r(1.414,2.071)),r(-.355,.244),r(-.172,.172),one(['6a6e6a','767970','818888']),'Crag',11)
    # 山门左肩是一段沿火塘凿开的错层岩壁。两层交错石基咬进山体，保留盐道净宽。
    for j in range(3):
        block(g,(23.62+.183*j,14.21+1.719*j,90.75),(1.766,2.372,3.476),
              -.091,.217,'7e8789','Cavern',16)
    for j in range(18):
        z=88.61+(j%4)*1.102+r(-.28,.28)
        y=13.819+(j//4)*1.277+r(-.31,.21)
        x=24.767+.117*(y-13.61)+r(-.247,.093)
        clump(g,(x,y,z),(r(.514,.724),r(.936,1.453),r(.862,1.481)),1,
              r(-.73,-.278),one(['737973','828788','706f66']))
        if j%3==0:
            fern(g,(x+.536,y-.493,z),r(.362,.74),1,6)
    M.rand.setstate(state)
    g=group('幽窟·深处')
    block(g,(25,8.87,108.06),(18.652,15.246,9.868),-.14,.16,'212329','Crag',17)
    block(g,(18.077,6.05,96.61),(8.12,10.84,9.45),-.13,.36,'434347','Crag',12)
    block(g,(46.928,10.8,104.138),(14.18,14.83,12.45),.357,.16,'313339','Crag',15)
    block(g,(32.261,2.47,93.736),(14.39,9.21,10.54),0,.044,'626267','Crag',15)
    for j in range(17):
        p=ring(r(.26,.78),r(-.576,-.085))
        h=r(1.427,4.347)
        g.tube('Crag',[p,add(p,(-.134,-h*.555,.381)),add(p,(.196,-h,.439))],[h*.267,h*.131,.038],'59616b',7,uvsize=4.79)
    # 从岩缝深处看得见一架绕行的木廊，提灯必须悬在梁下。
    for i in range(9):
        x=33+i*1.766;h=14.13+.224*i;z=93.852+sin(i*.846)*1.53
        g.box('Deck',(x,h,z),(1.944,.232,3.127),'674a3c',-.11)
        for t in (-1,1):
            p=(x,h,z+t*1.08)
            g.tube('Bark',[add(p,(0,-8,0)),add(p,(0,3.155,0))],.128,'66503b',7,uvsize=1.44)
            if i:
                q=add(prev,(0,0,1.08*t))
                for up in (.865,3.123):g.beam('Beam',add(p,(0,up,0)),add(q,(0,up,0)),.142,c='734a32')
                g.beam('Beam',add(p,(0,-3.26,0)),q,.18,c='553c30')
        if i%2==1:C.lantern(g,(x,h+2.25,z-1.372),.856,'ff822d',.542,False,True)
        prev=(x,h,z)
    for key in ('Crag',):
        if key in g.tri:g.tri['Cavern'].extend(g.tri.pop(key))
    # 入口后的一道木寨墙，隐藏洞背并限定本场景的行走终点。
    g.box('Deck',(28.91,15.661,94.263),(10.72,6.638,.318),'422d22',uvsize=2.744)
    for j in range(26):
        x=24.36+.394*j
        g.tube('Bark',[(x,10.24,94.014),(x,19.03,94.014)],.134,'775039',7,uvsize=1.096)
    for h in (13.45,14.53,16.257,18.3):g.box('Beam',(29.051,h,93.771),(10.704,.291,.316),'62402e')

def mountains():
    M.ranges(C,(-34,0,43))
    # 沿峡谷排布的大地形分为主脊、次脊、风化斜壁和断层下的林带。
    M.rand.seed(8173)
    g=group('层山·断崖')
    for x,y,z,w,h,d,a in [
      (94,5,64,20,58,38,0),(78,-8,31,22,59,38,.3),(59,-15,-22,34,62,49,-.25),
      (4,-18,-79,32,40,22,.62),(-49,-20,-42,18,31,27,.81),(-65,-17,-51,21,29,18,0),
      (-23,-15,167,16,35,29,-.21),(-8,-9,131,18,41,19,.421),(27,3,146,28,71,38,.276),
      (62,8,149,22,66,29,.421),(89,9,93,12,41,24,.36),(-8,-26,124,14,39,15,-.13),
      (22,-15,118,13,39,12,.17),(29,-19,109,16,22,10,-.4),
      (61,-23,42,10,46,15,.17),(32,-26,18,9.7,38,17,.36),(17,-29,-9,7,37,11,-.41)]:
        block(g,(x,y,z),(w,h,d),a,.557,'899ab1','Crag',24)
        for j in range(5):
            k=r(.5,1)
            block(g,(x+r(-.764,.865)*w,y+.371*h,z+r(-.844,.512)*d),(w*.462,h*.75*k,d*.46),a+.143,r(.037,.642),'8fa1af','Crag',14)
    # 地层断面有唯一纹理坐标，结合下层基岩遮住开放的背面。
    slabs=[
     (-12.07,-5.47,108.36,14.31,10.56,4.68,2.49,1,-.635),
     (-5.428,7.76,110.53,17.4,14.51,5.062,2.927,0,-.649),
     (-5.467,-9.577,101.611,26.12,15.9,6.711,3.24,1,-.437),
     (5.571,-20.643,86.84,24.76,12.26,6.46,3.12,1,-.514),
     (14.91,-8.96,99.22,18.527,12.61,6.713,3.263,0,-.448),
     (68.95,24.965,67.392,15.563,17.695,6.783,3.741,0,-.267),
     (59.77,-8.06,56.82,20.545,18.32,7.871,4.11,1,-.468),
     (39.654,4.131,37.39,22.18,12.862,6.71,4.45,0,-.464),
     (21.8,-6.27,30.41,17.73,12.71,5.424,4.388,1,-.131),
     (16.17,-7.21,7.036,15.35,10.258,5.133,4.31,0,-.379),
     (13.67,-9.96,-7.62,18.21,16.51,5.31,4.764,1,-.482),
     (-10.318,1.89,-19.718,14.21,10.42,6.374,-.16,1,.289)]
    for j,(x,y,z,w,h,d,a,l,b) in enumerate(slabs):
        if j%3==0:g=group('峰壁·折岩'+str(j//3+1))
        scan(g,(x,y,z),(w,h,d),'wall'+str(l),a,'a9b7c3',b)
        if j%3==2:
            M.grove(g,g,488,1.891,.25,('Rift',),lambda x,y,z:y>-17 and (z>81 or x>25 or x<3))
    # 斜向下坠的岩坡遮住岩样开放的侧边，向下渐次接入林海。
    g=group('峰岭·林坡')
    for i in range(31):
        t=i/30
        w=r(4.81,8.1)
        x=-32+28*t;z=97.16+11.124*t
        y=-21.91+23*t+3.431*sin(9*t)+r(-1.61,1.207)
        block(g,(x,y,z),(w*1.114,w*1.757,w*1.097),-.317,.621,'96a79f','Crag',12)
    for i in range(16):
        x=r(-33,-17);z=r(121,146)
        block(g,(x,-10.63+.421*(x+24),z),(r(5,11),r(7,18),r(5,12)),-.43,.413,'95a19b','Crag',11)
    M.grove(g,g,1256,2.499,.175)
    # 谷口大瀑布，水帘错落，中间露出岩脊。
    g=group('瀑·背岩')
    scan(g,(-4.191,8.377,102.894),(9.453,15.282,5.657),'wall0',3.32,'b1bfd2',-.23)
    block(g,(-4.16,4.18,103.354),(6.519,18.78,5.193),-.276,.121,'8999af','Crag',15)
    M.falls(C,(-3.61,21.872,96.36),5.6,27.34,.134,5.27)
    M.falls(C,(-5.58,-2.227,90.147),7.35,35.3,.44,4.23)
    for j in range(31):
        k=r(1.433,4.13)
        p=(r(-8.16,-1.733),-7.11+r(-1.77,1.323),r(91.276,95.052))
        block(g,p,(k*1.345,k*.846,k),-.297,.24,'8794a4')
    M.grove(g,g,278,1.833,.19,clip=lambda x,y,z:y>2.717)
    g=group('岭·谷中伏脊')
    for j in range(20):
        p=(-12.13+j*1.45,-23.69+j*.763,66.12+j*.79);k=r(3.663,8.731)
        block(g,p,(k*.82,k*1.809,k*1.18),.429,.389,'94a6b3','Crag',13)
    M.grove(g,g,290,1.832,.138)
    M.rand.seed(782)
    valley()

def backslopes():
    # 看向谷外时也有近、远两个山坳。从峡底以外重新起坡，林带沿水系收拢。
    axes=[(-54.,-16.,32.,17.,.34),(-91.,31.,52.,26.,.16),(-124.,69.,37.,22.,-.37),
          (-56.,-79.,29.,33.,.07),(5.,-72.,27.,23.,.75),(-123.,-22.,49.,23.,.32)]
    def western(x,z):
        # 层状岩地表，岭上的高频扰动向河滩逐渐消失。
        mid=riverbend(z)
        d=mid-x
        tax=clamp((d-4.87)*.05)
        cut=clamp((d-8.17)*.026)
        q=x+.211*z
        f=sin(.057*q+.019*z)+.533*sin(.173*q+.099*z)+.29*sin(.291*q-.266*z)+.16*cos(.766*q+.474*z)
        main=0
        for X,Z,w,h,a in axes:
            xx=x-X;zz=z-Z
            k=((xx+a*zz)/w)**2+((zz-.361*xx)/(.714*w))**2
            main+=h*math.exp(-1.17*k)
        y=-20.23+tax*(3.1+1.55*sin(.147*z-.087*x)+1.77*f)+cut*(2.943+1.221*f+.571*main)+clamp((d-73)/55)*(10.13+3.79*f)
        return x,y-7*(1-tax),z
    # 分两边各有自己的剔除范围。山脚栽布树冠，上端老松切出参差的天际线。
    for section in range(2):
        g=group('谷外·西坡'+str(section+1))
        ox=[-178,-95][section]
        xs=68;zs=167
        def node(u,v):
            x=ox+u*83;z=-105+v*240
            return western(x,z)
        def tone(u,v):
            sh=.736+.124*sin(23*u+6*v)+.079*sin(21*v+5*u)+r(-.041,.057)
            return tint('83948a',sh)
        g.grid('Crag',xs,zs,node,tone,(13,24),True)
        for i in range(91):
            x=ox+r(.1,82.9);z=r(-84,102)
            x,y,z=western(x,z)
            if y<-12:continue
            a=r(2.6,7.9)
            block(g,(x,y-a*.634,z),(a*1.432,r(.66,1.091)*a,a*.73),.656,.45,one(['758789','7c8c91','74838e']),'Crag',10)
        # 针叶簇紧贴地形，留出河和田塍的开口。
        for i in range(3025):
            p=node(r(.016,.965),r(.04,.91)); x,y,z=p
            if y<-17.36:continue
            s=r(1.32,4.124)
            if i<639 and r(0,1)<.26:
                pine(g,p,s*r(1.61,2.59),r(-.44,.35),r(-.6,.6),0)
            else:
                M.crown(g,add(p,(0,.21*s,0)),s,0)
    g=group('谷外·溪口')
    # 近处崖底与两岸之间接续，不让远景山地裸露成一整片平地。
    for j in range(38):
        z=-37+j*2.69
        w=r(3.37,6.78)
        p=(-11.77-3.67*sin(z*.127),-24.57+2.91*cos(z*.139),z)
        block(g,p,(w*1.44,r(6.21,12.712),w*1.34),-.51,.389,'758391','Crag',13)
    M.grove(g,g,437,1.87,.069,clip=lambda x,y,z:y>-14.77)
    g=group('谷外·山背')
    for j in range(27):
        z=r(-63.26,-28.36);x=r(-43.31,24.84)
        k=r(4,12.88)
        block(g,(x,-15.6+1.378*sin(z*.08),z),(k*1.187,k*1.63,k),.312,.381,'8696a4','Crag',9)
    M.grove(g,g,476,3.1,.192,clip=lambda x,y,z:y>-11)
def ledges():
    # 山径的右侧以与山体相同走向出露的长斜层为主，崖缝保留暗部和少量蕨类。
    g=group('岭·斜层')
    for i in range(6):
        x,y,z,l,h,angle,slant=[
          (14.42,-8.078,11.82,13.77,7.444,4.169,-.474),
          (24.161,-5.28,28.36,14.36,8.076,4.21,-.397),
          (32.668,-4.66,49.77,17.337,9.496,4.6,-.399),
          (39.176,1.621,57.311,13.437,10.646,4.2,-.197),
          (55.77,10.794,70.52,13.22,14.62,3.847,-.23),
          (51.64,9.136,85.288,11.217,8.038,4.29,-.383)][i]
        for j in range(17):
            f=r(-.93,.93)
            p=add((x,y,z),rot((l*f,h*r(-.64,.497)+slant*l*f,r(.224,2.653)),angle))
            sz=r(2.384,4.538)
            block(g,p,(sz*1.416,sz*.374,sz*.547),angle+r(-.207,.323),slant+r(-.087,.04),one(['92a4b8','7c8d9b','8f9caa']),'Crag',12)
    M.grove(g,g,328,1.553,.126)
    # 沿着崖廊背后的山坡砌挡土墙，与吊脚楼和石阶相接。
    g=group('崖楼·山墙')
    for x,y,z,w,h,d,a in [(38,4.014,71.637,7.71,6.734,8.57,.066),(42.37,2.473,70.83,6.732,7.128,7.78,.093),(24.74,1.476,83.399,9.056,9.195,7.128,-.426)]:
        g.box('Mortar',(x,y-h*.412,z),(w,h*2.46,d),'8da5be',a,3.986)
        for j in range(23):
            p=add((x,y,z),rot((r(-.54,.54)*w,r(-.47,.56)*h,-.511*d),a))
            clump(g,p,r(.677,2.186),1)
    # 瀑流的源头在斜岩槽中，前景留几段断水的岩坎，水沿石缝垂挂。
    g=group('瀑·进水峡')
    for i in range(19):
        t=i/18
        p=(-6.531+t*6.162,19.849+1.862*t+r(-.334,.63),96.451+r(-.38,.79))
        k=r(.649,1.439)
        block(g,p,(k*1.382,k*.376,k*.883),-.333,.131,'9aa6b8','Crag',9)
    for p,s in [((-6.221,7.68,93.014),(1.78,2.12,1.43)),((-2.641,1.58,92.31),(1.844,1.257,1.678)),((-3.139,15.036,94.736),(1.383,.85,1.191))]:
        block(g,p,s,.35,.217,'9ba9b2','Crag',13)
    for p,s in [((-4.642,19.086,99.128),(4.39,2.66,2.376)),((-1.141,3.542,96.912),(1.987,10.97,4.62)),((-7.431,8.72,97.972),(1.8,9.62,4.92))]:
        block(g,p,s,.026,.29,'9eadb1','Crag',17)
    # 远处保留一道受光峡谷，在雾层之间形成相互错动的边缘。
    g=group('峰岭·层林')
    for j in range(19):
        p=(-106+j*3.968,-22.17,186.17+9*sin(.51*j))
        w=r(8,18)
        block(g,p,(w*.95,w*1.78,w),.03,.42,'7a8d96','Distant',13)
    M.grove(g,g,311,3.18,.14,keys=('Distant',))

def skycuts():
    # 狭谷背后三列互相切开的脊线。用两坡不同斜率的褶皱形成山鞍，低谷保留云和田垄的视线。
    for k,(z0,x0,span,base,peaks,col) in enumerate([
        (361,-338,426,22.61,[(-.957,48,.111),(-.716,63,.127),(-.583,51,.063),(-.412,54.8,.115),(-.332,46,.061),(-.196,66.8,.136),(-.064,55,.061)],'a2adb2'),
        (258,-241,292,6.14,[(-.861,46,.173),(-.647,39,.103),(-.567,31,.103),(-.411,21,.128),(-.27,34,.102),(-.182,37,.135),(-.076,42,.131)],'7f939f'),
        (184,-190,236,-5.7,[(-.785,27,.121),(-.647,23,.084),(-.531,14,.113),(-.337,10,.125),(-.249,17,.072),(-.163,23,.145),(-.018,26,.13)],'738590')
    ]):
        g=group('层山·谷外脊'+str(k+1))
        def ridge(u,v):
            x=x0+u*span
            q=x+z0*.043*(1-v)+2.94*sin(.174*x+v*2.018+k)
            z=z0*(.824+.176*v)+6.34*sin(q*.131+3.31*v)+3.421*sin(q*.31-v*.842)
            a=q/z0
            h=max([base]+[t-z0*abs(a-w)*(.688 if a<w else .543)*(.215+.079/b) for w,t,b in peaks])
            rift=sin(q*.225+v*2.71)+.513*cos(q*.38-v*1.46)+.317*sin(q*.933+v*2.21)
            h+=rift*(1.457+.182*k)+.431*cos(x*2.738)-2.73*abs(sin(.081*x-v*1.712))
            # 两端向地面淡出，站在栈桥侧看也不会露出截面。
            bend=clamp(min(u,1-u)*7.6)
            h=-52+(h+52)*bend*bend*(3-2*bend)
            return x,-58*(1-v)+h*v,z
        def tintSlope(u,v):
            x=x0+u*span
            g0=sin(.173*x+v*3.753)+.445*cos(.561*x-v*2.584)+.317*sin(1.187*x+1.002*v)
            return tint(col,(.617+.178*v+.148*g0)*r(.859,1.104))
        g.grid('Distant',328,17,ridge,tintSlope,(32,6),True)
        if k==2:
            for j in range(614):
                x,y,z=ridge(r(.037,.94),r(.824,1))
                a=r(.618,1.76)
                M.blade(g,'Spray',(x,y-.445*a,z),(0,1.21*a,.097),(a,0,.03),(0,0,1,1),one(['46513b','53604f','536252']))
def carved():
    from 山门细作 import crown_rocks,under_gallery,rope_walk
    crown_rocks(C);under_gallery(C);rope_walk(C,A)
def generate():
    for j,(a,b) in enumerate(zip([-9,10.76,22.36,38.33,55.02,66.81,80.74],[10.76,22.36,38.33,55.02,66.81,80.74,93.19])):
        breadthway(A,A.length(a),A.length(b) if b<92 else A.length(93.),'山径'+str(j+1))
    breadthway(B,.316,B.length(60.96),'临渊')
    breadthway(B,B.length(77.27),B.l+.397,'问水台')
    for draw,seed in [(landmarks,71),(trestle,122),(teahouse,55),(grotto,233),(mountains,103),(ledges,641),(backslopes,7912),(carved,12731),(skycuts,87)]:
        M.rand.seed(seed);C.rng.seed(seed+13);draw()
    import 山雨
    山雨.build(C,M,A,B)
    import 檐下
    檐下.build(C,M,A,B)
    听泉洞.build(C,M,A,B)
    import 桥工
    桥工.align(C)
    # 木构和通行位置落定后，只在外露崖背与近景岩面做最后一次细分，随后统一烘焙。
    import 崖色,石隙
    崖色.build(C,M,A)
    石隙.build(C,M,A)
    # 灯芯与钟轴直接随几何导出，互动、实景和离线取景共用定位。
    import json
    (ART/'Scape/Echo.json').write_text(json.dumps({
        'pivot':听泉洞.PIVOT,'level':听泉洞.POOL,
        'sites':[round(float(q),5) for lamp in 听泉洞.lights for q in lamp]
    },ensure_ascii=False,indent=2)+'\n')
    with (ART/'Scape/Paths.bytes').open('wb') as f:
        f.write(b'LR01');A.export(f);B.export(f)
    assert all(len(g.verts)>0 for g in C.allparts)
    print('各区顶点',[(g.name,len(g.verts))for g in C.allparts if len(g.verts)>25000])
    if '--素坯' not in sys.argv:
        import 檐影
        檐影.SKIP.update({'Spray','Veil','Fire','Torrent','CavePool','Drizzle'})
        layers={}
        for base in [(-12,-4,-9),(-2,-3,24),(10,1,54),(17,6,83),(14,4,111)]:
            檐影.ORIGIN=np.array(base,'f4');檐影.STEP=np.float32(.157)
            檐影.SHAPE=(190,110,258)
            檐影.bake(C.allparts,layers)
    M.lamp_bake(C)
    save('Ridge',C.allparts,C.exportLights)
    print('灯火',len(C.lights),'材质',sorted(set(k for g in C.allparts for k in g.tri)))
if __name__=='__main__':generate()
