"""按分音与衰减合成一声小铜铃，并产生两次极轻的水面回声。"""
import struct,math,wave,random
from pathlib import Path
f=Path(__file__).resolve().parents[1]/'Hechuan/Assets/Resources/Foundry/Chime.wav'
hz=44100
rng=random.Random(7409)
channels=[(546,.30,1.19),(1108,.34,.71),(1111.1,.081,1.08),(1417,.087,.62),(1776,.085,.46),(2310,.11,.37),(2893,.09,.27),(3322,.046,.24),(4581,.043,.23),(6899,.032,.087)]
out=[]
for i in range(int(hz*4.3)):
    t=i/hz
    knock=(rng.uniform(-.35,.35)+.23*math.sin(t*2*math.pi*240))*math.exp(-150*t)
    # 固定分音的累加顺序，让系统和建模软件内置的 Python 在量化时一致。
    harmonics=0.0
    for j,(freq,a,tau) in enumerate(channels):
        harmonics+=a*math.exp(-t/tau)*math.sin(math.tau*freq*t+.31*j)
    v=(knock+harmonics)*(1-math.exp(-1550*t))*min(1,max(0,(4.3-t)*8))
    if i>6260:v+=out[i-6260]*.113
    if i>9990:v+=out[i-9990]*.071
    out.append(v)
gain=27000/max(map(abs,out))
with wave.open(str(f),'wb') as w:
    w.setparams((1,2,hz,len(out),'NONE',''))
    w.writeframes(struct.pack('<%dh'%len(out),*(int(v*gain) for v in out)))
print(f.name,len(out)/hz)
