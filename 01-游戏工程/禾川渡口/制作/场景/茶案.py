"""听松楼的茶案、桶箍和篾作。使用原外廊坐标，货台向廊内搭接，临路面收进。"""
from math import sin,cos,pi,tau,sqrt
from random import Random
import numpy as np

from 坊 import add,rot,tint,mix,clamp,Y,Z


def stock(h,x,y,z,mask):
    """从原桶里的盐堆顶点回求桶轴，保留两个落脚点，整组重做相互穿插的桶和货包。"""
    cargo=[]
    ids=np.unique(h.source.tri.get('Salt',())).astype(int)
    for cx,cy,cz,sign in ((2.948,.013,-3.264,-1),(-3.15,.125,-2.855,1)):
        window=(abs(x-cx)<.926)&(abs(z-cz)<.769)&(abs(y-cy-.49)<.587)
        sample=ids[window[ids]]
        if not len(sample):continue
        top=sample[y[sample].argmax()]
        cargo.append((x[top],y[top]-.818*1.201,z[top],sign))
        mask('Sack Cord Deck Beam Salt',window)
    return cargo


def bearer(h,p,side):
    """廊外只剩半级石路。枕木向里搭回廊底，底下两根短桩落进坡岩。"""
    x,y,z=p
    # 前排压进原石阶，后排沿楼板延伸，麻包一端略低于桶底。
    depth=-2.339-z
    for i in range(6):
        u=x+(i-1.36)*.167*side
        front=(-.208,-.268,-.273,-.195,-.241,-.247)[i]
        d=depth+(.053 if i%2 else .016)
        col=('8b6646','956947','986f4b','7e6046','936d4d','967c61')[i]
        h.box('Deck',(u,y-.067,z+.5*(d+front)),(.161,.105,d-front),col,1.136)
        for t in (front+.092,depth-.106):
            h.tube('Iron',[(u,y-.018,z+t),(u,y-.009,z+t)],.013,'795c48',6,True)
    for dx in (-.124,.523):
        u=x+dx*side
        h.box('Beam',(u,y-.203,z+.5*depth+.211),(.108,.176,depth+.721),'855f40',1.335)
        # 上游靠麻包的脚下是陡坡，岩面低约九十六厘米，桩脚随坡放长。
        depth_to_foot=1.236 if side>0 and dx>0 else .862
        h.tube('Oak',[(u,y-depth_to_foot,z+.097),(u,y-.184,z+.097)],[.091,.102],'795538',9)
        h.stick((u,y-.667,z+.104),(u,y-.199,z+depth+.321),.078,'93704a',.117,'Oak')
        for k in range(2):
            h.ring('Cord',(u,y-.334+k*.024,z+.097),.101,.014,'b59260',Y,12,3)
    h.profile('Deck',p,((-.021,.262),(-.008,.278),(.011,.285)),'78553d',23)


