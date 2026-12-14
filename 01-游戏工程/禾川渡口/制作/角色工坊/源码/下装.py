"""腰以下分腿裁制。浅褶靠近膝盖，里侧的布量分别随坐姿与行走让开。"""
from 作坊 import *
def legs(a,pants='665950',cloth='93836d',sandal='866644',shoe=False,bare=False):
    r=a.r
    for side in [-1,1]:
        s=side;hip=11 if s<0 else 20;knee=hip+1;boot=knee+1
        sideName='左' if s<0 else '右'
        g=a.part(sideName+' · 斜裁裤与绑腿',hip)
        def center(y):
            f=(y-.499)/.416
            return (s*(.145-.04*f),y,.020+f*(.012 if f<0 else -.034))
        def weights(x,y,z):
            if a.iscrowd or a.idx==0:
                # 膝后与腹股沟是屈膝时的内弧。把弯曲分摊到较长的一段布，避免某一排环线折返。
                # 面向前方的髋褶收在腰封里，裤腰始终由骨盆带动，弯腰不跟胸口反折。
                k=.08+(.157 if a.idx==0 else .118)*ss(.026,-.05,z)
                if y<.5+k:return skinweight(knee,hip,(y-.5+k)/(2*k))
                f=ss(-.068,.094,z)
                front=.806+(.677-.806)*f
                end=.996+(1.153-.996)*f
                radius=.026+.04*ss(.684,.842,y)
                up=ss(front,end,y);right=ss(-radius,radius,x)
                return ((0,11,20,0),(up,(1-up)*(1-right),(1-up)*right,0.))
            if y<.65:return skinweight(knee,hip,(y-.424)/.157)
            if y<.717:return skinweight(hip,0,0)
            return gait_weight(x,y,z)
        profile=crv([(.107,.048,.051),(.154,.045,.047),(.245,.055,.058),(.334,.064,.069),(.374,.06,.067),(.38,.074,.086),(.414,.083,.092),(.452,.069,.078),(.502,.068,.079),(.57,.074,.092),(.69,.086,.106),(.795,.091,.121),(.883,.097,.126),(.941,.096,.111),(.973,.092,.086),(1.005,.085,.091),(1.057,.077,.081)],5 if a.high else 3)
        def point(u,v):
            h,w,d=profile[round(v*(len(profile)-1))]
            x,_,z=center(h);b=tau*u;drop=ss(.35,.42,h)*(1-ss(.77,.96,h))
            t=b*9+s*3*h+.8*sin(b*4+h*11)
            fold=(sin(t)*.0048+.0018*sin(21*b+h*24)+.0046*cos(74*h+3*b+1.14*cos(4*b))+.0034*sin(h*117-3*cos(b)))*drop
            inside=ss(.2,.86,-s*cos(b));fold*=1-.62*inside
            if a.high and a.idx in (0,1,3,8,9,15,17):
                loose=ss(.374,.413,h)*ss(.766,.553,h)
                gather=ss(.375,.402,h)*ss(.69,.418,h)
                # 膝下兜住裤脚，侧缝至膝窝的斜褶将多余布量收回绑带上沿。
                slack=.0213*loose+.0057*gather
                bas=sin(9*b+.59*cos(3*b)+8*h)+.39*cos(18*b+11*h)+.218*cos(31*b-23*h)
                draw=.0069*bas*loose+.0063*gather*sin(87*h-3*b+.5*sin(11*b)+1.91*sin(4*b+h*6))
                draw+=.0034*loose*sin(65*h-2*b+3.167*sin(2*b+22*h))
                ease=ss(.34,-.58,sin(b)) if a.idx==0 else 1.
                fold+=(slack+draw)*(1-.696*ss(-.27,.964,-cos(b)))*ease
                h+=.0062*gather*cos(5*b+1.13*s)*ease
            # 两条独立裤管在裆下共用一条由前至后的弧线，裆上各裁半片。
            # 这样即使抬膝，能看见的仍是裤料的内层。
            orig=(s*(abs(x)+cos(b)*(w+fold)*(1-.086*inside)),h+.009*sin(3*b+.7*s+7*h)*drop,z-(d+fold)*sin(b)-.011*ss(.6,.8,h))
            bend=modangle(b)
            t=clamp(bend,-pi*.75,pi*.75)*(2/3)
            inner=ss(pi*.75,pi,abs(bend))
            Y0=.834+.032*(1-inner)
            cold=ss(.668,Y0,h)
            w1=.191-.041*ss(.852,1.061,h)+.0037*sin(b*8+h*12)
            d1=.129-.024*ss(.911,1.059,h)
            inside=abs(bend)>pi*.75-1e-6
            # 裆底只收内侧的点。两条半片的端点沿中缝一直升到腰封，不向下折回裆底。
            end=abs(bend)>pi*.75+1.e-6
            target=(0 if inside else s*w1*cos(t),min(h,Y0) if end else h,.001-(1-inner)*d1*sin(t))
            return lerp(orig,target,cold)
        n=72 if a.high and a.idx in (0,1,3,8,9,15,17) else 48 if a.high else 24 if a.iscrowd else 32
        vlist=len(profile)-1
        start=len(g.verts)
        for iy in range(vlist+1):
            for ix in range(n+1):
                u,v=ix/n,iy/vlist
                hue=palette(pants,.764+.251*v+.074*cos(tau*u*8-5*v)+.038*sin(tau*u*16+13*v)+.058*cos(83*v+u*16))
                g.point(point(u,v),(u*1.36,v*2.46),hue)
            if not iy:continue
            for ix in range(n):
                if profile[iy-1][0]>=.866 and n*3//8<=ix<n*5//8:continue
                k=start+(iy-1)*(n+1)+ix;r1=k+n+1
                g.tri['Linen'].extend((k,k+1,r1,k+1,r1+1,r1) if s>0 else (k,r1,k+1,k+1,r1,r1+1))
        g.pants_faces=np.asarray(g.tri['Linen'],dtype='i').reshape((-1,3))
        if a.high and a.idx==0:
            from 衣褶 import legpatch
            legpatch(g,s,point,pants)
        for off in (.0,.5):
            g.tube('Linen',[point(off,(.793 if off else .945)*k/42)for k in range(43)],.0019,tint(pants,.71),5)
        g.weight(0,weights)
        if bare:
            verts=np.asarray(g.verts)
            for key,tri in g.tri.items():
                ids=np.asarray(tri).reshape(-1,3)
                g.tri[key]=list(ids[verts[ids,1].max(1)>.372].ravel())
            keep=sorted({int(i)for tri in g.tri.values() for i in tri})
            updated={v:i for i,v in enumerate(keep)}
            for key,tri in g.tri.items():g.tri[key]=[updated[i] for i in tri]
            for field in ('verts','norm','uv','col','weights'):setattr(g,field,[getattr(g,field)[i] for i in keep])
            barefoot(a,side,knee,boot,center,pants,sandal)
            continue
        g.bone=knee
        def wrap(b,t,extra=0):
            h=.102+.269*t+.006*sin(b*2+t*7)+.004*sin(4*b+t)
            w=.051+.019*ss(.02,.91,t)+.003*sin(pi*t)+extra
            return add(center(h),(w*cos(b),0,-(w+.0045)*sin(b)))
        g.grid('Linen',17 if a.iscrowd else 27,9 if a.iscrowd else 13,lambda u,t:wrap(u*tau,t),tint(cloth,.61),(1.7,1.4))
        if a.iscrowd:
            for i in range(7):
                g.tube('Linen',[wrap(tau*j/18,(i+.46+.16*sin(tau*j/18+i*.98))/7,.0013) for j in range(19)],.0037,tint(cloth,.704+.113*sin(i*4)),4,True)
        for i in range(0 if a.iscrowd else 8):
            def ribbon(u,v):
                t=(i+v*1.34-.107+(.297+.168*cos(i*1.6))*sin(tau*u+i*.631+.157*s)+.091*cos(3*tau*u+i)+.068*sin(5*tau*u-.169*i))/8
                return wrap(tau*u,t,.0018+(.0037+.0018*sin(3*tau*u+i))*sin(pi*v)+.0013*cos(3*tau*u+3*i))
            k=r(.85,1.02)
            g.grid('Linen',36 if a.high else 27,7 if a.high else 4,ribbon,lambda u,v:tint(cloth,k*(.68+.233*sin(pi*v)+.056*sin(tau*u*5))),(.95,.26))
            g.tube('Linen',[ribbon(j/27,.89) for j in range(28)],.00132,tint(cloth,.83+.09*cos(i)),4,True)
        for i in range(2):
            pts=[wrap(-pi/2+s*(1-2*i)*t*2*tau, .029+t*.912,.0083+.00156*cos(t*tau*4+pi*i)) for t in np.linspace(0,1,33 if a.iscrowd else 78)]
            g.tube('Cord',pts,.0036,tint(sandal,.71),5)
        root=wrap(-pi/2,.944,.011)
        g.ball('Cord',root,(.0118,.0097,.0094),tint(sandal,.947),9,6)
        for i in [-1,1]:
            g.strand('Cord',[root,add(root,(i*.014,.015,-.005)),add(root,(i*.027,.009,.009)),add(root,(i*.017,-.036,.005)),add(root,(i*.022*s,-.064-.023*s*i,.004))],.0038,tint(sandal,.8),5,4,.58)
        g=a.part(sideName+' · '+('布履' if shoe else '麻履与缠绳'),boot)
        def shoept(x,y,z):return (.186*s+x+s*.056*z,y,z+.003)
        # 将鞋帮收在脚趾骨上。前宽后窄的软底，后跟独立缠绳。
        plan=crv([(-.068,.001,.047),(-.057,.035,.055),(-.014,.047,.074),(.03,.046,.069),(.07,.047,.05),(.132,.057,.035),(.171,.055,.029),(.187,.042,.022),(.197,.019,.015),(.2,.001,.004)],4)
        def top(u,v):
            z,w,h=interp(plan,v);b=pi*u
            return shoept(-w*cos(b),.017+h*max(0,sin(b))**.7+.012*ss(.154,.207,z),z)
        g.grid('Shoe',11 if a.iscrowd else 21,18 if a.iscrowd else len(plan)-1,top,lambda u,v:tint('352f2b' if shoe else '695541',.84+.14*sin(u*pi)+.05*sin(v*30)),(1.2,1))
        g.loft('Linen',[(s*.186,y,.005,w,d) for y,w,d in [(.038,.043,.054),(.076,.049,.059),(.099,.047,.052),(.129,.047,.046)]],tint(cloth,.64),25)
        solecol='443426' if shoe else sandal
        def sole(u,v):
            x=cos(tau*u);z=.066-.14*sin(tau*u)
            w=.054-.0022*cos(33*z)+.0101*ss(.055,.131,z)
            w*=sqrt(max(0,1-(max(0,z-.153)/.053)**2-(max(0,-z-.026)/.048)**2))
            # 楦头要比鞋面略宽，留出绕帮的麻绳。中段轻收，不能让脚尖从鞋底外探出。
            zv=z*v+.066*(1-v)
            return shoept((w if x>0 else -w)*v,.0014+.013*ss(.144,.197,zv),zv)
        for j in range(2):
            g.grid('Straw',32 if a.iscrowd else 56,2 if a.iscrowd else 4,lambda u,v:add(sole(u,v),m(Y,.016*j)),tint(solecol,.57+j*.3))
        g.grid('Straw',32 if a.iscrowd else 56,2,lambda u,v:add(sole(u,1),m(Y,.016*v)),solecol)
        seg=36 if a.iscrowd else 120
        for k in range(2):
            g.tube('Straw',[add(sole(i/seg,1),(0,.0045+.008*k+.0012*sin(i*pi*.5),0))for i in range(seg+1)],.0045,tint(solecol,.89+.24*k),5,True)
        if a.high:
            # 外沿用两股相绞的草辫，第二股压过第一股时略向外鼓。
            for turn in (0,pi):
                edge=[]
                for j in range(417):
                    t=j/416;rot=t*tau*52+turn
                    edge.append(add(sole(t,1),(.0039*cos(rot)*cos(tau*t),.0083+.0046*sin(rot),-.0041*cos(rot)*sin(tau*t))))
                g.tube('Straw',edge,.00249,tint(solecol,1.23 if turn else .87),4,True)
        if not shoe:
            for j in range(0 if a.iscrowd else 6):
                v=.418+j*.079
                for b in (0,1):
                    path=[add(top(u,clamp(v+.023*b+.012*sin(u*5+j)+.013*s*cos(j*2.81)*(u-.5))),((u-.5)*.005,.0031,0)) for u in np.linspace(0,1,21)]
                    g.tube('Straw',path,.0043,tint(sandal,r(1,1.31)),5)
            for k in (-1,1):
                g.arc('Cord',[shoept(k*.035,.015,-.047),shoept(k*.05,.079,.002),shoept(k*.021,.084,.057),shoept(-k*.049,.028,.122),shoept(-k*.051,.014,.138)],.0052,tint(sandal,1.17),6,5)
            if a.high:
                from 衣褶 import weave
                weave(g,top,sole,sandal,s)
        g.weight(0,lambda x,y,z:skinweight(boot,knee,(y-.072)/.054) if y>.072 and z<.062 else skinweight(boot,boot+1,(z-.045)/.082))

    # 共用裆片，前后缝端均压在裤身里面。抬膝或下蹲时两条裤管仍有布料相连。
    g=a.part('裤裆 · 里衬',0)
    g.loft('Linen',crv([(0,.773,.005,.007,.009),(0,.8,0,.077,.079),(0,.84,.002,.107,.102),(0,.89,.005,.144,.104),(0,.968,.003,.149,.101),(0,1.032,.003,.14,.097)],4),tint(pants,.8),36)
    g.weight(0,gait_weight)
