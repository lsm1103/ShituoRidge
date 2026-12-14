"""将本机逐帧操作记录与同一次游戏发出的声音事件合成连续过岭演示。"""
from pathlib import Path
from fractions import Fraction
import argparse,csv,json,sys,subprocess as sp,wave
import numpy as np
from 成片 import HERE,DEST,ROOT,GAME,frame_size,probe
sys.path.insert(0,str(HERE.parent))
from 实机短片 import mix,rate,fps

NAME='从山口到渡口'
OUT=DEST/'行路'/(NAME+'.mp4')
LAB=DEST/'测量'
W,H=2048,1152

def record(folder):
    if any(folder.glob('????.jpg')):raise ValueError('请用空目录收帧，避免两次游戏的记录混在一起。')
    if (ROOT/'Hechuan/Temp/UnityLockfile').exists():raise SystemExit('工程正在编辑或构建。')
    args=[str(GAME),'-screen-fullscreen','0','-screen-width',str(W),'-screen-height',str(H),
          '-terrain','-passage','-saveFrames','-ferryCheck',str(folder),'-logFile',str(folder/'连续行路.log')]
    sp.run(args,cwd=ROOT,check=True)

def read(folder):
    log=(folder/'演练.txt').read_text().strip()
    if not log.startswith('通过'):raise ValueError(log)
    with (folder/'行路逐帧.csv').open(encoding='utf-8-sig') as fp:
        run=list(csv.DictReader(fp))
    n=len(run)
    if n!=len(list(folder.glob('????.jpg'))):raise ValueError('画面数与操作记录不符')
    for j,r in enumerate(run):
        path=folder/f'{j:04d}.jpg'
        if int(r['帧'])!=j+1 or abs(float(r['秒'])-j/fps)>.0001 or frame_size(path)!=(W,H):
            raise ValueError(f'第 {j+1} 帧的编号、时刻或画幅不符')
    presses=[int(r['帧']) for r in run if r['交互键']=='1']
    lamps=[int(s['帧']) for r,s in zip(run,run[1:]) if s['已亮灯']!=r['已亮灯']]
    curtain=np.array([float(r['幕布']) for r in run])
    switch=np.flatnonzero(curtain>=.9999)
    labels=[r['动作'] for r in run]
    if (len(presses)!=5 or [run[i-1]['已亮灯'] for i in lamps]!=list('12345678')
        or not len(switch) or (np.diff(switch)!=1).any() or labels[0]!='山口' or labels[-1]!='余音'
        or float(run[-1]['船纵深'])<=50):raise ValueError('交互、灯序、幕布或通关条件不符')
    change=np.diff(curtain)
    closing=np.flatnonzero(change>.0001)+1
    opening=np.flatnonzero(change<-.0001)+1
    if (len(closing)<6 or len(opening)<8 or closing[-1]>switch[0] or opening[0]<=switch[-1]
        or abs(change).max()>.167 or curtain[0]!=0 or curtain[-1]!=0):
        raise ValueError('转场的合幕或揭幕跳过了中间画面')
    chapters=[(1,'松下起步'),(lamps[0],'随灯入洞'),(presses[1],'叩响山钟'),
              (labels.index('沿街')+1,'禾川沿街'),(labels.index('交谈')+1,'船边回首'),
              (presses[-1],'摇铃送船'),(labels.index('余音')+1,'余音')]
    if any(a[0]>=b[0] for a,b in zip(chapters,chapters[1:])):raise ValueError('过岭章节顺序有误')
    cues=[row.split('\t') for row in (folder/'声音时序.tsv').read_text().splitlines()]
    # 每帧有两步，前后两个子步触发的音效都归到这一画面。八盏引灯也使用手铃音色。
    bells=[(int(float(row[0])*fps+.001)+1,row[1]) for row in cues if len(row)==3 and row[1] in ('Echo','Chime')]
    nearby=[f for f,sound in bells if sound=='Chime' and f<presses[-1]]
    if len(nearby)!=len(lamps) or any(abs(x-y)>1 for x,y in zip(nearby,lamps)):
        raise ValueError(f'引灯与沿路铃声没有对上 {lamps} {nearby}')
    hits=[(f,sound) for f,sound in bells if sound=='Echo' or f>=presses[-1]]
    if (len(hits)!=2 or hits[0][1]!='Echo' or hits[1][1]!='Chime' or abs(hits[0][0]-presses[1])>1
        or abs(hits[1][0]-presses[-1]-.868*fps)>1):raise ValueError(f'山钟或手铃时刻不符 {hits}')
    if {row[1] for row in cues if len(row)==4}!={'Breeze','Mist','Wharf','Mill','River','Cascade'}:
        raise ValueError('环境声音记录不全')
    lines=[NAME+' · 连续行路','',log,
        f'运行版以每秒 60 步更新人物和剧情，每两步取一张实际画面，合为每秒 {fps} 帧。保留界面、脚步、等铃、换景和结尾。从第一帧到最后一帧共 {n/fps:.3f} 秒。',
        '录制脚本调用与 E 键相同的交互动作。只发出五次交互和上山时的快走，使用正常行走、寻路、碰撞、叩钟和过桥逻辑。每帧编号从 1 开始。',
        '按下交互键的帧为 '+'、'.join(map(str,presses))+'。依次上山、叩钟、去渡口、走向阿衡、摇手铃。',
        '八盏引灯第一次亮起的帧为 '+'、'.join(map(str,lamps))+'。',
        f'山钟在第 {hits[0][0]} 帧触发，手铃在第 {hits[1][0]} 帧触发。声音按同一次游戏的事件、音量与声像重混，使用原始音频。转场中幕布完全遮住画面为第 {switch[0]+1} 至 {switch[-1]+1} 帧。',
        f'合幕 {len(closing)} 步、揭幕 {len(opening)} 步。相邻两帧不透明度最大变化 {abs(change).max():.4f}，满值为 1。场景装入的耗时不计入揭幕。',
        f'片尾船的纵深为 {float(run[-1]["船纵深"]):.3f} 米。原始动作和视点见《行路逐帧.csv》。','','片内章节']
    markers=[';FFMETADATA1','title=第九声 · '+NAME]
    for (a,title),(b,_) in zip(chapters,chapters[1:]+[(n+1,'')]):
        lines.append(f'{title}　{(a-1)/fps:06.2f} 秒　第 {a} 帧')
        markers+=['[CHAPTER]',f'TIMEBASE=1/{fps}',f'START={a-1}',f'END={b-1}','title='+title]
    (folder/'章节.txt').write_text('\n'.join(markers)+'\n')
    print(log,flush=True)
    return run,curtain,lines,chapters

