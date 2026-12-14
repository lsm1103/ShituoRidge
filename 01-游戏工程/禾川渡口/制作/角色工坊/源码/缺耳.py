from 作坊 import *
from 下装 import legs, skirts, sash
from 短衣 import blouse
from 手臂 import hand

def head(a):
    r=a.r
    g=a.part('项颈 · 短绒',4)
    pr=crv([(0,1.372,.012,.061,.057),(0,1.415,.017,.075,.066),(0,1.481,.025,.076,.081),(0,1.552,.047,.072,.084),(0,1.62,.061,.065,.075)],5)
    g.loft('Fur',pr,lambda u,v:mix('382c26','8c6952',.23+.364*v-.165*sin(tau*u)+.07*sin(tau*6*u)),48,
        lambda p,u,v:add(p,(.0027*cos(tau*7*u),0,.0042*sin(tau*5*u+v))),uvsize=(1.4,1.3))
    g.weight(0,lambda x,y,z:skinweight(4,5,(y-1.459)/.123) if y>1.46 else skinweight(3,4,(y-1.388)/.074))
    a.eye=(0,1.63,.162)
    g=a.part('驴首 · 颧骨至鼻唇',5)
    # 吻部由高鼻梁、鼻翼、上下唇与下颌四段控制。横断面在眼窝、口角和鼻孔单独内收。
    prof=crv([(-.081,1.602,.004,.006),(-.064,1.60,.063,.074),(-.035,1.599,.086,.102),(.019,1.604,.099,.114),(.063,1.607,.103,.118),(.103,1.609,.098,.11),(.141,1.608,.091,.098),(.183,1.59,.075,.084),(.219,1.565,.069,.071),(.258,1.548,.067,.065),(.284,1.54,.073,.063),(.309,1.536,.072,.061),(.328,1.536,.064,.051),(.346,1.538,.048,.037),(.355,1.541,.022,.021),(.358,1.543,.0003,.0004)],7)
    def face(u,v):
        b=tau*u;z,y,w,h=interp(prof,v);s=cos(b);k=sin(b)
        y+=k*h
        eye=bump(z,.15,.037)*bump(y,1.636,.021)
        ridge=bump(y,1.657,.017)*bump(z,.141,.048)
        cheek=bump(y,1.584,.039)*bump(z,.107,.049)
        trough=bump(y,1.606,.012)*bump(z,.168,.032)
        lip=bump(y,1.514+.043*(z-.273),.0037)*ss(.259,.294,z)
        nostril=bump(y,1.555,.012)*bump(z,.331,.018)
        w+=.014*cheek+.012*ridge-.0081*eye-.0034*trough-.004*lip-.007*nostril
        x=w*s*(1-.091*k)
        y+=.0074*bump(z,.266,.043)*bump(k,-1,.41)-.0031*bump(z,.312,.025)*bump(k,.95,.41)
        return (x,y,z-.003*lip)
    def coat(u,v):
        x,y,z=face(u,v);b=tau*u;d=abs(x)
        c=mix('3a2b23','917157',clamp(.39+.23*sin(b)+.097*sin(4*b+.5)+.166*sin(6*v)+.096*cos(b*7+4*v)))
        c=mix(c,'ac8d68',.5*bump(y,1.597,.017)*bump(z,.156,.05))
        c=mix(c,'271f1b',.834*bump(y,1.631,.018)*bump(z,.149,.046))
        c=mix(c,'c4ad8f',ss(.195,.338,z+.016*sin(b*6)-.025*sin(b))*.88)
        c=mix(c,'4b3731',ss(.298,.359,z)*(.44+.31*bump(y,1.548,.026)))
        c=mix(c,'32201a',.89*bump(y,1.515,.0046)*ss(.245,.296,z))
        c=mix(c,'493127',.72*bump(y,1.559,.016)*bump(z,.325,.022))
        return tint(c,.982+.036*sin(23*b+48*v)+.048*cos(43*b+6*v)+.038*sin(61*b-25*v))
    g.grid('Fur',108 if a.high else 72,105 if a.high else 75,face,coat,(1.81,1.44))
    # 下唇不用色带代替，收成独立弧面。
    g.ball('Fur',(0,1.499,.303),(.054,.0234,.043),lambda u,v:mix('5c4132','ac9075',v*.74),42,21)
    for s in (-1,1):
        # 眼睛斜朝前方，虹膜、湿润眼缘和睫毛按同一眼裂排列。
        n=unit((.78*s,.104,.617));t=unit((-.617*s,0,.78));up=unit(cross(t,n));up=m(up,s)
        e=(s*.083,1.635,.146)
        def eye(x,y,h):
            return add(e,add(m(t,x),add(m(up,y-.105*x),m(n,h))))
        def lid(u,k):
            w=sin(pi*u)**.78
            if a.high:return (u-.5)*.054,(.0076 if k>0 else -.0085)*w-.0026*w*u-.0021*u
            return (u-.5)*.05,(.012 if k>0 else -.009)*w
        def sclera(u,v):
            x,y=lid(u,1);l=lid(u,-1)[1];y=l+(y-l)*v
            return eye(x,y,.004+.01*max(0,1-(x/.026)**2-(y/.019)**2))
        def iris(u,v):
            x,y=lid(u,1);l=lid(u,-1)[1];y=l+(y-l)*v
            d=hypot(x-.004,y-.0015)
            r2=hypot((x-.004)*.81,(y-.0015)*1.18)
            k=atan2(y-.0015,x-.004)
            c=mix('45281b','9e6030',.61*bump(d,.01,.0035)*(.83+.111*sin(31*k))*(.73-.45*sin(k)))
            c=mix('110d0b',c,ss(.0067,.008,r2))
            c=mix(c,'211a16',ss(.011,.014,d))
            if a.high:return tint(mix(c,'533b2a',ss(.016,.023,d)),.917-.401*ss(.47,.95,v))
            return tint(mix(c,'ab9481',ss(.014,.0158,d)),.92-.367*ss(.59,1,v))
        g.grid('Iris',53,24,sclera,iris,flip=s<0)
        for k in [-1,1]:
            def fold(u,v):
                x,y=lid(u,k);h=.004+.01*max(0,1-(x/.026)**2-(y/.019)**2)
                return eye(x*(1+.42*v),y+k*(.007+.004*sin(u*pi))*v,h+.0015+.002*sin(v*pi)-v*v*.022)
            g.grid('Lid',38,7,fold,lambda u,v:mix('251612','916641' if k==1 else '967357',ss(0,.73,v)),flip=s*k<0)
            g.tube('Lid',[fold(j/32,0)for j in range(33)],[.00022+.0014*sin(pi*j/32)**.6 for j in range(33)],'2c1b13',6)
            if k>0:
                for j in range(24):
                    u=r(.063,.86);p=fold(u,.12)
                    g.strand('Whisker',[p,add(p,m(n,.0039)),add(p,add(m(n,r(.005,.008)),(-.001*s,r(0,.003),-.003)))],.00036,'261812',3,1)
        g.ball('Glint',add(sclera(.553,.629),m(n,.00071)),(.00129,.00111,.0012),'ffe8c6',9,6)
        g.ball('Glint',add(sclera(.604,.559),m(n,.00064)),(.00065,.00061,.0006),'b6c4c4',7,5)
        for j in range(246 if a.high else 39):
            u=r(-.024,.018);h=r(.011,.021) if a.high else r(.016,.023)
            q=eye(u,h,-.011);k=r(.001,.006)
            g.strand('Fur',[q,eye(u-.006,h+k,.0021),eye(u-r(.011,.027),h+k,-.004)],r(.00043,.00125),mix('432e24','967252',r(.04,.77)),4,2)
        # 鼻翼沿着螺旋弯曲，鼻腔向内翻。
        n=unit((.709*s,.235,.676));t=unit(cross(Y,n));up=cross(n,t)
        origin=(s*.052,1.554,.331)
        def nost(u,v):
            b=u*tau;k=1+.15*cos(b*2)+.07*sin(3*b)
            x=.018*cos(b)*v*k;y=(.0106*sin(b)+.0029*cos(b))*v
            return add(origin,add(m(t,s*x),add(m(up,y),m(n,.0036-.029*max(0,v-.93)**1.3+.0035*bump(v,1,.32)-.0036*cos(b)))))
        g.grid('Horn',42,16,lambda u,v:nost(u,.003+1.89*v),lambda u,v:mix('1c1512','917565',ss(.393,.609,v)*(.73+.13*sin(tau*u))),flip=s>0)
        g.tube('Horn',[nost(j/42,1.03)for j in range(43)],[.001+.0017*(.5+.5*sin(j*tau/42))for j in range(43)],'81695b',6,True)
        g.arc('Mouth',[(s*.066,1.52,.255),(s*.071,1.512,.291),(s*.064,1.51,.317),(s*.049,1.511,.338),(s*.026,1.514,.348),(0,1.514,.349)],.00169,'281b16',7,6)
        for i in range(34):
            q=r(.705,.84);u=r(-.061,.018)
            if s<0:u=.5-u
            p=face(u,q)
            g.strand('Whisker',[p,add(p,(s*.009,-.001,.006)),add(p,(s*r(.009,.026),r(-.012,.004),r(.006,.026)))],r(.00014,.00044),mix('563c2f','dbb899',r(.08,.9)),3,2)
    fur=a.part('颊 · 顺毛与下颌逆毛',5)
    for i in range(22450 if a.high else 4400):
        u=r(0,1);v=r(.06,.862);q=face(u,v)
        if bump(q[1],1.635,.023)*bump(q[2],.15,.04)>.285:continue
        if q[2]>.278 and abs(q[1]-1.552)<.02:continue
        tangent=unit(sub(face(u,v+.004),face(u,v-.004)))
        side=unit(sub(face(u+.003,v),face(u-.003,v)))
        n=unit(cross(side,tangent))
        k=r(.006,.020)*(1.43-v)
        root=add(q,m(n,-.00068))
        tip=add(q,add(m(n,k*r(.12,.4)),add(m(tangent,-k),m(side,r(-.003,.003)))))
        tip=add(tip,(0,-.0036,0))
        center=lerp(add(q,m(n,.001)),tip,.48)
        c=tint(coat(u,v),r(.63,1.356))
        w=r(.00012,.00044) if a.high else r(.00037,.00083)
        if a.high:fur.face('Fur',[add(root,m(side,-w)),add(center,m(side,-w*.91)),tip,add(center,m(side,w*.89)),add(root,m(side,w))],c,[(0,0),(0,.5),(.5,1),(1,.5),(1,0)],n)
        else:fur.face('Fur',[add(root,m(side,-w)),tip,add(root,m(side,w))],c,norm=n)
    ears(a)
    mane(a)

