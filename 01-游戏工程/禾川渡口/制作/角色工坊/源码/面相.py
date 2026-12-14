"""原有头部拓扑按角色重塑。眼、鼻、嘴角与下颌分别锚定在原画的纹理坐标。"""
from 作坊 import *
from 眉骨 import split_face,sculpt,complexion
# 面图、眉间、眼中、瞳距半径、鼻翼、嘴缝、下颌、发际、外眼角。
GUIDES={
 1:('FaceA',337,268,75,371,422,536,113,126),
 3:('FaceA',949,286,75,395,460,555,114,126),
 4:('FaceA',335,853,81,969,1041,1156,723,139),
 8:('FaceA',967,851,85,962,1039,1155,692,143),
 5:('FaceB',319,214,76,292,343,479,77,144),
 6:('FaceB',949,211,73,308,376,483,77,133),
 7:('FaceB',338,883,70,985,1046,1156,707,128),
16:('FaceB',961,879,73,979,1042,1152,705,132),
15:('FaceA',967,851,85,962,1039,1155,692,143)}
def fit(a,g):
    i=a.idx
    v=np.array(g.verts,float)
    x,y,z=v.T.copy();ax=abs(x);side=np.sign(x)
    def S(a,b,p):
        p=np.clip((p-a)/(b-a),0,1)
        return p*p*(3-2*p)
    def B(cx,cy,w,h):
        return np.exp(-((ax-cx)/w)**2-((y-cy)/h)**2)*S(.074,.117,z)
    jaw=B(.044,1.509,.023,.033);cheek=B(.046,1.564,.024,.025)
    eye=B(.033,1.5995,.019,.009);lip=B(.019,1.525,.015,.013)
    root=B(.002,1.578,.009,.024);ala=B(.012,1.553,.009,.012)
    # 颧弓、咬肌、眼睑、嘴角、鼻根、鼻翼、颌长、颊厚。
    dims={1:(1.025,.003,1.041,.00125,.0017,.0007,.002,-.0002),
      3:(.988,-.0006,1.069,-.0009,-.0034,-.0019,-.002,.0031),
      4:(1.023,.004,.856,-.002,.0024,.002,.003,-.002),
      5:(1.117,.011,.73,.003,-.001,.004,-.002,.012),
      6:(.965,-.001,.904,-.001,.004,.001,.007,-.002),
      7:(.93,.0001,.861,-.002,.003,.0006,.008,-.006),
      8:(1.05,.006,1.02,0,.001,.002,-.001,.002),
      15:(.993,.002,.887,-.001,.002,.001,.005,-.002),
      16:(1.031,.002,.913,.001,-.003,.002,-.003,.001)}
    w,k,openEye,smile,h,d,chin,full=dims[i]
    v[:,0]=x*(1+(w-1)*S(1.425,1.542,y))+side*(k*jaw+d*ala+.0011*cheek+.0018*lip)
    v[:,1]=y+(openEye-1)*(y-1.5995)*eye+smile*lip-chin*B(.018,1.49,.05,.024)+.0014*cheek
    v[:,2]=z+root*h+full*cheek-.0014*B(.031,1.531,.004,.009)*int(i==1)
    if i in (3,16):
        v[:,0]*=1-.113*S(1.541,1.445,y)
        v[:,0]-=side*(.0035*jaw+.0018*B(.049,1.528,.016,.031))
        v[:,1]+=.0039*B(.015,1.493,.035,.019)
        v[:,2]+=.0022*lip+.00153*cheek-.00167*B(.019,1.618,.025,.017)
        v[:,2]-=.0012*B(.031,1.557,.007,.016)
        if i==3:
            v[:,0]-=side*.00077*B(.024,1.527,.015,.017)
            v[:,1]+=.00115*B(.015,1.535,.028,.006)-.0009*B(.014,1.522,.023,.006)
            v[:,2]+=.00171*B(.009,1.524,.028,.012)-.003*B(.019,1.615,.034,.008)
            v[:,1]+=.0019*B(.038,1.617,.024,.004)
    if i in (4,5,6,7,16):v[:,2]-=.0026*B(.038,1.586,.021,.007)
    if a.high:lines=sculpt(a,g,v,x,y,z,B,S)
    # 图集边缘淡回顶点色，侧脸、眼球、唇内、后颈保留独立几何与肤色。
    mat,cx,cy,dx,nose,mouth,chin,brow,outer=GUIDES[i]
    u=np.interp(ax,[0,.0101,.019,.0329,.048,.059,.072,.092],[0,.31,.563,1,1.355,1.66,1.973,2.17])*dx
    yy=np.interp(y,[1.412,1.478,1.498,1.5257,1.552,1.571,1.5995,1.616,1.657,1.698],[chin+66,chin,chin-36,mouth,nose,nose*.571+.429*cy,cy,cy-38,brow,brow-38])
    yy-=B(.024,1.527,.011,.013)*(9 if i==1 else 3)
    xx=cx-side*u+(4 if i==1 else 2)*B(.016,1.534,.049,.043)
    mask=S(.069,.111,z)*S(.075,.052,ax)*S(1.466,1.501,y)*S(1.663,1.638,y)
    mask*=1-S(.023,.015,abs(ax-.033))*S(.011,.0047,abs(y-1.599))
    mask*=1-.784*S(.006,.002,abs(y-1.526))*S(.033,.019,ax)
    mask*=1-.672*B(.011,1.551,.006,.003)
    mask*=1-.52*B(.033,1.616,.031,.0042)
    cols=np.asarray(g.col,dtype='f')
    idx=np.unique(g.tri['Face'])
    uv=np.array(g.uv)
    uv[idx]=np.column_stack((xx/1254,1-yy/1254))[idx]
    cols[idx,3]=np.clip(mask[idx]*228,0,255)
    cols[idx,:3]*=1+.173*S(1.53,1.445,y[idx,None])
    # 逆光下减弱巩膜与反光，露出深色瞳环。
    eyeids=np.unique(g.tri['Eye']);reflect=np.unique(g.tri['Glint'])
    cols[eyeids,:3]*=np.array([.906,.856,.802])
    cols[reflect,:3]*=.823
    dark=(cols[eyeids,0]<126)
    cols[eyeids[dark],:3]*=.71
    if i in (3,16):
        cols[idx,:3]*=np.array([.946,.956,.9])
        cols[idx,:3]*=1+.112*B(.025,1.506,.039,.018)[idx,None]
    if i==3:
        lips=B(.012,1.526,.016,.006)
        cols[idx,:3]*=1+lips[idx,None]*np.array([.086,-.051,-.032])
        browband=B(.033,1.618,.031,.007)
        browids=np.unique(g.tri['Brow'])
        cols[browids,:3]*=1+browband[browids,None]*.246
    if i in (4,5,6,7,16):
        intensity={4:.12,5:.24,6:.14,7:.19,16:.155}[i]
        age=(B(.033,1.589,.022,.009)*.8+B(.043,1.567,.011,.012)*.49+B(.035,1.532,.006,.013))
        cols[idx,:3]*=1-intensity*age[idx,None]
    if i==5:cols[idx,:3]*=1.041
    if i in (4,7,15):cols[idx,:3]*=.917
    if a.high:complexion(a,g,v,cols,x,y,z,S,B,idx,lines)
    g.verts=list(map(tuple,v))
    g.uv=list(map(tuple,uv));g.col=list(map(tuple,cols))
    g.tri[mat]=g.tri.pop('Face')
    a.eye=(0,1.6,.111)
    if i in GUIDES:
        u,v,w0=v.T;f=S(.105,.113,w0)
        q=np.stack([u,v,w0],1)
        xx=abs(u)
        k=S(.013,.022,xx)*S(.052,.043,xx)*S(.013,.004,abs(v-1.599))*f
        g.keys['眨眼']=q+np.column_stack((k*0,k*(1.5985-v)*.999,k*.00018))
        k=S(.042,.022,xx)*S(.002,.022,xx)*S(.029,.002,abs(v-1.526))*f
        g.keys['忍笑']=q+np.column_stack((np.sign(u)*.0031*k,.0038*k+.0022*cheek,-.002*k))
        k=S(1.526,1.52,v)*S(.049,.024,xx)*S(1.469,1.495,v)*f
        g.keys['开口']=q+np.column_stack((k*0,-.0052*k,-.0019*k))
        k=S(.053,.036,xx)*S(.011,.003,abs(v-1.616))*f
        g.keys['挑眉']=q+np.column_stack((k*0,.004*k,k*0))

