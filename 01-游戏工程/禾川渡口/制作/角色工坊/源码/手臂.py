"""腕与掌共用过渡环，各指按掌指、近节和远节弯曲。"""
from 作坊 import *
from 掌面 import Palm
import 手骨
def hand(a,s,c='af7756',grip=False,armwrap=False,slot=0,slender=1,work=0):
    detail=手骨.relief(a) if a.high else 0
    elbow=(s*.3566,1.172,.0104);wrist=(s*.486,1.0495,.193)
    j=9 if s<0 else 18
    bar=getattr(a,'bar',None)
    fitted=bool(grip and getattr(a,'handgrip',False))
    serving=getattr(a,'serving',False)
    pinch=grip and getattr(a,'paperhand',None)==s
    if pinch:fitted=False
    g=a.part(('左' if s<0 else '右')+' · 前臂与手',j,slot)
    along=unit((s*.2835,-.6073,.7422));across=unit((-.6321*s,.4637,.6208));curl=unit((-.721*s,-.645,-.2524))
    u=unit(cross(sub(wrist,elbow),across));v=unit(cross(u,sub(wrist,elbow)))
    axis=unit(sub(wrist,elbow));du=unit(cross(v,axis))
    if dot(du,curl)<0:du=m(du,-1)
    def q(t,w,d):
        return add(wrist,add(m(along,t),add(m(across,w*slender),m(curl,d*slender))))
    def profile(t):
        return .046+.0071*bump(t,.223,.212)-.016*ss(.312,.96,t)
    def fore(t,b,r=0):
        k=profile(t)*(1+.045*cos(3*b+2*t)+.013*sin(b+5*t))*slender+r
        if a.high:
            k+=slender*(手骨.fore_shape(t,b,detail)+手骨.artery(t,b,detail))
        w=add(m(v,cos(b)),m(du,(1-.193*ss(.63,1,t))*sin(b)))
        return add(lerp(elbow,wrist,t),m(w,k))
    # 手腕端保持椭圆，最末端完全随掌心转动。
    palm=crv([(-.009,.03,.022,0),(.007,.031,.023,0),(.023,.033,.023,.001),(.041,.038,.022,.001),(.066,.042,.018,0),(.078,.042,.015,-.001),(.086,.041,.013,-.001),(.092,.037,.01,-.001),(.096,.03,.003,-.001),(.097,.008,.0002,-.001)],4)
    def edge(u,t):
        b=tau*u;h=t*1.145-.166
        rad=1-.98*ss(-.015,-.166,h)**2
        vec=lerp(lerp(elbow,wrist,h),fore(h,b),rad)
        target=q(-.009-.006*cos(b)**2+.003*cos(b),.03*cos(b),.022*sin(b))
        if h<.681:return vec
        # 从尺桡骨下端放样到腕横纹。两端用相邻环的切线，防止前臂越过腕环后再折返。
        t1=clamp((h-.681)/.298)
        start=fore(.681,b)
        armstep=m(sub(fore(.701,b),fore(.661,b)),.298/.04)
        palmstep=add(m(along,.066),add(m(across,.0026*cos(b)),m(curl,.0034*sin(b))))
        r=add(lerp(start,target,t1*t1*(3-2*t1)),m(add(m(armstep,1-t1),m(palmstep,-t1)),t1*(1-t1)))
        if a.high:
            # 尺骨茎突、桡骨和腕背伸肌腱。腕侧轮廓到达掌根后收紧。
            bony=.00289*bump(modangle(b+2.83),0,.362)*bump(t1,.587,.232)
            bony+=.00171*bump(modangle(b+.071),0,.491)*bump(t1,.778,.183)
            tendon=sum(bump(modangle(b-x),0,.13) for x in (-.837,-1.325,-1.946))
            relief=(bony+(.00098*tendon-.00034)*bump(t1,.601,.42))*detail*slender
            relief+=手骨.artery(h,b,detail)*ss(.963,.673,h)
            return add(r,m(add(m(v,cos(b)),m(du,sin(b))),relief))
        return add(r,m(add(m(v,cos(b)),m(du,sin(b))),(.0026*bump(abs(cos(b)),.941,.16)+.00051*cos(5*b))*bump(t1,.61,.238)))
    shell=Palm(g,s,a.high,c)
    shell.detail=detail
    rows=67 if a.high else 25
    def armBlend(h):return skinweight(j,j+1,(h-.632)/.325)
    shell.forearm(rows,edge,lambda u,v:手骨.arm_color(c,u,v,detail) if a.high else tint(c,.94-.21*ss(.4,0,v)+.045*cos(3*tau*u+3*v)),lambda v:armBlend(v*1.145-.166))
    def bracelet(h,b,extra):
        vec=edge(b/tau,(h+.166)/1.145)
        return add(vec,m(add(m(v,cos(b)),m(du,sin(b))),extra))
    def on_arm(x,y,z):
        return armBlend(clamp(dot(sub((x,y,z),elbow),axis)/size(sub(wrist,elbow))))
    basearm=len(g.verts)
    if armwrap and a.high and a.idx==0:
        手骨.hem(g,bracelet,s)
    elif armwrap:
        g.bone=j
        for k in range(6):
            def linen(u,t):
                b=tau*u;h=.205+k*.111+.168*t+.024*sin(b+.914*k)+.03*sin(3*b+.1*k)
                return bracelet(h,b,.0043+.0034*sin(pi*t)+.001*sin(6*b+t))
            g.grid('Linen',27,5,linen,lambda u,v:tint('a38a6b' if k else '55433d',.651+.277*sin(v*pi)+.038*sin(65*u)),(.7,.21),s<0)
            g.tube('Linen',[linen(t/32,.92)for t in range(33)],.0017,'665040',4,True)
        for k in range(2):g.tube('Cord',[bracelet(.76+.034*k+.032*sin(b),b,.0092)for b in np.linspace(0,tau,26)],.0028,'643328',5,True)
    elif not a.high and a.idx in (1,3,8):
        for k in range(2):g.tube('Cord',[bracelet((.633 if a.idx in (3,8) else .765)+.022*k+.014*sin(b+k),b,.00155)for b in np.linspace(0,tau,31)],.00259,'6f3325',6,True)
    if a.high:
        rnd=random.Random(137*int(a.idx)+s)
        for k in range(110 if a.idx not in (2,3,5) else 36):
            h=rnd.uniform(.143,.681);b=rnd.uniform(-3.12,.207)
            r=rnd.uniform(.013,.043)
            g.strand('Brow',[fore(h,b,-.00024),fore(h+r*.397,b+.016,.00063),fore(h+r,b+.073,.00039)],.000116,tint(c,.577),3,1)
    g.weight(basearm,on_arm)
    g.bone=j+1
    def surface(u,v):
        b=tau*u;t,w,h,d=palm[round(v*(len(palm)-1))]
        plane=w*cos(b);lower=sin(b)
        ridge=sum(bump(plane,.0198*i-.0296,.0045) for i in range(4))
        d+=h*lower+(.0016*ridge+.0016*ridge*bump(t,.082,.01))*min(0,lower)*ss(.02,.094,t)
        d+=.007*bump(plane,.018,.016)*bump(t,.044,.026)*max(0,lower)
        d+=.005*bump(plane,-.022,.011)*bump(t,.045,.029)*max(0,lower)
        d+=min(0,lower)*.0031*bump(t,.081,.008)*ridge
        d+=min(0,lower)*.0012*bump(t,.041,.032)*sum(bump(plane,.0204*i*(.89+.16*t)-.027,.004)for i in range(4))
        d+=max(0,lower)*(-.0014*bump(t,.062+.25*plane,.002)-.001*bump(t,.043-.24*plane,.002))
        # 掌骨隆起和四道浅谷沿着每根手指延续，指缝向后退，不把掌缘做成齐头平面。
        relief=ss(.023,.071,t)
        tendon=sum(bump(plane,b0*(.536+.461*ss(.004,.09,t)),.0039)for b0 in (-.0306,-.0107,.0105,.0312))
        d-=max(0,-lower)*(.00137*tendon+.00165*ridge*relief)*ss(-.008,.016,t)
        knuckle=sum(bump(plane,bb,.0079) for bb in (-.0306,-.0107,.0105,.0312))
        d+=lower*(knuckle-.792)*.0071*ss(.047,.087,t)
        t+=(-.005+.0077*knuckle-.0053*bump(plane,-.031,.012))*ss(.056,.092,t)
        return q(t-.006*cos(b)**2+.003*cos(b)-.003*bump(plane,-.032,.009)*ss(.061,.09,t),plane,d if v>0 else .022*lower)
    start_palm=len(g.verts)
    shell.attach(q,surface)
    g.fingers=[]
    def digit(points,radii,normal,is_thumb=False):
        start=len(g.verts)
        ts=crv([(*p,float(r)) for p,r in zip(points,radii)],5 if a.high else 2)
        index=4 if is_thumb else i
        def loc(t,theta,k=0):
            i=round(t*(len(ts)-1));a1=ts[i];p=a1[:3];r=a1[3]
            d=unit(sub(ts[min(len(ts)-1,i+1)],ts[max(i-1,0)]))
            if a.high:
                # 连续插值使指甲、细纹贴住指面，避免量化后落在同一圈。
                f=clamp(t)*(len(ts)-1);ix=min(len(ts)-2,int(f))
                p=lerp(ts[ix],ts[ix+1],f-ix)
                r=ts[ix][3]+(ts[ix+1][3]-ts[ix][3])*(f-ix)
                left=sub(ts[ix+1],ts[max(0,ix-1)])
                right=sub(ts[min(len(ts)-1,ix+2)],ts[ix])
                d=unit(lerp(unit(left),unit(right),f-ix))
            if is_thumb:
                n=unit(sub(normal,m(d,dot(d,normal))));side=m(unit(cross(d,n)),s)
            else:
                side=unit(sub(across,m(d,dot(d,across))));n=m(unit(cross(side,d)),s)
            if a.high:
                # 指节有硬的指背和较软的指腹。末节甲床逐渐变平。
                curve=手骨.touch(t,theta,is_thumb,index,detail)
                pad=max(0,-cos(theta));nail=max(0,cos(theta))
                gain=1-.103*nail**5*bump(t,.821,.113)
                depth=(r*gain+k+curve)*cos(theta)
                width=(r*(.946+.014*pad)+k+curve*.47)*sin(theta)
                return add(p,add(m(n,depth),m(side,width)))
            return add(p,add(m(n,(r+k)*cos(theta)),m(side,(r+k)*.961*sin(theta))))
        shell.finger(4 if is_thumb else i,loc,lambda u,v:(.868+.066*ss(.01,.23,v)+.034*cos(v*5*pi)+.028*cos(u*tau))*(1+.12*ss(.72,1,v)))
        # 圆角甲板沿末节弧面敷设。
        def nail(u,v):
            t=.718+.179*v+.013*(2*u-1)**2*(1-2*v);d=.726*(2*u-1)*(.772+.228*sin(pi*v))
            return loc(t,d,.00022+.00067*sin(u*pi)*sin(v*pi))
        if a.high:
            def plate(u,v,h=0):
                t=(.693 if not is_thumb else .68)+(.195 if not is_thumb else .216)*v
                t+=.018*(2*u-1)**4*(1-1.52*v)
                d=.846*(2*u-1)*(.773+.227*sin(pi*v)**.55)
                return loc(t,d,h+.000291+.000641*sin(u*pi)*sin(v*pi)+.00012*v)
            def polish(u,v):
                border=ss(.78,.94,v)+.133*bump(v,.156,.101)
                return mix(tint(c,.765+.216*sin(pi*u)), 'dfb697',.307+.291*border)
            g.grid('Nail',13,13,plate,polish,flip=s<0)
            g.tube('Skin',[plate(k/15,.001,.00004)for k in range(16)],.000347,tint(c,.787),5)
            g.tube('Nail',[plate(k/15,.966,.00008)for k in range(16)],.00021,mix(c,'d2a279',.65),5)
        else:
            g.grid('Nail',9,5,nail,lambda u,v:mix(tint(c,.90+.098*sin(pi*u)),'ead0ac',.245+.29*ss(.774,.947,v)-work*.11))
            for t in (.39,.67):
                g.tube('Skin',[loc(t+.009*sin(k*pi/6+t*8),.79*k/4,.00009) for k in range(-4,5)],.000227,tint(c,.774),4)
        g.fingers.append((start,len(g.verts),points))
        if a.high:
            parent=j+1
            seg=[parent]
            title=('左' if s<0 else '右')+('拇指' if is_thumb else ['小指','无名指','中指','食指'][i])
            steps=(0,3,6,10)
            for ix,(left,right) in enumerate(zip(steps,steps[1:])):
                parent=a.joint(title+'·'+(('掌骨','近节','末节') if is_thumb else ('近节','中节','末节'))[ix],parent,points[left],points[right])
                seg.append(parent)
            tree=np.asarray(ts)[:,:3]
            nearest=np.argmin(np.sum((np.array(g.verts[start:])[:,None]-tree[None])**2,axis=2),axis=1)/float(len(tree)-1)
            for ix,d1 in enumerate(nearest,start):
                h=0 if d1<.205 else 1 if d1<.46 else 2
                d0,scale=((-.014,.181),(.216,.164),(.533,.15))[h]
                g.weights[ix]=skinweight(seg[h],seg[h+1],(d1-d0)/scale)
    for i in range(4):
        b=(-.0306,-.0107,.0105,.0312)[i]
        rad=[.00852,.00938,.00985,.00931][i]*slender
        top=[.074,.081,.083,.079][i]
        length=[.063,.083,.091,.083][i]
        angle=[.97,.837,.72,.546][i]
        if grip:angle=2.69-.112*i
        elif a.idx==1 and s<0:angle=[.682,.559,.42,.341][i]
        joints=[0,.13,.28,.405,.512,.623,.712,.822,.92,.978,1]
        thick=[1.16,1.052,.956,1.029,.943,.899,.934,.854,.721,.473,.067]
        path=[];z=-.002;h=top
        for k,t in enumerate(joints):
            prev=joints[max(0,k-1)];phi=(.06+.04*(3-i)) +angle*(.12+.51*ss(.188,.585,(prev+t)/2)+.35*ss(.512,.874,(prev+t)/2))
            h+=length*(t-prev)*cos(phi);z+=length*(t-prev)*sin(phi)
            path.append(q(h,b*(1+(.051 if grip else .165)*t)+.00067*sin(i+4*t),z))
        loose=a.high and not any((grip,bar,serving,pinch)) and not (a.idx==1 and s<0)
        if loose:path=手骨.loosen(joints,top,i,b,length,q)
        if serving:
            path=[q(top+length*t,b*(1+.109*t),-.001+.028*t**1.5+.0058*sin(pi*t)) for t in joints]
        if grip and (fitted or a.iscrowd):
            # 用握持物的截面安排弧度。短指屈曲略少，各指保留独立的转弯半径。
            u0,d0=(.0865,.0335) if fitted else (.0815,.0456)
            core=.0112 if fitted else .01582 if s>0 else .01887
            target=(1.32,1.706,1.761,1.452)[i] if fitted else (.805,1.251,1.299,.82)[i]
            start=atan2(-.002*slender-d0,top-u0)
            r0=hypot(top-u0,d0+.002*slender)
            path=[]
            for t in joints:
                angle0=start+(target-start)*t
                R=core+rad*.969
                w=r0+(R-r0)*ss(.039,.571,t)
                path.append(q(u0+w*cos(angle0),b*(1+.034*t),(d0+w*sin(angle0))/slender))
        if bar:
            # 指根保持在掌上。沿木担或伞柄的横截面转过手指能到的弧长，指腹朝圆心。
            radius,u0,d0=bar
            path=[]
            start=atan2(-.002*slender-d0,top-u0)
            r0=hypot(top-u0,d0+.002*slender)
            turn=(length-.003)/(radius+rad*.942)
            for t in joints:
                angle0=start+turn*t
                R=radius+rad*slender+(.00071 if radius>.03 else .00013)
                w=r0+(R-r0)*ss(.002,.478,t)
                path.append(q(u0+w*cos(angle0),b*(1+.06*t),(d0+w*sin(angle0))/slender))
        if pinch:
            h0=top
            reach=(.062,.076,.082,.078)[i]
            # 纸置于掌心内侧。四指末节展平，拇指从另一面贴合。
            path=[q(h0+reach*t,b*(1+.129*t),d)for t,d in zip(joints,[-.002,.0004,.0035,.009,.015,.022,.0267,.0303,.032,.034,.0343])]
            if a.high:
                # 纸面约束保留，食指和中指略有错位，沿折线自然拢指。
                lo=(.0026,-.0001,-.00113,-.00192)[i]
                spread=(.0036,.00132,.00032,-.00136)[i]
                fan=(.0029,.0012,.00013,-.00086)[i]
                short=(.0068,.004,.0008,.00183)[i]
                for r,t in enumerate(joints):
                    shift=lo*ss(.0,.91,t)+spread*ss(.29,1,t)+fan*ss(.52,1,t)
                    shift+=.00126*sin(pi*t)*s+.00165*(t**2)*s
                    path[r]=add(path[r],add(m(across,shift),m(along,-short*ss(.21,1,t))))
        digit(path,[rad*f for f in thick],m(curl,-1))
    points=[(.019,.016,.005),(.034,.023,.008),(.05,.033,.013),(.063,.043,.017),(.077,.052,.022),(.085,.056,.025),(.096,.059,.028),(.106,.059,.03),(.115,.056,.031),(.119,.053,.03),(.121,.05,.03)]
    if loose:
        points=[(.019,.016,.005),(.034,.023,.008),(.05,.033,.013),(.063,.043,.017),(.074,.049,.022),(.083,.051,.025),(.092,.052,.028),(.101,.052,.031),(.111,.051,.035),(.116,.050,.037),(.12,.049,.038)]
    if grip:points=[(h-.026*ss(.061,.12,h),w-.041*ss(.063,.12,h),d+.039*ss(.053,.113,h)) for h,w,d in points]
    if grip and a.iscrowd:
        points=[(.018,.016,.006),(.029,.026,.012),(.037,.034,.017),(.044,.043,.024),(.049,.052,.036),(.051,.056,.048),(.054,.055,.061),(.063,.051,.071),(.075,.044,.079),(.084,.035,.08),(.089,.03,.078)]
    if bar:
        radius,u0,d0=bar
        points=[(.019,.016,.005),(.03,.026,.01),(.036,.036,.017),(.039,.044,.023)]
        for j,(dv,ww,rr) in enumerate(zip((-.57,-.274,.032,.328,.583,.758,.869),(.052,.057,.059,.056,.052,.047,.043),(.0138,.013,.0129,.0118,.009,.006,.002))):
            angle=pi-dv
            d=radius+.0144-.004*ss(.81,1,j/6)
            points.append((u0+d*cos(angle),ww,(d0+d*sin(angle))/slender))
        if radius<.03:
            points=[(.018,.016,.006),(.028,.025,.011),(.034,.034,.017),(.039,.044,.023),(.041,.052,.031),(.041,.056,.043),(.043,.059,.056),(.05,.055,.068),(.061,.05,.077),(.069,.044,.079),(.075,.038,.079)]
    if fitted:points=[(.019,.014,.005),(.028,.026,.009),(.043,.038,.017),(.053,.047,.029),(.061,.052,.044),(.069,.05,.057),(.08,.043,.069),(.091,.033,.078),(.102,.023,.079),(.109,.017,.077),(.112,.014,.074)]
    if serving:points=[(.019,.016,.006),(.031,.021,.008),(.044,.034,.011),(.052,.043,.019),(.062,.053,.021),(.071,.062,.023),(.081,.069,.022),(.088,.075,.023),(.098,.079,.025),(.105,.081,.027),(.11,.081,.028)]
    if pinch:points=[(.018,.015,.004),(.029,.025,.01),(.044,.035,.019),(.054,.043,.031),(.063,.048,.043),(.073,.042,.056),(.083,.038,.063),(.097,.03,.065),(.108,.024,.064),(.116,.02,.06),(.12,.018,.057)]
    digit([q(*pt)for pt in points],[f*slender for f in (.015,.019,.0187,.015,.0138,.013,.0129,.0118,.009,.006,.002)],unit(add(across,m(curl,-.14))),True)
    shell.finish()
    if grip and a.idx==0:
        # 松手、收指逐点对应。只有握铃的右手切换形态，其余手势保持独立。
        pose=Actor(0,a.high)
        palm0=hand(pose,s,c,False,armwrap,slot,slender,work)
        first=start_palm
        g.keys['拢指提铃']=np.array(g.verts,dtype='f')
        g.verts[first:]=palm0.verts[first:]
        g.fingers=palm0.fingers
        if a.high:
            for k in range(-15,0):
                label,parent,_,_=a.extra[k]
                a.extra[k]=(label,parent,*pose.extra[k][2:])
    return g
