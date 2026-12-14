"""雨霁后的禾川峡。山脊、松林、迴廊和塔檐均有三维轮廓。
山河以回首桥为中轴。河道朝东北弯入窄口，西崖暗，东崖迎光。
"""
from 坊 import *
rnd=random.Random(271829)
r=rnd.uniform;pick=rnd.choice

def pine(g,p,h,slope=0,close=False):
    # 先立树干，石缝里伸出的松向阳探身。枝片相交，转身时依然保留树冠。
    angle=r(0,tau)
    def on(t):return add(p,(h*(t*slope+.078*sin(t*4)),h*(t-.069),.048*h*sin(3*t)))
    if close:
        g.tube('Bark',[on(i/4) for i in range(5)],[h*a for a in (.04,.033,.024,.02,.011)],'837664',5,uvsize=1.18)
    else:
        g.quad('Bark',add(p,(-h*.026,0,0)),add(p,(h*.025,0,0)),add(on(.93),(h*.013,0,0)),add(on(.93),(-h*.013,0,0)),'4f453c')
    tone=pick(['82986a','9d9966','778571','94aa80','82937c'])
    for i in range(5 if close else 3):
        a=angle+i*2.33;d=rot(X,a);ax=rot(Z,a)
        q=on(.46+.43*i/(4 if close else 2));span=h*r(.18,.37)*(1-.112*i)
        tip=add(q,m(d,span));tip=add(tip,m(Y,span*.35))
        if close:
            g.tube('Bark',[q,add(lerp(q,tip,.34),m(Y,-span*.032)),tip],[span*.076,span*.035,.009],'706351',4)
        for j in range(3 if close else 2):
            u=rot(X,a+pi*j/(3 if close else 2))
            C.frond(g,'Cedar',lerp(q,tip,.37),add(m(d,span*.5),m(Y,span*r(1.37,2.21))),m(u,span*2.25),tint(tone,r(.78,1.16)),(.03,.557,.223,.96))
        if close:
            C.frond(g,'Cedar',q,add(m(d,span*1.84),m(Y,span*.84)),m(ax,span*1.46),tone,(.03,.557,.223,.96))

def cliff(g,x,z,h,w,b,detail=1,trees=4,plateau=0,base=-3):
    """纵向的砂页岩层与片状的风化面。共用轮廓计算树的根部，减少悬空。"""
    phase=r(0,tau);jag=r(.67,1.24);lean=r(-.29,.18);leanZ=r(-.14,.1)
    hue=pick(['c4bcab','b3b0a6','9c9f98','b8ad9d','c9c6b4'])
    n=[16,27,44,59][detail]
    levels=[9,15,25,32][detail]
    def f(u,v):
        a=u*tau
        # 把最后四分之一截收向峰顶。山腰横向错层，山脚向外展开。
        t=min(1.,v*1.29)
        axis=.7+.31*(1-t)**2+.18*(1-t)**6+.12*sin(t*3.8)
        j=phase+t*1.07
        rib=1+jag*(.117*sin(3*a+j)+.11*cos(5*a-.88*j)+.054*cos(9*a+j+t)+.057*sin(13*a+j+t*.7)+.025*cos(26*a-j))
        roof=clamp((v-.786)/.214)
        soft=1-(roof**(1.7+plateau))*.9999
        seam=.034*sin(14*t+sin(3*a)+phase)+.031*sin(44*t+sin(7*a)*.68+phase)+.013*cos(69*t+2*a)
        radial=soft*(axis*rib+seam+.027*sin(a*21+j*3.28))
        k=(1-plateau)*(.115*sin(a*3+phase)+.084*cos(5*a-j)+.031*sin(13*a-j))
        summit=t*(1-(.18-.148*plateau)*(1-roof)**2)
        y=base+(h-base)*(summit+soft*(k*t**1.9+.014*cos(4*a+2*t)*sin(t*14+phase)))
        return (x+w*(cos(a)*radial+lean*(t-1)),y,z+b*(-sin(a)*radial+leanZ*(t-1)))
    def col(u,v):
        a=u*tau
        k=clamp((v-.67)*3+.167*sin(7*a+phase)+.127*cos(11*a+17*v))
        shade=.64+.302*v+.102*cos(a*11-v+phase)+.072*sin(29*a+phase+2*v)+.055*sin(25*v+phase)
        return tint(mix(hue,'748058',k*.849),shade)
    g.grid('Hill',n,levels,f,col,(max(1,(w+b)*.267),max(.9,h*.141)))
    for i in range(trees):
        u=r(0,1);v=pick([r(.813,.978),r(.725,.914),r(.467,.871)])
        at=f(u,v);q=lerp(at,(x,at[1]-.46,z),.032)
        if plateau and abs(q[0]-x)<w*.42 and abs(q[2]-z)<b*.53:continue
        pine(g,q,r(1.9,4.5) if detail>=2 else r(2.52,5.11),.32*cos(tau*u),detail>=2 and i%3==0)
    return f

