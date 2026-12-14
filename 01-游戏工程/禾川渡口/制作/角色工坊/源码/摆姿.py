"""把几个明确的姿势转换为统一骨架的参考矩阵。所有尺寸以米计。"""
from 作坊 import *
from 手臂 import hand

def triad(forward,inside):
    u=np.asarray(unit(forward));n=np.asarray(unit(cross(forward,inside)))
    v=np.cross(n,u)
    return np.stack((u,v,n),1)

def place(start,vec,up,dst,point,normal):
    mat=np.eye(4)
    mat[:3,:3]=triad(point,normal)@triad(vec,up).T
    mat[:3,3]=np.asarray(dst)-mat[:3,:3]@start
    return mat
def transfer(mat,p):
    return tuple(mat[:3,:3]@p+mat[:3,3])

def joint(a,s,elbow,wrist,aim,palm,shoulder=None):
    j=8 if s<0 else 17
    if not hasattr(a,'pose'):a.pose={};a.arms={}
    start=(.1919*s,1.3596,.0112);mid=(s*.3566,1.172,.0104);end=(s*.486,1.0495,.193)
    if shoulder==None:shoulder=start
    direct=unit(sub(elbow,shoulder));bend=unit(sub(wrist,elbow))
    elbow=add(shoulder,m(direct,size(sub(mid,start))))
    wrist=add(elbow,m(bend,size(sub(end,mid))))
    fore=unit((s*.2835,-.6073,.7422));across=unit((-.6321*s,.4637,.6208));curl=unit((-.721*s,-.645,-.2524))
    # 手腕连续转向。抬起手提物时避免手背与小臂折成直角。
    flex=acos(clamp(dot(unit(aim),bend),-1,1))
    if flex>radians(31):
        a1=radians(31)
        aim=add(m(bend,cos(a1)),m(unit(sub(unit(aim),m(bend,cos(flex)))),sin(a1)))
    hand_matrix=place(end,fore,curl,wrist,aim,palm)
    a.pose[j]=place(start,sub(mid,start),Z,shoulder,direct,Z if abs(direct[2])<.9 else Y)
    # 前臂的旋前与旋后由掌的横轴决定，腕口不反拧。
    across2=tuple(hand_matrix[:3,:3]@across)
    if abs(dot(bend,across2))>.892:
        across2=unit(add(across2,m(add(m(X,-s),Z),.51)))
    a.pose[j+1]=place(mid,sub(end,mid),across,elbow,bend,across2)
    a.pose[j+2]=hand_matrix
    if s==1:a.pose[25]=hand_matrix
    def grip(t=.0865,w=0,d=.0335):
        return transfer(hand_matrix,add(end,add(m(fore,t),add(m(across,w),m(curl,d)))))
    a.arms[s]=(shoulder,elbow,wrist,grip)
    return a.arms[s]
def bound(g,a,s,region=2):
    """将按最终位置做的衣袖与手持物反变换到骨架绑定空间。"""
    g.bone=(8 if s<0 else 17)+region
    mat=np.linalg.inv(a.pose[g.bone])
    v=np.asarray(g.verts)
    g.verts=list(map(tuple,v@mat[:3,:3].T+mat[:3,3]))
    g.weights=[((g.bone,0,0,0),(1.,0.,0.,0.))]*len(v)
    return g
def arms(a,c='ae7856',width=1,holds=(),wrap=(),stain=None):
    for s in (-1,1):
        if not hasattr(a,'arms') or s not in a.arms:joint(a,s,(s*.267,1.123,.021),(s*.282,.888,.094),(-.13*s,-1,.195),(-1*s,0,-.08))
        a.handgrip=s in holds
        g=hand(a,s,c,grip=s in holds,armwrap=s in wrap,slender=width)
        if stain and s==1:
            for st,en,joints in g.fingers[3:]:
                for k in range(st,en):
                    q=ss(.042,.006,size(sub(g.verts[k],joints[-2])))
                    g.col[k]=(*mix(g.col[k],stain,.926*q),255)
    a.handgrip=False

def anchor(a,s,t=.0865,w=0,d=.0335):
    return a.arms[s][3](t,w,d)
def bar(a,s):
    return unit(sub(anchor(a,s,w=.05),anchor(a,s)))
def clasp(a,s,prop,r=.008,c='714323',ext=.044,mat='Wood',center=None):
    p=center or anchor(a,s)
    axis=bar(a,s)
    start=add(p,m(axis,-ext));end=add(p,m(axis,ext))
    # 在四指下方增加一段缠线的握持粗度，握处半径贴近指腹，两端保留原杆径。
    grip=max(.01104,r)
    prop.tube(mat,[start,add(p,m(axis,-.056)),add(p,m(axis,-.038)),add(p,m(axis,.038)),add(p,m(axis,.056)),end],[r,r,grip,grip,r,r],c,18,cap=True)
    return start,end

