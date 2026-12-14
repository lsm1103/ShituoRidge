"""禾川的水、桨和布鞋。只生成声音，不触碰场景和人物。"""
from pathlib import Path
import numpy as np
from 船曲 import SR,TAU,tvec,filtered,ease,write_pcm,score

OUT=Path(__file__).resolve().parents[1]/'Hechuan/Assets/Resources/Sound'

def hit(t,attack,decay):
    return -np.expm1(-t/attack)*np.exp(-t/decay)*ease(t,t[-1],.82*t[-1])

def mix(x,y,seconds):
    i=round(seconds*SR)%len(x)
    n=min(len(x)-i,len(y))
    x[i:i+n]+=y[:n]
    if n<len(y):x[:len(y)-n]+=y[n:]

def water(r,n,at,gain):
    # 每一小团水花都由几种大小不同的气泡构成，偶尔有气泡破裂的滑音。
    t=tvec(r.uniform(.02,.129))
    f=r.uniform(371,887) if r.random()<.51 else r.uniform(918,2275)
    dur=r.uniform(.002,.008)*(850/f)**.27
    phi=TAU*f*(t+r.uniform(-.66,1.91)*t*t)+r.uniform(0,TAU)
    y=np.sin(phi)+.18*np.sin(2*phi+.78)
    mix(n,y*hit(t,.0009,dur)*gain*.382,at)

def bank(r):
    t=tvec(22)
    swell=.67+.16*np.sin(TAU*5*t/22)+.11*np.sin(TAU*9*t/22+.42)
    base=filtered(r,len(t),202,168,72)*.082+filtered(r,len(t),562,403,97)*.046
    def ear():
        y=base*swell+.030*filtered(r,len(t),1674,1272,475)*swell
        y+=.033*filtered(r,len(t),289,256,95)
        for _ in range(25):
            at=r.uniform(0,t[-1])
            q=tvec(r.uniform(.56,1.7))
            transient=filtered(r,len(q),544,392,170)*.67+filtered(r,len(q),1139,719,655)*.33
            mix(y,transient*hit(q,.081,r.uniform(.122,.35))*r.uniform(.087,.226),at)
            for _ in range(r.integers(6,23)):water(r,y,at+r.uniform(.11,.456),r.uniform(.033,.243))
        return y
    return np.stack([ear(),ear()],axis=-1)

def stroke(r):
    # 船边木桨入水，推水后几滴水落回河面。不使用连续不断的低频音高。
    q=tvec(2.98)
    n=lambda f,w:filtered(r,len(q),f,w,91)
    x=(n(169,72)*.17+n(332,132)*.114)*hit(q,.005,.054)
    x+=.177*n(196,126)*hit(q,.059,.417)+.227*n(713,476)*hit(q,.151,.333)
    x+=.117*n(1663,1134)*hit(q,.089,.313)
    for start,vol in [(.066,.161),(.243,.096),(.341,.084),(.679,.062),(.753,.031),(1.273,.015)]:
        a=tvec(.8)
        y=.77*filtered(r,len(a),666,482)+.23*filtered(r,len(a),2613,1581)
        mix(x,y*hit(a,.032,.162)*vol,start)
        for _ in range(59):
            d=r.uniform(.014,.311)
            water(r,x,start+d,r.uniform(.026,vol*1.88))
    return x

def foot(r,wood):
    # 鞋跟落下、脚掌压住，再到鞋边擦过地面，保留三个落点的时间差。
    t=tvec(.382)
    h=r.uniform(.91,1.08)
    n=lambda f,w:filtered(r,len(t),f*h,w,61)
    x=(.284*n(158,62)+.232*n(419,208))*hit(t,.005,.039)
    x+=.082*n(1357,846)*hit(t,.004,.029)
    if wood:
        for f,a in [(137,.225),(287,.136),(535,.055)]:
            x+=np.sin(TAU*f*h*t)*hit(t,.002,.071)*a
    else:
        x+=n(1035,646)*.12*hit(t,.01,.035)
        for _ in range(14):
            s=tvec(.017)
            mix(x,r.normal(size=len(s))*hit(s,.001,.0029)*r.uniform(.016,.06),r.uniform(.01,.087))
    rub=n(710,536)*.14+n(2367,1161)*.039
    mix(x,rub*hit(t,.014,.049),r.uniform(.042,.082))
    return x

def thrush(r):
    t=tvec(3.05)
    song=t*0
    for at,hz,end,duration,lift,gain in [
        (.16,1716,1480,.169,312,.77),(.452,1623,1740,.116,-88,.366),
        (.924,1441,1711,.212,137,.52),(1.16,1799,1533,.136,79,.349)]:
        s=tvec(duration)
        freq=hz+(end-hz)*s/duration+lift*np.sin(s*3.14/duration)+18*np.sin(s*161)
        a=TAU*np.cumsum(freq)/SR
        v=(np.sin(a)+.064*np.sin(2*a+.1)+r.normal(size=len(a))*.023)*np.sin(np.pi*s/duration)**1.37
        mix(song,v*gain,at);mix(song,v*.16*gain,at+.128);mix(song,v*.067*gain,at+.216)
    return song

def effects(folder):
    folder.mkdir(parents=True,exist_ok=True)
    r=np.random.default_rng(888)
    write_pcm(folder/'River.wav',bank(r),.724,loop=True)
    for j in range(8):
        write_pcm(folder/f'Step{j}.wav',foot(r,j%4>=2),[.658,.716,.69,.659,.629,.66,.71,.681][j])
    write_pcm(folder/'Oar.wav',stroke(r),.727)
    write_pcm(folder/'Bird.wav',thrush(r),.504)

if __name__=='__main__':
    effects(OUT)
    score(OUT)
