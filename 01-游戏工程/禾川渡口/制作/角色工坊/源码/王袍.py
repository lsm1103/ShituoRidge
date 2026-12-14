"""三位席主的礼服。衣缘按各自的肩宽、喉部轮廓裁制。"""
from 席具 import *
from 眼羽 import feather,ruff,claws
from 兽面 import neck
def jewel(g,p,c='ab8545',w=.042,back=False,gem='5f877c'):
    x,y,z=p
    s=-1 if back else 1
    g.ball('Copper',p,(w,w,w*.365),tint(c,.61),23,14)
    for j in range(2):g.hoop('Gold',(x,y,z+s*w*.157),w*(.927-.19*j),Z,w*.049,c,41)
    for i in range(12):
        b=i*tau/12
        q=add(p,(cos(b)*w*.58,sin(b)*w*.58,s*.274*w))
        g.ball('Gold',q,(w*.255,w*.114,w*.114),tint(c,1.052),10,7,((cos(b),sin(b),.0),(-sin(b),cos(b),.0),Z))
    g.ball('Gloss',add(p,(0,0,s*w*.344)),(w*.371,w*.371,w*.219),gem,21,12)
    g.hoop('Gold',(x,y,z+s*w*.387),w*.4,Z,w*.046,tint(c,1.139),22)
def tassel(g,p,r,c='73412e',gold='b18b47',n=41,l=.129):
    x,y,z=p
    g.hoop('Copper',(x,y-.012,z),.012,Z,.00358,gold,17)
    g.ball('Gold',(x,y-.034,z),(.016,.019,.015),gold,14,8)
    for i in (-1,1):g.hoop('Gold',(x,y-.034+i*.012,z),.014,Y,.0031,tint(gold,.788))
    for k in range(n):
        t=tau*k/n;d=r(.008,.015)
        pts=[(x,y-.034,z),(x+.012*sin(t),y-.055,z+.012*cos(t)),(x+.019*sin(t),y-.068-l*.34,z+.019*cos(t)),(x+d*1.82*sin(t)+.009,y-.068-l*r(.672,1.07),z+d*1.76*cos(t)+.013)]
        g.strand('Silk',pts,r(.001,.0028),tint(c,r(.657,1.279)),4,3,.366)
def collar(a,slot,colors,stout,panel):
    main,inside,edging=colors
    g=a.part('礼服 · 回纹与伏金线',3,slot)
    for s in (-1,1):
        paths=[(.138*s,1.341,-.132),(.192*s,1.414,.011),(.193*s,1.377,.157),(.157*s,1.295,.224+stout*.497),(.101*s,1.232,.243+stout*.452),(-.138*s,1.025,.193+.82*stout)]
        def n(t):return unit((s*(.76-t),1.607*bump(t,.22,.148),2*t-.396))
        f=stripe(g,paths,.093 if a.idx==12 else .083,inside,n,'Silk',edging,steps=11,fold=.007)
        for k in (.118,.83):
            g.tube('Gold',[add(f(k,t),m(n(t),.0016)) for t in np.linspace(.01,.966,56)],.00168,edging,5)
        for j in range(11):
            pts=[add(f(u,v),m(n(v),.0033))for u,v in [(.197,(j+.451)/11),(.5,(j+.152)/11),(.81,(j+.45)/11),(.5,(j+.807)/11),(.197,(j+.451)/11)]]
            g.arc('Fleck',pts,.00154,edging,5,3)
        g.ball('Copper',f(.49,.529),(.012,.013,.008),edging)
    settle(a,None,g)
    g=a.part('提花下摆 · 金线莲瓣',0,slot)
    for ring0 in (0,.5):
        for k in range(13):
            b=(k-6)*.031+ring0
            for s in (-1,1):
                lo=.102
                h=.111+.081*cos(k*3)+.066*bump(k,6,2)
                g.arc('Fleck',[panel(b+s*.011*sin(pi*u)**1.325,lo+h*u,.003) for u in np.linspace(.0,1,16)],.00168,edging,5,2)
            g.arc('Fleck',[panel(b+.0041*sin(pi*u),lo+h*u*.817,.0039) for u in np.linspace(.0,1,10)],.00132,edging,5,2)
