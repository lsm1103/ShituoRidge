"""阿蓠。发巾贴着后髻缠三重，竹簪、船缆、蓑叶和灯笼独立装配。"""
from 袍服 import *
from 下装 import legs,sash
from 短衣 import blouse
from 面相 import human
def kerchief(a,primary='803326',edge='bf7255',slot=0):
    if a.high and a.idx==3:
        from 发绺 import wrap
        return wrap(a,slot)
    r=a.r
    g=a.part('头巾 · 布褶和竹簪',5,slot)
    def crown(u,v):
        t=u*tau
        h=1.642+.043*cos(t)-.012*cos(3*t)+.002*sin(6*t+.76)
        w=(.098+.0017*sin(t*13)+.0027*sin(8*t+2*v)+.0036*cos(7*t-5*v))*max(0,1-v*v)**.524
        return (w*sin(t),h+(1.736-h)*v,.019+.119/.098*w*cos(t)-v*.025)
    g.grid('Linen',83,29,crown,tint(primary,.812),(1.83,.7))
    for j in range(5):
        phase=(-.022,.021,.005,-.017,.018)[j]
        def wrap(u,v,d=0):
            t=tau*u
            y=1.589+.069*cos(t)+.0076*j+.029*v+phase*sin(t)+.004*sin(2*t+j*.59)+.004*sin(6*t+.74*j)+.0031*cos(9*t+1.7*v)
            k=.0013*cos(t*21+2*v)+.0018*sin(13*t-4*v)+.0023*cos(7*t+2*v)+.0045*sin(v*pi)+d
            w=.093+.0025*j-.026*ss(1.691,1.739,y)+k
            z=.116-.033*ss(1.687,1.732,y)+.0021*j+k
            return (w*sin(t),y,.026+z*cos(t)-.013*ss(1.686,1.743,y))
        g.grid('Linen',108,12,wrap,lambda u,v:tint(primary,.708+.25*sin(v*pi)+.126*cos(7*tau*u+j)+.043*sin(17*tau*u-3*v)),(2.05,.22))
        g.tube('Linen',[wrap(j/91,.917,.0009)for j in range(92)],.00237,mix(primary,edge,.371),6,True)
        if j in (1,3):ruche(g,lambda u:wrap(u,.72,.0011),72,.00068,tint(edge,.864))
    root=(.062,1.604,-.092)
    for i in (0,1):
        paths=[root,(.081+i*.016,1.568,-.097),(.102,1.497,-.121+i*.015),(.127-.032*i,1.394+.042*i,-.075),(.144-.052*i,1.323+.084*i,-.091)]
        f=stripe(g,paths,.051-.013*i,tint(primary,.97+.15*i),lambda v:unit((.512+.29*sin(v*9),.06,-1)),trim=tint(edge,.73))
        for j in range(23):
            p=f(r(.017,.986),1)
            g.strand('Linen',[p,add(p,(.003,-.01,.002)),add(p,(.0,-r(.008,.026),-.005))],r(.00041,.00121),mix(primary,edge,r(0,.63)),3,1)
    g.ball('Linen',root,(.028,.029,.029),tint(primary,.84))
    for i in range(5):
        path=[(.086,1.649+i*.003,-.028),(.078,1.685+i*.005,.047),(.054,1.701+i*.006,.086),(-.035,1.694+i*.008,.118),(-.083,1.646+i*.008,.08)]
        stripe(g,path,.014,tint(primary,.86+.073*i),normal=lambda t:unit((.7-1.4*t,.82,.63)),trim=tint(primary,1.17))
    pin=[(-.149,1.732,-.059),(-.117,1.725,-.057),(.119,1.675,-.036),(.152,1.665,-.032)]
    d=unit(sub(pin[1],pin[0]))
    g.tube('Wood',pin,[.0065,.0058,.0037,.00031],'b6894d',12,cap=True)
    for t in (0,.034,.069,.127,.796):
        p=lerp(pin[0],pin[-1],t)
        g.hoop('Copper',p,.0059,d,.00143,'846137',13)
    g.ball('Wood',pin[0],(.0071,.007,.007),'dab870')
    for s in (-1,1):
        for j in range(34):
            x=r(.036,.063);f=.012*ss(.041,.062,x)
            pts=[(s*x,1.684,.112),(s*(x+.008),1.645,.14-f),(s*(x+.013),1.61,.137-f*2),(s*(x+.027),1.575,.115-f),(s*(x+.019),1.578-r(.01,.081),.117-1.8*f)]
            g.strand('Hair',pts,r(.00015,.00054),mix('1d1918','655646',r(.02,.67)),3,2)
