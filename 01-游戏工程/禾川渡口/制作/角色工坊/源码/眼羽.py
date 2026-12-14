from 作坊 import *
def eyes(g,s,pos,facing=.41,rad=.024,h=.011,lid='6e4832',iris='b5722d',pupil='1c130c',slope=.11,age=0,cat=False):
    # 向内的横轴配合眼窝朝向。球面、角膜、内缘、上下眼皮和眼下多重皱纹共用眼裂曲线。
    n=unit((s*facing,.04,sqrt(max(.03,1-facing*facing))))
    ax=unit((-s*n[2],0,facing));up=unit(cross(ax,n));up=m(up,s)
    def p(x,y,d=0):
        return add(pos,add(m(ax,x*rad),add(m(up,(y-slope*x)*h),m(n,d*rad))))
    g.ball('Lid',p(0,0,-.44),(rad*1.52,1.985*h,rad*.84),mix('2d1c1a',lid,.46),31,16,(ax,up,n))
    def shape(u):
        x=(u-.5)*2
        f=sin(u*pi)**.724
        return x,f*(.91-.11*age),-.84*f
    def cornea(u,v):
        x,u1,u0=shape(u);y=u0+(u1-u0)*v
        return p(x,y,.118+.414*(1-x*x-.47*y*y))
    def pix(u,v):
        x,u1,u0=shape(u);y=u0+(u1-u0)*v
        x-=.065
        d=hypot(x,y*h/rad);t=atan2(y*h/rad,x)
        noise=.47+.23*sin(41*t+d*17)+.167*sin(71*t-d*4)+.24*cos(113*t)
        eye=mix('291e17',iris,(.423+.552*noise+.18*bump(d,.33,.064))*(1-.367*y))
        center=hypot(x*(1.945 if cat else 1),y*h/rad*(.74 if cat else 1))
        eye=mix(pupil,eye,ss(.146,.206,center))
        eye=mix(eye,'221619',ss(.434,.491,d))
        return tint(mix(eye,'9b866a',ss(.493,.57,d)),.992-.246*ss(.62,1,v))
    g.grid('Iris',57,26,cornea,pix)
    for k in [-1,1]:
        def rim(u,v):
            x,u1,u0=shape(u);y=u1 if k==1 else u0
            return p(x*(1+.412*v),y*(1+.262*v)+k*(.82*v),.127+.414*(1-x*x-.47*y*y)+.064*sin(pi*v)-.597*v*v)
        g.grid('Neck',44,12,rim,lambda u,v:mix('271816',lid,.45+.43*ss(.19,.73,v)))
        g.tube('Lid',[rim(u,0)for u in np.linspace(0,1,49)],[rad*(.012+.053*sin(pi*u)**.6)for u in np.linspace(0,1,49)],'241411',7)
        for j in range(age+1):
            co=mix('2e1b1a',lid,(.85 if k>0 else .79)-.047*j)
            g.tube('Neck',[add(rim(u,.39+.19*j),add(m(up,k*j*.00216),m(n,.002+j*.001))) for u in np.linspace(.0,1,35)],[.0006+rad*.073*sin(pi*u) for u in np.linspace(0,1,35)],co,6)
    g.ball('Glint',add(cornea(.544+s*.061,.721),m(n,.00072)),(rad*.067,rad*.058,rad*.048),'faf2ca',9,5)
    g.ball('Glint',add(cornea(.427,.29),m(n,.0008)),(rad*.034,)*3,'c09867',7,4)
    return p
def feather(g,start,mid,end,axis,w,c,base,rich=False,hue=None):
    """羽杆两侧卷起的羽片，外缘依序收尖。"""
    pts=crv([start,mid,end],9)
    def f(u,v):
        t=round(v*18)
        d=unit(sub(pts[min(18,t+1)],pts[max(0,t-1)]))
        n=unit(cross(d,axis));side=unit(cross(n,d))
        wing=(u-.5)*2
        gap=.157*bump(v,.72,.021)+.12*bump(v,.36,.024)+.144*bump(v,.611,.026) if wing>.0 else .153*bump(v,.661,.023)+.115*bump(v,.866,.023)
        width=w*max(.00011,sin(v*pi))**.593*(.768+.267*v-gap)
        return add(pts[t],add(m(side,wing*width),add(m(n,.247*w*wing*wing),m(d,.45*w*abs(wing)))))
    g.grid('Feather',7 if rich else 4,18 if rich else 9,f,lambda u,v:tint(mix(base,c,ss(.017,.96,v)),.93+.095*cos(26*v-2*abs(u-.5))+.056*cos(tau*u)),(.56,1.43))
    if rich:
        g.tube('Feather',[f(.5,v)for v in np.linspace(.01,.99,18)],np.linspace(.0021,.00039,18),hue or tint(c,.68),4)
        for s in (1,-1):
            for j in (7,11,13,16):
                g.strand('Feather',[f(.5+s*.204,j/18),f(.5+s*.478,(j+1)/18),f(.5+s*.571,(j+2)/18)],.00067,c,3,1)
