"""主角的布衣、缩口的旧袖、肩补丁、护腕与双手。衣片按二十六骨蒙皮。"""
from 坊 import *
rnd=random.Random(11364)
R=rnd.uniform

def smooth(v):
    v=clamp(v);return v*v*(3-2*v)
def skinweight(j,k,amount):
    t=smooth(amount)
    return ((j,k,0,0),(1-t,t,0,0))
def torso_weight(y):
    if y<1.09:return skinweight(1,2,(y-1.014)/.076)
    return skinweight(2,3,(y-1.09)/.112)
def pgrid(g,mat,nx,ny,fn,tone,wt,uv=(1,1)):
    start=len(g.verts)
    g.grid(mat,nx,ny,fn,tone,uv)
    for i in range(start,len(g.verts)):
        x,y,z=g.verts[i];g.weights[i]=wt(x,y,z)
def strip(g,points,width,c,mat='Linen',normal=Z,layers=True):
    pts=crv(points,6);n=len(pts)-1
    def path(t,b):
        j=round(n*b)
        direction=unit(sub(pts[min(n,j+1)],pts[max(0,j-1)]))
        across=unit(cross(normal,direction))
        h=.0045*sin(t*pi)+.00073*sin(18*t+15*b)+.0021*sin(29*b+2*t)
        return add(pts[j],add(m(across,width*(t-.5)),m(normal,h)))
    pgrid(g,mat,9,n,path,lambda t,b:tint(c,.873+.146*sin(t*pi)+.046*sin(18*t+10*b)),lambda x,y,z:torso_weight(y),(.59,2.4))
    if layers:
        for t in (.012,.93):
            pts2=[path(t,j/n) for j in range(n+1)]
            start=len(g.verts)
            g.tube(mat,pts2,.00241,tint(c,.77),4)
            for i in range(start,len(g.verts)):g.weights[i]=torso_weight(g.verts[i][1])