def ears(a):
    r=a.r
    for s in (-1,1):
        g=a.part('左耳 · 月牙豁口' if s<0 else '右耳 · 听声',5)
        def ear(u,v):
            b=u*tau;k=cos(b);f=sin(b)
            l=.275 if s<0 else .294
            shape=max(.00025,sin(pi*(v*.917+.083)))**.592
            w=(.037+.015*v)*shape
            # 缺口切在角色自身左耳的外轮廓，内外耳缘一起收进去。
            notch=0
            if s<0:
                notch=.034*max(0,1-((v-.744)/.091)**2)**.685*max(0,k)**3
            x=s*(.055+((.108 if s<0 else .087) if a.high else (.098 if s<0 else .071))*v+.012*sin(pi*v)+w*k-notch)
            z=.043-(.11 if s<0 else .072)*v+.012*sin(v*pi)+shape*(.03*f-.043*max(0,f)**3)+.014*k*shape
            return (x,1.678+l*v-.009*k*shape,z)
        def tone(u,v):
            b=u*tau;f=sin(b)
            c=mix('392c27','9b7257',ss(.8,0,v)*.65)
            if f>0:c=mix('b89877','5b3b33',ss(.02,.77,f))
            return mix(c,'251d1b',ss(.798,.997,v)*.84)
        g.grid('InnerEar',46,66,ear,tone,flip=s>0)
        for edge in (.01,.489):
            path=[ear(edge,j/72) for j in range(73)]
            g.tube('Fur',path,[.00071+.00337*sin(pi*j/72)**.61 for j in range(73)],'987051',7)
        for j in range(950 if a.high else 265):
            u=r(.017,.48);v=r(.045,.966)
            if s<0 and u<.125 and .647<v<.84:continue
            p=ear(u,v)
            l=r(.006,.022);d=add(p,(s*(.25*l-.014*cos(u*tau)),l,r(.001,.006)))
            g.strand('Fur',[p,lerp(add(p,(0,0,.004)),d,.54),d],r(.00014,.00094),mix('493126','d4bf9e',r(.14,.962)),3,1)
        def flex(x,y,z):
            f=ss(1.71,1.975,y)
            return x+s*f*.041,y-f*.024,z-f*.075
        g.key('朝后听',flex)