def gait_weight(x,y,z):
    if y>1.012:return skinweight(0,1,(y-1.012)/.05)
    f=ss(.969,.76,y)
    u=ss(-.058,.058,x)
    return ((0,11,20,0),(1-f,(1-u)*f,u*f,0.))

def panels(a,c,edging,slot,depth):
    r=a.r
    for s in [-1,1]:
        g=a.part(('左' if s<0 else '右')+' · 斜衩短摆',0,slot)
        def point(u,v,h=0):
            # 正中留一条倒 V 开衩，从前裆转过侧缝。外缘与裤身共用蒙皮。
            phi=(u-.5)*pi
            cut=(.396 if a.high and a.idx in (0,1,8,15) else .84)*ss(.256,1,v)**1.3
            t=phi*(1-.46*cut)
            edges=.041*abs(sin(phi))**6*v**4
            jag=(.008*sin(12*phi)+.004*cos(24*phi+1.2)+.002*sin(49*phi))*v*v
            if a.high:
                jag+=(.0042*sin(37*phi+1.4*s)+.0031*cos(71*phi+1.74*s)+.0051*cos(11*phi+1.13*s))*v**3
            y=1.063-(depth+.027*sin(phi)+.014*s)*v+edges+jag
            f=.0044*sin(17*t+v*2)+.003*sin(23*t-v*2)+.002*cos(31*t+8*v)
            if a.high:
                f+=.0052*sin(13*t+4*v+s*.11)+.0029*cos(31*t-3*v+.63*sin(4*t))+.00146*cos(55*t+4*v)
            w=.161+.057*ss(.096,.759,v)+.012*sin(pi*v)+f+h
            d=.136+.022*ss(.05,.778,v)+f+h
            x=(w*cos(t)+.018*cut*abs(sin(t))**3)
            return (s*x,y,.003+d*sin(t))
        g.grid('Linen',52 if a.high else 38,31 if a.high else 19,point,lambda u,v:tint(c,(.76+.22*sin(pi*v)+.06*sin(17*pi*u+1.97*v))*(1-.123*ss(.82,1,v))),(1.46,depth*3))
        if a.high and a.idx==0:
            from 衣褶 import patchwork
            patchwork(g,point,'67594a','b49e7f',56+s,(.667 if s==1 else .742,.65 if s==1 else .453),(.163,.188),s*.19)
        for end in (0,1):
            g.tube('Linen',[point(end,v,.001)for v in np.linspace(0,1,27)],.0024,tint(edging,.69),5)
        for v in (.963,.993):
            g.tube('Linen',[point(t/58,v,.001) for t in range(59)],.00173,tint(edging,.701),5)
        for j in range(43 if a.high else 22):
            u=r(0,1);p=point(u,.99)
            g.strand('Linen',[p,add(p,(r(-.004,.004),-r(.004,.019),r(-.005,.005)))],r(.0004,.0014),mix(c,edging,r(.02,.55)),3,2)
        g.weight(0,gait_weight)

