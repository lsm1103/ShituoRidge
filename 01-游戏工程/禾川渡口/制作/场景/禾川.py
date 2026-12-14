"""禾川地界，以人身、步幅和船的吃水为标尺。坐标单位为米。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from 坊 import *
import 埠头, 水碓, 雨山
rng=random.Random(8167)
R=rng.uniform;choose=rng.choice
allparts=[];lights=[]
# 船侧会随浪摆动。外排桩、绳与环共享同一根轴，船位和两人的交接位置保持不变。
MOOR_X=4.46
def group(name):
    g=Geo(name);allparts.append(g);return g
def spot(q,s=1):lights.append((*q,s))
def plank(g,p,s,col='ceb7a3',a=0,uv=1.62):g.box('Beam',p,s,col,a,uv)
def height(z):
    return .89+.31*clamp((z-32)/4)
def bank(z):
    return 1.48+.24*sin((z-14)*.19)-.93*clamp((11-z)/10)
def rock(g,p,s,c,n=7,rows=5,mat='Cliff',uv=1):
    seed=R(1,100)
    def f(u,v):
        a=tau*u;t=pi*(v-.5);q=max(.001,cos(t))**.65
        k=1+.128*sin(3*a+seed+2*v)+.108*cos(5*a+7*v)+.065*sin(9*a+seed-4*v)
        if mat=='Hill':k+=.058*sin(a*13+v*9+seed)*sin(a*3+v*31)+.03*sin(41*a+v*13+seed)
        return add(p,(s[0]*(k*cos(a)*q+.21*v),s[1]*(sin(t)+.092*sin(a*3+seed)*q+.1*cos(t*4+seed)),s[2]*(-k*sin(a)*q-.12*v)))
    g.grid(mat,n,rows,f,lambda u,v:tint(c,.61+.47*v+.064*sin(19*u+seed)),(3*uv,1*uv))
def rope(g,p,r,k=4,t='b39164',width=.052,angle=0):
    for j in range(k):
        q=[add(p,(cos(a*.1*pi)*r,j*width*.71+width*.35*cos(a*.1*pi+angle+j*.95),sin(a*.1*pi)*r))for a in range(21)]
        g.tube('Cord',q,width*.5,t,6,True)
def lantern(g,p,s=1,clr='ffb550',wire=.39,local=False,lodge=False):
    def v(x,y,z):return add(p,(x*s,y*s,z*s))
    g.tube('Cord',[v(0,wire+.364,0),v(0,.29,0)],.013*s,'48332a',5)
    row=[(-.306,.098),(-.275,.14),(-.22,.177),(-.11,.195),(0,.202),(.11,.197),(.22,.178),(.275,.14),(.306,.098)]
    near=local or (-8<p[0]<9 and -9<p[2]<36)
    g.loft('Flame',[(*v(0,y,0),r*s,r*s) for y,r in row],lambda u,f:mix('b54822',clr,max(0,sin(pi*f))**.52),24 if near else 12)
    if near:
        for i in (-1,1):
            g.tube('Gilt',loop(v(0,i*.305,0),.144*s,Y,18),.009*s,'cca061',5,True)
            g.tube('Beam',loop(v(0,i*.266,0),.149*s,Y,19),.007*s,'955838',4,True)
        for i in range(5):
            a=i*tau/5
            g.tube('Flag',[v(0,-.417,0),v(.023+.024*cos(a),-.523,.024*sin(a)),v(.043+.037*cos(a),-.623-.031*sin(a),.035*sin(a))],[.006*s,.009*s,.004*s],'c24c27',4)
        g.tube('Gilt',[v(.012,-.412,0),v(.016,-.45,0)],.029*s,'bd9150',8)
        g.tube('Gold',loop(v(0,.357,0),.044*s,X,10),.009*s,'b18b49',4,True)
    for k in (-1,1):
        g.tube('Beam',[v(0,k*.27,0),v(0,k*.352,0)],.133*s,'866440',10,cap=True)
        g.tube('Gold',[v(0,k*.291,0),v(0,k*.311,0)],.143*s,'d4924b',10)
    for k in range(0,12,2):
        a=k*tau/12;g.tube('Beam',[v(r*cos(a),y,r*sin(a)) for y,r in row],.007*s,'845337',4)
    for y,r in (row[2],row[-3]):g.tube('Beam',loop(v(0,y,0),s*r,Y,12),.008*s,'986138',4,True)
    g.tube('Flag',[v(0,-.33,0),v(.018,-.471,0),v(.042,-.58,0)],[.012*s,.024*s,.036*s],'a43117',6)
    if not local:spot(p,s*(.66 if lodge else 1))
def lamp(g,x,y,z,side=-1,s=1,local=False):
    def v(u,h,d=0):return (x+u*side*s,y+h*s,z+d*s)
    g.tube('Beam',[v(0,-.13),v(0,2.95)],[.064*s,.054*s],'9d7e63',9,cap=True)
    g.beam('Beam',v(-.15,2.73),v(.91,2.86),.078*s,c='b59577')
    g.tube('Iron',[v(0,.012),v(0,.173)],[.112*s,.087*s],'645343',9)
    g.tube('Gilt',[v(0,2.888),v(0,2.968)],.064*s,'9a7041',9,cap=True)
    for u in (.623,.674,.745,.786):
        g.tube('Cord',loop(v(u,2.748+.122*u),.056*s,X,9),.009*s,'8c5531',4,True)
    for t in (1,-1):
        g.beam('Gilt',v(.182,2.507,t*.042),v(.182,2.768,t*.042),.021*s,c='a47941')
        g.tube('Beam',crv([v(0,2.249,t*.043),v(.167,2.557,t*.043),v(.335,2.696,t*.043),v(.541,2.797,t*.043)],4),.016*s,'ad8054',5)
    g.beam('Beam',v(0,2.32),v(.44,2.79),.047*s,c='9b7857')
    for k in (.13,2.63):rope(g,v(0,k),.068*s,3,'926439',.017*s)
    lantern(g,v(.693,2.213),s,wire=.275,local=local)
def sign(g,p,t,w,h,n=Z,c='efcb8c',base='71442b',trim=True,axis=None):
    u=unit(cross(n,Y)) if axis is None else axis;v=unit(cross(u,n))
    def at(a,b,d):return add(p,add(m(u,a),add(m(v,b),m(n,d))))
    g.box('Beam',p,(w,h,.064),base,axes=(u,v,n))
    if trim:
        for s in (-1,1):
            g.beam('Gold',at(s*(w*.5-.049),-h*.5+.037,.036),at(s*(w*.5-.049),h*.5-.037,.036),.018,c='bc894b')
            g.beam('Gold',at(-w*.5+.04,s*(h*.5-.05),.036),at(w*.5-.04,s*(h*.5-.05),.036),.018,c='bc894b')
    # 牌匾只用一张完整面，文字随木底一同缩小，避免远端两个面交错。
    g.face('Board'+t,[at(-w*.5,-h*.5,.034),at(w*.5,-h*.5,.034),at(w*.5,h*.5,.034),at(-w*.5,h*.5,.034)],base)
    if trim and w>1.1:
        for i in (-1,1):
            for j in (-1,1):
                g.tube('Gold',[at(i*(w*.5-.078),j*(h*.5-.078),.036),at(i*(w*.5-.078),j*(h*.5-.078),.049)],.022,'dbac63',8,cap=True)
def flag(g,p,w,h,c='a13727',n=(0,0,-1),word=''):
    u=unit(cross(n,Y));a=R(-5,5)
    def v(t,k,d=0):
        return add(p,add(add(m(u,(t-.5)*w+.175*sin(k*4)*k),m(Y,(k-1)*h+.058*sin(t*13+a)*max(0,1-8*k))),m(n,.05*sin(t*10+4*k+a)+.08*sin(k*6+t*2)+d)))
    g.grid(('Silk'+word) if word else 'Flag',22,27,v,lambda t,k:tint(c,.78+.18*k+.107*sin(t*15+3*k)),(1,1))
    if not word:
        for s in (.05,.95):g.tube('Cord',[v(s,k/12,.006)for k in range(13)],.008,'c39352',4)
    for i in range(18):
        s=R(.05,.95);q=v(s,0);g.tube('Flag',[q,add(q,(R(-.03,.03),R(-.17,-.028),.023))],[.012,.002],c,3)
def barrel(g,p,r=.28,h=.72,kind=0):
    t=choose(['bf946e','aa8865','b59470','967454']);x,y,z=p
    g.loft('Deck',[(x,y+h*k,z,r*f,r*f)for k,f in [(0,.86),(.2,.96),(.54,1),(.82,.967),(1,.88),(1,.78),(.81,.7)]],t,14,uvsize=(1.7,1))
    for k in [.14,.82]:
        g.tube('Beam',loop((x,y+h*k,z),.958*r,Y,14),.028,'624f3b',5,True)
    if kind==1:g.ball('Salt',(x,y+h*.956,z),(r*.84,h*.245,r*.84),'dccdb7',12,6)
    else:g.tube('Deck',[(x,y+.943*h,z),(x,y+.95*h,z)],r*.825,'9c8068',14,cap=True)
def sack(g,p,r=.245):
    x,y,z=p
    c=choose(['bca588','baa280','a89876','a99980'])
    g.loft('Sack',[(x+dx*r,y+h*r,z,r*w,.85*r*w)for dx,h,w in [(0,0,.75),(-.12,.18,1.146),(-.176,.416,1.153),(-.162,.719,1.096),(-.06,1.13,1.14),(-.045,1.38,1.064),(.036,1.7,.93),(.26,2.13,.215),(.291,2.245,.344),(.27,2.344,.237),(.21,2.347,.073)]],lambda u,v:tint(c,.75+.25*v+.064*sin(u*53+3*v)),12,lambda v,u,t:add(v,(.018*sin(7*u*tau+t)*t+.009*cos(8*u*tau-t*3),.015*sin(5*u*tau+t)+.018*cos(7*u*tau+t*9),.021*cos(t*4+u*32)*t)),uvsize=(2,1))
    rope(g,(x+.27*r,y+2.12*r,z),.24*r,2,'634634',.017)
def crate(g,p,size=(.79,.61,.66),c='aa815c',seal=False):
    x,y,z=p;w,h,d=size
    g.box('Deck',(x,y+h*.5,z),size,c)
    for s in (-1,1):
        for k in (-1,1):
            plank(g,(x+s*(.5*w-.043),y+.5*h,z+k*.5*d),(.082,h,.052))
            plank(g,(x+s*.5*w,y+.5*h,z+k*(.5*d-.043)),(.052,h,.082))
            plank(g,(x,y+h*(.5+.437*s),z+k*.5*d),(w,.067,.065))
            plank(g,(x+s*.5*w,y+h*(.5+.43*k),z),(.067,.057,d))
    if seal:sign(g,(x,y+.52*h,z-.5*d-.025),'Salt',.285,.32,(0,0,-1),'c06746','dad09c',False)
def market(g,x,y,z,style):
    plank(g,(x,y+.81,z),(1.09,.13,2.94))
    for s in (-1,1):
        for t in (-1,1):
            plank(g,(x+.417*s,y+.4,z+t*1.29),(.12,.82,.11))
    plank(g,(x+.5,y+.572,z),(.055,.425,2.91),'826045')
    if style:
        for s in (-1,1):
            g.tube('Beam',[(x+.469,y,z+s*1.5),(x+.469,y+2.82,z+s*1.5)],.047,'977557',7)
        g.grid('Cloth',12,15,lambda u,v:(x-.92+1.79*u,y+3.2-.53*u-.21*sin(v*pi)+.02*sin(27*v)+.018*sin(u*11+v*24),z-1.7+3.4*v),'b79d76',(2,3))
        lantern(g,(x+.43,y+1.996,z-1.42),.72,wire=.48)
    for t in range(3):
        barrel(g,(x+.136,y+.878,z-1.02+t*.98),.358,.22,1)
        if style and t==0:
            for j in range(4):g.ball('Gloss',(x+.109,y+1.142,z-1.22+.125*j),(.225,.047,.059),'75807d',9,6)
    for k in (-1,1):sack(g,(x+.66,y,z+1.72*k))
def ground():
    水碓.quay(sys.modules[__name__])
    # 木跳板伸向河心。外缘保留供人告别的缺口。
    g=group('禾川埠')
    for x in (1.48,2.91,MOOR_X):
        # 梁底仍在 0.575 米，梁顶承住铺板底部，避免从水边看见梁板之间漏光。
        plank(g,(x,.673,24.65),(.211,.196,7.74),'896949')
        for z in (21.12,23.09,26.57,28.16):
            h=1.47 if x>3 else .75
            g.tube('Beam',[(x,-.611,z),(x,h,z)],[.154,.129],'b69472',11,uvsize=1,cap=True)
            if h>1:
                rope(g,(x,1.098,z),.138,5,'86412d'if z in (23.09,26.57)else 'a38660',.044,z)
                g.tube('Iron',[(x,h-.113,z),(x,h-.067,z)],.135,'725031',10)
    for k in range(31):
        z=20.919+k*.25
        # 岸侧仍从 1.272 米处起铺，靠水的板头收进六厘米，给护舷留空。
        g.box('Oak',(2.956,.828+R(-.004,.005),z),(3.368+R(-.047,.05),.129,.241),tint('c0a582',R(.87,1.14)),R(-.003,.003),2.924,offset=(R(0,1),R(0,1)))
        for x in (1.89,4.31):g.tube('Iron',[(x,.893,z),(x,.901,z)],.019,'493b32',6,cap=True)
    for i in range(4):g.tube('Cord',loop((3.027,.923+.024*i,22.072),.464-.034*i,Y,24),.025,'a08257',6,True)
    lamp(g,2.039,.89,28.367,1,1.16)
    for z in (30.746,38.49):
        lamp(g,bank(z)-.193,height(z),z,-1,R(.856,1.129))
    for z in (19.23,20.044,29.38):barrel(g,(bank(z)-.543,.89,z),.324,.75)
    for k in range(4):sack(g,(2.03+k%2*.432,.897,27.57-k//2*.476))
    sign(g,(2.042,2.826,28.18),'Ferry',.606,1.523,(0,0,-1),'e8c081','653921')
    for n in (-1,1):
        x=2.052+n*.219
        g.tube('Cord',[(x,3.46,28.18),(2.047,4.036,28.241)],.015,'6b4f33')

def roof(g,p,w,d,h,a=0,depth=1,tile='98a5af',wood='9c7955'):
    def q(x,y,z):return add(p,rot((x,y,z),a))
    for s in (-1,1):
        def v(u,t):
            x=(u-.5)*w*(1-.09*t)
            k=(abs(u-.5)*2)**4
            y=h*(t*.59+t*t*.41)+k*h*(.24-.174*t)
            return q(x,y,s*(1-t)*d*.5)
        g.grid('Roof',18,5,v,lambda u,t:tint(tile,.79+max(.03,t)*.19+.14*abs(u-.5)),(w/2.2,d*.276))
        # 檐口、椽头和瓦当保留立体轮廓。
        line=[v(k/16,0) for k in range(17)]
        g.tube('Beam',[add(i,(0,-.101,0)) for i in line],.119,wood,6)
        g.tube('Roof',line,.087,'b9bab9',7)
        for e in (0,1):
            g.tube('Roof',[v(e,k/7)for k in range(8)],.113,'c3c6c0',7)
        if depth:
            n=round(w/.234)
            for i in range(n+1):
                u=i/n;lo=v(u,0)
                g.tube('Roof',[v(u,t/4) for t in range(5)],.048,'939ca4',5,cap=True)
                if i%2==0:g.beam('Beam',add(lo,(0,-.14,0)),add(v(u,.53),(0,-.15,0)),.104,c=wood)
        else:
            for e in (.11,.89):g.beam('Beam',add(v(e,0),(0,-.135,0)),add(v(e,.95),(0,-.124,0)),.126,c=wood)
        for e in (-1,1):
            b=q(e*w*.449,h+.06,0)
            g.tube('Roof',[b,q(e*w*.468,h+.207,0),q(e*w*.491,h+.392,0),q(e*w*.493,h+.504,0)], [.148,.134,.083,.027],'b2aaa0',7)
    g.tube('Roof',[q(-w*.46,h+.078,0),q(w*.46,h+.078,0)],.14,'bbbab3',9)
def house(g,x,y,z,w,d,levels,side=1,depth=1,k=0):
    # 正面向水，连续街屋按台地抬高。
    a=side*pi/2;wood=choose(['95745b','a37751','926948','795b42','8e6549'])
    wall=choose(['d6cdb9','c6b99d','ede1cb','c2b69f'])
    story=R(2.846,3.384)
    def v(u,h,t=0):return (x+side*t,y+h,z-side*u)
    def b(mat,u,h,t,s,c,scale=2):g.box(mat,v(u,h,t),s,c,a,scale)
    bays=max(2,round(w/2.167))
    b('Brick',0,-(y+1)*.5,-d*.5,(w+.26,y+1,d+.21),'98938a',2.94)
    for j in range(levels):
        lo=story*j
        b('Wall',0,lo+story*.512,-.5*d-.14,(w,story,d-.17),wall,3.61)
        for t in (.15,story-.248,story-.069):b('Beam',0,lo+t,-.063,(w+.18,.144,.338),wood,2.12)
        for i in range(bays):
            u=-w*.5+(i+.5)*w/bays;bw=w/bays-.243;h=1.563 if j else 1.944
            door=(i==bays//2 and j==0);wi=bw*.953;v0=lo+(.31 if door else .837)
            if door:
                b('Deck',u,lo+1.327,-.161,(wi,2.32,.153),'956f51',2.37)
                for r in (-1,1):
                    b('Beam',u+r*wi*.442,lo+1.382,-.079,(.101,2.36,.132),wood)
                    if depth:g.tube('Gold',loop(v(u+r*.139,lo+1.29,.014),.071,X,12),.018,'a87943',6,True)
                for r in [.34,1.88,2.47]:b('Beam',u,lo+r,-.07,(wi,.102,.104),wood)
                if depth and k not in [0,4]:
                    sign(g,v(u,lo+2.635,.136),'Shop'+str(k),1.63,.581,(side,0,0),'ebc88c','5a3829')
                continue
            bright=rng.random()>(.33 if depth else .566)
            b('Paper' if bright else 'Iron',u,v0+h*.5,-.121,(wi,h,.104),choose(['da9455','fbb467','ffac50','ffbb78','ffc582']) if bright else '281f1d')
            for r in (-1,1):
                b('Beam',u+r*wi*.491,v0+h*.5,-.042,(.082,h+.14,.119),wood)
                b('Beam',u,v0+h*(.5+.49*r),-.02,(wi+.145,.106,.166),wood)
            for t in range(1,6 if depth else 3):b('Beam',u+wi*(t/(6 if depth else 3)-.5),v0+h*.5,-.034,(.035 if t%3 else .068,h,.082),wood)
            for t in ([.198,.29,.75,.832] if depth else [.36,.68]):b('Beam',u,v0+h*t,-.027,(wi,.042,.093),wood)
            if depth:
                for r in range(3):
                    for k2 in (.239,.791):b('Beam',u+wi*(r-1)/3,v0+h*k2,-.001,(.042,.183,.093),wood)
                if bright and j==0:spot(v(u,lo+1.535,.323),.655)
        for i in range(bays+1):
            u=-w*.5+w*i/bays
            b('Beam',u,lo+story*.5,.066,(.182,story+.12,.206),wood)
            if depth:
                b('Block',u,lo+.192,.069,(.274,.374,.286),'998974')
                g.beam('Beam',v(u,lo+story-.853,.086),v(u,lo+story-.139,.85),.117,c=wood)
                b('Beam',u,lo+story-.085,.452,(.178,.197,1.379),wood)
                for kk in [-1,1]:
                    g.beam('Beam',v(u,lo+story-.517,.144),v(u+kk*.467,lo+story-.118,.128),.077,c=wood)
        if j:
            b('Deck',0,lo+.023,.38,(w+.372,.182,1.331),'a98565')
            b('Beam',0,lo+.95,.958,(w+.314,.123,.129),wood)
            b('Beam',0,lo+.377,.958,(w+.282,.119,.119),wood)
            for i in range(2*bays+1):b('Beam',-w*.5+w*i/bays*.5,lo+.55,.958,(.087,1.102,.088),wood)
    roof(g,v(0,levels*story,-.5*d),w+1.481,d+2.78,R(1.63,2.34),a,depth)
    if levels>1:roof(g,v(0,story-.172,-.54),w+.93,4.12,.64,a,depth,'93979c',wood)
    埠头.house(sys.modules[__name__],g,v,x,y,z,w,d,levels,side,depth,k,story,bays)
    if depth:
        for i in [-1,1]:
            u=i*(w*.5-.529)
            lantern(g,v(u,story-.965,.89),R(.82,1.18),wire=.423,lodge=True)
            if levels>=2 and rng.random()>.44:lantern(g,v(u,2*story-.763,1.009),.846,wire=.394,lodge=True)
        if k==1:
            for i in [-1,0,1]:flag(g,v(i*1.684,story-.233,1.303),1.17,1.432 if i==0 else 1.24,'a63827',X,'Salt' if i==0 else '')
        if k in (2,3) and z>0:
            b('Beam',-w*.33,story+.39,1.24,(.092,.108,2.66),wood)
            flag(g,v(-w*.33,story+.323,1.794),1.026,1.87,'9b3325' if k==2 else '334253',(0,0,-1),'Wine' if k==2 else 'Tea')
        for i in range(2):
            b('Block',.066,.087+i*.156,.43-.188*i,(w+.467-i*.279,.151,.918-i*.345),'b9b2a3',1.925)
def street():
    for i,(x,z,w,h,n,shop) in enumerate([(-8.934,-5.431,10.222,.89,2,3),(-7.049,14.881,6.53,.91,3,2),(-5.131,21.7,8.02,.918,2,3),(-6.47,29.71,7.5,1.03,1,4),(-5.91,37.25,7.1,1.41,2,0),(-7.05,44.93,7.71,1.86,2,0)]):
        g=group('临水坊%02d'%i)
        house(g,x,h,z,w,R(5.23,7.12),n,1,1,shop)
        if i in (0,1,2,3,4):
            for k in range(5):
                p=(x+R(.79,1.37),height(z+w*.29+k*.45),z+w*.29+k*.45)
                if k%2:barrel(g,p,.314,R(.535,.784),int(i==1))
                else:crate(g,p,(.695,R(.445,.686),.641),seal=True)
    g=group('挑担街市')
    for x,z,k in ((-4.09,6.232,0),(-4.26,13.32,1),(-3.607,22.553,0),(-4.63,30.2,1)):
        market(g,x,height(z),z,k)
    for j in range(12):
        z=R(14.99,17.82);sack(g,(R(-5.136,-3.41),.894,z),R(.216,.336))
    for i in range(5):
        z=R(17.238,20.412);barrel(g,(R(-4.72,-3.931),.89,z),R(.24,.32),R(.53,.913),i%2)
    for side in (-1,1):
        g=group('远埠'+str(side))
        for j in range(10):
            z=-13+9.948*j+R(-.56,.51);w=R(7.365,9.822)
            x=(-24.047 if side==1 and j<3 else -15.861 if side==1 else 25.92+3.67*cos((z-8)*.093))+R(-1,1.3);y=R(3.64,7.629) if side==1 else R(.78,2.755)
            house(g,x,y,z,w,6.784,rng.randint(1,3),side,0)
            if side==-1:
                g.box('Brick',(x-1.23,.171,z),(3.416,1.72,10.63),'878478',uvsize=3.4)
                lantern(g,(x-1.561,y+1.99,z-.389*w),.812,wire=.611,lodge=True)
                if j%2==0:lamp(g,x-2.568,1.046,z,-1,1.002)
            if side==1 and j>=6:house(g,-5.9,R(1.243,2.1),z,w,6.897,2,1,0)

def bridge():
    g=group('禾川石拱桥')
    z=42.5;x=9.636;r=5.997
    def top(t):return 6.38-5.11*(abs(t)/14.2)**1.55
    def arch(t):return -.43+5.68*sqrt(max(0,1-(t/r)**2))
    def pos(u,v,k):return (x+u,v,z+k)
    for s in (-1,1):
        def f(u,v):
            a=pi*(u-1);t=r*cos(a)
            return pos(t,arch(t)*(1-v)+top(t)*v,s*1.762)
        g.grid('Brick',34,3,f,'a59f93',(5,1.36))
        for k in range(2):
            t0=(-14.218 if k==0 else r);t1=(-r if k==0 else 14.22)
            g.grid('Brick',12,3,lambda u,v:pos(t0+(t1-t0)*u,-.76+(top(t0+(t1-t0)*u)+.76)*v,s*1.761),'a59c8a',(2.89,2.21))
        for i in range(29):
            a=pi*(i+.027)/29;b=pi*(i+.973)/29;w=.477 if i!=14 else .697
            def q(t,d,k):return pos((r+d)*cos(t),-.43+(5.68+d)*sin(t),s*(1.762+k))
            c=tint('c0b8a9',R(.73,1.06))
            g.quad('Block',q(a,0,.112),q(b,0,.112),q(b,w,.112),q(a,w,.112),c,1.34)
            g.quad('Block',q(a,0,.112),q(b,0,.112),q(b,0,-1.78),q(a,0,-1.78),tint(c,.67),1.789)
            g.quad('Block',q(a,w,0),q(b,w,0),q(b,w,.112),q(a,w,.112),c,1.76)
            g.quad('Block',q(a,w,0),q(a,0,0),q(a,0,.112),q(a,w,.112),c)
        for i in range(19):
            t=-14.1+i*28.2/18;u=t+28.2/18;y=top(t)
            if i!=18:
                for a,b,h,w in [(0,0,.025,.22),(.2,.2,.403,.161),(.8,.8,.91,.176)]:
                    g.beam('Block',pos(t,top(t)+h,1.662*s),pos(u,top(u)+h,1.662*s),w+.053,w,'aba69a',1.63)
                g.beam('Brick',pos(t,top(t)+.569,1.664*s),pos(u,top(u)+.569,1.664*s),.142,.583,'aea99e',2.84)
                md=(t+u)/2;g.box('Block',pos(md,top(md)+.618,1.778*s),(.214,.255,.052),'bdb3a3')
            g.box('Block',pos(t,y+.578,1.66*s),(.289,1.263,.271),'c2bdae',uvsize=1.45)
            g.box('Block',pos(t,y+1.186,1.66*s),(.332,.124,.332),'aea796')
            g.loft('Block',[(*pos(t,y+1.228,1.66*s),.183,.183),(*pos(t,y+1.361,1.66*s),.097,.097),(*pos(t,y+1.404,1.66*s),0,0)],'c5b8aa',6)
    for i in range(72):
        t=-14.22+(i+.5)*28.44/72
        g.box('Block',pos(t,top(t)-.139,0),(.404,.276,3.63),'aba498',uvsize=2)
    for t in (-8.93,6.824):lamp(g,x+t,top(t),z-1.486,1 if t<0 else -1,1.226)
    for t in (-7.953,8.314):
        for k in range(8):
            rock(g,pos(t+R(-1.8,1.8),-.239,R(-2.42,-1.403)),(R(.4,1.26),R(.5,1),R(.672,1.399)),'87836d',7,5)
    sign(g,(x,5.903,z-1.926),'Bridge',2.184,.792,(0,0,-1),'e7c488','583623')
    # 渡牌与桥边旗杆。
    x0=x-4.48
    g.tube('Beam',[(x0,top(-4.48),z-1.442),(x0,top(-4.48)+4.372,z-1.442)],.058,'a68c72',8)
    plank(g,(x0+.683,top(-4.48)+4.104,z-1.442),(1.69,.07,.07))
    flag(g,(x0+.734,top(-4.48)+4.029,z-1.442),1.03,2.651,'a14229',(0,0,-1),'Ferry')
def boat(cargo=False):
    if not cargo:rng.seed(972318)
    g=Geo('渡船')
    def beamwidth(t):return 1.532*(1-.443*abs(t)**3.55)
    def high(t):return .794+.377*t**4
    def f(t,s,k):
        return (s*beamwidth(t)*(.658+.342*k**.65),-.38+(.38+high(t))*k,t*4.79)
    for s in (-1,1):
        for k in range(8):
            g.grid('Beam',24,1,lambda u,v:f(u*2-1,s,(k+.071+.897*v)/8),tint('977254',R(.76,1.17)),(4,.2))
        g.grid('Deck',33,4,lambda u,v:f(u*2-1,s*.942,v),'79553e',(5,.8))
        g.tube('Beam',[f((i/20)-1,s,1) for i in range(41)],.077,'bf9573',8,cap=True)
        g.tube('Gold',[f((i/20)-1,s*1.017,.869)for i in range(41)],.023,'bc8139',5)
        g.tube('Beam',[f((i/20)-1,s*1.037,.54)for i in range(41)],.066,'704e38',6)
        for t in (-.94,-.677,-.37,-.107,.17,.42,.68,.94):
            g.tube('Beam',[f(t,s*1.017,i/8)for i in range(9)],.044,'9f7658',6)
    for s in (-1,1):
        g.grid('Deck',4,4,lambda u,v:f(s,u*2-1,v),'aa8465')
        plank(g,(0,1.151,s*4.769),(1.86,.129,.157),'ab7756')
        plank(g,(0,.87,s*4.274),(1.736,.137,.862),'ae8363')
        for k in (-1,1):rope(g,(k*.744,1.218,s*4.623),.097,4,'aa805b',.022)
    for i in range(31):
        t=(i+.5)/15.5-1
        g.box('Deck',(0,.534,t*4.77),(beamwidth(t)*1.824,.156,.295),tint('ab8464',R(.91,1.12)),uvsize=1.34,offset=(R(0,1),R(0,1)))
    for j in range(4):plank(g,(0,.864,-.734+j*1.042),(2.628,.129,.36),'9e785b')
    # 烟熏竹篾篷，侧面开缝透光，船艉留出一人的位置。
    def canopy(a,t,k=0):
        return ((1.53+k)*cos(a),1.058+(1.567+k)*sin(a),-1.285+4.74*t)
    for j in range(3):
        def fn(u,v):return canopy(.213+(pi-.426)*u,(j+v*1.015)/3,j*.013)
        g.grid('Canopy',28,6,fn,lambda u,v:tint('665641' if cargo else '87745d',.69+.28*sin(pi*u)+.059*sin(u*pi*59)),(2,1))
    for j in range(10):
        k=.047 if j%3 else .067
        g.tube('Beam',[canopy(pi*i/24,j/9,.049)for i in range(25)],k,('66523b' if j%3 else '594330') if cargo else ('a27a59' if j%3 else '876344'),7)
        if j%3==0:g.tube('Cord',[canopy(pi*i/22,j/9,-.069)for i in range(23)],.037,'c09c70',6)
    for a in (.15,.59,1.56,2.594,pi-.15):
        g.tube('Cord',[canopy(a,i/4,.112)for i in range(5)],.023,'a78055',7)
    for s in (-1,1):
        for h in (1.033,1.377):plank(g,(s*1.503,h,1.041),(.096,.111,4.947),'ac805c')
        for z in (-1.255,.262,1.892,3.382):
            plank(g,(s*1.471,1.026,z),(.117,.831,.122),'c18a62')
            rope(g,(s*1.476,1.101,z),.094,4,'88643d',.019)
    plank(g,(0,2.431,-1.283),(1.782,.113,.113))
    if not cargo:
        lantern(g,(.912,1.968,-1.306),.678,wire=.316,local=True)
        lamp(g,.93,.648,-3.967,-1,.713,True)
        sign(g,(.002,2.305,-1.402),'Nine',.538,.345,(0,0,-1),'efca92','4b3126')
    for j in range(3):sack(g,(.711,.622,-2.932+.439*j),.207)
    barrel(g,(-.507,.634,-3.684),.294,.547)
    for i in range(5):g.tube('Cord',loop((.016,.694+i*.023,-3.959),.297-.014*i,Y,22),.024,'aa8355',6,True)
    g.tube('Beam',[(.526,.947,-4.55),(.817,1.127,-4.89),(1.438,.48,-5.88),(1.68,-.292,-6.255)],[.034,.046,.069,.131],'967255',7)
    埠头.canopy(sys.modules[__name__],g,canopy)
    if cargo:return g
    import 船工
    船工.trim(g,f,canopy)
    save('Boat',[g])
def supplies():
    pole=Geo('竹篙')
    pole.tube('Cord',[(0,-2.76,0),(0,-2.5,0),(0,1.173,0),(0,1.33,0)],[.029,.034,.028,.026],'bf985f',9,uvsize=.739,cap=True)
    for k in range(12):
        y=-2.702+k*.352
        pole.tube('Beam',[(0,y,0),(0,y+.023,0)],[.037,.037],'866647',9,uvsize=.241)
    rope(pole,(0,-.527,0),.033,6,'764b2f',.016)
    book=Geo('修堤工钱册')
    book.box('Cloth',(0,0,0),(.318,.033,.22),'dbc699')
    for k in (-1,1):book.box('Cloth',(0,k*.018,0),(.328,.005,.23),'333d49')
    book.box('Cloth',(0,-.022,.008),(.282,.004,.182),'bca986')
    for i in range(8):
        z=-.07+i*.021
        book.box('Cloth',(-.02,-.0243,z),(.213,.001,.0017),'81533f')
    book.box('Cloth',(.086,.022,.01),(.052,.002,.146),'cbba99')
    book.face('InkBook',[(.062,.024,-.062),(.109,.024,-.062),(.109,.024,.082),(.062,.024,.082)],'39251d')
    for j in range(6):
        z=-.101+.201*j/5
        book.tube('Cord',[(-.133,-.022,z),(-.167,-.023,z),(-.167,.023,z),(-.133,.023,z)],.0024,'d0b685',5)
    save('Props',[pole,book])

def frond(g,kind,p,dir,right,c,uv):
    a,b,d,e=uv;vec=m(right,.5)
    g.face(kind,[sub(p,vec),add(p,vec),add(add(p,dir),vec),sub(add(p,dir),vec)],c,[(a,b),(d,b),(d,e),(a,e)])
def grass(g,p,w):
    for j in range(3):
        d=rot(X,pi*j/3+R(-.34,.34))
        frond(g,'Grass',add(p,(0,-.041,0)),m(Y,w*.569),m(d,w),tint('e2d4a7',R(.64,1.14)),(.204,.112,.47,.24))
def crown(g,p,s,n=12):
    for i in range(n):
        r=R(.32,1.18);a=R(0,tau)
        q=add(p,(.54*s*cos(a)*r,R(-.31,.343)*s,.54*s*sin(a)*r))
        d=unit((cos(a)*r,R(-.222,1.033),sin(a)*r))
        ax=unit(cross(d,rot(X,R(0,tau))))
        l=R(.56,1.14)*s
        frond(g,'Cedar',q,m(d,l),m(ax,.512*l),mix('687267','bed09e',R(.076,.961)),(.03,.557,.223,.96))
def tree(g,p,h,lean=0,dense=True):
    root=p;s=h/7.6
    def local(x,y,z):return add(root,m((x,y,z),s))
    trunk=crv([local(0,-.31,0),local(-.15,1.1,.056),local(.28+lean*.1,2.674,.339),local(-.146+lean*.54,4.296,.492),local(.38+lean*.8,5.729,.491),local(.28+lean,6.733,.102)],3)
    g.tube('Bark',trunk,[s*(.445-.379*i/(len(trunk)-1))for i in range(len(trunk))],'a9a197',10,uvsize=1.819)
    for k in range(7):
        a=k/7*tau
        g.tube('Bark',[local(0,1.32,0),local(.317*cos(a),.418,.317*sin(a)),local(.82*cos(a),.142,.82*sin(a)),local(cos(a)*1.362,-.169,sin(a)*1.39)],m4(s,[.19,.144,.103,.056]),'a1917c',6,uvsize=1.56)
    for i in range(12 if dense else 8):
        a=tau*i/9+R(-.46,.46);u=(cos(a),0,sin(a));v=cross(Y,u);t=R(.4,.93)
        if lean!=0:t=max(.573,t)
        start=trunk[round((len(trunk)-1)*t)]
        reach=R(1.82,4.04)*s
        m1=add(start,add(m(u,reach*.53),m(Y,s*R(.143,1.833))))
        end=add(m1,add(m(u,reach*.51),add(m(Y,s*R(.151,1.94)),m(v,s*R(-.749,.745)))))
        branch=crv([start,lerp(start,m1,.491),m1,end],2)
        g.tube('Bark',branch,m4(s,[.186,.134,.119,.086,.067,.053,.022]),'a29683',7,uvsize=1.4)
        for j in range(4):
            q=branch[3+(j%4)];tip=add(q,add(m(v,s*(-1 if j%2 else 1)*R(.556,1.473)),m(Y,R(-.35,1.424)*s)))
            tip=add(tip,m(u,R(.088,.761)*s))
            g.tube('Bark',[q,add(lerp(q,tip,.46),m(Y,.251*s)),tip],m4(s,[.059,.029,.011]),'9b9081',5)
            crown(g,tip,s*R(1.02,1.562),12 if dense else 6)
            if not dense:continue
            for _ in range(24):
                b=R(0,tau);r=s*R(.038,1.365)
                x=add(tip,(cos(b)*r,s*R(-.645,.859),sin(b)*r));sz=R(.188,.478)*s
                dir=unit((cos(b),R(-1.392,.477),sin(b)))
                frond(g,'Leaf',x,m(dir,sz),m(unit(cross(dir,Y)),.45*sz),mix('a69854','c8d389',R(.18,.98)),choose([(.012,.48,.166,.981),(.174,.605,.336,.979),(.341,.627,.497,.982),(.66,.574,.816,.985)]))
def m4(s,vals):return [s*v for v in vals]
def green():
    for i,(x,z,h,a) in enumerate([(-4.532,-4.962,8.342,.131),(-4.817,9.41,7.86,-1.26),(-4.862,17.524,8.642,-.69),(-3.867,26.953,8.662,-.45),(-1.79,36.35,7.322,-2.6),(20.224,38.536,9.86,1.24),(26.217,12.488,11.276,1.834),(-1.038,55.357,12.827,1.182),(-2.19,-14.17,9.644,-1.279)]):
        g=group('古树%02d'%i)
        h0=height(z) if x<10 else .614
        tree(g,(x,h0,z),h,a,i<=3)
        for j in range(8):
            r=R(.24,.723)
            rock(g,(x+R(-.832,.82),h0-.164,z+R(-.95,.899)),(r,r*.96,r*.98),'83866c')
    g=group('苔堤')
    for j in range(276):
        z=R(-6,39);h=height(z);x=bank(z)-R(.115,.429)
        if j%2==0:x=R(-4.754,-3.384)
        if 20.1<z<28.6 and x>0:continue
        grass(g,(x,h+.027,z),R(.22,.923))
    for i in range(252):
        z=R(-13,74);x=R(21.8,23.5)+3.67*cos((z-8)*.093);r=R(.404,1.207)
        rock(g,(x,.074,z),(r,r*.993,r*1.156),choose(['968e76','80866a','78836a']),6,4)
        if i%2==0:grass(g,(x,r*.723,z),R(.663,1.615))
    for j in range(62):
        z=R(-10,3.74);h=height(z)
        x=R(-6.798,-4.595)
        r=R(.297,1.023)
        rock(g,(x,h-.262,z),(r,r*1.268,r),'9b966f',12,9)
    for j in range(210):
        z=R(-4,39);x=R(-3.38,bank(z)-.15);a=R(0,tau);s=R(.08,.224)
        frond(g,'Leaf',(x,height(z)+.027,z),rot((0,.006,s),a),rot((s*.43,.001,0),a),choose(['c67c3b','9d6828','dd963e','b77938']),(.174,.605,.336,.979))
def exportLights(out):
    u32(out,len(lights))
    for q in lights:out.write(struct.pack('<4f',*q))
def bake():
    # 将所有静态灯光的远端散射量写到顶点上，近端高光和倒影在运行时计算。
    for g in allparts:
        ps=np.array(g.verts,dtype=np.float32)
        total=np.zeros(len(ps),dtype=np.float32)
        for x,y,z,k in lights:
            if abs(x)>23 or z>57:continue
            if x+7<ps[:,0].min() or x-7>ps[:,0].max() or z+7<ps[:,2].min() or z-7>ps[:,2].max():continue
            dist=((ps-np.array([x,y,z],dtype=np.float32))**2).sum(1)
            total+=np.maximum(0,1/(.67+dist)-.024)*k*.784
        g.col=[(*c[:3],a)for c,a in zip(g.col,np.clip(total*254,0,255).astype(np.uint8).tolist())]
if __name__=='__main__':
    if '--仅渡船' in sys.argv:
        boat();sys.exit(0)
    ground();street();bridge()
    水碓.gorge(sys.modules[__name__])
    水碓.mill(sys.modules[__name__])
    水碓.riverside(sys.modules[__name__])
    埠头.dress(sys.modules[__name__])
    import 入埠
    入埠.build(sys.modules[__name__])
    allparts[:]=[g for g in allparts if g.verts]
    import 檐影
    檐影.SKIP.update({"Spray","Veil","Torrent","Drizzle"})
    if "--素坯" not in sys.argv:檐影.bake(allparts)
    boat();supplies();雨山.lamp_bake(sys.modules[__name__])
    save('Hechuan',allparts,exportLights)
    print('光源',len(lights),'材质',sorted(set(k for g in allparts for k in g.tri.keys())))
