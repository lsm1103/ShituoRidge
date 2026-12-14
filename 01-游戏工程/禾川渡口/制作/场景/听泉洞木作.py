"""洞内木作。钟架、提灯、木桥和悬楼沿用一套榫梁与麻绳做法。"""
from 坊 import *

# 横截面使用削去四角的老方木。纵向纹理与长边一致。
def cross_axes(a,b):
    n=unit(sub(b,a))
    u=unit(cross(n,Z if abs(n[1])>.77 else Y))
    return u,cross(n,u),n

def contour(w,d,cut=.18):
    a=w*.5;b=d*.5
    t=min(a,b)*cut
    return [(-a+t,-b),(a-t,-b),(a,-b+t),(a,b-t),(a-t,b),(-a+t,b),(-a,b-t),(-a,-b+t)]

def timber(g,a,b,w,d=None,col='9f7855',mat='Oak',lean=.97,cuts=2):
    d=w if d is None else d
    u,v,axis=cross_axes(a,b)
    length=size(sub(b,a))
    seed=sin(dot(a,(2.17,1.666,3.61)))*1.353
    # 只给钟架的大木开纵裂。每道裂缝直接凿进梁身，裂心和两唇共用截面。
    split=g.name=='崖门·九响台' and min(w,d)>.224 and length>1.24
    if split:cuts=max(cuts,ceil(length/.31))
    elif min(w,d)>.134 and length>1:cuts=max(cuts,3)
    sides=[4,2 if a[0]<30.16 else 6] if abs(axis[1])>.77 else [6,0]
    if abs(axis[2])>.78:sides=[4,2]
    start=len(g.verts)
    shape=contour(w,d,.229 if mat=='Iron' else .166)
    caps=[]
    for j in range(cuts+1):
        t=j/cuts
        center=lerp(a,b,t)
        f=1+(lean-1)*t+.019*sin(13*t+seed)*sin(t*pi)
        if split and j in (0,cuts):f*=.949+.019*cos(3*seed+j)
        # 先在四角削掉不等宽的边，再按实际周长展开木纹。首尾两点必须重合。
        ring=[]
        for k,(x,y) in enumerate(shape):
            chip=.41*sin(13*t+3.73*k+seed)+.257*cos(j*2.17+k*4.27)
            if k%4 in (0,1):x-=copysign(.044*min(w,d),x)*chip
            else:y-=copysign(.044*min(w,d),y)*chip
            skew=.019*sin(6.73*k+seed+2.67*t)+.013*chip
            pt=add(center,m(add(m(u,x),m(v,y)),f+skew))
            if split and j in (0,cuts):
                pt=add(pt,m(axis,.018*sin(k*2.01+seed)))
            normal=unit(add(m(u,copysign(.28 if k%4 in (0,1) else 1,x)),m(v,copysign(1 if k%4 in (0,1) else .28,y))))
            ring.append((pt,normal))
        s=0.
        points=[]
        for k,(pt,normal) in enumerate(ring):
            shade=.826+.085*cos(k*1.94+seed)+.102*sin(7.31*t+1.797*k)+.079*t
            if split:shade*=.928+.103*sin(2.62*j+k)
            wet=clamp((11.968-pt[1])*1.7)*.43 if mat=='Oak' and pt[2]>138 else 0
            base=mix(col,'4a462f',wet)
            points.append((pt,s,tint(base,shade),normal))
            nxt=ring[(k+1)%8][0]
            stride=size(sub(nxt,pt))
            if split and k in sides:
                f0=.47+.239*sin(seed+3.94*k)+.038*cos(5*t+seed)+.013*sin(2.19*j+k)
                gap=.002+.011*clamp(.45+.62*cos(10*t+seed+2.367*k)+.19*sin(j*2.41))
                n=unit(add(normal,ring[k+1][1]))
                for r,h,c in ((-1,0,1.14),(0,1.26,.21),(1,0,.73)):
                    edge=add(lerp(pt,nxt,f0+r*gap/stride),m(n,-gap*h))
                    points.append((edge,s+stride*f0+r*gap,tint(base,shade*c),n))
            s+=stride
        for p,dst,c,n in points+[(points[0][0],s,*points[0][2:])]:
            g.point(p,(dst*.621+seed,length*t*.486+seed),c,n)
        if j in (0,cuts):
            caps.append((center,[p[0] for p in (reversed(points) if j==0 else points)]))
    g.connect(mat,start,len(points),cuts)
    for center,face in caps:
        def uv(p):return .5+dot(sub(p,center),u),.5+dot(sub(p,center),v)
        if split:
            normal=m(axis,-1 if center==a else 1)
            tip=g.point(center,uv(center),tint(col,.477),normal)
            for k,p in enumerate(face):
                g.point(p,uv(p),tint(col,.646+.147*cos(2.79*k+seed)),normal)
                g.tri[mat].extend([tip,tip+1+k,tip+1+(k+1)%len(face)])
        else:
            g.face(mat,face,tint(col,.712),[uv(p) for p in face])

