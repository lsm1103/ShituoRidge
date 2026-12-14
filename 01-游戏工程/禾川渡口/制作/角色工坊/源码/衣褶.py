"""短褂的右衽、碎褶与缀片。高模用。色差取自每一块实物布料。"""
from 作坊 import *
def collar(a,g,mat,main,inside,edge,at,slot):
    # 内侧窄领藏在纵向斜襟下，锁骨下方露两指宽旧麻。
    rng=random.Random(9420+a.idx*21+slot)
    r=rng.uniform
    tone=mix(main,inside,.42)
    if a.idx==0:tone=mix(main,'484444',.61)
    # 里襟从右肩下穿，外襟连续跨过胸口直达右腰。
    for side in (1,-1):
        outside=side<0
        path=[(.069,1.422,-.059,.052),(.086,1.451,-.012,.053),(.091,1.436,.074,.061),(.074,1.401,.119,.066),(.047,1.354,.154,.061),(.015,1.319,.168,.062),(-.022,1.281,.169,.064),(-.063,1.246,.156,.064)]
        if outside:
            path+= [(-.102,1.201,.138,.062),(-.139,1.157,.121,.069),(-.15,1.112,.087,.061),(-.145,1.061,.03,.043)]
        else:path=[(x,y,z-.007*v/len(path),w*.773) for v,(x,y,z,w) in enumerate(path[:-1])]
        lines=crv([(x*side,y,z,w) for x,y,z,w in path],8)
        def front(u,v,off=0.):
            i=round(v*(len(lines)-1))
            x,y,z,w=lines[i]
            tangent=unit(sub(lines[min(i+1,len(lines)-1)][:3],lines[max(0,i-1)][:3]))
            n=unit((side*(.711*(1-ss(.16,.35,v))-.619*ss(.669,.99,v)),.62*(1-ss(.141,.321,v)),-.22+ss(.04,.22,v)))
            transverse=m(unit(cross(tangent,n)),side)
            p=add((x,y,z),m(transverse,w*(u-.5)))
            h=.004*sin(pi*u)-.00244*cos(12*u+v*12)+.0016*sin(9*u-v*35)+.0061*ss(.01,.15,v)+.00117*sin(93*v+u*7)
            return add(p,m(n,h+off))
        g.grid(mat,27,len(lines)-1,front,lambda u,v:tint(tone,.73+.209*sin(u*pi)+.101*sin(11*u+v*21)+.056*cos(31*u-17*v)),(.33,2.713),not outside)
        if a.idx in (1,3,8,15,16,17):
            # 开领的外沿往锁骨回折。物理厚度和暗衬在四分之三侧面也能看到。
            for u in (0.,1.):
                def seam(v,t):
                    x,y,z=front(u,v)
                    return lerp((x,y,z),(x*.81,min(1.389,y-.046),.022+.55*(z-.022)),t)
                g.grid(mat,len(lines)-1,5,seam,lambda v,t:tint(tone,.689+.118*cos(pi*t)),(2.12,.242),bool(u)==outside)
        for j,u in enumerate((.001,.043,.919,.992)):
            g.tube('Linen',[front(u,t,.00066) for t in np.linspace(0,1,len(lines))],.00132 if j in (1,2) else .00207,mix(tone,edge,.182 if j!=2 else .384),5)
        for j in range(62 if outside else 36):
            v=(j+r(.13,.42))/(62 if outside else 36)
            u=r(.858,.886)
            g.tube('Linen',[front(u,v),front(u+.004,v+.003,.0013),front(u+.006,v+.012)],.00065,tint(edge,r(.653,1.051)),4)
        for j in range(58):
            u=r(.012,.084);v=r(.11,.95)
            p=front(u,v)
            g.strand('Linen',[p,add(p,(r(-.004,.005),r(-.004,.003),.002)),add(p,(r(-.009,.003),r(-.009,.006),.0003))],.00038,tint(edge,r(.61,.93)),3,2)
    # 短褂沿胸围缝合暗褶。
    for side in (-1,1):
        for j in range(3):
            def line(u,v):
                b=-1.571+side*(.41+.144*j+.079*(u-.5)+.133*sin(v*3+j+side)+.286*v)
                return at(b,.151+v*.381,.0047*sin(pi*u)*sin(pi*v)+.001)
            g.grid(mat,6,32,line,lambda u,v:tint(main,.757+.199*sin(pi*u)+.085*cos(21*v)),(.14,.79))
