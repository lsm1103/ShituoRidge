"""阿蓠的制作版两套手势与雨蓑。局部尺寸以米计。"""
from 摆姿 import Actor, joint, hand, transfer, np
from 作坊 import *

def rebind(g,src,dst):
    # 两套衣装随同一副骨架呼吸，乙的右肘往前抬。按顶点权重反算绑定空间，
    # 尤其腕口既跟随桡尺骨又跟随掌骨，逐骨逆变换后再插值会压扁这一圈。
    ids,weights=map(np.asarray,zip(*g.weights))
    def blend(a):
        matrices=[a.pose.get(i,np.eye(4)) for i in range(26)]
        for _,parent,_,_ in a.extra:matrices.append(matrices[parent])
        return np.einsum('nt,ntjk->njk',weights,np.asarray(matrices)[ids,:3,:])
    old,new=blend(src),blend(dst)
    target=np.einsum('nij,nj->ni',old[:,:,:3],g.verts)+old[:,:,3]
    v=np.linalg.solve(new[:,:,:3],(target-new[:,:,3])[...,None])[:,:,0]
    g.verts=list(map(tuple,v))
    g.norm=[O]*len(v)
    dst.parts.append(g)

def boatwoman(a,lantern):
    # 肩和肘固定，左臂由两套共用。左右腕留微小的前后差，拇指朝前。
    c='a46b4d'
    joint(a,-1,(-.263,1.126,.008),(-.272,.881,.082),(.044,-.996,.126),(.952,.048,-.23))
    elbow=(.266,1.13,.03)
    joint(a,1,elbow,(.265,.892,.091),(-.063,-.989,.098),(-.976,.09,-.196))
    hand(a,-1,c,slender=.967)
    # 用前臂转向作公用绑定轴。若把垂腕的折角重复叠到提灯手上，
    # 在未摆姿的编辑模式下腕背会挤到掌根。右手指骨同样换回此坐标系。
    base=Actor(a.idx,True)
    base.extra=list(a.extra)
    base.pose=dict(a.pose)
    relaxed=hand(base,1,c,slot=1,slender=.967)
    mat=np.linalg.inv(a.pose[18])@a.pose[19]
    a.pose[25]=a.pose[19]=a.pose[18].copy()
    for name,parent,head,tail in base.extra[-15:]:
        a.joint(name,parent,transfer(mat,head),transfer(mat,tail))
    rebind(relaxed,base,a)
    # 先在乙的实际姿势里生成手和灯，食指与拇指包住提梁。临时骨架只用于
    # 解算，沿用左手之后的十五个指骨索引，绝不向成品重复追加右手骨骼。
    b=Actor(a.idx,True)
    b.extra=a.extra[:-15]
    b.handgrip=True
    joint(b,1,elbow,(.219,1.058,.294),(-.301,-.762,.479),(-.927,.012,-.272))
    palm=hand(b,1,c,grip=True,slot=2,slender=.967)
    palm.name+=' · 提灯'
    assert [bone[:2] for bone in b.extra]==[bone[:2] for bone in a.extra]
    lantern(b)
    a.lantern_arm=b.arms[1]
    a.lantern_bind=transfer(np.linalg.inv(a.pose[19]),a.lantern_arm[3]())
    for g in b.parts:rebind(g,b,a)
