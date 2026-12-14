"""县衙、会馆和船上的五人。帽形、肚量、袖口、手里所持的东西分别决定每人的轮廓。"""
from 袍服 import *
from 下装 import legs,sash,skirts
from 短衣 import blouse
from 面相 import human
from 船头 import straw

def cap(a,mode,slot=0):
    merchant=mode==5
    main={4:'292829',5:'523925',6:'1d1c23'}[mode]
    trim={4:'55504a',5:'c09653',6:'3b3738'}[mode]
    g=a.part('团帽 · 点翠' if merchant else '幞头 · 襆脚',5,slot)
    R=a.r
    def fit(u,v,h=0):
        b=u*tau
        w=.107 if merchant else .102
        top=.095 if merchant else .174 if mode==6 else .131
        over=(.936 if mode==4 else .917 if merchant else .804)
        vol=1+.021*sin(11*b+v*2)+.012*sin(6*b+v*3)-.048*cos(b*5+v*2)*v
        vol*=1-.121*v-.081*v*v-.775*ss(over,1,v)**2
        if merchant:vol*=sqrt(max(0,1-v*v))*.985
        else:vol+=.02*sin(28*v+2*sin(4*b))
        y=1.619+.041*cos(b)+.005*sin(2*b)+.0016*sin(6*b)
        return ((vol*w+h)*sin(b)+.01*v,lerp((y,0,0),(1.668+top+.008*sin(4*b)*(1-v),0,0),v)[0],.024+(.125*vol+h)*cos(b)-.043*v)
    mat='Silk' if merchant else 'Linen'
    g.grid(mat,84,33,fit,lambda u,v:tint(main,.956+.06*sin(7*tau*u+4*v)+.047*cos(42*v+2*sin(tau*u*4))),(2.01,.94))
    def band(u,v,h=0):
        b=tau*u
        p=fit(u,v*.21,.004+.002*sin(pi*v)+h)
        return (p[0],1.617+.033*cos(b)+.008*sin(b*2)+.046*v+.0033*sin(8*b+2*v),p[2])
    g.grid(mat,108,11,band,tint(main,1.179),(2.25,.25))
    for k in (.037,.117,.905,.979):ring(g,band,k,.0015,trim if merchant else mix(main,trim,k*.572),'Fleck' if merchant else 'Linen')
    for k in range(6):
        g.tube(mat,[fit(k/6,v,.0015) for v in np.linspace(.21,.992,34)],.002,tint(trim,.741),6)
    if merchant:
        q=(.01,1.771,-.018)
        g.ball('Silk',q,(.041,.029,.041),'45301e',23,13)
        for k in range(3):g.hoop('Gold',add(q,(0,.009*k-.021,0)),.0336,Y,.0017,'986831')
        p=band(0,.442,.0023)
        g.box('Gold',p,(.073,.038,.012),'9e6a35')
        g.ball('Gloss',add(p,(0,0,.007)),(.029,.016,.008),'92a383',19,13)
        for s in (-1,1):
            g.ball('Gold',add(p,(s*.036,0,.006)),(.005,.007,.003),'cca369')
        for k in range(31):
            g.arc('Fleck',[band((k+t)/31,.49+.288*sin(t*tau*1.5),.0016) for t in np.linspace(0,1,12)],.00084,'af874d',4,1)
    else:
        p=(.0,1.63,-.11);g.ball('Linen',p,(.047,.029,.028),main)
        for s in (-1,1):
            route=[p,(s*.035,1.587,-.109),(s*.043,1.538,-.146),(s*.054,1.445,-.171),(s*.082,1.319,-.172),(s*.101,1.26+.062*s,-.161)]
            stripe(g,route,.034 if mode==4 else .046,main,lambda v:unit((s*.5*cos(v*8),.04,-1)),trim=tint(trim,.73))
        for i in range(3):
            stripe(g,[(-.086,1.659+i*.007,-.031),(-.078,1.703+i*.008,.067),(.00,1.719+i*.016,.121),(.087,1.706+i*.016,.064),(.095,1.659+i*.003,-.02)],.019,tint(main,1.131),lambda t:unit((2*t-1,.12,.75)),trim=tint(main,1.42))

