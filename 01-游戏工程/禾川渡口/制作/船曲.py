"""《第九声》原创配乐。以铜铃 546 赫兹的低两个八度为基音。只需 NumPy。"""
from pathlib import Path
import math
import wave
import numpy as np

SR=24000
TAU=2*math.pi
BASE=546/4
def tvec(d):
    return np.arange(round(d*SR),dtype=float)/SR

def ease(t,start,end):
    a=np.clip((t-start)/(end-start),0,1)
    return a*a*(3-2*a)

def window(t,attack,release):
    return ease(t,0,attack)*ease(t,t[-1],t[-1]-release)

def filtered(rng,n,center,width,low=35):
    f=np.fft.rfftfreq(n,1/SR)
    weights=np.exp(-.5*((f-center)/width)**2)*np.minimum(1,f/low)**2
    v=np.fft.irfft(np.fft.rfft(rng.standard_normal(n))*weights,n=n)
    return v/max(1e-9,np.std(v))

def write_pcm(dest,x,peak,loop=False):
    x=np.array(x,dtype=float)
    if x.ndim==1:x=x[:,None]
    x-=np.mean(x,axis=0)
    if not loop:
        n=min(86,len(x)//8)
        x[:n]*=np.linspace(0,1,n)[:,None]
        x[-n:]*=np.linspace(1,0,n)[:,None]
    x*=peak/max(np.max(np.abs(x)),.0001)
    assert np.all(np.isfinite(x)) and np.max(np.abs(x))<.99
    with wave.open(str(dest),'wb') as f:
        f.setparams((x.shape[1],2,SR,0,'NONE',''))
        f.writeframes(np.rint(x*32767).astype('<i2').tobytes())
    print(dest.stem,round(len(x)/SR,2),'秒，电平',round(float(10*np.log10(np.mean(x*x))),1),'分贝')

def conv(y,ir):
    n=1<<(len(y)+len(ir)-1).bit_length()
    return np.fft.irfft(np.fft.rfft(y,n)*np.fft.rfft(ir,n),n)[:len(y)]


SAMPLES=Path(__file__).resolve().parent/'音源'
def perform(name,root,hz,offset=0):
    # 只在离线制曲时读取预先裁好的单音。音高以录音实测值为准。
    with wave.open(str(SAMPLES/(name+'.wav')),'rb') as f:
        assert f.getnchannels()==1 and f.getframerate()==SR and f.getsampwidth()==2
        samples=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float)
    samples/=np.max(abs(samples))
    x=np.cumsum(hz/root)+offset*SR
    return np.interp(x,np.arange(len(samples)),samples,left=0,right=0)

