"""大鹏。钩喙有独立上下喙，翎羽从头冠延到肩胛，左右收翅单独绑定。"""
from 王袍 import *
from 眼羽 import eyes
def bill(a):
    g=a.part('钩喙 · 蜡膜和喙尖',5)
    path=crv([(.146,1.557,.097,.072),(.213,1.562,.092,.084),(.264,1.548,.073,.089),(.315,1.52,.053,.081),(.349,1.486,.036,.068),(.362,1.449,.021,.043),(.363,1.414,.008,.022),(.354,1.383,.001,.004)],8)
    def surface(u,v,k=0):
        z,y,w,h=interp(path,v);t=pi*u
        return (cos(t)*(w+k),y+(h+k)*sin(t)**.723,z+.023*v*sin(t)**.746+.0012*cos(13*t+7*v))
    def color0(u,v):
        return tint(mix('b7894b','37271e',clamp(.212+.715*ss(.43,.93,v)+.136*cos(tau*u))),.933+.077*cos(41*u+11*v)+.041*sin(86*u+21*v))
    g.grid('Horn',54,len(path)-1,surface,color0)
    g.grid('Horn',35,44,lambda u,v:lerp(surface(0,v),surface(1,v),u),'31221e')
    underneath=crv([(.148,1.553,.092,.047),(.203,1.556,.09,.051),(.247,1.543,.075,.043),(.293,1.522,.052,.032),(.32,1.501,.032,.014),(.332,1.486,.005,.004)],9)
    def lower(u,v):
        z,y,w,h=interp(underneath,v)
        return (w*cos(u*pi),y-h*sin(pi*u),z)
    g.grid('Horn',36,len(underneath)-1,lower,lambda u,v:tint('735032',.823+.115*sin(u*29+v*11)))
    g.grid('Mouth',12,len(underneath)-1,lambda u,v:lerp(lower(0,v),lower(1,v),u),'221817')
    for s in (-1,1):
        edge=0 if s>0 else 1
        g.tube('Mouth',[surface(edge,v) for v in np.linspace(.0,.73,42)],.00334,'25191b',6)
        for k in range(3):
            g.tube('Horn',[surface(edge+s*(.018+k*.023),v,.00133)for v in np.linspace(.0,.713,47)],.00207 if k!=0 else .00368,'ba8a4e' if k==0 else '976538',6)
        pos=surface(.193 if s==1 else .807,.195,.0013)
        x=unit((-s*.621,0,.78));z=unit((s*.764,.38,.572));y=unit(cross(x,z))
        g.ball('Mouth',pos,(.022,.008,.0035),'221615',22,11,(x,y,z))
        g.tube('Horn',[add(pos,add(m(x,.023*cos(t)),m(y,.0098*sin(t))))for t in np.linspace(.0,tau,31)],.00318,'926138',6,True)
def wings(a,s):
    root=(s*.19,1.327,-.158)
    bone=a.joint(('左' if s<0 else '右')+'翼 · 收展',3,root,(s*.301,.719,-.293))
    g=a.part(('左' if s<0 else '右')+'翼 · 覆羽与飞羽',bone)
    r=a.r
    # 翼底是一整片折叠羽衣。飞羽之间有短绒覆底，从侧面看不到漏光。
    def coat(u,v):
        t=(u-.5)*2
        x=.186+.151*t
        x*=.802+.321*sin(pi*v)-.263*ss(.741,1,v)
        y=1.388-1.132*v+.063*sin(5*u)*v
        z=-.148-.211*ss(.0,.344,v)+.117*t*t+.045*v+.011*cos(33*u+v*6)
        return (s*x,y,z)
    g.grid('Feather',54,46,coat,lambda u,v:tint('1d2029',.93+.19*cos(27*u+v*4)))
    # 由内向外交叠，折翼经过肘后，最长的几根垂到膝下。
    for layer in range(5):
        count=14+4*layer
        for i in range(count):
            u=(i+.14)/count
            x=s*(.024+u*.296)
            y=1.343-.449*(1-layer/4)+.057*sin(u*pi)
            z=-.209-.089*(1-u)-.013*layer
            offset=.304*ss(.61,1,u)
            start=(x,y,z+offset*.41)
            mid=(x*1.041+s*.043,y-(.196+.079*(1-layer/4)),-.337+.169*u**3-.012*layer)
            end=(x*1.072+s*(.046 if layer else -.026),y-.724+.083*layer+.128*u+r(-.059,.082),-.389+.179*u**3-.013*layer)
            col=mix('121a24','423832',r(.067,.712))
            if (i+layer)%11==0:col='9b6b33'
            feather(g,start,mid,end,(cos(u*1.28),0,s*sin(u*1.28)),.051-.0031*layer,col,'171b21',True,'765133' if i%3==0 else '352f2a')
    g=a.part(('左' if s<0 else '右')+'肩 · 金翎',bone,2)
    for layer in range(4):
        for i in range(17):
            u=i/16;t=(u-.5)*2.911
            start=(s*.143,1.433,.131*sin(t))
            mid=(s*(.272+.034*layer),1.523-.024*layer,.179*sin(t)-.038)
            end=(s*(.394+.034*layer-.035*abs(sin(t))),1.364-.063*layer-.023*cos(t),.172*sin(t)-.172)
            feather(g,start,mid,end,(0,-.53*sin(t),1),.0356,tint('ad7c3d' if (i+layer)%4==0 else '393030',r(.732,1.165)),'1e1b1b',True,'b68c49')
