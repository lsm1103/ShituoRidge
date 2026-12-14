"""山下与席前。围裙、背菜篓、皮肩、秤盘、酒壶分件绑定。"""
from 席具 import *
from 兽面 import little
from 下装 import legs,skirts,sash
from 短衣 import blouse
from 县衙 import pouch

def tail(a,k):
    fur=k!=17
    path={9:[(0,.914,-.117),(.064,.858,-.221),(.161,.731,-.311),(.238,.542,-.346),(.266,.336,-.315),(.296,.251,-.248),(.364,.247,-.202)],
        10:[(.0,.86,-.129),(.04,.832,-.19),(.064,.767,-.242),(.052,.714,-.272)],
        17:[(0,.874,-.121),(.069,.799,-.214),(.11,.617,-.281),(.178,.425,-.318),(.201,.283,-.312),(.245,.193,-.272),(.333,.159,-.207),(.441,.183,-.16)]}[k]
    joints=[0]
    for j in range(len(path)-1):joints.append(a.joint('尾 · '+str(j+1),joints[-1],path[j],path[j+1]))
    g=a.part('尾 · 尾梢与绒毛' if fur else '尾 · 环纹',0)
    q=crv(path,7)
    colors={9:('74502c','ce9253'),10:('3b3231','726a5b'),17:('755648','ae7462')}[k]
    def form(t,b,extra=0):
        p=interp(q,t);d=unit(sub(interp(q,t+.021),interp(q,t-.021)))
        j=unit(cross(d,Z));n=unit(cross(j,d))
        rad=(.028+.031*sin(t*pi)**.764-.026*ss(.85,1,t)) if fur else .023-.021*t+.001*sin(74*pi*t)
        return add(p,add(m(j,(extra+rad)*cos(b)),m(n,(extra+rad)*sin(b))))
    g.grid('Fur' if fur else 'Neck',38,len(q)*3,lambda u,v:form(v,u*tau),lambda u,v:mix(*colors,clamp(.3+.33*sin(v*pi)+.17*cos(14*u+v*22)+.097*sin(74*pi*v))))
    if fur:
        for j in range(762):
            t=a.r(.03,.983);b=a.r(0,tau)
            g.strand('Fur',[form(t,b,-.002),form(min(.995,t+.03),b+.072,.009),add(form(min(1,t+.091),b+.118,.016),(.024*t*t,-.023,.005))],a.r(.00071,.0034),tint(mix(*colors,a.r(.04,.896)),a.r(.81,1.473)),3,3)
    # 每段尾骨以相邻两圈之间的投影为权重，摆尾不扯腰。
    p=np.array(path);v=np.array(g.verts)
    m0=v[:,None]-p[None,:-1];d=p[1:]-p[:-1];u=np.clip((m0*d[None]).sum(2)/(d*d).sum(1),0,1)
    ix=np.argmin(((m0-u[:,:,None]*d[None])**2).sum(2),axis=1)
    g.weights=[skinweight(joints[l],joints[l+1],u[i,l])for i,l in enumerate(ix)]

def apron(a,slot,c='b19776',dark='75533e',length=.759):
    g=a.part('围裙 · 皂渍与系绳',3,slot)
    def f(u,v):
        t=(u-.5)*2
        y=1.281-v*length
        sag=.009*cos(17*u)+.007*cos(41*u+2*v)+.0024*sin(67*u-3*v)
        w=.116+.101*ss(.09,.44,v)+.018*v
        return (t*w,y+sag*v*v,.211+.016*ss(.008,.28,v)-.092*t*t*(.38+.74*v)+.009*cos(t*16+v*3)+.0068*sin(7*t+v*8))
    g.grid('Linen',71,58,f,lambda u,v:tint(c,.883+.094*cos(32*u+3*v)+.087*sin(13*u+v*7)-.22*v**3-.21*bump(u,.473,.091)*bump(v,.17,.113)),(1.452,2.59))
    for h in (0,1):
        for s in (0,1):
            g.tube('Linen',[f(t if h else s,s if h else t)for t in np.linspace(0,1,67)],.00288,dark,5)
    for s in (-1,1):
        g.arc('Cord',[(s*.096,1.265,.212),(s*.107,1.348,.164),(s*.121,1.425,.068),(s*.138,1.42,-.048),(s*.148,1.378,-.099)],.00866,dark,8,6)
    g.grid('Linen',42,16,lambda u,v:add(f(.309+.395*u,.492+.221*v),(.0,.004,.014+.008*sin(pi*u))),tint(c,.852))
    g.tube('Linen',[add(f(.309+.395*t,.501),(0,.003,.017+.009*sin(t*pi))) for t in np.linspace(0,1,34)],.0026,tint(c,1.228),6)
    for j in range(4):g.tube('Cord',[add(f(t,.316+.007*j+.012*sin(7*t+j)),(.0,.0,.007))for t in np.linspace(0,1,43)],.0047,dark,6)
    settle(a,None,g)
