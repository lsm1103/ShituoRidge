# 在 Blender 内生成可编辑的分材质建筑、石刻与服饰
import bpy, math, random, os
from math import sin,cos,pi
from mathutils import Vector as V
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(23)
out=os.path.join(os.path.dirname(__file__),'../dist/art')
colors={'梁':'532c25','金':'bf8746','瓦':'283843','柱':'802c1b','石':'657071','暗':'242124','灯':'ffbf65','鬃':'384349','铜':'567068','竹':'735335','叶':'193532','绳':'ad7845'}
mats={}
for key,h in colors.items():
 m=bpy.data.materials.new(key)
 m.diffuse_color=[(i/255)**2.2 for i in bytes.fromhex(h)]+[1]
 m.roughness=.52 if key in '金铜' else .87
 m.metallic=.5 if key in '金铜' else 0
 m.use_nodes=True
 shader=m.node_tree.nodes.get('Principled BSDF')
 shader.inputs['Base Color'].default_value=m.diffuse_color
 shader.inputs['Roughness'].default_value=m.roughness
 shader.inputs['Metallic'].default_value=m.metallic
 mats[key]=m
buf={}
def face(m,v,f):
 vs,fs=buf.setdefault(m,([],[]))
 n=len(vs);vs.extend(v);fs.extend([[n+i for i in a] for a in f])
def rings(m,rr,n,cap=True):
 f=[]
 for j in range(len(rr)-1):
  for i in range(n):
   a=j*n+i;b=j*n+(i+1)%n;f.append([a,b,b+n,a+n])
 if cap:f.extend([list(range(n))[::-1],list(range((len(rr)-1)*n,len(rr)*n))])
 face(m,sum(rr,[]),f)
def lathe(m,x,y,z,profile,n=32,k=1):
 rings(m,[[(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n)*k,z+h) for i in range(n)] for r,h in profile],n)
def orb(m,x,y,z,w,d,h,n=16):
 lathe(m,x,y,z,[(w*cos(a),h*sin(a)) for a in [(i/8-.5)*3.137 for i in range(9)]],n,d/w)
def box(m,x,y,z,w,d,h):
 rings(m,[[(x+a*w*.5,y+b*d*.5,z+c*h*.5) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]] for c in [-1,1]],4)
def rod(m,a,b,r,e=None,n=7):
 a=V(a);b=V(b);u=(b-a).normalized();v=u.orthogonal().normalized();w=u.cross(v)
 rings(m,[[p+s*(v*cos(i*2*pi/n)+w*sin(i*2*pi/n)) for i in range(n)] for p,s in [(a,r),(b,e if e!=None else r)]],n)
def finish(name,offset):
 root=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(root)
 for key,(vs,fs) in buf.items():
  mesh=bpy.data.meshes.new(name+key);mesh.from_pydata(vs,[],fs);mesh.update()
  obj=bpy.data.objects.new(mesh.name,mesh);bpy.context.collection.objects.link(obj);obj.parent=root;mesh.materials.append(mats[key])
 root.location.x=offset;buf.clear()
# 单层四坡殿，脊角上翘，逐间斗拱与窗棂
box('石',0,0,.17,8.6,8.6,.34);box('梁',0,0,1.85,6.9,6.9,3.3)
def turn(a,x,y,z):return (x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z)
for j in range(4):
 a=j*pi/2
 def beam(m,x,y,z,w,d,h):box(m,*turn(a,x,y,z),*( (d,w) if j%2 else (w,d)),h)
 for i in range(-2,3):
  x=i*1.76
  lathe('柱',*turn(a,x,-3.56,.24),[(.21,0),(.17,2.8)],10)
  for z in [.48,2.85,3.06]:lathe('金',*turn(a,x,-3.56,z),[(.2,0),(.2,.09)],10)
  for k in range(3):beam('梁' if k%2 else '柱',x,-3.7-k*.16,3.15+k*.18,.5+.43*k,.67,.22)
  if i==2:continue
  beam('灯',x+.88,-3.46,1.96,1.24,.04,1.55)
  for k in range(7):beam('暗',x+.28+k*.2,-3.5,1.96,.056,.05,1.58)
  for z in [1.17,1.48,2.42,2.76]:beam('暗',x+.88,-3.51,z,1.28,.05,.09)
 for z in [.46,1.05,2.89,3.5]:beam('梁',0,-3.75,z,8.35,.36,.15)
 def roof(u,t):
  l=5.18-4.86*t
  return turn(a,u*l,-l,3.67+2.14*t**1.8+.94*u**4*(1-t)**3)
 for i in range(28):
  u=i/14-1
  for k in range(5):
   t=k*.2;v=[roof(u,t),roof(u+1/14,t),roof(u+1/14,t+.2),roof(u,t+.2)]
   face('瓦',v,[[0,1,2,3]])
   rod('金' if i==0 else '瓦',v[0],v[3],.106 if i==0 else .062,.1 if i==0 else .048,5)
   if not k:rod('金',v[0],v[1],.069)
 p=V(roof(-1,0));rod('金',p,p+V(turn(a,-.41,-.41,.63)),.17,.018)
 lathe('灯',p.x,p.y,p.z,[(.05,-1.07),(.16,-.96),(.16,-.68),(.06,-.58)],10)
 rod('暗',p,p-V((0,0,.68)),.022)