class Ensemble:
    def __init__(self,length,seed):
        self.r=np.random.default_rng(seed)
        self.audio=np.zeros((round(length*SR),2))
        self.send=np.zeros(len(self.audio))

    def place(self,start,y,level,pan,send):
        i=round(start*SR)
        n=min(len(y),len(self.audio)-i)
        if n<=0:return
        a=y[:n]*level
        self.audio[i:i+n]+=a[:,None]*np.sqrt([1-pan,1+pan])
        self.send[i:i+n]+=a*send

    def pluck(self,start,key,gain=1,pan=-.23,slide=(),length=4.4,soft=1,position=.108):
        # 手指触弦位置决定泛音结构。上下滑音同时改变余弦张力和擦弦声。
        r=self.r
        t=tvec(length)
        f=BASE*2**(key/12)
        cents=(7.4*np.exp(-t/.042)+1.85*np.exp(-t/.5)+r.uniform(-2,2)
               +ease(t,.25,.9)*3.7*np.sin(TAU*(4.13*t+.104*np.sin(t*2.34))))
        rub=t*0
        for at,dur,interval in slide:
            cents+=100*interval*ease(t,at,at+.56*dur)
            rub+=np.sin(np.pi*ease(t,at,at+dur))**2
        phase=TAU*np.cumsum(f*2**(cents/1200))/SR
        pick=position+r.uniform(-.021,.021)
        a=t*0
        for n in range(1,min(26,int(9000/f))):
            amp=math.sin(np.pi*n*pick)/n**(1.06+.078*soft)
            freq=f*n
            body=.64+.52*math.exp(-((freq-398)/137)**2)+.42*math.exp(-((freq-936)/273)**2)+.42*math.exp(-((freq-2077)/644)**2)
            decay=.45+.288*n+.015*n*n+.007*(key+5)
            ph=phase*n*(1+.000024*n*n)
            a+=amp*body*np.exp(-decay*t)*(.7*np.sin(ph)+.3*np.sin(ph+.54+TAU*.25*n*t))
        picknoise=filtered(r,len(t),1700,1002,415)
        body=filtered(r,len(t),291,69)
        a+=.056*picknoise*np.exp(-t/.016)+.082*body*np.exp(-t/.041)
        if slide:a+=.0065*rub*picknoise*np.exp(-.54*t)
        a*=window(t,.001+.0019*soft,min(.55,length*.3))
        a=np.tanh(a*1.36)
        if key<=2:name,root='筝Cs2',139.31
        elif key<10:name,root='筝Gs2',208.2
        elif key<15:name,root='筝Cs3',283.17
        else:name,root='筝Fs3',368.16
        take=perform(name,root,f*2**(cents/1200))
        take*=window(t,.0008,min(length*.29,.91))
        # 保留实琴的触弦与木面杂音，在低音侧补上建模琴弦的余韵。
        take*=.617+.383*ease(t,.002,.099)
        self.place(start,.776*take+.221*a,gain,pan,1.113)

    def breath(self,start,key,duration,gain,turns=(),pan=.17):
        # 气柱轻微偏低，进入长音后才起揉音，保留换气的空白。
        t=tvec(duration)
        key+=12
        r=self.r
        phase0=r.uniform(.0,TAU)
        env=window(t,min(.157,duration*.145),min(.48,duration*.33))
        env*=.92+.062*np.sin(t*4.9+phase0)+.034*np.sin(12.9*t+1.03)
        wobble=np.sin(TAU*(4.62*t+.112*np.sin(3.069*t))+phase0)
        cents=-21*np.exp(-t/.086)-9*(1-env)+wobble*ease(t,.19,.87)*4.5
        cents+=1.54*np.sin(34*t)+.93*np.sin(19.7*t)
        flutter=filtered(r,len(t),16,22,8)
        cents+=1.64*flutter
        for at,width,step in turns:
            cents+=100*step*ease(t,at,at+width*.29)
            env*=1-.39*np.sin(np.pi*ease(t,at-.058,at+width*.29+.059))
        phase=TAU*np.cumsum(BASE*2**((key+cents/100)/12))/SR
        y=(np.sin(phase)+.192*env*np.sin(2*phase+.36)+.084*np.sin(3*phase+1.43)
            +.022*env**2*np.sin(4*phase+.26)+.012*np.sin(5*phase-.38))
        y+=.099*filtered(r,len(t),934,688,352)+.023*filtered(r,len(t),3660,1316,2000)
        y+=.15*filtered(r,len(t),BASE*2**(key/12),58,220)*np.exp(-t/.282)
        y*=env*(1+.024*flutter+.012*wobble)
        real=perform('笛A3',441.3,BASE*2**((key+cents/100)/12))
        self.place(start,.61*real*env+.052*y,gain*.84,pan,1.24)

    def veil(self,start,key,duration,gain,pan=0):
        # 稍错开的弦群在低音区拉出弓速起伏，避免整段不变的持续音。
        t=tvec(duration);r=self.r
        f=BASE*2**(key/12)
        for detune in [-5.3,-.65,3.24,6.39]:
            phi=r.uniform(0,TAU)
            bend=detune+2.73*np.sin(6.3*t+phi)+1.56*np.sin(15.18*t+phi)
            ph=TAU*np.cumsum(f*2**(bend/1200))/SR
            y=t*0
            for i,a in enumerate([.51,.47,.18,.096,.065,.038,.016],1):
                y+=a*np.sin(ph*i+r.uniform(0,TAU))
            amp=window(t,min(duration*.47,2.4),min(duration*.49,2.68))
            amp*=.865+.102*np.sin(2.19*t+phi)+.033*np.sin(4.26*t+phi*.85)
            self.place(start,amp*y,gain*.103,pan+.06*detune,1.05)
        if key<=-5:
            # 低弦在原录音自然渐强的区间进入，尾段交给余音。
            arc=perform('弦C1',65.41,np.full(len(t),f),.39)
            self.place(start,window(t,1.03,1.78)*arc,gain*.382,pan,.934)

    def room(self,rt,depth):
        # 两侧独立的早期反射，尾声随高频和反射次数自然衰减。
        t=tvec(rt)
        for k in range(2):
            early=t*0
            for which,delay in enumerate([.031,.059,.092,.161,.259,.373]):
                index=round((delay+self.r.uniform(.0,.017))*SR)
                early[index]=(.385 if which%2==0 else -.289)*np.exp(-delay*5.2)
            ir=filtered(self.r,len(t),670,1564,149)*np.exp(-6.53*t/rt)
            ir+=filtered(self.r,len(t),2150,2401,845)*np.exp(-12.88*t/rt)*.44
            ir*=ease(t,.036,.103)*ease(t,rt,rt-.258)
            ir/=np.sqrt(np.sum(ir**2))
            air=conv(self.send,ir*.318+early*.714)
            self.audio[:,k]+=air*depth
        return self.audio

    def finish(self,path,rt,depth,peak):
        x=self.room(rt,depth)
        t=np.arange(len(x))/SR
        x*=window(t,.16,1.59)[:,None]
        # 轻微软限幅，长音和拨弦的距离仍可辨认。
        x=np.tanh(x*.98)
        write_pcm(path,x,peak)

