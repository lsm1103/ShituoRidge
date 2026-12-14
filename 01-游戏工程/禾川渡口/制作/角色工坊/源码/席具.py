"""托物姿势取两掌上缘，按实测高度落下碗底。杯足和提梁沿指腹的局部轴放置。"""
from 袍服 import *
def serve(a,c='996344',width=.974,reach=0):
    a.serving=True
    for s in (-1,1):
        if a.idx==13:
            joint(a,s,(s*.356,1.141,.234),(s*.23,1.08,.469),(-.706*s,0,.708),(0,1,0),(s*.241,1.327,.077))
        else:joint(a,s,(s*(.274+reach),1.135,.109),(s*(.161+reach),1.129,.33),(-.697*s,0,.715),(0,1,0))
    arms(a,c,width)
    y=0;z=anchor(a,1)[2]+.018
    # 两手掌根处工作在同一高度，陶碗的圈足避让拇指。
    for g in a.parts:
        if '前臂与手' not in g.name:continue
        s=1 if g.name.startswith('右') else -1
        M=a.pose[19 if s>0 else 10]
        p=np.asarray(g.verts);q=p@M[:3,:3].T+M[:3,3]
        x,h,d=q.T
        y=max(y,h[(abs(x)<.219)&(d>z-.105)].max())
    return 0,float(y)+.00034,z
def bowl(g,p,r=.141,h=.102,c='b6986f',rim='684533',mat='Gloss',chip=False,water=False,foot=.67):
    x,y,z=p
    profile=crv([(0,.006),(.0,foot),(.04,foot+.017),(.119,foot-.033),(.176,foot+.031),(.547,.874),(.894,.968),(.997,1),(.994,.941),(.878,.921),(.561,.813),(.26,.639),(.251,.008)],4)
    def surf(u,v,e=0):
        l,w=interp(profile,v)
        t=tau*u
        f=(.186*bump(modangle(t-.234),.074,.13)+.097*bump(modangle(t-.208),-.16,.071))*ss(.41,.572,v)*ss(.717,.647,v) if chip else 0
        return (x+(w*r+e)*sin(t),y+(l-f)*h,z+(w*r+e)*cos(t))
    g.grid(mat,122,len(profile)-1,surf,lambda u,v:tint(c,.945+.05*cos(14*tau*u+8*v)+.046*cos(37*tau*u-6*v)),(2.361,1.064))
    for k in (.12,.52,.578):g.tube(mat,[surf(j/122,k,.00031) for j in range(123)],.0027,rim,6,True)
    if chip:
        for i in range(3):
            u=(.012,.452,.823)[i]
            g.tube('Onyx',[surf(u+.0072*sin(t*23)+.0021*sin(47*t),.571-.27*t,.00081) for t in np.linspace(0,1,24)],.00076,tint(rim,.763),4)
    else:
        for j in range(27):
            g.arc('Gold',[surf((j+t)/27,.376+.062*cos(t*tau),.0023)for t in np.linspace(0,1,14)],.00231,tint(rim,1.22),5,1)
    if water:
        g.ball('Gloss',(x,y+h*.798,z),(.904*r,.003,.904*r),'728284',54,11)
        g.hoop('Gloss',(x+.021,y+h*.801,z-.008),r*.452,Y,.00132,'9aaba6',42)
def plate(g,p,rad=.195,c='593d29'):
    x,y,z=p
    q=crv([(.001,.0),(.981,.0),(1,.006),(.99,.029),(.968,.033),(.938,.019),(.92,.011),(.001,.012)],3)
    g.loft('Wood',[(x,y+h,z,r*rad,r*rad)for r,h in q],c,78)
    for i in range(2):g.hoop('Copper',(x,y+.01+.016*i,z),rad*.997,Y,.00188,'bb8a4a',73)
