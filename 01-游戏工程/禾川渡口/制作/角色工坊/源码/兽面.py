"""豆豉、獾差、听瓮郎和巡山小妖。沿吻部到枕骨的截面造头，耳根、眼眶与鼻面分别取点。"""
from 作坊 import *
from 眼羽 import eyes

def ear(a,s,start,w,h,d,design,fur,inside):
    bat=design=='翼耳'
    mouse=design=='圆耳'
    bone=a.joint(('左' if s<0 else '右')+design,5,start,add(start,(s*d,h,-.028)))
    g=a.part(('左' if s<0 else '右')+'耳 · 耳缘和耳轮',bone)
    r=a.r
    def point(u,v,k=0,back=False):
        t=tau*u
        x,y=sin(t)*v,(.5+.5*cos(t)*v)
        wide=1.047-.642*y if bat else .8+.292*y
        if bat:
            x+=.113*sin(3*t)*v**2-.084*sin(6*t)*v**3-.047*cos(11*t)*v**4
            y+=.034*sin(4*t)*v**2+.024*cos(t*8)*v**3
        if mouse:x+=.045*cos(5*t)*v*v
        z=(-.008-.027*(1-v*v) if back else -.019+.03*v*v)-y*.034-x*.022
        fine=.0028*sin(12*t+2*y)*v*v+.0015*cos(5*t-7*v)*v
        return add(start,(s*(w*wide*x+d*y),y*h+.002*sin(3*t)*v,z+fine+k))
    g.grid('Fur',78,18,lambda u,v:point(u,v,back=True),lambda u,v:tint(fur,.815+.151*v+.065*sin(tau*11*u+v*4)),flip=s<0)
    g.grid('InnerEar',78,23,point,lambda u,v:mix(tint(inside,.633+.352*v+.163*cos(8*tau*u)*v),fur,ss(.717,1,v)),flip=s>0)
    edge=[point(t/86,.96) for t in range(87)]
    g.tube('Fur',edge,.0051 if bat else .0068,tint(fur,1.21),8,True)
    g.grid('Fur',78,3,lambda u,v:lerp(point(u,1),point(u,1,back=True),v),fur)
    g.arc('InnerEar',[point(.457,.973,.003),point(.35,.511,.001),point(.35,.321,.004),point(.851,.51,.002),point(.886,.809,.002)],.00434,tint(inside,1.12),6,5)
    if bat:
        for j in range(16):
            t=r(-.283,.368)
            p=point(.461,.681,.002)
            v=point(t,.895,.002)
            mid=point(t+.085,.415,.002)
            g.strand('InnerEar',[p,point(t+.206,.19,.002),mid,point(t+.018,.663,.002),v],.00159,tint(inside,.49),5,5)
            for i in (-1,1):
                g.strand('InnerEar',[mid,point(t+.066,.534,.002),point(t+.047*i,.741,.002)],.00083,tint(inside,.63),4,3)
    for j in range(293 if not bat else 147):
        u=r(.0,1);p=point(u,r(.786,.978),.003)
        drift=(s*r(-.008,.009),r(.004,.022),r(.001,.012))
        g.strand('Fur',[p,add(p,m(drift,.45)),add(p,drift)],r(.00021,.00093),mix(fur,'e1c498',r(.04,.612)),3,2)

def nose(g,point,rx,ry,rz,c='402523',bat=False):
    x,y,z=point
    g.ball('Onyx',point,(rx,ry,rz),c,29,20)
    for s in (-1,1):
        ax=unit((s*.441,.351,.778));side=unit(cross(Y,ax));up=unit(cross(ax,side))
        p=(x+s*.506*rx,y+.093*ry,z+.806*rz)
        g.ball('Mouth',p,(.287*rx,.312*ry,.187*rz),'170f0d',22,12,(side,up,ax))
        path=[add(p,add(m(side,.291*rx*cos(t)),add(m(up,.317*ry*sin(t)),m(ax,.116*rz))))for t in np.linspace(-.31,pi+.39,27)]
        g.tube('Skin',path,.00241,tint(c,1.612),7)
        g.arc('Neck',[(x+s*.875*rx,y+.34*ry,z-.078*rz),(x+s*.76*rx,y-.583*ry,z+.407*rz),(x,y-1.06*ry,z+.47*rz)],.00173,tint(c,.696))
        if bat:
            path=[add(point,(s*.023,.007,-.025)),add(point,(s*.028,.021,-.008)),add(point,(s*.008,.044,.002)),add(point,(s*.001,.048,-.008))]
            rib(g,'Neck',path,[.016,.012,.006,.001],[.008,.006,.005,.0007],tint(c,.92),X,16,5)
    g.arc('Mouth',[(x,y-ry-.014,z+.27*rz),(x,y-.608*ry,z+.752*rz),(x,y+.222*ry,z+.994*rz)],.00117,tint(c,.67))