def raincoat(a,slot):
    """下层长蓑承水，上层短蓑盖住捆结。长叶束从肩背按重力垂落，临近手臂绕开。"""
    g=a.part('蓑衣 · 草骨与雨丝',3,slot)
    r=random.Random(73237).uniform
    def surface(u,v,b=0,level=None):
        # 先横过肩峰，再向下垂，右侧为提灯的肘部开衩。
        u2=abs(u)
        drop=ss(.13,.32,v)
        spread=2.932-.391*ss(.0,.17,v)-(.845 if u>0 else .565)*drop
        if level==4:spread+=.52*ss(.13,.248,v)
        phi=u*spread
        bend=.0073*sin(12*u+2*v)+.0054*sin(29*u-2*v)+.0022*sin(61*u+5*v)
        bulge=(bend+.012*sin(6*u-4*v))*ss(.054,.32,v)
        flare=.033*v*v
        w=.099+.208*(1-(1-clamp(v/.218))**2)+.03*ss(.1,.293,v)+flare
        d=.098+.117*(1-(1-clamp(v/.229))**2)+.039*ss(.109,.535,v)+.017*v
        x=sin(phi)*(w+bulge+b)
        z=.013-.035*v-cos(phi)*(d+bulge+b)
        y=1.475-.998*v+.051*sin(pi*clamp(v/.316))+.022*bump(v,.142,.079)*(1-u2)
        y-=.035*ss(.6,1,u2)*(1-drop)
        y+=.046*sin(8*u+.714)*ss(.41,.92,v)
        return (x,y,z)
    # 暗部的织底止于最下排束腰，草叶在下摆散成单穗。
    def mat(x,y):
        u=2*x-1
        v=.021+y*(.772+.031*sin(24*u)+.022*cos(59*u)+.021*sin(89*u))
        return surface(.976*u,v,-.004)
    g.grid('Straw',107,42,mat,lambda u,v:tint('654726',.673+.161*cos(79*u)+.112*sin(232*u-2*v)),(4,3))
    # 每束由一把宽窄各异的折叶和细茎组成，叶尖下坠，向外错开。
    for level,(start,end,groups) in enumerate(((.664,.996,39),(.453,.832,42),(.269,.612,42),(.115,.439,47),(.005,.247,51))):
        for j in range(groups):
            u=(2*j+1)/groups-1
            origin=start+r(-.014,.022)
            long=end+.011*sin(23*u+level)+.018*sin(13*u+level*3)+r(-.035,.021)
            if not level:long+=.039*sin(9*u+1)+.016
            slope=r(-.036,.036)+.021*sin(8*u+level)
            arch=r(.024,.039)+(.01,.035,.046,.054,.063)[level]
            base=tint(mix('705336','92774e',level*.201),r(.732,1.162))
            count=6 if level<3 else 7
            for k in range(count):
                pos=(k+r(.04,.98))/count-.5
                stem=u+pos*1.802/groups
                h0=max(.003,origin+r(-.014,.016))
                h1=long+r(-.031,.023)
                tip=r(-.022,.022)+pos*.041
                rim=r(.002,.025)+.004*level
                leaf=r(.006,.014)
                thickness=r(.00091,.0021)
                tint0=tint(base,r(.812,1.259))
                shade=r(.557,.846)
                roll=r(-1.2,1.2)
                at=[]
                width=[]
                for i in range(10):
                    t=i/9
                    v=h0+(h1-h0)*t
                    h=stem+slope*t+.5*tip*t*t
                    b=rim+arch*t**2.09+.004*sin(roll+pi*t*2.35)
                    # 相邻叶柄同向铺开，离根后靠自身刚度轻微翘起。
                    c=surface(h,v,b,level)
                    d=unit(sub(surface(h+.003,v,b,level),c))
                    a0=roll+t*1.29
                    n=unit(cross(Y,d))
                    d=add(m(d,cos(a0*.31)),m(n,sin(a0*.31)))
                    at.append(c)
                    width.append((m(d,leaf*(1-.17*t-.29*t**7)),m(n,.0022*(1-.66*t))))
                def blade(x,y):
                    i=round(y*9)
                    w,n=width[i]
                    return add(at[i],add(m(w,x-.5),m(n,4*x*(1-x))))
                g.grid('Straw',2,9,blade,lambda x,y:tint(tint0,(shade+.434*y+.197*sin(pi*x))*(1-.155*y**7)),(.024,.87))
                if k%2==0:
                    # 圆茎从折叶脉内伸到断尖，逆光时仍有实体轮廓。
                    stalk=[blade(.5,i/9) for i in range(10)]
                    stem_tip=add(stalk[-1],(r(-.011,.011),r(-.045,-.009),r(-.01,.01)))
                    g.tube('Straw',stalk+[stem_tip],[thickness*(1-.045*i) for i in range(10)]+[.00032],tint(tint0,1.096),4)
                if k in (1,3):
                    stem_tip=add(at[-1],(r(-.018,.018),r(-.078,-.025),r(-.013,.013)))
                    g.strand('Straw',[at[6],at[8],at[-1],stem_tip],r(.00074,.0019),tint(tint0,.824),3,1)
    # 棕绳压领，前襟的两道系带落到同一枚木扣。
    for row in range(2):
        def cord(t):
            v=.016+row*.018+.002*sin(83*t)
            return surface(t,v,.035)
        g.tube('Cord',[cord(2*i/103-1) for i in range(104)],.0054,'674527',7)
        for i in range(46):
            x=i/23-1
            g.arc('Cord',[surface(x,.014+.018*row,.028),surface(x+.012,.016+.018*row,.042),surface(x+.022,.023+.018*row,.032)],.00185,'aa7542',5,2)
    for s in (-1,1):
        for j in range(2):
            g.arc('Cord',[surface(.978*s,.02+j*.017,.036),(s*.081,1.391,.167),(s*.058,1.358-j*.006,.192),(s*.009,1.338-j*.004,.206)],.0048,'8a6036' if j else '623d24',7,5)
    g.ball('Wood',(0,1.334,.207),(.019,.012,.009),'5a321e')
    g.hoop('Cord',(0,1.334,.211),.009,X,.0026,'a9713e',11)

