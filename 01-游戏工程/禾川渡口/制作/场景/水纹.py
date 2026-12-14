"""只为河面打制的斜率场，两个波段共用一张四通道数据图。无路面、砖墙或河床纹理。"""
from pathlib import Path
import numpy as np
N=512
seed=np.random.default_rng(917249)
f=np.fft.fftfreq(N)*N
kx,kz=np.meshgrid(f,f)
def field(lo,hi,turn,ratio):
    along=kx*np.cos(turn)+kz*np.sin(turn)
    across=kz*np.cos(turn)-kx*np.sin(turn)
    r2=along**2+(across*ratio)**2
    r2[0,0]=1
    # 短波略有风向，截去接近零频与小于三个像素的纹理，避免条纹和翻转。
    energy=np.exp(-(lo*lo)/r2-r2/(hi*hi))/r2**2.16
    signal=np.fft.fft2(seed.normal(size=(N,N)))*np.sqrt(energy)
    signal[0,0]=0
    slope=[]
    for k in (kx,kz):
        v=np.fft.ifft2(signal*1j*k).real
        slope.append(np.clip(.5+.172*(v-v.mean())/v.std(),0,1))
    return slope
flow=np.stack(field(5.7,42,.918,.648)+field(20.4,113,-.66,.873),2)
path=Path(__file__).resolve().parents[2]/'Hechuan/Assets/Resources/Scape/Ripples.bytes'
path.write_bytes(np.rint(255*flow).astype('u1').tobytes())
print('河面水纹',path.name,path.stat().st_size)
