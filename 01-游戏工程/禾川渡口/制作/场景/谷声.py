"""松林、瀑流与盐坊水车。以整周期频谱合成可无缝循环的底噪，木轴起落按实际转速放样。"""
from pathlib import Path
import numpy as np,wave
OUT=Path(__file__).resolve().parents[2]/'Hechuan/Assets/Resources/Sound'
S=24000
R=np.random.default_rng(7115)
tau=2*np.pi
def tone(t,h,c):
    hz=np.fft.rfftfreq(len(t),1/S)
    taper=np.exp(-.5*((hz-h)/c)**2)*np.minimum(1,hz/95)**2
    y=np.fft.irfft(np.fft.rfft(R.normal(size=len(t)))*taper,n=len(t))
    return y/np.std(y)
def seconds(d):return np.arange(round(d*S))/S
def env(t,k,j):return np.exp(-t/j)*(1-np.exp(-t/k))
def drop(out,x,t):
    np.add.at(out,(round(t*S)+np.arange(len(x)))%len(out),x)
def save(name,y):
    n=y.ndim
    with wave.open(str(OUT/(name+'.wav')),'wb') as fp:
        fp.setparams((n,2,S,0,'NONE',''))
        fp.writeframes((y*(.827*32767)/np.max(np.abs(y))).astype('<i2').tobytes())
    print(name,len(y)/S,'秒',n,'声道')
def sway(t,n,phase=0):return np.sin(tau*t*n*S/len(t)+phase)
def wind():
    a=seconds(14)
    tree=.171*tone(a,179,86)+.084*tone(a,346,273)
    pulse=.68+.14*sway(a,2)+.163*sway(a,3,1.54)+.093*sway(a,5,4.12)
    leaf=.152*tone(a,858,516)
    def ear(k):
        b=.13*sway(a,5,3.2*k)+.116*sway(a,11,.71*k)
        y=tree*pulse+leaf*(pulse*.43+b)+(.124*tone(a,2536,1237)+.024*tone(a,6317,2916))*(pulse**2+b)
        y+=tone(a,354,7)*(.018+.019*sway(a,3,.3))
        for i in range(24):
            q=seconds(R.uniform(.173,.434))
            n=tone(q,R.uniform(1108,5188),1617)
            drop(y,n*env(q,.032,.091)*R.uniform(.051,.211),R.uniform(0,14))
        return y
    return np.stack([ear(-1),ear(1)],axis=-1)
def falls():
    t=seconds(11)
    y=.193*tone(t,134,94)+.236*tone(t,336,331)+.117*tone(t,1289,1183)+.029*tone(t,4216,2318)
    y*=.844+.072*sway(t,3,.71)+.058*sway(t,7,2.484)+.02*sway(t,31)
    for j in range(33):
        q=seconds(.82)
        splash=(tone(q,816,744)+tone(q,2226,1664)*.587)*env(q,.059,.236)
        drop(y,splash*R.uniform(.141,.292),R.uniform(0,11))
    return y
def wood():
    period=10/10.719
    t=seconds(period*10)
    y=.048*tone(t,311,209)+.034*tone(t,1725,1611)
    for j in range(10):
        at=j*period
        q=seconds(.672)
        # 叶板入水，先是低闷水声，随后甩开细流。
        hit=env(q,.013,.079)*(.31*tone(q,181,98)+.259*tone(q,657,306))
        hit+=env(q,.063,.17)*(.18*tone(q,1926,1058)+.099*tone(q,4987,2237))
        drop(y,hit*R.uniform(.741,1.368),at)
        for k in range(5):
            u=seconds(.169);hz=R.uniform(216,1574)
            drop(y,np.sin(tau*hz*(u+.82*u*u))*env(u,.003,.023)*R.uniform(.009,.123),at+R.uniform(.132,.52))
        if j in (0,3,5,9):
            w=seconds(.457)
            k=R.uniform(120,172)
            creak=w*k+np.cumsum(4.1*np.sin(43*w)+3.81*np.sin(w*92+1.11))/S
            y0=sum(.22/n*np.sin(tau*n*creak) for n in (1,2,3,5))
            drop(y,y0*env(w,.024,.12)+.117*tone(w,429,96)*env(w,.009,.071),at+.146)
    return y
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    save('Breeze',wind())
    save('Cascade',falls())
    save('Mill',wood())
