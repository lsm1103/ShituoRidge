"""长衫、交领长袍与束腰。外层轮廓、内衬、绣线和饰物可分别调整。"""
from 作坊 import *
from 摆姿 import *
def edged(g,path,col,width=.002,mat='Fleck',steps=2):
    g.tube(mat,crv(path,steps) if steps>1 else path,width,col,5,False)
def ring(g,fun,v,r,c,mat='Linen',n=86):
    g.tube(mat,[fun(t/n,v)for t in range(n+1)],r,c,6,True)
def shell(a,slot,c,trim,lining,profiles,name='外裳',rich=True,loose=0,fray=0,fold=.008,bone=0,emb=True,wrinkle=0):
    # 截面依次为高度、半宽、半深、前后偏移。轮廓插值平滑，上口收在腰封内。
    mat='Silk' if rich else 'Linen'
    r=a.r
    g=a.part(name,bone,slot)
    q=crv(profiles,5)
    def f(u,v,h=0):
        b=(u-.25)*tau
        y,w,d,z=interp(q,v)
        line=b*21+.9*sin(7*b+v*2)+3*v+.4*sin(11*b+v)
        creases=(sin(line)*.74+sin(line*2.0)*.26+.347*sin(9*b-3*v)+.225*cos(38*b+v*4)+.133*cos(57*b+5*v))
        rf=fold*(.54+.65*(1-v))*creases+loose*cos(7*b+v*2)*(1-v)**2
        rf+=wrinkle*(sin(36*y+2*sin(b*3))+.45*sin(54*y+b*7+1.2*cos(b*5)))
        hem=fray*(.39*sin(8*b)+.25*cos(13*b)+.23*cos(21*b+4)+.15*sin(b*37)+.166*sin(b*72)+.135*sin(123*b))*(1-v)**4
        return ((w+rf+h)*cos(b),y+hem+.009*sin(4*b+v*1.62)+.0066*cos(7*b-v*2.3),z-(d+rf+h)*sin(b))
    def shade(u,v):
        h=.844+.091*sin(21*tau*u+v*3)+.05*cos(9*tau*u-3*v)+.044*sin(37*tau*u+v)+.051*sin(14*tau*u+11*v)+.049*sin(v*29+sin(tau*u*9))
        return tint(c,h*(.633+.367*ss(.0,.19,v) if fray else 1))
    g.grid(mat,144 if not fray else 216,55,f,shade,(3.36,max(.66,(q[-1][0]-q[0][0])*2.243)))
    if emb:
        def fold_over(u,v):
            return f(u,.006+.092*v,.0023+.0021*sin(v*pi))
        g.grid(mat,157,9,fold_over,lambda u,v:tint(lining,.89+.11*sin(pi*v)),(4.31,.33))
        for t in (.07,.174,.86,.983):ring(g,fold_over,t,.00182 if t!=.86 else .003,trim if t>.16 else tint(lining,.72),'Fleck' if rich else 'Linen',167)
        if rich:
            for j in range(61):
                k=j/61
                g.tube('Fleck',[fold_over(k+t/61,.497+.214*sin(t*tau*1.5)) for t in np.linspace(0,1,11)],.00117,tint(trim,.83+.136*sin(j)),4)
    else:ring(g,f,.007,.0023,tint(c,1.21),'Linen',164)
    if fray:
        for j in range(218):
            u=r(0,1);p=f(u,.005,.001)
            g.strand('Linen',[p,add(p,(r(-.004,.004),r(-.018,.0),.003)),add(p,(r(-.01,.01),r(-.82,-.11)*fray,.001))],r(.00027,.00104),mix(c,lining,r(.11,.913)),3,2)
        for j in range(32 if a.idx==2 else 13):
            u=r(0,1);w=r(.004,.018);l=r(.034,.121) if a.idx==2 else r(.007,.031)
            def tail(v,t):
                p=f(u+(v-.5)*w*(1-.44*t),.05*(1-t),.003)
                return add(p,(.011*t*sin(j+t*5),-t*l,.013*sin(j+2*t)*t))
            g.grid('Linen',5,8,tail,tint(c,r(.682,1.14)))
    if bone==0:
        g.weight(0,lambda x,y,z:skinweight(0,1,(y-.981)/.078))
    elif bone==3:settle(a,None,g)
    return f
