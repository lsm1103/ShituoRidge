"""按 Mac 播放器的验收记录输出带声示范。使用实际画面与声音触发事件，不对场景或动作插帧。"""
import argparse,subprocess,shutil,wave
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
audio=root/'Hechuan/Assets/Resources'
fps=30
rate=48000
def read(name,source):
    with wave.open(str(source/('Foundry' if name=='Chime' else 'Sound')/(name+'.wav')),'rb') as f:
        channels=f.getnchannels()
        assert f.getsampwidth()==2
        v=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype('f4').reshape((-1,channels))/32768.
        src=f.getframerate()
    if channels==1:v=np.tile(v,(1,2))*.7071
    if src!=rate:
        x=np.arange(v.shape[0]);t=np.arange(0,len(x),src/rate)
        v=np.stack([np.interp(t,x,v[:,k]) for k in range(2)],axis=1)
    return v
def mix(cues,samples,source=audio,curtain=None):
    # 保留游戏给出的绝对电平，所有取景使用同一把尺。短片的开头与结尾稍作收声。
    v=np.zeros((samples,2),dtype='f4');clips={}
    # 连续过岭时游戏切换地图，旧地图上的单次音效跟随黑幕收声，不能在渡口重新响起。
    switch=round(rate*int(np.flatnonzero(curtain>=.9999)[0])/fps) if curtain is not None else samples
    ambient={}
    for event in cues.read_text().splitlines():
        row=event.split('\t')
        if len(row)==4:
            when,name,gain,pan=row
            ambient.setdefault(name,[]).append((float(when),float(gain),float(pan)))
            continue
        time,name,gain=row
        if name not in clips:clips[name]=read(name,source)
        c=clips[name]
        start=max(0,round(float(time)*rate))
        stop=switch if start<switch else samples
        while start<stop:
            n=min(len(c),stop-start)
            v[start:start+n]+=c[:n]*float(gain)
            start+=n
            if name!='River':break
    if curtain is not None:
        first=int(np.flatnonzero(curtain>0)[0])
        a=max(0,round((first-1)*rate/fps))
        gain=1-np.interp(np.arange(a,switch)*fps/rate,np.arange(len(curtain)),curtain)
        v[a:switch]*=gain[:,None]
    # 逐时还原场内配乐、水车和瀑布相对于听者的方位、距离与剧情音量。
    for name,curve in ambient.items():
        t,g,p=np.asarray(curve).T
        if g.max()<.0001:continue
        c=read(name,source)
        # 配乐在换图时换曲，从该曲第一次被记录的时刻起从头播放。
        begin=round(t[0]*rate) if curtain is not None else 0
        for i in range(begin,samples,len(c)):
            n=min(len(c),samples-i)
            timeline=(np.arange(n)+i)/rate
            volume=np.interp(timeline,t,g)
            pan=np.interp(timeline,t,p)
            v[i:i+n,0]+=c[:n,0]*volume*np.sqrt(1-pan)
            v[i:i+n,1]+=c[:n,1]*volume*np.sqrt(1+pan)
    v[-rate:]*=np.linspace(1,0,rate)[:,None]
    v[:1800]*=np.linspace(0,1,1800)[:,None]
    return v

def encode(directory,out):
    ff=shutil.which('ffmpeg')
    if not ff:raise RuntimeError('请先安装 FFmpeg 再合成影片。')
    frames=len(list(directory.glob('[0-9][0-9][0-9][0-9].jpg')))
    assert frames>400 and (directory/'演练.txt').exists()
    samples=round(rate*frames/fps)
    v=mix(directory/'声音时序.tsv',samples)
    peak=float(np.max(np.abs(v)))
    if peak>.98:
        raise ValueError(f'出现超出余量的瞬时声峰 {peak:.4f}，请先检查演练音量')
    with wave.open(str(directory/'合声.wav'),'wb')as f:
        f.setparams((2,2,rate,samples,'NONE',''))
        f.writeframes(np.clip(v*32767,-32767,32767).astype('<i2').tobytes())
    subprocess.run([ff,'-hide_banner','-loglevel','error','-y','-framerate',str(fps),'-i',str(directory/'%04d.jpg'),'-i',str(directory/'合声.wav'),
        '-c:v','libx264','-threads','4','-preset','medium','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','192k','-shortest',str(out)],check=True)
    print('实机示范',frames,'帧',round(frames/fps,2),'秒',out.stat().st_size,'字节')
if __name__=='__main__':
    cli=argparse.ArgumentParser(description='根据专用验收参数采集的画面、游戏内的声音事件合成短片')
    cli.add_argument('folder',type=Path,help='逐帧目录')
    cli.add_argument('mp4',type=Path,help='输出视频')
    args=cli.parse_args();encode(args.folder,args.mp4)