def ruff(a,g,origin,radius,h,width,count,colors,back=True):
    r=a.r
    for k in range(count):
        t=k/count*tau+r(-.026,.026)
        side=(cos(t),0,-sin(t))
        if back and side[2]>.724:continue
        start=add(origin,add(m(side,radius*.692),m(Y,.013*sin(t*6))))
        mid=add(start,add(m(side,radius*r(.334,.637)),m(Y,r(.022,.097))))
        end=add(start,add(m(side,radius*r(.598,1.175)),m(Y,h*r(.435,1.061))))
        c=mix(*colors,r(.015,1))
        feather(g,start,mid,end,(sin(t),0,cos(t)),width*r(.696,1.18),c,tint(c,.498),k%3==2)
def beak(g,profile,base='594230',tip='c8995d',shade='231a16',ridge=True):
    path=crv(profile,8)
    def shell(u,v,off=0):
        x,y,z,w,h=interp(path,v);t=u*pi
        return (x+(w+off)*cos(t),y+(h+off)*sin(t)**.723-.043*h*sin(3*t)+.0015*sin(11*t+8*v),z+.0011*sin(7*t+v*21))
    def lower(u,v):
        x,y,z,w,h=interp(path,v);t=u*pi
        return (x+.949*w*cos(t),y-.003-(h*.538+.0021)*sin(t)**.77,z-.006*sin(pi*v))
    def tone(u,v):
        b=sin(u*pi)
        return tint(mix(base,tip,ss(.0,.592,v)*(.441+.473*b)),(.842+.146*b+.063*sin(29*u+11*v)+.048*cos(48*u-17*v)+.065*sin(111*u+6*v))*(1-.611*ss(.741,.986,v)))
    g.grid('Horn',55,73,shell,tone,(1,2.11))
    g.grid('Horn',47,74,lower,lambda u,v:tint(tone(u,v),.674),(1,2.16))
    for u in (0,1):
        g.grid('Mouth',3,61,lambda x,v:lerp(shell(u,v),lower(u,v),x),'261819')
        g.tube('Mouth',[shell(u,v)for v in np.linspace(.018,.975,51)],.0023,shade,6)
        if ridge:
            for j in [1,2,4]:
                t=(.032*j if not u else 1-.032*j)
                g.tube('Horn',[shell(t,v,.00067) for v in np.linspace(.0,.861,47)],.0028 if j==2 else .0016,tint(tone(t,.3),.957),6)
    for s in (-1,1):
        u=.218 if s>0 else .782
        p=shell(u,.238,.0019);n=unit((s*.818,.522,.206));y=unit(cross(Z,n));ax=unit(cross(n,y))
        g.ball('Mouth',p,(.015,.008,.002),'271b16',19,10,(ax,y,n))
        g.tube('Horn',[add(p,add(m(ax,.016*cos(t)),m(y,.0087*sin(t))))for t in np.linspace(0,tau,26)],.00228,tint(tone(u,.261),1.29),6,True)
    return shell
def claws(a,g,center,s,skin='70513b',color0='34261f',count=3):
    x,y,z=center
    g.ball('Horn',(x,.067,z),(.06,.049,.076),skin,22,13)
    for i in range(count+1):
        side=(i-(count-1)/2)*.862*s
        d=(sin(side),0,cos(side)) if i<count else (-s*.372,0,-.963)
        start=add((x,.066,z),m(d,.023))
        length=.189-.025*abs(side) if i<count else .103
        mid=add((x,.042,z),m(d,length*.47));end=add((x,.029,z),m(d,length*.865))
        g.tube('Horn',crv([start,mid,end],5),np.linspace(.027,.0156,11),skin,13)
        for k in range(8):
            t=(k+.31)/8;u=lerp(start,end,t)
            g.hoop('Horn',u,.026-.011*t,d,.0036,tint(skin,1.154+.17*sin(k)),13)
        g.ball('Horn',end,(.019,.019,.019),skin,14,9)
        tip=add((x,.003,z),m(d,length+.03))
        bend=add((x,.03,z),m(d,length+.016))
        g.tube('Horn',crv([end,bend,tip],5),[.017,.016,.014,.012,.011,.009,.007,.006,.004,.002,.0002],color0,11)
    return g
