"""高模用发束、鬓须和幞头。每一个人的发束都有独立随机种子，换装时不改变发丝。"""
from 作坊 import *

def cap(a,slot=0):
    # 秦录用低平软幞头。前额围边比后脑低，帽顶偏后堆出多层褶子。
    g=a.part('黛麻幞头 · 后结双绦',5,slot)
    c='211e24'
    rng=random.Random(22844).uniform
    def cloth(u,v,d=0):
        b=tau*u
        s=sin(b);f=cos(b);t=modangle(b)
        top=ss(.66,1,v)
        edge=1.608+.036*f-.0083*s-.0048*sin(2*b)+.0018*sin(9*b+v*.78)
        y=edge+(1.744+.009*s-.006*cos(2*b)-.0073*sin(3*b)-edge)*(1-(1-v)**1.65)
        y+=.0037*sin(5*b+2.6*v)*sin(v*pi)+.0026*cos(9*b+4*v)*sin(v*pi)
        fold=.0026*sin(10*b+3*v)*sin(2.1*v)+.0033*cos(7*b-1.5*v)+.0016*sin(14*b+6*v)
        fold+=.011*bump(v,.347+.156*s,.079)*bump(f,-.34,.85)-.012*bump(v,.416+.173*s,.057)*bump(f,-.63,.93)
        fold-=.008*bump(v,.56-.2*s,.079)*bump(f,.39,.76)
        fold+=.0095*sin(b*4+.4*v)*sin(v*pi)*ss(.366,.73,v)
        fold+=.001*sin(v*33+2*sin(4*b))*sin(v*pi)+.0016*cos(v*13+b*13)*v
        amount=(1+.021*v+.058*sin(v*pi)-.313*v**2.2)*(1-.992*top**1.86)
        wide=.091*s*(1+.124*f**2)
        deep=.126*f*(1+.116*s*s)
        x=(wide+(fold+d)*s)*amount-.009*v
        z=.032+(deep+(fold+d)*f)*amount-.061*v-.006*sin(v*pi)
        y=lerp((y,0,0),(1.742+.004*sin(t*7)*amount,0,0),top**2)[0]
        return (x,y,z)
    def band(u,v,d=0):
        b=u*tau;f=cos(b)
        h=.036+.007*max(0,f)+.004*sin(3*b)
        p=cloth(u,0)
        y=p[1]+h*v-.0033+.0017*sin(3*b+v*2)+.0022*cos(5*b+v)
        depth=.113*f+.009*f+.008*f*sin(b)**2
        k=.0037*sin(4*b)-.0018*sin(15*b+v*1.8)+.0013*cos(7*b-v*4.7)+.0011*sin(v*17+b*4)
        k+=.0019*sin(10*b+v)*sin(pi*v)+.007*bump(v,.9,.14)+.0047*bump(v,.05,.14)
        k+=.0038*bump(v,.385-.169*cos(2*b),.128)*sin(b*2)
        return ((.093+.017*f*f+k+d)*sin(b),y,.026+depth+f*(k+d)-.0016*v)
    shade=lambda u,v:tint(c,.75+.124*sin(u*tau*6+4*v)+.093*cos(v*23+u*tau*13)+.045*cos(v*9+17*tau*u))
    g.grid('Linen',108,43,cloth,shade,(1.8,.86))
    g.grid('Linen',157,29,band,lambda u,v:tint(shade(u,v),1.31),(1.71,.181))
    for v in (.011,.918,.987):
        g.tube('Linen',[band(j/151,v,.00052) for j in range(152)],.00122,tint(c,1.49),6,True)
    for k in range(3):
        v=.146+.278*k
        ruche(g,lambda u:band(u,v+.044*sin(u*7*tau+k),.0008),84,.00028,'54483f')
    for k in range(78):
        u=rng(.0,1.);v=rng(.012,.97);q=band(u,v,.00115)
        g.ball('Linen',q,(rng(.00022,.00116),rng(.00032,.00088),.00065),mix('453e35','92764e',rng(.01,.76)),5,3)
    # 后领两侧从结扣出发，一长一短。布边轻翻，露出两截有磨损的纬线。
    knot=(.001,1.619,-.123)
    g.ball('Linen',knot,(.024,.017,.016),'262323',18,14)
    for s in (-1,1):
        route=[knot,(s*.016,1.591,-.123),(s*.028,1.539,-.115),(s*.051,1.466,-.129),(s*.075,1.389,-.184),(s*.088,1.323-.023*s,-.201)]
        p=stripe(g,route,.027,tint(c,.91),lambda v:unit((s*.36*sin(v*9),.038,-.64)),trim=tint(c,1.19))
        for r in range(15):
            x=p(rng(.036,.971),1)
            g.strand('Linen',[x,add(x,(.0003,-.004,.002)),add(x,(.001,-rng(.004,.012),.003))],.00037,'332e2c',3,2)

