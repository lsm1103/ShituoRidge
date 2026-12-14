"""群演各共用一套躯体和指骨，按组内的固定扮相换衣、头发和职业物件。"""
from 山客 import *
from 面相 import human
from 船头 import straw,kerchief,deckline
from 县衙 import cap,exposed,pencil
def hairpiece(a,slot,how='低髻',c='29211e',edge='74604a'):
    g=a.part('头发 · '+how,5,slot)
    r=a.r
    bald=how=='秃顶';loose=how=='散发';old=how in ('灰鬓','妇髻')
    def f(t,v,k=0):
        x,z=sin(t),cos(t)
        start=1.596+.064*max(0,z)**.69-.068*max(0,-z)**.56-.005*cos(2*t)+.0051*cos(7*t)+.0034*sin(16*t)
        start+=.012*max(z,0)*sin(t*3+.8*slot)-.016*bump(z,.34,.163)
        if bald:
            start+=.066*ss(.023,.873,z)
        width=.092 if old else .089
        top=1.724+.007*sin(t*4+v)*sin(pi*v)
        height=start+(top-start)*(1-(1-v)**1.612)+k*v
        rad=sqrt(max(.0001,1-v*v))
        return (x*(width*rad+.0051*sin(pi*v)+k),height,.032-.032*v+z*(.109*rad+.0046*sin(pi*v)+k))
    def shade(t,v):
        grey=bump(cos(t),.437,.574) if old else .0
        return mix(c,edge,.119+.061*cos(t*31+v*3)+.363*grey)
    span=.718 if bald else 1
    g.grid('Hair',67,24,lambda u,v:f(u*tau*span+(1-span)*pi,v*(.596 if bald else 1)),lambda u,v:shade(u*tau,v))
    for j in range(483 if loose else 285):
        t=r((1-span)*pi,(1+span)*pi);s0=r(-.034,.329)+.184;k=r(.001,.008);color=tint(shade(t,.37),r(.61,1.83))
        path=[]
        for i in range(7):
            v=i/6*(.596 if bald else .963)
            q=f(t+s0*v+.047*sin(pi*v),v,k)
            if i==0:q=add(q,(0,-r(.001,.019),-.004))
            path.append(q)
        g.strand('Hair',path,r(.00043,.00178),color,3,2)
        if loose and (t>1.146 and t<5.093):
            p=f(t,.21,.005)
            delta=(.01*sin(t),-.164,.026*cos(t))
            g.strand('Hair',[p,add(p,m(delta,.61)),add(p,delta),add(p,(.031*sin(t),r(-.329,-.149),.064*cos(t)))],r(.00046,.00172),color,3,3)
    if how in ('灰鬓','低髻','高髻','妇髻','双辫','短髭','散发'):
        sign=(-1 if slot%2==0 else 1)
        for j in range(125):
            t=r(-1.42,1.42)
            k=r(.003,.013);h=r(-.037,.064)
            root=add(f(t,.016,.001),(.0,r(-.009,.005),-.004))
            p=f(t+.17*sign,.186,k)
            q=f(t+.379*sign,.338,k)
            tip=f(t+.729*sign+h,.768,.007)
            g.strand('Hair',[root,p,q,tip],r(.00018,.00128),tint(shade(t,.37),r(.7,1.561)),3,3)
        for i in range(68):
            x0=(-.049 if slot%2 else .023)+r(-.006,.01)
            z=.138+r(-.008,.009)
            end=r(1.586,1.649)
            g.strand('Hair',[(x0*.38,1.685,.071),(x0*.584,1.669,z),(x0,1.631,z+.001),(x0*1.229,end,z-.014)],r(.00011,.00061),tint(shade(.73,.22),r(.68,1.08)),3,3)
    if how in ('低髻','高髻','灰鬓','妇髻'):
        high=how=='高髻';x,y,z=(.011,1.769,-.009)if high else (.008,1.601 if old else 1.669,-.093)
        origin=(x,y,z)
        g.ball('Hair',origin,(.058,.055,.058),tint(c,1.11),27,15)
        for j in range(72):
            b=tau*j/72
            pts=[]
            for v in np.linspace(.0,1,9):
                t=v*1.41+b;w=.052+.015*sin(pi*v)-.012*v
                pts.append((x+w*cos(t),y+.108*(v-.5),z+.995*w*sin(t)))
            g.strand('Hair',pts,r(.00084,.0031),mix(c,edge,r(.02,.671)),4,2)
        for j in range(5):g.hoop('Hair',add(origin,(0,.027+j*.005,0)),.051-.003*j,Y,.0047,tint(c,1.34))
        g.tube('Wood',[(x-.117,y-.027,z+.026),(x+.122,y+.017,z-.016)],[.00281,.0053],'876038',11,cap=True)
        for j in range(3):g.hoop('Cord',add(origin,(0,-.049+.005*j,.0)),.053,Y,.0044,'78614d')
    if how=='双辫':
        for s in (-1,1):
            def root(t):
                return (.081*s+.018*s*sin(pi*t),1.567-.31*t,-.047+.027*sin(6*t)-.106*t)
            for j in range(3):
                pts=[]
                for t in np.linspace(0,1,44):
                    b=t*5*tau+j*tau/3
                    pts.append(add(root(t),(.011*cos(b),.003*sin(b),.009*sin(b))))
                g.tube('Hair',pts,np.linspace(.013,.007,44),tint(c,.94+.153*j),9)
            for j in range(3):g.hoop('Linen',root(.894+.016*j),.019,Y,.00478,'88764b')
    for s in (-1,1):
        for j in range(35):
            x=r(.071,.084);u=r(-.011,.012)
            g.strand('Hair',[(s*.066,1.681,.082),(s*x,1.637,.095+u),(s*x,1.587,.097+u),(s*(x+.008),r(1.487,1.568),.072+u)],r(.00014,.00089),mix(c,edge,r(.02,.71)),3,3)
    if how in ('短髭','灰鬓','秃顶'):
        for s in (-1,1):
            for j in range(88):
                x=r(.001,.022);z=.144-.352*x
                g.strand('Hair',[(s*x,1.544,z-.009),(s*(x+.007),1.537,z+.004),(s*(x+.016),1.531,z+.004),(s*(x+.027),1.515+r(-.011,.011),z-.014)],r(.00031,.0011),mix(c,edge,r(.001,.632)),3)