def settle(a,body,g):
    g.weight(0,lambda x,y,z:torso_weight(y))
    return g
def hanging(a,s,slot,colors,slack=.06,width=.085,short=False,rich=True,edge=None):
    """单只广袖，肩片沿上臂，袖身沿前臂，内衬折回到袖口。"""
    shoulder,elbow,wrist,grip=a.arms[s]
    main,lining,trim=colors
    mat='Silk' if rich else 'Linen'
    r=a.r
    edge=edge or trim
    for k in range(1 if short else 2):
        g=a.part(('左' if s<0 else '右')+(' · 袖山' if k==0 else ' · 广袖'),8,slot)
        origin=(shoulder,elbow)[k];tip=(elbow,wrist)[k]
        d=unit(sub(tip,origin))
        n=unit(cross(m(X,s),d))
        up=unit(sub(Y,m(d,d[1]))) if abs(d[1])<.981 else Z
        side=unit(cross(up,d))
        def f(u,v,extra=0):
            b=u*tau
            if k==0:
                t=-.3+1.408*v
                p=lerp(origin,tip,t)
                vol=(.86+.253*sin(pi*.94*v)+.087*v)*width
                vol*=.003+.997*sqrt(max(0,1-clamp(-t/.30)**2))
                if short:vol*=1-.23*ss(.82,1,v)
                fall=(slack*(.27+.47*v) if not short else .022)*ss(.04,.49,v)
            else:
                t=-.27+1.147*v
                p=lerp(origin,tip,t)
                vol=width*(.994-.216*v+.121*sin(pi*v))
                fall=slack*(.69+.31*v)
                # 向袖尖逐渐收口，掌根前不延伸宽袖。
                p=add(p,m(d,-.026*v**3*(1+sin(b))))
            w=(.0041*sin(9*b+2*v)+.0031*sin(15*b-4*v)+.0028*sin(6*b-7*v)+.0058*sin(23*v+1.5*sin(b*3)))*ss(.04,.36,v)
            rad=vol+w+extra
            p=add(p,add(m(side,cos(b)*rad),m(up,sin(b)*rad)))
            p=add(p,m(Y,-fall*(1-sin(b))**1.63*.485))
            return p
        g.grid(mat,54,34,f,lambda u,v:tint(main,.882+.08*sin(7*tau*u+4*v)+.06*cos(12*tau*u-7*v)+.064*sin(17*v+4*tau*u)),(2.2,1.4))
        if not short:
            # 肘口弯折时，上下袖衔接处有一层向内收拢的里布，从侧面不会透出影棚。
            def hem(u,v):
                t=(1-v*.175) if k==0 else v*.193
                behind=add(elbow,m(d,.006 if k else -.006))
                return lerp(f(u,t),behind,ss(0,1,v))
            g.grid('Linen',54,9,hem,lambda u,v:tint(main,.917-.376*v),(1.34,.23))
        if not k and short or k==1:
            def turn(u,v):
                return f(u,.811+.196*v,.0045+.0054*sin(v*pi))
            g.grid(mat,54,9,turn,lambda u,v:tint(lining,.88+.16*sin(v*pi)),(2,.52))
            for h in (.074,.206,.79,.95):g.tube('Fleck' if rich else 'Linen',[turn(t/64,h) for t in range(65)],.0023,edge if h<.14 or h>.89 else trim,6,True)
            def inner(u,v):
                end=lerp(tip,origin,.086 if k==1 else .068)
                return lerp(turn(u,1),lerp(end,f(u,.83),.537 if k==1 else .401),v)
            g.grid('Linen',54,6,inner,lambda u,v:tint(lining,.7-.5*v))
            if not short:
                def lining_pt(u,v):
                    return lerp(inner(u,1),lerp(elbow,wrist,.418),v)
                g.grid('Linen',54,6,lining_pt,lambda u,v:tint(lining,.34-.292*v))
            if short:
                for j in range(3):
                    def wrap(u,v):
                        t=.746+.061*j+.109*v+.013*sin(tau*3*u+j)
                        return f(u,t,.009+.006*sin(pi*v))
                    g.grid('Linen',54,8,wrap,lambda u,v:tint(('8e765b','b7a182','cbb499')[j],.83+.14*sin(pi*v)+.047*sin(u*tau*14+6*v)),(1.73,.32))
                    g.tube('Linen',[wrap(u,.869) for u in np.linspace(0,1,61)],.00197,'835e46',5,True)
            if rich:
                for h in range(18):
                    g.arc('Fleck',[turn((h+.14)/18,.48),turn((h+.38)/18,.27),turn((h+.64)/18,.52),turn((h+.38)/18,.735),turn((h+.14)/18,.48)],.00089,edge,4,2)
        bound(g,a,s,k)

