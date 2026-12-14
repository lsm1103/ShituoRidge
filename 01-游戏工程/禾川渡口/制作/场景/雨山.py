"""雨山。道路、山石与植被共用同一套米制尺度，供岭上和禾川调用。"""
from 坊 import *
rand=random.Random(401003)
r=rand.uniform
one=rand.choice
samples=dict(np.load(Path(__file__).resolve().parents[1]/'材质/岩样.npz'))

with (Path(__file__).resolve().parents[1]/'材质/崖岸.bin').open('rb') as stream:
    if stream.read(4)!=b'CS01':raise ValueError('崖岸几何的版本不符')
    while True:
        tag=stream.readline().strip()
        if not tag:break
        samples[tag.decode('ascii')]=np.load(stream,allow_pickle=False)

def scan(g,pos,half,key,angle=0,col='eeedeb',tilt=0):
    # 曲线外侧露出的岩样保留原扫描纹理和顶点法线，斜切在物体坐标内完成。
    a=samples[key]; t=samples[key+'t']
    h=np.asarray(half,dtype='f4'); axes=np.array([rot(X,angle),Y,rot(Z,angle)],dtype='f4')
    v=a[:,:3]*h; n=a[:,3:6]/h
    if tilt:
        v[:,1]+=v[:,0]*tilt
        n[:,0]-=n[:,1]*tilt
    n=n@axes; n/=np.maximum(.0001,np.linalg.norm(n,axis=1,keepdims=True))
    start=len(g.verts)
    g.verts.extend((v@axes+np.array(pos,dtype='f4')).tolist());g.norm.extend(n.tolist())
    g.uv.extend(a[:,6:].tolist());g.col.extend([(*color(col),255)]*len(v))
    mat='Rift' if key.startswith('wall') else 'Lichen' if key.startswith('m') else key[:-1]
    g.tri[mat].extend((t+start).ravel().tolist())

def clump(g,p,s,lod=1,turn=None,c=None):
    if type(s) not in (list,tuple):s=(s,s*r(.56,1.2),s*r(.58,1.36))
    scan(g,p,s,'m'+str(rand.randrange(7))+str(lod),r(0,tau) if turn is None else turn,c or tint('dcdfdd',r(.64,1.05)),r(-.28,.28))