def strawhat(a,slot,c='876137',small=False):
    g=a.part('斗笠 · 篾骨与笠沿',5,slot)
    top=1.931 if small else 1.866
    width=.252 if small else .281
    def at(u,v,d=0):
        b=tau*u
        rad=.011+v*width
        return (rad*sin(b),top-.191*v+.005*sin(b*6)*v-.026*cos(b)*v+d,.029+rad*cos(b))
    g.grid('Linen' if small else 'Straw',111,36,at,lambda u,v:tint(c,.843+.068*cos(29*tau*u)+.089*sin(44*tau*u+8*v)+.084*cos(54*v)))
    g.grid('Straw',82,14,lambda u,v:at(u,v,-.0078),tint(c,.612))
    for j in range(29):
        g.tube('Straw',[at(j/29,v,.0017)for v in np.linspace(0,1,19)],.00341,tint(c,.724 if j%2==0 else 1.223),5)
    for k in range(21 if not small else 6):
        v=(k+.171)/(20.31 if not small else 5.421)
        g.tube('Straw',[at(j/97,v,.002+.0029*sin(28*tau*j/97+k*pi)) for j in range(98)],.00211,tint(c,1.19 if k%2 else .95),5,True)
    for v in (.027,.176,.99,1):
        g.tube('Straw' if not small else 'Copper',[at(j/97,v) for j in range(98)],.0062,tint(c,.706) if not small else 'ae8849',7,True)
    g.ball('Wood',(.0,top,.03),(.033,.019,.033),'604533')
    for s in (-1,1):
        if small:continue
        g.arc('Cord',[(s*.141,top-.113,.03),(s*.091,1.55,.086),(s*.067,1.487,.112),(s*.019,1.466,.123)],.00353,'7c5736',6,6)
