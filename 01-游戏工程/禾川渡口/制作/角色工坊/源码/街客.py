"""实机共用的六种河街客人。上身、腰封和裤腿各留一层承重面，坐下时裤裆随大腿转。"""
from 作坊 import *
import 面相,行客
from 下装 import legs
from 短衣 import blouse

def face(a,i):
    g=a.part('河街 · 头颈与眉眼',5)
    阿衡.rnd.seed(4923+31*i)
    阿衡.head(g,False,True)
    面相.fit(a,g)
    # 同一套拓扑，沿下颌、颧骨和眼眶调整脸型。眼睛和眉毛一起变形。
    width,jaw,dip,age,hue=[(.99,.002,.002,.61,.93),(1.071,.007,-.0008,.32,1.04),
        (.965,-.003,.003,.72,1.052),(1.012,.001,.002,.983,.906),
        (.987,-.002,-.002,.133,1.056),(1.026,.002,.001,.452,.993)][i-2]
    def sculpt(x,y,z):
        u=abs(x);s=1 if x>0 else -1
        front=ss(.033,.111,z)
        cheek=bump(u,.051,.023)*bump(y,1.563,.029)*front
        socket=bump(u,.031,.025)*bump(y,1.597,.011)*front
        j=bump(u,.047,.03)*bump(y,1.522,.038)
        lip=bump(u,.024,.008)*bump(y,1.527,.012)*front
        return (x*(1+(width-1)*ss(1.456,1.523,y)*ss(1.661,1.593,y))+s*(jaw*j+.0024*age*cheek),
               y-.0026*age*lip-(y-1.599)*socket*.17*age,
               z+.0021*cheek+dip*bump(u,.008,.011)*bump(y,1.558,.031)*front-.0017*age*socket)
    g.change(sculpt)
    for n in set(g.tri['FaceA']):
        x,y,z=g.verts[n];u=abs(x)
        shadow=ss(.062,.119,z)*(.349*bump(u,.037,.021)*bump(y,1.585,.007)+.269*bump(u,.027,.008)*bump(y,1.537,.019)+.13*bump(u,.047,.031)*bump(y,1.49,.026))
        col=g.col[n]
        g.col[n]=(*tint(col[:3],hue*(1-shadow*age)),col[3]*.774)
    r=a.r
    g=a.part('鬓角与头巾',5)
    old=i==5
    c='49453e' if old else '251e1b' if i!=6 else '201b1b'
    def lock(t,v,k=0):
        x=sin(t);z=cos(t)
        bottom=1.573+.098*max(0,z)**.781-.057*max(0,-z)**.69-.009*cos(2*t)+.0065*cos(8*t+.4*i)
        bottom+=.0026*sin(31*t)-.022*bump(z,.47,.19)
        radius=sqrt(max(0,1-v*v))
        return (x*((.09+.003*(i==3))*radius+.004*sin(pi*v)+k),
            bottom+(1.724-bottom)*(1-(1-v)**1.576)+k*v,
            .033-.032*v+z*(.11*radius+.0048*sin(pi*v)+k))
    g.grid('Hair',38,13,lambda u,v:lock(tau*u,v),lambda u,v:tint(c,.88+.16*cos(u*tau*14+v*2)))
    for j in range(88):
        t=j*tau/88+r(-.023,.023);k=r(.001,.0048)
        p=lock(t,.01,k)
        tip=add(p,(.001*sin(t),-r(.002,.023),-.004))
        g.strand('Hair',[lock(t+.52,.836,k),lock(t+.32,.588,k),lock(t+.115,.244,k),p,tip],r(.0014,.0039),tint(c,r(.65,1.63)),3,1)
    for s in (-1,1):
        for j in range(11):
            end=r(1.528,1.592);u=r(-.003,.005)
            g.strand('Hair',[(s*.065,1.663,.086),(s*(.079+u),1.609,.085),(s*(.08+u),end,.067)],r(.00089,.0035),tint(c,r(.61,1.61)),3,2)
    if i in (2,4,5,7):
        # 胡茬随唇角和下颌收束。短毛用哑光眉色，头发的高光会把须尖打成一条条亮线。
        for s in (-1,1):
            for j in range(24):
                x=r(.004,.02);b=r(-.002,.003)
                g.strand('Brow',[(s*x,1.545,.134),(s*x,1.541,.147+b-x*.32),(s*(x+.012),1.533+r(-.003,.002),.135+b),(s*(x+.016),1.52+r(-.006,.01),.115)],r(.00033,.00137),mix(c,'8c806e',r(.04,.643) if old else r(.025,.246)),3,2)
            if i==7:continue
            for j in range(32):
                x=r(0,.034);length=r(.025,.059) if i==4 else r(.022,.049) if old else r(.004,.026)
                length*=1-.527*x/.034
                g.strand('Brow',[(s*x,1.512,.117),(s*x,1.503,.134-x*.39),(s*.961*x,1.489+r(-.004,.003),.134-x*.429),(s*x*.61,1.49-length,.113-.253*x)],r(.00074,.00209),mix(c,'bdb4a0',r(.12,.697) if old else r(.01,.217)),3,2)
    # 发髻、布帽与笠沿使用原有身份的配色和弧度。
    g=a.part('布帽与斗笠',5)
    行客.rnd.seed(63706+i)
    行客.headdress(g,i,True)
    if i in (3,4,6):
        g.change(lambda x,y,z:(x*1.113,y,.022+(z-.022)*1.096))
    if i in (2,7):
        g.change(lambda x,y,z:(x,y+.006+.0095*ss(.165,.03,abs(x)+abs(z)),z))