def bind(g,a,b,t,w,d=None,count=4,diam=.024,col='a88c68',tail=False):
    """一根绳螺旋缠绕，接缝向柱后侧，最后一圈压住绳尾。"""
    d=w if d is None else d
    u,v,axis=cross_axes(a,b)
    center=lerp(a,b,t)
    ring=contour(w+2*diam,d+2*diam,.198)
    pts=[]
    for j in range(len(ring)*count+1):
        x,y=ring[j%8]
        offset=(j/8-count/2)*diam*1.916+.009*cos(j*1.674)
        points=add(center,add(m(axis,offset),add(m(u,x),m(v,y))))
        pts.append(points)
    phase=dot(center,(.418,2.461,.393))
    def hemp(x,y):
        return tint(col,.919+.147*cos(x*3*tau+y*81.39+phase)+.123*sin(y*32+phase))
    g.tube('Cord',pts,diam,hemp,6,uvsize=.312)
    if not tail:return
    # 在迎人的一面交叉压住绕线，穿回绳圈。最后一截受重力向下，而非沿梁轴悬空。
    if abs(axis[1])>.77:out,across,depth=v,u,d
    else:out,across,depth=m(u,-1),v,w
    mid=add(center,add(m(out,.5*depth+diam),m(across,.064*sin(phase))))
    def end(x,y,z):
        return add(mid,m(add(m(axis,x),add(m(across,y),m(out,z))),diam))
    knot=[end(-count,-2.71,-.84),end(-count,-2.63,.87),end(-.41,.21,1.67),
          end(count,2.61,.94),end(count+.44,.83,-.71),end(count,-1.99,.67),
          end(.12,.29,3.39),end(-count,2.58,.76),end(-count-.31,1.73,.244)]
    tip=add(knot[-1],(.071*sin(phase),-diam*(8.4+3.21*cos(phase)),-.092))
    knot.extend([lerp(knot[-1],tip,.57),tip])
    line=crv(knot,2)
    g.tube('Cord',line,[diam*(.92-.49*(i/(len(line)-1))**10) for i in range(len(line))],hemp,6)
    for i in range(4):
        a=phase+2.361*i
        v0=(.051*cos(a),-.046-.032*abs(cos(a*3)),.032*sin(a))
        g.tube('Cord',[tip,add(tip,m(v0,.48)),add(tip,v0)],[.26*diam,.166*diam,.001],tint(col,.857+.067*i),4)

def cap(g,top,w,d,s):
    """铁皮只包柱头下方一段，木芯磨斜，朝桥内侧留铆钉。"""
    h=.058+.017*cos(top[0]*2+top[2]*1.87)
    timber(g,add(top,(0,-h-.038,0)),add(top,(0,-.022,0)),w,d,'61503b','Iron',.94,1)
    p=add(top,(-s*w*.485,-.028-.518*h,0))
    g.tube('Iron',[p,add(p,(-s*.018,0,0))],[.021,.015],'897253',6,cap=True)

def moss(g,p,tangent,out,span,drop):
    """薄薄一小茎苔从横木顶面翻到外侧，根须长短各异。"""
    phase=dot(p,(3.358,1.398,4.086))
    def edge(t,s):
        l=.663+.239*cos(t*12.37+phase)+.126*sin(t*23+2*phase)
        x=(t-.5)*span
        y=.018*l-.02-.084*s*s*l-.021*(1-s)**4-.019*(2*t-1)**4
        z=.091*sin(s*1.941)-.053+.009*l
        return add(p,add(m(tangent,x),add(m(Y,y),m(out,z))))
    def shade(t,s):
        return tint('728039',.68+.214*sin(17*t+phase)+.112*cos(s*7+phase))
    g.grid('Bark',6,3,edge,shade,(.52,.16),dot(cross(tangent,out),Y)<0)
    for k in range(4):
        t=.111+.239*k
        q=edge(t,.885)
        lean=.032*sin(phase+k*3.442)
        delta=add(m(tangent,lean),m(out,.026))
        down=drop*(.61+.36*cos(phase+5*k))
        pts=[q,add(q,add(delta,(0,-.49*down,0))),add(q,add(m(delta,.81),(0,-down,0)))]
        g.tube('Bark',pts,[.012,.008,.0016],shade(t,.5),4)

def cable(g,p,turns=4):
    """右柱留一卷更换的旧缆。绳圈在地上逐圈向外，末端搭过外圈。"""
    line=[]
    for j in range(24*turns+1):
        a=j*tau/24
        r=.13+.056*j/24+.011*sin(3*a+.271)+.018*cos(2*a+.436)
        line.append(add(p,(r*cos(a),.036+.004*sin(2*a),r*.886*sin(a))))
    # 主柱下的备缆不能伸进敲钟步位。
    for q in ((.317,.04,.124),(.24,.037,.263),(.134,.047,.343),(.016,.063,.346),
              (-.163,.087,.194),(-.336,.082,.097),(-.431,.056,.076),(-.501,.032,.138)):
        line.append(add(p,q))
    g.tube('Cord',line,.027,lambda u,v:tint('ab814d',.887+.136*cos(13*u+v*271)),6,cap=True)
    for k in range(2):
        g.tube('Cord',loop(lerp(line[-2],line[-1],.51+k*.146),.027,unit(sub(line[-1],line[-2])),9),.006,'564731',4,True)

def bucket(g,p):
    """提水用的旧木桶，内外径、桶底、箍和提耳分开建。"""
    x,y,z=p
    for i in range(13):
        a=tau*i/13
        h=.579+.017*cos(i*4.76)
        def stave(u,t):
            b=a+tau*(u-.5)*.0757
            r=[.232,.266,.288,.259,.216][round(t*4)]
            dy=[0,.29,h,h,.036][round(t*4)]
            return add(p,(r*cos(b),dy,-r*sin(b)))
        c=tint('986e48',.916+.135*cos(i*4.15))
        g.grid('Oak',2,4,stave,lambda u,t:tint(c,[.51,.86,.9,.812,.38][round(t*4)]),(.136,.67))
    g.tube('Deck',[p,add(p,(0,.052,0))],.226,'524533',13,cap=True)
    for r,h in ((.246,.077),(.28,.448)):
        g.loft('Iron',[(x,y+h+a,z,r+b,r+b) for a,b in ((-.029,-.006),(-.023,.006),(.023,.01),(.028,0))],'504737',13)
    for i in (-1,1):
        g.tube('Iron',[(x+.25*i,y+.461,z),(x+.311*i,y+.461,z)],.033,'675742',8,cap=True)
    path=[add(p,(.304*cos(a*pi/15),.46+.18*sin(a*pi/15),-.273*sin(a*pi/15))) for a in range(16)]
    g.tube('Cord',path,.019,'a08050',6)