def mane(a):
    g=a.part('鬃 · 黑鬃与碎发',5)
    r=a.r
    profiles=[(0,1.427,-.055,.025,.029),(0,1.514,-.082,.06,.049),(0,1.597,-.073,.083,.068),(0,1.661,-.05,.096,.071),(0,1.708,-.033,.081,.063),(0,1.738,-.007,.058,.046),(0,1.752,0,.004,.006)]
    g.loft('Mane',crv(profiles,3),'211d19',33)
    for j in range(2460 if a.high else 603):
        t=r(.04,1);x=r(-1,1);v=interp(profiles,t)
        p=(x*v[3]*.84,v[1],v[2]+.04)
        reach=r(.039,.13)*(.74+.46*sin(pi*t))
        rise=r(.012,.068);u=r(-.021,.021)
        q=add(p,(x*r(.018,.048),rise,-.65*reach))
        end=add(p,(x*r(.04,.08)+u,r(-.075,.051)+.067*(t-.56),-reach-r(.015,.062)))
        c=mix('141211','725137',r(.0,.764)**1.91)
        w=r(.00018,.00194) if a.high else r(.00065,.0035)
        g.strand('Mane',[p,q,lerp(q,add(end,(u*.38,r(.002,.046),-.013)),.53),end],w,c,4,2)
    # 沿耳后到肩颈补足侧鬃，打散下垂边线。
    for side in [-1,1]:
        for j in range(844 if a.high else 136):
            h=r(1.452,1.716);x=(.078+.02*bump(h,1.602,.075))*side
            z=r(-.013,.057);d=r(.05,.13)
            p=(x*.77,h,z)
            g.strand('Mane',[p,(x,h+.012,z-.043),(x*1.13,h-.011,z-d*.68),(x*(r(1.04,1.43) if a.high else r(.948,1.247)),h-r(.019,.097),z-d)],r(.00043,.00194),mix('241914','654734',r(.04,.761)),4,2)
    g.weight(0,lambda x,y,z:skinweight(4,5,(y-1.456)/.135))
    # 短乱鬃从前额逆生，毛束各有自己的分缝与俯仰角。
    for j in range(756 if a.high else 235):
        p=r(-1,1);k=r(-.021,.031);curl=r(-.053,.067);v=r(.018,.082)
        c=mix('171310','72523d',r(.03,.82)**1.92)
        g.strand('Mane',[(p*.062,1.69,.103),(p*.073+curl*.31,1.719+k*.14,.076),(p*.081+curl*.5,1.729+k,.053),(p*.085+curl,1.756+k-.033*abs(p),.045-v*.48),(p*.096+curl,1.733+k+.69*v-abs(p)*.034,-v+.044)],r(.00032,.00193),c,4,2)
    for j in range(284 if a.high else 72):
        p=r(-1,1);k=r(.005,.043);v=r(.013,.07);x=p*.054
        g.strand('Mane',[(x,1.69,.066),(x,1.71+k,.074),(x-.024,1.708+k*.52,.095+v*.24),(x-.06,1.704+k-v*.46,.093+v*.51)],r(.0003,.0017),mix('221711','7d5f45',r(.03,.72)**1.67),4,2)

