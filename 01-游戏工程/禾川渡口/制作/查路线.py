"""粗筛渡口路线。按路径、静态边界、桶和桩模拟，完整的脚步、转髋和越绳由播放器复测。"""
from pathlib import Path
from math import *
import re,sys
S=(Path(__file__).resolve().parents[1]/'Hechuan/Assets/Scripts/FerryWalk.cs').read_text()
def points(section):
    t=S.split(section+'={',1)[1].split('};',1)[0]
    return [tuple(map(float,k.replace('f','').split(','))) for k in re.findall('new Vector[23][(]([^)]+)[)]',t)]
route=points('PathDown')
barriers=points('Barriers')
def clamp(x,a,b):return max(a,min(b,x))
def bank(z):return 1.48+.24*sin((z-14)*.19)-.93*clamp((11-z)/10,0,1)
def restrict(x,z):
    z=clamp(z,-1.327,31.96)
    for a,b,r in barriers:
        dx=x-a;dz=z-b
        if dx*dx+dz*dz>r*r:continue
        w=hypot(dx,dz)
        if w<.01:dx=-1;dz=0;w=1
        x=a+r*dx/w;z=b+r*dz/w
    left=-2.825+.295*cos(z*.47);right=bank(z)-.582
    if 21.276<z<27.879:right=4.133
    x=clamp(x,left,right)
    return x,z
def walk(x,z,speed=1.568,fps=20):
    dt=1/fps;vx=vz=0
    j=0
    if z>25.1:j=7 if x>=1.41 else 6
    else:
        while j<6 and z>route[j][1]-.151:j+=1
        if j==6 and x>.962 and z>23.184:j=7
    for k in range(fps*26):
        if hypot(x-route[j][0],z-route[j][1])<.279:
            if j==7:return True
            j+=1
        tx,tz=route[j]
        h=max(.005,hypot(tx-x,tz-z))
        dx=speed*(tx-x)/h-vx;dz=speed*(tz-z)/h-vz
        rate=26 if (tx-x)*vx+(tz-z)*vz<0 else 10.71
        t=min(1,rate*dt/max(.0000001,hypot(dx,dz)))
        vx+=t*dx;vz+=t*dz
        a=x+vx*dt;b=z+vz*dt
        if x>bank(z)-.56:b=clamp(b,21.29,27.866)
        x,z=restrict(a,b)
    return j,round(x,2),round(z,2)
if __name__=='__main__':
    tests=set()
    for a in range(-9,14):
        for b in range(-3,98):
            x,z=restrict(a/3,b/3);tests.add((round(x,6),round(z,6)))
    bad=[];records={}
    for p in sorted(tests):
        u=walk(*p)
        if u!=True:
            bad.append(p);records.setdefault((u[0],round(u[1],1),round(u[2],1)),p)
    print('测试起点',len(tests),'通过',len(tests)-len(bad),'卡住',len(bad))
    if records:print(list(records.items())[:14])
    if bad:sys.exit(2)