def mountains():
    # 重峦之间留出一道朝着天光的缺口，渡船过桥时能透过去。
    for level in range(2):
        g=C.group('云岭外山'+str(level))
        count=37 if not level else 29
        for i in range(count):
            a=tau*i/count+r(-.051,.051)
            rad=(243 if not level else 161)*r(.84,1.14)
            x=rad*sin(a)+7;z=rad*cos(a)+16
            elevation=.47+.126*sin(a*5+level*2)+.106*sin(a*8-.81)+.079*cos(a*14+level*4)
            if cos(a)>0:
                cut=clamp((.55-abs(sin(a)-.171))/ .39)
                elevation=lerpn(elevation,r(.083,.148),cut)
            cliff(g,x,z,max(16,elevation*rad),rad*r(.127,.238),rad*r(.126,.237),0,0)
    # 太阳斜掠的石笋，低处是青色山烟，塔在右岸山台上。
    peaks=[(-46,99,73,24,20),(-27,92,58,12,12),(-17,116,48,14,17),(-8,139,33,12,13),
           (3,143,25,9,14),(14,162,17,12,18),(25,157,20,11,19),(52,123,32,16,21),
           (67,122,66,13,21),(85,105,78,24,14),(83,87,57,15,17),(72,82,46,14,18),
           (90,50,59,18,24),(72,16,43,16,13),(78,-22,66,17,21),(50,-55,29,20,17),
           (27,-92,43,22,18),(-1,-110,62,19,24),(-34,-71,59,19,18),(-59,-39,63,24,22),
           (-54,18,58,19,24),(-64,62,67,21,24)]
    for index,(x,z,h,w,b) in enumerate(peaks):
        if index%4==0:g=C.group('峡外诸峰%02d'%index)
        cliff(g,x,z,h,w,b,2 if z>30 else 1,9)
        for k in range(3):
            a=r(0,tau)
            cliff(g,x+.71*w*cos(a),z+.81*b*sin(a),r(.46,.94)*h,w*r(.2,.51),b*r(.28,.71),1,4)
    # 两岸断层，山麓一直贴着民居往上长。
    for s in (-1,1):
        for j in range(11):
            if j%4==0:g=C.group('临江山岭%+d_%02d'%(s,j))
            z=-39+j*13+r(-3,3)
            x=(r(44,51) if s==1 else -r(29,37))
            h=r(18,37)+8*cos(z*.087)
            if z>25 and s>0:h*=.62;x+=9
            if s==-1 and z>51:x+=12;h+=7
            cliff(g,x,z,h,r(11.01,16.3),r(11.1,17.78),2,11)
            for k in range(4):
                x0=x-s*r(5.9,10.8);z0=z+r(-8,8)
                cliff(g,x0,z0,r(.23,.74)*h,r(3.48,8.6),r(4.1,7.7),1,5)
    g=C.group('两峡山口')
    for q in [(-7,70,31,9,11),(1.1,93,26,10,13),(11.7,118,13,10,12),(26.46,119,17,11,22),
              (38,100,16,16,23),(54,75,35.1,14,12),(59,69,37.7,9,13),(62,44,45.6,12,17)]:
        cliff(g,*q,2,16)
    # 河床在峡里曲折收窄，岩石、柳草和松林衔接远处水线。
    g=C.group('山城水岸')
    for s in (-1,1):
        def shore(u,v):
            z=-61+198*u
            center=10+4*sin(.078*z)
            if z<77:
                x=24.162+3.67*cos((z-8)*.093) if s==1 else -3.54
                if z<-12:x+=(z+12)*.085*s
            else:x=center+s*max(1.83,13.28-(z-77)*.244)
            return (x+s*(16*v+.425*cos(113*u+7*v)), -1.26+(6.31+2.11*sin(47*u))*v**.69+sin(u*168+3*v)*.29,z)
        g.grid('Hill',136,8,shore,'939272',(34,5))
        for k in range(61):
            at=shore(r(0,1),r(.1,.66))
            if -15<at[2]<76:continue
            pine(g,at,r(3,9),-.41*s,k%4==0)
            C.rock(g,at,(r(1,3),r(.6,2.8),r(1.66,4.24)),'879475',8,6,'Cliff',1.42)
    cliff(g,12.64,127,9.3,16.7,12.78,2,23)