def pouch(a,slot,p,c='866345',amount=1,mat='Linen',title='扎口袋',bone=1):
    g=a.part(title,bone,slot)
    x,y,z=p;r=a.r
    def at(u,v,h=0):
        b=tau*u
        yy,w=interp(crv0,v)
        w+=.0064*sin(11*b+v*1.7)*(.247+ss(.31,.72,v))+.0027*sin(b*9-4*v)+h
        return (x+amount*(w*sin(b)+.007*v),y+yy*amount+.004*cos(b*5),z+amount*w*.81*cos(b))
    crv0=crv([(-.164,.002),(-.154,.062),(-.127,.084),(-.09,.086),(-.05,.064),(-.023,.038),(0,.024),(.016,.041),(.035,.044),(.03,.003)],4)
    g.grid(mat,61,len(crv0)-1,at,lambda u,v:tint(c,.86+.109*cos(11*tau*u+2*v)+.07*cos(9*tau*u-4*v)),(1.63,.87))
    for j in range(4):
        g.tube('Cord',[(x+.005+amount*.035*sin(t),y+.0041*j-.01+cos(t*2+j)*.0018,z+amount*.03*cos(t))for t in np.linspace(0,tau,43)],.0033,'664329',6,True)
    for s in (-1,1):
        g.arc('Cord',[(x,y,z+.02),(x+s*.027,y+.013,z+.026),(x+s*.042,y+.004,z+.029),(x+s*.026,y-.011,z+.03),(x,y,z+.024),(x+s*.053,y-.027,z+.057),(x+s*.061,y-.082,z+.071)],.00276,'805935')
    return g

def ledger(a,slot,s=1,book=False):
    g=a.part('线订底册' if book else '户帖 · 四折朱印',19,slot)
    r=a.r
    def pt(u,v,layer=0,h=0):
        t=.087+.157*u
        w=(v-.378)*.201+.008*sin(4*u)
        d=.0465+.004*layer+h
        d+=.0022*sin(6*v+u*4)*ss(.32,1,u)+.002*sin(pi*u)
        return anchor(a,s,t,w,d)
    paper='b4936c' if not book else 'c9b48b'
    for j in range(6):
        fold=(j-2.5)*.28
        g.grid('Paper',21,26,lambda u,v:pt(u,v,fold),lambda u,v:tint(paper,.8+.123*sin(u*pi)+.061*cos(v*13+j*.5)),(.76,.93))
        for edge in (0,1):
            g.tube('Paper',[pt(u,edge,fold)for u in np.linspace(0,1,32)],.00069,tint(paper,.77+j*.05),5)
            g.tube('Paper',[pt(edge,v,fold)for v in np.linspace(0,1,32)],.00067,tint(paper,.72+j*.06),5)
    if book:
        for side in (-1,1):g.grid('Linen',27,34,lambda u,v:pt(u,v,.913*side),lambda u,v:tint('343339',.74+.2*sin(pi*u)+.17*cos(pi*v)),(.78,1.2))
        g.grid('Paper',8,17,lambda u,v:pt(.622+.205*u,.506+.415*v,-1.04),'c3a579')
        for k in range(6):
            v=.066+k*.172
            g.arc('Cord',[pt(.942,v,-1.06),pt(1.017,v,-1.12),pt(1.018,v,1.08),pt(.941,v,1.07),pt(.942,v,-1.06)],.00129,'9c7c50')
        for side in (-1,1):g.tube('Cord',[pt(.942,v,1.08*side)for v in np.linspace(.065,.929,44)],.00144,'94714d',6)
    else:
        for j in range(3):
            g.tube('Paper',[pt((j+1)/4,v,-.92) for v in np.linspace(0,1,25)],.00073,'816748',5)
        for x,y in [(.213,.217),(.71,.76)]:
            for k in (0,1):
                g.tube('Paper',[pt(x+.174*u,y+.133*v,-1) for u,v in [(0,0),(0,1),(1,1),(1,0),(0,0)]],.00148,'963a21',6)
            for u in (.039,.082,.119):
                g.arc('Paper',[pt(x+u,y+.024,-1),pt(x+u,y+.096,-1),pt(x+u+.023,y+.1,-1)],.00084,'972f19',4,1)
        for k in range(7):
            for j in range(5):
                v=.226+.109*j+r(-.037,.027)
                u=.318+k*.087
                g.tube('Paper',[pt(u,v,-.873),pt(u-.012,v+.016,-.876),pt(u+.004,v+.039,-.875)],.00081,tint('44352b',r(.73,1.18)),4)
    bound(g,a,s)