def straw(a,slot=2,c='927244',length=.694):
    if a.high and a.idx==3:
        from 渡船 import raincoat
        return raincoat(a,slot)
    g=a.part('蓑衣 · 草骨与雨丝',3,slot)
    r=a.r
    # 领窄尾宽，胸前留出操作灯和船篙的开口。
    def surface(u,v,e=0):
        t=(u-.5)*(3.794+.119*v)-.359*ss(.112,.379,v)*ss(.566,.962,u)
        t+=.443*ss(.31,.084,v)*(u-.5)*1.86
        w=.102+.226*ss(.0,.316,v)+.062*v+e
        d=.107+.127*ss(.0,.263,v)+.068*v+e
        return (sin(t)*w,1.455-length*v+.056*sin(pi*min(1,v*2.6)),.012-cos(t)*d-.034*v)
    g.grid('Straw',91,29,lambda u,v:surface(u,v,-.003),tint(c,.535),(3,2))
    for layer in range(5):
        orig=.008+layer*.165;end=.327+layer*.164
        n=128 if layer==0 else 164
        for i in range(n):
            u=(i+.3)/n
            t0=orig+r(-.019,.022);v1=end+r(-.049,.047)
            p=r(.008,.026);w=r(.003,.0107);direction=r(-.016,.016)
            tint0=tint(c,r(.664,1.235)*(1-.257*layer/5))
            def f(x,v):
                h=t0+(v1-t0)*v
                return surface(u+direction*v+(x-.5)*w*(1-.32*v),h,p+.042*(1-layer*.148)*v+.013*sin(v*pi+.42)+.005*sin(5*v+u*13)+.002*sin(x*pi))
            g.grid('Straw',3,8,f,lambda x,v:tint(tint0,.672+.316*v+.093*sin(x*pi)),(.061,.69))
            if i%2==0:g.tube('Straw',[f(.44,t/9) for t in range(10)],.00109,tint(tint0,1.22),4)
            p0=f(.512,.87);p1=f(.46,1)
            g.strand('Straw',[p0,p1,add(p1,(r(-.01,.01),r(-.074,-.003),r(-.01,.01)))],r(.00049,.00271),tint(tint0,.88),3,1)
    # 肩头短篾分层压住上衣，下面的长蓑从肘后分开。
    for s in (-1,1):
        for j in range(96):
            t=r(0,.173);v=r(.66,1)
            q=.091+.038*cos(j*3)
            p=[(s*r(.048,.115),1.475,.011+t*.33),(s*(.143+.087*v),1.42+.024*v,q*.839),(s*(.226+.073*v),1.353,.063+t*.524),(s*(.218+.153*v),1.244+r(-.038,.064),.091+t*.56)]
            g.strand('Straw',p,r(.00134,.00483),tint(c,r(.476,1.249)),4,3,.39)
    for j in range(3):
        for s in (-1,1):
            g.arc('Cord',[(s*.19,1.384,-.052),(s*.129,1.437,.041),(s*.124,1.408,.117),(s*.099,1.359,.156),(s*.013,1.324+j*.006,.196)],.0057,tint(c,.63+.226*j),7,4)
    g.ball('Cord',(.0,1.328,.193),(.021,.019,.013),'5c3b27')
def deckline(a,s=1,slot=1):
    g=a.part('船缆 · 七圈盘绳',19 if s>0 else 10,slot)
    p=anchor(a,s)
    axis=bar(a,s)
    side=unit(cross(axis,Y))
    left,right=clasp(a,s,g,.009,'724729',.075,'Cord')
    p=add(p,(.0,-.118,.021))
    for k in (left,right):
        g.arc('Cord',[k,add(k,(.0,-.071,.016)),p],.0078,'7c5130',7,5)
    for j in range(7):
        def at(t):
            h=t*tau
            q=add(p,add(m(axis,.077*sin(h)),m(side,(j-3)*.0039+.012*sin(h+j*.91)*(1-cos(h)))))
            return add(q,(.0,-(.119+.007*j)*(1-cos(h)),.011*(1-cos(h))))
        g.tube('Cord',[at(t/74)for t in range(75)],.0053,tint('956e43',.74+.34*cos(j*2)),7,True)
    bound(g,a,s)