def block(g,p,s,angle=0,dip=.26,col='9fadba',mat='Crag',N=9,steep=0,*,cap=True):
    """多组节理交叠的基岩。块顶敲平，立面斜切，多条碎裂面随主层走向。"""
    wx,h,d=s
    seed=r(0,27); bend=r(-.32,.32)
    layers=[(-1,.61),(-.71,.93),(.15,1),(.76,.89),(.945,.63),(1,.05)]
    if N<8:layers=[(-1,.77),(.39,1),(.89,.76),(1,.045)]
    rim=[]
    for i in range(N):
        a=(i+r(-.24,.24))*tau/N; x=cos(a); z=-sin(a)
        k=r(.88,1.09)/(abs(x)**4+abs(z)**4)**.25
        rim.append((x*k,z*k,r(-.13,.116)))
    start=len(g.verts)
    extent=max(wx,h,d)
    cuts=(4 if N>=18 else 3 if N>=12 else 2) if extent>3 else 1
    rings=[]
    for j in range(len(layers)-1):
        for k in range(cuts):
            rings.append(tuple(a+(b-a)*k/cuts for a,b in zip(layers[j],layers[j+1])))
    rings.append(layers[-1])
    n=cuts*N
    for j,(v,w) in enumerate(rings):
        for i in range(n if cap else n+1):
            a=i//cuts%N;t=i%cuts/cuts
            x,z,e=lerp(rim[a],rim[(a+1)%N],t)
            x*=w;z*=w
            xx=wx*(x+v*bend);zz=d*(z+v*steep)
            yy=h*(v+e*w)
            u=seed+a+t
            cleft=sin(xx*.469+zz*.738+yy*.114+seed)+.44*sin(1.34*xx+.73*yy+2.14*zz+seed)+.274*cos(4.13*xx-1.219*yy+2.7*zz+seed)
            strata=sin(yy*.90+.187*xx+seed)+.403*sin(3.21*yy-.723*xx+.3*zz+seed)
            crimp=(.061*cleft+.031*strata+.033*sin(u*4+v))*(.61+.39*w)
            xx+=wx*crimp*x
            zz+=d*crimp*z
            yy+=h*(.024*cleft+.037*w*cos(1.43*v+2.76*u+seed))+dip*xx
            q=add(p,rot((xx,yy,zz),angle))
            uv=(seed+i/N/cuts*(wx+d)*.58,seed+v*h*.287+.15*xx+.081*zz)
            if cap:
                # 岩材按世界坐标三向投影。备用纹理坐标也沿倾斜岩层展开，首尾共用同一点。
                uv=(seed+.18*xx+.061*yy,seed+.18*zz-.112*yy)
            g.point(q,uv,tint(col,.69+.18*v+.082*cleft+.063*strata))
    if not cap:
        # 亭下迎水坡只取包含首尾两列的放样网格，供后续曲线重建。
        g.connect(mat,start,n,len(rings)-1)
        return

    faces=g.tri[mat]
    top=start+(len(rings)-1)*n
    side_start=len(faces)
    for row in range(start,top,n):
        for i in range(n):
            a=row+i;b=row+(i+1)%n
            faces.extend((a,b,a+n,b,b+n,a+n))
    side_end=len(faces)
    old_top=g.verts[top:top+n]

    def close(row,side):
        # 顶口只剩岩宽的百分之五，若把侧壁的高频扰动一路带到轴心，会长出一圈尖刺。
        # 沿原有倾角取平均截面，高度只在小顶口内收平。底端保留破口，往里渐次磨圆。
        axis=add(p,rot((side*wx*bend,0.,side*d*steep),angle))
        tilt=rot((dip+.036*cos(seed),0.,.028*sin(seed)),angle)
        edge=list(range(row,row+n))
        levels=[g.verts[i][1]-dot(sub(g.verts[i],axis),tilt) for i in edge]
        level=sum(levels)/n
        if side<0:
            level-=min(.037*h,.064*min(wx,d),.68*(level-min(levels)))
        center=(axis[0],level,axis[2])
        tint0=tuple(sum(g.col[i][k] for i in edge)/n for k in range(3))
        if side<0:tint0=tint(tint0,.94)
        def uv(q):
            x,y,z=rot(sub(q,p),-angle)
            return seed+.18*x+.061*y,seed+.18*z-.112*y
        if side>0:
            for i in edge:
                x,_,z=g.verts[i]
                y=level+dot(sub(g.verts[i],axis),tilt)
                g.verts[i]=(x,y,z)
                g.uv[i]=uv(g.verts[i])

        def emit(a,b,c):
            faces.extend((a,b,c) if side>0 else (b,a,c))

        # 越接近中心，圆周越短。每次隔一个点收一圈，避免几十条长瘦三角形挤向同一顶点。
        first=len(faces)
        while len(edge)>12 or (side<0 and len(edge)==n and n>=5):
            inner=[]
            for i in edge[::2]:
                q=lerp(center,g.verts[i],.53)
                y=level+dot(sub(q,center),tilt)
                q=(q[0],y+.53*(q[1]-y),q[2])
                inner.append(g.point(q,uv(q),mix(tint0,g.col[i],.53)))
            for k,a in enumerate(inner):
                b=inner[(k+1)%len(inner)]
                left=edge[2*k];mid=edge[(2*k+1)%len(edge)]
                emit(left,mid,a)
                if 2*k+1<len(edge):
                    emit(mid,edge[(2*k+2)%len(edge)],b)
                emit(mid,b,a)
            edge=inner
        last=g.point(center,uv(center),tint0)
        for i,a in enumerate(edge):
            emit(a,edge[(i+1)%len(edge)],last)

        # 紧邻顶口的侧面可能比顶面大数十倍。等权混合单位面法线，避免窄口被侧壁压黑。
        def normal(a,b,c):
            return unit(cross(sub(g.verts[b],g.verts[a]),sub(g.verts[c],g.verts[a])))
        adjacent=defaultdict(list)
        for i in range(first,len(faces),3):
            tri=faces[i:i+3]
            fn=normal(*tri)
            for k in tri:adjacent[k].append(fn)
        ns={k:tuple(map(sum,zip(*group))) for k,group in adjacent.items()}
        belt=side_end-6*n if side>0 else side_start
        for i in range(belt,belt+6*n,3):
            tri=faces[i:i+3]
            fn=normal(*tri)
            for k in tri:
                if k in ns:ns[k]=add(ns[k],fn)
        for k,group in adjacent.items():
            v=unit(ns[k])
            # 锐角处沿封口朝向扶回法线，至少留出一个正的面向分量。
            lift=max(-dot(v,f)/max(1e-9,side*f[1]) for f in group)
            g.norm[k]=unit(add(v,(0,side*max(0.,lift+.03),0)))
    close(top,1)
    close(start,-1)
    # 林相按原岩面面积和原点数确定。这里只记发生改变的顶圈和封口索引段，导出仍用完整网格。
    if not hasattr(g,'_rock_caps'):g._rock_caps=[]
    extra=len(g.verts)-start-len(rings)*(n+1)
    g._rock_caps.append((mat,side_end,len(faces),top,old_top,extra))

