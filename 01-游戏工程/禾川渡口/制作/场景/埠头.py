"""人在岸边和船尾能看见的细节。雕栏、朱漆、旧绳结、青苔、鱼货与竹篾。"""
from 坊 import *
rnd=random.Random(814)
R=rnd.uniform
pick=rnd.choice

def house(C,g,v,x,y,z,w,d,levels,side,near,k,story,bays):
    # 榫接、斗拱、窗格和装饰线脚随实际开间定位。
    if not near and not (x>0 and -9<z<65):return
    a=side*pi/2
    hue=pick(['8d4028','813922','934b2e','823c23'])
    def b(mat,u,h,t,extent,c,tex=1.32):g.box(mat,v(u,h,t),extent,c,a,tex)
    def timber(u,h,t,w,h0,d,col=hue,mat='CanopyRed'):b(mat,u,h,t,(w,h0,d),col)
    accent=pick(['405852','526252','3f5963','455156'])
    for floorNo in range(levels):
        lo=floorNo*story;l=lo+story
        timber(0,l-.207,.169,w+.13,.24,.235)
        timber(0,l-.334,.18,w+.11,.062,.216,accent,'Gloss')
        timber(0,l-.264,.308,w+.088,.026,.052,'b68552','Gilt')
        timber(0,l-.137,.31,w+.241,.024,.055,'c2a268','Gilt')
        for j in range(bays+1):
            u=w*(j/bays-.5)
            if not floorNo:
                b('Block',u,.135,.114,(.388,.27,.376),'b29f8a')
                g.loft('Block',[(*v(u,h,.121),r,r) for h,r in [(.238,.221),(.299,.228),(.353,.183),(.372,.174),(.418,.145),(.451,.174),(.53,.145)]],'bcb3a7',8)
            timber(u,lo+story*.497,.116,.179,story-.369,.148)
            if not near and j%2:continue
            for h,width,depth in [(l-.521,.29,.38),(l-.397,.437,.573),(l-.25,.631,.694)]:
                timber(u,h,.168+.48*depth,width,.145,depth,hue)
                if near:timber(u,h+.036,.186+depth,width*.847,.028,.025,'b79757','Gilt')
            for s in (-1,1):
                g.beam('CanopyRed',v(u,l-.721,.12),v(u+s*.498,l-.286,.237),.084,.092,hue)
                if near and j%2==0:
                    p=v(u+s*.175,l-.414,.451)
                    g.tube('Gilt',[add(p,(-side*.047,0,0)),p],.047,'b19254',8,cap=True)
            if near:
                g.beam('CanopyRed',v(u,l-.524,.383),v(u,l-.118,1.21),.168,.193,hue)
                timber(u,l-.104,1.14,.249,.213,.49)
                timber(u,l-.103,1.373,.142,.138,.049,accent,'Gloss')
                timber(u,l-.102,1.403,.068,.068,.024,'b79758','Gilt')
        if floorNo:
            # 外挑美人靠，顶上只露出窗下的一道透雕栏。
            timber(0,lo+.636,.973,w,.074,.091)
            timber(0,lo+.991,.976,w+.36,.047,.142,'ac7b47','Gilt')
            for i in range(bays*2):
                u=-w*.5+(i+.5)*w/bays*.5
                for dx in (-.181,.181):
                    timber(u+dx,lo+.666,.974,.031,.534,.053)
                if near:
                    q=v(u,lo+.787,.991)
                    g.tube('Gilt',loop(q,.121,X,8),.018,'ac8458',4,True)
        step=w/bays
        if near:
            for j in range(bays):
                if not floorNo and j==bays//2:continue
                u=(j+.5-bays*.5)*step
                extent=(step-.243)*.944
                height=1.563 if floorNo else 1.944
                for t in (.1,-.1):
                    b('Beam',u,lo+.837+height*(.5+t),-.0023,(extent,.027,.034),'c49162')
                for s in (-1,1):
                    for t in (-1,1):
                        g.beam('Beam',v(u+s*.207,lo+.837+height*(.5+t*.10),.022),v(u+s*.071,lo+.837+height*.502,.022),.033,c='d5b081')
                timber(u,lo+.78,.13,extent+.231,.078,.346)
        else:
            for j in range(bays):
                u=(j+.5-bays*.5)*step
                for t in (-1,1):timber(u+t*step*.105,lo+1.61,.052,.068,1.558,.091)
            if levels>=2 and not floorNo:
                C.roof(g,v(0,l-.168,.31),w+.4,2.688,.929,a,0,'a5a79e','8c4a2e')
    # 近店门前的旧布短帘。八角销钉和风铎在轮廓处接光。
    if near:
        for i in (-1,1):
            p=v(i*(w*.5+.473),story-.134 if levels>=2 else story+.17,1.414)
            g.tube('Cord',[p,add(p,(0,-.237,0))],.012,'856545',5)
            g.loft('Gilt',[(*add(p,(0,h,0)),r,r)for h,r in [(-.388,.098),(-.357,.082),(-.247,.041),(-.209,.026)]],'c29157',9)
            g.tube('Flag',[add(p,(.014,-.379,0)),add(p,(.025,-.526,0)),add(p,(.041,-.642,-.017))],[.011,.023,.03],'9f321e',5)
        if k==3:
            for j in (-1,0,1):
                def curtain(u,t):
                    return v(j*.632+(u-.5)*.598+.037*sin(u*6)*t,story-.423-t*.553+.036*cos(7*u),.559+.024*cos(u*29+t*4)+t*.081)
                g.grid('Flag',16,8,curtain,lambda u,t:tint('374852',.849+.161*sin(u*31+3*t)))
    elif z<42:
        for j in range(2+(levels>1)):
            u=w*.48-j*.728-.372
            p=v(u,story-.813,.962)
            g.loft('Flame',[(*add(p,(0,t,0)),radius,radius)for t,radius in [(-.264,.107),(-.157,.207),(.147,.203),(.251,.094)]],'e56624',9)
            g.tube('Cord',[add(p,(0,.211,0)),add(p,(0,.694,0))],.018,'8b6647',4)
            C.spot(p,.592)
    # 沿水的屋基下有木桩撑起，供两岸连续的走道收口。
    if x>0:
        for j in range(bays+1):
            u=-w*.5+j*w/bays
            g.tube('Beam',[v(u,-y-1.7,1.37),v(u,.082,1.37)],.133,'856242',8)
            g.beam('Beam',v(u,-1.133,1.31),v(u,-.086,2.26),.194,c='875733')
        b('Deck',0,-.089,1.029,(w+.257,.196,2.443),'a38969',1.818)
        for t in [.479,.969]:timber(0,t,2.167,w+.207,.111,.089)
        for i in range(bays*2+1):timber(-w*.5+i*w/(bays*2),.532,2.167,.092,1.05,.123)