def tunic(g,mule):
    main='324253' if mule else 'a08b73'
    lining='5c5044' if mule else '877259'
    hem='82715c' if mule else 'b09a79'
    # 腰带束紧的位置，衣料挤出朝胸口放射的褶。肩线高于手臂根部。
    profiles=crv([(1.048,.158,.117,.025),(1.088,.156,.121,.024),(1.132,.188,.137,.022),(1.164,.171,.132,.021),(1.232,.197,.142,.02),(1.29,.21,.144,.017),(1.355,.228,.132,.013),(1.396,.222,.107,.006),(1.419,.157,.092,.012),(1.438,.083,.077,.016),(1.422,.067,.061,.017)],5)
    def at(u,v):
        a=tau*u;y,w,d,z=profiles[round(v*(len(profiles)-1))]
        tuck=1-smooth((y-1.129)/.196)
        line=sin(a*13+.93*sin(a*4)+8*y)+.4*sin(29*a+13*y)+.46*cos(7*a-8*y)
        fall=sin(77*y+a*3.7+sin(8*a)*.61+3.83*cos(a))
        fullness=.0048*line*(1-.34*v)+tuck*(.0079*fall+.0041*sin(109*y+9*a))+.0017*sin(14*a-y*47)
        return ((w+fullness)*cos(a),y+.006*sin(a*9+v*3)-.006*abs(sin(a)),z-(d+fullness)*sin(a))
    def tone(u,v):
        a=tau*u
        f=.881+.147*sin(pi*v)+.093*sin(13*a+11.533+v*2.36)+.049*cos(29*a+v*3.6)+.027*sin(77*a+v*21)
        f*=.812+.188*smooth(v*4.6)
        return tint(main,f)
    pgrid(g,'Linen',92,len(profiles)-1,at,tone,lambda x,y,z:torso_weight(y),(2.22,1.32))
    # 里衣、交领、颈后包边和斜襟。里衣上有几粒旧麻扣。
    g.bone=3
    g.loft('Linen',[(0,1.319,.025,.137,.134),(0,1.413,.018,.102,.093),(0,1.424,.014,.081,.075),(0,1.436,.014,.073,.074),(0,1.423,.014,.061,.061)],tint(main,.771),41)
    for orient in (-1,1):
        lift=.011 if orient>0 else 0
        pts=[(.046*orient,1.429,-.049),(.086*orient,1.426,.014),(.089*orient,1.431,.076),(.071*orient,1.38,.132+lift),(.024*orient,1.313,.159+lift),(-.063*orient,1.22,.155+lift),(-.142*orient,1.14,.105+lift)]
        strip(g,pts,.053,tint(lining,1+lift*5))
        strip(g,[(x-.019*orient,y,z+.006)for x,y,z in pts],.014,hem,layers=False)
    for j in range(3):
        x=-.015-j*.034;y=1.264-j*.036;z=.183-j*.006
        g.tube('Linen',[(x-.011,y+.011,z-.009),(x,y,z),(x+.017,y-.008,z-.006)],.00367,lining,5)
        g.ball('Cord',(x,y,z),(.0068,.0067,.006),hem,7,5)
    for i in range(5):
        g.bone=1
        def waist(u,v):
            a=tau*u;w=.184-.0037*i+.0022*sin(a*16)
            return (w*cos(a),1.037+i*.017+.024*v+.008*sin(4*a+i*.67)+.009*sin(a),.023-(.149-.0024*i)*sin(a))
        pgrid(g,'Linen',54,6,waist,lambda u,v:tint('594536' if mule else '615143',.793+.199*sin(v*pi)+.083*sin(u*tau*14)),lambda x,y,z:torso_weight(y),(2.5,.3))
    # 肩袖和布补丁在同一条胳膊上，厚度随卷边变化。
    for side in (-1,1):
        shoulder=(.1919*side,1.3596,.0112)
        elbow=(.3566*side,1.172,.0104)
        axis=unit(sub(elbow,shoulder));up=unit((.1876*side,.1647,0))
        g.bone=17 if side==1 else 8
        def sleeve(a,t,extra=0):
            c=add(shoulder,m(axis,t))
            inflate=.078+.006*cos(t*15)+.013*smooth((t-.137)/.046)-.013*smooth((t-.195)/.022)
            ripple=sin(a*7+t*17)+.637*cos(a*4-t*24)+.37*sin(a*11+t*28)
            l=inflate+.0042*ripple+.0031*sin(t*133+1.13*cos(4*a))+.0043*sin(74*t+1.35*sin(a*3))+extra
            w=clamp(1-smooth((-t+.024)/.109)*.999)
            return add(c,m(add(m(up,cos(a)),m(Z,sin(a))),l*w))
        def roll(t,k):return t+.005*sin(k*4+t*23)+.003*sin(k*6)
        b=g.bone
        def sleeveBone(x,y,z):return skinweight(3,b,(dot(sub((x,y,z),shoulder),axis)+.056)/.111)
        pgrid(g,'Linen',40,36,lambda u,v:sleeve(u*tau,-.084+.302*v),
            lambda u,v:tint(main,.865+.071*sin(u*7*tau+v*5)+.109*smooth(v*3)-.184*smooth((v-.768)*5)),sleeveBone,(1.04,1.22))
        for j,(t0,t1,w) in enumerate([(.171,.218,.004),(.197,.235,.007),(.215,.243,.001)]):
            def turn(u,v):
                a=tau*u
                return sleeve(a,roll(t0+v*(t1-t0),a),w+.0057*sin(v*pi)-.013*v**5)
            g.grid('Linen',47,9,turn,lambda u,v:tint(lining if j==2 else main,.803+.253*sin(pi*v)+.064*sin(7*tau*u)),(1.01,.176))
            g.tube('Linen',[turn(k/48,.849)for k in range(49)],.0024,tint(hem,.89),4,True)
        if mule or side>0:
            color=('72604c' if side<0 else '79604b') if mule else '374e66'
            def patch(u,v,offset=0):
                a=(u-.5)*1.63+.31+.086*v+.008*sin(v*12)
                t=.112+(v-.5)*(.081 if mule else .112)+.009*(u-.5)+.0024*sin(11*u)
                return sleeve(a,t,.0053+.002*sin(pi*u)*sin(v*9)+offset)
            g.grid('Linen',32,24,patch,lambda u,v:tint(color,.792+.174*sin(pi*u)+.113*sin(3.6*v+.5)+.052*cos(14*v+u*2)),(.697,.44))
            for u in (0,1):
                for k in (0,1):
                    g.tube('Linen',[patch(i/24 if k else u,u if k else i/24,.00096) for i in range(25)],.00162,tint(color,.83),4)
                    for j in range(15):
                        v=(j+R(.08,.92))/15
                        a=(u-.033,v);b=(u+.034,v+R(-.024,.031))
                        if k:a=a[::-1];b=b[::-1]
                        g.tube('Linen',[patch(*a,.0007),patch(*lerp2(a,b,.46),.00283),patch(*b,.0009)],.00097,tint(hem,R(.76,1.21)),4)
                        if j%2==0:
                            t=patch(*a,.0021)
                            g.tube('Linen',[t,add(t,(R(-.006,.007),R(-.008,-.002),R(-.004,.004)))],[.0008,.00007],color,3)
        forearm(g,side,mule)
    g.bone=0

def lerp2(a,b,t):return (a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t)