def pencil(a,slot=0,s=1):
    g=a.part('提笔 · 笔毫与悬绳',19,slot)
    p=anchor(a,s);v=bar(a,s)
    def pt(t):return add(p,m(v,t))
    g.tube('Wood',[pt(-.111),pt(-.056),pt(-.046),pt(.047),pt(.054),pt(.156)],[.0091,.0091,.01062,.01062,.008,.0067],'754628',14,cap=True)
    for h in (-.116,.142):
        g.tube('Onyx',[pt(h),pt(h+.019)],.0087,'30221a',11,cap=True)
        for k in (0,.0134):g.hoop('Copper',pt(h+.002+k),.0086,v,.00134,'ae7733',17)
    g.tube('Hair',[pt(-.114),pt(-.13),pt(-.148),pt(-.16)],[.0077,.0089,.0061,.0012],'d9c29e',18)
    g.tube('Onyx',[pt(-.145),pt(-.156),pt(-.171)],[.0069,.0037,.00019],'201812',13)
    g.arc('Cord',[pt(.156),add(pt(.177),(.009,.002,.005)),add(pt(.176),(-.006,.002,.001)),pt(.156)],.00149,'6b4534')
    bound(g,a,s)

def badge(a,body,slot=1):
    """龟背纹绣边与白鹭补子。丝线和衣身使用相同的胸骨权重。"""
    g=a.part('胸补 · 白鹭涉水',3,slot)
    def pt(u,v,h=0):
        t=.111*(2*u-1)
        x,y,z=body(t,.211+.503*v,.041+h)
        return (x,y,.239-.032*(2*u-1)**2+.009*sin(pi*v)+h)
    g.grid('Silk',45,36,pt,'233443',(1.124,.992))
    for d in (.008,.028,.064):
        for e in (0,1):
            for k in (0,1):
                g.tube('Fleck',[pt(t if e else abs(d-k),abs(d-k) if e else t,.003)for t in np.linspace(d,1-d,26)],.00217,'b69a63',6)
    def line(pts,col,w=.0023):
        g.arc('Fleck',[pt(x,y,.006)for x,y in pts],w,col,5,3)
    for k in range(5):line([(x,.138+.078*k+.026*sin(x*24+1.57*k))for x in np.linspace(.113,.884,26)],'947046',.00154)
    for k in range(9):
        u=k/8
        line([(.521,.475),(.43,.477+.182*u),(.12+.158*u,.507+.345*u)],mix('e6d4ae','907655',u*.69),.0055)
        line([(.537,.441),(.636,.447+.149*u),(.861-.144*u,.364+.266*u)],mix('ae9779','e9d5ad',u),.0051)
    line([(.303,.369),(.51,.469),(.612,.552),(.523,.727),(.649,.789)],'e4d3b3',.0087)
    g.ball('Fleck',pt(.642,.782,.011),(.018,.014,.004),'e1cba0')
    g.ball('Onyx',pt(.664,.791,.016),(.004,.003,.002),'201914')
    line([(.684,.78),(.748,.776),(.862,.735)],'b88443',.0024)
    for k in range(2):line([(.521,.431),(.461+.093*k,.332),(.391+.08*k,.203)],'a08347',.0021)
    settle(a,body,g)


