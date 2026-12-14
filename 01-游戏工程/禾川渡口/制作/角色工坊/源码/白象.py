"""白象。耳廓如扇，鼻子沿七段骨节弯向左颊，避开水碗。"""
from 王袍 import *
from 眼羽 import eyes
def fan(a,s):
    root=(s*.129,1.621,.035)
    bone=a.joint(('左'if s<0 else '右')+' · 耳扇',5,root,(s*.28,1.527,-.018))
    g=a.part(('左'if s<0 else '右')+'耳 · 皱缘',bone)
    curve=crv([(.141,1.726,.02),(.191,1.749,.018),(.253,1.743,.013),(.309,1.709,-.013),(.336,1.661,-.019),(.327,1.606,-.041),(.299,1.574,-.017),(.296,1.528,-.034),(.236,1.47,-.046),(.193,1.425,-.061),(.148,1.437,-.026),(.128,1.542,.037),(.127,1.689,.058),(.141,1.726,.02)],6)
    center=(.169,1.604,.011)
    def face(u,v,k=0):
        x,y,z=lerp(center,interp(curve,u),v)
        z+=.024*sin(pi*v)+.018*sin(3*u*tau+2*v)*v
        z+=.0091*sin(11*u*tau+v*3)*v+.0037*sin(24*tau*u-2*v)*v
        wave=.0026*cos(17*tau*u)*v*v+.0021*cos(34*tau*u+2*v)*v*v
        return (s*(x+wave),y+wave,z+k)
    g.grid('Neck',139,28,face,lambda u,v:mix('996450','ba9480',.267+.44*v+.17*cos(u*tau*11+v*3)),flip=s<0)
    g.grid('Neck',139,22,lambda u,v:face(u,v,-.009),lambda u,v:tint('967563',.917+.082*sin(11*tau*u)),flip=s>0)
    g.grid('Neck',139,3,lambda u,v:face(u,1,-.009*v),'ad866e')
    g.tube('Neck',[face(t,.98,-.0018)for t in np.linspace(0,1,143)],.0067,'bf9c84',8,True)
    for k in range(35):
        u=(k+.5)/35
        pts=[face(u+.044*sin(pi*v),v,.0021) for v in np.linspace(.084,.973,26)]
        g.tube('Neck',pts,np.linspace(.0029,.00048,26),tint('805747',a.r(.929,1.51)),5)
    jewel(g,face(.586,.777,.012),'c6a05f',.037,False,'723e29')
    tassel(g,face(.586,.779,.014),a.r,'a67c42','cfad6b',37,.103)