def lantern(a,s=1,slot=2):
    h=a.part('灯笼 · 提梁和油纸',19 if s>0 else 10,slot)
    p=anchor(a,s)
    A,B=clasp(a,s,h,.0081,'795531',.078)
    center=add(p,(0,-.268,.026))
    for i,v in enumerate([A,B]):
        d=unit(sub(v,p))
        h.hoop('Copper',v,.0082,d,.00238,'b48855',15)
        out=unit((d[0],0,d[2]))
        q=add(center,m(out,.071))
        # 提梁随手倾斜，两侧绳头都要回到水平的灯盖。
        top=add(q,(0,.114,0))
        mid=add(lerp(v,top,.48),m(out,.006))
        h.arc('Cord',[v,mid,top],.0049,'694223',6,5)
        h.hoop('Copper',add(top,(0,.007,0)),.0093,cross(out,Y),.00244,'a6713e',14)
        h.ball('Wood',top,(.009,.009,.009),'734a29',12,7)
    x,y,z=center
    def at(u,v,b=0):
        t=tau*u
        w=.068+.035*sin(pi*v)**.62+.0012*cos(11*t+3*v)+b
        return (x+w*sin(t),y+(v-.5)*.216,z+w*cos(t))
    h.grid('Lamp',60,31,at,lambda u,v:mix('ad571f','ffdb8b',clamp(sin(pi*v)*(.717+.167*sin(5*tau*u+7*v)+.133*cos(11*tau*u-5*v))+.106)))
    for up in (-1,1):
        q=(x,y+up*.112,z)
        h.tube('Wood',[add(q,(0,-.01,0)),add(q,(0,.01,0))],.079,'3f2a20',31,cap=True)
        for k in (-1,1):h.hoop('Copper',add(q,(0,.007*k,0)),.0789,Y,.003,'99734b')
    for j in range(11):
        for s0 in (-1,1):
            h.tube('Straw',[at((j+s0*v*1.36)/11,v,.0026) for v in np.linspace(0,1,27)],.00251,'5d371d',5)
    for v in (.1,.5,.9):ring(h,lambda u,t:at(u,t,.0033),v,.00328,'674424','Straw',62)
    h.ball('Gold',(x,y-.137,z),(.011,.021,.011),'b47f40')
    bound(h,a,s)

def make(a):
    human(a);kerchief(a)
    legs(a,'514638','806949')
    for slot,colors in [(1,('87644f','704633','ab8763')),(2,('5c4940','674536','ab8869'))]:
        if a.high:
            colors=('8b7864','675546','ab936d') if slot==1 else ('61564b','53483c','957e5e')
        blouse(a,*colors,slot=slot,wet=slot==2)
        skirt=shell(a,slot,'514139' if slot==1 else '463933','785d43','3a3230',[(.339,.268,.187,-.009),(.519,.245,.177,.0),(.769,.221,.173,.008),(1.059,.16,.121,.012)],'围裳 · 泥脚',False,.009,.047,.0118,emb=False)
        if a.high:
            from 渡船 import overskirt
            overskirt(a,slot,skirt,colors)
    waist(a,0,'5b3d32','8a664c',-.019,False,1.045,'绳结')
    if a.high:
        from 渡船 import boatwoman
        boatwoman(a,lantern)
        straw(a)
        return a
    joint(a,1,(.3,1.137,.089),(.351,1.006,.295),(-.096,-.89,.418),(-.902,.007,-.29))
    joint(a,-1,(-.281,1.126,.018),(-.303,.898,.112),(.231,-.964,.106),(.968,.161,-.134))
    arms(a,'a46b4d',.967,holds=(1,))
    deckline(a);straw(a);lantern(a)
    return a