def hair(a):
    g=a.part('头发 · 发根与散发',5)
    r=a.r;i=a.idx
    gray=i in [5,7,16]
    short=i in [8,15]
    cloth=i in (3,16)
    hat=i in (4,5,6)
    main='453c32' if gray else '1d1918'
    edge='c4bbac' if gray else '524032'
    def cap(t,v,offset=0):
        s=sin(t);f=cos(t)
        side=bump(f,.186,.198)
        y=1.602+.059*max(0,f)**.596-.088*max(0,-f)**.626-.024*side-.0076*bump(t,0,.23)+.0041*sin(t*7)+.0023*cos(t*16)+.0025*sin(t*21)
        vol=1+.081*sin(v*pi)-.923*v**2.68
        w=(.0814+.0031*side+.0081*ss(.1,-.36,f))*vol
        if i==5:w*=1.078
        x=s*w+.002*v+.002*f*sin(pi*v)
        x*=1-.083*bump(f,.26,.49)*sin(v*pi)**2
        z=(.031+.101*f-.0135*ss(.43,1,f))*(1-v**(2.12 if f>0 else 2.95))+.014*f*sin(pi*v)-.008*v
        if i==1:
            # 从眉弓上沿铺向发髻。额角的发根要贴着侧额，不能整齐地截在额头里。
            z+=.0231*ss(.06,.43,f)*(1-ss(.0,.628,v))+.006*ss(.12,.67,f)*sin(pi*v)
            y-=.0064*bump(t,.024,.34)+.0031*sin(t*5.6)
        h=y+(1.721+.002*s+.0017*cos(4*t)-y)*(1-(1-v)**1.41)
        if short:h+=.009*ss(.22,1,v)+.0041*cos(t*5)*sin(pi*v)
        return (x+(offset-.004*ss(.14,0,v))*s,h+offset*.43,z+(offset-.0035*ss(.13,0,v))*f)
    g.grid('Hair',89,26,lambda u,v:cap((u-.5)*tau,v),lambda u,v:mix(main,edge,.14+.061*sin(31*tau*u+2*v)+.041*cos(12*v)),(2,1.9))
    for k in range(876 if a.high else 282):
        t=r(-pi,pi);h=r(.00042,.0065);f=r(-.063,.157);shift=r(-.062,.046)
        u=r(.004,.027)
        path=[]
        for n in range(8):
            v=n/7
            p=cap(t+shift*v+f*sin(pi*v),v,h*(.64+.37*sin(8*v)))
            if n==0:p=add(p,(0,-u*.422,-.003))
            if short:p=add(p,(r(-.006,.006),r(-.012,.005),r(-.005,.005)))
            path.append(p)
        if short:path[-1]=add(path[-1],(r(-.104,.094),r(.004,.042),r(-.076,.081)))
        g.strand('Hair',path,r(.00016,.00106),mix(main,edge,r(.05,.776)**1.82),3,2,.044)
    if short:
        # 发束沿颅顶向后扭转，压住分际间的头皮，前额留下长短不同的碎发。
        g.ball('Hair',(0,1.694,.012),(.077,.044,.084),'211b17',32,20)
        for j in range(73):
            t=tau*j/73+r(-.029,.018)
            p0=cap(t,.14,.005)
            p1=cap(t+.14,.44,.012)
            p2=cap(t+.47,.74,.015)
            p3=add(cap(t+.6,.839,.018),(r(-.034,.031),r(.001,.019),r(-.067,-.015)))
            rib(g,'Hair',[p0,p1,p2,p3],[.004,.011,.008,.0004],[.002,.0064,.004,.0005],mix(main,edge,r(.026,.471)),(cos(t),.032,-sin(t)),7,5)
            for z0 in range(6):
                d=(r(-.009,.009),r(-.005,.009),r(-.009,.009))
                g.strand('Hair',[p0,add(p1,d),add(p2,d),add(p3,m(d,1.74))],r(.00033,.0011),mix(main,edge,r(.06,.73)),4,5)
        for i0 in range(5):
            xpos=(-.067,-.033,-.009,.033,.058)[i0]
            z0=.144-abs(xpos)*.173
            for j in range(38):
                x0=xpos+r(-.006,.006)
                z1=z0+r(-.005,.003)
                y0=r(1.57,1.636)
                g.strand('Hair',[(x0*.53,1.731,.05),(x0,1.701,z1),(x0+.011,1.664,z1+.014),(x0+.016,1.64,z1+.014),(x0+r(.009,.021),y0,z1+.011)],r(.00015,.00103),mix('170f0f','745640',r(.013,.579)),4,4)
    if not hat and not cloth:
        # 从额角向后梳出长短不同的弧形发束，留鬓角与发际的细绒。
        for side in (-1,1):
            for k in range(10):
                local=(k+.4)/10;theta=side*local*1.477
                curl=r(.004,.014);w=r(.07,.183);deviate=r(.075,.268)
                for j in range(30 if a.high else 12):
                    extra=r(-w,w)
                    t=theta+extra;delta=r(-.002,.005)
                    p=cap(t,0,-.012)
                    q=cap(t+.08*side,.116,.008+delta)
                    h=cap(t+.121*side,.31,curl+delta)
                    top=cap(t+(deviate+.065)*side,.56,.009+delta)
                    end=cap(t+(deviate+.24)*side,.787,.007+delta)
                    p=add(p,(0,r(-.012,.003),.002))
                    q=add(q,(0,(.004 if i==1 else .014)-.008*local,0))
                    g.strand('Hair',[p,q,h,top,end],r(.00043,.00123),mix(main,edge,r(.04,.64)**1.7),4,4)
            for k in range(131 if a.high else 61):
                t=r(.0,1.34)*side;drop=r(.007,.028)
                p=cap(t,0,.00067)
                g.strand('Hair',[cap(t+.13*side,.22,.012),cap(t,.08,.01),add(p,(0,-.004,.011)),add(p,(r(-.005,.004),-drop,.012))],r(.000129,.000491),mix(main,edge,r(.074,.494)),3,3)
    if i==1:
        # 左右分缝错开，鬓角的碎发顺着颧骨走。用单独的随机序列，保证换装不改五官。
        strand_r=random.Random(923221).uniform
        for side in (-1,1):
            for q0 in range(5):
                base=q0/4
                t0=side*(.083+.833*base)
                slope=.029 if side<0 else .062
                drop=(.021,.042,.063,.118,.147)[q0]+(.006 if side<0 else -.008)
                ax=.028+base*.049
                for j in range((22 if a.high else 9) if q0>=2 else (9 if a.high else 4)):
                    f=strand_r(-.041,.041);dx=strand_r(-.005,.006);dz=strand_r(-.004,.009)
                    p=cap(t0+f,.183,.0059)
                    q=cap(t0+side*.043+f,.133,.013+dz)
                    r0=(side*(ax*.81+dx),1.66+dx*1.32,.154+dz-base**2*.035)
                    r1=(side*(ax+dx+slope*drop),1.647-.366*drop+dx,.155+dz-base**2*.044)
                    r2=(side*(ax+dx+.012*sin(abs(t0)*3)),1.65-.789*drop+dx,.153+dz-base**2*.056)
                    r3=(side*(ax+dx+.008*sin(abs(t0)*4)+strand_r(-.004,.004)),1.65-drop+strand_r(-.014,.013),.148+dz-base**2*.059)
                    g.strand('Hair',[p,q,r0,r1,r2,r3],strand_r(.00014,.00067),mix(main,edge,strand_r(.02,.568)),4,4,.052)
    if not hat and not short:
        x,y,z=(.002,1.69,-.073) if cloth else (.006,1.752,-.021)
        g.ball('Hair',(x,y,z),(.051,.044,.053),main,27,17)
        for j in range(146):
            b=tau*j/146;sz=r(.8,1.14);pts=[]
            for v in np.linspace(0,1,6):
                h=b+1.926*v;w=.037+.023*sin(pi*v)-.021*v**7
                pts.append((x+cos(h)*w,y+sz*(v-.45)*.088+.009*sin(b)*sin(v*pi),z+1.016*w*sin(h)))
            g.strand('Hair',pts,r(.00061,.0028),mix(main,edge,r(.067,.799)**1.733),4,2)
        if not cloth:g.tube('Wood',[(x-.107,y+.006,z+.021),(x+.113,y+.025,z-.019)],[.0028,.0049],'a67942',9,cap=True)
        for k in range(4):
            g.tube('Cord',[(x+.058*sin(b),y-.034+.0051*k+.009*sin(b+.54*k),z+.054*cos(b))for b in np.linspace(0,tau,37)],.0052,'a69471',7,True)
        if not cloth:
            if i==1:
                fuzz=random.Random(89731).uniform
                for j in range(142 if a.high else 64):
                    t=fuzz(-pi,pi)
                    gap=fuzz(-.003,.014)
                    tail=fuzz(-.029,.019)
                    pts=[(x+.041*sin(t),1.722,z+.042*cos(t)),(x+(.059+gap)*sin(t+.436),1.754+.009*cos(t),z+(.054+gap)*cos(t+.436)),(x+(.03+gap)*sin(t+1.632),1.788+gap*.724+.0061*sin(t*3.7)+.0031*cos(t*5),z+(.028+gap)*cos(t+1.632)),(x+.01*sin(t+2),1.794+gap*.761+fuzz(-.004,.005),z+.02*cos(t+2)),(x+tail,1.78+tail,z+.017)]
                    g.strand('Hair',pts,fuzz(.00016,.000823),mix(main,edge,fuzz(.074,.639)),3,4)
            for k in range(2):
                stripe(g,[(-.002,1.739,-.062),(-.031,1.73,-.103),(-.048-.02*k,1.663,-.102),(-.074-.013*k,1.603,-.116),(-.088+.019*k,1.557-.046*k,-.092)],.022,'a18b66',normal=m(Z,-1),trim='c4ae83')
    for s in (-1,1):
        for j in range(37 if a.high else 15):
            d=r(.002,.018);l=r(.027,.097)
            g.strand('Hair',[(s*.058,1.683,.084),(s*.073,1.652,.095+d),(s*.078,1.599,.081+d),(s*.075,1.565,.091+d),(s*(.069+d*.79),1.597-l,.063+d)],r(.00021,.0009),mix(main,edge,r(.06,.42)),3)
    if not hat:
        for k in range(96 if a.high else 41):
            t=r(-1.283,1.26);v=r(.007,.76);h=r(.005,.02)
            g.strand('Hair',[cap(t,v,.0009),cap(t+.065,v+.046,h),cap(t+.115,v+.113,h),cap(t+.246,v+.212,.0001)],r(.000081,.000381),mix(main,edge,r(.24,.79)),3,2)
        if not cloth:
            for s in (-1,1):
                for j in range(97 if a.high else 46):
                    t=r(.036,.07);d=r(-.009,.005);l=r(.045,.11)*ss(.025,.064,t)+r(.003,.033)
                    k=.017 if s<0 else .009
                    g.strand('Hair',[(t*.33*s,1.676,.105),((t*.51+k)*s,1.694+d,.135+d),((t*.75+k)*s,1.658+d,.153+d-.021*ss(.036,.057,t)),((t+.019)*s,1.654-l*.41,.155-.035*ss(.032,.062,t)+d),((t+.012)*s,1.664-l,.147+d-.042*ss(.036,.068,t))],r(.00011,.00049),mix(main,edge,r(.07,.53)),3,3)
