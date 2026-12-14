"""悬桥的旧木、端面、麻绳和磨痕。主角的脚跟着导出的同一条中线行走。"""
from 坊 import *

def decking(g,B,a,b,w,shift,h,color0,seed):
    rng=random.Random(seed)
    # 板面沿路幅方向走纹。每根用木材样本里的一条木纹，板缝由几何留出。
    v0=rng.uniform(-.85,.72)
    u0=(rng.randrange(9)+.134)/9.
    insetL=rng.uniform(.003,.008)
    insetR=rng.uniform(.002,.007)
    top=h+.0965
    cham=rng.uniform(.004,.011)
    k=rng.uniform(1.86,2.65)
    slope=rng.uniform(-.006,.006)
    rows=[(a+insetL,top-.193,-1),(a+insetL,top-.019,-.81),
          (a+insetL+cham,top-.004,-.44),(a+insetL+cham+.011,top,0),
          ((a+b)*.5,top+.002,0),(b-insetR-cham-.011,top,0),
          (b-insetR-cham,top-.004,.44),(b-insetR,top-.019,.81),(b-insetR,top-.193,1)]
    st=len(g.verts)
    pieces=12
    gain=rng.uniform(.916,1.)
    offsets=[rng.uniform(-.009,.009) for i in range(2)]
    for row,(d,y,face) in enumerate(rows):
        for i in range(pieces+1):
            t=i/pieces
            u=w*(t-.5)+shift
            outside=max(0,abs(t-.5)*6-2)
            mark=.0035*sin(11*t+seed*.735)+slope*(t-.5)
            split=.009*outside**3*(.59+.37*sin(17*row+seed*.53))
            ds=d+.0025*sin(23*t+d*43)+outside*.0027*sin(seed+t*17)
            p=B.point(ds,u+offsets[min(1,int(t*2))]*outside,y+mark-split)
            val=1-.36*abs(face)-.17*outside+.052*sin(t*21+row*.277)
            g.point(p,(u0+.081*(d-a)/(b-a),v0+u/k),tint(color0,val*gain))
    g.connect('Deck',st,pieces,len(rows)-1,True)
    for e in (0,pieces):
        ring=[g.verts[st+j*(pieces+1)+e] for j in range(len(rows))]
        if e==pieces:ring.reverse()
        g.face('Beam',ring,tint(color0,.507),[(q[2]*.75,q[1]*.75) for q in ring])
    if rng.random()<.556:
        # 细小的开裂顺着纤维从边缘向内延伸，曲线端部收细。
        side=rng.choice([-1,1])
        u=shift+side*(w*.5-.09)
        d=rng.uniform(a*.74+b*.26,a*.26+b*.74)
        trace=[]
        for j in range(7):
            x=u-side*rng.uniform(.04,.094)*j
            t=(x-shift)/w+.5
            y=top+.002+.0035*sin(11*t+seed*.735)+slope*(t-.5)
            trace.append(B.point(d+rng.uniform(-.007,.007),x,y))
        g.tube('Beam',trace,[.001,.004,.003,.006,.003,.002,.001],'322d25',4,uvsize=.453)