def rockLedge(C,g,x,h,z,side):
    q=(x,h,z)
    # 水迹由底部向上变浅，滩石旁有一簇探出水的蕨。
    for j in range(6):
        a=.74*pi+(j+rnd.random())*.223
        end=add(q,(R(.193,.55)*side,R(.169,.516),R(-.529,.469)))
        k=pick([0,1,2,3]);lo,hi=[(.05,.224),(.249,.465),(.467,.687),(.732,.97)][k]
        # 蕨叶从叶柄着生。按叶片自身长度定宽度，不把一片叶子横拉成一米。
        d=sub(end,q);wide=m(unit(cross(d,Y)),size(d)*.119)
        import 雨山
        雨山.blade(g,'Fern',q,d,wide,(lo,.033,hi,.964),tint('b2bb73',R(.634,1.02)),.077,.69)

def _arch_foot(g,x,z,r,s):
    """从券脚起砌护岸。石背入墙，石趾沉水，桥洞内不挑出整方石。"""
    import 雨山
    for i in range(7):
        a=r+.985*i-.025
        cx=x+s*(a+.488)
        top=.354+.024*sin(4.43*i+s)
        color=('989687','8b9387','8d907d','928d7e')[(i+s)%4]
        # 切去四角，再把露出水面的石沿斜收。水线以下略宽，压暗湿石。
        rim=[(-.488,-.143),(-.488,.162),(-.441,.217),(.434,.217),
             (.488,.182),(.488,-.147),(.418,-.212),(-.409,-.212)]
        def ring(h,inset):
            return [(cx+u*(1-inset/.488),h,z-1.879+v*(1-inset/.217)) for u,v in rim]
        base=ring(-.348,-.002);wet=ring(.072,0)
        edge=ring(top-.041,.003);cap=ring(top,.042)
        for lo,hi,shade in ((base,wet,.45),(wet,edge,.74),(edge,cap,.9)):
            for j in range(8):
                g.quad('Block',lo[j-1],hi[j-1],hi[j],lo[j],tint(color,shade))
        g.face('Block',cap,color,[(u+.488,v+.217) for u,v in rim])
    # 外露最明显的第一道石缝压入原有苔岩。直接取岩样以保持岸上随机布局。
    雨山.scan(g,(x+s*(r+.552),-.074,z-2.023),(.736,.543,.411),
            'm42' if s<0 else 'm32',.164*s,'c6cdc0',.137*s)
    雨山.scan(g,(x+s*(r+.183),-.129,z-2.133),(.334,.342,.289),
            'm22',-.336*s,'a7b3a6',.088*s)

