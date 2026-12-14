"""渡口模型公用几何工具。米制，右为横轴、上为纵轴、渡头去向为深度轴。"""
from math import *
from pathlib import Path
from collections import defaultdict
import random, math, struct, numpy as np, io, zlib
ROOT=Path(__file__).resolve().parents[1]
ART=ROOT/'Hechuan/Assets/Resources'
X=(1,0,0);Y=(0,1,0);Z=(0,0,1);O=(0,0,0)
def add(a,b):return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def sub(a,b):return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def m(a,t):return (a[0]*t,a[1]*t,a[2]*t)
def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def size(a):return sqrt(dot(a,a))
def unit(a):return m(a,1/max(1e-10,size(a)))
def lerp(a,b,t):return add(m(a,1-t),m(b,t))
def rot(a,r):return (a[0]*cos(r)+a[2]*sin(r),a[1],a[2]*cos(r)-a[0]*sin(r))
def around(a,center,r):return add(center,rot(sub(a,center),r))
def clamp(f,a=0,b=1):return min(b,max(a,f))
def color(c):
 if isinstance(c,str):return tuple(bytes.fromhex(c.lstrip('#')))
 return c
def mix(a,b,t):return tuple(x+(y-x)*t for x,y in zip(color(a),color(b)))
def tint(c,t):return tuple(clamp(x*t,0,255) for x in color(c))
def u32(out,i):out.write(struct.pack('<I',i))
def word(out,s):
 b=s.encode('utf8');u32(out,len(b));out.write(b)
def basis(w):
 w=unit(w);u=unit(cross(w,Y if abs(w[1])<.92 else Z));v=cross(w,u);return u,v,w
def crv(p,n=5):
 P=[p[0]]+list(p)+[p[-1]];result=[]
 for k in range(1,len(P)-2):
  a,b,c,d=P[k-1:k+3]
  for j in range(n):
   t=j/n
   result.append(tuple(.5*(2*y+(-x+z)*t+(2*x-5*y+4*z-w)*t*t+(-x+3*y-3*z+w)*t*t*t) for x,y,z,w in zip(a,b,c,d)))
 return result+[p[-1]]
def loop(c,r,normal=Y,n=16):
 u,v,w=basis(normal)
 return [add(c,add(m(u,cos(i*tau/n)*r),m(v,sin(i*tau/n)*r))) for i in range(n+1)]