def drape(a,s,slot,colors,slack=.069,width=.085,rich=False):
    """沿实际肩、肘、腕放样一件整袖。肘后布量沿外弯展开，肘窝收褶。"""
    shoulder,elbow,wrist,_=a.arms[s]
    p0=unit(sub(elbow,shoulder));p1=unit(sub(wrist,elbow));axis=unit(cross(p0,p1))
    if size(axis)<.1:axis=unit(cross(p0,Z))
    i0=8 if s<0 else 17
    g=a.part(('左' if s<0 else '右')+' · 通袖与翻里',i0,slot)
    main,lining,trim=colors
    mat='Silk' if rich else 'Linen'
    wide=ss(.046,.158,slack)
    def center(k):
        first=lerp(shoulder,elbow,k);second=lerp(elbow,wrist,k-1)
        half=.461
        if k<=1-half:return first
        if k>=1+half:return second
        v=(k-1+half)/(2*half)
        return add(first,m(sub(sub(wrist,elbow),sub(elbow,shoulder)),half*v*v))
    def f(u,v,e=0):
        k=-.27+2.053*v
        d=unit(sub(center(k+.011),center(k-.011)))
        r=unit(cross(axis,d));b=tau*u
        radial=add(m(axis,cos(b)),m(r,sin(b)))
        top=radial[1]
        behind=-dot(radial,p1)
        fold=.0032*sin(8*b+5*v)+.00237*cos(13*b+2*v+.89*sin(4*b))+.0051*sin(4*b+6*v)
        fold+=.0032*sin(32*v+1.7*cos(4*b-2*v))+.0032*bump(v,.62,.233)*sin(59*v+2.31*sin(3*b))
        vol=(.882+.223*sin(v*pi)-.11*v+.044*cos(v*9)+.108*wide*v**2)*width
        vol+=.016*bump(k,1,.33)*behind
        vol=(vol+fold+e)*sqrt(max(.0005,1-clamp(-k/.27)**2))
        fall=slack*(.31+.96*ss(.18,.818,v))*(1-top)**1.58*.482*ss(.035,.347,v)
        p=add(center(k),m(radial,vol))
        p=add(p,m(d,-(.012+.018*top)*v**3))
        x,y,z=add(p,(0,-fall,0))
        return (x,y-.68*max(0,y-(1.422-.39*(abs(x)-.182))) * ss(.467,.199,v),z)
    def fabric(u,v):
        b=tau*u
        return tint(main,.901+.064*sin(8*b+5*v)+.059*cos(13*b+2*v+.89*sin(4*b))+.041*sin(32*v+1.7*cos(4*b-2*v))-.078*bump(v,.642,.152))
    g.grid(mat,66,69,f,fabric,(2.134,1.866))
    def turn(u,v):return f(u,.894+.108*v,.003+.0036*sin(pi*v))
    g.grid(mat,66,12,turn,lambda u,v:tint(lining,.85+.18*sin(pi*v)),(2.32,.34))
    for i in (.026,.122,.852,.965):
        g.tube('Fleck' if rich else 'Linen',[turn(t/86,i)for t in range(87)],.00242 if i==.122 else .00168,trim,6,True)
    if rich:
        for i in range(23):
            g.tube('Fleck',[turn((i+t)/23,.53+.207*sin(t*tau*2))for t in np.linspace(0,1,17)],.00117,tint(trim,.793),4)
    else:
        ruche(g,lambda t:turn(t,.746),57,.00083,tint(trim,.756))
    def lining_fn(u,v):
        return lerp(turn(u,1),lerp(elbow,wrist,.435),v)
    g.grid('Linen',66,14,lining_fn,lambda u,v:tint(lining,.685*(1-v)**2+.083))
    # 在最终姿态中测肘横线，与肩/腕等距区域渐变。逐点逆蒙皮，使原地曲面和骨骼驱动一致。
    pts=np.array(g.verts)
    delta=pts-np.asarray(elbow)
    x=(.103+delta@np.asarray(unit(add(p0,p1))))/.207
    x=np.clip(x,0,1);w=x*x*(3-2*x)
    A=a.pose[i0][:3];B=a.pose[i0+1][:3]
    M=A[None,:,:]+(B-A)[None,:,:]*w[:,None,None]
    rest=np.linalg.solve(M[:,:,:3],(pts-M[:,:,3])[:,:,None]).reshape(-1,3)
    g.verts=list(map(tuple,rest));g.weights=[((i0,i0+1,0,0),(1-v,v,.0,.0))for v in w]
