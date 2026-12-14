"""角色共用约定。建造空间采用当前试玩的坐标，米制，人物自身右手在正 X。"""
import sys, os
from pathlib import Path
HERE=Path(__file__).resolve().parent
LAB=HERE.parent
SRC=LAB.parent
sys.path[:0]=[str(SRC),str(SRC/'角色')]
from 坊 import *
from 底稿 import Rig
from 行装 import skinweight,torso_weight,smooth,strip
import 行装, 阿衡
rig=Rig('player')
names=['缺耳','阿衡','过秤婆','阿蓠','秦录','冯九畴','陆澄','姜弥','小满','豆豉','獾差','听瓮郎','青狮','白象','大鹏','河工与船工','渡口乡亲','搬运与巡山小妖']
suits=[('渡口短褂','负盐上岭'),('上船麻衣','水牢湿衣'),('核账大袖','磨坊束袖'),('船头短衣','雨夜蓑衣'),('验帖','夜访'),('宴客','查仓'),('公堂','私访'),('销账','藏册'),('船工','水牢'),('巡山','送菜'),('值栈','卸担'),('验席','开宴'),('座上','披肩'),('清园','正席'),('临窗','披羽'),('高髻灰衣','斗笠船工','低髻短褂','秃额背心','灰鬓绑腿','头布卷袖','散发长衫','短髭旧伤','核工官'),('低髻赶集','黄巾雨蓑','双辫领粥'),('背盐','巡山','送席')]
variants='甲乙丙丁戊己庚辛壬癸'
heights=[.956,1.025,1.82,.950,.987,1.012,1.045,.988,.979,.794,1.115,1.13,2.116,2.273,2.08,.964,.912,.855]
def ss(a,b,x):return smooth((x-a)/(b-a))
def bump(x,mu,s):return exp(-((x-mu)/s)**2)
def modangle(x):return atan2(sin(x),cos(x))
def interp(path,t):
    h=clamp(t)*(len(path)-1);i=min(len(path)-2,int(h))
    return tuple(a+(b-a)*(h-i) for a,b in zip(path[i],path[i+1]))
def palette(c,k):return tint(c,max(.04,k))
def ink(c,shade):return mix(c,'181215',clamp(1-shade))
class Piece(Geo):
    def __init__(self,name,bone,slot=0,show=True):
        super().__init__(name,True)
        self.bone=bone
        self.slot=slot;self.game=show;self.keys={}
    def weight(self,start,fn):
        for i in range(start,len(self.verts)):
            self.weights[i]=fn(*self.verts[i])
    def change(self,fn,start=0):
        for i in range(start,len(self.verts)):
            self.verts[i]=fn(*self.verts[i]);self.norm[i]=O
    def strand(self,mat,path,r,c,n=5,steps=3,end=.07):
        p=crv(path,steps)
        self.tube(mat,p,[r*(1-(1-end)*(j/(len(p)-1))**1.76) for j in range(len(p))],c,n)
    def arc(self,mat,points,r,c,n=6,steps=3):
        self.tube(mat,crv(points,steps),r,c,n)
    def hoop(self,mat,center,rad,ax,minor,c,n=24):
        self.tube(mat,loop(center,rad,ax,n),minor,c,6,True)
    def key(self,name,fn):
        self.keys[name]=np.array([fn(*q) for q in self.verts],np.float32)