class Geo:
 def __init__(self,name,skin=False):
    self.name=name;self.verts=[];self.norm=[];self.uv=[];self.col=[];self.weights=[];self.tri=defaultdict(list)
    self.skin=skin;self.bone=0;self.origin=O
 def point(self,p,uv=(0,0),c=(255,255,255),normal=None,bone=None):
    i=len(self.verts);self.verts.append(p);self.uv.append(uv);self.norm.append(normal or O)
    c=color(c);self.col.append(c if len(c)==4 else (*c,255))
    if self.skin:
        b=self.bone if bone is None else bone
        self.weights.append(((b,0,0,0),(1.,0.,0.,0.)) if isinstance(b,int) else b)
    return i
 def face(self,mat,p,c='ffffff',uv=None,norm=None):
    if uv is None:uv=[(0,0),(1,0),(1,1),(0,1)]
    if norm is None:norm=unit(cross(sub(p[1],p[0]),sub(p[2],p[0])))
    start=len(self.verts)
    for i,q in enumerate(p):self.point(q,uv[i],c,norm)
    tr=self.tri[mat]
    for i in range(len(p)-2):tr.extend([start,start+1+i,start+i+2])
 def quad(self,mat,a,b,c,d,col='ffffff',uvsize=1,off=(0,0)):
    w=size(sub(b,a))/uvsize;h=size(sub(d,a))/uvsize;u,v=off
    self.face(mat,[a,b,c,d],col,[(u,v),(u+w,v),(u+w,v+h),(u,v+h)])
 def grid(self,mat,nx,ny,fn,clr='ffffff',uvsize=(1,1),flip=False):
    st=len(self.verts);colorfn=callable(clr)
    for j in range(ny+1):
     for i in range(nx+1):
        u,v=i/nx,j/ny;self.point(fn(u,v),(uvsize[0]*u,uvsize[1]*v),clr(u,v) if colorfn else clr)
    self.connect(mat,st,nx,ny,flip)
 def connect(self,mat,base,nx,ny,flip=False):
    t=self.tri[mat]
    for j in range(ny):
     a=base+j*(nx+1)
     for i in range(nx):
        q=a+i;r=q+nx+1
        t.extend((q,r,q+1,q+1,r,r+1) if flip else (q,q+1,r,q+1,r+1,r))
 def box(self,mat,p,s,col='ffffff',angle=0,uvsize=1,axes=None,skip=(),offset=(0,0)):
    ax=axes or (rot(X,angle),Y,rot(Z,angle));w=[m(u,l*.5) for u,l in zip(ax,s)]
    for i in range(3):
        a=w[(i+1)%3];b=w[(i+2)%3]
        if size(b)>size(a):a,b=b,m(a,-1)
        for side in (-1,1):
            if (i+1)*side in skip:continue
            q=add(p,m(w[i],side));x=m(a,side)
            self.quad(mat,sub(sub(q,x),b),sub(add(q,x),b),add(add(q,x),b),add(sub(q,x),b),col,uvsize,offset)
 def beam(self,mat,a,b,w,h=None,c='ffffff',uvsize=1,up=Y):
    z=unit(sub(b,a));r=cross(up,z)
    if size(r)<.001:r=cross(Z,z)
    r=unit(r);h=h or w
    self.box(mat,lerp(a,b,.5),(w,h,size(sub(b,a))),c,uvsize=uvsize,axes=(r,cross(z,r),z))
 def tube(self,mat,points,r,c='ffffff',sides=7,closed=False,uvsize=.3,cap=False):
    if len(points)<2:return
    st=len(self.verts);u=None;dist=0;colorfn=callable(c)
    for j,p in enumerate(points):
        vec=unit(sub(points[(j+1)%(len(points)-1)] if closed else points[min(len(points)-1,j+1)],points[(j-1)%(len(points)-1)] if closed else points[max(j-1,0)]))
        if j:dist+=size(sub(p,points[j-1]))
        if u is None or abs(dot(u,vec))>.96:u,v,vec=basis(vec)
        else:v=unit(cross(vec,u));u=cross(v,vec)
        radius=r if isinstance(r,(float,int)) else r[j]
        for i in range(sides+1):
            t=tau*i/sides;n=add(m(u,cos(t)),m(v,sin(t)))
            self.point(add(p,m(n,radius)),(radius*t/uvsize,dist/uvsize),c(i/sides,j/(len(points)-1)) if colorfn else c,n)
    self.connect(mat,st,sides,len(points)-1)
    if cap:
        for end,offset in [(0,st),(1,len(self.verts)-sides-1)]:
            v=list(self.verts[offset:offset+sides])
            if not end:v.reverse()
            self.face(mat,v,c(.5,end) if colorfn else c,[(.5+.5*sin(a*tau/sides),.5+.5*cos(a*tau/sides)) for a in range(sides)])
 def ball(self,mat,p,s,c='ffffff',count=14,rows=9,axes=None):
    x,y,z=axes or (X,Y,Z)
    def fn(u,v):
        a=tau*u;t=pi*(v-.5);q=cos(t)
        return add(p,add(m(y,s[1]*sin(t)),add(m(x,s[0]*cos(a)*q),m(z,-s[2]*sin(a)*q))))
    self.grid(mat,count,rows,fn,c)
 def loft(self,mat,profiles,c='ffffff',n=16,mod=None,uvsize=(1,1)):
    # 各截面依次为中心三维坐标、横径和纵径，沿高处递增。
    def fn(u,v):
        j=round(v*(len(profiles)-1));x,y,z,rx,rz=profiles[j]
        p=(x+rx*cos(tau*u),y,z-rz*sin(tau*u))
        return mod(p,u,v) if mod else p
    self.grid(mat,n,len(profiles)-1,fn,c,uvsize)
 def arrays(self):
    pos=np.array(self.verts,dtype='<f4');uv=np.array(self.uv,dtype='<f4')
    n=np.array(self.norm,dtype='<f4');todo=(n*n).sum(1)<.1
    if todo.any():
        acc=np.zeros_like(n)
        for faces in self.tri.values():
            ids=np.asarray(faces,dtype=np.int32).reshape((-1,3))
            xyz=pos[ids];fn=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
            for j in range(3):np.add.at(acc,ids[:,j],fn)
        length=np.linalg.norm(acc,axis=1)[:,None];acc/=np.maximum(length,1e-14);acc[length[:,0]<1e-14]=Y
        n[todo]=acc[todo]
    data=np.hstack([pos,n,uv]).astype('<f4')
    assert np.isfinite(data).all(),self.name
    colors=np.clip(np.array(self.col),0,255).astype(np.uint8)
    return data,colors
 def write(self,out):
    word(out,self.name);u32(out,int(self.skin));u32(out,len(self.verts))
    arr,col=self.arrays();out.write(arr.tobytes());out.write(col.tobytes())
    if self.skin:
        a,w=zip(*self.weights)
        out.write(np.asarray(a,dtype=np.uint8).tobytes());out.write(np.asarray(w,dtype='<f4').tobytes())
    fs=[(mat,faces) for mat,faces in self.tri.items() if faces]
    u32(out,len(fs))
    for mat,faces in fs:
        word(out,mat);u32(out,len(faces));out.write(np.asarray(faces,dtype='<i4').tobytes())
def save(name,objs,rig=None):
    out=io.BytesIO();out.write(b'HC07');u32(out,len(objs))
    for g in objs:g.write(out)
    if rig:rig(out)
    data=out.getvalue()
    p=ART/'Scape'/(name+'.bytes')
    # 无头压缩格式可在原生端和网页端通用。
    co=zlib.compressobj(5,zlib.DEFLATED,-15);p.write_bytes(co.compress(data)+co.flush())
    print(name,'部件',len(objs),'顶点',sum(len(g.verts) for g in objs),'面',sum(len(f) for g in objs for f in g.tri.values())//3,'解压兆字节',round(len(data)/1048576,2),'包内兆字节',round(p.stat().st_size/1048576,2),flush=True)