def store_barrel(h,p,near):
    """单片木瓣两侧收口。铁箍压住鼓肚，木盖与桶口间留一小道凹沟。"""
    x,y,z=p
    g=h.g
    r=Random(538 if near else 263)
    count=17 if near else 14
    tone=('b18155','957457','ac8969','956443','b68866','83583f')
    height=.804 if near else .762
    def radius(t):
        return .297+.043*sin(pi*t)**.85
    def pt(t,a,extend=0):
        radius0=radius(clamp(t))+extend
        return x+radius0*cos(a),y+height*t,z-radius0*sin(a)
    for i in range(count):
        base=i*tau/count+.105
        gain=r.uniform(-.002,.002)
        dv=r.uniform(-.014,.017)
        wood=r.choice(tone)
        def stave(u,v):
            a=base+(.009+u*.982)*tau/count
            t=v+dv*v**6+.006*sin(13*u)*v**8
            k=.0015-.019*abs(2*u-1)**5+gain
            return h.q(*pt(t,a,k))
        def palette(u,v):
            wash=.77+.343*v+.143*sin(11*u+v+base)
            return tint(wood,wash*(1-.43*abs(2*u-1)**4))
        g.grid('Oak',4,6 if near else 4,stave,palette,(.113,.96))
        # 向上的端木纹另建一面，避免木板侧面与断面共用法线。
        def end(u,v):
            a=base+(.009+u*.982)*tau/count
            return h.q(*pt(1+dv+.006*sin(13*u),a,gain+.0015-.019*abs(2*u-1)**5-.035*v))
        g.grid('Deck',4,1,end,tint(wood,1.14),(.216,.048))
        if near and i%3!=1:
            t=r.uniform(.067,.42)
            a=base+r.uniform(.06,.264)
            h.tube('Beam',[pt(t,a,.003),pt(t+.084,a+.009,.0038),pt(t+.199,a-.003,.003),
                    pt(t+.274,a+.014,.002)],[.0008,.004,.0029,.0006],'543824',3)
    h.profile('Deck',p,[(t*height,radius(t)-.024)for t in (0,.24,.52,.803,1,.949)]
              +[(height*.948,.003)],'483529',count*2)
    # 紧箍有折边和搭接的钉头，桶底更暗。横箍不上亮金漆。
    for j,t in enumerate((.062,.274,.867) if near else (.076,.758)):
        band=.023 if j else .019
        def strip(u,v):
            dy,dw=((-band-.004,.001),(-band,.012),(band,.012),(band+.004,.001))[round(v*3)]
            return h.q(*pt(t+dy/height+.002*cos(tau*u*3+j),u*tau,dw))
        g.grid('Iron',count*2,3,strip,lambda u,v:tint('968274' if j else '655a4f',
               .68+.14*sin(6*tau*u+j)+.1*sin(2*tau*u)+.21*v),(2.041,.067))
        for k in range(6 if near else 4):
            a=tau*k/(6 if near else 4)+.216+.064*j
            h.tube('Iron',[pt(t,a,.009),pt(t,a,.024)],[.0145,.011],'bc9566',6,True)
    for t in (.748,.768):
        def twist(u,v=t):
            return pt(v+.009*sin(u*2*tau),u*tau,.008)
        g.tube('Cord',[h.q(*twist(k/32))for k in range(33)],.0096,'c59962',4,True)
    # 旧木盖由六块短板搭成，手柄横压在盖板上。
    for i in range(6):
        def lid(u,v):
            dx=((i+v*.95+.025)/6-.5)*.551
            dz=sqrt(.276**2-dx*dx)*(2*u-1)
            return h.q(x+dx,y+height*.956+.003*cos(i),z+dz)
        g.grid('Deck',1,4,lid,r.choice(tone),(.51,.132))
    h.box('Oak',(x,y+.957*height+.019,z),(.421,.036,.048),'b99163',.829,angle=.071)
    if near:
        for a in (.322,2.843):
            def anch(t,b):
                return pt(.683-.141*sin(pi*t),a+(t-.5)*.611,b)
            for side in (0,1):
                h.tube('Iron',[anch(side,-.008),anch(side,.036)],.03,'725d49',7,True)
            h.tube('Cord',[anch(i/8,.03+.038*sin(pi*i/8))for i in range(9)],.022,'c79654',5)
        for a in (.122,.28,-.024):
            h.tube('Cord',[pt(.746,a,.019),pt(.777,a+.034,.024)],.009,'be9464',4)
        h.tube('Cord',[pt(.759,.262,.018),pt(.694,.274,.026),pt(.618,.233,.03),
               pt(.544,.293,.012)],[.011,.012,.01,.006],'ad7d48',5)
        for i in range(4):
            leaf(h,(x+.093-.025*i,y+height*.957+.003,z-.128),r.uniform(-.6,2.37),.116,.009,
                 r.choice(('94803d','ab5f26','b28135')),.011,'Deck')