def bridge(C):
    g=C.group('回首桥细作')
    z=42.5;x=9.636;r=5.997
    def high(t):return 6.38-5.11*(abs(t)/14.2)**1.55
    def arch(t,dr=0,d=1.899):return (x+(r+dr)*cos(t),-.43+(5.68+dr)*sin(t),z-d)
    def sidePos(t,dy,d=1.824):return (x+t,high(t)+dy,z-d)
    # 券脸双层压边石，拱底与水面相接处压出青苔和暗线。
    for i in range(28):
        u=(i+.035)*pi/28;v=(i+.963)*pi/28
        if abs(i-13.5)>1.51:
            g.quad('Block',arch(u,.493),arch(v,.493),arch(v,.627),arch(u,.627),tint('c1b8a4',R(.77,1.126)),1.389)
        if i%2==0:
            q=arch((u+v)*.5,.257,1.889)
            g.tube('Block',loop(q,.139,Z,8),.027,'9b9180',5,True)
    # 连续的压顶石接住桥面阶差，斜望时不透天。刻石压住桥额的四个角。
    for face in (-1,1):
        def course(u,v):
            t=28.2*u-14.1
            return (x+t,high(t)-.255+.35*v,z+face*1.784)
        g.grid('Block',96,2,course,'b4a28a',(16,.218))
        g.grid('Block',96,1,lambda u,v:(x+28.2*u-14.1,high(28.2*u-14.1)-.197,z+face*(1.467+.304*v)),'867864',(12,.149))
    for s in (-1,1):
        g.box('Block',sidePos(s*1.111,-.429,1.877),(.117,.81,.146),'c9b799')
        g.tube('Gilt',[sidePos(s*1.108,-.832,1.94),sidePos(s*1.108,-.049,1.94)],.025,'bf8942',7)
        for k in (0,1):
            cy=5.626+k*.561
            g.tube('Gilt',[(x+s*u,cy+(-1 if k else 1)*v,z-1.964)for u,v in ((.974,0),(.974,.059),(.919,.059),(.919,-.041),(.829,-.041),(.829,-.093),(1.04,-.093))],.013,'d9a950',5)
        for i in range(3):
            q=sidePos((1.279+i*.307)*s,-.302,1.846)
            path=[add(q,(s*.198*(cos(.37+j*.31)*(1-j*.046)),.103*sin(.37+j*.31)*(1-j*.046),0)) for j in range(19)]
            g.tube('Block',path,[.028-.00099*j for j in range(19)],'b5a080',5)
    for j in range(18):
        a=-14.1+1.566666667*j;b=a+1.566666667
        # 透雕栏用圆形内芯和折角，两边用阴刻浅色石条收口。
        for v in (.229,1.102):g.beam('Block',sidePos(a,v),sidePos(b,v),.064,.067,'d0bd9f')
        p=sidePos((a+b)*.5,.631,1.795)
        g.tube('Block',loop(p,.196,Z,12),.04,'bbae93',5,True)
        if j%3==2:
            q=sidePos(a,1.429,1.665)
            sc=.207
            g.loft('Block',[(*add(q,(0,h,0)),v,v)for h,v in ((-.154,.102),(-.023,.164),(.067,.156),(.131,.074),(.184,.014))],'c1ad93',9)
            for s in (-1,1):
                g.tube('Flag',[sidePos(a+.041*s,.951,1.843),sidePos(a+.131*s,.612,1.916),sidePos(a+.097*s,.114,1.991)],[.027,.038,.02],pick(['ab331a','8c1d16','c65d28']),5)
            g.tube('CanopyRed',loop(sidePos(a,.973,1.659),.22,Y,11),.034,'bc4924',5,True)
        if abs(a)>2.5:
            g.beam('Block',sidePos(a,-.112),sidePos(b,-.112),.164,.096,'b5aa92',1.413)
    for s in (-1,1):
        # 下水的排石与兽面泄水口。
        for j in range(4):
            t=(8.56+.58*j)*s
            p=sidePos(t,-1.229,1.961)
            g.box('Block',p,(.427,.32,.631),'968875')
        p=sidePos(6.391*s,-.612,1.94)
        g.ball('Block',p,(.302,.237,.298),'afa082',15,9)
        # 吐水兽。眉脊压住眼眶，下颚下方附一只衔环。
        for sign in (-1,1):
            def pt(t,y,d):return add(p,(t*sign,y,-d))
            g.tube('Block',crv([pt(0,.089,.299),pt(.089,.122,.326),pt(.196,.124,.271),pt(.282,.183,.137)],3),.043,'c8b38a',7)
            g.tube('Block',[pt(.123,.142,.07),pt(.269,.333,.052),pt(.354,.342,-.037)],[.103,.067,.013],'a59a83',7)
            g.ball('Block',pt(.086,-.052,.263),(.119,.086,.099),'bca98c',9,6)
            g.tube('Block',crv([pt(.059,-.112,.252),pt(.171,-.114,.357),pt(.234,-.041,.291),pt(.292,-.026,.19)],3),.024,'c3b493',5)
        g.tube('Gilt',loop(add(p,(0,-.154,-.371)),.115,Z,19),.02,'8f633e',6,True)
        for i in (-1,1):g.ball('Gilt',add(p,(i*.124,.05,-.246)),(.047,.037,.052),'815234',7,5)
        g.tube('Iron',[add(p,(0,-.017,-.222)),add(p,(0,-.041,-.352))],.069,'373734',9,cap=True)
        _arch_foot(g,x,z,r,s)
        for j in range(11):
            q=sidePos(R(3.18,12.26)*s,R(-.16,.27),R(1.843,1.931))
            if j<5:
                # 藤蔓让开中央的匾额。每一边都从拱脚向上生长，左右不再完全重叠。
                a=.39+j*.211+.027*s
                q=arch(a if s>0 else pi-a,.628,1.956)
            vine(g,q,R(.286,1.432),.21,arch=True)
        for j in range(9):rockLedge(C,g,x+s*R(6.59,9.581),R(.298,.78),z-R(1.964,3),s)
        # 两侧拱肩挂红缯和灯，灯在旗杆下方，船过桥时不碰船篷。
        for t,k in [(5.64,.87),(7.91,.74)]:
            low=sidePos(t*s,-.889,2.14)
            C.lantern(g,low,k,wire=.733)
            g.beam('CanopyRed',sidePos(t*s,.237,1.587),sidePos(t*s,.237,2.412),.119,c='a14721')
    # 桥头小亭，一重檐压住右桥脚，另起一重通风。
    from 山城 import cornice
    for s in (-1,1):
        t=11.857*s;y=high(t);p=(x+t,y,z)
        for i in (-1,1):
            for j in (-1,1):
                a=add(p,(i*1.26,-.661,j*1.446))
                g.tube('CanopyRed',[a,add(a,(0,4.439,0))],.125,'ad4b29',9)
                g.tube('Block',[a,add(a,(0,1.032,0))],.19,'bab09f',8)
                g.tube('Gilt',[add(a,(0,3.762,0)),add(a,(0,3.946,0))],.154,'c49053',9)
        for h in (3.269,3.438):
            for i in (-1,1):
                g.beam('CanopyRed',add(p,(-1.547,h,i*1.445)),add(p,(1.547,h,i*1.445)),.166,c='b64021')
                g.beam('CanopyRed',add(p,(1.267*i,h,-1.814)),add(p,(1.267*i,h,1.814)),.166,c='9d351a')
        cornice(g,add(p,(0,3.656,0)),3.283,2.04,4,.005,2,.012)
        C.lantern(g,add(p,(-s*.935,2.649,-1.544)),.752,wire=.704)
        g.tube('Gilt',[add(p,(0,5.527,0)),add(p,(0,6.287,0))],[.124,.045],'af7746',9)
        g.ball('Gilt',add(p,(0,6.119,0)),(.11,.166,.11),'9d6b38',9,6)