def lerpn(x,y,k):return x+(y-x)*k

def _ridge_beasts(g,row,radii,outward,near):
    """沿实际分段的脊瓦落座。鞍瓦下缘压入脊身，兽腹与前爪埋入鞍面。"""
    side=cross(outward,Y)
    span=dot(sub(row[2],row[-1]),outward)
    scale=min(1,span*.102/.324)
    for i in range(4):
        t=.073+.102*i
        def at(x,h,z=0):
            a=5*(t-x*scale/span)
            j=2+int(a);f=a-int(a)
            q=lerp(row[j],row[j+1],f)
            top=lerpn(radii[j],radii[j+1],f)
            return add(q,add(m(Y,top+h*scale),m(side,z*scale)))
        # 鞍瓦沿坡向收边，两端压在六棱脊瓦内部。
        g.tube('Roof',[at(x,-.054) for x in (-.13,-.104,.099,.122)],
               [scale*r for r in (.066,.097,.097,.069)],'a6906e',8,cap=True)
        if not near:
            g.loft('Gilt',[(*at(0,h),r*scale,r*scale) for h,r in
                           ((-.015,.092),(.095,.108),(.18,.071),(.236,.005))],'b58848',6)
            continue
        # 面向翘角的蹲兽。依次改变仰首和卷尾的弧度，远望仍辨得颈背。
        hue=('b98c49','ae783e','b98648','a87743')[i]
        crest=(.223,.188,.208,.177)[i]
        def tube(path,radii,c=hue):
            g.tube('Gilt',[at(*p) for p in path],[r*scale for r in radii],c,6)
        tube([(-.107,.085),(-.065,.093),(.006,.097),(.043,.129),(.058,crest-.014),
              (.088,crest),(.129,crest-.012),(.145,crest-.018)],
             [.014,.081,.09,.064,.059,.055,.033,.008])
        tube([(-.066,.091),(-.116,.145),(-.14,.203-.012*i),(-.109,.246-.017*i),(-.083,.209-.014*i)],
             [.039,.027,.023,.017,.004],'cca25e')
        for sign in (-1,1):
            tube([(.018,.104,sign*.043),(.052,.052,sign*.046),(.093,.034,sign*.044)],
                 [.035,.029,.021],'956c37')
            tube([(.067,crest+.01,sign*.02),(.04,crest+.054,sign*.035),
                  (.006,crest+.084,sign*.044)],[.025,.018,.003],'d4a861')

def cornice(g,p,rad,tall,sides=8,angle=0,detail=1,point=.315):
    """多边攒尖顶。檐角抬起，脊从瓦垄上收拢，每角一只悬铃。"""
    tilt=tau/sides
    def node(i,k=1):return rot((sin((i-.5)*tilt)*k,0,-cos((i-.5)*tilt)*k),angle)
    for i in range(sides):
        def patch(u,t):
            q=lerp(node(i),node(i+1),u)
            edge=pow(abs(2*u-1),3)
            return add(p,add(m(q,rad*lerpn(1,point,t)),m(Y,tall*(.41*t+.59*t*t+.342*edge*(1-t))+.062*edge)))
        g.grid('Roof',8,4,patch,lambda u,v:mix('717d82','aca795',v*.347+.26*abs(2*u-1)),(rad*sin(pi/sides)*1.16,rad*.51))
        lip=[patch(k/8,0) for k in range(9)]
        g.tube('Beam',[add(q,(0,-.162,0))for q in lip],.148,'943d21',5)
        g.tube('Roof',lip,.082,'cac0ac',6)
        g.tube('Gilt',[add(q,(0,-.113,0))for q in lip],.033,'c5924e',4)
        corner=patch(0,0)
        row=[add(corner,add(m(node(i),.38),m(Y,.38))),add(corner,add(m(node(i),.18),m(Y,.075))),corner]+[patch(0,t/5)for t in range(1,6)]
        radii=[.037,.134,.161,.152,.131,.117,.114,.102]
        g.tube('Roof',row,radii,'c0aa8a',6)
        if detail:
            for k in range(1,6):
                g.tube('Roof',[patch(k/6,t/3)for t in range(4)],.047,'959a98',4)
            if detail>1:_ridge_beasts(g,row,radii,node(i),sides==4)
            q=add(corner,m(Y,-.56))
            g.tube('Cord',[corner,q],.018,'e7b069',4)
            g.loft('Gilt',[(*add(q,m(Y,k)),a,a) for k,a in ((-.169,.193),(-.111,.133),(.048,.089),(.081,.051))],'c29154',8)
            g.tube('Flag',[add(q,m(Y,-.18)),add(q,(.073,-.586,.041))],[.035,.056],'992616',4)