def parcel(h,p,sign):
    """挤靠桶侧的单只布包。收口以下布褶连续，侧缝有短针脚。"""
    x,y,z=p
    x+=sign*.528
    z+=.071 if sign<0 else -.127
    rings=((-.017,.137),(.015,.16),(.12,.171),(.213,.169),(.351,.16),
           (.403,.126),(.459,.082),(.51,.039),(.535,.046),(.571,.074),(.578,.062),(.546,.01))
    def point(u,v,lift=0):
        j=min(len(rings)-2,int(v*(len(rings)-1)))
        t=v*(len(rings)-1)-j
        hh,rr=[a+(b-a)*t for a,b in zip(rings[j],rings[j+1])]
        a=u*tau
        fold=.006*sin(7*a+4*v)+.008*cos(9*a+v*3)*v+.003*cos(11*a-v*16)
        bend=.051*sign*sin(pi*v)
        return x+bend+(rr+fold+lift)*cos(a),y+hh+.009*sin(3*a+v*7),z-(rr+fold+lift)*sin(a)
    h.g.grid('Sack',25,len(rings)-1,lambda u,v:h.q(*point(u,v)),
             lambda u,v:tint('c59e70',(.61+.37*v+.115*cos(9*tau*u+v*3)+.083*sin(5*tau*u))),(1.58,.88))
    for u in (.147,.341):
        h.tube('Sack',[point(u,i/11,.002)for i in range(9)],.009,'95714d',4)
        for i in range(7):
            v=i/11+.016
            h.tube('Cord',[point(u-.014,v,.01),point(u+.014,v+.01,.01)],.003,'d5bb85',3)
    for i in range(3):
        h.ring('Cord',(x+.046*sign,y+.492+i*.013,z),.058-.003*i,.01,'9e7946',Y,12,3)
    h.tube('Cord',[(x+.049*sign,y+.517,z-.05),(x+.085*sign,y+.451,z-.109),
            (x+.103*sign,y+.31,z-.179),(x+.136*sign,y+.227,z-.188)],[.009,.008,.009,.004],'c8a463',4)


def hamper(h):
    """吊笼的经、纬篾相互压挑。三支吊绳穿过上沿并兜住底圈。"""
    g=next((g for g in h.C.allparts if g.name=='松楼·吊篮与栈板'),None)
    if g is None:return
    x,y,z=4.786,.444,-2.453
    q=np.asarray(g.verts)-h.q(x,y,z)
    selected=(np.hypot(q[:,0],q[:,2])<.303)&(q[:,1]>-.055)&(q[:,1]<2.394)
    if not selected[np.unique(g.tri.get('Sack',())).astype(int)].any():return
    h.trim(g,{'Sack':selected,'Cord':selected})
    r=Random(718)
    rows=16
    n=26
    def at(a,t,d=0):
        rad=.178+.056*t+.023*sin(pi*t)+d
        return x+rad*cos(a),y+.378*t+.003*sin(a*3+t),z-rad*sin(a)
    # 竹篾厚度靠相遇处的上下穿插体现，内壁暗面透出少量孔隙。
    h.profile('Sack',(x,y,z),[(0,.177),(.08,.193),(.21,.213),(.36,.217),(.365,.031)],'684c33',23)
    for j in range(rows):
        color=r.choice(('bb8b54','c9985f','b38248','d7a469','c99861'))
        def cross(u,v):
            t=(j+.084+.822*v)/rows
            d=.0065*cos(pi*(u*n+j))+.0019*sin(pi*v)
            return h.q(*at(tau*u,t,d))
        h.g.grid('Oak',n*2,1,cross,lambda u,v:tint(color,.872+.076*cos(pi*(u*n+j))+.12*v),
                 (1.451,.05))
    for i in range(n):
        color=r.choice(('ad8149','c19a60','b68858'))
        def rib(u,v):
            a=tau*(i+.514*(u-.5))/n
            t=((rows+1)*v-.5)/rows
            d=.007*cos(pi*((v*(rows+1))+i))
            return h.q(*at(a,t,d))
        h.g.grid('Oak',1,rows+1,rib,color,(.061,.542))
    for t in (0,.056,.976,1.023):
        h.g.tube('Oak',[h.q(*at(i*tau/32,t,.003)) for i in range(33)],.014,'bd9055',6,True)
    for k in range(13):
        a=tau*k/13
        h.tube('Cord',[at(a-.025,.919,.008),at(a,1.044,.021),at(a+.021,1.067,-.003),
                at(a+.029,.925,-.014)],.006,'846341',4)
    # 篮子里露出两只扎好口的茶袋，收口高度错开。
    for side in (-1,1):
        center=x+.101*side,y+.329,z-.034*side
        s=.871 if side<0 else .651
        def shape(u,v):
            j=round(v*5)
            hh,rr=((0,.133),(.102,.126),(.153,.094),(.196,.031),(.238,.054),(.242,.009))[j]
            rr+=.006*sin(5*tau*u+v*4)
            return h.q(*add(center,(s*rr*cos(u*tau),s*(hh+.012*sin(3*tau*u)),s*rr*sin(-u*tau))))
        h.g.grid('Sack',15,5,shape,'c5ad7c' if side<0 else 'ae8c5c',(.75,.327))
        h.ring('Cord',add(center,(0,.195*s,0)),.038*s,.008,'966945',Y,10,3)
    for k in range(3):
        a=tau*(k+.16)/3
        h.tube('Cord',[(x,y+.715,z),(x+.111*cos(a),y+.582,z-.111*sin(a)),at(a,1.043,.011),
               at(a,.968,.025),at(a,.548,.02),at(a,.012,.024),at(a,-.036,-.003),(x,y-.022,z)],
               .014,'c6a263',5)
        for t in (.941,.987):h.tube('Cord',[at(a-.102,t,.018),at(a,t,.039),at(a+.102,t,.018)],.009,'987646',3)
    h.ring('Iron',(x,y+.729,z),.048,.012,'967b54',Z,11)
    h.tube('Cord',[(x,y+.745,z),(x,2.778,z)],.017,'c29a5e',6)
    for sign in (-1,1):
        h.tube('Cord',[(x+sign*.012,y+.847,z),(x+sign*.016,y+.772,z-.022),
              (x+sign*.007,y+.751,z),(x,y+.772,z+.021),(x,y+.83,z)],
              .01,'c19f68',5)
    for j in range(2):
        h.ring('Cord',(x,y+.692+j*.014,z),.024,.009,'a38459',Y,9,3)
    for j in range(4):h.ring('Cord',(x,y+.781+j*.015,z),.019,.009,'947144',Y,8,3)
    # 最后一截吊索越过横木，在反侧压实。
    for dx in (-.027,.002,.029):
        h.tube('Cord',[(x+dx,2.715,z-.041),(x+dx,2.819,z-.057),(x+dx,2.842,z+.022),
               (x+dx,2.768,z+.059),(x+dx,2.718,z)],.012,'c9ac77',5)