def hanging(g,anchor,w,h,side,seed):
    def xy(u,v):
        t=seed+u*21.743+v*1.7
        billow=v*v*(.127+.073*sin(4*v+2*u+seed))
        cut=v**6*(.083*abs(sin(11.21*u+seed))+.139*abs(cos(20.24*u-seed))**12)
        fold=min(1.,v*6.35)
        return add(anchor,((u-.5)*w*(.83+.17*v)+side*.091*v+.036*sin(4.41*v+seed),
                           -h*v+cut+.071*(1-v)*cos(pi*4*u)*fold,
                           (-.053*sin(t)-.036*cos(1.91*t))*fold+billow-.501*v))
    g.grid('Flag',32,9,xy,lambda u,v:tint('94372a',(.693+.131*sin(u*32+seed)+.08*cos(v*11.01))*(1-.311*v**7)),(1.4,2.8))
    for k in range(8):
        p=xy((k+.5)/8,1)
        g.tube('Flag',[p,add(p,(.031,-.09-.189*abs(cos(seed+k*1.714)),.016))],[.014,.003],'663523',4)

def rack(C,M,pivot):
    g=C.group('崖门·九响台')
    h=C.group('听泉·捆梁与红绸')
    x,y,z=pivot
    for side in (-1,1):
        for q in (-1,1):
            a=(x+side*3.47,11.382,z+q*1.103)
            b=(x+side*2.445,y+.659,z+q*.24)
            for dy,w in ((-.124,.995),(.071,.84),(.197,.666)):
                M.plate(g,add(a,(0,dy,0)),w,w,.021*side,.246,c='918d81',q=.057)
            timber(g,a,b,.498,.469,'9a7651',lean=.89,cuts=8)
            for t in (.068,.47,.847,.967):
                p=lerp(a,b,t)
                timber(g,lerp(a,b,t-.008),lerp(a,b,t+.008),.553-.034*t,.519-.041*t,'665b48','Iron',.992,1)
                g.ball('Gold',add(p,(0,0,.261*q)),(.043,.043,.029),'93754a',7,4)
            for t in (.168,.534,.815):
                bind(h,a,b,t,.493-.048*t,.467-.041*t,5,.026,tail=q<0 and t!=.815)
            # 绳带藏在柱上方的短枋后面，下缘因水汽分成几绺。
            if q<0:
                p=add(lerp(a,b,.511),(-side*.246,.067,-.338))
                # 短枋由两枚穿柱销支住，长短两块红绸共用一根压条。
                timber(h,add(p,(-side*.391,-.006,.023)),add(p,(side*.462,-.006,.023)),
                       .124,.117,'775130',cuts=1)
                for dx in (.093,.367):
                    h.tube('Iron',[add(p,(side*dx,0,-.067)),add(p,(side*dx,0,.357))],.024,'605746',8,cap=True)
                    h.tube('Gold',[add(p,(side*dx,0,-.079)),add(p,(side*dx,0,-.051))],.036,'ac8958',8,cap=True)
                hanging(h,p,.483,1.791+.207*side,side,.33*side)
                hanging(h,add(p,(-side*.232,-.034,.016)),.194,1.194-.217*side,side,1.713*side)
            # 两对支脚夹在横枋下面，不让上方悬梁成为孤立构件。
            u=(x+side*3.744,11.366,z+q*2.846)
            v=lerp(a,b,.552)
            timber(g,u,v,.304,.294,'886443',cuts=4)
            M.plate(g,add(u,(0,.012,0)),.594,.591,t=.236,c='837969')
            bind(h,u,v,.185,.295,count=3,diam=.021,tail=q<0)
            timber(g,add(lerp(a,b,.696),(0,0,-q*.073)),(x+side*1.642,y+.054,z+q*.104),.21,.209,'a17a55')
            # 木钉、箍片和绳结附近保留顺木纹裂口。
            if q<0:
                for i in range(13):
                    t=M.r(.096,.846)
                    length=M.r(.052,.141)
                    dx=M.r(-.179,.179)
                    pts=[]
                    for j in range(6):
                        u=t+j*length/5
                        p0=lerp(a,b,u)
                        pts.append(add(p0,(dx+M.r(-.006,.004),0,-.236*(1-.106*u))))
                    h.tube('Beam',pts,[.001,.009,.013,.007,.004,.001],'553c26',4)
        for height,w,d in [(12.41,.569,2.659),(14.61,.593,2.156),(16.918,.607,1.805),(17.338,.699,1.578)]:
            x0=x+side*(3.469-(height-11.35)*.144)
            a=(x0,height,z-d*.5)
            b=(x0,height,z+d*.5)
            timber(g,a,b,w,.235,'976e48',lean=1)
            # 两枋前后错出榫头。宽的一根包住短铁箍，窄的在原木上留穿销。
            if height>17 or height<13:
                timber(g,add(a,(0,0,.062)),add(a,(0,0,.145)),w+.034,.269,'514338','Iron',.975,1)
            for sign in (-1,1):
                q=add(a,(sign*.302*w,.015*sin(height*4.1+side+sign),-.049))
                g.tube('Beam',[q,add(q,(0,0,.091))],[.031,.039],'654529',7,cap=True)
            if height>16:
                # 劈口避开销眼，细端收进木料中。
                p=add(a,(side*.061,-.108,-.016))
                g.tube('Beam',[p,add(p,(side*.026,.084,-.005)),add(p,(-.014,.154,.031))],
                       [.011,.007,.0015],'422e21',4)
        for q in (-1,1):
            g.box('Iron',(x+side*2.454,y+.268,z+.467*q),(.661,.394,.036),'514737')
            for i in (-1,1):
                g.tube('Gold',[(x+side*2.454+i*.193,y+.272,z+.461*q),(x+side*2.454+i*.193,y+.272,z+.524*q)],.049,'afa06f',8,cap=True)
    a=(x-3.769,y+.251,z);b=(x+3.769,y+.251,z)
    timber(g,a,b,.588,.469,'a77b52',lean=1,cuts=8)
    timber(g,add(a,(.082,.248,.031)),add(b,(-.087,.248,.031)),.476,.113,'6a4e30',lean=1,cuts=6)
    for t in (.131,.215,.487,.513,.785,.869):
        bind(h,a,b,t,.637,.606,5,.023,tail=t in (.215,.487,.869))
    for t in (.037,.956):
        timber(g,lerp(a,b,t),lerp(a,b,t+.013),.613,.511,'665139','Iron',.986,1)
        for k in (-1,1):
            p=add(lerp(a,b,t+.006),(0,.113*k,-.329))
            g.tube('Iron',[p,add(p,(0,0,.071))],[.021,.027],'917351',7,cap=True)
    # 只动铜钟，横销与上悬扣在承重梁上。
    g.tube('Iron',[(x-.559,y,z),(x+.559,y,z)],.095,'746654',12,cap=True)
    for side in (-1,1):
        bx=x+side*.301
        for q in (-1,1):
            h.tube('Cord',crv([(bx,y+.475,z+q*.313),(bx+side*.046,y-.041,z+q*.289),
                               (bx,y-.39,z+q*.124),(x+side*.206,y-.454,z)],4),.043,'9e7c4c',7)
        h.tube('Iron',loop((bx,y-.089,z),.169,X,17),.044,'766850',7,True)
    # 台上留半圈维护木栏，两块红绸的下方分别挂一盏守灯。
    g=C.group('听泉·钟台守灯')
    cable(h,(33.33,11.251,139.82))
    bucket(h,(26.83,11.273,139.74))
    for side in (-1,1):
        prev=None
        for j,(dx,dz) in enumerate([(2.106,-5.164),(3.358,-5.164),(4.219,-5.164),(4.219,-3.266),(4.219,-1.079),
                      (4.219,1.399),(4.219,3.458),(2.612,3.458),(1.067,3.458),(0,3.458)]):
            if dx==0 and side==1:
                p=add((x,11.255,z),(0,0,dz))
            else:
                p=add((x,11.255,z),(side*dx,0,dz))
                tilt=0 if j in (1,5) else sin(2.37*j+side*1.994)
                top=add(p,(.024*tilt,1.048+.061*tilt,-.02*tilt))
                bottom=add(p,(0,-.265,0))
                timber(g,bottom,top,.144,col='876440',lean=.91,cuts=3)
                cap(g,top,.161,.161,side)
                if j in (0,2,6,8):bind(h,bottom,top,.778,.142,count=3,diam=.014,tail=j==0)
                if j in (1,5):
                    a=add(p,(0,1.418,0))
                    # 守灯立在栏柱上，灯座下缘套住铁箍，上沿接住灯底的锥托。
                    g.loft('Iron',[(a[0],a[1]+dy,a[2],r,r) for dy,r in [
                           (-.408,.086),(-.37,.083),(-.347,.046),(-.288,.043),
                           (-.262,.104),(-.235,.111),(-.219,.058)]],'715539',12)
                    g.tube('Gilt',loop(add(a,(0,-.241,0)),.109,Y,12),.008,'987446',5,True)
                    lamp(g,g,a,.721)
                    C.spot(a,.583)
            if prev is not None:
                for dy in (.417,.873):
                    timber(g,add(p,(0,dy,0)),add(prev,(0,dy,0)),.084,col='947350',cuts=1)
                if j in (1,4,7):
                    face=m(X,side) if j==4 else m(Z,-1 if j==1 else 1)
                    moss(h,add(add(lerp(p,prev,.44+.19*side),(0,.928,0)),m(face,.034)),
                         unit(sub(prev,p)),face,.271,.313)
            prev=p