def vine(g,p,h,span,arch=False):
    stem=[add(p,(span*sin(j*.679+p[2])*.51,-h*j/10,-.058-.064*cos(j*.567))) for j in range(11)]
    if arch:
        # 桥内逆光看藤时也能看见它从石缝中长出。叶柄和叶脉保持连续。
        root=stem[0]
        g.tube('Bark',[add(root,(.027,-.216,.48)),add(root,(.026,-.104,.181)),
                       add(root,(.004,.015,.081)),root],[.032,.029,.026,.022],'615238',7)
        g.tube('Bark',stem,[.023-.014*j/10 for j in range(11)],'6c6143',6)
    else:
        g.tube('Bark',stem,[.013*(1-j*.079) for j in range(11)],'6b6436',4)
    for i in range(21):
        j=R(0,9.992);q=lerp(stem[floor(j)],stem[ceil(j)],j%1)
        d=R(.09,.269);vec=unit((R(-1,1),R(-.8,.27),R(-.676,.031)))
        a=m(unit(cross(vec,(.16,.179,1))),d*.373)
        t=add(q,m(vec,d))
        if arch:
            g.tube('Bark',[q,lerp(q,t,.63)],[.0065,.0037],'817e48',4)
        g.face('Leaf',[add(t,a),sub(t,a),sub(q,a),add(q,a)],tint(pick(['bdb958','afbb72','85a169','ce8035']),R(.649,1.07)),[(.172,.615),(.34,.615),(.34,.99),(.172,.99)])