def cup(h,p,s,tone,tea=True):
    """圈足、薄壁和微微外撇的口沿。色釉在转折处露出较浅的胎。"""
    if p[1]>.8:
        # 漆托上的四只盏。剖面以毫米计，圈足贴合托面，内外胎连成一体。
        g=h.g
        x,y,z=p
        n=24
        k=s*.001
        phase=17*x+8*z
        rim='f9e3bb'
        def spin(rows):
            last=None
            out=g.tri['Gloss']
            for height,radius,t in rows:
                ring=[]
                for i in range(n if radius else 1):
                    a=tau*i/n
                    r=radius*(1+.003*sin(3*a+phase)+.002*cos(7*a-phase))
                    u,w=r*cos(a),-r*sin(a)
                    col=tint(tone,t+.025*sin(5*a+phase)) if isinstance(t,float) else t
                    ring.append(g.point(h.q(x+k*u,y+k*height,z+k*w),(.5+.005*u,.5+.005*w),col))
                if last:
                    for i in range(n):
                        l,r=last[i%len(last)],last[(i+1)%len(last)]
                        m,q=ring[i%len(ring)],ring[(i+1)%len(ring)]
                        if l!=r:out.extend((l,r,m))
                        if m!=q:out.extend((r,q,m))
                last=ring
        spin(((5,0,.63),(5,25,.71),(.5,29,'a98760'),(-.15,32,'a98760'),
              (.5,35,'a98760'),(3,36,.76),(11,36,.78),(15,43,.81),
              (21,52,.84),(31,60,.88),(49,67,.91),(61.5,72,.95),
              (62,72.5,'397275'),(65,73.4,'397275'),(65.5,73.5,.95),
              (74,77,.94),(79,80.5,.98),(81,81,rim),(83,79,rim),
              (82,76,rim),(78,75,.95),(65,70,.91),(41,61,.85),
              (30,52,.82),(24,36,.79),(23,0,.76)))
        if tea:
            # 茶汤沿内壁上攀，外缘收进釉下半毫米，远近都没有露白的缝。
            spin(((64.5,70.4,'bd8749'),(63,67,'9b5426'),(62.7,54,'79401f'),(62.7,0,'67391b')))
        return
    rows=((0,.036),(.013,.036),(.018,.051),(.037,.063),(.071,.076),
          (.079,.081),(.082,.08),(.083,.075),(.072,.072),(.037,.057),(.026,.036),(.025,.003))
    def col(u,v):
        j=round(v*(len(rows)-1))
        if j==0:return '9d7651'
        if j in (6,7):return 'f9e3bb'
        return tint(tone,.752+.203*sin(v*pi)+.048*sin(u*tau*9))
    h.profile('Gloss',p,rows,col,16,s)
    h.profile('Gloss',p,((.062,.074),(.066,.076)),'397275',16,s)
    if tea:
        h.profile('Gloss',p,((.065,.069),(.063,.062),(.063,.018)),
                  lambda u,v:mix('c28741','67391b',v**.45),15,s)
        h.g.face('Gloss',[add(h.q(*p),(.018*s*cos(i*tau/15),.063*s,-.018*s*sin(i*tau/15)))
                          for i in range(15)],'67391b',[(.5+.5*cos(i*tau/15),.5-.5*sin(i*tau/15))
                          for i in range(15)])


