"""依山立柱，铺两层外廊。正面沿局部负深度方向，后墙埋入崖面。"""
from 坊 import *
import 雨山 as M
r=M.r;one=M.one

def gallery(C,g,root,angle,n=5,D=4.34,bay=2.224,levels=1,stilts=6,depth=1,col='8b4d33',awning=True):
    W=n*bay;H=3.124
    def q(u,y=0,z=0):return add(root,rot((u,y,z),angle))
    def box(mat,p,s,c='946f59',uv=2.17,end=()):
        g.box(mat,q(*p),s,c,angle,uv,skip=end,offset=(r(0,1),.256))
    def beam(a,b,w=.14,c='906b54',h=None):
        g.beam('Oak',q(*a),q(*b),w,h or w,c,1.86)
    dark='574432';deep='623929';red=col
    # 每个开间一座木排架，穿枋受力，靠外的一排柱脚伸入斜岩。
    for i in range(n+1):
        u=W*i/n-W*.5
        for j in (-1,1):
            v=-1.502 if j<0 else 1.612
            bottom=-stilts*r(.94,1.08)
            g.tube('Oak',[q(u,bottom,v),q(u,-.232,v)],[.168,.19],one(['94704e','88654b','715748']),10,uvsize=2.21)
            for f in range(max(1,ceil(stilts/3.6))):
                y=-.8-f*3.6
                box('Beam',(u,y,v),(.437,.267,.44),dark)
                if i<n:
                    beam((u,y,v),(u+bay,y,v),.173)
                    for sign in (-1,1):
                        x=u+(1+sign)*bay*.5
                        beam((x,y-1.821,v),(x-sign*bay*.452,y+.218,v),.144,'987557')
                if j<0:beam((u,y-.203,v),(u,y-.203,1.71),.172,'75563e')
            if depth and j<0:C.rope(g,q(u,-.636,v),.201,5,'927043',.03)
        box('Beam',(u,-.247,.967),(.32,.334,5.85),'9a7356')
        beam((u,-2.268,1.631),(u,-.231,-1.591),.181,'735741')
    for i in range(ceil(W/.246)):
        u=-W*.5+(i+.5)*.246
        box('Deck',(u,-.066,.995),(.242,.132,D+2.367),tint('90705c',r(.86,1.124)),1.694)
    for j in range(levels):
        y=H*j
        box('Wall',(0,y+H*.49,D*.538),(W,H*.976,D-.184),'bba685' if j else '78644d',3.05)
        if j:
            box('Deck',(0,y-.084,.108),(W+.385,.16,D+1.21),'8c6154',2.27)
        for dy in (.163,H-.342,H-.144):
            box('CanopyRed',(0,y+dy,-.06),(W+.242,.146,.284),red)
        box('Beam',(0,y-.237,-1.514),(W+.674,.312,.334),dark)
        for i in range(n):
            u=bay*(i+.5)-W*.5; door=i==round(n*.52)-1 and j==0
            wi=bay-.246
            shade=one(['e4a05d','ffb563','e68537','ad6932','f6b15b','3f3024'])
            box('Deck',(u,y+1.466,.058),(bay-.04,2.673,.147),one(['7c5338','835939','a06842','74503c']))
            if not door:
                box('Paper' if shade!='3f3024' else 'Iron',(u,y+1.612,-.037),(wi,1.451,.104),shade)
                for l in (-1,1):box('Beam',(u,y+1.613+l*.736,-.117),(wi+.13,.104,.17),deep)
                for l in range(9 if depth else 5):
                    z=u+wi*(l/(8 if depth else 4)-.5)
                    box('Beam',(z,y+1.623,-.114),(.056 if l%2==0 else .026,1.416,.096),deep)
                for v in (.137,.278,1.159,1.284):
                    box('Beam',(u,y+.907+v,-.122),(wi,.042,.087),deep)
                if depth:
                    for h in (1.126,2.129):
                        for l in range(4):
                            x1=u+wi*(l/4-.375)
                            box('Beam',(x1,y+h,-.116),(.036,.291,.076),dark)
                    for k in range(4):
                        box('CanopyRed',(u+wi*(k/4-.375),y+.536,-.036),(.072,.55,.083),red)
                if (i+j)%2==0:C.spot(q(u,y+1.34,-.29),.56)
            else:
                for l in range(1,9):
                    box('CanopyRed',(u+wi*(l/8-.56),y+1.372,-.045),(wi*.119,2.297,.149),red)
                for h in (.392,1.69,2.331):
                    box('Beam',(u,y+h,-.126),(wi,.103,.109),deep)
                    for l in range(6):
                        p=q(u+wi*(l/6-.414),y+h,-.187)
                        g.ball('Gold',p,(.02,.02,.02),'dcab61',6,4)
                for l in (-1,1):
                    pivot=u+.121*l
                    close=depth and levels>1
                    # 盘钉吃入门板，圆鼻穿过活动铜环。近处能看到圆鼻的开口和压边。
                    g.tube('Iron',[q(pivot,y+1.253,k)for k in (-.111,-.133,-.146)],
                           [.071,.071,.062],'876746',22 if close else 10,cap=True)
                    g.tube('Gold',[q(pivot,y+1.253,k)for k in (-.138,-.157,-.183)],
                           [.042,.036,.019],'ae824f',12 if close else 7,cap=True)
                    g.tube('Gold',loop(q(pivot,y+1.253,-.219),.038,rot(X,angle),24 if close else 10),
                           .009,'976c3b',8 if close else 5,True)
                    g.tube('Gold',loop(q(pivot,y+1.174,-.224),.079,rot(Z,angle),38 if close else 16),
                           .013,'b8834c',10 if close else 6,True)
                    if close:
                        g.tube('Gold',loop(q(pivot,y+1.253,-.144),.058,rot(Z,angle),28),.004,'ba8c52',6,True)
                C.sign(g,q(u,y+2.653,-.18),'Shop2',1.63,.581,rot((0,0,-1),angle),'edbd74','542f22')
            # 明间留口，廊下能看见成堆的货物。
            if not door or j:
                for h in (.117,.734,.873):
                    box('CanopyRed',(u,y+h,-1.786),(bay,.087,.116),one([red,'783e2d','88422e']))
                for l in range(1,9):
                    x=u-bay*.5+l*bay/9
                    box('Beam',(x,y+.421,-1.782),(.048,.615,.045),dark)
                    if depth and not l%2:box('CanopyRed',(x,y+.41,-1.782),(.084,.118,.073),red)
                if depth and (i+2*j)%3==0:C.barrel(g,q(u-.375,y,-.735),.329,.809,1)
            if depth and j==0 and i in (0,n-1):
                for k in range(4):
                    C.sack(g,q(u+(k%2-.5)*.594,y,-.531-.55*(k//2)),.253)
                C.sack(g,q(u+.078,y+.423,-.821),.265)
        for i in range(n+1):
            u=i*bay-W*.5
            box('Beam',(u,y+H*.489,.017),(.194,H,.212),dark)
            g.tube('CanopyRed',[q(u,y+.092,-1.632),q(u,y+H-.207,-1.632)],[.114,.105],red,10,uvsize=1.33)
            for h in (.062,H-.482):
                box('Beam',(u,y+h,-1.63),(.307,.148,.309),'9c704b')
                box('CanopyRed',(u,y+h+.092,-1.63),(.36,.065,.361),deep)
            box('Beam',(u,y+H-.169,-1.076),(.228,.217,2.772),one([deep,red]))
            for d in (-1,1):
                beam((u,y+H-1.016,-1.627),(u+d*.705,y+H-.212,-1.627),.086,deep)
            if depth:
                for k in range(3):
                    box('CanopyRed',(u,y+H-.462+.092*k,-1.68-.131*k),(.62+.169*k,.099,.273),one(['8c5334','8a3a2b']))
                beam((u,y+H-.791,-1.675),(u,y+H-.293,-2.257),.116,deep)
            if i%2==0:C.lantern(g,q(u+.215,y+2.098,-2.114),.704,'ffab4c',.438,False,True)
        for side in (-1,1):
            u=side*W*.5
            for f in range(3):
                box('Beam',(u,y+1.415,.165+D*f/3),(.283,2.826,.18),red)
            for h in (.434,.902,2.269):box('Beam',(u,y+h,D*.526),(.211,.117,D),red)
            for l in range(2):
                d=D*(.219+l*.479)
                box('Paper',(u+side*.057,y+1.571,d),(.123,1.346,D*.33),'ee9858')
                for k in range(7):box('Beam',(u+side*.125,y+1.576,d+D*.334*(k/6-.5)),(.042,1.353,.061),dark)
            for h in (1.182,1.978):box('Beam',(u+side*.12,y+h,D*.5),(.044,.062,D),deep)
    # 曲面瓦、瓦当、檐口，保留翘角。庑廊带下垂旧布幅。
    C.roof(g,q(0,H*levels+.015,D*.5-1.11),W+1.896,D+3.93,1.664,angle,depth,'98a8b8','875e4b')
    if levels>1:C.roof(g,q(0,H-.007,-.82),W+.984,3.763,.75,angle,depth,'8996a5','785242')
    if awning:
        for j in range(n):
            u=bay*(j+.5)-W*.5
            h=H*levels-.131
            def edge(t,v):
                return q(u+(t-.5)*bay,h-v*(.154+.333*sin(t*pi))+.044*sin(t*14+v*3),-2.571-.19*sin(pi*v)*sin(t*pi)+.076*cos(t*13.4))
            g.grid('Flag',13,4,edge,lambda a,b:tint('963927',.54+.33*b+.166*cos(11*a)),(2,1))
            g.tube('Cord',[edge(k/14,1.)for k in range(15)],.016,'d09751',4)
    return q