def stole(a,slot,c,trim,width=.113):
    g=a.part('披帛 · 金线绣边',3,slot)
    for s in (-1,1):
        path=[(s*.158,.381,-.281),(s*.291,.754,-.215),(s*.277,1.221,-.217),(s*.241,1.445,-.075),(s*.268,1.458,.048),(s*.321,1.389,.144),(s*.436,1.181,.158),(s*.471,.944,.137),(s*.392,.519,.211),(s*.407,.243+.073*s,.136)]
        f=stripe(g,path,lambda v:width*(1+.137*sin(13*v)),c,lambda t:unit((s*.786,1.456*bump(t,.4,.113),t*2-.78)),'Silk',trim,steps=13,fold=.013)
        for j in (.063,.912):
            g.tube('Fleck',[f(j,v)for v in np.linspace(.002,.996,110)],.0023,trim,5)
        for k in range(62):
            p=f(k/62,.999)
            g.strand('Fleck',[p,add(p,(.007,-.023,.004)),add(p,(.008,-a.r(.036,.07),.0))],a.r(.00064,.0029),tint(trim,a.r(.596,1.212)),4,3,.36)
    settle(a,None,g)
def mantle(a,slot,main,edge):
    g=a.part('宽披风 · 包金下缘',3,slot)
    def surface(u,v,k=0):
        b=(u-.5)*(3.572-1.013*v)
        w=.148+.239*ss(.0,.181,v)+.072*v
        d=.161+.173*ss(.0,.241,v)+.109*v
        r=.015*sin(11*b+2*v)+.008*cos(29*b+v*4)+k
        return (sin(b)*(w+r),1.478-v*1.339+.043*sin(b*4)*v+.039*cos(8*b)*v,.018-cos(b)*(d+r)-.058*v)
    g.grid('Silk',111,71,surface,lambda u,v:tint(main,.919+.082*cos(41*u+v*2)+.092*sin(71*u+v*7)),(4.51,3.144))
    for h in (.034,.096,.927,.969,.988):
        g.tube('Fleck',[surface(u,h,.0024)for u in np.linspace(.0,1,144)],.00338,edge,6)
    for u in (.0,.017,.966,1):
        g.tube('Fleck',[surface(u,v,.001)for v in np.linspace(.0,1,92)],.00276,edge,6)
    for j in range(43):
        g.arc('Fleck',[surface((j+t)/43,.949+.017*sin(t*tau),.0025) for t in np.linspace(0,1,13)],.00148,tint(edge,.844),5,1)
    settle(a,None,g)
def paws(a,base,nail,elephant=False,bird=False):
    for s in (-1,1):
        title='左' if s<0 else '右'
        boot=13 if s<0 else 22
        g=a.part(title+' · 腿与足',boot)
        p=(.162*s,.0,.022)
        path=crv([(.013,.062,.066),(.072,.087,.096),(.138,.071,.078),(.218,.059,.064),(.319,.063,.069),(.366,.075,.084),(.526,.101,.116),(.811,.113,.136),(.978,.101,.108)],5)
        if bird:
            path=[(y,w*.625 if y<.33 else w,h*.59 if y<.33 else h)for y,w,h in path]
        g.loft('Neck' if elephant or bird else 'Fur',[(s*(.178-.068*y),y,.004,w,h)for y,w,h in path],base,39,
            lambda p,u,v:add(p,(.0031*cos(5*u*tau+2*v),.0031*cos(9*u*tau+8*v),.003*cos(7*u*tau+v))))
        g.weight(0,lambda x,y,z:skinweight(boot-1,boot-2,(y-.364)/.241) if y>.278 else skinweight(boot,boot-1,(y-.082)/.107))
        if bird:
            claws(a,g,(s*.177,.019,.057),s,'966739','382720')
        else:
            x=s*.177
            g.ball('Neck' if elephant else 'Fur',(x,.069,.051),(.109,.068,.133),tint(base,1.048),34,16)
            for j in range(4):
                t=(j-1.5)/1.63
                z=.131-.035*abs(t)**2;xx=x+.091*t
                g.ball('Neck' if elephant else 'Fur',(xx,.041,z),(.0354,.039,.063),tint(base,.95+.063*cos(3*j)),15,10)
                if elephant:
                    g.ball('Tooth',(xx,.032,z+.051),(.027,.024,.014),nail,18,11)
                else:
                    g.tube('Horn',crv([(xx,.059,z+.031),(xx,.062,z+.062),(xx+t*.01,.043,z+.081),(xx+t*.012,.008,z+.089)],5),np.linspace(.016,.00075,16),nail,12)
            for v in range(3):
                g.hoop('Leather',(x,.113+.009*v,.009),.086-.0018*v,Y,.0067,tint('6a4832',.92+.137*v))
            g.ball('Copper',(x,.126,.096),(.026,.02,.009),'b89351')
