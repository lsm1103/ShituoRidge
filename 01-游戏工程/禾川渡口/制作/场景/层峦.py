"""从水路看到的层峦。崖顶先画整体天际线，岩面与林冠都从同一张曲面长出来。"""
from 坊 import *
import 雨山 as M
from 雨山 import r,one

def band(t,a,b):
    s=np.clip((t-a)/(b-a),0,1)
    return s*s*(3-2*s)

def grain(x,y,seed=0):
    # 二维连续噪声。用各自的种子保证改动一座山时，其余山体和贴花不会改样。
    lattice=np.random.default_rng(seed).uniform(-1,1,(256,256))
    ix=np.floor(x).astype(np.int32);iy=np.floor(y).astype(np.int32)
    dx=band(x-ix,0,1);dy=band(y-iy,0,1)
    def row(j):
        return lattice[ix&255,(iy+j)&255]*(1-dx)+lattice[(ix+1)&255,(iy+j)&255]*dx
    return (1-dy)*row(0)+dy*row(1)

def canopy(g,p,h,col=None,high=False):
    """一棵低矮的阔叶杂木。深处有背光体积，圆冠起伏和边缘单独的透光枝梢分开处理。"""
    tone=one(['54603e','657249','748050','636b4b','545e42','505047','3c5545','818052']) if col is None else col
    a=r(0,tau);flat=r(.51,.914);radius=h*r(.7,1.154)
    origin=add(p,(r(-.15,.15)*h,.477*h,r(-.15,.15)*h))
    if high:g.tube('Pine',[add(p,(0,-.163*h,0)),origin,add(origin,(0,.314*h,0))],[h*.063,h*.044,.007],'544638',4)
    # 两圈半埋冠叶形成体积，叶缘由带透明度的嫩梢破开。
    st=len(g.verts)
    for j in range(2):
        for i in range(6):
            alpha=a+i*tau/5
            f=r(.777,1.07)*radius*(1 if j==0 else .724)
            g.point(add(origin,(cos(alpha)*f,h*flat*(j-.261)*.742,sin(alpha)*f)),(i/5,j),tint(tone,[.212,.57][j]),unit((cos(alpha),j*.73-.16,sin(alpha))))
    g.connect('Thicket',st,5,1,True)
    g.point(add(origin,(0,.897*h*flat,0)),(.5,.5),tone,Y)
    for j in range(5):g.tri['Thicket'].extend((st+j+6,st+12,st+j+7))
    for i in range(8 if high else 5):
        e=a+2.399*i
        k=radius*r(.486,.908)
        at=add(origin,rot((0,r(-.31,-.06)*h,k*.598),e))
        M.blade(g,'Spray',at,rot((k*r(-.38,.4),h*flat*r(.938,1.354),k*r(.241,.946)),e),
                rot((k*1.21,0,0),e),(0,0,1,1),tint(tone,r(.882,1.396)),0,.84)
    if high:
        for i in range(4):
            k=h*r(.281,.509)
            at=add(origin,(r(-.391,.391)*h,h*flat*r(.472,.687),r(-.384,.384)*h))
            M.blade(g,'Spray',at,rot((0,.81*k,k),i*1.74),rot((k,0,0),i*1.74),(0,0,1,1),tint(tone,1.378),0,.76)

def drape(g,v,col,mat='Crag',inside=False):
    """表面坐标包括真实凹凸，生成连续三角网。近处崖面法线独立于石纹采样。"""
    ny,nx=v.shape[:2];st=len(g.verts)
    g.verts.extend(v.reshape(-1,3).tolist())
    g.norm.extend([O]*(nx*ny))
    uv=np.stack(((v[:,:,0]+.49*v[:,:,2])*.163,v[:,:,1]*.163),axis=2)
    g.uv.extend(uv.reshape(-1,2).tolist())
    c=np.clip(col,0,255).reshape(-1,3).astype(np.uint8)
    g.col.extend([(*s,255) for s in c.tolist()])
    g.connect(mat,st,nx-1,ny-1,not inside)

def plant(g,v,amount,sz,seed,rule=None):
    """按表面的阳坡、岩层和水汽投放成片林木，含少量长在峭壁上的旱松。"""
    rng=np.random.default_rng(seed+9084)
    a=np.gradient(v,axis=0);b=np.gradient(v,axis=1)
    n=np.cross(a,b)
    area=np.linalg.norm(n,axis=-1)
    n=n/np.maximum(area[:,:,None],1e-7)
    signal=grain(v[:,:,0]*.124+v[:,:,2]*.153,v[:,:,1]*.271,seed+8)
    weight=np.clip(.214+n[:,:,1]*.83+signal*.572,0,1)**2*band(v[:,:,1],-1.,5.)*area
    if rule is not None:weight*=rule(v)
    weight[[0,-1],:]=0;weight[:,[0,-1]]=0
    if np.sum(weight)<=0:return
    ids=rng.choice(area.size,amount,p=weight.flatten()/np.sum(weight))
    for i,j in zip(*np.unravel_index(ids,area.shape)):
        here=v[i,j]+r(-.55,.55)*a[i,j]+r(-.55,.55)*b[i,j]
        k=r(.432,1.234)*sz
        at=tuple(here-n[i,j]*k*.15)
        if r(0,1)<.046 and n[i,j,1]>.27:
            M.pine(g,at,k*r(1.5,2.467),r(-.341,.282),r(-2,2),0)
        else:canopy(g,at,k)