def canopy(C,g,fn):
    # 用细篾压住三张旧苇席。接缝的交叉麻线绕过竹拱。
    for i in range(20):
        a=.073+i*.156
        g.tube('Cord',[fn(a,k/14,.018+.008*sin(i*.1+k*1.19)) for k in range(15)],.0091,'977656',4)
    for i in (0,3,6,9):
        for s in (-1,1):
            k=i/9+.024*s
            g.tube('Cord',[fn(.074+j*(pi-.148)/32,k,.052)for j in range(33)],.012,'bc945d',5)
        for j in range(36):
            a=j*pi/36;b=(j+.788)*pi/36
            if j%2:
                g.tube('Cord',[fn(a,i/9-.024,.062),fn((a+b)*.5,i/9,.122),fn(b,i/9+.024,.062)],.0098,'ac8252',4)
            else:g.tube('Cord',[fn(a,i/9+.024,.054),fn((a+b)*.5,i/9,.125),fn(b,i/9-.024,.053)],.0086,'bc9a64',4)
    # 篷边垂下的蓝印布。仅挡住空篷边角，留出乘客和补丁的视线。
    for side in (-1,1):
        def hem(u,v):
            t=.081+.625*v
            a=t if side>0 else pi-t
            q=fn(a,-.003-.024*u,.025+.006*sin(v*21))
            return add(q,(0,-.036*u+.006*cos(v*23),.014*sin(v*23+u)))
        g.grid('Flag',9,28,hem,lambda u,v:mix('223239','5d6c71',.26+.19*cos(v*35+u)))
        for i in range(5):
            a=pi-i*.31 if side<0 else i*.31
            q=fn(a,.007,.058)
            g.tube('Cord',[add(q,(0,.018,.082)),add(q,(0,-.043,-.019)),add(q,(0,-.167,-.082))],.00568,'b79e79',4)
    # 篷内的木肋、靠背、行囊和挂着的草鞋。
    for j in range(4):
        q=-.187+j*1.047
        for s in (-1,1):
            p=(s*1.214,.96,q)
            g.beam('Beam',p,add(p,(0,.557,.04)),.078,c='936644')
            C.sack(g,(s*1.123,.623,q-.163),.178)
            g.box('Deck',(s*.862,1.173,q),(.716,.078,.086),'a57b54')
        g.box('Beam',(0,.987,q),(2.356,.067,.061),'826643')
    for s in (-1,1):
        g.tube('Cord',[fn(1.57,0,-.082),(s*.213,2.387,-1.453),(s*.196,2.241,-1.491)],.0093,'95744c',5)
    # 拴在船舷的防撞麻束，底沿浸水发乌。
    for side in (-1,1):
        for i,z in enumerate([-3.45,-1.23,1.39,3.18]):
            x=side*(1.572-.097*abs(z/2)**2.32)
            g.loft('Cord',[(x,h,z,w,w)for h,w in ((.051,.035),(.083,.117),(.27,.146),(.527,.121),(.661,.062),(.7,.033))],lambda u,v:mix('534236','af9162',v),11)
            for y in (.141,.429,.486):
                g.tube('Cord',loop((x,y,z),.134,Y,11),.018,'755238',5,True)
            g.tube('Cord',[(x,.534,z),(x,.923,z+.014),(x-side*.176,.85,z+.054)],.028,'b59468',5)