def forearm(g,side,mule):
    g.bone=18 if side>0 else 9
    a=(side*.3566,1.172,.0104);b=(side*.486,1.0495,.193)
    axis=unit(sub(b,a));u,v,_=basis(axis)
    c='765641' if mule else 'b67b58'
    def p(t,r,phi):
        q=lerp(a,b,t)
        return add(q,m(add(m(u,cos(phi)),m(v,sin(phi))),r))
    def width(t):return .0465+.0068*exp(-((t-.236)/.257)**2)-.017*smooth((t-.291)/.672)
    g.ball('Skin',a,(.057,.058,.059),tint(c,.83),17,12)
    g.grid('Skin',27,23,lambda u,v:p(v*1.091,width(v*1.091)*(1+.049*cos(tau*u*3+2*v)),tau*u),lambda u,v:tint(c,.806+.165*smooth(v*3)+.092*cos(tau*3*u+1.47*v)),(1.4,1.47))
    if mule:
        for j in range(7):
            def wrap(u,t):
                phi=tau*u;h=.197+.108*j+.159*t+.034*sin(phi+j*.717)+.023*cos(3*phi+.3*j)
                return p(h,width(h)+.0067+.0041*sin(pi*t)+.00161*sin(5*phi),phi)
            cloth='ac9675' if j else '605044'
            g.grid('Linen',23,4,wrap,lambda u,v:tint(cloth,.676+.324*sin(v*pi)),(.69,.25))
            g.tube('Linen',[wrap(k/23,.957)for k in range(24)],.00184,tint(cloth,.683),4,True)
        g.tube('Cord',[p(.852+.058*sin(tau*u/21),.0436,tau*u/21) for u in range(22)],.0038,'6f3823',5,True)
    else:
        # 在潮湿的皮肤上留细毛、勒痕和一截旧系绳。
        for j in range(66):
            t=R(.14,.952);phi=R(0,tau)
            g.tube('Brow',[p(t,width(t)*1.029,phi),p(t+.026,width(t)*1.056,phi+.044)],[.00027,.00003],tint(c,.68),3)
        for k in range(2):
            def knot(a):
                t=.907+.026*k+.014*cos(3*a+k*1.234)
                return p(t,width(t)+.0032,a)
            g.tube('Cord',[knot(k*tau/22) for k in range(23)],.00241,'702d21',5,True)
    g.bone=19 if side>0 else 10
    along=unit((side*.2835,-.6073,.7422));across=unit((-.6321*side,.4637,.6208));curl=unit((-.721*side,-.645,-.2524))
    def hand(t,w,d):return add(b,add(m(along,t),add(m(across,w),m(curl,d))))
    def ell(cen,rad,color):
        g.ball('Skin',hand(*cen),rad,color,17,11,(along,across,curl))
    # 手掌与腕部相接，指节向掌心逐节弯，指尖保留甲床。
    ell((.002,0,0),(.037,.031,.027),tint(c,.922))
    palm=crv([(-.021,.024,.021,0),(.009,.031,.024,0),(.039,.0365,.023,.002),(.068,.043,.019,.0005),(.088,.041,.017,-.001),(.099,.035,.014,.002),(.1,.019,.008,.002)],4)
    def center(u,v):
        t,w,d,shift=palm[round(v*(len(palm)-1))]
        return hand(t-.008*cos(tau*u)**2,w*cos(tau*u),d*sin(tau*u)+shift)
    g.grid('Skin',33,len(palm)-1,center,lambda u,v:tint(c,.93+.054*sin(tau*u)+.047*v))
    ell((.044,.022,.007),(.04,.022,.019),tint(c,.964))
    length=[.058,.077,.086,.079]
    for i in range(4):
        w=(-.0292,-.0094,.0112,.031)[i]
        rad=[.00887,.01011,.01043,.00957][i]
        top=.088+.007*sin(i*pi*.31)
        bend=(1.84 if mule else 1.116)-.152*i
        def xyz(t):
            h=t*length[i]
            angle=.12+bend*t
            return (top+sin(angle)*length[i]/bend-.002,w*(1+.203*t)+.0018*sin(t*4+i),.0004+(1-cos(angle))*length[i]/bend)
        times=(0,.13,.33,.418,.526,.674,.78,.92,.98,1.024)
        radii=(1.12,1.14,.914,1,.916,.857,.886,.766,.594,.207)
        path=[hand(*xyz(t))for t in times]
        g.tube('Skin',path,[rad*f for f in radii],lambda u,v:tint(c,.954+.046*cos(4*v*pi)),10,cap=True)
        ell(xyz(.067),(.0137,rad*1.141,rad*1.102),tint(c,.94))
        t=.866;l=.117+bend*t
        n=add(m(curl,-cos(l)),m(along,sin(l)))
        d=add(m(curl,sin(l)),m(along,cos(l)))
        g.ball('Skin',add(hand(*xyz(t)),m(n,rad*.746)),(.00661,.00564,.0017),mix(c,'e6c6ad',.335),9,6,(d,across,n))
        for t in (.407,.745):
            q=xyz(t);q=(q[0],q[1],q[2]-rad*.771)
            g.tube('Skin',[hand(q[0],q[1]+k*rad*.654,q[2])for k in (-1,0,1)],.00039,tint(c,.68),3)
    thumb=[(.023,.023,.006),(.048,.037,.011),(.07,.053,.023),(.089,.056,.036),(.107,.047,.043),(.114,.039,.042)]
    g.tube('Skin',crv([hand(*p) for p in thumb],2),[.017,.017,.017,.015,.014,.013,.013,.012,.011,.0085,.003],c,11,cap=True)
    ell((.104,.056,.042),(.0075,.002,.0054),mix(c,'debeac',.357))
