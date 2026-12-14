"""工坊的高模手臂。固定掌骨和指腹接物位置，尺寸均按米计。"""
from 作坊 import *

def relief(actor):
    # 筋腱和指骨凹凸随体型、年龄变化。
    return {0:1.07,1:1.1,2:1.37,3:.95,4:1.12,5:.52,6:1.,7:1.35,8:.96,10:.81,12:.76,13:.79}.get(actor.idx,.89)

def fore_shape(t,b,arm):
    # 桡侧长肌腹从肘外侧绕向拇指。尺侧顺肘尖向腕骨收细，肌腱在腕上汇聚。
    def at(phi,spread):return bump(modangle(b-phi),0,spread)
    ridge=at(-.13-1.23*t,.57)*bump(t,.235,.32)
    extensor=at(-1.37-.73*t,.73)*bump(t,.31,.305)
    pronator=at(.58+.97*t,.85)*bump(t,.226,.272)
    ulna=at(-2.97+.38*t,.23)*bump(t,.49,.473)
    planar=at(-2.39+.29*t,.51)*bump(t,.395,.316)
    tendons=sum(at(phi+.48*(.84-t),.157) for phi in (-.817,-1.317,-1.926))
    return ((ridge*.0053+extensor*.00289+pronator*.0041-planar*.00303+ulna*.00166)*arm
        -.00632*ss(-.053,.43,t)+.0019*tendons*bump(t,.668,.315)*arm
        -.00132*bump(t,.052,.024)*at(.98,.943)-.00168*bump(t,.047,.101))

def artery(t,b,arm):
    p0=-.43-.67*t+.155*sin(11*t+.64)+.031*sin(39*t)
    p1=-2.25+.397*t+.15*cos(14*t-.753)+.022*sin(48*t)
    nodes=0.
    for phi,lo,hi in ((p0,.244,.752),(p1,.27,.738),(p1+1.63*(t-.527),.515,.86),(p0-.68*sin(5*(t-.43)),.371,.588)):
        nodes+=bump(modangle(b-phi),0,.099)*ss(lo-.043,lo+.081,t)*ss(hi+.062,hi-.019,t)
    return .00115*min(1,nodes)*arm

def arm_color(c,u,v,arm):
    b=tau*u;t=v*1.145-.166
    shade=.913-.227*ss(.267,0,v)+.034*cos(3*b+3*v)+.034*sin(7*b+11*t)
    # 外侧在日光下晒得更深，腕骨处偏暖。浅青的静脉埋在皮肤下面。
    shade+=.054*sin(b)+.019*cos(11*b-31*t)+.016*sin(24*b-7*t)
    base=tint(c,shade)
    warm=bump(t,.118,.117)+bump(t,.869,.07)
    base=mix(base,'a4553b',warm*.153)
    shadevein=artery(t,b,arm)/.00117
    return mix(base,'384943',.118*shadevein)

def loosen(pts,tops,i,b,length,q):
    # 四个掌指关节呈弧形，无名指、小指向掌心收拢。空掌时近节伸直，中节和末节各自屈曲。
    path=[]
    phi0=(.239,.192,.152,.097)[i]
    phi1=(.772,.646,.548,.407)[i]
    phi2=(.548,.412,.338,.311)[i]
    z=-.002;h=tops
    for j,t in enumerate(pts):
        t0=pts[max(0,j-1)];f=(t+t0)*.5
        phi=phi0+phi1*ss(.192,.575,f)+phi2*ss(.548,.881,f)
        h+=length*(t-t0)*cos(phi);z+=length*(t-t0)*sin(phi)
        w=b*(1+.112*t-.081*t*t)+(.0010,.00032,-.00047,.00073)[i]*ss(.002,.64,t)
        path.append(q(h,w,z))
    return path

def touch(t,theta,thumb,finger,arm):
    # 指背、指腹、侧面的形状不同。关节上方加宽，近节和中节之间略微收细。
    back=max(0,cos(theta))
    pad=max(0,-cos(theta))
    side=sin(theta)**2
    streak=.0053*sin(3.04*theta+.74*finger)+.0037*cos(theta*1.77)
    joint1=bump(t,.304,.05)*int(not thumb)
    joint2=bump(t,.604,.051)
    fold=sum(bump(t-streak,x,.0097) for x in ((.556,.602,.64) if thumb else (.264,.303,.343,.568,.61,.64)))
    padfold=bump(t+streak,.317,.019)*int(not thumb)+bump(t+streak,.61,.019)
    padthick=(.94*bump(t,.413,.084)+bump(t,.746,.099))*pad
    taper=.00061*bump(t,.485,.089)+.00029*bump(t,.82,.105)
    knuckle=(joint1+.77*joint2)*(.00132*back+.00033*side)
    dent=fold*.000215*back**2+padfold*.00058*pad**2
    return (knuckle-dent-.00023*padthick-taper*(back+.45*side))*arm
def digit_tone(base,t,theta,thumb,arm):
    dorsal=max(0,cos(theta));pad=max(0,-cos(theta))
    joint=bump(t,.304,.058)*int(not thumb)+.73*bump(t,.607,.051)
    crease=.0069*sin(3*theta+.26)
    wrinkles=sum(bump(t-crease,x,.012) for x in ((.561,.606,.642) if thumb else (.265,.303,.343,.57,.609,.64)))
    return base*(.996-.066*joint-.143*wrinkles*dorsal**2*arm+.059*pad+.05*bump(t,.394,.064)*dorsal)
def hem(g,bracelet,s):
    # 露出肘下前臂。双层里布在袖口翻折，外缘有偏斜的磨损和毛边。
    for i in range(2):
        def rolled(u,v):
            b=tau*u
            h=.017+.082*i+.131*v+.024*sin(3*b+2*i)+.032*cos(b+.61*i)+.006*sin(17*b+i)*v**3
            f=.00116*sin(9*b+2*v)+.00114*sin(17*b-2*v)+.00152*sin(5*b-3*v)
            r=(.0108 if i==0 else .0056)+.00518*sin(pi*v)+f-.0032*ss(.829,1,v)
            return bracelet(h,b,r)
        linen='9f8466' if i==0 else 'b39a7f'
        g.grid('Linen',56,9,rolled,lambda u,v:tint(linen,.761+.215*sin(v*pi)+.062*sin(9*tau*u)),(.96,.18),s<0)
        g.tube('Linen',[rolled(t/62,.91) for t in range(63)],.00154,tint(linen,.796),5,True)
        if i:
            for z in range(47):
                u=z/47+.0036*sin(16*z)
                p=rolled(u,.975)
                g.strand('Linen',[p,rolled(u+.0007,1.04),add(rolled(u+.002,1.076),(.0008*s,-.00172-.0034*sin(15*z)**2,.0011))],.00029,tint(linen,.941+.217*sin(z)),3,2)