def burden(a):
    g=a.part('肩背 · 褪朱与麻带',3)
    r=a.r
    for s in (1,-1):
        # 沿肩峰转过领口，压在斜襟上面。
        c=('71392c' if a.high else '943e2e') if s>0 else '6b4936'
        ps=[(s*.138,1.061,-.063),(s*.171,1.34,-.108),(s*.166,1.383,-.078),(s*.148,1.422,-.021),(s*.153,1.423,.053),(s*.139,1.399,.099),(s*.121,1.347,.143),(s*.071,1.272,.177),(s*.007,1.21,.188),(s*-.116,1.097,.132),(s*-.132,1.033,.013)]
        ps=[(x,y,z+.014*ss(.09,.164,z)) if s==1 else(x,y,z) for x,y,z in ps]
        st=len(g.verts)
        f=stripe(g,ps,.056 if s==1 else .043,c,lambda v:unit((s*.36,sin(pi*ss(.16,.556,v)),-cos(pi*ss(.16,.556,v)))),trim='b0704b' if s>0 else '89674d',steps=7)
        for k in (.123,.88):
            ruche(g,lambda t:f(k,t),68,.00093,tint(c,1.48))
        g.weight(st,lambda x,y,z:torso_weight(y))
    g=a.part('背篓 · 篾条与红棉绳',3,1)
    def b(angle,t,k=0):
        return ((.13+.067*t+k)*cos(angle),.917+.493*t+.012*cos(angle),-.253-.017*t+(.102+.044*t+k)*sin(angle))
    g.grid('Cord',56,8,lambda u,v:b(tau*u,v,-.007),'4e3521',(2.4,1.5))
    for j in range(26):
        q=j*tau/26
        g.tube('Straw',[b(q,k/16,.002) for k in range(17)],.0067,mix('895d32','c8a16b',r(0,1)),5)
    for j in range(32):
        k=r(.81,1.15)
        def cane(u,v):return b(tau*u,(j+.065+.862*v)/32,.008*cos(tau*u*13+pi*j)+.005+.0016*sin(v*pi))
        g.grid('Straw',104 if a.high else 67,3 if a.high else 1,cane,lambda u,v:tint('b98952',k*(.68+.26*sin(pi*v)+.071*v+.095*cos(26*tau*u))), (4,.13))
    for j in (0,.028,.165,.87,.958,1):
        g.tube('Straw',[b(t*tau/64,j,.01)for t in range(65)],.011 if j in (0,1) else .0067,'84532d',8,True)
    for k in range(13):
        for j in range(3):
            angle=tau*k/13+.028*j
            g.tube('Cord',[b(angle,.98+.047*sin(t),.006+.017*cos(t))for t in np.linspace(0,tau,13)],.0028,'ab8455',5,True)
    g.ball('Linen',(0,1.372,-.28),(.171,.074,.124),'595041',27,12)
    for k in range(3):
        g.arc('Linen',[(-.084+.012*k,1.411,-.214),(-.085,1.463,-.33),(-.117,1.427,-.406),(-.153,1.18-.019*k,-.372),(-.119,1.179-.02*k,-.406),(-.085+.013*k,1.425,-.429),(-.071,1.441,-.364)],.0081,'8c3025',7,5)
    for s in (-1,1):
        g.arc('Leather',[(s*.192,1.398,-.273),(s*.163,1.373,-.395),(-s*.022,1.242,-.44),(-s*.143,1.116,-.351),(-s*.164,1.05,-.211)],.0091,'62402b',7,5)
    if a.high:
        g=a.part('盐包 · 绞口与封绳',3,2)
        def sack(u,v):
            b=tau*u;w=.051+.157*max(0,sin(pi*(.04+v*.96)))**.318-.089*bump(v,.917,.041)
            w+=.008*sin(7*b+v*3)+.006*cos(14*b-9*v)
            return (w*cos(b)+.041*v,.903+.62*v+.016*sin(3*b),-.276-w*.781*sin(b))
        g.grid('Linen',79,54,sack,lambda u,v:tint('998468',.74+.23*v+.065*sin(7*tau*u+2*v)),(3,1.86))
        for k in (.38,.43,.912,.927):
            g.tube('Cord',[sack(j/92,k)for j in range(93)],.0072,'653923' if k>.8 else '60432e',6,True)
        g.tube('Linen',[sack(.701,t)for t in np.linspace(.016,.988,61)],.0036,'c1a584',6)
    g=a.part('腰绳 · 铃扣',0)
    g.arc('Cord',[(.093,1.058,.116),(.097,1.069,.145),(.115,1.062,.164),(.129,1.045,.163)],.0052,'773422')
    g.hoop('Gold',(.129,1.045,.163),.012,Z,.0025,'b47e40')
def make(a):
    head(a)
    legs(a,'796556' if a.high else '5a4c41','827260')
    skirts(a,'464343','897259',depth=.329)
    for k in (1,2) if a.high else (1,):
        blouse(a,*[('303d4c','5f5144','998063'),(('39404a' if a.high else '6a4b36'),'413b32','b4966b')][k-1],slot=k,patch='双肩')
    sash(a,'564437','806c51')
    for s in (-1,1):hand(a,s,'895e42',s>0,True)
    burden(a)
    return a