def tower(g,x,y,z,levels=7,size=1):
    def pt(i,h,radius,shift=0):
        a=tau*(i-.5+shift)/8+.153
        return (x+radius*size*sin(a),y+h*size,z-radius*size*cos(a))
    def band(key,h,h2,w,w2,hue):
        for j in range(8):
            g.quad(key,pt(j,h,w),pt(j+1,h,w),pt(j+1,h2,w2),pt(j,h2,w2),hue,2.56)
    for h0,h1,w1,w2 in ((-1,.13,6.7,6.7),(.13,.32,6.7,6.48),(.32,.64,6.2,6.2),(.64,.77,6.25,6.51)):
        band('Block',h0,h1,w1,w2,'c8ad87')
    h=.77
    for k in range(levels):
        r0=3.36-.242*k;floorH=3.91 if k==0 else 2.879-.062*k
        band('CanopyRed',h-.21,h+floorH,r0,r0,'a2442a')
        for j in range(8):
            def at(u,v,s=0):return lerp(pt(j,h+v,r0+s),pt(j+1,h+v,r0+s),u)
            g.beam('CanopyRed',at(0,-.12),at(0,floorH),.251*size,c='be5435')
            lit='f99a48' if (j*4+k)%5 else '703a24'
            for i in range(3):
                u=.161+i*.25
                g.quad('Flame' if (k+j)%4 else 'Paper',at(u,.392,.024),at(u+.185,.392,.024),at(u+.185,floorH-.52,.024),at(u,floorH-.52,.024),lit)
                for v in (.194,.584,.807):
                    q=lerpn(.392,floorH-.52,v)
                    g.beam('Beam',at(u,q,.046),at(u+.185,q,.046),.054*size,c='67261b')
            g.beam('Beam',at(0,floorH-.48,.08),at(1,floorH-.48,.08),.35*size,c='962a11')
            g.beam('Gilt',at(0,floorH-.368,.24),at(1,floorH-.368,.24),.04*size,c='dda556')
            g.beam('CanopyRed',at(0,floorH-.76),at(0,floorH-.052,1.29),.224*size,c='b94a29')
            if k and size>.84:
                g.beam('CanopyRed',at(0,.53,.476),at(1,.53,.476),.121,c='be5927')
                for u in (0,.25,.5,.75):g.beam('Beam',at(u,-.08,.476),at(u,.62,.476),.084,c='bf6e37')
        h+=floorH
        apex=k==levels-1
        cornice(g,(x,y+h*size,z),(r0+2.58-.098*k)*size,(3.69 if apex else 1.72)*size,8,.153,2 if not k else int(size>=.86),.032 if apex else .316)
        if not apex:h+=.244
    t=y+(h+3.61)*size
    g.tube('Gilt',[(x,t-.34,z),(x,t+4.51*size,z)],[.211*size,.044*size],'d8a156',8)
    for k in range(8):
        a=(.79-k*.077)*size
        g.loft('Gilt',[(x,t+k*.38*size+dh*size,z,a*w,a*w)for dh,w in ((0,.235),(.131,1),(.228,.625),(.286,.33))],'dbaf65',9)
    g.ball('Gilt',(x,t+3.3*size,z),(.241*size,.341*size,.238*size),'f0bf65',9,6)

def covered(g,a,b,depth=1.78,roofed=True):
    dx=sub(b,a);n=ceil(size(dx)/2.67);side=m(unit(cross(Y,dx)),depth*.5)
    def at(t,h=0,u=0):return add(lerp(a,b,t),add(m(Y,h),m(side,u)))
    g.beam('Beam',a,b,depth,.251,'9a4630')
    for s in (-1,1):
        for h in (.251,.746):g.beam('CanopyRed',at(0,h,s),at(1,h,s),.115,c='c04724')
        for j in range(n):
            p=j/n;t=(j+1)/n
            for k in range(3):
                u=lerpn(p,t,k/3)
                g.beam('Beam',at(u,-.08,s),at(u,.85,s),.079,c='bf552d')
            g.beam('Beam',at(p,-.59,s),at(p,2.54 if roofed else .822,s),.177,c='ba4e21')
            g.beam('Beam',at(p,-.16,s),at(p+.5/n,-1.31,s),.215,c='a0542e')
            g.beam('Beam',at(p+.5/n,-1.31,s),at(t,-.16,s),.215,c='94422d')
            if roofed and s<0 and j%2==0:
                point=at(p+.32/n,1.81,s)
                g.loft('Flame',[(*add(point,m(Y,v)),w,w)for v,w in ((-.36,.134),(-.2,.25),(.2,.25),(.38,.134))],'ff8e34',7)
                C.spot(point,.613)
        g.beam('Beam',at(0,-1.26,s),at(1,-1.26,s),.172,c='a24b24')
        if roofed:
            g.beam('Beam',at(0,2.406,1.386*s),at(1,2.406,1.386*s),.263,c='a74129')
            g.quad('Roof',at(0,2.483,1.516*s),at(1,2.483,1.516*s),at(1,3.17),at(0,3.17),'93a6a4',1.922)
    if roofed:g.beam('Roof',at(0,3.184),at(1,3.184),.232,c='c6bcad')

