"""盐号账房、船户和几位雇工。按职业和来处区分衣着与头饰。"""
from 坊 import *
from 行装 import strip
rnd=random.Random(63706)
R=rnd.uniform
def shoulders(g,role):
    if role in (2,5):
        # 水手的蓑披。细织底面上留一圈参差的草端。
        g.bone=3
        def rain(a,t):
            w=.093+.209*t+.038*sin(pi*t)
            # 老纤夫惯用肘侧拨开草披，沿臂弯剪短两侧的前缘，胸口仍能挡雨。
            cut=(max(0,-sin(a)*cos(a)*cos(a))/.385)**2 if role==5 else 0.
            return (w*cos(a),1.443-.197*t**1.61+.007*cos(a*13)+.068*cut*t*t,.019-(.091+.093*t)*sin(a))
        g.grid('Cord',43,8,lambda u,v:rain(u*tau,v),lambda u,v:mix('765231','b18c57',v*.84),(3,.71))
        for k in range(95):
            a=tau*k/95
            tip=add(rain(a,1),(.016*cos(a),R(-.063,.004),-.016*sin(a)))
            g.face('Cord',[rain(a,.373),rain(a+.071,.347),add(tip,(.007,0,.006)),tip],mix('80603e','cab47a',R(.01,.97)))
        g.tube('Cord',[rain(i*tau/29,.657)for i in range(30)],.0071,'685332',5,True)
    else:
        tone=['533321','977951','715137','844b30','635648','73604c','57665e','5b5647'][role]
        for s in (-1,1):
            pts=[(s*.054,1.445,-.049),(s*.092,1.441,.045),(s*.098,1.383,.101),(s*.046,1.311,.155),(-s*.109,1.119,.126)]
            strip(g,pts,.045,tone,layers=False)
        g.bone=3
        if role==4:
            g.grid('Linen',24,11,lambda u,v:((u-.5)*.291,1.065+.232*v,.153+.01*sin(6*u)-.042*cos(pi*u)**2),'675547')
            for i in range(3):g.ball('Gilt',(.053,1.129+.054*i,.158),(.007,.009,.008),'ac8a4e',7,4)
        if role in (3,6,7):
            g.loft('Linen',[(0,h,.012,w,d)for h,w,d in [(1.327,.204,.143),(1.368,.238,.133),(1.395,.23,.113),(1.427,.173,.091),(1.469,.088,.087),(1.446,.079,.065)]],lambda u,v:tint(tone,.722+.236*sin(17*u+3*v)),27)
            for i in range(4):
                g.tube('Linen',[(-.22,.08+1.183+i*.021,-.043),(-.217,1.279+i*.021,-.104),(-.029,1.351+i*.012,-.131),(.087,1.39+i*.009,-.093),(.2,1.364+i*.009,-.074)],.015,tone,5)
    if role in (3,5,7):
        g.bone=3
        p=(.021,1.191,-.181)
        g.ball('Sack',p,(.199,.148,.097),['aa8b67','968366','b49577'][[3,5,7].index(role)],15,9)
        for j in (-1,1):
            g.tube('Cord',[add(p,(j*.128,-.148,.061)),add(p,(j*.144,.013,-.097)),add(p,(j*.093,.123,-.084)),add(p,(j*.134,.244,.196))],.0124,'644a34',5)
        g.tube('Linen',[(.096,1.141,-.26),(.14,1.342,-.219),(.162,1.446,-.031),(.131,1.367,.098),(-.118,1.023,.161)],.023,'735134',6)

def render(g,role):
    shoulders(g,role)
    headdress(g,role)
def headdress(g,role,layered=False):
    g.bone=5
    hair='4c483f' if role==5 else '27201e'
    if not layered:
        g.ball('Mane',(0,1.652,.021),(.084,.081,.11),hair,23,13)
        g.ball('Mane',(0,1.599,-.018),(.082,.097,.086),hair,23,10)
        for s in (-1,1):
            for j in range(7):
                x=R(.051,.077)*s
                g.tube('Mane',[(x,1.676,.067),(s*.075,1.628,.077),(s*.073,1.581+R(-.014,.028),.069)],[.006,.0044,.0007],hair,4)
    if role in (2,7):
        # 两顶竹笠一高一低，前缘留出眼睛。
        radius=.296 if role==2 else .25
        def cap(u,v):
            a=tau*u;w=radius*(1-.97*v)
            h=1.639+(.172 if role==2 else .109)*v+.026*sin(a)*(1-v)
            return (w*cos(a),h+.006*cos(14*a)*(1-v),.014+w*sin(a))
        g.grid('Cord',49,7,cap,lambda u,v:tint('bd9b67',.753+.215*v+.116*sin(32*u*tau)),(3,1))
        for v in (0,.18,.74,.94):g.tube('Cord',[cap(i/34,v)for i in range(35)],.007,'67543a',5,True)
        for i in range(28):g.tube('Cord',[cap(i/28,t)for t in (0,.46,.956)],.0038,'916f44',4)
        for s in (-1,1):g.tube('Cord',[(s*.094,1.683,.026),(s*.082,1.565,.065),(0,1.466,.103)],.00368,'a28756',4)
    elif role in (3,6):
        g.ball('Mane',(0,1.704,-.009),(.064,.069,.068),hair,17,11)
        tone='954833' if role==3 else '3a5057'
        for j in range(3):
            path=[(.084*cos(i*tau/27),1.638+.014*j+.0143*cos(i*tau/27+.42*j),.017+.109*sin(i*tau/27))for i in range(28)]
            g.tube('Linen',path,.013,tint(tone,.889+.091*j),7,True)
        g.tube('Linen',[(0,1.692,-.087),(.047,1.636,-.098),(.032,1.57,-.113),(.073,1.473,-.111)],[.025,.022,.019,.014],tone,5)
    elif role==4:
        g.loft('Linen',[(0,h,.021,a,b)for h,a,b in [(1.621,.087,.117),(1.641,.091,.123),(1.682,.088,.116),(1.745,.069,.102),(1.751,.009,.009)]],'272a27',26)
        for h in (1.628,1.665):
            g.tube('Linen',[(.09*cos(i*tau/24),h,.019+.122*sin(i*tau/24))for i in range(25)],.0067,'6c5442',5,True)
        g.ball('Gilt',(0,1.646,.144),(.015,.019,.004),'b79856',11,7)
        for s in (-1,1):
            g.tube('Linen',[(s*.062,1.68,-.011),(s*.098,1.653,-.077),(s*.102,1.53,-.085),(s*.104,1.441,-.136)],[.023,.016,.014,.01],'302e28',5)
    elif role==5:
        g.ball('Mane',(-.007,1.716,-.026),(.065,.056,.058),hair,17,11)
        g.tube('Linen',loop((0,1.7,-.023),.058,Y,18),.009,'554333',6,True)
    if layered:return
    if role in (2,4,5):
        sides=11 if role==2 else 22
        for i in range(sides):
            a=R(-1,1)
            g.tube('Mane',[(a*.034,1.513,.117),(a*.028,1.488,.132),(a*.016,1.439-R(.0,.076),.113)],[.008,.005,.0004],tint(hair,R(.75,1.52)),4)
            for s in (-1,1):
                g.tube('Mane',[(0,1.545,.145),(.019*s,1.543,.145),(.031*s,1.529,.134),(.038*s,1.509+a*.018,.129)],[.003,.0047,.003,.0003],tint(hair,R(.752,1.333)),4)