class Actor:
    def __init__(self,idx,high=True):
        self.idx=idx;self.name=names[idx];self.suits=suits[idx]
        self.scale=heights[idx];self.high=high;self.parts=[];self.extra=[]
        self.dice=random.Random(27834+idx*67);self.r=self.dice.uniform
        self.eye=(0,1.6,.112);self.look=0
        self.role=idx
        self.iscrowd=False
    def part(self,name,bone,slot=0,game=True):
        g=Piece(name,bone,slot,game)
        self.parts.append(g)
        return g
    def joint(self,name,parent,pos,tip):
        self.extra.append((name,parent,pos,tip));return len(self.extra)+25
    def combine(self,slot=1):
        body=Geo(self.name,True);body.pose={};body.trades={}
        remap={'Braided':'Cord','Straw':'Cord','Fold':'Linen','Canvas':'Linen','Silk':'Linen','IronOxide':'Gloss','Horn':'Fur','Shoe':'Linen','Tooth':'Skin','Leather':'Linen','Whisker':'Brow','Wet':'Linen','SilkDark':'Linen','Copper':'Gold','EyeWet':'Gloss','Nail':'Skin','Sclera':'Eye','Velvet':'Linen','Stitch':'Linen','Neck':'Skin','Top':'Linen','HairFine':'Hair','Lid':'Fur','Iris':'Eye','Kernel':'Gloss','InnerEar':'Fur'}
        for p in self.parts:
            if p.slot not in (0,slot) or not p.game:continue
            s=len(body.verts)
            used=sorted(set(k for tri in p.tri.values() for k in tri))
            ids={j:i+s for i,j in enumerate(used)}
            for title in ('扶担','握伞'):
                if title not in p.keys:continue
                delta=p.keys[title][used]-np.array(p.verts,dtype='f')[used]
                dest=body.trades.setdefault(title,{})
                for ix in np.flatnonzero(abs(delta).max(axis=1)>1.e-7):
                    dest[int(s+ix)]=delta[ix]
            if '拢指提铃' in p.keys:
                delta=p.keys['拢指提铃'][used]-np.array(p.verts,dtype='f')[used]
                for ix in np.flatnonzero(abs(delta).max(axis=1)>1.e-7):
                    body.pose[s+ix]=delta[ix]
            for key in ('verts','norm','uv','col','weights'):
                source=getattr(p,key)
                getattr(body,key).extend(source[j] for j in used)
            for mat,tri in p.tri.items():
                body.tri[remap.get(mat,mat)].extend([ids[k] for k in tri])
        return body
def ruche(g,fn,count,r,c,mat='Linen'):
    for j in range(count):
        a=j/count;u=.42/count
        g.tube(mat,[fn(a),fn(a+u*.59),fn(a+u)],r,c,4)
def warp(p,center,scale):return tuple(v+(u-v)*r for v,u,r in zip(center,p,scale))
def ringpath(g,mat,points,r,col,n=6):
    g.tube(mat,points+[points[0]],r,col,n,True)
def rib(g,mat,centers,widths,heights,color,axis=X,n=10,steps=3):
    path=crv([(*p,r,h) for p,r,h in zip(centers,widths,heights)],steps)
    def f(u,v):
        j=round(v*(len(path)-1))
        x,y,z,w,h=path[j]
        d=unit(sub(path[min(j+1,len(path)-1)],path[max(j-1,0)]))
        second=unit(cross(d,axis));first=unit(cross(second,d))
        return add((x,y,z),add(m(first,w*cos(u*tau)),m(second,h*sin(u*tau))))
    g.grid(mat,n,len(path)-1,f,color)
def stripe(g,points,width,col,normal=Z,mat='Linen',trim=None,steps=5,fold=.003):
    path=crv(points,steps)
    def f(u,v):
        i=round(v*(len(path)-1))
        d=unit(sub(path[min(len(path)-1,i+1)],path[max(i-1,0)]))
        n=normal(v) if callable(normal) else normal
        across=unit(cross(n,d));w=width(v) if callable(width) else width
        return add(path[i],add(m(across,(u-.5)*w),m(n,fold*(sin(u*pi)+.265*sin(12*u+3*v)+.31*sin(21*v+u)))))
    g.grid(mat,9,len(path)-1,f,lambda u,v:tint(col,.82+.21*sin(pi*u)+.047*sin(14*u+12*v)),(.52,2))
    if trim:
        for k in (.024,.976):
            g.tube('Linen',[f(k,j/(len(path)-1)) for j in range(len(path))],.00148,trim,4)
    return f
def newpart(stage,slot=1):
    from 角色库 import create
    return create(stage,slot)