def old_post(g,p,top,index):
    """用截面沿轴向变形，露出断木、年轮以及从木芯向外的裂缝。"""
    rng=random.Random(53143+index);r=rng.uniform
    axis=unit(sub(top,p));u,v,_=basis(axis)
    length=size(sub(top,p))
    count=19
    ridge=[r(.947,1.052) for j in range(count)]
    end=[r(-.008,.016) for j in range(count)]
    seed=r(-pi,pi)
    def at(t,w,offset=0):
        a=w*tau/count
        raw=1+.039*sin(a*4+seed+t)+.018*cos(a*5-t*6.4)+.038*sin(a*2+t+seed)
        rad=(.108-.025*t)*ridge[int(w)%count]*raw+offset
        dz=end[int(w)%count]*clamp((t-.962)*27)
        center=add(lerp(p,top,t),m(u,.0092*sin(t*pi)*cos(index)))
        return add(add(center,m(axis,dz)),add(m(u,rad*cos(a)),m(v,rad*sin(a))))
    base=len(g.verts)
    for t in (0,.211,.288,.31,.337,.381,.419,.493,.632,.731,.844,.901,.955,.983,.996,1.):
        for j in range(count+1):
            a=j*tau/count
            tint0=mix('997456','65604a',clamp(.51+.34*sin(a*3+t*.75+seed)+.48*cos(t*11+index)))
            col=tint(tint0,(.871+.148*sin(5*a+index)+.057*sin(a*13+t*4.4)+r(-.046,.046))*(.762+.24*clamp((t-.29)*6)))
            g.point(at(t,j,-.008 if t==1. else -.003 if t>.99 else 0),
                    (j/count*.644+.039*index,t*length*.741),col)
    g.connect('Oak',base,count,15)
    rim=[g.verts[-count-1+i] for i in range(count)]
    for j in range(count):
        a=rim[j];b=rim[(j+1)%count]
        g.face('Bark',[top,a,b],tint('987552',.981+.085*cos(j*5+index)),
               [(.5,.5),(.5+.116*cos(j*tau/count),.5+.116*sin(j*tau/count)),
                (.5+.116*cos((j+1)*tau/count),.5+.116*sin((j+1)*tau/count))])
    # 端面压痕从干缩的髓心延伸至端面边缘，几毫米的厚度可接住天空光。
    for j in rng.sample(range(count),3):
        q=add(top,m(axis,.0014))
        b=add(rim[j],m(axis,.0018))
        start=lerp(q,b,r(.146,.601))
        g.tube('Beam',[start,lerp(q,b,.744),b,at(.982,j,.001),at(.964,j)],
               [.0002,.002,.0039,.0032,.0002],'3a2f2b',4)
    for j in range(7):
        lo=r(.34,.717);span=r(.047,.203);a=r(0,count)
        g.tube('Bark',[at(lo+span*k/6,a+.042*sin(k*.87),-.001) for k in range(7)],
               [.0006,.002,.0036,.004,.0036,.0021,.0004],rng.choice(['645740','5b5641','836448']),5)
    # 只有部分柱头有铁箍，旧铁相接处用铆钉钉死。
    if index%5!=2:
        g.tube('Iron',[add(top,m(axis,h)) for h in (-.106,-.101,-.068,-.059)],
               [.088,.091,.091,.087],'5f5446',19,uvsize=.348)
        for s in (-1,1):
            a=add(top,m(axis,-.081))
            g.tube('Iron',[add(a,m(u,s*.087)),add(a,m(u,s*.102))],[.017,.012],'a5815d',7,cap=True)

def lashing(g,p,top,index):
    rng=random.Random(6304+index)
    n=unit(sub(top,p))
    ax,az,_=basis(n)
    rate=rng.uniform(.019,.026)
    turns=rng.randrange(4,7)
    points=[]
    # 一根连续缠绕的缆绳，在锁结处越过上一匝。
    def knot(t,h,radius=.101):
        return add(add(top,m(n,h)),add(m(ax,cos(t)*radius),m(az,sin(t)*radius)))
    for j in range(21*turns+1):
        a=tau*j/21+.89
        points.append(knot(a,-.308+rate*j/21+.007*sin(a*.99),.097+.003*cos(3*a)))
    g.tube('Cord',points,rate*.59,lambda u,t:tint('ad855a',.834+.16*sin(t*73+u*15)),6,uvsize=.266)
    for sign in (-1,1):
        a=1.51+.218*sign
        g.tube('Cord',[knot(a-sign*.69,-.319,.085),knot(a,-.251,.116),knot(a+.08,-.19,.114),knot(a+sign*.736,-.174,.087)],.012,'ac875e',5)
    if index%3==0:
        end=[knot(1.38,-.231,.092),knot(1.42,-.201,.111),knot(1.59,-.253,.141),knot(1.417,-.49,.165)]
        g.tube('Cord',end,[.014,.013,.012,.009],'a38362',5)
        for j in range(4):
            g.tube('Cord',[end[-1],add(end[-1],(rng.uniform(-.028,.021),rng.uniform(-.084,-.026),rng.uniform(-.019,.017)))],[.004,.0009],'bc9870',3)