def invoice(a):
    human(a);cap(a,4)
    legs(a,'493e37','554335',shoe=True)
    joint(a,1,(.289,1.153,.111),(.153,1.182,.353),(-.87,.046,.551),(-.589,.09,-.905))
    joint(a,-1,(-.306,1.163,.142),(-.35,.93,.289),(.17,-.98,.181),(1,.09,-.146))
    a.paperhand=1;arms(a,'a66d4d',holds=(1,),stain='a33020')
    for slot,colors in [(1,('303a4c','474548','978069')),(2,('292e36','484648','817364'))]:
        robe(a,slot,colors,.003,False,.261,.021)
        for side in (-1,1):layers(a,side,slot,colors,False,False,.074,.081)
    waist(a,0,'4c3428','8d6e4b',dec='皮绳');pouch(a,0,(-.173,.982,.15),'614c34',.716)
    ledger(a,0)
    straw(a,2,'8c6a43',.797)
    return a

def salt(a):
    human(a);cap(a,5)
    legs(a,'61523a','735d45',shoe=True)
    for s in (-1,1):
        joint(a,s,(s*.343,1.173,.108),(s*.22,1.087,.346),(-.76*s,-.264,.35),(-.39*s,.21,-1))
    arms(a,'b78260',1.052)
    for slot,colors in [(1,('976029','563920','dcb570')),(2,('644b38','504134','ae9571'))]:
        robe(a,slot,colors,.057,slot==1,.171,.008 if slot==2 else 0,neck=.014)
        for s in (-1,1):layers(a,s,slot,colors,True,False,.159 if slot==1 else .082,.111 if slot==1 else .097)
        waist(a,slot,'5b3e29' if slot==1 else '593f30','ad8850',.057,slot==1,1.007)
    lining=a.part('内衬 · 棉袱',1)
    lining.loft('Linen',crv([(0,.893,.012,.154,.108),(0,.956,.014,.213,.166),(0,1.02,.014,.226,.173),(0,1.111,.033,.212,.155)],5),'82694c',55)
    # 玉带下垂一面铜符，第二套在同一位置垂一只小盐袋。
    g=a.part('盐号铜符与系绦',1,1)
    p=(-.152,.999,.23)
    g.arc('Cord',[p,(-.163,.961,.239),(-.185,.923,.246),(-.182,.887,.256)],.0044,'74412a')
    g.hoop('Gold',(-.182,.89,.256),.017,Z,.0048,'b88948')
    g.box('Gold',(-.182,.818,.256),(.081,.116,.013),'b28647')
    for j in range(2):
        for side in (-1,1):
            g.tube('Gold',[(-.182+.032*u,.818+.048*v,.264+j*.002)for u,v in [(1,1),(1,-1),(-1,-1),(-1,1),(1,1)]],.00248,'d8b676',6)
        g.arc('Gold',[(-.182+.022*cos(t),.835-.032*j+.021*sin(t),.268) for t in np.linspace(.01,5.41,16)],.0036,'eac279')
    pouch(a,2,(-.148,.97,.227),'a18a67',1.065,title='盐袋 · 扎口')
    return a

