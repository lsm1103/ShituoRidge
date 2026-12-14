"""九川号的旧艏板、舷边麻缆、船篷经纬与划桨。全在船体局部坐标内，起航时随船走。"""
from 坊 import *

def trim(g,hull,cover):
    rng=random.Random(71309)
    r=rng.uniform
    def bow(s,y,x,d=.02):
        q=hull(s,1,clamp((y+.38)/1.551))
        return x*q[0],y,s*(4.79+d)
    for s in (-1,1):
        for i in range(7):
            y=-.139+i*.179
            c=rng.choice(['86634a','9e7955','826144','90725a','826951'])
            start=len(g.verts)
            u=(2+i)*.1091
            # 真实收口的斜面，微弯年代磨损与两端深色湿痕。
            for v,off in ((.001,.005),(.008,.026),(.016,.032),(.083,.033),(.164,.032),(.174,.028),(.178,.004)):
                for j in range(16):
                    a=(j-7.5)/7.5
                    h=y+v+.0037*sin(a*5.26+1.31*i)
                    p=bow(s,h,a,off+.004*cos(a*2.4+i)+r(-.001,.001))
                    g.point(p,(u+.441*v,.239+p[0]/1.93),tint(c,(.664+.37*clamp(h*1.26))*(.986-.18*abs(a)**6+r(-.052,.052))))
            g.connect('Deck',start,15,6,s<0)
            for sign in (-1,1):
                a=r(.38,.93)
                p=bow(s,y+r(.037,.139),a*sign,.033)
                pts=[add(p,(-sign*k*.054,r(-.002,.002),s*.004*sin(k*1.15))) for k in range(6)]
                g.tube('Beam',pts,[.001,.004,.0024,.0037,.0021,.0001],'443831',4)
        for t in (-1,1):
            for u in (.69,.963):
                pl=[bow(s,.012+i*.139,t*u,.047) for i in range(9)]
                for a,b in zip(pl,pl[1:]):
                    g.beam('Iron',a,b,.046 if u<.8 else .069,.023,'695d50',up=Z)
                for j,a in enumerate(pl):
                    if j%2 and u<.8:continue
                    g.tube('Iron',[add(a,(0,0,s*.006)),add(a,(0,0,s*.019)),add(a,(0,0,s*.022))],
                           [.017,.015,.011],'998265',7,cap=True)
            # 艏系柱、倒棱和连在一起的缠缆。
            x=t*.744
            g.tube('Beam',[(x,h,s*4.623) for h in (.869,1.191,1.338,1.362,1.381)],
                   [.076,.067,.063,.079,.067],'9d7854',11,cap=True,uvsize=.783)
            q=[(x+.084*cos(tau*k/22),1.202+.016*k/22+.005*cos(k*.373),s*4.623+.084*sin(tau*k/22)) for k in range(140)]
            g.tube('Cord',q,.0094,'b79c6e',5,uvsize=.223)
            # 两层半圆的烟熏护舷转角。
            g.tube('Oak',[(.928*t,1.153,s*4.823),(.968*t,1.121,s*4.704),(1.131*t,1.014,s*4.331)],
                   [.038,.053,.054],'937259',7,cap=True)
        ring=(0,.849,s*4.907)
        g.box('Iron',(0,.916,s*4.843),(.167,.196,.028),'786245')
        g.tube('Iron',[(0,.958,s*4.812),(0,.948,s*4.923)],[.036,.027],'9d805c',9,cap=True)
        g.tube('Iron',loop(ring,.102,(.109,.073,s),26),.013,'958061',7,True)
        for x in (-.053,.053):
            for y in (.851,.981):
                g.tube('Iron',[(x,y,s*4.844),(x,y,s*4.872)],.0127,'867354',7,cap=True)
        if s<0:
            pts=crv([(-.73,1.288,-4.704),(-.648,1.237,-4.837),(-.451,.982,-4.869),(-.169,.826,-4.888),(.018,.788,-4.94),(.167,.842,-4.89),(.553,1.063,-4.882),(.711,1.276,-4.674)],7)
            braided(g,pts,.0156,'ad8958')
    # 软篾每隔一条从纵骨下穿过。篷边和弧顶的磨损不同，接缝在实体竹弓下。
    for k in range(63):
        u=(k+.41)/63
        a=.211+u*(pi-.422)
        width=r(.012,.019)
        col=rng.choice(['af8860','886b4a','735639','946d4d','a37c56'])
        start=len(g.verts)
        for j in range(60):
            t=j/59
            d=.019+.013*min(2,int(t*3))+.0057*cos(k*pi+j*pi*.503)+.003*sin(k*.742+j*1.856)
            for offset in (-width,0,width):
                p=cover(a+offset,t,d+.0041*(1-abs(offset)/width))
                g.point(p,(.036*offset,.43*k+t*2.447),tint(col,.641+.207*sin(pi*u)+r(-.063,.097)))
        g.connect('Beam',start,2,59)
    for i in range(38):
        t=(i+.54)/38
        samples=[cover(.211+u*(pi-.422)/38,t,.032+.012*int(t*3)+.009*sin(u*1.44+i*pi)) for u in range(39)]
        g.tube('Cord',samples,.0051,'967558',4,uvsize=.352)
    # 桨轴上加止口扁销和缠绕，水线下是薄刃状桨叶，保留原长度及角度。
    a=(.815,1.127,-4.89)
    g.tube('Beam',[(.817,.944,-4.735),(.817,1.249,-4.743)],[.064,.043],'886138',9,cap=True)
    t=[(.814+.091*cos(i*.386),1.115+.01*i/16+.035*cos(i*.773),-4.825+.132*sin(i*.386)) for i in range(95)]
    g.tube('Cord',t,.014,'ad8d63',5,uvsize=.177)
    g.tube('Cord',crv([a,(.828,1.242,-4.756),(.905,1.204,-4.801),(.889,1.113,-5.003),(.816,1.081,-5.)],4),.011,'95724b',5)

def braided(g,path,radius,c):
    for j in range(3):
        line=[]
        for i,p in enumerate(path):
            n=unit(sub(path[min(len(path)-1,i+1)],path[max(0,i-1)]))
            a=unit(cross(n,Z));b=cross(n,a)
            turn=i*1.91+tau*j/3
            line.append(add(p,m(add(m(a,cos(turn)),m(b,sin(turn))),radius*.473)))
        g.tube('Cord',line,radius*.626,tint(c,.916+.084*j),5,uvsize=.174)