def plate(g,p,w,d,angle=0,t=.22,slant=0,c=None,mat='Slate',q=.11,side=0):
    """单块青石。每张石面有自己的分缝、风化角、倒角和反光倾角。"""
    hx=w*.5; hz=d*.5
    def chip():return r(.022,1)*min(w,d)*q
    pts=[(-hx,-hz+chip()),(-hx,hz-chip()),(-hx+chip(),hz),(hx-chip(),hz),
         (hx,hz-chip()),(hx,-hz+chip()),(hx-chip(),-hz),(-hx+chip(),-hz)]
    edge=min(.026,.056*d,.039*w)
    pts=[(x+r(-1,1)*edge*.4,z+r(-1,1)*edge*.52,r(-.009,.008)) for x,z in pts]
    a0=len(g.verts)
    u=r(0,2);v=r(0,3);b=r(-.023,.023); f=r(-.024,.024)
    c=c or tint(one(['91a2b9','b4b8bc','91887f','b3bbc6','ababa9']),r(.69,1.02))
    for j,(drop,inset,shade) in enumerate([(-t,-.007,.33),(-edge*1.2,0,.77),(0,edge,1)]):
        for i,(x,z,y) in enumerate(pts):
            xx=x*(1-inset/hx);zz=z*(1-inset/hz)
            off=rot((xx,0,zz),angle)
            pp=add(p,(off[0],drop+off[2]*slant+off[0]*side+f*xx+b*zz+y,off[2]))
            g.point(pp,(u+xx*.681,v+(zz+drop)*.675),tint(c,shade*r(.89,1.04)),unit((-side-f,1,-slant-b)) if j==2 else None)
    g.point(add(p,(0,r(.001,.008),0)),(u,v),c,unit((-side-f,1,-slant-b)))
    a=g.tri[mat]
    for i in range(8):
        j=(i+1)%8
        for k in (a0,a0+8):a.extend((k+i,k+j,k+8+i,k+j,k+8+j,k+8+i))
        a.extend((a0+16+i,a0+16+j,a0+24))

def shard(g,p,s,c=None):
    if c is None:c=one(['544e48','625547','857567','7e868d','635f5c','97a1ab'])
    a=r(0,tau);k=r(.42,.86)
    pts=[add(p,rot((cos(i*tau/5)*s*r(.67,1.24),-s*.3,k*sin(i*tau/5)*s),a))for i in range(5)]
    pts.reverse();base=len(g.verts)
    for v in pts:g.point(v,(v[0],v[2]),tint(c,.63))
    g.point(add(p,(s*.27,s*r(.46,1.16),s*.13)),(.5+p[0],.5+p[2]),c)
    for i in range(5):g.tri['Slate'].extend((base+i,base+(i+1)%5,base+5))

def blade(g,mat,p,d,side,uv,c,bend=0,up=.4):
    x1,y1,x2,y2=uv
    if not bend:
        n=unit(add(m(Y,up),unit(cross(side,d))))
        g.face(mat,[sub(p,side),add(p,side),add(add(p,d),side),sub(add(p,d),side)],c,[(x1,y1),(x2,y1),(x2,y2),(x1,y2)],n)
        return
    base=len(g.verts)
    for i in range(3):
        t=i*.5;center=add(add(p,m(d,t)),m(Y,bend*sin(pi*t)))
        u=unit(add(m(Y,up),unit(cross(side,add(d,m(Y,bend*cos(pi*t)*2))))))
        for k in (-1,1):g.point(add(center,m(side,k)),(x1 if k<0 else x2,y1+(y2-y1)*t),tint(c,.61+.39*t),u)
    g.connect(mat,base,1,2)

def fern(g,p,s,mode=0,count=7):
    a=r(-pi,pi)
    for j in range(count):
        an=a+j*2.4;h=s*r(.61,1.09)
        if mode==0:
            x=one([.154,.363,.576,.783])
            blade(g,'Fern',p,rot((0,h*r(-.18,.78),h*.743),an),rot((h*.101,0,0),an),(x-.104,.067,x+.103,.96),tint('afb973',r(.84,1.26)),h*.347)
        elif mode==1:
            blade(g,'Leaf',p,rot((0,h*r(-.08,1),h*.717),an),rot((h*.19,.013,0),an),(.16,.592,.337,.993),tint('a3b165',r(.73,1.16)),h*.224)
        else:
            blade(g,'Grass',p,rot((0,h,h*.174),an),rot((h*1.13,0,0),an),(.194,.111,.486,.242),tint('cfc480',r(.61,1.04)),0,.79)