def service(h,x,z,scales,sizes):
    """桌板表面高 .846 米，漆托高 .886 米。盏托、杯足和茶汤按实际厚度分层。"""
    g=h.g
    for i in (-1,1):
        h.box('Oak',(x-.539+.261*i,.895,z-.062-.016*i),(.027,.031,.455),'bd8c5c',.727,.06)
        h.box('Oak',(x-.539+.012*i,.895,z-.062+.217*i),(.504,.031,.026),'b18057',.794,.06)
        h.stick((x-.545+.263*i,.905,z-.134),(x-.545+.263*i,.951,z-.113),.015,'b08551')
        h.stick((x-.541+.263*i,.905,z+.021),(x-.541+.263*i,.951,z+.005),.015,'a98256')
        h.stick((x-.545+.263*i,.948,z-.12),(x-.541+.263*i,.948,z+.014),.018,'ad8048')
    for i,(dx,dz,tone) in enumerate(((-.649,-.156,'d1decc'),(-.418,-.174,'ead8aa'),
                                     (-.673,.045,'abc9bc'),(-.46,.058,'e8d9bb'))):
        c=x+dx,.886,z+dz
        if i in (0,1):
            h.profile('Gloss',c,((0,.053),(.006,.056),(.023,.097),(.028,.099),
                     (.026,.091),(.011,.061),(.011,.001)),'b7c8af' if i else '91b0a6',15)
        cup(h,add(c,(0,.011 if i<2 else 0,0)),sizes[i],tone,i!=2)
    # 木制茶夹横搭在托盘前，竹柄收薄。
    for t in (0,1):
        h.tube('Oak',[(x-.766,.915,z-.286),(x-.613,.919,z-.288+.013*t),
               (x-.403,.916,z-.302+.036*t),(x-.373,.921,z-.298+.034*t)],
               [.006,.007,.004,.004],'d9b77b',4)
    # 套盖短颈罐，赤布搭在口沿，绳结滑向前方。
    def canister(p,s,base,fabric):
        h.jar(p,s,base,False)
        def cap(u,v):
            a=tau*u
            height,rad=((.192,.116),(.225,.087),(.263,.084),(.273,.06),(.276,.003))[round(v*4)]
            rad+=.007*cos(a*9+v*3)*(1-v)
            return h.q(*add(p,(s*rad*cos(a),s*(height+.017*sin(a*5)*(1-v)),s*rad*-sin(a))))
        g.grid('Sack',21,4,cap,lambda u,v:tint(fabric,.836+.132*sin(u*tau*9+v)),(.58,.14))
        for i in (0,1):h.ring('Cord',add(p,(0,(.227+.011*i)*s,0)),.089*s,.006*s,'d6ac68',Y,14,3)
        for sign in (-1,1):
            h.tube('Cord',[add(p,(dx*s,dy*s,dz*s))for dx,dy,dz in
                   ((.031,.227,-.083),(.045,.192,-.114),(.037+.034*sign,.139,-.126))],
                   [.007*s,.006*s,.004*s],'c89a65',4)
    canister((x+.643,.846,z+.143),.959,'a2673c','9f3930')
    # 小竹筒中的茶杓、竹匙和拨炭箸。每件靠自己的长柄插入筒内。
    box=x+.767,.846,z-.117
    h.profile('Oak',box,((0,.065),(.014,.071),(.163,.068),(.173,.071),
               (.173,.063),(.123,.061),(.123,.004)),'bf8e53',13)
    for dy in (.021,.136):h.ring('Cord',add(box,(0,dy,0)),.069,.005,'81512e',Y,13,3)
    for i in range(5):
        a=i*2.39
        y=.262+i*.023
        end=add(box,(.068*cos(a),y,.064*sin(a)))
        h.tube('Oak',[add(box,(.014*cos(a),.117,.014*sin(a))),end],[.008,.005],'d7af72',4)
        if i in (0,3):
            h.tube('Oak',[end,add(end,(.007,.032,.008)),add(end,(.014,.06,.007))],
                    [.007,.019,.003],'d7b77a',6,True)
    # 下层分开摆放大罐、叠盏和抽屉，留出能见到桌后透光的缺口。
    canister((x-.405,.342,z-.021),min(1.05,scales[0]),'928260','baa47a')
    h.jar((x-.102,.342,z-.049),scales[1]*.88,'818776')
    for j in range(3):
        at=x+.139,.342+.039*j,z-.092
        cup(h,at,scales[2]*.935,'e3d6ba' if j==2 else '92b1ad',False)
    h.box('Deck',(x+.453,.426,z-.034),(.347,.169,.373),'a76f42',.664,-.042)
    h.box('Oak',(x+.449,.512,z-.034),(.365,.021,.39),'ae845c',.731,-.042)
    h.box('Iron',(x+.455,.482,z-.224),(.049,.071,.019),'c6a15e')
    h.ring('Gold',(x+.458,.441,z-.24),.024,.0052,'cda267',Z,10,4)
    # 迎街面的穿头、薄木线脚、加固销和自然开裂的边角。
    for k in (-1,1):
        dx=k*.751
        for dy in (.267,.703):
            h.box('Oak',(x+dx,dy,z-.348),(.079,.046,.031),'b78352')
            h.tube('Oak',[(x+dx,dy,z-.358),(x+dx,dy,z-.373)],.014,'59422d',7,True)
        h.stick((x+dx,.727,z-.342),(x+dx*.653,.733,z-.34),.016,'ad7953')
        h.stick((x+dx,.43,z-.312),(x+dx*.675,.63,z-.309),.019,'ba8d63')
    h.box('Oak',(x,.824,z-.42),(1.869,.018,.013),'ca985d',1.075)
    h.box('Beam',(x,.748,z-.357),(1.712,.048,.066),'825334',1.576)
    for k,ln in enumerate((.172,.092,.196)):
        a=-1 if k==1 else 1
        base=x-.93*a,.791+.019*(k%2),z-.423
        h.tube('Planks',[base,add(base,(a*ln*.6,.009,0)),add(base,(a*ln,.015,.001))],
               [.006,.004,.0009],'513625',3)