def hall(g,x,y,z,radius,angle=0,levels=1):
    for j in range(levels):
        h=3.516;y1=y+h*j;w=radius-.52*j
        def point(u,v,t):return add((x,y1+v,z),rot((u,0,t),angle))
        g.box('CanopyRed',(x,y1+1.531,z),(w*1.84,3.3,w*1.21),'a14325',angle,2.86)
        g.box('Beam',(x,y1-.043,z),(w*2.45,.43,w*1.82),'9f6640',angle,1.782)
        for s in (-1,1):
            for k in range(-3,4):
                a=w*k/3
                g.beam('CanopyRed',point(a,.13,s*w*.74),point(a,h,s*w*.74),.31,c='bf482b')
                g.beam('Beam',point(a,2.203,s*w*.74),point(a,3.347,s*(w*.74+.94)),.226,c='9e6b41')
                if k==3:continue
                for i in range(3):
                    q=a+w*(i+.51)/9
                    g.box('Paper' if r(0,1)>.24 else 'Flame',point(q,1.562,s*w*.61),(w/11.75,1.846,.093),'ef9e48',angle)
            for h0 in (.93,1.96,2.481):
                g.beam('Beam',point(-w,h0,s*w*.639),point(w,h0,s*w*.639),.107,c='9f532c')
            if j==0:
                for k in (-1,-.53,0,.53,1):
                    p=point(w*k,.09,s*w*.74);q=point(w*k,-2.59,s*w*.46)
                    g.beam('Beam',q,p,.43,c='9e4724')
                    g.beam('Beam',point(w*k,-9,s*w*.46),q,.48,c='a86043')
        C.roof(g,(x,y1+h-.112,z),w*2+3.7,w*1.48+3.44,2.791 if j==levels-1 else 1.695,angle,0,'9b9c91','9d4c29')

def spurs():
    # 塔底岩台、依山回廊、两翼殿宇，贴着石壁安排高低错落的屋脊。
    g=C.group('山城晴岚塔')
    cliff(g,37.6,85.2,12.8,16.41,14.95,3,19,1)
    tower(g,37.6,12.51,85.2,7,1.043)
    hall(g,29.7,9.24,75.9,4.72,.37)
    hall(g,48.6,13,78,4.93,.42,2)
    covered(g,(31.37,10.16,76.24),(46.32,13.04,76.73))
    cliff(g,47.6,78.6,13.3,11.15,10.5,2,12,1)
    g=C.group('悬廊与听潮殿')
    for q in [(36.09,8.29,57.11,5.93,.778,2),(42.7,11.633,46.6,6.14,1.1,2),(40.07,10.64,32.02,6.65,1.13,2),
              (39.97,14.6,21.84,4.67,1.61,1),(-10.3,10.33,57.1,6.84,-1.023,2),(-10.2,19.79,74.7,5.93,-.73,2)]:
        x,y,z,w,a,n=q
        cliff(g,x,z,y,w*1.61,w*1.42,2,6,1)
        hall(g,*q)
    covered(g,(36.7,8.36,58.82),(29.22,9.24,76.14))
    covered(g,(35.32,11.77,31.47),(37.6,12.164,47.61),1.879,False)
    g=C.group('山城背街')
    for i in range(9):
        z=-13+11.344*i
        for s in (-1,1):
            x=34+r(-2.52,2.05) if s>0 else -18+r(-1.73,1.03)
            y=r(4,8.3) if s>0 else r(8.13,12)
            if i>=4 and s>0:continue
            C.house(g,x,y,z,r(8,11.2),5.84,rnd.randint(1,2),-s,0)
    g=C.group('上游峡口')
    hall(g,4.726,12.74,97.16,3.92,-.5)
    covered(g,(4.04,12.51,97.14),(31.43,12.77,96.87),2.24)
    for x,z in ((3.639,97),(31.87,96.46)):
        cliff(g,x,z,12.795,8.17,8.86,2,7,1)
    # 源头的火窟是远处的地标。保留山的体量，洞口只在薄雾之间若隐若现。
    g=C.group('火窟')
    x,y,z=70,36.53,77.824
    p=(x,y,z)
    C.rock(g,add(p,(4.223,-7.871,5.513)),(15.158,17.711,11.814),'968973',27,19,'Hill',3.43)
    for k in range(15):
        a=k*pi/14
        C.rock(g,add(p,(cos(a)*4.4,4.71*sin(a),-5.49)),(1.43,r(1.347,2.486),1.94),'9d9071',9,6,'Hill')
    g.ball('Iron',add(p,(0,.346,-6.223)),(3.98,4.831,1.31),'171715',18,10)
    C.rock(g,add(p,(0,-.919,-6.59)),(5.534,1.313,3.717),'898472',13,8,'Hill')
    for i in range(8):
        q=add(p,(r(-1.58,1.67),.51,-7.777))
        g.ball('Flame',q,(.258,r(.3,1.33),.371),'ff7222',6,5)
        C.spot(q,.895)