def mayor(a):
    human(a);cap(a,6)
    legs(a,'403b36','655645',shoe=True)
    joint(a,1,(.309,1.152,.094),(.271,1.209,.361),(-.42,.176,.932),(-.881,-.51,-.268))
    joint(a,-1,(-.302,1.14,.081),(-.331,.927,.221),(.351,-.886,.319),(.92,.211,-.296))
    arms(a,'ab7958',.995,holds=(1,))
    for slot,colors in [(1,('334153','242e3c','af9360')),(2,('39424b','6b5a49','95805c'))]:
        body,_=robe(a,slot,colors,.013,slot==1,.16 if slot==1 else .252,.008 if slot==2 else 0)
        if slot==1:badge(a,body)
        for s in (-1,1):layers(a,s,slot,colors,slot==1,slot==2,.13,.095)
        waist(a,slot,'4c3528','937347',.013,slot==1,1.019)
    pencil(a)
    g=a.part('腰间玉佩 · 流苏',1)
    for s in (-1,1):
        g.arc('Cord',[(-.113,1.04,.194),(-.127+s*.019,.968,.21),(-.131,.921,.221)],.00233,'904529')
    g.hoop('Gold',(-.131,.916,.22),.011,Z,.0036,'ae7637',18)
    g.box('Gloss',(-.131,.864,.218),(.048,.082,.013),'91a18c')
    g.hoop('Gloss',(-.131,.872,.228),.015,Z,.0028,'b2b99f')
    for k in range(23):
        w=a.r(-.009,.009)
        g.strand('Cord',[(-.13,.828,.22),(-.13+w,.811,.219+w),(-.125+w*1.4,.741,.227),(-.116+w*1.65,a.r(.623,.693),.219+w)],.00168,tint('6d4530',a.r(.67,1.27)),4,3,.504)
    return a

def clerk(a):
    human(a)
    legs(a,'53493e','7d6b53')
    joint(a,1,(.279,1.149,.116),(.179,1.093,.344),(-.805,-.284,.593),(-.641,.119,-.827))
    joint(a,-1,(-.28,1.151,.151),(-.179,1.151,.38),(.606,.118,.81),(.426,.687,-.78))
    a.paperhand=1
    arms(a,'a77355',1.0,holds=(1,),stain='272022')
    for slot,colors in [(1,('52574a','403d35','978369')),(2,('594a40','3d3634','846c52'))]:
        robe(a,slot,colors,-.006,False,.219,.027)
        for side in (-1,1):layers(a,side,slot,colors,False,False,.107,.086)
        if slot==2:
            for s in (-1,1):
                g=a.part('罩衫 · 斜垂',3,2)
                points=[(s*.131,1.152,-.14),(s*.133,1.382,-.093),(s*.132,1.447,.033),(s*.133,1.396,.161),(s*.128,1.173,.208),(s*.17,.963,.178),(s*.218,.711,.138),(s*.222,.611,.159)]
                stripe(g,points,lambda v:.104+.086*v,'38312d',lambda t:unit((s*.43,1.7*bump(t,.28,.11),t-.194)),trim='655448',steps=11,fold=.011)
                settle(a,None,g)
    waist(a,0,'3f332b','806244',-.008,dec='叠带')
    ledger(a,1,book=True);ledger(a,2)
    return a

def make(a):
    return {4:invoice,5:salt,6:mayor,7:clerk,8:boatman}[a.idx](a)

def exposed(a,s,c,slot=1):
    # 小满露肩。三角肌、肱二头肌和肘后骨点分别起伏，末端藏在同色的前臂里。
    g=a.part(('左' if s<0 else '右')+' · 露臂',8 if s<0 else 17,slot)
    shoulder,elbow,wrist,_=a.arms[s]
    b=unit(sub(elbow,shoulder));side=unit(cross(b,Z));front=unit(cross(side,b))
    path=crv([(-.062,.001,.005),(-.047,.038,.042),(-.018,.062,.061),(.023,.071,.072),(.074,.066,.068),(.109,.056,.064),(.147,.054,.064),(.191,.052,.054),(.225,.048,.046),(.248,.047,.043),(.268,.037,.035),(.275,.008,.009)],6)
    def arm(u,v):
        t,w,d=interp(path,v);ang=tau*u
        p=add(shoulder,m(b,t))
        w+=.0035*cos(3*ang+2.87*v)+.0021*sin(4*ang)
        d+=.008*bump(t,.15,.07)*max(.0,sin(ang))-.0038*bump(t,.221,.036)*sin(ang)+.0034*sin(3*ang)
        return add(p,add(m(front,d*sin(ang)),m(side,w*cos(ang))))
    g.grid('Skin',43,len(path)-1,arm,lambda u,v:tint(c,.866+.079*sin(u*tau)+.044*cos(u*5*tau+v*3)+.063*sin(pi*v)))
    bound(g,a,s,0)