def overskirt(a,slot,base,colors):
    # 与围裳同一参数面，腰内收，前后长片垂落约十八厘米，两个侧衩让开掌缘。
    g=a.part('斜衩短摆 · 卷缝与垂褶',0,slot)
    c,lining,edge=colors
    mat='Wet' if slot==2 else 'Linen'
    r=random.Random(6104).uniform
    for j in range(2):
        def at(x,t,h=0):
            side=abs(2*x-1)
            u=(j*.5-.25)+x*.5+(.009-.018*x)*t**1.52
            v0=.699+.086*ss(.421,1,side)+.012*sin(6*tau*u)+.008*sin(13*tau*u+.4)+.006*cos(26*tau*u)
            v=.966+(v0-.966)*t
            fold=.0051*sin(tau*23*u+2.7*t)+.0037*sin(tau*11*u-.7*t)
            extra=.002+(.013+.004*t+fold)*ss(.16,.53,t)*(1-.43*ss(.423,.853,side))
            return base(u,v,h+extra)
        def tone(x,t):
            k=.919+.089*sin(tau*x*11+.7*t)+.08*sin(tau*x*6-2*t)+.038*cos(71*x+4*t)
            return tint(c,k*(.712+.293*ss(.134,.549,t)))
        g.grid(mat,141,32,at,tone,(1.75,.51),True)
        def folded(x,t):
            return at(x,.933+.067*t,.0017+.0018*sin(pi*t))
        g.grid(mat,152,6,folded,lambda x,t:tint(mix(c,lining,.41),.91+.164*sin(t*pi)),(1.9,.044),True)
        g.tube(mat,[at(k/163,1,.002) for k in range(164)],.0019,lining,5)
        for k in range(94):
            x=k/94
            g.tube(mat,[folded(x,.34),folded(x+.003,.37),folded(x+.007,.35)],.00071,tint(edge,r(.67,1.096)),4)
            if k%3==1:
                p=at(x,1,.002)
                g.strand('Linen',[p,add(p,(.003,-.003,0)),add(p,(r(-.007,.007),r(-.019,-.009),0))],r(.00041,.00088),lining,3,2)
    g.weight(0,lambda x,y,z:skinweight(0,1,(y-.981)/.078))