def burden(a,slot,salt=False):
    g=a.part('肩背 · 包袱' if not salt else '肩背 · 盐袋',3,slot)
    r=a.r
    def surface(u,v,off=0):
        b=tau*u
        w=.026+.177*sin(pi*v)**.483-.046*bump(v,.923,.042)
        w+=.0061*sin(9*b+6*v)+.0051*cos(19*b+4*v)+off
        return (w*sin(b)+.019*sin(v*5),.858+.526*v+.011*cos(4*b),-.271+.718*w*cos(b))
    g.grid('Linen',73,49,surface,lambda u,v:tint('886c4f' if salt else '756149',.814+.136*sin(9*tau*u+6*v)+.065*cos(7*tau*u-5*v)),(2.67,1.54))
    for v in (.344,.379,.899,.925):
        g.tube('Cord',[surface(i/68,v,.0036)for i in range(69)],.00698,'573b2b',7,True)
    for s in (-1,1):
        stripe(g,[(s*.141,1.065,-.34),(s*.18,1.275,-.177),(s*.153,1.376,-.082),(s*.155,1.423,.027),(s*.142,1.366,.142),(s*.152,1.227,.168),(s*.179,1.12,.091),(s*.147,1.033,-.224)],.052,'66513d',lambda t:unit((s*.41,sin(pi*ss(.186,.566,t)),-cos(pi*ss(.186,.566,t)))),trim='a2805c')
    if salt:
        for i in range(37):
            b=r(0,tau);w=r(.012,.067)
            g.ball('Tooth',(w*sin(b)-.017,1.36+r(-.018,.035),-.273+w*.71*cos(b)),(.018,.018,.016),tint('f6e8bf',r(.793,1.068)),8,5)
    else:
        g.ball('Linen',(-.019,1.368,-.27),(.062,.052,.053),'735339')
        g.arc('Linen',[(-.017,1.379,-.27),(-.13,1.435,-.281),(-.137,1.412,-.298),(-.014,1.381,-.279),(.093,1.418,-.281),(.09,1.378,-.285),(.0,1.377,-.271)],.011,'8b7356',8,7)
def pole(a,slot):
    g=a.part('竹篙 · 护头与竹节',19,slot)
    p=anchor(a,1);axis=bar(a,1)
    def q(t):return add(p,m(axis,(t-p[1])/axis[1]))
    heights=[.013,.042,p[1]-.11,p[1]-.032,p[1]+.052,p[1]+.094,2.018,2.036]
    g.tube('Wood',[q(y)for y in heights],[.014,.018,.012,.01103,.01103,.012,.013,.011],'967040',21,cap=True)
    for i in range(10):
        y=.123+.201*i
        if abs(y-p[1])<.135:continue
        g.hoop('Cord',q(y),.0157 if y<.682 else .013,axis,.00452,'6e4e2c',16)
    g.tube('Copper',[q(.008),q(.102)],[.017,.018],'4c3b2c',16,cap=True)
    bound(g,a,1)