def mux(folder,n,curtain,temp):
    audio=mix(folder/'声音时序.tsv',round(n*rate/fps),curtain=curtain)
    peak=float(abs(audio).max())
    if not (0.005<peak<=.98):raise ValueError(f'混音峰值 {peak:.5f}，需要复听音量')
    with wave.open(str(folder/'行路合声.wav'),'wb') as w:
        w.setparams((2,2,rate,len(audio),'NONE',''))
        w.writeframes((audio*32767).astype('<i2').tobytes())
    print('混音预检通过，峰值',round(peak,4),flush=True)
    vf='scale=iw:ih:in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p'
    sp.run(['ffmpeg','-nostdin','-loglevel','error','-xerror','-y','-filter_threads','1','-threads','1',
         '-framerate',str(fps),'-start_number','0','-i',str(folder/'%04d.jpg'),'-i',str(folder/'行路合声.wav'),
         '-f','ffmetadata','-i',str(folder/'章节.txt'),'-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2',
         '-frames:v',str(n),'-vf',vf,'-c:v','libx264','-threads','3','-preset','medium','-crf','17','-pix_fmt','yuv420p',
         '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-force_key_frames','chapters',
         '-c:a','aac','-b:a','224k','-movflags','+faststart',str(temp)],check=True)

def audit(movie,run,curtain,lines,expected):
    n=len(run)
    streams=probe(movie)
    v=next(x for x in streams if x['codec_type']=='video')
    a=next(x for x in streams if x['codec_type']=='audio')
    if (v['codec_name']!='h264' or (v['width'],v['height'])!=(W,H) or int(v['nb_frames'])!=n
        or Fraction(v['avg_frame_rate'])!=fps or abs(float(v['duration'])-n/fps)>.001
        or a['channels']!=2 or int(a['sample_rate'])!=rate or abs(float(a['duration'])-n/fps)>.03):
        raise ValueError('音画规格异常')
    chapters=json.loads(sp.check_output(['ffprobe','-v','error','-show_chapters','-of','json',str(movie)]))['chapters']
    if len(chapters)!=len(expected) or len(expected)!=7:raise ValueError('缺少章节')
    delta=0.
    for i,((frame,name),chapter) in enumerate(zip(expected,chapters)):
        stop=expected[i+1][0]-1 if i+1<len(expected) else n
        if chapter['tags']['title']!=name:raise ValueError(f'第 {i+1} 章名称不符')
        delta=max(delta,abs(float(chapter['start_time'])-(frame-1)/fps),abs(float(chapter['end_time'])-stop/fps))
    if delta>.00101:raise ValueError('章节时间与实机动作相差超过 1 毫秒')
    decoder=['ffmpeg','-v','error','-xerror','-threads','2','-filter_threads','1','-i',str(movie)]
    pixels=sp.check_output([*decoder,'-an','-vf','scale=160:90:flags=area,format=gray','-threads','1','-f','rawvideo','-'])
    y=np.frombuffer(pixels,np.uint8).reshape(n,-1)
    luma=y.mean(axis=1)
    steps=np.empty(n);steps[0]=0
    for j in range(1,n):steps[j]=np.abs(y[j].astype(np.int16)-y[j-1]).mean()
    mask=np.array([r['转场']=='0' for r in run])
    if (luma[mask]<4).any():raise ValueError('转场外出现近黑画面')
    mac=np.flatnonzero(mask[1:]&mask[:-1])+1
    quiet=mac[steps[mac]==0]
    high=mac[np.argsort(-steps[mac])[:7]]
    waveforms=sp.check_output([*decoder,'-vn','-map','0:a:0','-f','f32le','-'])
    sound=np.frombuffer(waveforms,dtype='<f4').reshape(-1,2)
    if abs(len(sound)-n*rate/fps)>1024 or not np.isfinite(sound).all():raise ValueError('声音长度或样本异常')
    rms=np.sqrt(np.mean(sound**2,axis=0))
    if np.any(rms<.001) or float(np.max(np.abs(sound)))>=1:raise ValueError('请复查压片后的音量')
    lines.extend(['','成片复核',
        f'顺序解码 {n} 帧。H.264，{W} × {H}，每秒 {fps} 帧。七个章节。双声道 AAC，{rate} 赫兹。',
        f'从成片中复读七章名称和起止时间，较实录的最大偏差为 {delta*1000:.3f} 毫秒。',
        f'解码后左右均方根振幅 {rms[0]:.5f}、{rms[1]:.5f}，峰值 {float(np.max(np.abs(sound))):.5f}。',
        '将每帧缩小至 160 × 90 取亮度，在转场以外的相邻帧之间检查变化。最低均值 %.2f（0 至 255），亮度采样完全相同的相邻帧 %d 对。'%(luma[mask].min(),len(quiet)),
        '转场外平均变化较大的七个位置列出较晚的一帧，供返回原画面查看。'])
    fade=np.flatnonzero([r['转场']=='1' for r in run])
    frames=range(max(0,fade[0]-1),min(n,fade[-1]+2))
    levels=luma[list(frames)]
    # 对成片再检查一遍，防止只改变了内部变量或取到了切图前的缓存。
    if np.count_nonzero(np.diff(levels)<-1)<4 or np.count_nonzero(np.diff(levels)>1)<5:
        raise ValueError('画面中未看到完整转场，请核对读屏时间')
    lines.append('第 %s 至 %s 帧转场实测亮度均值为 '%(frames[0]+1,frames[-1]+1)+'、'.join(f'{x:.1f}' for x in levels)+'。')
    for i in high:lines.append(f'第 {i+1} 帧　{run[i]["动作"]}　亮度变化均值 {steps[i]:.2f}')
    lines.extend(['','检查上山与沿街状态内的连续画面，包含沿街起步前的停留。候钟可能包含迈向钟台的最后几步。状态时长不等于步行时长。'])
    for name in ('上山','沿街'):
        walked=np.array([row['动作']==name for row in run])
        indices=np.flatnonzero(walked[1:]&walked[:-1])+1
        if len(indices)<2:raise ValueError('没有连续行走镜头')
        p=indices[np.argmax(steps[indices])]
        lines.append(f'{name}共 {len(indices)} 对。亮度逐像素相邻差的均值在第 {p+1} 帧最大，为 {steps[p]:.2f}。')
    print('\n'.join(lines[-12:]),flush=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('目录',type=Path,help='本次取景的临时目录')
    opts=ap.add_mutually_exclusive_group()
    opts.add_argument('--只录制',action='store_true')
    opts.add_argument('--只合片',action='store_true')
    opts.add_argument('--复核',action='store_true',help='只重查已生成的影片及操作记录')
    opt=ap.parse_args()
    folder=opt.目录.resolve()
    folder.mkdir(parents=True,exist_ok=True)
    if not (opt.只合片 or opt.复核):record(folder)
    run,curtain,lines,chapters=read(folder)
    if opt.只录制:return
    path=OUT if opt.复核 else OUT.with_name('.合片中-'+OUT.name)
    if not opt.复核:
        OUT.parent.mkdir(exist_ok=True,parents=True)
        mux(folder,len(run),curtain,path)
    audit(path,run,curtain,lines,chapters)
    if not opt.复核:
        path.replace(OUT)
        LAB.mkdir(exist_ok=True,parents=True)
        (LAB/'行路逐帧.csv').write_bytes((folder/'行路逐帧.csv').read_bytes())
        (LAB/'连续行路.txt').write_text('\n'.join(lines)+'\n')
        print('已收片',OUT.name,OUT.stat().st_size,'字节')

if __name__=='__main__':main()