def lamp(g,w,p,s=1):
    """竹篾格网缠在六面灯纸上，开关只控制独立的灯纸网格。"""
    x,y,z=p
    def point(a,h,r):return x+s*r*sin(a),y+s*h,z-s*r*cos(a)
    for h,rad in ((-.221,.154),(.216,.154)):
        g.tube('Iron',[point(0,h-.022,0),point(0,h+.022,0)],rad*s,'524730',12,cap=True)
        g.tube('Gilt',loop(point(0,h,0),rad*s,Y,16),.009*s,'ab804b',5,True)
    g.loft('Iron',[(x,y+dy*s,z,s*r,s*r) for dy,r in [(.228,.194),(.254,.197),(.279,.143),(.314,.084),(.321,.027)]],'5a4835',12)
    g.loft('Iron',[(x,y+dy*s,z,s*r,s*r) for dy,r in [(-.337,.067),(-.293,.092),(-.236,.153)]],'665041',12)
    g.tube('Gold',loop((x,y+.347*s,z),.044*s,Z,10),.009*s,'8d663e',5,True)
    # 内芯有对称半径，包围盒中心与运行时灯位相同。
    def radius(t):return .136+.017*sin(t*pi)
    w.grid('Flame',16,6,lambda u,t:point(u*tau,(t-.5)*.417,radius(t)),
           lambda u,t:mix('ec833a','ffd786',sin(t*pi)**.693),(1,1),True)
    for k in range(8):
        for sign in (-1,1):
            def knot(t):
                a=tau*(k+.136)/8+sign*t*1.612
                return point(a,(t-.5)*.416,radius(t)+.005)
            g.tube('Beam',[knot(j/8) for j in range(9)],.0051*s,'633e21',4)
    for k in range(4):
        g.tube('Gold',[point(tau*k/4,h,.161) for h in (-.233,.221)],.0082*s,'a3804c',5)