def scrub(g,p,s,full=1):
    """长在石隙里的杂木。内层阴影冠与外层叶簇相互遮挡。"""
    a=r(0,tau)
    c=one(['79814d','696e4d','6d7648','98904c','545e40'])
    for i in range(3 if full else 2):
        k=s*r(.56,1.13);an=a+i*2.1
        pt=add(p,rot((0,k*.428,.39*s),an))
        if full:g.tube('Bark',[p,pt],.024*s,'796344',4)
        for j in range(5 if full else 3):
            ang=an+j*2.4
            blade(g,'Spray',add(pt,rot((0,-k*.5,.168*k),ang)),rot((0,k,k*r(.14,.71)),ang),rot((.728*k,0,0),ang),(0,0,1,1),tint(c,r(.91,1.36)),0,.76)

def crown(g,p,w,level=1):
    # 层状松针，近处能分辨枝梢，崖顶只保留轮廓。
    a=r(0,tau);c=one(['8b965b','72774b','596642','797c4e','636f4f'])
    for i in range([4,7,11][level]):
        t=a+i*2.4;u=r(.65,1.18)
        side=rot((w*u,0,w*.098),t)
        down=rot((0,w*r(.4,.76),w*r(.45,1.44)),t)
        blade(g,'Spray',add(p,rot((0,-.25*w,-.21*w),t)),down,side,(0,0,1,1),tint(c,r(.72,1.14)),0,.67)
    if level==2:
        for j in range(24):
            t=a+j*2.4
            h=w*r(.236,.51)
            q=add(p,rot((0,r(-.06,.27)*w,r(.36,.86)*w),t))
            blade(g,'Cedar',q,rot((0,h*r(.37,1.04),h),t),rot((.33*h,0,0),t),(.007,.571,.23,.993),tint(c,r(1.56,2.15)),0,.64)