lathe('金',0,0,5.72,[(.56,0),(.4,.2),(.15,.27),(.28,.51),(.05,1.36)])
finish('楼',0)
# 狮面
orb('鬃',0,0,0,1.4,.76,1.37,28)
for j in range(22):
 a=j*2*pi/22;u,v=cos(a),sin(a)
 p=(u*1.24,-.42,v*1.26)
 rod('鬃',p,(1.88*u-.26*v,-.06,1.8*v+.26*u),.36,.025,10)
 orb('石',*p,.27,.28,.32)
 for k in range(10):
  def curl(t):
   r=.27*(1-.82*t);return (p[0]+r*cos(a+t*7),-.54-.17*t,p[2]+r*sin(a+t*7))
  rod('鬃',curl(k*.1),curl(k*.1+.1),.065,.048,5)
orb('石',0,-.69,.1,1.03,.67,1.08,26)
orb('暗',0,-1,-.63,.67,.41,.57)
orb('石',0,-1.19,-1,.68,.35,.22)
for s in [-1,1]:
 orb('鬃',s*.49,-1.176,.22,.4,.2,.298)
 orb('灯',s*.49,-1.34,.22,.195,.086,.094)
 rod('石',(s*.1,-1.44,.32),(s*.91,-1.1,.66),.145,.23)
 rod('金',(s*.69,-.62,.83),(s*1.28,-.38,1.65),.245,.014)
 orb('石',s*.65,-.98,-.19,.49,.41,.37)
 orb('石',s*.3,-1.4,-.16,.41,.31,.265)
 rod('金',(s*.45,-1.48,-.31),(s*.33,-1.54,-.82),.119,.014)
 orb('暗',s*.17,-1.7,.021,.078,.055,.054)
orb('鬃',0,-1.52,.045,.36,.21,.179)
orb('金',0,-1.39,.68,.103,.084,.161)
finish('狮',10)
lathe('铜',0,0,0,[(1,0),(1,.12),(.8,.44),(.68,1.63),(.52,1.9),(.15,2.05)],48)
for z,r in [(.12,1),(.27,.92),(.51,.82),(1.15,.76),(1.57,.72),(1.67,.7),(1.93,.51)]:lathe('金',0,0,z,[(r-.04,-.04),(r,0),(r-.04,.04)],48)
for i in range(20):
 a=i*pi*.1
 for z in [.7,.97,1.36]:orb('金',.76*cos(a),.76*sin(a),z,.052,.052,.052,8)
finish('钟',16)
lathe('竹',0,0,0,[(.47,0),(.31,.074),(.066,.222),(.038,.25)],64)
for i in range(76):
 a=i*pi/38
 rod('绳' if i%4 else '暗',(.47*cos(a),.47*sin(a),0),(.049*cos(a),.049*sin(a),.235),.004,.002,4)
for i in range(13):
 r=.475-i*.032;z=.51*(.475-r)
 lathe('绳' if i%3 else '暗',0,0,z,[(r,-.005),(r,.004)],64)
finish('笠',20)
p=V((0,0,0))
for i in range(9):
 q=p+V((random.uniform(-.45,.45),random.uniform(-.24,.24),.68))
 rod('梁',p,q,.27-.026*i,.244-.026*i)
 if i>1:
  for j in range(3):
   a=j*2.1+i*2.4;b=q+V((cos(a),sin(a),.21))*(10-i)*.34
   rod('梁',q,b,.1,.022)
   for k in range(4):
    c=b+V((random.uniform(-.78,.78),random.uniform(-.69,.69),random.uniform(0,.5)))
    rod('梁',b,c,.032,.01)
    for bough in range(7):
     a=random.random()*6.28;f=c+V((.65*cos(a),.57*sin(a),random.uniform(-.21,.24)))
     rod('叶',c,f,.072,.008,3)
     for l in range(5):
      t=random.uniform(.23,1);u=c.lerp(f,t);ang=a+random.uniform(-1.5,1.5)
      rod('叶',u,u+V((.32*cos(ang),.32*sin(ang),random.uniform(.05,.35))),.059,.001,3)
 p=q
finish('松',26)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'../../art/照夜.blend'),compress=True)
for obj in bpy.context.scene.objects:
 if not obj.parent:obj.location.x=0
bpy.ops.export_scene.gltf(filepath=os.path.join(out,'ridge.glb'),export_format='GLB',export_yup=True)
