"""《风入山门》配声和听泉洞大钟。独立运行，不写角色、分镜或其余音源。
工程音效单声道。游览配声在本机临时目录写入 48 千赫双声道，供 24 帧成片混音。
"""
from pathlib import Path
import sys,os
import json
import wave
import math

import numpy as np

HERE=Path(__file__).resolve().parent
RES=HERE.parents[1]/'Hechuan/Assets/Resources'
SOUND=RES/'Sound'
SCRIPT=RES/'Scape/Journey.json'
CINEMA=Path(os.environ.get('STL_FILM_TEMP','/private/tmp/stl-art'))/'风入山门.wav'
SR=48000
TAU=math.tau
STRIKE_FRAME=855
CLOCK=24


def times(duration):
    return np.arange(round(duration*SR),dtype=np.float64)/SR


def ramp(t,start,end):
    q=np.clip((t-start)/(end-start),0.,1.)
    return q*q*(3-2*q)


def env(t,attack,decay):
    return -np.expm1(-t/attack)*np.exp(-t/decay)


def band(r,n,hz,width,cut=50):
    """用随频率衰减的噪声表现物体摩擦和散射，滤掉听不见的直流与次声。"""
    f=np.fft.rfftfreq(n,1/SR)
    weight=np.exp(-.5*((f-hz)/width)**2)*np.minimum(f/cut,1)**2
    z=np.fft.irfft(np.fft.rfft(r.standard_normal(n))*weight,n=n)
    return z/max(1.e-12,float(z.std()))


def convolve(x,y):
    n=1<<(len(x)+len(y)-2).bit_length()
    return np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(y,n),n=n)[:len(x)]


def room(signal,r,length,amount):
    """先从水面和对岸木廊返回，再从不规则石壁反射。钟腹的低声留得更久。"""
    t=times(length)
    ir=(band(r,len(t),492,722,118)*np.exp(-6.44*t/length)
       +.68*band(r,len(t),1630,1617,851)*np.exp(-9.32*t/length)
       +.38*band(r,len(t),4732,2942,2811)*np.exp(-14.26*t/length))
    ir*=ramp(t,.051,.172)*ramp(t,length,length-.293)
    ir*=.612/np.sqrt(np.dot(ir,ir))
    for delay,amp in ((.037,.28),(.071,-.175),(.104,.197),(.15,.139),(.202,-.111),(.336,.075),(.498,.042)):
        ir[round((delay+r.uniform(-.005,.008))*SR)]+=amp
    return amount*convolve(signal,ir)


def normalize(signal,peak):
    return signal*(peak/max(1.e-10,float(np.max(abs(signal)))))


def bell():
    """单次木槌击钟。低频钟腹约为渡口手铃的八分之一，钟肩保留同源的 136.5 赫兹。
    多组非整倍泛音各有不同的起音、失谐与衰减。每组两侧轻微拍频来自铸壁的厚薄差。
    """
    rng=np.random.default_rng(5269)
    t=times(11.25)
    y=np.zeros_like(t)
    # 频率、强度、起音、衰减时间、两侧频差、副峰强度
    modes=(
        (68.09, .73,.029,2.368,.338,.57),
        (136.49,1.0,.0089,1.951,.692,.46),
        (177.13,.298,.012,1.538,1.122,.374),
        (205.61,.263,.015,1.607,.914,.54),
        (271.94,.512,.004,1.285,1.915,.43),
        (357.81,.151,.005,.951,2.442,.36),
        (426.15,.191,.0031,.879,2.748,.55),
        (546.23,.244,.0023,.771,2.061,.62),
        (711.94,.18,.0021,.615,4.412,.39),
        (898.21,.126,.0016,.491,5.411,.461),
        (1153.43,.104,.0012,.349,5.577,.53),
        (1466.7,.127,.0013,.291,8.938,.31),
        (1793.5,.085,.0011,.275,11.51,.44),
        (2322.4,.077,.0009,.171,12.99,.45),
        (2921.8,.058,.0008,.162,15.41,.37),
        (3624.9,.034,.0008,.117,20.84,.27),
        (4458.5,.022,.0007,.091,29.73,.41),
        (5514.2,.019,.0007,.067,36.13,.23),
        (6729.4,.012,.0006,.054,52.36,.23),
        (8426.7,.008,.0005,.036,74.13,.34),
    )
    for freq,amp,on,life,split,second in modes:
        stop=min(len(y),int(SR*life*9))
        a=t[:stop]
        ph=TAU*freq*(a+.00014*(1-np.exp(-a/.057)))+rng.uniform(.1,TAU)
        pair=np.sin(ph)+second*np.sin(ph+TAU*split*a+rng.uniform(-1.35,1.35))
        y[:stop]+=amp*pair*env(a,on,life)
    # 击点先响一声短的木质闷音，随后钟身充分振动，不另叠一次撞击。
    a=times(.504)
    tap=.428*band(rng,len(a),166,75)*env(a,.0016,.058)
    tap+=.281*band(rng,len(a),508,255)*env(a,.00085,.031)
    tap+=.207*band(rng,len(a),1124,1074,442)*env(a,.0011,.017)
    tap+=.087*band(rng,len(a),3239,2750,1692)*env(a,.00055,.012)
    y[:len(a)]+=tap
    y+=room(y,rng,4.75,.577)
    y*=ramp(t,0,.0012)*ramp(t,t[-1],t[-1]-.837)
    return normalize(y,.811)