def skirts(a,c='3c454a',edging='917153',slot=0,depth=.30,wide=.0,rich=False):
    r=a.r
    if a.idx in (0,1,8,9,10,15,17):return panels(a,c,edging,slot,depth-.024)
    g=a.part('下摆 · 分衩与拷边',0,slot)
    def fabric(u,v):
        b=u*tau+.61
        x=cos(b);z=-sin(b)
        crease=sin(14*b+1.7*v+.27*sin(7*b))+.44*cos(24*b-2*v)+.21*sin(39*b+v)
        rr=(.003+.0057*v)*crease
        jag=(.015*sin(b*6)+.007*sin(b*12+1.2)+.003*cos(37*b)+(.001 if rich else .005)*sin(b*66))*v**2
        y=1.075-(depth+.043*z+.019*x)*v+jag+.013*sin(b*3+3*v)*sin(v*pi)
        w=.163+.046*v+.018*sin(pi*v)+wide*v+rr
        d=.14+.023*v+.012*sin(pi*v)+rr
        return (x*w,y,.013+z*d)
    def wt(x,y,z):
        f=ss(1.012,.758,y)
        u=ss(-.062,.062,x)
        if y>1.012:return skinweight(0,1,(y-1.012)/.05)
        return ((0,11,20,0),(1-f,(1-u)*f,u*f,0.))
    g.grid('Silk' if rich else 'Linen',100 if a.high else 64,28 if a.high else 16,fabric,lambda u,v:tint(c,(.71+.28*sin(v*pi*.92)+.073*sin(tau*14*u+1.7*v)+.031*sin(43*tau*u))*(1-.24*ss(.8,1,v))),(3.1,depth*3))
    for v in (.96,.993):
        g.tube('Linen',[fabric(t/132,v) for t in range(133)],.0027 if rich else .00174,tint(edging,.97 if rich else .61),5,True)
    if not rich:
        for _ in range(90 if a.high else 43):
            u=r(0,1);p=fabric(u,.989)
            g.strand('Linen',[p,add(p,(r(-.004,.004),-r(.004,.024),r(-.005,.005)))],r(.0004,.0015),mix(c,edging,r(.02,.55)),3,2)
    for k in (0,1):
        path=[fabric((.737-.041*v)+.008*k,v)for v in np.linspace(0,1,33)]
        g.tube('Linen',path,.0024,tint(edging,.72),5)
    g.weight(0,wt)