def basket(g,p,r,h,style=0):
    def q(a,t,d=0):
        rad=r*(.674+.33*sin(t*1.701))+d
        if style==1:rad*=1.26-.91*t*t
        return add(p,(cos(a)*rad,h*t,sin(a)*rad))
    if style==0:g.grid('Cord',27,5,lambda u,v:q(tau*u,v,-.008),'87623e',(2.18,1))
    for k in range(20 if style==0 else 15):
        a=k*tau/(20 if style==0 else 15)
        g.tube('Cord',[q(a,j*.25) for j in range(5)],.009,'ad8751',4)
    rings=9 if style==0 else 6
    for j in range(rings):
        t=(j+.185)/rings
        g.tube('Cord',[q(a*tau/22,t,.003)for a in range(23)],.0096,'ba8958',4,True)
    g.tube('Cord',[q(a*tau/21,1)for a in range(22)],.017,'9d7748',5,True)
    if style==1:
        g.tube('Cord',crv([q(0,1),add(p,(0,h*1.236,0)),q(pi,1)],5),.014,'986542',5)

def fish(g,p,a,l):
    axis=(rot(X,a),Y,rot(Z,a))
    def at(x,y,z):return add(p,rot((x*l,y*l,z*l),a))
    g.ball('Gloss',p,(.411*l,.082*l,.118*l),lambda u,v:mix('496264','d6cba8',.26+.639*v),10,7,axis)
    g.ball('Iron',at(.278,.063,.053),(.009,.007,.009),'2d211c',6,4)
    g.face('Gloss',[at(-.302,0,-.031),at(-.555,.013,-.143),at(-.516,.004,0),at(-.552,0,.146),at(-.315,.021,.028)],'7d8380',[(0,0),(1,0),(.78,.5),(1,1),(0,1)])