def save(path,x):
    path.parent.mkdir(parents=True,exist_ok=True)
    if x.ndim==1:x=x[:,None]
    assert np.all(np.isfinite(x)) and float(np.max(abs(x)))<.97
    # 三角分布抖动保留钟声低电平尾音。文件头尾落在零点。
    r=np.random.default_rng(3217)
    dither=r.uniform(-.5,.5,x.shape)+r.uniform(-.5,.5,x.shape)
    y=np.rint(x*32767.+dither).astype('<i2')
    y[0]=y[-1]=0
    with wave.open(str(path),'wb') as f:
        f.setparams((x.shape[1],2,SR,0,'NONE',''))
        f.writeframes(y.tobytes())
    print(path.name, len(x)/SR,'秒',x.shape[1],'声道，峰值 %.2f 分贝，均方根 %.2f 分贝'%(
        20*np.log10(np.max(abs(x))),20*np.log10(np.std(x))),flush=True)


def read(name):
    with wave.open(str(SOUND/(name+'.wav'))) as f:
        n,c,rate=f.getnframes(),f.getnchannels(),f.getframerate()
        assert f.getsampwidth()==2 and rate==SR//2 and c in (1,2)
        return np.frombuffer(f.readframes(n),'<i2').reshape(n,c).astype('f4')/32768.


def twice(y,loop=False):
    """工程内的 24 千赫单音和环境声升到 48 千赫。奇数采样点由相邻 36 点插值。"""
    n,c=y.shape
    a=np.arange(36)-17.5
    h=np.sinc(a)*np.kaiser(36,8.6)
    h=(h/h.sum()).astype('f4')
    x=np.empty((n*2,c),dtype='f4')
    x[::2]=y
    for k in range(c):
        padded=np.pad(y[:,k],(17,18),mode='wrap' if loop else 'constant')
        x[1::2,k]=np.convolve(padded,h,mode='valid')
    return x


def journey():
    """分镜沿用行镜.py 的曲线和加减速。听者在镜头位置，面向同一个注视点。"""
    data=json.loads(SCRIPT.read_text(encoding='utf-8'))
    assert data['rate']==CLOCK
    rows=[];starts={};key=0
    for i,shot in enumerate(data['shots'],1):
        n=round(CLOCK*shot['seconds'])
        t=np.linspace(0,1,n)
        u=.48*t+.52*t*t*(3-2*t)
        w=np.stack([(1-u)**2,2*u*(1-u),u*u],axis=1)
        p=w@np.reshape(shot['path'],(3,3))
        a=w@np.reshape(shot['aim'],(3,3))-p
        right=np.c_[a[:,2],np.zeros(n),-a[:,0]]
        right/=np.maximum(1.e-6,np.linalg.norm(right,axis=1,keepdims=True))
        rows.append(np.c_[p,right,np.full(n,i),np.full(n,shot['place'])])
        starts[shot['name']]=key/CLOCK
        key+=n
    route=np.concatenate(rows)
    assert key==CLOCK*60 and starts['禾川雨巷']==43
    assert starts['九响铜钟']<=(STRIKE_FRAME-1)/CLOCK<starts['灯照归途']
    return route,starts