def pine(g,p,h,bend=-.15,an=0,k=1,*,close=False):
    # 老松由根盘到主脉、侧枝、小枝，再到簇生的针叶。横生枝按根部方向生长。
    def at(x,y,z):return add(p,rot((x*h,y*h,z*h),an))
    trunk=[at(0,-.113,0),at(.02,.122,0),at(bend*.152,.322,.072),at(bend*.54,.536,-.018),at(bend*.63,.68,.023),at(bend*.837,.798,.054),at(bend,1,.017)]
    if k:
        pts=crv(trunk,4 if k==2 else 2)
        radius=[h*(.043*(1-j/(len(pts)-1))**1.14+.0038)*r(.927,1.07) for j in range(len(pts))]
        if close and k==1:
            # 断崖孤松贴着松亭的屋脊入镜。加密枝节，保留旧主干的折点和每一根分枝的位置。
            state=rand.getstate()
            pine_arm(g,trunk,.043*h,'85654a',6,tip=True)
            rand.setstate(state)
        else:g.tube('Bark',pts,radius,'917a61',12 if k==2 else 7,uvsize=1.07)
    else:g.tube('Pine',trunk[::2],[.045*h,.029*h,.013*h,.004*h],'645444',4,uvsize=3)
    if k==2:
        for i in range(11):
            a=i*2.4
            pts=[at(0,.214,0),at(.053*cos(a),.029,.06*sin(a)),at(.108*cos(a),.007,.119*sin(a)),at(.198*cos(a),-.116,.174*sin(a))]
            g.tube('Bark',crv(pts,3),[h*(.0203-.00194*i) for i in range(10)],'987454',8,uvsize=.84)
        for i in range(18):
            t=i*tau/18
            arr=[]
            for j,pt in enumerate(crv(trunk,6)[:22]):
                a=t+.57*sin(4*j/21+.8*i)+j*.017;s=h*(.044*(1-j/36)**1.25)
                arr.append(add(pt,(s*cos(a),s*r(-.177,.127),s*sin(a))))
            g.tube('Bark',arr,[h*(.008-.005*j/21)for j in range(22)],one(['655747','735837','887762','735939']),5,uvsize=1.31)
    count=[4,7,12][k]
    for j in range(count):
        t=j*2.399+an;f=j/count;root=trunk[2+int(f*4)]
        u=r(.64,1.29)*(1-.51*f)
        out=rot((0,0,h*u),t);q=m(X,bend*h*(1-f)*.32)
        joint=add(root,add(m(out,.16),add(m(q,.6),m(Y,h*r(.013,.115)))))
        tip=add(root,add(m(out,.417),add(q,m(Y,h*r(.12,.258)))))
        if k or j%2==0 or (g.name=='崖冠·云林' and p[2]<84 and h>6):
            # 崖冠前沿的高松露在天际线上，保留四条承叶枝。简化主干只保留偶数节，
            # 奇数节应按原分叉高度落在实际干线上，枝梢及其针叶仍在原位。
            if not k and j%2:
                low,high=trunk[j+1],trunk[j+3]
                root=lerp(low,high,(root[1]-low[1])/(high[1]-low[1]))
            tr=[root,joint,add(lerp(joint,tip,.72),rot((.055*h,-.052*h,0),t)),tip]
            if close:
                state=rand.getstate()
                pine_arm(g,tr,h*u*.016,'8e704e',8)
                if k==1:
                    source=crv(tr,8)
                    for n in range(3):
                        org=source[7+6*n]
                        vec=rot((0,.058*h,.099*h),t+(-1 if n%2 else 1)*(.86+.09*j))
                        end=add(org,vec)
                        pine_arm(g,[org,add(lerp(org,end,.531),m(Y,-.15)),end],h*.0046,'897032',4,True)
                        needles(g,end,unit(vec),h*(.023+.014*n),53978+j*3+n)
                rand.setstate(state)
            else:
                g.tube('Pine',crv(tr,4 if k==2 else 2),[h*u*(.016-.013*i/(12 if k==2 else 6))for i in range(13 if k==2 else 7)],'826448',7 if k==2 else 4,uvsize=.92)
        crown(g,tip,h*r(.135,.209)*u,k)
        if k==2:
            for l in range(4):
                root2=crv(tr,4)[int(r(4.1,11.9))];a=t+(1 if l%2 else -1)*r(.85,1.49)
                end=add(root2,rot((0,h*r(.028,.124),h*r(.095,.184)),a))
                mid=add(lerp(root2,end,.68),m(Y,-h*.036))
                if close:
                    # 亭里抬头能看见的近枝顺风弯折。交叉处长出副梢，折点藏在针束下。
                    root3=add(lerp(root2,mid,.49),rot((.006*h,-.013*h,0),a+.81*j))
                    elbow=add(lerp(mid,end,.53),rot((-.009*h,.006*h,0),a))
                    state=rand.getstate()
                    pine_arm(g,[root2,root3,mid,elbow,end],.0085*h,'816b51',3,tip=True)
                    rand.setstate(state)
                    if l in (0,2):
                        subtip=add(mid,rot((.048*h,h*(.013+.009*sin(j)),h*.032),a+.71*j))
                        g.tube('Pine',crv([mid,add(lerp(mid,subtip,.62),(0,-.038,0)),subtip],3),
                               [h*(.0036-.00052*q) for q in range(7)],'846548',5)
                        needles(g,subtip,unit(sub(subtip,mid)),h*(.019+.006*sin(j+2*l)),90222+j*17+l)
                else:
                    g.tube('Bark',[root2,mid,end],[.009*h,.0062*h,.002*h],'7b6148',5,uvsize=.97)
                if l!=0:crown(g,end,h*r(.078,.139),1)
    crown(g,trunk[-1],h*.174,k)
    if k==2:
        for i in range(4):
            q=trunk[3+i]
            needles(g,q,(bend,.24,.31*cos(i)),h*.051,154+126*i)

