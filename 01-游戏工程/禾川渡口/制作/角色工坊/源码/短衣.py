"""立领与斜襟都从衣身上取点，饱满度随腰部束紧变化。"""
from 作坊 import *
from 行装 import pgrid,lerp2
def blouse(a,main='3a4857',lining='706355',hem='99856a',slot=0,patch=None,wet=False,trim=False,wide=0,sleeved=True):
    g=a.part('交领短衣 · 斜襟与缝线',3,slot)
    r=a.r
    mat='Wet' if wet else 'Silk' if trim else 'Linen'
    profiles=crv([(1.015,.153,.115,.023),(1.073,.158,.128,.026),(1.116,.183,.139,.023),(1.148,.178,.135,.022),(1.189,.19,.137,.018),(1.268,.203,.141,.015),(1.34,.218,.13,.014),(1.39,.212,.114,.011),(1.413,.166,.099,.012),(1.433,.111,.087,.016),(1.443,.073,.071,.018),(1.43,.059,.058,.019)],5)
    weathered=a.high and a.idx in (0,1,3,8,15,16,17)
    def at(b,v,d=0):
        y,w,depth,z=interp(profiles,v)
        line=sin(b*13+.81*sin(b*4)+8*y)+.37*sin(29*b+13*y)+.47*cos(7*b-8*y)
        fold=(.0041*line+.0035*sin(y*77+3*b+.71*cos(8*b)+4*cos(b))+.0031*sin(y*113+2*sin(3*b)))*(.27+ss(.95,.35,v))
        sag=.006*sin(3*b+1.3*v)+.004*cos(7*b+v*3)
        if weathered:
            t=sin(b*7.0+v*6.01+.66*sin(b*3))*.54+sin(17*b-v*4+1.22*sin(4*b))
            fold+=(.00397*t+.00154*sin(49*b+3*v+1.36*sin(4*b))+.00369*sin(b*6+71*y+1.5*cos(b*3+y*6)))*(.24+.76*ss(.92,.25,v))
            fold+=.013*ss(.38,.071,v)*max(0,sin(b))**2
            # 正中领窝压低，肩线保留。
            sag-=.043*ss(.556,1.,v)*max(0,-sin(b))**8
        vol=ss(.04,.31,v)*(1-ss(.53,.95,v))*wide
        breast=.013*bump(abs(cos(b)),.426,.336)*bump(y,1.277,.074)*max(0,-sin(b)) if a.idx in [3,16] else 0
        return ((w+fold+vol+d)*cos(b),y+sag-.026*ss(.70,1,v)*max(0,-sin(b))**4,z-(depth+fold+vol+d+breast)*sin(b))
    def tone(u,v):
        b=tau*u
        f=.922+.082*sin(13*b+v*3+11)+.047*cos(29*b+v*6)+.039*cos(43*b-v*21)+.046*sin(7*b-2*v)
        return tint(main,f*(.69+.31*ss(.07,.37,v))*(1-.15*ss(.71,1,v)))
    g.grid(mat,96 if a.high else 62,54 if a.high else 32,lambda u,v:at(tau*u,v),tone,(2.6,1.45))
    # 包边在斜襟处交叠，后颈沿领窝绕回，避免旧直布条竖在脖子两侧。
    g.loft(mat,[(0,1.385,.022,.092,.093),(0,1.426,.021,.083,.084),(0,1.447,.019,.076,.073),(0,1.445,.021,.058,.059),(0,1.42,.017,.047,.049)],tint(lining,.79),43,
        lambda p,u,v:add(p,(0,-.036*max(0,-sin(tau*u))**2+.0022*sin(5*tau*u+v*4),0)))
    if a.high and a.idx in (0,1,3,8,15,16,17):
        from 衣褶 import collar
        collar(a,g,mat,main,lining,hem,at,slot)
    else:
        for s in [-1,1]:
            def band(u,v,h=0):
                b,v1=interp([(.04,.89),(-.365,.845),(-.76,.776),(-1.085,.71),(-1.29,.624),(-1.534,.533),(-1.786,.435),(-2.018,.337),(-2.37,.201),(-2.59,.124)],v)
                b+=.155*(u-.5);v1+=(u-.5)*.079
                if s==-1:b=-pi-b
                return at(b,v1,.006+(.011 if s==1 else 0)*ss(.15,.49,v)+.003*sin(pi*u)+h)
            g.grid(mat,14,49,band,lambda u,v:tint(lining,.84+.17*sin(pi*u)+.067*sin(24*u+v*11)),(.26,2.6),s<0)
            for pos in (.035,.918):
                g.tube(mat,[band(pos,i/52,.001)for i in range(53)],.0025,hem if pos>.5 else tint(lining,.76),6)
            ruche(g,lambda t:band(.77,t,.001),44,.00074,tint(hem,.83),mat)
        # 后领贴颈包到底，正面左右两条窄领沿布褶折入前襟。
        for s in (-1,1):
            path=[(.079*s,1.421,-.029),(.082*s,1.438,.028),(.073*s,1.424,.094),(.048*s,1.391,.137),(.016*s,1.352,.166),(-.028*s,1.307,.172)]
            stripe(g,path,.031,tint(lining,1+.07*s),lambda t:unit((s*.55,1-.856*t,.12+t)),mat,hem,steps=7,fold=.0037)
        for i in range(3):
            b=-1.79-.109*i;h=.421-.034*i
            g.arc('Linen',[at(b+.12,h+.018,.024),at(b+.051,h,.029),at(b-.026,h-.014,.02)],.0039,lining)
            g.ball('Cord',at(b-.022,h-.012,.022),(.0067,.006,.006),hem,9,6)
    g.weight(0,lambda x,y,z:torso_weight(y))
    if sleeved:sleeves(a,main,lining,hem,slot,patch,mat)