def brackets(h,x,side):
    """柱头两侧的雀替。长边承枋，短边入柱，底部挖成层叠云头，刻线随轮廓收尾。"""
    edge=((.001,.012),(.022,.003),(.054,.013),(.061,.044),(.083,.065),(.119,.076),
          (.124,.112),(.127,.139),(.14,.174),(.232,.176),(.27,.191),(.305,.227),
          (.312,.256),(.344,.274),(.402,.271),(.453,.289),(.48,.327),(.493,.358))
    def pt(dx,dy,depth=.0):
        return x+side*(.097+dx),2.256+dy,-1.786+depth
    def grid(u,v,k=0):
        dx,dy=edge[round(u*(len(edge)-1))]
        if k==2:
            return h.q(*pt(dx,dy,.148*v))
        return h.q(*pt(dx,dy+(.432-dy)*v,.148*k))
    # 前后面和凿出的木底分开算木纹。压线出挑，卷叶末端渐细。
    for k in range(3):
        h.g.grid('Oak',len(edge)-1,1,lambda u,v:grid(u,v,k),
                 lambda u,v:tint('b78554' if k==0 else '866147',.86+.176*v+.06*sin(8*u)),
                 (.536,.34),flip=(side>0)==(k==0))
    a,b=edge[-1]
    cap=[h.q(*pt(a,y,d)) for y,d in [(b,0),(.432,0),(.432,.148),(b,.148)]]
    h.g.face('Beam',cap if side>0 else cap[::-1],'8f623a')
    h.tube('Oak',[pt(dx,dy+.017,-.002) for dx,dy in edge],.011,'ce9b63',4)
    h.tube('Oak',[pt(.01,.398,-.003),pt(.461,.398,-.003)],.013,'c58e53',5)
    curve=[(.026,.072),(.05,.14),(.031,.227),(.061,.268),(.121,.279),(.185,.262),
           (.247,.297),(.268,.331),(.242,.365),(.193,.36),(.182,.337),(.197,.319),(.218,.329)]
    h.tube('Beam',[pt(u,v,-.008)for u,v in curve],
           [.004,.012,.023,.024,.021,.017,.021,.024,.02,.017,.014,.01,.004],'d29d61',5)
    h.tube('Oak',[pt(u,v,-.012)for u,v in [(.118,.276),(.114,.331),(.09,.358),
           (.051,.344),(.053,.32),(.068,.311),(.08,.325)]],
           [.021,.018,.019,.016,.012,.009,.004],'b8804c',4)
    h.box('Beam',pt(.346,.363,-.004),(.086,.044,.024),'845535',.574)
    h.tube('Oak',[pt(.346,.363,-.022),pt(.346,.363,-.006)],.013,'caa16a',7,True)
    # 入柱处木销压住短榫。下方竖向磨损顺着木纹扩开。
    h.box('Oak',pt(.034,.168,-.004),(.051,.058,.034),'90663b',.511)
    h.tube('Planks',[pt(.011,.014,-.004),pt(.019,.082,-.005),pt(.025,.172,-.007)],
           [.005,.004,.0007],'412b1d',3)