def falls():
    g=C.group('飞瀑与崖松')
    # 细瀑沿崖面落到岩台，水脉在第二级分为几股。
    for x,z,h,w in [(50.07,61.1,31.05,9.6),(45.92,60.87,14.126,9.56),(35.52,62.93,6.85,6.797)]:
        cliff(g,x,z,h,w,w*.896,3,11,.88)
    for x,y,z,drop,w in ((44.4,30.62,57.54,18.3,3.447),(39.66,14.053,56.8,11.86,4.552),(30.94,6.782,61.1,7.316,4.928)):
        for j in range(9):
            q=j*.11-.519
            spread=r(.096,.331)
            def stream(u,v):
                t=1-v
                return (x-4.48*t+.14*sin(u*3+v*5+j)*t+.032*cos(v*47+3*u+j),y-drop*t*t+.21*sin(u*2+v*2+j),z+(q+u*spread)*w*(1+t*.53)-2.68*t+.189*sin(11*u+v*9+j))
            g.grid('Falls',10,28,stream,lambda u,v:mix('789791','d8dace',.19+.49*sin(pi*u)+.137*cos(v*43+u*5+j)),(1.62,4.84))
    for k in range(4):
        C.rock(g,(27.31+k*.139,.13,58.75+r(-2.5,2.41)),(2.81,1.5,r(1.1,2.61)),'7a8370',8,6,'Cliff',1.68)