def sash(a,c='604535',edge='957458',slot=0,anchor=-1,rich=False):
    g=a.part('束腰 · 压褶与布结',1,slot)
    side=anchor
    if a.high and a.idx in (0,1,15):
        from 衣褶 import belt
        belt(a,g,c,edge,side)
        return
    for i in range(4):
        def f(u,v):
            b=tau*u;w=.186+.0025*i+.0045*sin(b*9+1.3)+.003*sin(pi*v)
            return (w*cos(b),1.005+.019*i+.044*v+.009*sin(b*3+i*.72)+.013*cos(b+i),.019-(w-.037)*sin(b))
        g.grid('Linen',64,5,f,lambda u,v:tint(c,.72+.235*sin(pi*v)+.102*sin(8*tau*u+i)),(3,.31))
        g.tube('Linen',[f(j/69,.928) for j in range(70)],.00172,tint(edge,.71),4,True)
    g.weight(0,lambda x,y,z:torso_weight(y))
    g.bone=1
    if rich:
        for i in range(18):
            b=i*tau/18;ax=(sin(b),0,cos(b));n=(cos(b),0,-sin(b))
            p=(.199*cos(b),1.058,.019-.163*sin(b))
            g.box('Copper',p,(.057,.064,.011),'b78f59',axes=(ax,Y,n))
            g.ball('Gloss',add(p,m(n,.005)),(.022,.024,.006),'486653',12,8,(ax,Y,n))
        return
    for i in (0,1):
        start=len(g.verts)
        p=[(.096*side,1.078,.162),(.126*side,1.032,.161),(.1*side,.96,.184),(.103*side,.852,.176),(.135*side,.75,.152),(.12*side,.679,.167)]
        p=[(x+i*side*k*.009,y+i*.021*k,z-.013*i)for k,(x,y,z)in enumerate(p)]
        stripe(g,p,.057-i*.012,tint(c,1+.216*i),trim=tint(edge,.74),fold=.008)
        g.weight(start,lambda x,y,z:skinweight(11 if side<0 else 20,1,(y-.869)/.157))
    g.ball('Linen',(.111*side,1.044,.163),(.046,.039,.027),tint(c,1.1),20,11)
    for j in range(4):
        g.arc('Linen',[(side*.071,1.023+j*.007,.165),(side*.101,1.024+j*.01,.191),(side*.135,1.048+j*.006,.18),(side*.149,1.056+j*.004,.147)],.0066,tint(c,.83+.121*j))