def fishing(a,slot,s=1):
    """食指下四个绳扣。末扣的压线交换前后，回绳从相反的一侧穿出。"""
    g=a.part('信绳 · 三顺一反',19,slot)
    p=anchor(a,s)
    v=bar(a,s)
    c='aa8352' if slot==1 else '735739'
    low,high=clasp(a,s,g,.0093,c,.07,'Cord')
    q=add(p,(0,-.089,.039))
    g.arc('Cord',[high,add(high,(.0,-.063,.021)),q],.0058,c,8,6)
    g.arc('Cord',[low,add(low,(.0,-.064,.032)),q,add(q,(-.01,-.053,-.005))],.0056,tint(c,.92),8,6)
    path=[]
    for j in range(4):
        h=j*.068
        turn=-1 if j==3 else 1
        for t in np.linspace(0,1,34):
            b=t*tau
            path.append(add(q,((.026*sin(b)-.02*(1-cos(b)))*turn,-h-.068*t-.034*sin(b),.01*sin(b)*turn+.002*(1-cos(b)))))
    end=path[-1];path.extend([add(end,(-.013,-.034,.006)),add(end,(.009,-.068,.018))])
    g.tube('Cord',path,.0067,tint(c,.91),9)
    for k in range(3):
        pts=[]
        for j,p0 in enumerate(path):
            d=unit(sub(path[min(len(path)-1,j+1)],path[max(0,j-1)]))
            n=unit(cross(d,Z));along=unit(cross(n,d))
            b=tau*k/3+1.1*j
            pts.append(add(p0,add(m(n,.0041*sin(b)),m(along,.0041*cos(b)))))
        g.tube('Cord',pts,.00321,tint(c,.794+k*.182),5)
    for i in range(17):
        p=path[-1];v=a.r(-.016,.016)
        g.strand('Cord',[p,add(p,(v*.41,-.016,.006)),add(p,(v,-a.r(.026,.058),v*.41))],a.r(.00065,.00186),tint(c,a.r(.78,1.29)),4,4)
    bound(g,a,s)

def boatman(a):
    human(a)
    legs(a,'584535','796449','ab7150',bare=True)
    joint(a,1,(.302,1.127,.088),(.299,.994,.306),(-.307,-.811,.456),(-.869,.275,-.204))
    joint(a,-1,(-.269,1.109,.027),(-.306,.89,.139),(.163,-.981,.12),(.976,.171,-.091))
    arms(a,'b37a54',1.023,holds=(1,))
    for s in (-1,1):exposed(a,s,'b37a54')
    blouse(a,'84462f','673b2b','ab774c',1,sleeved=False)
    blouse(a,'655748','514336','8f785a',2,wet=True)
    for j in range(2):
        skirts(a,('74402c','675242')[j],'a36a46' if j==0 else '8c7358',slot=j+1,depth=.244+.07*j)
        fishing(a,j+1)
    sash(a,'544035','7d6049',anchor=1)
    g=a.part('粗布搭扣',3,1)
    for i in range(3):
        y=1.151+.073*i
        for k in range(2):
            g.arc('Cord',[(-.056,y,.169),(-.041,y+.007*k,.185),(.041,y+.007*k,.191),(.054,y,.177)],.00388,'b89467',6,6)
        g.tube('Wood',[(.021,y-.021,.193),(.024,y+.021,.193)],[.0057,.0041],'68452a',9,cap=True)
        g.ball('Wood',(.021,y,.191),(.009,.008,.008),'9e6840')
    settle(a,None,g)
    return a