def neck(a,c0,c1,w=.085,height=1.629,z=.057,coarse=True):
    g=a.part('颈毛 · 肩后与喉前',4)
    f=crv([(1.348,w*1.31,w*1.146,.011),(1.409,w*1.196,w*1.103,.021),(1.461,w*1.036,w,.034),((1.468+height)*.5,w*.93,w*.98,z*.897),(height,w*1.11,w*1.086,z)],5)
    def at(u,v,k=.0):
        y,xr,zr,q=interp(f,v)
        t=tau*u
        return ((xr+k)*sin(t),y,q+(zr+k)*cos(t))
    def color0(u,v):
        return tint(mix(c0,c1,ss(.21,.95,cos(u*tau))),.91+.073*cos(11*tau*u+4*v)+.082*sin(17*tau*u+v*12))
    g.grid('Fur' if coarse else 'Neck',57,29,at,color0)
    if coarse:
        for j in range(716):
            u=a.r(0,1);v=a.r(.343,1);l=a.r(.071,.346)
            p=at(u,v,-.003);q=at(u+.008,v-l*.5,.005)
            g.strand('Fur',[p,q,at(u-.009,v-l,.012)],a.r(.00051,.00247),tint(color0(u,v),a.r(.567,1.436)),3,2)
    g.weight(0,lambda x,y,z:skinweight(3,5,(y-1.412)/.163))