def foothills():
    # 雨蚀后的斜层岩坡，用落差和倾斜的岩盘打断裸峰的直线。树根嵌在最近的台地里。
    local=random.Random(20073)
    def d(a,b):return local.uniform(a,b)
    def ledge(g,p,w,h,depth,scale=1):
        a=d(-.67,.64);slant=d(-.445,.442);phase=d(0,tau)
        lines=[(-.63,1.06),(-.22,1.12),(.13,1),(.36,1.038),(.432,.912),(.501,.872),(.56,.601),(.623,.004)]
        def face(u,v):
            t,k=lines[round(v*7)]
            ang=tau*u;offset=.14*sin(ang*3+phase)+.093*cos(ang*5-1.18*t+phase)+.036*sin(9*ang+3*t)
            dx=(k+offset)*cos(ang)+slant*t
            dy=(t+.067*sin(ang*3+phase*t)*k+.083*dx)
            dz=-(k+offset)*sin(ang)+.147*t
            return add(p,rot((dx*w,dy*h,dz*depth),a))
        g.grid('Hill',14,7,face,lambda u,v:mix('94897f','859269',clamp((v-.467)*2+.137*cos(tau*5*u))),(max(.4,w/2.6),max(.71,h/5.67)))
        top=face(.33,.985)
        if scale<1:return
        for k in range(3):
            x=add(top,(d(-.333,.33)*w,-.32*h*.412,d(-.29,.288)*depth))
            pine(g,x,d(1.416,4.91),d(-.515,.21),k==1)
            crown=add(x,(0,d(.49,1.21),0))
            a0=d(.986,2.224)
            canopy=pick(['717453','687052','535e41','424f35','715637','766b4c'])
            for j in range(3):
                q=add(crown,(d(-.81,.8),d(-.3,.37),d(-.82,.91)))
                g.ball('Thicket',q,(a0*d(.6,1.31),a0*d(.33,.667),a0*.89),tint(canopy,d(.65,1.23)),6,4)
            C.crown(g,crown,a0,11)
    focus=[(56,91,34,11,11,6),(66,77,40,12,11,7),(87,78,46,15,13,5),(70,97,54,9,13,6),
           (53,67,28,7,9,6),(56,43,33,9,11,6),(58,34,21,11,10,4),(42,11,19,9,11,6),
           (-15,64,27,10,10,6),(-2,82,27,5,7,5),(-12,99,38,11,11,5),(2,116,19,7,11,4),
           (13,114,10,6,6,3),(29,112,19,12,8,4),(-15,32,19,9,10,4),(-6,-36,25,11,17,5),
           (19,-42,23,11,10,6),(36,-14,17,11,9,4),(21,62,7,6,9,3)]
    for i,(x,z,y,w,depth,n) in enumerate(focus):
        if i%4==0:g=C.group('叠岭岩盘%02d'%i)
        for j in range(n):
            delta=d(-.61,.61)
            q=(x+delta*w,z+d(-.51,.4)*depth)
            H=y*d(.723,1.091)*(1-abs(delta)*.48)
            ledge(g,(q[0],H*.545,q[1]),w*d(.255,.626),H,depth*d(.427,.751))
    g=C.group('近岭槭林')
    for x,z,y0,dx,dz in [(24,27,1.5,1.7,7),(22.94,46,3.36,1.38,5),(23.1,65,4.7,1.7,11),(14.23,89,1,2.1,8),(32,69,8.2,1.8,6),(-2.94,48,1.5,1.85,6),(-4.42,-19,1.9,4.1,7)]:
        for i in range(6):
            tx=x+d(-dx,dx);tz=z+d(-dz,dz);h=y0+d(-.36,.52)
            C.rock(g,(tx,h*.136,tz),(d(.79,1.81),h*1.13,d(1.131,2.111)),'898468',10,6,'Cliff',1.572)
            pine(g,(tx,h-.153,tz),d(3,7.3),d(-.47,.24),True)
    # 收住回望时的远端街巷，作为不可步入的宅院与牌楼背景。
    g=C.group('回望山门')
    g.box('Block',(-3.63,1.064,-23.614),(9.04,3.53,16.075),'939583',uvsize=3.944)
    for j in range(18):
        g.box('Block',(-3.599,2.7+j*.175,-16.284-j*.511),(7.94,.39,.538),'bfad91',uvsize=2.13)
    for z0 in (-18,-26.4,-34.8):
        C.house(g,-6.95,3+max(0,-z0-18)*.19,z0,8.263,5.289,2,1,0)
    for t in (-1,1):
        for j in (0,1):
            p=(-2.674+t*(2.15+j*1.41),3,-18.26)
            g.tube('CanopyRed',[p,add(p,(0,5.34-.88*j,0))],.231,'a63c25',11)
            g.tube('Block',[p,add(p,(0,.987,0))],.359,'b9ac95',9)
            C.lantern(g,add(p,(t*.18,3.76-j*.67,.417)),.883)
    for t in (0,1,-1):
        x=-2.674+t*3.516;y=8.324-abs(t)*.928
        w=5.38 if not t else 2.53
        C.roof(g,(x,y,-18.26),w,3.843,1.016,0,0)
        for h in (.073,.464):g.box('CanopyRed',(x,y-h,-18.26),(w,.31,.481),'a6482a')
    hall(g,-3.636,6.16,-30.5,6.141,pi,2)