def patchwork(g,point,shade,thread,seed,center,span,rot=0.):
    r=random.Random(seed).uniform
    cx,cy=center;dx,dy=span
    def patch(u,v,e=0):
        x=u-.5;y=v-.5
        x+=.02*sin(v*23)+.012*cos(45*u+v*11)
        y+=.01*sin(53*u+v*3)+.011*cos(22*u)
        return point(cx+dx*(x*cos(rot)-y*sin(rot)),cy+dy*(y*cos(rot)+x*sin(rot)),.0023+e+.0014*sin(17*u+v*7)*sin(pi*u)*sin(v*pi))
    g.grid('Linen',24,15,patch,lambda u,v:tint(shade,.71+.26*sin(pi*u)+.084*sin(19*u+3*v)),(.54,.39))
    for i in (0,1):
        for k in (0,1):
            def rim(t,s=0,h=0):return patch(i+s,t,h) if k else patch(t,i+s,h)
            g.tube('Linen',[rim(v) for v in np.linspace(0,1,24)],.001,tint(shade,.81),4)
            for j in range(16):
                t=(j+r(.061,.916))/16;size0=r(.042,.099)
                p,q=rim(t,-size0),rim(t+r(-.047,.045),size0)
                g.tube('Linen',[p,rim(t,0,.0023),q],r(.00044,.00088),tint(thread,r(.71,1.24)),4)
                if j%2==0:g.strand('Linen',[p,add(p,(.002,-.005,.002)),add(p,(r(-.006,.004),r(-.012,-.004),.003))],.00053,tint(thread,.891),3,2)
def legpatch(g,s,point,col):
    def on(u,v,disp):
        x,y,z=point(u,v)
        return x+s*disp*cos(u*tau),y,z-disp*sin(u*tau)
    patchwork(g,on,mix(col,'524541',.68),'bea887',113+s,(.836 if s==1 else .724,.571 if s==1 else .588),(.192,.077),s*.21)
    patchwork(g,on,mix(col,'87745d',.427),'aa896a',151+s,(.681 if s>0 else .908,.463 if s>0 else .671),(.108,.061),s*.05)