def face(a):
    r=a.r;a.eye=(0,1.654,.166)
    neck(a,'1c1c21','47392d',.109,1.59,.051)
    g=a.part('鹰首 · 金瞳',5)
    g.loft('Feather',crv([(0,1.427,.036,.036,.031),(0,1.467,.065,.117,.127),(0,1.553,.038,.158,.156),(0,1.646,.023,.144,.149),(0,1.703,.008,.13,.141),(0,1.756,-.011,.086,.096),(0,1.783,-.013,.003,.015)],6),'242122',57)
    g.ball('Feather',(0,1.614,-.084),(.153,.153,.178),'201d20',32,19)
    for j in range(1155):
        t=r(-pi,pi);b=r(-.83,1.27)
        p=(.146*sin(t)*cos(b),1.611+.156*sin(b),.033+.154*cos(t)*cos(b))
        if abs(p[1]-1.638)<.034 and abs(p[0])<.126 and p[2]>.081:continue
        d=(.017*sin(t),.018*sin(b)-.013,-.047)
        g.strand('Feather',[p,add(p,(.013*sin(t),.012*sin(b),.012*cos(t))),add(p,d)],r(.00067,.0037),mix('1a1e23','634f3e',r(.053,.858)),4,3)
    for s in (-1,1):
        eyes(g,s,(s*.087,1.638,.156),.618,.032,.0174,'42362c','e7a32c','14100d',.315,1)
        low=[(.067*s,1.621,.17),(.097*s,1.608,.157),(.131*s,1.61,.121),(.169*s,1.629,.059)]
        g.tube('Lid',crv(low,5),.00463,'725438',9)
        for j in range(11):
            offset=.00336*j
            start=(s*(.034+.0042*j),1.645+offset,.185-.002*j)
            mid=(s*(.092+.003*j),1.667+offset,.176-.008*j)
            end=(s*(.163+.004*j),1.686+.01*j,.033-.016*j)
            feather(g,start,mid,end,(.0,.78,.52),.019,'433c34' if j!=4 else '9f7135','292729',True,'a17d49' if j<3 else None)
        for j in range(46):
            z=r(.041,.119);y=r(1.504,1.604);x=.139+.007*cos(j)
            feather(g,(s*x,y,z),(s*(x+.041),y-.024,z-.081),(s*(x+r(.049,.111)),y-r(.04,.19),z-.212),Y,r(.016,.033),mix('1e1e25','514535',r(.043,.739)),'292327',j%2==0)
        p=(s*.162,1.546,.116)
        g.hoop('Gold',p,.028,Z,.0041,'bd8c41')
        jewel(g,add(p,(0,-.034,.009)),'b58c4d',.025,False,'913c29')
        tassel(g,add(p,(0,-.056,.018)),a.r,'453531','bd8d48',25,.078)
        wings(a,s)
    g=a.part('冠羽 · 逆风',5)
    for i in range(143):
        t=tau*(i+.48)/143;x=.126*sin(t)
        y=1.689+.043*cos(t)+r(-.014,.067)
        z=.103*cos(t)
        start=(x*.734,y-.054,z)
        mid=(x*1.26,y+r(.064,.11),z-.119)
        end=(x*1.719,y+r(-.193,.058),z-r(.243,.398))
        if cos(t)<.0:end=(x*1.35,y-r(.106,.35),z-r(.213,.315))
        c='9d6d3a' if i%9==0 else mix('1f212a','433b35',r(.0,.851))
        feather(g,start,mid,end,(1,-sin(t),0),r(.018,.046),c,'181921',i%2==0,'95672e' if i%9==0 else None)
    for j in range(27):
        t=(j/26-.5)*2
        feather(g,(.033*t,1.639,.159),(.082*t,1.716,.124),(.177*t,1.842-.048*abs(t),.001),X,.021,'4c4540' if j%7 else '977044','221f21',True)
    bill(a)