def 山溪():
    """回望时的凹岸石滩和河上树冠。各树从石隙出枝，只在岸线留几片转红的叶。"""
    seed=random.Random(672051)
    d=seed.uniform
    def crown(g,p,s,light):
        for i in range(9):
            a=i*2.399+d(-.21,.15)
            h=d(-.19,.31)
            axis=rot((1,h,0),a)
            side=rot(Z,a)
            v=add(p,m(axis,s*d(.48,1.24)))
            g.tube('Bark',[p,lerp(p,v,.69),add(v,(0,.109*s,0))],[s*.027,s*.017,.002],'816244',4)
            for j in range(14):
                t=d(.28,1.01)
                direction=unit(add(add(axis,m(side,d(-1.96,1.89))),m(Y,d(-.83,.89)+.304)))
                source=add(lerp(p,v,t),add(m(side,d(-.25,.27)*s),m(Y,d(-.112,.14)*s)))
                size=d(.261,.489)*s
                right=unit(cross(direction,rot((0,.83,d(-1,1)),a)))
                hue=mix('97451c','e7a547',clamp(light+d(-.32,.271)))
                uv=seed.choice([(.006,.496,.149,.994),(.165,.605,.345,.988),(.357,.627,.482,.981),(.673,.572,.814,.986)])
                C.frond(g,'Sumac',source,m(direction,size),m(right,size*.419),hue,uv)
    def tree(g,x,y,z,h,slope):
        def pt(t):return (x+slope*h*(.76*t+.12*sin(t*7))+.183*sin(4*t),y+h*t,z+.41*sin(t*5.1)+.147*cos(t*8))
        g.tube('Bark',[pt(i/13) for i in range(14)],[h*(.041-.038*i/13)for i in range(14)],'967e68',8,uvsize=1.56)
        for j in range(8):
            a=j*2.38
            g.tube('Bark',[pt(.107),add(pt(0),(.39*cos(a),0,.39*sin(a))),add(pt(0),(.71*cos(a),-.216,.87*sin(a)))],[.111,.079,.037],'847661',5)
        for k in range(12):
            t=d(.389,.773);p=pt(t);a=k*2.399
            w=h*d(.22,.481)
            u=rot(X,a);v=rot(Z,a)
            q=add(p,add(m(u,w*.39),m(Y,h*.136)))
            e=add(p,add(m(u,w),m(Y,h*d(.184,.472))))
            bend=add(lerp(q,e,.71),m(v,d(-.26,.191)*w))
            path=crv([p,q,bend,e],3)
            g.tube('Bark',path,[h*.021*(1-.867*i/(len(path)-1)) for i in range(len(path))],'8e7259',6)
            for s in (-1,1):
                a0=path[5 if s>0 else 6]
                end=add(a0,add(m(v,w*s*.446),m(Y,h*d(.049,.21))))
                g.tube('Bark',[a0,add(lerp(a0,end,.61),m(Y,.21)),end],[.038,.022,.006],'947158',5)
                crown(g,end,h*d(.106,.176),d(.13,.53))
            crown(g,e,h*d(.143,.215),d(.39,.942))
    g=C.group('石峡秋林')
    for x,z,h,lean in [(20.71,34.1,6.42,-.372),(21.72,29.88,4.78,.186),(-1.634,36.3,6.81,.43),(26.38,15.71,6.98,-.36),(21.57,51.91,7.94,-.38)]:
        for i in range(5):
            C.rock(g,(x+d(-.84,.816),.31,z+d(-1.31,.977)),(d(.76,1.573),d(.59,1.237),d(.776,1.814)),'817967',11,7,'Cliff',1.77)
        tree(g,x,.763,z,h,lean)
    g=C.group('溪谷石壁与悬根')
    for j,(x,z,w,h) in enumerate([(7,-34,6.1,17.3),(.41,-25.7,4.449,12.55),(12.1,-41.81,8.2,19.111),(-6.79,-39.1,6.3,25),(48.9,65.77,6.13,29.81),(48.11,77.09,5.5,32.37)]):
        for i in range(7):
            s=d(-1,.92);dd=1 if j<4 else -1
            a0=x+w*s
            z0=z+dd*d(.16,.93)*w
            top=h*d(.58,.994)*(1-abs(s)*.273)
            ww=w*d(.23,.61)
            # 叠加倾斜的岩片，崖顶和崖底不再等宽。
            for k in range(3):
                hh=top*(.18+.27*k)
                ss=ww*(1.431-.294*k)
                C.rock(g,(a0-.137*k*ww,hh,z0-dd*k*.461),(ss,.336*top,ss*.937),'a9aaa3',15,10,'Hill',1.613)
            for k in range(3):
                p=(a0+d(-.19,.32)*ww,top*.912,z0+dd*ww*.157)
                pine(g,p,d(1.982,3.821),d(-.48,.419),True)
                C.crown(g,add(p,(0,.76,0)),d(.75,2.118),13)
    # 裂隙里的灌木，锚定在坡面上，和最高处的孤松有别。
    for x,z,w,h in [(1.9,-21.7,3.4,6.1),(17.93,-33.4,4.3,9.3),(21.76,58.2,3.27,5.6),(46.7,53.73,4.7,19.4),(-2.66,57.98,3.64,12.17)]:
        for j in range(9):
            shift=d(-1,1)
            t=(x+shift*w,0,z+d(-.6,.6)*w);he=h*d(.37,.89)*(1-.41*abs(shift))
            C.rock(g,t,(d(1.41,2.23),he,d(1.29,2.63)),'a7a390',10,7,'Hill',1.963)
            p=add(t,(0,he*.94,0))
            pine(g,p,d(1.62,3.096),d(-.384,.417),j%3==0)
            C.crown(g,p,1.769,11)

def 造景(ctx):
    global C
    C=ctx
    mountains()
    spurs()
    falls()
    foothills()
    山溪()