def robe(a,slot,colors,stout=0,rich=True,length=.176,fray=0,back=.0,open=0,neck=.0):
    main,inside,edge=colors
    waist=.171+stout
    depth=.132+stout*.86
    under=shell(a,slot,inside,edge,main,[(length-.058,.273+stout,.203+stout,-.02),(.38,.251+stout,.18+stout,-.012),(.83,.196+stout,depth+.02,.0),(1.032,waist-.012,depth-.009,.0)],'下裳 · 里襟',False,.003,fray*.72,.011,emb=False)
    outer=shell(a,slot,main,edge,inside,[(length,.286+stout,.215+stout,-.021),(.357,.274+stout,.198+stout,-.012),(.712,.246+stout,.181+stout,0),(.934,waist+.041,depth+.029,.006),(1.046,waist,depth,.014)],'袍摆 · 沿边',rich,.0041,fray,.014,emb=True)
    body=shell(a,slot,main,edge,inside,[(.997,waist-.007,depth,.017),(1.079,waist+.018,depth+.026,.029),(1.17,.197+stout,depth+.022,.025),(1.27,.209+stout*.74,.152+stout*.67,.016-back*.31),(1.34,.232+stout*.62,.147+stout*.51,.014-back*.51),(1.389,.221+stout*.49,.13+stout*.51,.014-back*.37),(1.423,.157+stout*.45,.116+stout*.64,.015),(1.445+neck,.066+open,.073+open,.023)],'袍身 · 交领',rich,0,0,.006,3,False,.0043)
    g=a.part('折领 · 双缘',3,slot)
    for s in (-1,1):
        path=[(.262,.87),(.219,.91),(.161,.969),(.105,.937),(.068,.823),(.043,.685),(.001,.554),(-.042,.392),(-.096,.199),(-.147,.062)]
        def front(u,v):
            ang,k=interp(path,v)
            ang+=(u-.5)*(.053+.016*sin(v*pi))
            return body(s*ang,k+(u-.5)*.063,.0063+.0031*sin(u*pi)+(.013 if s==1 else 0)*ss(.34,.62,v))
        g.grid('Silk' if rich else 'Linen',11,57,front,lambda u,v:tint(inside,.82+.2*sin(u*pi)+.065*sin(21*u+v*10)),(.357,2.41))
        for k in (.01,.071,.823,.967):
            g.tube('Fleck' if rich else 'Linen',[front(k,v) for v in np.linspace(0,1,71)],.00207 if k!=.967 else .00325,edge if k!=.01 else tint(inside,.61),5)
        if rich:
            ruche(g,lambda t:front(.742,t),58,.00118,tint(edge,.81),'Fleck')
    settle(a,body,g)
    seam=[outer(-.133-.015*v,v,.002) for v in np.linspace(.01,.965,65)]
    g=a.part('长襟 · 覆线',0,slot)
    for i in range(2):g.tube('Fleck' if rich else 'Linen',[add(q,(-.009*i,.0,.005))for q in seam],.00196 if i else .0035,edge if i else inside,5)
    return body,outer

def waist(a,slot,c,edge,stout=0,rich=False,height=1.025,dec='玉'):
    g=a.part('束腰 · '+dec,1,slot)
    w=.211+stout;d=.174+stout*.92
    def f(u,v,h=0):
        b=(u-.25)*tau
        shift=.0025*sin(11*b+2*v)+.0045*cos(9*v+2*b)+.0023*sin(17*v+4*b)
        return (cos(b)*(w+shift+h),height-.05+.099*v+.013*sin(b*2+1.12)+.009*cos(b*3)+.004*sin(5*b+v),.017-sin(b)*(d+shift+h))
    g.grid('Leather' if rich else 'Linen',93,19,f,lambda u,v:tint(c,.85+.143*sin(9*v+2*tau*u)+.06*cos(43*tau*u)),(3.11,.59))
    for q in (.064,.93):ring(g,f,q,.0031,edge,'Fleck' if rich else 'Linen')
    if rich:
        for k in range(20):
            b=k*tau/20
            p=f(k/20,.513,.008);n=(sin(b),0,cos(b));ax=(cos(b),0,-sin(b))
            g.box('Gold',p,(.054,.062,.012),'a27a48',axes=(ax,Y,n))
            g.ball('Gloss',add(p,m(n,.004)),(.023,.026,.009),'6f8468' if dec=='玉' else '4e3321',18,10,(ax,Y,n))
            if k%2==0:g.ball('Gold',add(p,m(n,.012)),(.005,.006,.003),edge,9,6,(ax,Y,n))
    else:
        knot=f(.089,.437,.015)
        g.ball('Linen',knot,(.046,.041,.023),tint(c,1.22),13,9)
        for j in range(7):
            p=f(.082+.004*j,.181,.031)
            g.arc('Linen',[add(p,(-.029,.003,.013)),add(p,(.0,.029,.022)),add(p,(.026,.051,.001))],.0055,tint(c,1.33 if j%3 else .99))
        for j in range(2):
            strip0=[f(.1,.487,.021),f(.087,.058,.031),(.136+.547*stout+j*.042,.919,.203+stout),(.162+.628*stout+j*.042,.826,.166+stout),(.191+.421*stout-.08*j,.602+j*.153,.148+.893*stout+.041*j)]
            stripe(g,strip0,.063-j*.012,tint(c,1+.17*j),trim=edge)
    return f

def layers(a,s,slot,colors,rich,short,volume=.072,w=.086):
    if not short and a.idx>=4:drape(a,s,slot,colors,volume,w,rich)
    else:hanging(a,s,slot,colors,volume,w,short,rich)