def trunk(a):
    # 先垂至胸口，再向外卷曲。每个横截面沿前一环的横轴运输，避免拐弯处翻面。
    knots=[(.0,1.719,.149,.075),(.0,1.59,.238,.079),(-.003,1.48,.308,.069),(-.024,1.417,.388,.062),(-.074,1.373,.464,.054),(-.155,1.341,.516,.046),(-.235,1.352,.547,.041),(-.301,1.414,.58,.033)]
    nodes=[5]
    for k in range(len(knots)-1):
        nodes.append(a.joint('鼻卷 · '+str(k+1),nodes[-1],knots[k][:3],knots[k+1][:3]))
    g=a.part('象鼻 · 横褶与鼻翼',5)
    curve=crv(knots,18)
    basis0=[];ax=X
    for i,q in enumerate(curve):
        d=unit(sub(curve[min(i+1,len(curve)-1)],curve[max(i-1,0)]))
        up=unit(cross(d,ax));ax=unit(cross(up,d))
        basis0.append((ax,up,d))
    def line(u,v,k=0):
        t=tau*u
        i=round(v*(len(curve)-1))
        a1,a2,d=basis0[i];x,y,z,r=curve[i]
        crease=.0014*cos(32*tau*v+.91*sin(t*3)+.76*sin(v*87+t*6))+.0013*cos(54*tau*v+t*4)
        r+=k+crease+.0026*cos(t*7-v*3)+.006*ss(.934,1,v)
        return add((x,y,z),add(m(a1,r*cos(t)),m(a2,r*.946*sin(t))))
    g.grid('Neck',62,len(curve)-1,line,lambda u,v:tint('a7816b',.918+.079*cos(34*tau*v+.53*sin(u*tau*3))+.038*cos(11*tau*u+v*4)+.053*sin(21*tau*u+6*v)),(1.33,3.324))
    for i in range(34):
        v=(i+.59)/34
        g.tube('Neck',[line(u,v+.0037*sin(u*9+i),.00041)for u in np.linspace(0,1,68)],.00098,tint('90705a',1.088+.142*cos(i)),5,True)
    e=knots[-1][:3];x,y,d=basis0[-1]
    g.ball('Neck',e,(.038,.036,.011),'ba9078',31,16,(x,y,d))
    for s in (-1,1):
        p=add(e,add(m(x,s*.014),m(d,.0087)))
        g.ball('Mouth',p,(.008,.016,.0038),'432b23',24,12,(x,y,d))
        g.tube('Neck',[add(p,add(m(x,.0089*cos(b)),m(y,.0174*sin(b))))for b in np.linspace(0,tau,22)],.00262,'cda28b',6,True)
    C=np.asarray(curve)[:,:3];P=np.asarray(g.verts)
    index=np.argmin(np.sum((P[:,None]-C[None])**2,2),axis=1)
    g.weights=[skinweight(nodes[i],nodes[i+1],(k-i*18)/18)for k in index for i in [min(k//18,len(nodes)-2)]]
def face(a):
    r=a.r;a.eye=(0,1.645,.186)
    neck(a,'8d7061','bc9683',.149,1.611,.05,False)
    g=a.part('象首 · 垂目',5)
    q=crv([(1.383,.049,.074,.064),(1.42,.118,.119,.066),(1.488,.155,.142,.062),(1.567,.18,.154,.05),(1.661,.176,.149,.035),(1.733,.158,.152,.024),(1.78,.119,.116,.009),(1.803,.069,.064,.009),(1.804,.001,.001,.003)],7)
    def skull(u,v,k=0):
        t=tau*u
        y,w,d,z=interp(q,v)
        rip=.0031*cos(15*t+v*3)+.0016*sin(t*41+v*7)+.0021*sin(86*v+2.15*cos(t*8))
        return ((w+k+rip)*sin(t),y+.004*cos(7*t+2*v),z+(d+k+rip)*cos(t))
    g.grid('Neck',122,62,skull,lambda u,v:tint('ab8872',.919+.062*cos(15*tau*u+v*3)+.051*sin(86*v+2.15*cos(tau*u*8))))
    for s in (-1,1):
        fan(a,s)
        p=(s*.114,1.639,.163)
        eyes(g,s,p,.584,.027,.0108,'a58570','806141','241a15',-.18,2)
        g.ball('Neck',(s*.072,1.704,.131),(.080,.062,.067),'ac8670',31,19)
        for j in range(7):
            d=.0043*j
            g.arc('Neck',[(s*.018,1.713+d,.173),(s*.081,1.688+d,.192),(s*.119,1.678+d,.171),(s*.15,1.656+d,.113)],.00218,tint('a58470',r(.741,1.165)))
        hood=crv([(s*.061,1.669,.187),(s*.086,1.661,.19),(s*.114,1.653,.178),(s*.149,1.65,.138)],6)
        g.tube('Neck',hood,[.0034+.007*sin(pi*i/18)for i in range(19)],'8d6a59',11)
        for j in range(27):
            d=r(-.008,.007)
            pts=[(s*.107,1.697+d,.178),(s*.119,1.677+d,.18),(s*.147,1.651+d,.133),(s*.172,1.623+d,.088)]
            g.strand('Brow',pts,r(.00028,.00128),mix('6a5242','bec0a7',r(.012,.81)),3,4)
        g.ball('Neck',(s*.089,1.544,.167),(.068,.081,.061),'9f7967',29,17)
        path=crv([(s*.119,1.549,.166,.034),(s*.15,1.483,.22,.031),(s*.183,1.439,.295,.028),(s*.216,1.443,.379,.019),(s*.241,1.453,.443,.01),(s*.274,1.507,.492,.00054)],6)
        tusk=a.part(('左' if s<0 else '右')+'象牙 · 金箍',5)
        tusk.tube('Tooth',[p[:3]for p in path],[p[3]for p in path],'e2c995',25)
        for i in [4,5,7,8]:
            tusk.hoop('Gold',path[i][:3],path[i][3]+.0017,sub(path[i+1],path[i-1]),.00358,'bd9051',26)
    # 小冠与垂在太阳穴处的青金石。
    g.loft('Gold',[(0,y,.021,w,w*1.037) for y,w in [(1.76,.083),(1.776,.111),(1.809,.102),(1.83,.079),(1.834,.001)]],'9c6c36',48)
    for k in range(13):
        t=tau*k/13
        p=(.096*sin(t),1.805,.022+.096*cos(t))
        g.ball('Copper',p,(.023,.029,.023),'aa7a3b')
        g.ball('Gloss',add(p,(.011*sin(t),.0,.011*cos(t))),(.015,.019,.015),'436359')
        g.ball('Gold',add(p,(.0,.029,.0)),(.008,.01,.008),'dcac61')
    for i in range(4):
        g.hoop('Gold',(0,1.829+i*.014,.023),.077-i*.013,Y,.0078,'c39344',28)
    g.ball('Gloss',(0,1.88,.023),(.029,.031,.029),'678478',23,12)
    trunk(a)
    g=a.part('象牙珠与护心莲',3)
    chain=[]
    for s in (-1,1):
        pts=crv([(s*.183,1.43,-.049),(s*.217,1.43,.093),(s*.196,1.362,.166),(s*.162,1.208,.246),(s*.144,1.015,.273),(s*.109,.942,.294),(s*.011,.906,.311)],4)
        chain.extend(pts)
        g.tube('Cord',pts,.00636,'785632',7)
        for k,p in enumerate(pts[1::2]):
            g.ball('Gold' if k%4==0 else 'Tooth',p,(.026,.027,.026),'ac813c' if k%4==0 else 'ead4ac',18,13)
    jewel(g,(0,.867,.317),'c2964a',.067,False,'9a5333')
    tassel(g,(0,.809,.311),r,'a3824d','c4974e',53,.145)
