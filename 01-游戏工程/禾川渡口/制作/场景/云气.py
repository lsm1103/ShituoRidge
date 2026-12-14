"""生成无缝的四通道噪声场，供天幕、流岚、瀑雾、砂石和河面共用。"""
from pathlib import Path
import numpy as np
N=512
rnd=np.random.default_rng(173511)
y,x=np.mgrid[:N,:N]/N
def interp(t):
    return t*t*t*(10+t*(-15+6*t))
def layer(s,t,ax=x,ay=y):
    X=ax*s;Y=ay*t
    ix=np.floor(X).astype('i4');iy=np.floor(Y).astype('i4')
    tx=interp(X-ix);ty=interp(Y-iy)
    a=rnd.uniform(-1,1,(s,t))
    def k(n):
        return (1-tx)*a[ix%s,(iy+n)%t]+tx*a[(ix+1)%s,(iy+n)%t]
    return k(0)*(1-ty)+k(1)*ty
def terrain(k,falloff,n,ax=x,ay=y):
    v=np.zeros((N,N))
    for i in range(n):v+=falloff**i*layer(k<<i,k<<i,ax,ay)
    return v
def range01(v,scale=.192):
    return np.clip((v-np.mean(v))*scale/np.std(v)+.5,0,1)
u=x+.024*terrain(3,.497,6)
v=y+.019*terrain(4,.535,6)
broad=terrain(5,.608,7,u,v)
fine=terrain(11,.666,6)
tendrils=terrain(8,.592,6,x+broad*.046,y+.013*fine)
res=np.dstack([range01(broad),range01(fine),range01(tendrils),range01(layer(N,N),.269)])
p=Path(__file__).resolve().parents[2]/'Hechuan/Assets/Resources/Scape/Weather.bytes'
p.write_bytes(np.rint(res*255).astype('uint8').tobytes())
print('流动噪声场',p.name,p.stat().st_size)