def bazaar(C):
    g=C.group('灯市与鱼篓')
    # 盐铺。一溜鱼货叠在浅篓里，盐斗、竹筹和白色结晶压在压秤处。
    for x,z in [(-4.09,6.232),(-4.26,13.32),(-3.607,22.553),(-4.63,30.2)]:
        h=C.height(z)
        for j in range(3):
            q=(x+.136,h+1.067,z-1.02+.98*j)
            if j==0 or (j==1 and z>20):
                for k in range(5):
                    p=add(q,(.072*cos(k*1.3),.081+.021*int(k%2),-.227+.103*k))
                    fish(g,p,(-1 if k%2 else 1)*.166,R(.381,.58))
            elif j==1 and z<20:
                for k in range(11):
                    g.ball('Salt',add(q,(R(-.216,.211),R(.032,.089),R(-.16,.17))),(.069,.039,.051),'fbf3e0',7,4)
                g.beam('Beam',add(q,(.063,.095,0)),add(q,(.292,.43,.078)),.033,.027,'d7b681')
            else:
                for k in range(21):
                    a=k*2.399;r=.242*sqrt(k/21)
                    fruit=add(q,(cos(a)*r,.091+.041*(1-k/21),sin(a)*r))
                    g.ball('Gloss',fruit,(.059,.052,.059),pick(['95552f','9d4624','b97526','bc822b','cbb477']),7,4)
        if z>10:
            basket(g,(x+.749,h,z-1.116),.369,.691,1)
            basket(g,(x+.668,h,z+.725),.32,.363)
            C.sack(g,(x+.574,h,z+1.344),.241)
    # 近处挂晒的网和一只倒扣的鱼篓。留出屏幕中央的行走带。
    for x,z in [(-3.33,11.088),(-3.91,19.213),(-3.201,28.49),(-3.719,29.167)]:
        basket(g,(x,C.height(z),z),.355,.76,1)
    for j in range(5):
        x,y,z=-5.29,.89,9.785
        C.sack(g,(x+R(-.46,.44),y,z+R(-.59,.62)),R(.298,.391))
    # 算盘、算盘珠和账房的茶壶。第二个摊子向内收，避开走动的肩膀。
    C.crate(g,(-3.894,.893,16.15),(.824,.903,1.046),'896c49')
    g.box('Beam',(-3.69,1.84,16.39),(.246,.05,.427),'8e6842')
    for j in range(9):
        z=16.22+j*.04
        g.tube('Gilt',[(-3.819,1.873,z),(-3.558,1.873,z)],.0043,'856a4c',5)
        for k in range(5):
            q=(-3.777+.032*k+(.029 if k>j%4 else 0),1.878,z)
            g.ball('Gloss',q,(.014,.019,.019),'6e3322',7,4)
    x,z=-3.871,15.932
    g.loft('Gloss',[(x,1.801+h,z,w,w)for h,w in ((0,.082),(.037,.115),(.119,.115),(.169,.067),(.186,.077),(.199,.022),(.24,.014))],'4e716c',17)
    g.tube('Gloss',[(x,1.872,z),(x,1.889,z-.116),(x,1.966,z-.179),(x,2.012,z-.208)],[.067,.043,.028,.031],'4f7269',11)
    g.tube('Gloss',loop((x,1.929,z+.127),.086,X,15),.018,'506d67',7,True)