def crew(a):
    human(a,False)
    legs(a,'564940','94785b')
    joint(a,1,(.284,1.131,.108),(.34,1.058,.36),(.0,.0,1),(-1,.0,.0))
    joint(a,-1,(-.284,1.143,.04),(-.329,.891,.131),(.202,-1,.103),(1,.27,-.13))
    arms(a,'a67451',.992,holds=(1,))
    for slot,(col,lining,edge,how) in enumerate([
        ('76695d','52493c','ab9379','高髻'),('645344','514437','947758','挽发'),('85634b','4e3b31','b38962','低髻'),
        ('704329','533929','a1784e','秃顶'),('73634b','625445','b79971','灰鬓'),('494f59','434047','938167','头布'),
        ('5d5a49','514c3e','947b5b','散发'),('745243','4a3430','9f7659','短髭'),('363a45','262831','a89361','官帽')],1):
        hairpiece(a,slot,how,'3b332c' if how=='灰鬓' else '211c1a','a79882' if how in ('灰鬓','秃顶')else '6b4f37')
        if slot in (7,9):
            colors=(col,lining,edge)
            robe(a,slot,colors,0,slot==9,.185 if slot==9 else .316,.0 if slot==9 else .027)
            for s in (-1,1):layers(a,s,slot,colors,slot==9,False,.066,.083)
            waist(a,slot,'503c2d',edge,.0,slot==9)
        else:
            blouse(a,col,lining,edge,slot,sleeved=slot!=4)
            skirts(a,col,edge,slot,depth=.229+.0233*(slot%4))
            sash(a,'55402d' if slot%2==0 else '44342e',edge,slot,anchor=1 if slot%2 else -1)
        if slot==4:
            for s in (-1,1):exposed(a,s,'a67451',slot)
        if slot==2:
            strawhat(a,slot);pole(a,slot)
        elif slot==6:kerchief(a,'343d4b','887965',slot)
        elif slot==9:cap(a,6,slot);pencil(a,slot)
        elif slot in (1,4,5,8):burden(a,slot)
        if slot not in (2,9):
            g=a.part('手中工筹',19,slot)
            A,B=clasp(a,1,g,.00962,'624026',.082,'Wood')
            g.hoop('Cord',A,.0114,bar(a,1),.00264,'644127')
            g.hoop('Cord',B,.011,bar(a,1),.00285,'c09356')
            # 新旧工筹用不同色线缠头，刻槽数与衣装对应。
            for j in range((slot-1)%4+1):g.hoop('Cord',add(A,m(bar(a,1),.008+j*.005)),.01085,bar(a,1),.00148,edge)
            bound(g,a,1)
        if slot==8:
            g=a.part('左膝 · 旧伤布',12,slot)
            for j in range(5):
                g.tube('Linen',[(-.146+.086*sin(t),.436+.014*j+.029*cos(t),.015+.099*cos(t)) for t in np.linspace(0,tau,34)],.0127,'635043' if j!=3 else '998066',9,True)
    return a

def make(a):
    if a.idx==15:return crew(a)
    if a.idx==16:return market(a)
    return mouse(a)

def carry(a,slot,mode):
    g=a.part('菜篮 · 时蔬' if mode==1 else '食篮 · 遮雨' if mode==2 else '食篮 · 粥碗',19,slot)
    p=anchor(a,1)
    A,B=clasp(a,1,g,.0087,'815b36',.078)
    x,y,z=add(p,(.013,-.332,.026))
    r=.163 if mode!=3 else .136
    h=.198 if mode!=3 else .081
    if mode==1:y-=.057
    if mode==3:y+=.056
    f=basket(g,(x,y,z),r,h,'8b5c35',mode==1)
    for k,q in enumerate((A,B)):
        # 两端撑弦穿进篮沿，不把整根弧形提梁穿过掌面。
        t=atan2(q[0]-p[0],q[2]-p[2])/tau
        v=f(t,.954)
        g.arc('Straw',[q,add(q,m(unit(sub(q,p)),.038)),add(v,(.0,.067,.0)),v],.00774,'81522e',8,6)
        for j in range(3):g.hoop('Cord',add(v,(.0,.013+.005*j,.0)),.00761,Y,.0026,'a37b44',15)
    if mode==2:
        g.loft('Straw',[(x,y+h+t,z,w,w*.795) for w,t in ((r,.0),(r,.014),(.116,.032),(.086,.034),(.017,.044),(.002,.045))],'7e5b3a',38)
        for j in range(10):
            w=r*(1-.074*j)
            g.tube('Straw',[(x+w*sin(t),y+h+.015+.0033*j,z+.796*w*cos(t))for t in np.linspace(0,tau,53)],.00486,tint('aa8553',.874+.146*cos(j*2)),5,True)
        g.ball('Wood',(x,y+h+.058,z),(.029,.021,.029),'5d3b26')
    if mode==3:bowl(g,(x,y+.008,z),.113,.113,'b8ad91','79523b',chip=True)
    bound(g,a,1)