def lights_and_posts(C,M,A,lights,guide):
    g=C.group('听泉·铜灯台')
    for i,(x,y,z) in enumerate(lights):
        k,side=guide[i]
        d=A.length(k)
        a=A.aim(d)
        def loc(u,h,v=0):return add((x,y,z),rot((side*u,h,v),a))
        if i<4:
            M.plate(g,loc(.045,-1.441),.592,.551,a,.266,c='857e6d')
            timber(g,loc(0,-1.546),loc(0,-.274),.172,col='8b6c4f')
            bind(g,loc(0,-1.546),loc(0,-.274),.724,.174,count=4,diam=.016)
            g.tube('Iron',[loc(0,-.409),loc(0,-.321)],[.117,.137],'77624f',11,cap=True)
            g.box('Iron',loc(0,-.241),(.36,.053,.361),'695f48',a)
            g.box('Iron',loc(0,-1.28),(.204,.189,.201),'72654c',a)
        else:
            timber(g,loc(.186,-1.586),loc(.186,.423),.119,.141,'836644')
            timber(g,loc(.282,.414),loc(-.092,.409),.067,.061,'ad885e')
            g.tube('Iron',[loc(0,.242),loc(0,.417)],.015,'816342',6)
            for h in (-.763,-.318):
                g.beam('Oak',loc(.217,h),loc(-.038,h),.131,c='896944')
                g.box('Iron',loc(.181,h),(.155,.091,.161),'725e46',a)
            bind(g,loc(.186,-1.586),loc(.186,.423),.924,.129,count=3,diam=.013)
        lamp(g,C.group('听泉·引灯'+str(i+1)),(x,y,z),.81 if i>=4 else .963)

def trestle(C,M,A,d0,d1):
    """依照走向逐段取桥宽。板缝下有托板，吊脚脚桩压入水下。"""
    g=C.group('崖门·听水栈桥')
    h=C.group('听泉·麻结与钉头')
    # 贴合圆弧内外侧的宽窄变化，台阶与台阶之间只留一道暗缝。
    width=1.857
    edges=[d0]
    while edges[-1]<d1-.4:edges.append(edges[-1]+M.r(.172,.279))
    edges.append(d1)
    def support(u,v):
        d=d0+(d1-d0)*v
        return A.point(d,A.pos(d)[3]*(2*u-1),-.047)
    g.grid('Deck',4,55,support,'4c3529',(1.7,8.5),True)
    for j,(a,b) in enumerate(zip(edges,edges[1:])):
        mid=(a+b)*.5
        w=A.pos(mid)[3]+M.r(.041,.117)
        v=M.r(.0,1)
        off=M.r(-.046,.046)
        c=M.one(['ac8973','876752','786054','af9681','99816b','856756','96765d'])
        t=M.r(-.004,.004)
        # 直板对齐两端边，有限倒角抓住潮湿的高光。
        start=len(g.verts);corners=[]
        for drop,inset,shade in [(-.131,.004,.412),(-.019,.003,.626),(-.004,.013,.845),(.001,.018,1.)]:
            ring=[]
            x=w-inset
            for u,d in [(-x,a+inset),(-x,b-inset),(x,b-inset),(x,a+inset),(-x,a+inset)]:
                # 端面沿桥向，表面略顺落差倾斜。
                h0=drop+t+.004*sin(u*3.7+j)
                p=A.point(d,u+off,h0)
                ring.append(p)
                g.point(p,((u+off)*.537+v,(d+j*.21+drop)*.672),tint(c,shade*(.948+.044*sin(5*u+j*10))))
            corners=ring
        g.connect('Deck',start,4,3)
        g.quad('Deck',*corners[:4],c,1.746,(v,.681*j))
        for side in (-1,1):
            # 铆钉与桥下一道纵向大梁同轴。
            p=A.point(mid,side*(width-.438),t-.004)
            h.tube('Iron',[p,add(p,(0,.016,0))],.019,'665d52',6,cap=True)
            if M.r(0,1)<.58:
                x=M.r(.937,w-.17)*side
                q=A.point(mid,x,t+.012)
                size0=M.r(.032,.092)
                s=rot((.057,.002,.437*size0),M.r(-1.16,1.16))
                h.face('Cloth',[q,add(q,s),add(q,rot(s,1.79)),add(q,m(s,-.3))],
                       M.one(['87592c','986627','624f27','95652a']))
            if j%3==1:
                cut=side*(w-.078)
                p=A.point(mid,cut,-.015)
                h.tube('Beam',[p,A.point(mid,cut*.91,-.003),A.point(mid,cut*.813,-.009)],
                       [.009,.012,.001],'492f22',4)
    # 两岸的三角撑随桥面坡度抬起。栏板由木栓固定在外侧。
    frames=[]
    for side in (-1,1):
        prev=None
        count=13
        for i in range(count+1):
            d=d0+(d1-d0)*i/count
            if i not in (0,count):d+=M.r(-.131,.127)
            if side<0:frames.append(d)
            elif i%2==0:d=frames[i]
            aim=A.aim(d)
            q=A.bank(d,side,-.061)
            u=(M.r(-.034,.034),M.r(1.016,1.169),M.r(-.023,.026))
            top=add(q,u)
            base=add(q,(0,-.577,0))
            timber(g,base,top,.163,.174,M.one(['75533a','805d45','936c4b','937654']),lean=.882)
            cap(h,top,.168,.176,side)
            if i%2==0:
                h.box('Iron',add(q,(0,-.108,0)),(.186,.094,.193),'564535',aim)
                bind(h,base,top,.839,.157,.166,4,.0139,tail=i%4==0)
                foot=A.point(d,1.387*side,-5.7)
                timber(g,foot,A.point(d,1.405*side,-.31),.336,.309,'916a49',cuts=3)
                if side<0:
                    timber(g,A.point(d,-2.031,-.419),A.point(d,2.031,-.419),.317,.224,'815b40')
                    timber(g,A.point(d,-1.396,-2.8),A.point(d,1.38,-.53),.173,.224,'815c40')
                    timber(g,A.point(d,1.399,-2.74),A.point(d,-1.395,-.53),.173,.224,'735338')
                if i:
                    timber(g,A.point(last_d,1.384*side,-.584),A.point(d,1.381*side,-3.012),.213,.224,'7d5d3e')
                    timber(g,A.point(last_d,1.384*side,-2.811),A.point(d,1.381*side,-.534),.218,.18,'805e43')
                last_d=d
            if prev:
                prev_d,lo,hi=prev
                timber(g,A.point(prev_d,side*1.419,-.23),A.point(d,side*1.419,-.23),.248,.263,'886447')
                for dy,thick in ((.401,.092),(.856,.129)):
                    a=add(lo,(0,dy,0));b=add(q,(0,dy,0))
                    timber(g,a,b,thick,.125,'9c805d' if dy>.5 else '836851',cuts=3)
                    for k in (.089,.921):
                        h.tube('Iron',[lerp(a,b,k),add(lerp(a,b,k),rot((-.094*side,0,0),aim))],.022,'554933',7,cap=True)
                    if i%3!=1 and dy>.5:
                        # 背阴角落青苔从缝里垂挂，留出行路的内侧。
                        r=M.r(.167,.742)
                        moss(h,add(lerp(a,b,r),rot((side*.046,.077,0),aim)),
                             unit(sub(b,a)),rot((side,0,0),aim),.317+.094*sin(i),.313)
                        for j in range(7):
                            t=r+M.r(-.071,.08)
                            p=add(lerp(a,b,t),rot((side*.054,.047,0),aim))
                            tip=add(p,rot((side*.048,-M.r(.117,.432),M.r(-.061,.104)),aim))
                            h.tube('Bark',[p,lerp(p,tip,.44),tip],[.022,.014,.001],M.one(['809049','64642c','5c652a','524d20']),4)
                if i%4==1:
                    h.tube('Cord',crv([hi,add(lerp(hi,top,.477),(0,-.292,.067)),top],5),.018,'a27a4a',5)
            prev=(d,q,top)