def little(a):
    idx=a.idx;r=a.r
    badger=idx==10;mouse=idx==17;bat=idx==11
    fur,light,low,inner,tip={
      9:('a56431','daa974','efd19c','9c5f49','4a2f22'),
      10:('282525','8f8070','e1d3bc','794936','221e1d'),
      11:('49322c','8f6255','a1715a','a05d52','834d43'),
      17:('504942','817163','b09a7d','9a5f54','a46354')}[idx]
    rise={9:.079,10:.004,11:.114,17:.006}[idx]
    scale={9:.918,10:1.184,11:.833,17:.963}[idx]
    length={9:1.12,10:1.124,11:.744,17:1.12}[idx]
    neck(a,fur,low,.068 if idx in (9,11) else .111 if badger else .079,1.593+rise,.072)
    g=a.part('兽面 · 鼻梁与颊毛',5)
    profile=crv([(-.082,1.594,.001,.009),(-.066,1.592,.079,.072),(-.012,1.594,.118,.127),(.048,1.593,.124,.135),(.102,1.581,.116,.124),(.145,1.569,.096,.092),(.169,1.56,.075,.069),(.209,1.566,.052,.042),(.245,1.58,.033,.029),(.256,1.58,.006,.006)],6)
    if bat:
        profile=crv([(-.085,1.594,.003,.004),(-.061,1.595,.082,.094),(-.012,1.59,.125,.134),(.048,1.589,.124,.13),(.104,1.581,.118,.117),(.144,1.565,.102,.092),(.184,1.558,.093,.076),(.207,1.551,.068,.062),(.237,1.571,.044,.042),(.245,1.57,.005,.005)],6)
    def at(u,v,k=0):
        b=u*tau;z,y,w,h=interp(profile,v)
        x=sin(b)
        dent=.018*bump(abs(x),.66,.239)*bump(cos(b),.573,.395)*bump(v,.577,.115)
        cheek=.009*bump(abs(x),.921,.226)*bump(v,.502,.159)
        return (x*(w*scale+k-dent+cheek),1.59+rise+(y-1.59)*scale+(h*scale+k-dent)*cos(b),z*length+.009)
    def hue(u,v):
        b=tau*u
        k=ss(-.137,-.667,cos(b)+.116*sin(v*11))
        if badger:
            mask=abs(modangle(b))+.183*cos(v*6)
            k=max(k*.553,ss(.434,.247,mask),.868*bump(mask,1.461,.268),ss(.718,.924,v))
        elif mouse:k*=.77
        eye=bump(abs(modangle(b)),.92,.36)*bump(v,.593,.137)
        c=mix(fur,light,.39+.076*cos(17*b+v*5)+.073*sin(47*b+v*21))
        if badger:c=mix(fur,c,.427)
        return tint(mix(c,low,k),(.948-.414*eye+.064*sin(13*b+v*5)+.052*cos(29*b+8*v))*(1-.23*ss(.798,1,v)))
    g.grid('Neck' if bat else 'Fur',106,len(profile)-1,at,hue,(2.23,1.41))
    for j in range(2796 if not bat else 1128):
        u=r(.0,1);v=r(.091,.914)
        if .49<v<.673 and abs(abs(modangle(u*tau))-.87)<.372:continue
        l=r(.027,.123)*ss(.968,.821,v)
        w=r(-.018,.018)
        p=at(u,v,-.003);q=at(u+w*.31,v-.52*l,r(.001,.008))
        tip0=at(u+w,v-l,r(.002,.024)*ss(.852,.636,v))
        g.strand('Fur',[p,q,add(tip0,(r(-.004,.004),r(-.005,.007),-.007))],r(.00029,.0023),tint(hue(u,v),r(.521,1.613)),3,2)
    z=length*.241+.013
    y=rise+1.59-.007*scale
    a.eye=(0,rise+1.59+.035*scale,.167*length)
    for s in (-1,1):
        pos=(s*.071*scale,a.eye[1],.15*length+.012)
        eyes(g,s,pos,.565 if not bat else .523,.0238*scale,.0132*scale,fur,'ae7340' if not bat else 'cc9341','0e0c0c',.218 if badger or bat else -.086 if idx==9 else .063,1 if badger else 0)
        above=[add(pos,(s*(-.033),.023 if idx==9 else .013,.012)),add(pos,(s*(-.006),.025,.009)),add(pos,(s*.036,.016 if idx==9 else .028,-.031))]
        for k in range(65):
            d=(r(-.007,.007)*s,r(-.006,.009),r(-.01,.001))
            path=[add(p,d) for p in above]
            g.strand('Brow',path,r(.00025,.0028),mix(fur,light,r(.13,.68)),3,4)
        q=(s*.026*scale,y-.024*scale,z-.023*length)
        g.ball('Fur' if not bat else 'Neck',q,(.031*scale,.027*scale,.044*length),mix(light,low,.506),25,13)
        if not bat:
            for j in range(31):
                yf=r(-.013,.016);zl=r(-.014,.027)
                p=add(q,(s*(.021+r(.0,.005)),yf,zl))
                g.ball('Fur',p,(.0018,.0018,.0016),tint(fur,.54),7,4)
                g.strand('Whisker',[p,add(p,(s*.034,.006,.027)),add(p,(s*.072,yf*.97,.044+zl)),add(p,(s*r(.098,.154),yf*2+r(-.046,.024),.029+zl*2))],r(.00031,.00083),mix('372c26',low,r(.113,.884)),4,4)
        else:
            for i in range(5):
                g.arc('Neck',[(s*.058,y+.047+.005*i,z-.101),(s*.029,y+.033+.004*i,z-.037),(s*.009,y+.021+.003*i,z+.001)],.00221,mix(fur,inner,.518))
        p=(s*.084*scale,1.59+rise+.069*scale,.026)
        w,h,d,kind={9:(.054,.103,.021,'短耳'),10:(.047,.088,.023,'短耳'),11:(.144,.298,.149,'翼耳'),17:(.08,.158,.049,'圆耳')}[idx]
        ear(a,s,p,w,h+.007*s,d,kind,fur,inner)
    nose(g,(0,y,z+.012),.031*scale,.021*scale,.021,tip,bat)
    gape={9:.011,10:.004,11:.009,17:.006}[idx]
    y0=y-.045*scale
    g.ball('Mouth',(0,y0,z-.036),(.044*scale,.012*scale,.048*length),'321618',29,14)
    g.ball('Fur',(0,y0-.012-gape,z-.053),(.047*scale,.019*scale,.059*length),mix(low,light,.469),27,13)
    for j in range(443):
        t=r(-1.863,1.863)
        q=(.042*scale*sin(t),y0-.014-gape+r(-.009,.006),z-.053+.058*length*cos(t))
        g.strand('Fur',[q,add(q,(.006*sin(t),-.009,.003*cos(t))),add(q,(.011*sin(t),r(-.024,-.017),-.014))],r(.00017,.00144),mix(light,low,r(.21,.93)),3,2)
    for s in (-1,1):
        g.arc('Mouth',[(0,y0+.006,z+.018*length),(s*.027*scale,y0,z+.016*length),(s*.044*scale,y0-.002,z-.014),(s*.059*scale,y0+.003,z-.058),(s*.071*scale,y0+.019,z-.076)],.0028,'231515',6,5)
        if idx!=10:
            g.tube('Tooth',[(s*.029,y0+.006,z+.011),(s*.027,y0-.005,z+.013),(s*.024,y0-.009-gape,z+.01)],[.006,.004,.0011],'c9b48c',13)
    if mouse:
        for s in (-1,1):
            g.ball('Tooth',(s*.006,y0-.004,z+.016),(.0059,.012,.004),'e7d8b8')
    if badger or bat:
        for s in (-1,1):
            for k in range(197):
                u=s*r(.189,.324);v=r(.258,.593);p=at(u,v)
                g.strand('Mane',[p,add(p,(s*.013,.003,-.017)),add(p,(s*r(.015,.045),-.035,-.045)),add(p,(s*r(.018,.053),r(-.102,-.047),-.076))],r(.00035,.0034),tint(hue(u,v),r(.687,1.43)),4,3)