def king(a):
    lion=a.idx==12;ivory=a.idx==13
    stout=.057 if lion else .072 if ivory else .033
    params={12:[('21362e','282622','be9250'),('29413a','524032','b98c4a')],
        13:[('c7b28e','927958','edcd8a'),('bca277','865440','d6ad65')],
        14:[('191c24','282528','c59545'),('252535','332a29','d09e50')]}[a.idx]
    if lion:
        from 青狮 import face
    elif ivory:
        from 白象 import face
    else:
        from 大鹏 import face
    face(a)
    paws(a,'453f34' if lion else '937461' if ivory else '7e5839','caac79' if lion else 'c5ab85',ivory,a.idx==14)
    if ivory:
        p=serve(a,'987967',1.071,.049)
        g=a.part('清水碗 · 绕莲纹',3)
        bowl(g,add(p,(0,-.00082,0)),.18,.117,'b99e70','c3a673','Copper',water=True,foot=.74)
    else:
        joint(a,1,(.381,1.16,.167),(.279,1.159,.412),(-.584,.024,.812),(-.793,.019,-.601))
        joint(a,-1,(-.349,1.155,.089),(-.417,.935,.196),(.108,-1,.13),(.962,-.037,-.233))
        arms(a,'5a5043' if lion else '765134',1.057 if lion else 1.012,holds=(1,))
        cup(a,1,0,'597167' if lion else 'b87524','b48c4a' if lion else 'daa651')
    for slot,colors in enumerate(params,1):
        body,panel=robe(a,slot,colors,stout,True,.184 if lion else .179,open=.041,neck=.018)
        for s in (-1,1):layers(a,s,slot,colors,True,False,.111 if slot==1 else .159,.116 if slot==1 else .136)
        collar(a,slot,colors,stout,panel)
        waist(a,slot,'503427' if not ivory else '82664b',colors[2],stout,True,1.02,'金花')
        if slot==2:
            if ivory:stole(a,slot,'93624a','d8b671',.133)
            else:mantle(a,slot,colors[0],colors[2])
    g=a.part('鎏金腰扣与长穗',1)
    p=(0,1.017,.219+stout*.928)
    gold=params[0][2]
    jewel(g,p,gold,.078,False,'42766a' if lion else 'a1160e' if ivory else 'af671a')
    tassel(g,add(p,(0,-.048,.012)),a.r,'905934' if ivory else '563126',gold,48,.163)
    for s in (-1,1):
        v=add(p,(s*.188,.00,-.059))
        for j in range(9):
            q=add(v,(s*.018*sin(j*.469),-.032*j,.012*sin(j)))
            g.ball('Gold' if j%3==0 else 'Gloss',q,(.0166,.0172,.0166),'9e7139' if j%3==0 else '664032',17,9)
        tassel(g,q,a.r,'442a24' if not ivory else 'c59463',gold,33,.11)
    return a