def beard(a):
    i=a.idx;r=a.r
    g=a.part('鬓须与唇髭',5)
    c,d=('564638','d5c7ad') if i in (5,7) else ('231b17','826851')
    ln={4:.045,5:.184,6:.105,7:.059}[i]
    for j in range(466 if a.high else 120):
        s=r(-1,1);x=s*.038;y=1.508-.015*abs(s);z=.13-.023*s*s
        l=r(.49,1.21)*ln*(1-.57*s*s)
        push=(.124 if i==5 else .081 if i==6 else .036)*(1-.48*s*s)
        g.strand('Hair',[(x,y,z-.005),(x*1.02,y-.018,z+.014),(x*.97,y-l*.55,z+.018+push*.353),(x*.72+r(-.008,.008),y-l,z+.013+push+r(-.014,.021))],r(.00022,.00171),mix(c,d,r(.16 if i==5 else 0,1)**(.91 if i==5 else 1.43)),3,3)
    for s in (-1,1):
        for j in range(154 if a.high else 44):
            x=r(.001,.023);l=r(.017,.036);z=.146-.43*x
            g.strand('Hair',[(s*x,1.542,z-.005),(s*(x+.007),1.537,z+.005),(s*(x+.017),1.531,z+.006),(s*(x+l),1.529-x*.737,z-.004+r(-.009,.003))],r(.00028,.00106),mix(c,d,r(.02,1)**1.73),3,2)
def human(a,hairstyle=True):
    g=a.part('脸 · 眉眼与唇线',5)
    阿衡.rnd.seed(227618)
    阿衡.head(g,False)
    if a.high:split_face(g)
    fit(a,g)
    if a.high and hairstyle:
        from 束发 import growth
        growth(a)
    else:
        if hairstyle:hair(a)
        if a.idx in (4,5,6,7):beard(a)

def qin_cap(a,slot):
    from 束发 import cap
    return cap(a,slot)