def follicles(a):
    i=a.idx;face=a.facial_depth
    g=a.part('细眉 · 眼尾',5)
    r=random.Random(66137+i*43).uniform
    ash=i in (5,7)
    main='4b3d31' if ash else '211710'
    light='b3a091' if ash else '705941'
    for s in (-1,1):
        for j in range(141 if i in (4,5,7) else 85):
            u=r(.002,.991)
            def at(v,h,up=0):
                x=s*(.009+.052*v)
                y=1.614+.0045*sin(pi*(v-.04))-.0018*v+.0015*(1-v)
                if i in (3,4,7):y+=.0031*max(0,1-v)**1.61-.002*v
                if i in (8,1):y+=.0023*v
                y+=h*bump(v,.38,.61)+up
                return (x,y,face(x,y))
            dy=r(-.004,.0037)
            length=r(.041,.153)
            slope=(1-u)*.00493-.0015
            p0=at(u,dy)
            p1=at(u+length*.31,dy,slope*.68)
            p2=at(u+length*.68,dy,slope)
            p3=at(u+length,dy,slope+r(-.0016,.00077))
            if min(p[2]for p in (p0,p1,p2,p3))<.09:continue
            g.strand('Brow',[add(p0,(0,0,-.0014)),add(p1,(0,0,.00069)),add(p2,(0,0,.00124)),add(p3,(0,0,.0004))],r(.000096,.000296),mix(main,light,r(0,1)**2.23),3,2)

def moustache(a):
    i=a.idx;f=a.facial_depth
    g=a.part('顺毛 · 下颏与髭须',5)
    r=random.Random(68371+i*11).uniform
    ash=i in (5,7)
    main='4d4036' if ash else '201915'
    light='c9beb3' if ash else '756654'
    def hue(k=0):
        x=r(.007,.971)**(2.1 if i in [4,6] else .7 if i==5 else 1.23)
        if k and r(0,1)<.079:x=r(.8,1)
        return mix(main,light,x)
    length={4:.051,5:.144,6:.095,7:.054}[i]
    # 下颏的短须沿前唇下方逐渐汇成数个发绺。不从下颌底部悬空伸出。
    for j in range(697 if i in (5,6) else 533):
        u=r(-1,1);s=abs(u)
        x=.028*u
        y=1.505-.014*s**1.5+r(-.009,.007)
        if i==5:y+=.004
        if i in (4,6,7):y-=.003
        z=f(x,y)
        if z<.101:continue
        w=length*r(.22,1.39)*(1-.947*s**1.73)
        push=({4:.017,5:.086,6:.062,7:.024}[i])*ss(.003,.078,w)
        a0=r(0,tau)
        stray=r(.006,.018)*(1-s*.34)
        path=[]
        for l in range(6):
            t=l/5
            wave=.112*sin(7.1*u)+.061*sin(u*17+t*5)
            px=x*(1-(.57 if i!=5 else .32)*t)+t*(wave*.032+stray*cos(a0))+sin(t*5+a0)*.0018
            py=y-w*t-.004*ss(0,.2,t)
            pz=z+.002+.008*sin(pi*t)+push*t+.79*stray*sin(a0)*t
            if l==0:pz=z-.0026
            if l==1:pz=max(z+.0026,pz)
            path.append((px,py,pz))
        g.strand('Hair',path,r(.00013,.00057),hue(1),3,2)
    for s in (-1,1):
        for j in range(221):
            x=s*r(.001,.025)
            v=abs(x)/.025
            y=1.541-.006*v**1.4+r(-.0041,.0029)
            if i==5:y+=.0019
            z=f(x,y)
            if z<.108:continue
            l=({4:.013,5:.023,6:.022,7:.043}[i])*(.19+.92*v)*r(.511,1.166)
            slope=.006+.007*v
            if i==7:slope*=.674
            if i==5:slope*=.245
            nxt=z+r(.003,.007)
            p3=(x+s*l,y-slope+r(-.003,.0011),z-.004*v+r(-.0012,.0024))
            g.strand('Hair',[(x,y,z-.0017),(x+s*l*.197,y-slope*.259,nxt-.00181),(x+s*l*.577,y-slope*.49,nxt),p3],r(.00015,.00054),hue(0),3,3)
        # 短须守住下唇与颏沟两侧，颊侧为浅青胡碴。
        for j in range(272):
            x=s*r(.0,.054)
            y=r(1.481,1.520)-.006*bump(abs(x),.017,.015)
            if abs(x)<.022 and y>1.511:continue
            z=f(x,y)
            if z<.083:continue
            l=r(.0016,.0078)*(1.5 if i in (5,7) else 1)
            g.strand('Hair',[(x,y,z-.00072),(x+s*.0004,y-l*.32,z+.00087),(x+r(-.00041,.00124),y-l,z+r(.00021,.00264))],r(.000103,.00039),hue(),3,1)

def growth(a):
    from 发绺 import scalp
    scalp(a)
    follicles(a)
    if a.idx in (4,5,6,7):moustache(a)