def tiled_roof(g,q,span,height,depth,seed,fine):
    """悬山顶。板瓦、筒瓦和檐口端面沿同一条起翘曲线排列。"""
    w=span+.997
    mid=-.781
    for side in (-1,1):
        def pt(u,t,dy=0):
            e=(2*u-1)**4
            lift=height+.973*t*t+.342*t+e*(.333-.25*t)
            return q((u-.5)*w*(1-.049*t),lift+dy,mid+side*depth*(1-t))
        def color(u,v):
            moisture=.76+.136*cos(u*37+seed)+.031*sin(u*109+v*9+seed)
            return tint('84939a',moisture*(.71+.34*v))
        n=round(w/.236)
        g.grid('Roof',n,8,lambda u,t:pt(u,t),color,(w*.37,1.318),side<0)
        border=[pt(u/n,0,-.113) for u in range(n+1)]
        g.tube('Beam',border,.092,'705236',7,uvsize=1.477)
        for i in range(n+1):
            u=i/n
            line=[pt(u,j/6,.034) for j in range(7)]
            if side>0 or fine:
                g.tube('Roof',line,.047,tint('8a9190',.74+.135*sin(i*3.79+seed)),6,uvsize=1.11,cap=True)
            if i%2==1:
                g.beam('Oak',pt(u,.002,-.193),pt(u,.51,-.124),.087,.136,'846046',1.625)
            if side>0:
                g.tube('Roof',[pt(u,0,-.012),pt(u,-.023,-.02)],.072,'9d9c94',9,cap=True)
                if fine:
                    g.tube('Roof',[pt(u,-.023,-.02),pt(u,-.027,-.02)],.041,'686c62',8,cap=True)
        for u in (0.,1.):
            g.tube('Roof',[pt(u,t/9,.03) for t in range(10)],.091,'687377',8,uvsize=.682)
            g.tube('Oak',[pt(u,t/9,-.09) for t in range(10)],.107,'745236',7,uvsize=1.147)
        if side>0:
            for u in (.136+.094*seed,.576-.06*seed,.898+.041*seed):
                tangent=unit(sub(pt(u+.01,0),pt(u-.01,0)))
                out=unit(sub(pt(u,0),pt(u,.065)))
                moss(g,pt(u,-.014,-.018),tangent,out,.329+.119*sin(17*u),.561)
            # 板瓦接缝向后逐渐减薄，细影线不与正面筒瓦齐平。
            for t in (.121,.247,.381,.539,.713,.877):
                g.tube('Roof',[pt(j/14,t,.004) for j in range(15)],.017,'686d70',4,uvsize=1.125)
    g.tube('Roof',[q((t/16-.5)*w*.96,height+1.42+.104*(t/8-1)**4,mid) for t in range(17)],.108,'9d9d93',9,cap=True)
    for side in (-1,1):
        g.tube('Roof',[q(w*side*s,height+1.399+r,mid) for s,r in ((.428,.004),(.462,.164),(.483,.345),(.481,.421))],[.14,.119,.074,.031],'837d6e',8)

def basket(g,p,size,high,seed,full=True):
    """竹筐腹部经纬交织，底小口大。"""
    x,y,z=p
    def rim(u,t):
        a=t*tau*.053+u*tau
        r=(.854+.139*t+.056*sin(t*pi*1.2))*(1+.032*sin(5*a+seed))*size
        return x+r*cos(a),y+high*t,z-r*sin(a)
    g.grid('Sack',13,6,rim,lambda u,t:tint('a08756',.76+.11*sin(u*49+seed)+.07*t))
    for i in range(13 if full else 9):
        u=i/(13 if full else 9)
        g.tube('Cord',[rim(u,j/6) for j in range(7)],.0137,'735433',4)
    for j in range(8 if full else 4):
        v=j/(7 if full else 3)
        g.tube('Cord',[rim(k/16,v) for k in range(17)],.012 if v<1 else .026,'b99054',5,True)
    g.tube('Cord',[(x,y+.089*high,z),(x,y+.93*high,z)],size*.871,'61462b',12,cap=True)