def barefoot(a,s,knee,boot,center,pants,c):
    g=a.part(('左' if s<0 else '右')+' · 赤足与小腿',knee)
    # 脚掌、脚后跟、足背与小腿共用一张网格。每环依次规定高度、半宽、后跟和足面前缘。
    profiles=crv([(.001,.0008,.018,.021),(.001,.034,-.048,.128),(.005,.045,-.055,.155),(.017,.050,-.059,.164),(.028,.051,-.06,.16),(.036,.048,-.059,.147),(.045,.045,-.057,.127),(.057,.041,-.054,.091),(.069,.037,-.047,.069),(.084,.036,-.04,.054),(.104,.033,-.032,.045),(.126,.032,-.03,.044),(.161,.033,-.028,.045),(.212,.037,-.032,.051),(.278,.048,-.045,.065),(.334,.059,-.051,.069),(.379,.055,-.048,.066),(.415,.05,-.04,.057)],4)
    def calf(u,v):
        y,w,back,front=interp(profiles,v)
        x,_,q=center(y);b=tau*u
        z=back+(front-back)*(.5+.5*cos(b))
        ball=ss(.083,.031,y)
        profile=(1+.38*ball*abs(cos(b))**2-.17*ball*bump(z,.029,.038))
        arch=.014*bump(z,.041,.047)*ss(.035,.005,y)*ss(.42,.972,-sin(b)*s)
        h0=.004*bump(y,.09-.009*s*sin(b),.017)*bump(abs(sin(b)),1,.22)+.003*bump(y,.3,.041)*cos(2*b+.7)
        return (x+(w+h0)*sin(b)*profile+s*(.108*z-.006)*ss(.157,.054,y),max(.001,y)+arch,z+q*ss(.084,.374,y))
    g.grid('Skin',56,len(profiles)-1,calf,lambda u,v:tint(c,.863+.066*sin(pi*v)+.047*cos(u*5*tau+2*v)-.171*ss(.243,.086,v)))
    for band in range(4):
        def q(u,v):
            b=tau*u
            y=.364+.009*band+.017*v+.0031*sin(4*b+v*3)+.006*sin(3*b+band*.64)
            w=.062+.005*sin(pi*v)+.0047*band+.0041*sin(9*b+1.8*v)
            return add(center(y),(cos(b)*w,0,-sin(b)*w*1.12))
        g.grid('Linen',38,6,q,lambda u,v:tint(pants,.788+.136*sin(v*pi)+.087*sin(u*tau*12)),(1,.178))
        g.tube('Cord',[q(t/48,.816) for t in range(49)],.00217,tint(pants,1.18),5,True)
    g.weight(0,lambda x,y,z:skinweight(boot,knee,(y-.056)/.064) if y>.054 or z<.072 else skinweight(boot,boot+1,(z-.075)/.061))
    g=a.part(('左' if s<0 else '右')+' · 足弓与脚趾',boot)
    def put(x,y,z):return (s*(.182+x+.108*z),y,z+.008)
    for k in range(5):
        r=(.0145,.011,.01,.009,.0082)[k]
        x=(-.041,-.014,.0075,.0271,.045)[k]
        z0=(.131,.14,.137,.133,.124)[k]
        l=(.072,.065,.063,.055,.048)[k]
        def toe(u,v,h=0):
            t=tau*u
            w=r*(.988+.05*cos(v*4*3.14))*sqrt(max(.00001,1-ss(.747,1,v)**2))+h
            return put(x+w*sin(t)+.0035*v,.013+.0071*(1-v)+.0024*cos(v*pi*2)+.863*w*cos(t),z0+v*l)
        g.grid('Skin',16,21,toe,lambda u,v:tint(c,.902+.069*cos(u*tau)+.047*sin(v*pi)))
        g.grid('Nail',8,9,lambda u,v:toe((u-.5)*.234*(.74+.24*sin(pi*v)),.54+.315*v,.00095),mix(c,'ebc297',.51))
        p=put(x,.036,.12)
        g.strand('Skin',[p,put(x*.861,.052,.089),put(x*.549,.07,.052),put(x*.43,.086,.016)],.00225,tint(c,.952),6,5)
    g.weight(0,lambda x,y,z:skinweight(boot,boot+1,(z-.075)/.061))