def clothes(a,i):
    pants,wrap,belt,coat,edge=[('494640','99866b','59391f','716957','c2b18a'),
        ('474039','8e7b62','4f3523','784e36','bd916a'),('383a36','777464','423128','42504a','bca994'),
        ('493e34','837156','503a26','69523b','b5966d'),('373d40','8d806c','583b2b','415459','9a876e'),
        ('534637','918363','533928','875f3b','b9976e')][i-2]
    legs(a,pants,wrap,shoe=i==4)
    blouse(a,coat,tint(coat,.68),edge)
    # 腰封收在髋骨上方，不让垂尾在坐下时钻进两膝间。布结打在侧前方。
    g=a.part('腰封与系结',0)
    side=-1 if i%2 else 1
    def at(u,v,k=0):
        b=tau*u
        y=.978+.127*v+.009*sin(b*2)+.005*cos(4*b+2*v)
        w=.189+.007*sin(pi*v)+.0036*cos(4*pi*v+.67*sin(3*b))+.0031*cos(9*b+v*2)+k
        return (w*cos(b),y,.014-(w-.036)*sin(b))
    g.grid('Linen',42,14,at,lambda u,v:tint(belt,.77+.117*sin(4*pi*v+.67*sin(3*tau*u))+.147*v),(2.9,.39))
    for v in (.024,.936,.99):
        g.tube('Linen',[at(j/44,v,.0016)for j in range(45)],.002,tint(belt,.8) if v!=.936 else tint(edge,.811),4,True)
    g.ball('Linen',(.144*side,1.041,.126),(.041,.031,.03),tint(belt,1.186),14,8)
    for j in range(3):
        g.arc('Linen',[(.116*side,1.079,.14),((.127+j*.012)*side,1.056,.154-j*.003),((.141+j*.01)*side,1.029,.15-j*.005),(.176*side,1.009,.114)],.0074,tint(belt,1+.163*j),5,3)
    g.weight(0,lambda x,y,z:skinweight(0,1,(y-.992)/.074))
    if i in (2,5):rain(a,i)
    if i in (3,5,7):
        g=a.part('麻包与背带',3)
        p=(.021,1.191,-.181)
        g.ball('Sack',p,(.199,.148,.097),'9b7959' if i==3 else 'aa895d',24,14)
        for j in (-1,1):
            g.arc('Cord',[add(p,(j*.115,-.129,.039)),add(p,(j*.136,-.082,-.059)),add(p,(j*.125,.011,-.079)),add(p,(j*.12,.117,-.054)),add(p,(j*.121,.18,.054))],.0096,'644a34',6,3)
            strap=[(j*.134,1.146,-.229),(j*.14,1.315,-.182),(j*.134,1.4,-.103),(j*.124,1.448,-.029),(j*.123,1.447,.058),(j*.132,1.394,.115),(j*.141,1.295,.143),(j*.161,1.214,.11),(j*.188,1.181,.035),(j*.183,1.183,-.07),(j*.158,1.19,-.153)]
            g.arc('Linen',strap,.014,'866346' if i==3 else '63452a',7,4)
def rain(a,role):
    """从领口裁下三层短草披，前胸留撑篙空间，两肩留出屈臂量。"""
    g=a.part('短蓑 · 棕绳与芦草',3)
    r=a.r
    # 贴合交领最高层和卷袖上缘，余量在身侧摊开。蓑面沿肩到下摆逐渐收短。
    def edge(b,v,d=.0):
        x,z=cos(b),sin(b)
        front=max(z,0)
        t=clamp(v);fold=.0048*cos(13*b+t*.8)*t+.0026*cos(32*b+t*.67)
        w=.067+(.191 if role==2 else .196)*sin(1.41*t)
        length=.067+(.126 if role==2 else .134)*sin(1.48*t)
        h=1.472-.054*t-.118*t**2+.0135*abs(x)**2*sin(pi*t)
        h+=.037*abs(x)**3*t*t+(.023 if role==2 else .019)*front*t
        h+=.009*sin(2*b+.12)*t+.0038*cos(17*b+.39)*t
        w+=fold+d;length+=fold+d+.014*front*sin(t*pi)
        return (x*w,h+.9*d,.021+z*length)
    base='6a4b2d' if role==2 else '715136'
    g.grid('Linen',51,12,lambda u,t:edge(tau*u,t),lambda u,t:tint(base,.61+.183*t+.078*sin(tau*u*24)),(3,.49))
    for layer,count in [(0,71),(1,64),(2,47)]:
        low=.317-.118*layer;high=1-.18*layer
        for k in range(count):
            color=mix('604329','b9955a',r(.021,.938))
            b=tau*(k+r(-.115,.126))/count
            reach=high+r(-.051,.033);drop=r(.004,.037) if not layer else r(.005,.017)
            twist=r(-.021,.025)
            def straw(v,u=.5):
                t=low+(reach-low)*v
                p=edge(b+twist*v+tau*(u-.5)*1.093/count,t,.0035*(layer+1)+.0014*sin(pi*u))
                return add(p,(.014*cos(b)*v**5,-drop*v**5,.009*sin(b)*v**4))
            g.grid('Cord',1,4,lambda u,v:straw(v,u),lambda u,v:tint(color,.731+.244*v),(.19,.9))
            if k%3==0:g.strand('Cord',[straw(v,.74)for v in (0,.27,.68,1)],.0031,tint(color,1.193),3,2,.46)
    for k in (0,.059,.263):
        g.tube('Cord',[edge(tau*j/46,k,.0099)for j in range(47)],.0061,tint('775334',.87+.413*k),6,True)