def basket(g,p,r=.172,h=.27,c='935f31',filled=True):
    x,y,z=p
    def f(u,v,k=0):
        t=tau*u;w=(r*(.744+.256*v)+k)
        return (x+w*sin(t),y+h*v+.0031*sin(t*3),z+w*.794*cos(t))
    g.grid('Straw',48,8,lambda u,v:f(u,v,-.004),tint(c,.484))
    for j in range(23):
        g.tube('Straw',[f(j/23,t)for t in np.linspace(0,1,15)],.00572,tint(c,.811+.134*cos(7*j)),6)
    for j in range(19):
        v=j/19
        g.grid('Straw',102,3,lambda u,t:f(u,v+(.036+.011*sin(t*pi))*t,.007*sin(tau*u*11+pi*j)+.002),lambda u,t:tint(c,.749+.122*cos(u*tau*11+j)+.157*sin(pi*t)))
    for v in (0,.135,.86,1):ring(g,f,v,.0072,tint(c,1+.155*v),'Straw',78)
    g.ball('Straw',(x,y+.003,z),(.734*r,.008,.581*r),tint(c,.78),28,7)
    if filled:
        for i in range(9):
            b=tau*i/9
            rad=r*.681
            root=(x+rad*sin(b)*.766,y+h-.023,z+.563*rad*cos(b))
            g.ball('Skin',root,(.039,.063,.04),'c8b988',16,9)
            for j in range(5):
                angle=b+.921*j
                tip=(r*.673*sin(angle),.091+.052*cos(j*1.45),r*.72*cos(angle))
                leaf=[root,add(root,(tip[0]*.274,tip[1]*.692,tip[2]*.327)),add(root,tip)]
                rib(g,'Linen',leaf,[.003,.027,.002],[.002,.007,.002],mix('3b4720','869142',.38+.27*cos(j+i)),(cos(angle),0,-sin(angle)),8,4)
                g.strand('Cord',leaf,.00173,'9fa15c',4,4)
    return f

def kitchen(a):
    little(a);tail(a,9)
    legs(a,'5e4735','826a50')
    p=serve(a,'996540',.949)
    for slot,col in [(1,'896136'),(2,'614535')]:
        blouse(a,col,'62432c','bfa071',slot)
        skirts(a,col,'97744c',slot,.291);sash(a,'634232','966a42',slot)
    apron(a,2)
    g=a.part('破碗 · 釉下裂',3,1)
    bowl(g,add(p,(0,-.00262 if a.high else -.00712,0)),.138,.114,'c8b493','614832',chip=True,foot=.686)
    g=a.part('托盘 · 碟与菜',3,2)
    p=add(p,(0,.00047 if a.high else -.00378,.029))
    plate(g,p,.177)
    for k in (-1,0,1):
        loc=add(p,(k*.107,.013,.048 if k else -.058))
        bowl(g,loc,.067,.051,'d1b894','856345',chip=True)
        for i in range(4):
            b=tau*i/4
            g.ball('Skin',add(loc,(.026*cos(b),.056,.024*sin(b))),(.023,.018,.023),'8a4a23' if k<0 else '817a3b' if k else 'caac71',14,9)
    g=a.part('背上的菜篓',3,1)
    basket(g,(0,.98,-.283),.185,.371)
    for s in (-1,1):
        stripe(g,[(s*.134,1.085,-.257),(s*.182,1.273,-.156),(s*.166,1.385,-.087),(s*.153,1.423,.027),(s*.133,1.38,.135),(s*.163,1.2,.147),(s*.21,1.1,.01),(s*.17,1.078,-.237)],.051,'503321',lambda t:unit((s*.43,sin(pi*ss(.21,.491,t)),-cos(pi*ss(.21,.491,t)))),trim='98764a')
    return a