class Film:
    def __init__(self):
        self.route,self.at=journey()
        self.duration=len(self.route)/CLOCK
        self.samples=SR//CLOCK
        self.out=np.zeros((self.samples*len(self.route),2),'f4')
        self.rng=np.random.default_rng(184081)
        self.when=np.arange(len(self.route))/CLOCK
        self.clock=(STRIKE_FRAME-1)/CLOCK
        self.water=np.zeros(round(22*SR),'f4')

    def place(self,start,signal,level,pan=0,send=0,*,point=None):
        """有固定位置的物件随镜头转向，pan 决定最大偏移。空间反射另算。"""
        i=round(start*SR)
        n=min(len(signal),len(self.out)-i)
        if n<=0 or i<0:return
        y=signal[:n]*level
        if point is not None:
            _,side=self.source(point)
            pan=pan*self.vary(side)[i:i+n]
        self.out[i:i+n]+=y[:,None]*np.sqrt(np.stack((1-pan,1+pan),axis=-1))
        if send:
            j=i-round(self.at['铜门听水']*SR)
            n=min(n,len(self.water)-j)
            if j>=0 and n>0:self.water[j:j+n]+=send*y[:n]

    def source(self,point):
        q=np.asarray(point)-self.route[:,:3]
        d=np.linalg.norm(q,axis=1)
        return d,(q*self.route[:,3:6]).sum(1)/np.maximum(d,.01)

    def vary(self,value):
        # 切镜前后八帧软过渡，避免剪辑点出现声像骤变或水声断层。
        h=np.hanning(17)
        v=np.convolve(np.pad(value,(8,8),mode='edge'),h/h.sum(),mode='valid')
        t=np.arange(self.samples,dtype=np.float32)/self.samples
        v1=np.r_[v[1:],v[-1]].astype('f4')-v.astype('f4')
        return (v.astype('f4')[:,None]+v1[:,None]*t[None,:]).reshape(-1)

    def loop(self,name,gain,pan=0,offset=0):
        y=twice(read(name),True)
        y=np.roll(y,-round(SR*offset),axis=0)
        for channel in range(2):
            strength=self.vary(gain*np.sqrt(1+(channel*2-1)*pan))
            for i in range(0,len(self.out),len(y)):
                n=min(len(self.out)-i,len(y))
                self.out[i:i+n,channel]+=y[:n,channel%y.shape[1]]*strength[i:i+n]

    def beds(self):
        at=self.at;t=self.when
        town=self.route[:,7]
        ridge=1-town
        indoors=ridge*ramp(self.route[:,2],88.55,104.02)
        close=1-ramp(t,self.clock-1.33,self.clock-.076)*.389*ramp(t,self.clock+3.63,self.clock+.091)
        tail=ramp(t,at['回首桥上']+4.526,at['回首桥上']+.371)
        wind=.198*ridge*(1-.976*indoors)+town*(.041+.079*(1-tail))
        # 结尾离开河面时，水声缩回，近处风声重新变清。
        self.loop('Breeze',wind*close,offset=2.14)
        self.loop('River',(.072*ridge+.187*indoors+town*(.101+.238*tail))*close,.032,6.94)
        # 崖间两处跌水分别定位，到洞口后只留石壁背后的低声。
        for section,(point,near,far,level,start) in enumerate((
            ((-1.676,2.98,48.527),9,71,.236,2.72),
            ((.924,11.75,93.43),18,52,.251,6.26),
            ((40.47,8.59,146.44),9,48,.114,4.99),
            ((14.63,3.108,20.72),8,34,.122,5.17))):
            distance,side=self.source(point)
            visible=(town if section==3 else indoors if section==2 else ridge-indoors)
            gain=level*(1-ramp(distance,near,far))*visible*close
            self.loop('Cascade',gain,.676*side,start)
        d,pan=self.source((14.63,3.108,20.72))
        wheel=(1-ramp(d,8,29))*town*(.38+.62*(self.route[:,6]==12))
        self.loop('Mill',.461*wheel,.751*pan,0.)

    def droplets(self,start,duration,count,level,late=False,stone=False):
        """先接触檐木或水面，再有一小团气泡破开。相近的几滴偶尔从同一侧落下。"""
        r=self.rng
        pan=r.uniform(-.62,.62)
        for k in range(count):
            if k%3==0:pan=r.uniform(-.73,.73)
            at=start+r.uniform(.0,duration)
            t=times(.216)
            f=r.uniform(438,1447)
            phi=TAU*f*(t+r.uniform(.27,1.94)*t*t)
            y=np.sin(phi)*env(t,.0018,r.uniform(.009,.023))*(.33 if stone else .69)
            y+=.296*band(r,len(t),1426 if stone else 2504,1626,483)*env(t,.0011,.0085)
            y+=.181*band(r,len(t),377,236)*env(t,.0017,.015)
            y+=.17*np.sin(1.78*phi+.267)*env(t,.0009,.006)
            g=level*r.uniform(.36,1.21)
            self.place(at,y,g,pan,.88 if late else 0)
            if k%4==1:self.place(at+r.uniform(.063,.241),y,g*.267,pan+.024,.63 if late else 0)

    def creak(self,start,duration,pan):
        # 旧绳受力、木榫摩擦，两次轻微抖动的速度不同。
        t=times(duration)
        f=141+29*np.sin(2.7*t)-13*np.sin(t*16)+2.476*np.sin(115*t)
        p=TAU*np.cumsum(f)/SR
        q=.58*np.sin(p)+.34*np.sin(2.02*p)+.23*np.sin(3.107*p)+.13*np.sin(4.2*p)
        q+=.254*band(self.rng,len(t),583,376)
        q*=env(t,.071,duration*.216)*ramp(t,duration,duration-.109)*(.79+.28*np.sin(49.71*t))
        self.place(start,q,.062,pan)

    def details(self):
        at=self.at
        # 松下风鸟、栈桥木索、茶炉沸水。镜头游览没有人物对白和虚构脚步。
        bird=twice(read('Bird'))[:,0]
        self.place(at['松下初见']+.812,bird,.156,-.46)
        self.place(at['松亭侧影']+.311,bird,.084,.56)
        self.droplets(.518,3.94,9,.10,stone=True)
        self.creak(at['崖栈远眺']+1.328,.648,.286)
        self.creak(at['栈桥听瀑']+.591,.777,-.367)
        self.droplets(at['栈桥听瀑']+.392,4.431,24,.077)
        self.droplets(at['松亭侧影']+.301,3.461,11,.101,stone=True)
        self.droplets(at['雨过茶楼']+.136,3.687,17,.112,stone=True)
        t=times(3.7)
        steam=(.366*band(self.rng,len(t),4566,2419,1726)+.61*band(self.rng,len(t),1146,716))
        steam*=ramp(t,0,2.385)*ramp(t,3.663,3.012)*(.74+.083*np.sin(51*t)+.157*np.sin(9.136*t))
        table=(34.482,12.441,70.107)
        self.place(at['雨过茶楼']+.25,steam,.021,.91,point=table)
        # 细小的陶器相碰，区别于深处的大钟。
        for j in range(2):
            t=times(.41)
            y=sum(a*np.sin(TAU*hz*t)*env(t,.001,life) for hz,a,life in (
                (1318,1,.058),(2281,.54,.038),(3711,.41,.029),(5632,.21,.017)))
            self.place(at['雨过茶楼']+2.814+j*.183,y,.045-.024*j,.94,point=table)
        self.droplets(at['铜门听水']+.136,3.715,13,.106,late=True,stone=True)
        self.droplets(at['穿过暗河']+.282,3.697,18,.167,late=True)
        self.droplets(at['听泉洞']+.421,3.328,11,.139,late=True)
        self.droplets(at['灯照归途']+.105,3.046,11,.112,late=True)
        # 石壁返回的立体反射，不把前后两段的地域混在一起。
        start=round(at['铜门听水']*SR)
        for k in range(2):
            x=room(self.water,self.rng,3.65,.84)
            self.out[start:start+len(x),k]+=x
        self.droplets(at['禾川雨巷']+.186,3.638,14,.094,stone=True)
        self.droplets(at['水碓飞珠']+.043,3.724,28,.108)
        self.droplets(at['渡火浮金']+.165,3.415,9,.089)
        paddle=twice(read('Oar'))[:,0]
        boat=(6.315,.91,26.41)
        self.place(at['渡火浮金']+.429,paddle,.243,.95,point=boat)
        self.place(at['渡火浮金']+2.687,paddle,.129,.95,point=boat)
        self.place(at['回首桥上']+.921,bird,.069,.462)

    def music(self):
        """沿用游戏的筝、笛、低弦单音，另写一分钟薄配器，钟前后均留出完整的空拍。"""
        sys.path.insert(0,str(HERE.parent))
        from 船曲 import Ensemble
        s=Ensemble(self.duration,1559)
        for start,key,length,gain,pan in (
            (.17,-12,8.58,.161,-.072),(2.69,-5,8.119,.098,.123),
            (9.39,-2,7.693,.134,-.114),(14.282,-5,7.367,.154,.048),
            (20.889,-12,8.362,.188,-.164),(24.334,-5,6.754,.131,.049),
            (28.64,-12,5.913,.177,-.115),(42.258,-5,7.647,.162,-.16),
            (48.04,-2,6.038,.15,.121),(52.72,-12,6.894,.207,-.062),
            (54.511,-5,4.585,.154,.143)):
            s.veil(start,key,length,gain,pan)
        for start,key,gain,pan,slide in (
            (1.062,0,.222,-.257,()),(3.397,7,.141,.173,()),(5.158,10,.147,-.123,((.79,.334,2),)),
            (8.643,7,.126,.194,()),(12.817,-5,.216,-.177,()),
            (14.328,5,.173,.113,((.57,.62,2),)),(16.273,3,.162,-.157,()),(18.293,0,.194,.144,()),
            (19.425,7,.118,.193,()),(21.107,10,.162,-.131,((.412,.236,2),)),
            (23.664,-5,.209,-.247,()),(26.068,0,.231,.099,()),(28.399,3,.126,.156,()),
            (30.284,-5,.166,-.211,()),(32.16,0,.154,-.154,()),
            (43.248,0,.261,-.223,()),(44.598,7,.185,.133,()),(45.891,10,.203,-.116,((.773,.29,2),)),
            (47.761,7,.188,.132,()),(48.56,5,.158,-.144,()),(50.124,3,.163,.037,()),
            (51.352,-5,.24,-.183,()),(53.231,0,.176,.123,()),(54.299,7,.114,.17,()),
            (55.378,10,.183,-.121,((.521,.33,2),)),(57.235,0,.18,.091,())):
            s.pluck(start,key,gain,pan,slide,length=3.57 if key>0 else 4.37,soft=2)
        s.breath(6.06,7,3.338,.151,((1.827,.271,-2),),.128)
        s.breath(14.78,10,3.471,.136,((.889,.318,-3),(1.804,.217,-2)),.137)
        s.breath(28.977,5,3.572,.149,((1.831,.278,-2),(2.517,.411,-3)),.146)
        s.breath(46.792,7,3.836,.16,((1.346,.271,3),(2.765,.284,-3)),.148)
        s.breath(52.413,12,4.245,.177,((1.407,.257,-2),(2.133,.39,-3)),.171)
        track=s.room(3.89,.809)
        t=np.arange(len(track))/(SR//2)
        track*=np.where(t<39,ramp(t,34.727,32.43),ramp(t,42.4,44.8))[:,None]
        self.out+=.947*twice(track)

    def strike(self,single):
        # 击钟帧从 1 编号，镜头 855 的第一采样恰为 1708000，在此之后才有第一声木槌。
        assert round(self.clock*SR)==1708000
        start=round(self.clock*SR)
        t=np.arange(len(single))/SR
        fade=ramp(t,8.331,6.383)
        self.place(self.clock,single*fade,.478,.47,point=(30.16,14.55,144.05))
        # 右壁和左廊到达时间不同，一部分余音跟进第 43 秒的江岸。
        for k in range(2):
            echo=room(single,self.rng,5.035,.182)
            self.out[start:start+len(single),k]+=echo*fade

    def render(self,single):
        self.beds()
        self.details()
        self.music()
        self.strike(single)
        t=np.arange(len(self.out),dtype='f4')/SR
        self.out*=(ramp(t,0,.573)*ramp(t,self.duration-1/SR,self.duration-1.367))[:,None]
        # 温和压缩强音，保留古钟起音与随后十余分贝的自然起伏。
        x=np.tanh(self.out*1.104)
        out=x*1.233
        for j,shot in enumerate(json.loads(SCRIPT.read_text(encoding='utf-8'))['shots'],1):
            start=round(self.at[shot['name']]*SR)
            y=out[start:start+round(shot['seconds']*SR)]
            print('%02d %s，均方根 %.1f 分贝，峰值 %.1f 分贝'%(j,shot['name'],
                  20*np.log10(y.std()),20*np.log10(np.max(np.abs(y)))))
        return out


if __name__=='__main__':
    single=bell()
    if '--仅混音' not in sys.argv:save(SOUND/'Echo.wav',single)
    if '--仅钟声' not in sys.argv:save(CINEMA,Film().render(single))