def porch(h):
    for i in (3,4,5):
        x=h.bay*(i-2.5)
        for s in (-1,1):
            if i==5 and s==1:continue
            brackets(h,x,s)
        # 丁字相交的挑枋端头，开榫、露舌、横木楔。上方泥槽落雨，端面有竖裂。
        for j in range(3):
            y=2.703+j*.112
            z=-2.214-.143*j
            w=.085+j*.031
            h.box('Beam',(x,y,z-.008),(w,.039,.027),'916644',.477)
            for side in (-1,1):
                h.tube('Oak',[(x+w*.32*side,y+.008,z-.019),(x+w*.32*side,y+.008,z-.033)],
                       [.008,.0065],'e0bb86',6,True)
            h.tube('Planks',[(x+w*.414,y-.042,z-.002),(x+w*.294,y-.016,z-.002),
                    (x+w*.317,y+.006,z-.002)],[.005,.003,.001],'584234',3)
        h.profile('Iron',(x,2.143,-1.632),((-.024,.133),(.02,.133)),'83654c',19)
        h.box('Iron',(x,2.143,-1.766),(.055,.044,.012),'986947',.437)
        h.tube('Iron',[(x,2.143,-1.766),(x,2.143,-1.78)],.01,'c99161',6,True)
        # 柱箍被雨水冲刷出一圈暗红的金属边。
        for dy in (.119,.163):
            h.ring('Iron',(x,2+dy,-1.632),.133,.005,'997150',Y,17,3)
    # 小板缝避开中央木门和茶案，栏杆顶沿的磨损只刻在靠街一边。
    x=h.x(4)
    for i,dx in enumerate((-.854,-.389,.379,.824)):
        y=.876 if i%3 else .73
        u=x+dx
        h.box('Iron',(u,y,-1.786),(.033,.099,.126),'725a44')
        h.tube('Gold',[(u,y,-1.843),(u,y,-1.857)],.011,'b49461',6,True)
        for j in (1,-1):
            h.tube('Beam',[(u+j*.017,y-.017,-1.847),(u+j*.047,y-.007,-1.848),
                    (u+j*.208,y-.013,-1.847),(u+j*.286,y-.009,-1.846)],
                    [.006,.004,.002,.0007],'3b291f',3)
    for dx in (-.873,.169,.704):
        u=x+dx
        h.box('Oak',(u,-.094,-2.421),(.163,.105,.121),'8a5c3d',.813)
        h.tube('Iron',[(u,-.093,-2.476),(u,-.093,-2.501)],.018,'79644e',7,True)
    for k in range(13):
        u=-h.w*.5+(.5+34+k)*.246
        if u>5.518:continue
        h.tube('Iron',[(u,.001,-2.245),(u,.008,-2.245)],.014,'876c52',6,True)
        if k%3!=1:
            h.tube('Planks',[(u-.02,-.009,-2.405),(u-.012,-.036,-2.406),(u-.021,-.066,-2.406)],
                   [.006,.004,.001],'493225',3)


