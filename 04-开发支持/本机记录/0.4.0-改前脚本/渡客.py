"""渡头来客。人体与动作取自本项目旧版，其余按立绘的比例、朝向用曲面、绳结与织带搭建。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from 坊 import *
import 阿衡,行装,行客
from 底稿 import Rig,OUT
r=Rig('player')
rng=random.Random(17391)
R=rng.uniform
for i in (0,1,2,3,4,6,8,10,12,14,16,18):
 (OUT/('Base%d.png'%i)).write_bytes(r.tex(i))
def data(out):
 def vec(p):return [-p[0],p[1],p[2]]
 def quat(q):return [q[0],-q[1],-q[2],q[3]]
 u32(out,len(r.nodes))
 for i,n in enumerate(r.nodes):
    word(out,n['name']);out.write(struct.pack('<i7f',r.parents[i],*vec(n.get('translation',O)),*quat(n.get('rotation',(0,0,0,1)))))
 clips=[a for a in r.j['animations'] if a['name'] in ['Idle','Walk','Run','Wave']]
 u32(out,len(clips))
 for anim in clips:
    t=r.read(anim['samplers'][0]['input']);N=len(t);word(out,anim['name']);u32(out,N);out.write(struct.pack('<f',t[-1][0]))
    frames=np.zeros((N,len(r.nodes)*4+3),dtype='<f4')
    for ch in anim['channels']:
        q=ch['target'];a=anim['samplers'][ch['sampler']];vals=r.read(a['output']);assert len(vals)==N
        b=r.bones.index(q['node'])
        if q['path']=='rotation':frames[:,3+b*4:7+b*4]=[quat(v)for v in vals]
        elif q['path']=='translation':assert b==0;frames[:,:3]=[vec(v) for v in vals]
    assert (np.linalg.norm(frames[:,3:].reshape(-1,4),axis=1)>.94).all()
    out.write(frames.tobytes())
def body(g,role):
    mule=role==0;visitor=role>=2
    colors=[('5e5147','334355','a69476','513825','a54b2d'),('4c443c','a69172','9e8868','5d4f46','655741'),('413e36','737979','7a715e','483523','645441'),('514642','715344','867c68','513726','696152'),('574f42','635e4b','b09c7e','4a3128','866653')]
    colors.extend([('524638','71604b','8c8168','4e3b23','948347'),('393b34','3e5459','8d7253','54341f','684d42'),('544633','845b38','8a774e','5c3626','4d4439')])
    pants,coat,wrap,sash,strap=colors[role];skin='957b61' if mule else ('c39c82' if role==1 else 'b2947a')
    mats=[('Base0',skin),('Base1','ffffff'),('Base2','796551'),('Base3','dad3be'),('Cloth',pants),('Cloth',coat),('Cloth',coat),('Cloth',wrap),('Cloth',sash),('Cloth',sash),('Cloth',strap),('Base14','c8b495'),('Base16','ffffff'),('Base16','dec4a2'),('Base18','4c4746')]
    xyz,norm,uv,j,b=r.geom
    for i,p in enumerate(r.p):
        if (i in [1,2,3] and role<2) or i in [10,11,14] or (visitor and i==3):continue
        if role<2 and i in (5,7,8,9):continue
        mat,col=mats[i];vs={};ids=[k[0] for k in r.read(p['indices'])]
        for k in range(0,len(ids),3):
            f=ids[k:k+3]
            if i==0 and role<2 and max(xyz[v][1] for v in f)>.386:continue
            if i==0 and all(1.105<xyz[v][1]<1.388 and abs(xyz[v][0])<.305 for v in f):continue
            for v in (f[0],f[2],f[1]):
                if v not in vs:
                    x,y,z=xyz[v];a,d,e=norm[v];u,w=uv[v]
                    if mat=='Cloth':
                        shade=clamp(.90+.11*d+.025*sin(x*91+z*121+y*55)+.033*sin(y*143-14*x)+.04*sin(x*34+y*21),.68,1.13)
                        if i==5:shade*=clamp(.75+(y-1.09)*1.1,.71,1)
                        if i==6:
                            shade*=clamp(1-.5*abs(y-.87),.75,1)
                            if y<.79:y+=((.024*sin(51*x+71*z)+.015*sin(131*x-z*90)) if mule else .02*sin(55*x-24*z))*(.79-y)*6
                        if i==4:shade*=clamp(1.3*y+.52,.58,1)
                        c=tint(col,shade);tex=(u*3,3-3*w)
                    else:c=col;tex=(u,1-w)
                    # 放松指节、压实掌心，缠带以下收拢手指。
                    if i==0 and abs(x)>.411 and y<1.087:
                        s=1 if x<0 else -1
                        vec=(abs(x)-.486,y-1.049,z-.193)
                        along=unit((.2835,-.6073,.7422));across=unit((-.6321,.4637,.6208));curl=unit((-.721,-.645,-.2524))
                        t=dot(vec,along);width=dot(vec,across);depth=dot(vec,curl)
                        bend=clamp((t-.072)/.104)
                        arc=bend*(2.42 if mule else 1.36)
                        rad=.104/(2.42 if mule else 1.36)
                        f=t-rad*(arc-sin(arc));q=depth+rad*(1-cos(arc))
                        width*=1-(.516 if mule else .372)*clamp((t-.021)/.116)
                        out=add(m(along,f),add(m(curl,q),m(across,width)))
                        x=-s*(.486+out[0]);y=1.049+out[1];z=.193+out[2]
                    if i==0 and y>1.446 and z>.033 and not mule:
                        f=clamp(1-abs((y-1.525)/.068));x*=1+.145*f
                        y+=.002*clamp(1-abs((y-1.531)/.014))*clamp((abs(x)-.008)/.019)
                        brow=exp(-((y-1.608)/.018)**2-((abs(x)-.036)/.03)**2)
                        beard=exp(-((y-1.499)/.027)**2-((abs(x)-.01)/.062)**2)
                        c=tint(c,1-.215*brow-.19*beard-.081*exp(-((y-1.58)/.019)**2))
                    if i==0 and y>1.511 and y<1.544 and z>.128 and abs(x)<.03:
                        c=mix(c,'988e80',.48)
                    if i==4 and y<.787:
                        s=1 if x>0 else -1
                        rad=clamp((y-.302)/.18)*clamp((.789-y)/.244)
                        center=s*(.186-.109*(y-.122))
                        wt=rad*(.32+.086*sin(y*58+x*22)+.038*sin(y*153-z*28))
                        x+=wt*(x-center);z+=(z-.026)*wt
                        c=tint(c,.872+.107*sin(y*58+x*22))
                    if i==0 and abs(x)<.362 and 1.224<y<1.388:z=.02+(z-.02)*.899
                    if i in (5,6) and j[v][0] in (3,2,1,0):
                        flat=clamp((1.436-y)/.185)*clamp((1.119-y)/.22) if i==6 else clamp((1.446-y)/.136)
                        k=1+flat*(.129+.017*sin(x*116+y*60)+.019*sin(z*162-y*72))
                        x*=k;z*=k
                    vs[v]=g.point((-x,y,z),tex,c,(-a,d,e),(j[v],b[v]))
                g.tri[mat].append(vs[v])
def stripe(g,mat,path,width,c,normal=Z,trim=''):
    p=crv(path,3);a=[]
    for i,q in enumerate(p):
        v=unit(sub(p[min(i+1,len(p)-1)],p[max(0,i-1)]))
        side=unit(cross(normal,v))
        a.append(add(q,m(side,width/2)))
    b=[sub(m(q,2),v) for q,v in zip(p,a)]
    g.grid(mat,4,len(p)-1,lambda u,v:add(lerp(a[round(v*(len(p)-1))],b[round(v*(len(p)-1))],u),m(normal,.002*sin(u*pi))),lambda u,v:tint(c,.78+.22*sin(u*pi)),(.4,3))
    if trim:
        for edge in (a,b):g.tube('Cord',edge,.0018,trim,4)
def donkey(g):
    g.bone=4
    g.loft('Fur',[(0,1.365,.007,.075,.052),(0,1.453,.012,.088,.091),(0,1.55,.039,.082,.079),(0,1.63,.068,.078,.084)],lambda u,v:mix('3e322d','94765b',.2+.53*v-.16*sin(tau*u)),24)
    g.bone=5
    # 从枕骨一直细分到鼻唇的连续网格。
    prof=crv([(-.069,1.59,.014,.015),(-.047,1.597,.076,.084),(.012,1.603,.110,.124),(.067,1.599,.116,.127),(.128,1.596,.097,.114),(.181,1.579,.08,.092),(.242,1.547,.079,.079),(.288,1.537,.089,.071),(.323,1.538,.067,.055),(.34,1.543,.022,.028),(.343,1.543,.001,.001)],4)
    def p(u,v):
        z,y,sx,sy=prof[round(v*(len(prof)-1))]
        a=u*tau;return (sx*cos(a)*(1-.12*sin(a)),y+sy*sin(a),z)
    def fur(u,v):
        a=tau*u;k=sin(a);c=mix('4f392b','896a51',clamp(.2+.29*k+v*.28+.13*sin(4*a)))
        c=mix(c,'bea58a',clamp((v-.572)*4.21-.18*k+.082*cos(6*a))*.778)
        c=mix(c,'3b302c',clamp((-k-.55)*2.1)*.65)
        return tint(c,1+R(-.054,.052))
    g.grid('Fur',48,len(prof)-1,p,fur,(2,1.4))
    # 鬓毛在脸颊处沿着骨相向后折，口鼻极短，颌下稍长。
    for i in range(2800):
        u=R(0,1);v=R(.073,.825)
        q=p(u,v)
        if abs(q[1]-1.628)<.025 and abs(q[2]-.144)<.03:continue
        angle=tau*u;normal=unit((cos(angle),sin(angle),.34*(v-.329)))
        t=R(.0055,.0198)*(1.466-v)
        d=m(unit(add(m(normal,.41),(.0,-.45,-1))),t)
        c=tint(fur(u,v),R(.69,1.15))
        g.face('Fur',[add(q,m(normal,-.0013)),add(add(q,m(normal,.000642)),m((-sin(angle),cos(angle),0),.00126)),add(add(q,d),m(normal,.001))],c,norm=normal)
    for s in (-1,1):
        n=unit((s*.86,.14,.5));lr=unit(cross(Y,n));up=cross(n,lr)
        eye=(s*.094,1.628,.144)
        g.ball('Fur',add(eye,m(n,-.014)),(.037,.022,.018),'66452f',16,10,(lr,up,n))
        g.ball('Gloss',eye,(.024,.0138,.0093),'2b1c15',18,12,(lr,up,n))
        g.ball('Gloss',add(eye,m(n,.010)),(.012,.009,.003),'100e0a',14,10,(lr,up,n))
        g.ball('Glint',add(eye,add(m(n,.014),(.002,.005,.003))),(.0025,.0025,.0025),'f9f2df',8,5)
        for k in (-1,1):
            arc=[add(eye,add(m(lr,.027*cos(t*pi/12)),add(m(up,k*.0118*sin(t*pi/12)+.001+.001793*cos(t*pi/12)),m(n,.006)))) for t in range(13)]
            g.tube('Fur',arc,.0037 if k==1 else .0024,'39261e' if k==1 else '654637',7)
        g.tube('Fur',crv([(s*.106,1.656,.086),(s*.099,1.657,.137),(s*.086,1.649,.165)],4),[.002,.007,.011,.013,.014,.011,.007,.004,.002],'88664b',9)
        n=unit((s*.65,.18,.76));lr=unit(cross(Y,n));up=cross(n,lr)
        nost=(s*.057,1.552,.319)
        g.ball('Fur',nost,(.026,.016,.009),'6e5747',16,9,(lr,up,n))
        g.ball('Gloss',add(nost,m(n,.006)),(.018,.0083,.006),'241c18',16,9,(lr,up,n))
        g.tube('Fur',crv([(s*.079,1.518,.246),(s*.084,1.512,.282),(s*.068,1.51,.316),(s*.034,1.511,.336),(0,1.51,.337)],5),.00209,'493025',6)
        for i in range(20):
            z=R(.247,.314);a=R(-.23,.27)
            g.tube('Fur',[(s*(.082-.23*max(0,z-.279)),1.517+a*.054,z),(s*R(.089,.109),1.514+a*.077,z+.02)],[.00071,.00008],'c3ab84',3)
        # 缺一角的右耳。耳根较厚、内凹，耳口薄，外耳有短绒。
        def ear(u,v):
            a=u*tau;d=max(.001,sin((.07+v*.93)*pi))**.62
            w=.05*d*(.73+.37*v)
            notch=0
            if s==1:notch=.043*exp(-((v-.78)/.067)**2)*max(0,cos(a))+.017*exp(-((v-.88)/.026)**2)*max(0,cos(a))
            front=sin(a)
            return (s*(.057+v*(.122 if s==1 else .084)+(w-notch)*cos(a)),1.667+v*(.211 if s==1 else .296),.04-(.086 if s==1 else .124)*v+d*(.029*front-.035*max(0,front)**3)+.006*cos(a))
        def ec(u,v):
            t=sin(tau*u)
            c=mix('302623','775645',clamp(.83-v-.5*t))
            if t>0:c=mix('c1a374','573e33',clamp(t*.844+.336*v))
            return mix(c,'241b1a',clamp((v-.86)/.14)*.86)
        g.grid('Fur',28,24,ear,ec)
        for edge in (.035,.477):
            g.tube('Fur',[ear(edge,i/31) for i in range(31)], [.001+.004*sin(pi*(i+1)/32)**.5 for i in range(31)],'8a6b4e',5)
        for i in range(246):
            t=R(.17,.96);u=R(.04,.45);q=ear(u,t)
            g.tube('Fur',[q,add(q,(s*R(0,.006),R(.008,.027),.004))],[.0015,.00005],mix('291d18','c5a786',R(0,1)),3)
    # 脑后乱鬃和额上的短发束
    g.bone=5
    g.loft('Mane',[(0,1.457,-.067,.032,.018),(0,1.531,-.093,.068,.046),(0,1.612,-.091,.094,.057),(0,1.687,-.061,.093,.074),(0,1.723,-.045,.079,.046),(0,1.741,-.029,.017,.016)],'322b25',22)
    for i in range(442):
        t=R(0,1);a=R(-1,1);y=1.44+t*.286
        z=-.059+.066*max(0,t-.7)/.3
        root=(a*.059,y,z+.016*abs(a))
        q=add(root,(a*R(.012,.048),R(.008,.048),R(-.072,-.035)))
        tip=add(q,(R(-.024,.024),R(-.066,.018)+.044*(t-.62),R(-.054,-.01)))
        g.bone=5 if t>.36 else 4
        k=R(.00143,.0047)
        g.tube('Mane',crv([root,q,tip],3),[k,k*1.04,k*.91,k*.78,k*.64,k*.39,.00037],mix('1a1714','564637',R(.02,.86)),5)
    for i in range(137):
        a=R(-1,1);v=R(-.022,.022);w=R(.00136,.0037)
        g.tube('Mane',crv([(a*.064,1.693,.021),(a*.079,1.737+v,.069),(a*.095,1.735+v,.115),(a*.091-.018,1.695+R(-.035,.032),R(.132,.172))],3),[w*f for f in [1,1.1,1.08,1,.93,.88,.64,.47,.28,.027]],mix('1d1613','554539',R(0,1)),4)

def porter(g):
    donkey(g);g.bone=3
    for s in (-1,1):
        c='883d2d' if s==1 else '6b4c35'
        行装.strip(g,[(s*.177,1.05,-.127),(s*.201,1.32,-.096),(s*.173,1.422,-.048),(s*.165,1.446,.057),(s*.125,1.36,.138),(s*.1,1.28,.164),(s*.044,1.221,.183),(-s*.158,1.047,.117)],.054,c)
    stripe(g,'Cloth',[(.154,1.429,.06),(.159,1.448,-.034),(.119,1.363,-.095),(-.084,1.247,-.109),(-.164,1.071,-.084)],.059,'984535',Z,'b07d55')
    # 竹篾背篓，纵肋外穿横编，旧布夹在篓口。
    def b(a,t,k=0):
        return ((.13+.061*t+k)*cos(a)+.008,.915+.507*t+.016*cos(a),-.244-.029*t+(.107+.052*t+k)*sin(a))
    g.grid('Cord',32,6,lambda u,v:b(tau*u,v,-.005),'5d442e',(3,2))
    for i in range(24):
        a=i*tau/24
        g.tube('Cord',[b(a,t/10,.002) for t in range(11)],.007,mix('8d6138','bd9962',R(0,1)),5)
    for j in range(28):
        t=(j+.5)/28;k=R(.81,1.1)
        g.grid('Cord',60,1,lambda u,v:b(u*tau,t+(v-.5)*.027,.008*sin(u*tau*12+j*pi)+.005),lambda u,v:tint('b69058',k*(.73+.27*v)),(5,.1))
    for k in (0,.029,.23,.82,.97,1):
        g.tube('Cord',[b(t*tau/44,k,.009)for t in range(45)],.013 if k in (0,1)else .007,'8c613c',7,True)
    g.ball('Cloth',(0,1.374,-.274),(.174,.088,.126),'625443')
    for i in range(3):
        g.tube('Cord',crv([(-.06+i*.015,1.432,-.218),(-.09,1.461,-.408),(-.133,1.392,-.427),(-.17,1.155-i*.023,-.383),(-.115,1.212-i*.027,-.423),(-.084+i*.015,1.431,-.427),(-.072,1.45,-.358)],4),.0078,'8c3925',6)
    g.tube('Cord',crv([(.17,1.4,-.274),(.139,1.335,-.40),(-.06,1.213,-.43),(-.169,1.13,-.25)]),.009,'755030',7)
    g.bone=3
    for s,leg in [(-1,12),(1,21)]:
        g.bone=leg
        def wrap(u,v):
            t=v*.33;rad=.056+.023*sin(pi*v)+.018*v
            return (s*(.187-t*.115)+rad*cos(tau*u),.113+t+.012*cos(tau*u+v*37),.009+t*.043-rad*sin(tau*u))
        g.grid('Cloth',18,22,wrap,lambda u,v:tint('978773',.78+.18*sin(42*v)),(1.5,1.4))
        for l in range(7):g.tube('Cord',[wrap(j/18,(l+.55)/7)for j in range(19)],.0034,'594334',4,True)
    g.bone=0
    # 背篓下压住的旧布和腰带两端
    for s in (-1,1):
        stripe(g,'Cloth',[(s*.02,1.067,-.136),(s*.158,1.063,-.094),(s*.184,.991,.011),(s*.223,.84,.071),(s*.173,.686,.113)],.057,'684330')
    for i in range(3):
        g.tube('Cord',[(.181*cos(a*.1*pi),1.036+i*.012-.036*sin(a*.1*pi),.028+.146*sin(a*.1*pi)) for a in range(21)],.009,'683527',6,True)
    g.tube('Cord',[(.18,1.059,0),(.213,1.004,.046),(.22,.927,.069)],.009,'88442a',7)
    g.tube('Gloss',loop((.218,.94,.056),.021,X,13),.004,'c59954',6,True)
def bun(g):
    阿衡.head(g)
    if g.skin:
        g.bone=0
        for i in range(4):
            g.tube('Cord',[(.172*cos(a*pi/12),1.043+.014*i+.019*sin(a*pi/12),.028+.134*sin(a*pi/12)) for a in range(25)],.0083,'665140',6,True)
        stripe(g,'Cloth',[(-.101,1.113,.143),(-.112,1.029,.149),(-.141,.977,.163),(-.162,.813,.128),(-.227,.697,.09)],.049,'634b3b',Z,'957a50')
        g.ball('Cloth',(-.118,1.059,.142),(.039,.038,.029),'725435',14,9)
bodies=[]
for role,name in enumerate(['缺耳','阿衡','撑篙客','脚夫','盐号账房','老纤夫','青巾客','竹笠客']):
    g=Geo(name,True);body(g,role)
    if role<2:行装.tunic(g,role==0)
    if role==0:porter(g)
    elif role==1:bun(g)
    else:行客.render(g,role)
    bodies.append(g)
save('Travelers',bodies,data)