def porter(a):
    little(a);tail(a,10)
    legs(a,'453a35','6c5644','816442')
    for slot,col in [(1,'3a3940'),(2,'484648')]:
        blouse(a,col,'503f32','997a4d',slot,wide=.021)
        skirts(a,col,'816344',slot,.339)
    waist(a,0,'743d26','a57650',.01,False,1.041,'绞皮')
    pouch(a,0,(-.164,1.031,.183),'8d7151',.829)
    for garment in a.parts:
        if '斜裁裤' in garment.name:
            garment.change(lambda x,y,z:(x*(1+.169*ss(.924,.339,y)),y,z))
        if '布履' in garment.name or '麻履' in garment.name:
            garment.change(lambda x,y,z:(x*1.169,y,z))
    for s in (-1,1):
        joint(a,s,(s*.336,1.143,.055),(s*.378,.94,.145),(-s*.223,-.961,.282),(-s*.914,.21,-.277))
    arms(a,'594130',1.079,wrap=(1,-1))
    g=a.part('驮队 · 硬皮担肩',3,1)
    for s in (-1,1):
        for j in range(4):
            def shoulder(u,v,k=0,j=j):
                t=(u-.5)*3.39
                x0=.123+j*.045+v*.069
                ang=j*.314+.431*v
                return (s*(x0+.026*cos(t)),1.336+(.143-.013*j-.031*v+k)*cos(t)*cos(ang)+.008*sin(24*u),.009+(.138+.006*j+k)*sin(t))
            g.grid('Leather',54,14,shoulder,lambda u,v:tint('533725',1.078-.295*v+.143*cos(7*tau*u)))
            for v in (.093,.88,.99):g.tube('Leather',[shoulder(u,v,.002)for u in np.linspace(0,1,57)],.0046,'8a633d' if v<.9 else '31251f',6)
            for u in np.linspace(.04,.972,11):
                p=shoulder(u,.844,.004)
                g.ball('Copper',p,(.0062,.0054,.0063),'a17d46',10,7)
        for tuft in range(71):
            q=shoulder(a.r(.08,.92),a.r(.091,.896))
            g.strand('Mane',[q,add(q,(s*.017,-.021,.003)),add(q,(s*a.r(.017,.044),a.r(-.131,-.061),-.012))],a.r(.0011,.0042),tint('705234',a.r(.69,1.53)),4,3)
    g=a.part('小秤 · 杆盘与秤砣',1)
    g.arc('Cord',[(.044,1.064,.203),(.017,.927,.24),(-.088,1.012,.197)],.0041,'583f2b',7,5)
    g.tube('Wood',[(-.124,.938,.231),(.204,.913,.219)],.0073,'805634',11,cap=True)
    for j in range(12):
        g.hoop('Gold',(-.117+j*.027,.937-.002*j,.231-.001*j),.0071,X,.00147,'b79854',13)
    for j in range(3):
        b=tau*j/3
        g.tube('Cord',[(-.094,.939,.232),(-.095+.076*sin(b),.744,.246+.069*cos(b))],.00231,'754e2f',5)
    bowl(g,(-.095,.711,.246),.081,.036,'90663c','ca9d5a','Copper')
    g.hoop('Copper',(.18,.886,.224),.028,Z,.0046,'af8246')
    g.loft('Copper',[(.18,y,.221,r,r)for y,r in [(.763,.001),(.764,.036),(.778,.039),(.834,.026),(.858,.014),(.859,.004)]],'635141',26)
    return a
def steward(a):
    little(a);legs(a,'352d31','675040',shoe=True)
    joint(a,1,(.281,1.138,.083),(.33,1.028,.319),(-.14,-.83,.534),(-.91,.09,-.41))
    joint(a,-1,(-.298,1.141,.086),(-.198,1.183,.341),(.591,.207,.812),(.977,-.621,-.116))
    arms(a,'7e5749',.943,holds=(1,))
    for slot,col in [(1,('49303a','2d2530','966147')),(2,('56354a','4a3031','c99e55'))]:
        robe(a,slot,col,-.009,slot==2,.21 if slot==1 else .178,.033 if slot==1 else 0,neck=.018)
        for s in (-1,1):layers(a,s,slot,col,slot==2,False,.022 if slot==1 else .147,.073 if slot==1 else .094)
        waist(a,slot,'50322b','a57847',-.008,slot==2)
        teapot(a,1,slot,'473427' if slot==1 else '3c3430',slot==2)
    talisman(a,0,(-.081,1.05,.204))
    return a
def make(a):
    return {9:kitchen,10:porter,11:steward}[a.idx](a)