def bundled(C,g,p,r):
    """包身压出绳槽，缝线和束带直接取包身截面，大小不一也能贴合。"""
    start=len(g.verts)
    C.sack(g,p,r)
    seed=p[0]*3.195+p[2]*1.413
    for j in range(11):
        for i in range(13):
            idx=start+13*j+i
            v=g.verts[idx]
            # 布口和底边染深，折起来的麻布在束带下收紧。
            k=.901 if j==4 else 1+.038*cos(5*tau*i/12+j*2.43+seed)
            g.verts[idx]=(p[0]+(v[0]-p[0])*k,v[1],p[2]+(v[2]-p[2])*k)
            t=.836+.081*cos(3.7*i+j+seed)-.158*(j in (0,4,7))
            g.col[idx]=(*tint(g.col[idx][:3],t),255)
        g.verts[start+13*j+12]=g.verts[start+13*j]
        g.col[start+13*j+12]=g.col[start+13*j]
    def thread(i,j):
        v=g.verts[start+13*j+i]
        return add(v,m(unit((v[0]-p[0],0,v[2]-p[2])),.006))
    g.tube('Cord',[thread(i,4) for i in range(13)],.01,'80552e',5,True)
    for i in (0,2):
        g.tube('Cord',[thread(i,j) for j in range(1,8)],.0058,'775438',4)
    tip=thread(1,4)
    g.tube('Cord',[tip,add(tip,(.038,-.02,-.019)),add(tip,(.048,-.082,-.032)),
                   add(tip,(.053,-.13,-.026))],[.012,.009,.007,.004],'ab844e',5)

def crock(g,p,r,k):
    """手拉坯的深色坛。肩部的棱线、釉口和暗内壁在背光时仍有轮廓。"""
    x,y,z=p
    h=.323+.038*cos(1.9*k+.393)
    shoulder=.286+.129*cos(2.13*k)
    clay=('90623e','4c6556','854c33','6c5136','67705c')[k]
    rows=[(0,.595),(.045,.613),(.076,.554),(.147,.698),(.389,.946),
          (.59,1),(.653,.971),(.676,.986),(.711,.94),(.81,.694),(.855,shoulder+.13),
          (.93,shoulder+.113),(.95,shoulder+.195),(.987,shoulder+.17),(1,shoulder+.107),
          (.977,shoulder+.037),(.842,shoulder+.045),(.722,.71),(.237,.56),(.231,.006)]
    def fired(u,v):
        i=round(v*(len(rows)-1))
        deep=.37 if i>14 else 1
        c='a67f55' if i in (0,1,2,7,12,14) else clay
        return tint(c,(.891+.091*sin(19*u+v*21+k)+.094*cos(41*u-12*v))*deep)
    def wheel(v,u,t):
        f=.996+.026*sin(3*tau*u+k)+.017*cos(7*tau*u+t*6)
        return x+(v[0]-x)*f,v[1]+.002*sin(5*tau*u+k)*t,z+(v[2]-z)*f
    g.loft('Gloss',[(x,y+h*f,z,r*w,r*w) for f,w in rows],fired,13,wheel)
    for i in (-1,1):
        path=[add(p,rot((r*w*i,h*t,0),1.13+.519*k)) for w,t in
              ((.746,.759),(1.061,.828),(1.174,.777),(1.074,.682),(.933,.663))]
        g.tube('Gloss',path,.013,clay,5)
    if k in (0,2,4):
        def seal(u,v):
            # 一方布从坛口向外翻，窄处由草索勒紧。
            j=round(v*4)
            wave=.054*sin(u*tau*6+k)+.039*sin(u*tau*4)
            t=(.816-.066*abs(sin(tau*2*u)),.916,.975,1.009,1.018)[j]
            s=(.804+wave,shoulder+.163,shoulder+.217+wave*.44,shoulder+.112,.006)[j]
            return x+r*s*cos(tau*u),y+h*t+.102*h*wave,z-r*s*sin(tau*u)
        g.grid('Sack',16,4,seal,lambda u,v:tint('984333' if k==4 else 'a68051',.851+.163*sin(u*24+k)))
        g.tube('Cord',[seal(i/16,.25) for i in range(17)],.008,'644429',4,True)