def market(a):
    human(a,False)
    legs(a,'443932','655440')
    joint(a,1,(.297,1.126,.086),(.362,.995,.29),(-.12,-.937,.34),(-.924,.13,-.268))
    joint(a,-1,(-.293,1.159,.134),(-.339,.934,.279),(.169,-.91,.261),(.918,.056,-.261))
    arms(a,'a07254',.967,holds=(1,))
    for i,(top,inside,hem,skirt,how) in enumerate([('715046','503c35','a38462','4d4141','妇髻'),('665844','423338','927756','413930','头布'),('475247','47413f','af9072','3f4445','双辫')],1):
        hairpiece(a,i,how,'2c2421','918070' if i==1 else '77654e')
        blouse(a,top,inside,hem,slot=i)
        shell(a,i,skirt,hem,inside,[(.166,.286,.205,-.02),(.413,.248,.18,-.01),(.716,.224,.172,.008),(1.047,.17,.139,.023)],'长裙 · 靠边密褶',False,.008,.015,.0114,emb=i==3)
        waist(a,i,inside,hem,-.013,False,1.041,'布结')
        carry(a,i,i)
    kerchief(a,'8c6934','b0915e',2)
    straw(a,2,'866d4c',.721)
    return a
def mouse(a):
    little(a);tail(a,17)
    legs(a,'584637','8a6946')
    p=serve(a,'7c5a4a',.961)
    for i,(col,c1,edg) in enumerate([('817159','5a4b40','a48663'),('384054','584237','957454'),('6b4c35','422e27','91744b')],1):
        blouse(a,col,c1,edg,slot=i)
        skirts(a,col,edg,i,.286+.023*i)
        sash(a,'473427',edg,slot=i)
    burden(a,1,True)
    strawhat(a,2,'403737',True);talisman(a,2,(-.112,1.049,.153),'be8d43',.041)
    apron(a,3,'a7885d','715038',.694)
    # 三套装束共用托掌，覆盐、腰牌和三碟菜各自落在手上。
    for i in range(1,4):
        g=a.part(('破碗 · 盐样','托盘 · 验牌','托盘 · 送席')[i-1],3,i)
        x,y,z=q=add(p,(.0,.0005 if a.high else -.006,.031))
        plate(g,q,.177,'795733' if i==1 else '423029')
        if i==1:
            bowl(g,add(q,(0,.013,0)),.115,.076,'8e7150','49382f',chip=True)
            for j in range(27):
                b=a.r(0,tau);w=a.r(0,.083)
                g.ball('Tooth',(x+sin(b)*w,y+.109-.357*w,z+cos(b)*w),(.019,.018,.017),tint('efe4cb',a.r(.66,1.128)),8,5)
        if i==2:
            for j in range(4):
                center=(x+(.067 if j%2 else -.063),y+.031+.007*j,z-.016+.034*j)
                g.box('Copper',center,(.093,.012,.078),'b18643',.174*j)
                g.hoop('Gold',add(center,(0,.007,0)),.024,Y,.0029,'dbb563',22)
                g.tube('Cord',[center,add(center,(.017,.012,-.055)),add(center,(.024,.016,-.086))],.0029,'8b3928',6)
        if i==3:
            for j in range(3):
                b=tau*j/3
                center=(x+.087*sin(b),y+.013,z+.087*cos(b))
                bowl(g,center,.072,.051,'d0b681','826142',chip=True)
                for k in range(7):
                    t=tau*k/7
                    g.ball('Skin',add(center,(.033*sin(t),.055,.033*cos(t))),(.019,.017,.019),['92754c','996342','798546'][j],12,7)
    return a