def talisman(a,slot,pos,c='b0854e',w=.034,short=False):
    g=a.part('通行腰牌 · 铜钉与穗线',1,slot)
    x,y,z=pos
    g.arc('Cord',[(x-.008,y,z),(x-.013,y-.048,z+.016),(x+.013,y-.044,z+.018),(x+.011,y,z)],.00283,'7a3a24')
    g.arc('Cord',[(x-.008,y,z),(x-.008,y+.014,z-.023),(x+.007,y+.013,z-.045),(x+.011,y,z)],.00376,'7a3a24')
    y-=.106;z+=.024
    g.hoop('Gold',(x,y+.051,z),.013,Z,.0031,c)
    g.box('Copper',(x,y,z),(2*w,.096,.009),c)
    for t in (.86,.724):
        g.tube('Gold',[(x+w*t*i,y+.049*t*j,z+.005)for i,j in [(1,1),(-1,1),(-1,-1),(1,-1),(1,1)]],.00167,tint(c,1.32),6)
    g.hoop('Gold',(x,y,z+.007),w*.626,Z,.00283,tint(c,1.12),29)
    for s in (-1,1):
        g.tube('Gold',[(x-w*.231*s,y+w*.316,z+.008),(x+w*.147*s,y,z+.008),(x-w*.231*s,y-w*.31,z+.008)],.00352,c,6)
    if not short:
        g.ball('Gloss',(x,y-.054,z),(.011,.013,.012),'80382a')
        for j in range(24):
            h=a.r(-.009,.009)
            g.strand('Cord',[(x,y-.049,z),(x+h,y-.066,z+h),(x+.021+h*1.56,y-a.r(.122,.159),z+.013)],.00194,tint('874126',a.r(.57,1.22)),3,4)
def teapot(a,s,slot,shade,large=False):
    g=a.part('酒壶 · 陶胎与提梁',19,slot)
    p=anchor(a,s)
    v=bar(a,s)
    u=unit(cross(Y,v))
    A,B=clasp(a,s,g,.0093,'74472e',.086,'Wood')
    x,y,z=add(p,(.0,-.262,.026))
    ratio=1.064 if large else .88
    for q in (A,B):
        ray=unit(sub(q,p));side=unit((ray[0],0,ray[2]))
        end=add((x,y+.019,z),m(side,.113*ratio))
        g.arc('Wood',[q,add(q,m(side,.028)),add(end,(.0,.089,.0)),end],.0067,'73482b',8,5)
        g.hoop('Copper',end,.0134,u,.00488,'b58452',19)
    model=crv([(-.124,.001),(-.12,.064),(-.098,.093),(-.031,.117),(.024,.111),(.062,.084),(.073,.048),(.093,.046),(.098,.058),(.102,.058),(.108,.038),(.113,.005)],5)
    g.loft('Gloss',[(x,y+d*ratio,z,r*ratio,r*ratio)for d,r in model],shade,59)
    for k in (-.098,.062,.102):
        g.hoop('Gold',(x,y+k*ratio,z),ratio*(.094 if k<0 else .085 if k<.08 else .061),Y,.0034,'be8c48',32)
    g.ball('Wood',(x,y+.12*ratio,z),(.019,.015,.019),'945427')
    for k in range(14):
        b=tau*k/14
        pts=[(x+(r+.002)*ratio*sin(b+t*.012),y+d*ratio,z+(r+.002)*ratio*cos(b+t*.012)) for t,(d,r) in enumerate(model[4:27])]
        g.tube('Cord',pts,.00286,'856342',5)
    bound(g,a,s)
def cup(a,s,slot,c,gold):
    """厚足杯持在杯茎上。指节两端分别给足托和盏底留空间。"""
    g=a.part('酒盏 · 花足与錾边',19,slot)
    p=anchor(a,s)
    axis=bar(a,s)
    X0=unit(cross(axis,Z));Z0=unit(cross(X0,axis))
    path=crv([(-.087,.001),(-.084,.062),(-.078,.066),(-.072,.049),(-.066,.022),(-.056,.012),(.057,.011),(.067,.027),(.079,.061),(.095,.081),(.144,.099),(.172,.104),(.176,.102),(.172,.097),(.158,.096),(.122,.085),(.092,.056),(.084,.003)],4)
    def f(u,v,delta=0):
        y,r=interp(path,v);b=u*tau
        y+=.019*(1 if y>0 else -1)*ss(.021,.055,abs(y))
        if -.076<y<.076:r=.01104
        return add(p,add(m(axis,y),add(m(X0,(r+delta)*sin(b)),m(Z0,(r+delta)*cos(b)))))
    g.grid('Gold' if a.idx!=12 else 'Gloss',67,len(path)-1,f,lambda u,v:tint(mix(gold,c,ss(.424,.53,v)),.906+.082*cos(u*tau*17+7*v)))
    for v in (.122,.51,.659,.698):ring(g,f,v,.00276,gold,'Gold')
    for k in range(22):
        g.arc('Gold',[f((k+t)/22,.544+.055*sin(t*pi)**2,.0017)for t in np.linspace(0,1,12)],.00183,gold,5,1)
    bound(g,a,s)