def leaf(h,p,a,s,rise,col,sag=.042,material='Gloss'):
    """折过叶脉的木叶，叶尖收窄并向下卷。"""
    def blade(u,v):
        width=s*(.011+.989*sin(v*pi)**.738)*.146
        z=s*v
        dy=rise*v+sag*sin(pi*v)+abs(2*u-1)*width*.33+.006*sin(v*4+u*2)
        return h.q(*add(p,rot(((u-.5)*2*width,dy,z),a)))
    h.g.grid(material,2,4,blade,lambda u,v:tint(col,.67+.301*v+.223*abs(2*u-1)),
             (.06,.187),True)


def moss(h):
    """迎雨面柱础的青苔沿着口沿断续生长。幼叶扎在积泥的榫缝里，台面只有落叶。"""
    r=Random(641)
    for i in (4,5):
        x=h.bay*(i-2.5)
        for k in range(23):
            a=r.uniform(.209,2.871)
            b=r.uniform(.022,.087)
            y=r.uniform(.039,.106)
            c=r.choice(('526038','778047','5c6742','888451'))
            def film(u,v):
                t=a+b*(2*u-1)
                dy=(v-.5)*.044*(1-.83*abs(2*u-1))+.002*cos(15*u+4*k)
                height=y+dy
                radius=.246-.83*max(0,height-.068)+.005*cos(8*u+4*v)
                return h.q(x+radius*cos(t),height,-1.632-radius*sin(t))
            h.g.grid('Sack',3,2,film,lambda u,v:tint(c,.693+.231*v+.074*sin(11*u-2*v)),(.054,.05))
    for x,y,z in ((3.306,.0,-1.8),(3.632,-.002,-1.82),(5.532,.0,-1.651),(4.251,-.019,-2.4),
                  (5.283,-.028,-2.4)):
        for n in range(8):
            a=r.uniform(1.17,4.94)
            s=r.uniform(.092,.226)
            fallen=z< -2.39
            end=r.uniform(-.176,-.034) if fallen else r.uniform(.018,.223)
            leaf(h,(x+r.uniform(-.03,.03),y,z+r.uniform(-.006,.019)),a,s,end,
                 r.choice(('55743d','9ca647','738b45','a8a459','64763c')),s*r.uniform(.28,.48))
    for i in range(22):
        x=r.choice((3.345,4.859,5.324))+r.uniform(-.294,.283)
        p=x,.008,r.uniform(-2.192,-1.89)
        leaf(h,p,r.uniform(.02,tau),r.uniform(.066,.142),.003,r.choice(('ab5725','b97943','6d7d3c','936131')),.008)


def finish(h):
    old=h.g
    h.g=h.source
    for x,y,z,sign in h.cargo:
        bearer(h,(x,y,z),sign)
        store_barrel(h,(x,y,z),sign<0)
        parcel(h,(x,y,z),sign)
    h.g=old
    hamper(h)
    porch(h)
    moss(h)