def spine(C,name,pos,az,horizon,back,seed,amount=500,size=1.64,nx=144,ny=58,rule=None):
    """山脊沿局部横轴展开，向后退入山谷。脊线起伏与风化沟从山脚贯通到山顶。"""
    g=C.group(name)
    knots,peaks=np.array(horizon).T
    u,t=np.meshgrid(np.linspace(knots[0],knots[-1],nx+1),np.linspace(0,1,ny+1))
    a=grain(u*.078,t*1.14,seed+2);b=grain(.218*u+1.713*a,t*3.6,seed+3)
    c=grain(.074*u-1.421*t,t*1.943+.24*b,seed+4)
    crest=np.interp(u+1.735*c,knots,peaks)+a*2.71+b*1.496+c*.873
    # 冲沟随软硬沉积层改变深浅。大面向上退台，陡壁出现横向断层。
    y=t*crest
    x=u+1.72*t*b+.876*a+.418*grain(u*.624,y*.413,seed+31)
    lateral=grain(.081*u+.052*y,.108*y-.217*c,seed+5)
    layer=y-.423*x+.793*c+.81*a
    banding=grain(.048*u+.117*t,.64*layer,seed+6)
    fault=grain(.267*u+.052*y+.32*lateral,.063*y,seed+22)
    slit=grain(.121*u,.692*layer,seed+24)
    extra=grain(.816*u,y*.733+fault*.964,seed+25)
    ridge=np.power(1-np.abs(c),2.56)
    z=back*(.736*t+.334*t*t-.272*ridge-.126*a+.092*lateral)
    z+=1.264*banding+.661*slit+1.608*fault+.311*extra
    y+=.378*banding+.29*slit+.333*lateral+.228*extra
    # 折回的顶面使玩家站在高处时也看不到山体的切边。
    y-=band(t,.858,1)**2*crest*.199
    z+=back*.324*band(t,.916,1)
    v=np.stack((x*cos(az)+z*sin(az),y,z*cos(az)-x*sin(az)),axis=2)+np.array(pos)
    var=.787+.107*a+.151*banding+.088*extra+.093*lateral
    col=var[...,None]*np.array([135.,147.,155.])
    drape(g,v,col)
    plant(g,v,amount,size,seed,rule)
    return g,v

def fire(C):
    # 水街尽头，看见山腹的一点橙红色。岩口有实际进深，里面一间由立柱托住的歇脚亭。
    g=C.group('高崖·点灯处')
    o=(26.74,22.14,86.547)
    def at(a,t):
        a=a*tau
        d=(1+.071*cos(3*a)+.096*sin(7*a+.71)+.042*cos(16*a+t*2)+.036*sin(27*a-4*t))
        x=(4.114+9.58*t)*cos(a)*d
        y=(3.37+6.089*t)*sin(a)*d+.24*x
        z=.79*sin(6*a+.714*t)+.57*cos(15*a-3*t)+t*15.668+.218*x
        return add(o,(x,y,z))
    g.grid('Crag',88,18,at,lambda u,v:tint('96a19e',.467+.325*sqrt(v)),(9,5))
    g.grid('Cavern',88,9,lambda u,v:lerp(at(u,0),add(o,(1.12,.2,8.135)),v),'292d2e',(7,3),True)
    M.scan(g,(26.38,18.129,87.826),(6.834,3.567,4.637),'Shelf1',3.623,'858883',-.113)
    for i in range(4):
        p=(24.481+i*1.074,22.091+r(-.13,.275),86.711)
        C.lantern(g,p,r(.686,1.021),'ff8d32',.218,False,True)
        g.beam('Beam',add(p,(0,-2.426,.261)),add(p,(0,.806,.261)),.143,c='4b3828')
        if i:g.beam('Beam',add(prev,(0,.81,0)),add(p,(0,.81,0)),.16,c='614a39')
        prev=p
    C.roof(g,(26.116,23.02,87.31),5.691,2.435,.588,0,0)
    M.grove(g,g,97,1.042,.172)
    for k in range(55):
        u=r(.016,.998);t=r(.114,.562)
        if u<.437 and t>.414:continue
        canopy(g,at(u,t),r(.436,1.142))
def estuary(C):
    M.rand.seed(106739)
    g,v=spine(C,'东峰·两涧交汇',(0,-4.388,83),0,
          [(-64,13),(-30,16),(-14,14),(-2,9),(6,16),(17,24),(26,34),(36,36),(44,33),(55,37),(81,41)],20,46,1662,1.462,214,77)
    # 河心不放陡壁，桥后面有一条低鞍部，再隔一层晚雾。
    spine(C,'东峰·岩间密林',(30.51,-3.248,36),pi*.501,
          [(-71,35),(-52,23),(-43,19),(-32,19),(-17,22),(-2,18),(13,21),(24,27),(45,23),(68,20)],18,671,1017,1.528,188,67)
    spine(C,'西峰·盐山',(-24.77,-4.724,30),-pi*.493,
          [(-68,21),(-43,29),(-32,32),(-18,31),(-7,29),(7,41),(23,32),(32,34),(46,28),(74,21)],17.5,1176,941,1.727)
    spine(C,'南坡·返照',(2,-5.114,-34),pi,
          [(-64,26),(-46,21),(-32,26),(-18,23),(-6,15),(14,21),(33,29),(49,22),(63,18)],16.821,721,958,1.728)
    fire(C)
    M.rand.seed(744609)