def ranges(C,origin,scale=1):
    # 每道山脊都由一条分形曲线和迎光的前坡构成，绕镜头整周连续，远景仍能看到前后遮挡。
    for j,(radius,height,amp,N) in enumerate([(191,10.8,21.77,479),(291,22.2,35.7,529),(449,40.81,44.81,603),(606,77.58,52.94,641)]):
        g=C.group('层山·'+str(j+1))
        seed=r(0,14)
        def fn(u,v):
            a=tau*u
            b=a+.187*(1-v)+.017*sin(a*16+seed+v*8)+.009*sin(a*33.-v*2.3+seed)
            H=.339*cos(7*b+seed)+.279*sin(12*b-1.293*seed)+.234*sin(18*b+seed*4)
            H+=.104*sin(31*b+3*seed)+.059*sin(57*b-.89*seed)+.038*cos(83*b+seed)+.022*sin(128*b+seed*1.16)
            H+=.17*sin(b*2+124.641*seed)
            d=radius*(.51+.49*v+.062*sin(a*4+seed)+.039*cos(19*b+seed)+.026*sin(b*37))
            top=height+amp*H
            # 山脚相互掩映。山巅不以突兀的直线接进平谷。
            y=-53*(1-v)**1.46+top*(v**1.06)
            y+=sin(v*3.14159)*(.184*amp*sin(17*b+seed+v)+.126*amp*sin(42*b+seed*.7-v*2.83)+.067*amp*cos(61*b+seed*2.4+v*5))
            return (d*sin(a),y+r(-.413,.413)*(1+j*.416)*sin(a*.5),d*cos(a))
        count=21 if j<2 else 14
        col=one(['848f93','78909f','798693','7d8995'])
        for k in range(count+1):
            for i in range(N+1):
                u=i/N;v=k/count
                x,y,z=fn(u,v)
                h=clamp(.784+.15*sin(17*tau*u+seed+v*2.19)+.184*sin(47*tau*u+v*6.43+seed)+.106*sin(71*tau*u+v*16+seed)+r(-.091,.091))
                g.point(add(origin,m((x,y,z),scale)),(u*radius*.35,v*6.717),tint(col,h*(.65+.37*v)))
        g.connect('Distant',0,N,count,True)
        if j<2:
            for i in range(N*2):
                u=r(0,1);p=add(origin,m(fn(u,r(.723,1)),scale));w=scale*r(.8,3.188)
                blade(g,'Spray',add(p,(0,-w*.39,0)),(0,w*.965,0),rot((w,0,0),u*tau),(0,0,1,1),'6c7955')
    return

def falls(C,p,w,height,angle=0,bow=1.31,salt=False):
    g=C.group('瀑·乱云'+str(len(C.allparts)))
    state=rand.getstate();rand.seed(71046+len(C.allparts))
    for i in range(16 if salt else 32):
        x=r(-.465,.467) if i else 0.
        k=(.571 if i==0 else r(.031,.183))*(1.516 if salt else 1)
        f=r(0,2*pi);bend=r(-.051,.023)
        y=r(.87,1.087);z=r(-.327,.183)
        def at(u,t):
            offset=(x+(u-.5)*k*(.81+.42*t))+(.014*sin(8*t+f)+bend)*t-(0 if salt else .18*t)
            depth=bow*(t**.44)+.19*sin(t*pi)+.074*sin(t*18+f)+.125*cos(u*5+f)+z
            return add(p,rot((w*offset,-t*height*y+.017*height*cos(f),-depth),angle))
        g.grid('Torrent' if salt else 'Veil',5 if i else 12,29,at,lambda u,v:tint('d6e2ed',(.78 if i else .64)+.114*sin(u*5+f+v*3)),(1,1))
    rand.setstate(state)

def lamp_bake(C):
    # 光照存成每顶点一个字节。先剔除影响范围不相交的灯。
    for g in C.allparts:
        ps=np.asarray(g.verts,dtype='f4')
        lo=ps.min(0)-7.18;hi=ps.max(0)+7.18
        total=np.zeros(len(ps),'f4')
        for x,y,z,k in C.lights:
            if not lo[0]<x<hi[0] or not lo[1]<y<hi[1] or not lo[2]<z<hi[2]:continue
            sq=((ps-np.array([x,y,z],dtype='f4'))**2).sum(1)
            total+=np.maximum(0,1/(.72+sq)-.024)*k*.68
        g.col=[(*c[:3],a) for c,a in zip(g.col,np.clip(total*255,0,255).astype(np.uint8).tolist())]