def sleeves(a,main,lining,hem,slot,detail,mat):
    R=a.r
    weathered=a.high and a.idx in (0,1,3,8,15,16,17)
    mule=detail=='双肩'
    for side in (-1,1):
        g=a.part(('左' if side<0 else '右')+' · 收口袖',17 if side>0 else 8,slot)
        shoulder=(.1919*side,1.3596,.0112)
        elbow=(.3566*side,1.172,.0104)
        axis=unit(sub(elbow,shoulder));up=unit((.1876*side,.1647,0))
        g.bone=17 if side==1 else 8
        # 肩峰略收，外侧沿袖山形成连贯弧面。
        # 袖山圆弧跨过肩缝，两端权重分别跟随胸椎和上臂。
        g.ball(mat,add(shoulder,m(axis,.011)),(.062,.046,.069),tint(main,.94),27,18)
        g.weight(0,lambda x,y,z:skinweight(3,g.bone,(dot(sub((x,y,z),shoulder),axis)+.039)/.131))
        def sleeve(a,t,extra=0):
            c=add(shoulder,m(axis,t))
            inflate=.071+.0021*cos(t*15)+.0099*smooth((t-.137)/.046)-.013*smooth((t-.195)/.022)
            ripple=sin(a*7+t*17)+.637*cos(a*4-t*24)+.37*sin(a*11+t*28)
            l=inflate+.00208*ripple+.00201*sin(t*133+1.13*cos(4*a))+.0034*sin(74*t+1.35*sin(a*3))+extra
            # 阿衡抬手处压平多余褶量，补丁和袖子共用同一个贴身曲面。
            if weathered and side==1 and detail=='蓝补丁':l-=.0017*ss(.016,.052,t)*ss(.201,.173,t)
            elif weathered:l+=.00251*sin(9*a+41*t+2.14*sin(3*a))+.002*sin(86*t+2.117*sin(2*a+31*t))+.0016*sin(181*t+7*a)
            w=.002+.998*sqrt(max(0,1-min(1,max(0,-t/.073))**2))
            x,y,z=add(c,m(add(m(up,cos(a)),m(Z,sin(a))),l*w))
            # 肩斜从颈根一直落向上臂外缘，不让袖山高于锁骨。
            border=1.41-.49*(abs(x)-.174)-.014*ss(.028,.096,abs(z))
            return (x,y-.009*ss(1.32,1.413,y)-.721*max(.0,y-border),z)
        def roll(t,k):return t+.005*sin(k*4+t*23)+.003*sin(k*6)
        b=g.bone
        def sleeveBone(x,y,z):return skinweight(3,b,(dot(sub((x,y,z),shoulder),axis)+.039)/.131)
        pgrid(g,mat,42 if a.high else 27,38 if a.high else 20,lambda u,v:sleeve(u*tau,-.073+.292*v),
            lambda u,v:tint(main,.865+.071*sin(u*7*tau+v*5)+.109*smooth(v*3)-.184*smooth((v-.768)*5)),sleeveBone,(1.04,1.22))
        seam=len(g.verts)
        for i in range(2):
            g.tube('Linen',[sleeve(b,.034+.005*i+.013*sin(b+.28),.001) for b in np.linspace(0,tau,53)],.00103,tint(main,1.24 if i else .697),5,True)
        g.weight(seam,sleeveBone)
        for j,(t0,t1,w) in enumerate([(.171,.218,.004),(.197,.235,.007),(.215,.243,.001)]):
            def turn(u,v):
                a=tau*u
                return sleeve(a,roll(t0+v*(t1-t0),a),w+.0057*sin(v*pi)-.013*v**5)
            g.grid(mat,47 if a.high else 30,8 if a.high else 5,turn,lambda u,v:tint(lining if j==2 else main,.803+.253*sin(pi*v)+.064*sin(7*tau*u)),(1.01,.176))
            g.tube('Linen',[turn(k/48,.849)for k in range(49)],.0024,tint(hem,.89),4,True)
            if weathered:
                for p in range(62):
                    j1=p/62
                    g.tube('Linen',[turn(j1,.74),add(turn(j1+.004,.747),(0,.00037,.00047)),turn(j1+.0104,.741)],.00071,tint(hem,.742+.221*sin(p)),4)
        if weathered:
            for j in range(3):
                def rollfold(u,v):
                    ang=u*tau
                    t=.198+j*.0124+.031*v+.0082*sin(ang*2+1.202*j)+.0138*cos(ang*2+1.414*side)+.0047*cos(ang*5+j*.891)+.0027*sin(8*ang+j*1.52)
                    return sleeve(ang,t,.0087+.0098*sin(pi*v)+.0029*sin(12*ang+v*7+j)*sin(pi*v)-.005*v**6)
                cuff=mix('c9b38d' if a.idx==0 else 'cab898',lining,.41 if slot==1 else .694)
                g.grid('Linen',70,13,rollfold,lambda u,v:tint(cuff,.714+.269*sin(v*pi)+.098*sin(29*u+3*v)),(1.17,.264))
                g.tube('Linen',[rollfold(k/72,.877)for k in range(73)],.00144,tint(cuff,1.124),4,True)
        # 卷袖下折回深色里布，袖口与肘之间不再露出空洞。
        def inside(u,v):
            b=tau*u
            p=sleeve(b,roll(.229,b),.0001)
            return lerp(p,add(elbow,m(sub(p,elbow),.467)),v)
        g.grid('Linen',40,5,inside,lambda u,v:tint(lining,.69-.351*v))
        if mule or (detail=='蓝补丁' and side>0):
            g=a.part('磨损肩布' if mule else '右臂 · 蓝补丁',b,slot)
            color=('594e46' if side<0 else '6c6051') if mule else '304c70'
            def patch(u,v,offset=0):
                a=(u-.5)*1.35+.31+.086*v+.008*sin(v*12)
                t=.112+(v-.5)*(.079 if mule else .103)+.009*(u-.5)+.0024*sin(11*u)
                return sleeve(a,t,.0053+.002*sin(pi*u)*sin(v*9)+offset)
            g.grid('Linen',32,24,patch ,lambda u,v:tint(color,.792+.174*sin(pi*u)+.113*sin(3.6*v+.5)+.052*cos(14*v+u*2)),(.697,.44))
            for u in (0,1):
                for k in (0,1):
                    g.tube('Linen',[patch(i/24 if k else u,u if k else i/24,.00096) for i in range(25)],.00162,tint(color,.83),4)
                    for j in range(15):
                        v=(j+R(.08,.92))/15
                        q1=(u-.033,v);q2=(u+.034,v+R(-.024,.031))
                        if k:q1=q1[::-1];q2=q2[::-1]
                        g.tube('Linen',[patch(*q1,.0007),patch(*lerp2(q1,q2,.46),.00283),patch(*q2,.0009)],.00097,tint(hem,R(.76,1.21)),4)
                        if j%2==0:
                            t=patch(*q1,.0021)
                            g.tube('Linen',[t,add(t,(R(-.006,.007),R(-.008,-.002),R(-.004,.004)))],[.0008,.00007],color,3)
            g.weight(0,sleeveBone)