def stalls(C,M):
    """近层有货架和吊筐，沿岩缝向后分为两段高低错开的仓房。"""
    g=C.group('听泉·栈阁木架')
    f=C.group('听泉·格窗和货架')
    goods=C.group('听泉·转运吊篮')
    plans=[
        # 横向、台高、进深、开间数、间宽、旋转、檐高
        (21.691,10.831,134.124,3,2.169,.091,2.813),
        (20.944,14.786,137.512,5,2.241,-.036,3.158),
        (21.921,14.446,146.673,3,1.987,.412,2.794),
    ]
    for level,(x,y,z,n,bay,angle,H) in enumerate(plans):
        span=n*bay
        a=angle-pi*.5
        def q(u,h,v=0):return add((x,y,z),rot((u,h,-v),a))
        def box(mat,uv,dim,color,repeat=1.9):
            f.box(mat,q(*uv),dim,color,a,repeat,offset=(M.r(.1,1.3),M.r(.1,1.4)))
        def bar(p1,p2,w=.086,d=None,color='936744'):
            g.beam('Oak',q(*p1),q(*p2),w,d or w,color,1.714)
        # 悬挑梁与托木插进岩槽。多余的梁头显示在外廊正面。
        for j in range(n+1):
            u=(j-n*.5)*bay
            p=q(u,-.464,1.236)
            rise=3.673 if level==0 else 3.79
            foot=q(u,-rise,-.07 if level==0 else -.681)
            timber(g,foot,q(u,-.124,1.113),.172,col='725534')
            timber(g,q(u,-.213,-2.369),q(u,-.213,1.517),.179,.271,'916945')
            if level==0:
                timber(g,q(u,-4.19,1.103),q(u,-.207,1.12),.214,col='775239')
                g.box('Iron',q(u,-1.918,1.117),(.254,.111,.248),'554a37',a)
            else:
                timber(g,q(u,-4.188,-.715),q(u,.193,-.699),.213,.194,'725034')
                bar((u,-1.929,.091),(u,-.491,.011),.142)
            if j<n:
                bar((u,-.37,1.117),(u+bay,-.387,1.117),.185,.222)
                bar((u,-1.836,-.242),(u+.47*bay,-.306,.653),.094)
                bar((u+bay,-1.914,-.142),(u+.462*bay,-.276,.747),.096)
            timber(g,q(u,-.197,1.17),q(u,H+.039,1.17),.132,.152,'76533b')
            if j%2==0:
                bind(g,q(u,-.197,1.17),q(u,H+.039,1.17),.338,.143,count=3,diam=.013)
            for t in (0.,1.13):
                box('Beam',(u,H-.248,t),(.305,.188,.287),'89613f')
                box('Beam',(u,H-.146,t),(.463,.101,.391),'ab7749')
                box('Deck',(u,H-.048,t),(.629,.083,.582),'765434')
                bar((u,H-.688,t),(u,H-.198,t+.45),.093)
            # 穿斗式内排柱与开间共同承托檐梁。
            box('Beam',(u,H*.492,-.044),(.184,H+.16,.183),'674028')
            bar((u,H-.086,-1.478),(u,H-.086,1.762),.147,.144)
            if j<n:bar((u,H-.609,1.17),(u+.574,H-.104,1.17))
            if j>0:bar((u,H-.618,1.17),(u-.561,H-.104,1.17))
        # 阴影里能看清廊道纵向铺板、窗棂与窗后的纸灯。
        for j in range(10):
            box('Deck',(0,-.063,1.215-j*.234),(span+.355,.125,.226),M.one(['9d7551','77533a','916847']))
        box('Planks',(0,H*.466,-1.717),(span,H*.978,3.098),'6f533d')
        for dy in (.101,H-.361,H-.11):
            box('Beam',(0,dy,.035),(span+.114,.143,.188),'785139')
        for j in range(n):
            u=(j+.5-n*.5)*bay
            shade=level==0 and j==0 or level==1 and j in (0,3) or level==2 and j==1
            box('Deck',(u,H*.471,-.058),(bay-.189,H-.377,.151),M.one(['866343','815b3c','6b4528']))
            c=M.one(['e89853','ffae54','ea8033','e9a058'])
            if not shade:
                box('Paper',(u,1.647,.042),(bay-.409,1.191,.032),c)
                C.spot(q(u,1.647,.184),.614)
            for t in (-1,1):
                box('Beam',(u,1.647+.627*t,.082),(bay-.259,.067,.078),'7f5534')
            count=10 if level<2 else 7
            for i in range(count+1):
                box('Beam',(u+(bay-.409)*(i/count-.5),1.647,.099),(.029 if i%3 else .051,1.229,.059),'6e4827')
            for i in range(7):
                box('Beam',(u,1.162+i*.161,.093),(bay-.399,.027,.039),'643e24')
            if level>0 or j==0:
                for dy in (.169,.724):
                    bar((u-bay*.5,dy,1.197),(u+bay*.5,dy,1.197),.067)
                for k in range(3):
                    box('Oak',(u+(k-1)*bay*.25,.394,1.201),(.052,.581,.053),'866244')
            if j==1:
                upper=q(u+.668,H-.323,1.946)
                bar((u+.668,H-.297,.083),(u+.668,H-.297,2.053),.097)
                p=q(u+.668,1.265,1.94)
                basket(goods,p,.271,.389,j+level+1)
                for sign in (-1,1):
                    goods.tube('Cord',[upper,add(upper,(0,-.527,0)),q(u+.668+sign*.268,1.637,1.94)],.014,'98724c',5)
            if level==0:
                if j==0:
                    for k in range(4):
                        box('Deck',(u,.271+k*.519,.623),(bay-.159,.096,.594),M.one(['805638','755035','8f663d']))
                    for sign in (-1,1):
                        box('Oak',(u+(bay/2-.127)*sign,.996,.839),(.081,2.067,.084),'845936')
                    for k in range(3):
                        for i in range(3):
                            if k==2 and i==0:continue
                            p=q(u+(i-1)*.557,.318+k*.519,.659)
                            if k==1:
                                bundled(C,goods,p,.168)
                            else:
                                w=M.r(.094,.161)
                                crock(goods,p,w,i+k)
                elif j==1:
                    for k in range(4):
                        bundled(C,goods,q(u+(k%2-.5)*.673,.012,.452+.46*(k//2)),M.r(.214,.269))
                    bundled(C,goods,q(u+.152,.41,.593),.221)
                    C.barrel(goods,q(u-.873,.01,.872),.249,.742)
                else:
                    for k in range(2):
                        basket(goods,q(u-.181+k*.613,.019,.772),.236,.577,k+2,False)
        tiled_roof(f,q,span,H,2.644,level*.521,level<2)
        if level==1:
            # 下层吊货、上层放绳的两架滑轮，绳向与篮架对齐。
            u=1.472
            bar((u,2.467,-.576),(u,2.473,2.231),.152,.151)
            bar((u,1.486,1.117),(u,2.457,1.88),.083)
            t=q(u,2.295,2.097)
            goods.tube('Iron',[add(t,(-.082,0,0)),add(t,(.082,0,0))],.163,'7c6a4b',13,cap=True)
            p=q(u,-1.708,2.08)
            basket(goods,p,.419,.543,3.)
            for sign in (-1,1):
                goods.tube('Cord',[t,q(u,-.264,2.079),q(u+.389*sign,-1.192,2.079)],.019,'b49463',6)
            # 从盐架一侧搭到上层的竹梯。
            u=-3.391
            for sign in (-1,1):
                bar((u-.606+sign*.312,-4.091,1.911),(u+sign*.312,.829,1.603),.071)
            for j in range(14):
                k=j/14
                bar((u-.606*(1-k)-.397,-4.011+4.817*k,1.911-.308*k),
                    (u-.606*(1-k)+.397,-4.011+4.817*k,1.911-.308*k),.054)