def rail(g,a,b,c,i):
    rng=random.Random(24911+i)
    n=unit(sub(c,a))
    u,v,_=basis(n)
    d=size(sub(c,a))
    st=len(g.verts)
    def timber(t,w,r=.064):
        center=add(lerp(a,c,t),m(sub(b,lerp(a,c,.46)),sin(t*math.pi)))
        s=r*(1+.041*sin(5*w+t)+.07*sin(w*3.71+t*1.5+i)+.016*cos(t*39+w*17))
        return add(center,add(m(u,s*cos(w)),m(v,s*sin(w))))
    seg=11
    for j in range(10):
        t=j/9
        for k in range(seg+1):
            w=tau*k/seg
            col=mix('715840','93826b',clamp(.37+.362*sin(i*.61)+.186*sin(w*7.1+t*5)))
            if sin(w)*v[1]+cos(w)*u[1]>.72:col=mix(col,'69744e',.134+.163*sin(t*7+w))
            g.point(timber(t,w),(.5+.046*w,t*d*.483+1.161*i),tint(col,.759+.193*sin(w*6.116+t*.284)+.082*cos(t*21)))
    g.connect('Oak',st,seg,9)
    for j in range(9):
        length=rng.uniform(.091,.426);lo=rng.uniform(.04,.954-length)
        w=rng.uniform(0,tau)
        pts=[timber(lo+length*k/6,w+.016*sin(k*2.35),.0633) for k in range(7)]
        g.tube('Bark',pts,[.0004,.002,.003,.0034,.0024,.001,.0004],rng.choice(['524333','5b4737','8c825e']),4)

def align(C):
    # 竖纹贴图须顺着梁柱的长轴铺。仅校正四个独立顶点的矩形面，不改绳索、圆柱和岩壁的纹理坐标。
    rng=random.Random(71291)
    for g in C.allparts:
        if '远埠' in g.name:continue
        for key in ('Oak','Beam','Planks','Deck','CanopyRed'):
            faces=g.tri.get(key)
            if not faces:continue
            tri=np.asarray(faces,dtype='i4').reshape(-1,3)
            if len(tri)<2:continue
            q=tri[:-1,0]
            ok=(tri[:-1,1]==q+1)&(tri[:-1,2]==q+2)&(tri[1:,0]==q)&(tri[1:,1]==q+2)&(tri[1:,2]==q+3)
            for base in q[ok].tolist():
                a,b,c,d=g.verts[base:base+4]
                w,h=size(sub(b,a)),size(sub(d,a))
                if max(w,h)<.28 or max(w,h)<1.42*min(w,h):continue
                if key in ('Planks','Deck') and min(w,h)<.46:
                    u=(rng.randrange(9)+.119)/9
                    v=rng.uniform(-1,1)
                    end=.081
                    length=max(w,h)/rng.uniform(1.973,2.617)
                    pts=((0,0),(1,0),(1,1),(0,1))
                    for i,(j,k) in enumerate(pts):
                        if w>h:j,k=k,j
                        g.uv[base+i]=(u+end*j,v+length*k)
                    continue
                if w<=h:continue
                begin=g.uv[base];side=g.uv[base+1]
                if abs(side[1]-begin[1])>abs(side[0]-begin[0]):continue
                for i in range(base,base+4):
                    x,y=g.uv[i]
                    g.uv[i]=(y,x)