def belt(a,g,c,edge,side):
    r=random.Random(221+a.idx).uniform
    for i in range(5):
        def bind(u,v,off=0):
            b=tau*u
            w=.189+.0021*i+.00471*sin(6*b+1.31)+.0026*cos(13*b)+.0044*sin(pi*v)+off
            angle=.024*cos(b+.41*i)+.011*sin(b*3+1.36*i)+.0053*sin(b*6+i*.147)
            y=1.007+i*.0138+v*.039+angle+.0027*sin(u*31-v*6)
            return (w*cos(b),y,.018-(w-.035)*sin(b))
        g.grid('Linen',97,11,bind,lambda u,v:tint(c,.79+.178*sin(pi*v)+.083*sin(12*u*tau+3*v)+.099*cos(3*tau*u+i)),(3,.25))
        g.tube('Linen',[bind(u,.935,.00061) for u in np.linspace(0,1,97)],.0018,mix(edge,c,.635),5,True)
    g.weight(0,lambda x,y,z:torso_weight(y))
    g.bone=1
    x0=side*(.056 if a.idx==0 else .126)
    def loc(i,b,v):
        p=x0+side*((i-1)*.018+.022*sin(4*v+1.4*i)+(.023 if i==1 else -.008)*v)
        y=1.044-(.302+i*.052)*v+.012*cos(3*b)*v**5
        z=.181+.012*sin(v*6+1.861*i)+.014*cos(2*v)+.008*i
        return (p+b*.034*(1-.23*v)+.003*cos(11*b+v*13),y,z+.006*sin(5*b+6*v)+b*.006)
    for i in (0,1):
        st=len(g.verts)
        hue=mix(c,'353739' if a.idx==1 else '5e5042',.37)
        g.grid('Linen',24,50,lambda u,v:loc(i,2*u-1,v),lambda u,v:tint(hue,.878+.168*sin(u*13+v*7)+.082*cos(19*u-v*2)),(.33,1.73))
        for b in (-1,1):g.tube('Linen',[loc(i,b,v) for v in np.linspace(0,1,46)],.00167,mix(c,edge,.53),5)
        for j in range(63):
            b=r(-.99,.99)
            root=loc(i,b,.99);end=add(root,(r(-.013,.013),-r(.004,.023),r(-.008,.011)))
            g.strand('Linen',[root,loc(i,b,1),end],.00064,mix(c,edge,r(.17,.81)),3,1)
        g.weight(st,lambda x,y,z:skinweight(11 if side<0 else 20,1,(y-.875)/.162))
    for j in range(7):
        pts=[(x0-.052,1.081,.162),(x0-.036,1.043+.002*j,.192),(x0+.009,1.024+.004*j,.236),(x0+.036,1.03+.007*j,.217),(x0+.045,1.072,.164)]
        g.arc('Linen',pts,.009,tint(c,.664+.457*sin(j*.504)),8,4)
    for j in range(3):
        pts=[(x0+.041,1.073,.177),(x0+.024,1.047+.005*j,.211),(x0-.018,1.046+.005*j,.248),(x0-.049,1.021,.204),(x0-.041,1.016,.169)]
        g.arc('Linen',pts,.0066,tint(edge,.441+.34*sin(j+1)),7,4)
def weave(g,top,sole,base,s):
    # 鞋帮沿楦面穿经纬，线在每次交点轮流压上、潜下，斜编束脚。
    r=random.Random(351+s).uniform
    def at(u,v,h):
        return add(top(u,v),(-h*cos(pi*u),h*sin(pi*u),h*ss(.78,.99,v)))
    for i in range(23):
        p=(i+.5)/23
        path=[]
        for t in np.linspace(0,1,69):
            v=.373+.590*t
            u=p+.016*sin(9*v+2*p)+.009*s*t
            path.append(at(u,v,.0054+.0023*cos(pi*(v-.418)/.0395+i*pi)))
        g.tube('Straw',path,r(.00161,.00243),tint(base,r(.83,1.43)),5)
    for i in range(15):
        v=.418+i*.0395
        path=[at(u,v+.004*sin(u*9+i),.0042-.0024*cos(pi*(u*23-.5+i))) for u in np.linspace(0,1,69)]
        g.tube('Straw',path,r(.00164,.00238),tint(base,r(.7,1.22)),4)
    for d in (-1,1):
        for j in (-1,1):
            path=[]
            for t in np.linspace(0,1,95):
                u=.5+d*(.4-.79*t)+j*.008*cos(67*t)
                v=.449+.24*t
                path.append(at(u,v,.0103+j*.0018*sin(67*t)))
            g.tube('Cord',path,.0026,tint(base,1.17+j*.15),5)
    for j in range(162):
        t=(j+r(0,1))/162
        p=add(sole(t,1),(.0035*cos(t*tau),.008+r(-.002,.003),-.004*sin(t*tau)))
        q=add(p,(r(-.004,.004),r(-.004,.006),r(-.007,.007)))
        g.strand('Straw',[p,q,add(q,(r(-.003,.005),r(-.003,.004),r(-.004,.004)))],.00062,tint(base,r(.8,1.64)),3,1)