def mist(path):
    song=Ensemble(57,721)
    song.veil(.48,-12,10.15,.168)
    song.veil(2.18,-5,7.8,.164,.12)
    song.pluck(1.57,-5,.265,length=5.34)
    song.pluck(4.41,0,.14,.12)
    song.breath(8.09,12,3.72,.286,((1.69,.18,-2),(2.42,.15,-3)),.16)
    song.pluck(13.39,0,.286,-.27,((.61,.326,2),(.984,.529,-2)))
    song.veil(16.96,-2,8.4,.18,-.11)
    song.pluck(21.5,5,.145,.2)
    song.pluck(22.93,10,.125,.01)
    song.veil(27.441,-5,7.36,.205)
    song.breath(28.32,7,3.238,.26,((.62,.169,3),(2.04,.326,-3)),.21)
    song.breath(32.07,5,2.349,.17,((1.31,.19,-2),),.24)
    song.veil(35.94,-12,10.77,.195)
    song.pluck(38.6,-12,.27,-.254)
    song.pluck(40.672,-5,.183,.21)
    song.pluck(43.094,0,.258,-.21,((.351,.32,3),(.98,.51,-3)))
    song.breath(47.318,12,3.93,.206,((1.407,.22,-5),),.22)
    song.finish(path,4.65,.84,.68)

def wharf(path):
    song=Ensemble(44,2117)
    song.pluck(1.334,0,.47)
    song.pluck(3.49,7,.355,.122)
    song.pluck(4.679,10,.317,-.142,((.57,.36,2),))
    song.veil(4.04,-5,6.16,.087)
    song.pluck(8.357,5,.269,.28)
    song.pluck(9.107,3,.254,-.18)
    song.pluck(13.27,0,.28,.098)
    song.veil(16.76,-2,7.635,.116)
    song.breath(19.444,12,2.91,.212,((1.39,.237,-2),),.26)
    song.pluck(24.14,-2,.408,-.26)
    song.pluck(26.14,5,.26,.013)
    song.pluck(26.752,10,.218,-.18)
    song.pluck(30.82,7,.316,.25,((.47,.32,-2),(.89,.21,2)))
    song.pluck(33.368,3,.195)
    song.veil(34.15,-12,6.3,.134)
    song.pluck(36.91,0,.304,.006)
    song.finish(path,2.85,.754,.76)

def parting(path):
    song=Ensemble(14.23,544)
    # 开船后先听约一秒水声，再接渡口开头的三个音。铜铃响在开船前约一点三秒。
    song.veil(.51,-12,7.1,.168,-.16)
    song.veil(.95,-5,5.9,.130,.04)
    song.pluck(.947,0,.525,-.21)
    song.pluck(1.891,7,.497,.11)
    song.pluck(2.565,19,.154,.04,length=1.437)
    song.pluck(2.738,10,.413,-.147,((.473,.32,2),))
    song.breath(3.934,12,3.181,.559,((.42,.159,3),(1.09,.314,-3),(2.02,.163,-2)),.19)
    song.pluck(4.695,10,.147,.169,length=2.1)
    song.pluck(4.78,3,.293,-.257)
    song.veil(4.99,-2,6.48,.221)
    song.pluck(6.675,-2,.376,.097)
    song.breath(7.32,7,3.75,.514,((.872,.168,3),(1.63,.27,-5),(2.76,.247,-2)),.154)
    song.pluck(8.271,5,.322,-.16)
    song.veil(8.77,-5,4.73,.21,-.056)
    song.pluck(10.55,0,.406,-.246,((.55,.278,2),(.975,.579,-2)))
    song.pluck(11.338,7,.22,.072,length=2.5)
    song.pluck(11.46,19,.182,.21,length=2.7)
    song.finish(path,3.493,.708,.75)

def score(root):
    root.mkdir(parents=True,exist_ok=True)
    mist(root/'Mist.wav')
    wharf(root/'Wharf.wav')
    parting(root/'Return.wav')

if __name__=='__main__':
    score(Path(__file__).resolve().parents[1]/'Hechuan/Assets/Resources/Sound')