def bank(C):
    g=C.group('落叶与纤道')
    # 墙边碎石、草丛与不同长度的排水沟盖。石阶缝隙渗着水。
    for j in range(39):
        z=-6+j*1.125
        if 1.38<z<4.955 or 7.4<z<11.006:continue
        x=-3.289-.181*cos(.474*z);h=C.height(z)
        if not 13<z<18:
            g.box('Block',(x,h+.016,z),(.254,.038,1.092),'7e8276',0,.903,offset=(R(0,1),0))
            for i in range(6):g.box('Iron',(x,h+.036,z-.412+.165*i),(.184,.002,.021),'292b25')
        for i in range(7):
            q=(x+R(-.379,.267),h+.013,z+R(-.512,.52))
            s=R(.013,.115)
            C.rock(g,q,(s,.327*s,.681*s),pick(['999986','868b68','7e7554','9d8667']),5,3,'Block',.174)
    for j in range(26):
        z=R(-8,20.4);x=C.bank(z)-R(.1,.412);h=C.height(z)
        if j%2:x=R(-3.8,-3.011)
        if j%3==0:rockLedge(C,g,x,h,z,-1 if x>0 else 1)
        for k in range(17):
            a=R(0,tau);s=R(.061,.218)
            p=(x+R(-.341,.206),h+.018,z+R(-.32,.42))
            d=unit(rot((.033,R(.023,.094),.212),a))
            C.frond(g,'Leaf',p,m(d,s),m(rot(X,a),.413*s),pick(['dd8344','b96321','ebad4d','daa245','cf8246']),(.171,.605,.332,.975))
    # 船桩间一截松弛的湿绳，留足两人说话的空当。
    post=C.MOOR_X
    for p,q in [((1.334,1.207,20.34),(post,1.268,21.12)),((post,1.366,21.12),(post,1.26,23.09)),((post,1.27,26.57),(post,1.323,28.16)),((post,1.286,28.16),(2.032,1.2,28.32))]:
        for k in range(3):
            line=[]
            for i in range(27):
                t=i/26;a=t*38+k*tau/3
                line.append(add(lerp(p,q,t),(.012*cos(a),-.213*4*t*(1-t)+.009*sin(a),.012*cos(a))))
            g.tube('Cord',line,.014,'cfaa75',5)
    for z in (21.12,23.09,26.57,28.16):
        for k in range(4):
            p=(post+.001,1.22,z)
            d=R(-.066,.053)
            g.tube('Flag',crv([add(p,(-.106,.005,d)),add(p,(-.178,-.16,d+.09)),add(p,(-.22,-.256,d+.193))],3),[.014,.019,.011,.016,.014,.017,.005],'8a2419',4)
        g.tube('Iron',loop((post+.01,1.31,z-.142),.088,Z,13),.014,'604635',6,True)
    for j in range(18):
        z=R(1,19) if j<11 else R(30,37)
        x=C.bank(z)+R(.157,.53)
        vine(g,(x,C.height(z),z),R(.5,1.43),.25)
        rockLedge(C,g,x+.242,R(.16,.43),z,1)
    # 芦苇和落在水上的叶，植株有不同的弯曲方向。
    for j in range(28):
        z=R(-5,43)
        if 20<z<29:continue
        x=C.bank(z)+R(.34,1.02)
        for k in range(8):
            a=R(0,tau);w=R(.27,1.16)
            root=(x+R(-.221,.241),-.03,z+R(-.221,.144))
            d=rot(X,a)
            end=add(root,add(m(Y,w),m(d,w*R(.13,.48))))
            mid=add(lerp(root,end,.5),m(Y,.157*w))
            g.tube('Linen',[root,mid,end],[.009,.007,.003],'898a55',4)
            if k%3==0:
                g.tube('Linen',[end,add(end,m(unit(sub(end,mid)),.21))],[.014,.032],'d1b47d',4)
            else:
                C.frond(g,'Leaf',mid,m(sub(end,mid),1.56),m(d,.098),'93a266',(.17,.61,.34,.98))
    for j in range(84):
        x=R(1.49,17);z=R(1,34)
        s=R(.057,.166)
        C.frond(g,'Leaf',(x,.0088,z),rot((s,0,0),R(-1.4,1.38)),(0,0,s*.57),'d9973d',(.179,.614,.336,.984))

def dress(C):
    bridge(C)
    bazaar(C)
    bank(C)
    # 西岸石街止于前排屋基。后巷沿崖向上，补到后排吊脚楼下，俯看时不透天。
    g=C.group('河街·西巷石基')
    def bed(u,v):
        z=-31.+v*126
        edge=-5.89-.437*cos(z*.147)
        return (edge-u*36.5,.429+max(0.,u-.145)*4.79+.178*sin(z*.28+u*11)*u,z)
    g.grid('Mortar',34,63,bed,'60564c',(15.21,49.82))
    for n in range(24):
        z=-14+4.27*n
        x=-13.86-.12*cos(z*.17)
        g.box('Brick',(x,.82,z),(2.81,2.82,4.29),'706a5d',uvsize=2.386)
        g.box('Slate',(x,2.235,z),(2.844,.184,4.276),'79756c',uvsize=1.94)
        for j in range(4):
            g.box('Slate',(x+1.387,2.322,z+(j-1.5)*1.064),(.277,.26,1.061),'727069',uvsize=1.693)