def pine_arm(g,raw,rad,c='b09d73',cuts=5,tip=False):
    """老松枝的管径按实际长度收细。每条分枝从母枝真实表面长出。"""
    pts=crv(raw,cuts)
    n=len(pts)-1;N=27 if rad>.33 else 16 if rad>.102 else 10 if rad>.064 else 6
    frames=[]
    for i,q in enumerate(pts):
        w=unit(sub(pts[min(n,i+1)],pts[max(0,i-1)]))
        u,v,_=basis(w) if i==0 else (unit(cross(frames[-1][1],w)),None,None)
        v=cross(w,u)
        radius=rad*((1-i/n)**.9*.893+(.093 if tip else .223))*(1+.096*sin(i*2.48)+.084*cos(i*.81))
        frames.append((u,v,q,radius))
    start=len(g.verts)
    for j,(u,v,p,radius) in enumerate(frames):
        for i in range(N+1):
            a=tau*i/N
            d=add(m(u,cos(a)),m(v,sin(a)))
            rho=radius*(1+.087*cos(5*a+j*.301)+.051*sin(7*a+.71*j)+.017*cos(15*a+.36*j))
            base=tint(c,.869+.11*cos(7*a+1.56*j)+.117*sin(6*a-j*.37))
            if d[1]>.33 and r(0,1)<.372:base=mix(base,'b19f32',.481)
            g.point(add(p,m(d,rho)),(1.771*i/N,.092*j),base,d)
    g.connect('Pine',start,N,n)
    if rad>.131:
        for i in range(12):
            def ro(j):
                u,v,p,s=frames[j]
                a=i*.5236+.158*sin(j*.56+i)
                return add(p,add(m(u,s*cos(a)),m(v,s*sin(a))))
            k=rand.randrange(0,n//3)
            end=rand.randrange(max(n//3,k+2),n+1)
            g.tube('Pine',[ro(j) for j in range(k,end+1)],[frames[j][3]*r(.073,.175)for j in range(k,end+1)],one(['766354','cda024','706038','786b45']),6,uvsize=.894)
    return pts

def needles(g,p,d,s,seed):
    # 在近处看得见的枝梢补上松针。外层针束投出稀疏的参差剪影。
    rng=random.Random(seed)
    r0=rng.uniform
    for j in range(7):
        vec=unit(add(d,(r0(-1,1),r0(-.13,.79),r0(-1,1))))
        end=add(p,m(vec,s*r0(.821,2.02)))
        foot=lerp(p,end,.326);middle=add(lerp(foot,end,.573),(0,-s*.181,0))
        g.tube('Pine',[p,middle,end],[.013*s,.012*s,.007*s],'916540',4,uvsize=.526)
        for k in range(6):
            q=lerp(middle,end,r0(.13,1.08))
            a=2.4*k+r0(-.25,.25)
            dist=s*r0(.42,1.219)
            u=unit(add(m(vec,.321),(.62*cos(a),r0(.12,.736),.62*sin(a))))
            side=unit(cross(u,Y))
            blade(g,'Spray',q,m(u,dist),m(side,dist*.396),(0,0,1,1),tint('93a475',r0(.878,1.42)),.031,.367)
            if k%2:continue
            top=add(q,m(u,dist*.416))
            for i in range(7):
                b=tau*i/7
                v=add(u,(r0(.116,.611)*sin(b),r0(-.212,.438),.434*cos(b)))
                tip=add(top,m(v,dist*.639))
                w=m(side,dist*.017)
                g.face('Cloth',[add(top,w),sub(top,w),tip],tint('738353',r0(.761,1.27)),[(0,0),(1,0),(.5,1)],unit(add(u,Y)))

def old_pine(g,p,s=1,an=0):
    """横出画面的古松，枝下留一整片谷地。局部坐标以树根为原点。"""
    def local(x,y,z):return add(p,rot(m((x,y,z),s),an))
    spine=[local(*q) for q in [(0,-.65,0),(.214,.16,0),(.102,.93,-.093),(.347,1.631,.141),(.201,2.268,.249),(.486,2.915,.41),(.341,3.293,.501),(.802,3.79,.353),(.984,4.37,.31),(1.096,4.991,.419)]]
    pine_arm(g,spine,.46*s,'a39775')
    for i in range(11):
        a=i*2.4
        root=spine[2]
        u=cos(a);v=sin(a)
        pine_arm(g,[root,local(.41*u,.252,.419*v),local(.964*u,-.011,.67*v),local(1.617*u,-.231,.941*v),local(2.047*u,-.59,1.31*v)],.164*s,'99815a',3,True)
    def twigs(pts,h,density):
        count=len(pts)
        for i in range(3,count,2):
            if r(0,1)>density:continue
            origin=pts[i];t=r(-2.1,1.746);direction=rot((1,0,0),t+an)
            span=s*r(.303,.887)*h
            mid=add(origin,add(m(direction,span*.57),m(Y,span*r(-.163,.277))))
            end=add(origin,add(m(direction,span),m(Y,span*r(.158,.736))))
            g.tube('Pine',[origin,mid,end],[.038*s*h,.021*s*h,.013*s*h],'ae9668',6,uvsize=.832)
            for j in range(4):
                a=t+r(-1.416,1.416)
                l=span*r(.311,.899)
                foot=lerp(mid,end,r(.02,1))
                tip=add(foot,rot((l,l*r(.21,.925),0),a))
                g.tube('Pine',[foot,tip],[.013*s*h,.006*s*h],'97744c',4,uvsize=.67)
                if r(0,1)<.094:continue
                for k in range(4):
                    b=a+pi*.477*k
                    w=r(.137,.292)*h*s
                    blade(g,'Spray',add(tip,(0,-.062*h*s,0)),rot((0,w*.77,w*1.087),b),rot((w,0,0),b),(0,0,1,1),tint('969e69',r(.74,1.37)),0,.754)
                for k in range(9):
                    b=a+k*2.4
                    w=r(.074,.228)*h*s
                    bottom=lerp(foot,tip,r(.54,1))
                    blade(g,'Cedar',bottom,rot((0,w*r(.42,1.077),w*.775),b),rot((w*.256,0,0),b),(.007,.568,.23,.998),tint('a1aa7b',r(.97,2.14)),0,.54)
    for base,rad,branches,sz in [
       (6,.198,[(1.013,3.831,.573),(1.463,3.66,.61),(2.231,3.762,.381),(2.901,3.712,.377),(3.335,3.874,.67),(3.961,3.85,.741),(4.41,4.033,.95)],1.1),
       (5,.129,[(.734,3.059,1.251),(1.446,3.191,1.719),(2.051,3.012,2.37),(2.526,3.014,2.512)],.74),
       (7,.194,[(1.913,4.201,.27),(2.41,4.485,.76),(3.33,4.68,1.43)],.83),
       (4,.131,[(-.047,2.706,1.58),(.14,2.913,1.97),(.629,3.149,2.44)],.491),
       (8,.252,[(.486,4.445,-.68),(.161,4.652,-1.294),(-.395,4.823,-1.86)],1.097)]:
        curve=pine_arm(g,[spine[base]]+[local(*q)for q in branches],rad*s,'a7916e',6,True)
        twigs(curve,sz,.883)
        if base in (4,5,6):
            for k in range(7,len(curve),4):
                cur=curve[k]
                needles(g,cur,unit(sub(cur,curve[k-2])),s*.161*sz,base*10023+k*167)
            needles(g,curve[-1],(.733,.211,-.673),s*.27*sz,base+1656)
        for i in range(8,len(curve),6):
            a=r(-1.67,1.362)
            foot=curve[i];l=s*r(.287,.773)
            tip=add(foot,rot((l,.41*l,0),a))
            mini=pine_arm(g,[foot,add(lerp(foot,tip,.54),m(Y,-.201*l)),tip],.047*s,'876950',3,True)
            twigs(mini,sz*.71,.658)

def grove(g,source,quantity,radius=1.7,trees=.054,keys=('Rift','Crag'),clip=None):
    """在朝上的实际三角面按面积采样。树根埋入法线反向，灌木落在向阳的裂隙内。"""
    caps=getattr(source,'_rock_caps',())
    numbers=[]
    for k in keys:
        if k not in source.tri:continue
        tris=np.asarray(source.tri[k],dtype=np.int32).reshape(-1,3)
        if caps:
            keep=np.ones(len(tris),dtype=bool)
            for mat,a,b,_,_,_ in caps:
                if mat==k:keep[a//3:b//3]=False
            tris=tris[keep]
        numbers.append(tris)
    if not numbers:return
    ids=np.concatenate(numbers);points=np.array(source.verts,dtype='f4',copy=True)
    count=len(points)
    for mat,_,_,offset,ring,extra in caps:
        if mat in keys:points[offset:offset+len(ring)]=ring
        count-=extra
    ps=points[ids]
    n=np.cross(ps[:,1]-ps[:,0],ps[:,2]-ps[:,0])
    magnitude=np.linalg.norm(n,axis=1)
    n/=np.maximum(1e-12,magnitude[:,None])
    weight=magnitude*np.clip(n[:,1]-.084,0,.65)
    if weight.sum()<=0:return
    selector=random.Random(count+891)
    pool=selector.choices(range(len(ids)),weights=weight,k=int(quantity*1.76))
    placed=0
    for i in pool:
        a=sqrt(r(.013,1));b=r(.04,.97)
        p=tuple(float(x) for x in (ps[i,0]*(1-a)+a*(ps[i,1]*b+ps[i,2]*(1-b))))
        if clip is not None and not clip(*p):continue
        sz=r(.32,1.123)*radius
        p=add(p,m(n[i].tolist(),-.12*sz))
        if n[i,1]>.48 and r(0,1)<trees:
            pine(g,p,sz*r(1.7,3.19),r(-.579,.227),r(-.92,.9),0)
        elif r(0,1)<.46:
            scrub(g,p,sz,0)
        else:
            crown(g,add(p,(0,.1*sz,0)),sz,0)
        placed+=1
        if placed>=quantity:break
