"""用同一时序生成三维逐帧画面、录制运行版、合成并复查影片。具体用法见制作说明。"""
from pathlib import Path
import os, sys, argparse, json, shutil, subprocess as sp
from fractions import Fraction

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEST = ROOT/'实机记录/入岭听泉'
SCAPE = ROOT/'Hechuan/Assets/Resources/Scape'
BLENDER = Path(os.environ.get('BLENDER','/Applications/Blender.app/Contents/MacOS/Blender'))
GAME = ROOT/'运行版本/Hechuan.app/Contents/MacOS/Hechuan'
ROUTE = json.loads((SCAPE/'Journey.json').read_text())
RATE = ROUTE['rate']
PLAN = []
TOTAL = 0
for i,shot in enumerate(ROUTE['shots'],1):
    n = round(shot['seconds']*RATE)
    PLAN.append({**shot, 'label':f"{i:02d}-"+shot['name'],'first':TOTAL+1,'last':TOTAL+n,'mid':TOTAL+1+n//2})
    TOTAL += n
FILES = {'灰模':'山门到禾川-灰模.mp4','终渲':'入岭听泉-终渲.mp4','实机':'入岭听泉-实机.mp4','别景实机':'入岭听泉-别景实机.mp4'}
CACHE = {'灰模':'greyFinal','终渲':'animLit','实机':'movieGame','别景实机':'movieSide'}
WIDTH = {'灰模':1280,'终渲':2048,'实机':2560,'别景实机':2560,'定景':2560,'别景':2560,'别景灰模':1280}
STILL = {'定景':'终渲','别景':'别景','别景灰模':'别景灰模'}

def run(*args,**opts):
    sp.run([str(a) for a in args],cwd=ROOT,check=True,**opts)

def probe(path):
    raw = sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)])
    return json.loads(raw)['streams']

def check(path,width,audio):
    streams=probe(path)
    v=next(s for s in streams if s['codec_type']=='video')
    a=next((s for s in streams if s['codec_type']=='audio'),None)
    if not (v['codec_name']=='h264' and v['width']==width and v['height']==round(width*9/16)
            and Fraction(v['avg_frame_rate'])==RATE and int(v['nb_frames'])==TOTAL
            and abs(float(v['duration'])-TOTAL/RATE)<.001):
        raise ValueError(f'{path} 视频规格有误')
    if bool(a)!=audio or (a and not (a['channels']==2 and int(a['sample_rate'])==48000
                         and abs(float(a['duration'])-TOTAL/RATE)<.027)):
        raise ValueError(f'{path} 声道或时长有误')
    return v,a

def render(stage,folder,width,opt):
    # Blender 对每个新帧先写隐藏的临时文件。重启默认只接上完整画面之后的帧。
    if stage in ('实机','别景实机'):
        if (ROOT/'Hechuan/Temp/UnityLockfile').exists():
            raise SystemExit('请等工程构建完成再录制。')
        # 别景静图来自游戏的留影功能，独立地与此处录制的影片交叉核对。
        takes = [(folder,['-movie'],'游戏逐帧'),(DEST/'实机',[],'游戏取景')]
        if stage=='别景实机':
            takes = [(folder,['-sideFilm','-movie'],'别景逐帧'),
                     (folder.parent/'calmSide',['-sideFilm','-movie','-sceneNo',9,'-silentPool'],'静潭复拍')]
        for name,extra,log in takes:
            name.mkdir(parents=True,exist_ok=True)
            run(GAME,'-screen-fullscreen',0,'-screen-width',width,'-screen-height',round(width*9/16),
                '-terrain','-journey','-ferryCheck',name,*extra,'-logFile',folder/(log+'.log'))
        return
    flags=['--width',width]
    if stage not in STILL:flags+=['--animate']
    if stage in ('别景','别景灰模'):flags+=['--side']
    if stage in ('灰模','别景灰模'):flags+=['--grey']
    else:
        flags+=['--samples',opt.采样 or (64 if stage in STILL else 18)]
        if not opt.用处理器:flags+=['--metal']
        if stage=='终渲':flags+=['--tour']
    if opt.重渲:flags+=['--again']
    for area,model in enumerate(('初见狮驼岭','禾川渡口')):
        indices=[i for i,s in enumerate(PLAN,1) if s['place']==area and (not opt.镜号 or i in opt.镜号)]
        if not indices:continue
        # 片长一分，实际计算需要许多小时。逐镜重开，避免在两个场景和多轮换镜后一直占着显存。
        groups=[[i] for i in indices] if stage=='终渲' else [indices]
        for group in groups:
            run(BLENDER,'-b',ROOT/'制作'/(model+'.blend'),'--disable-autoexec','-t',5,'--python-exit-code',1,
                '-P',HERE/'取景.py','--',folder,*flags,'--shots',*group)

def frame_size(path):
    """只读本流程输出的 JPEG 帧头和尾标。合片前也核验非定格帧，防止续拍混入试镜尺寸。"""
    with path.open('rb') as f:
        f.seek(-2,2)
        if f.read(2)!=b'\xff\xd9':raise ValueError(f'{path.name} 未写完')
        f.seek(0)
        if f.read(2)==b'\xff\xd8':
            while f.read(1)==b'\xff':
                tag=f.read(1)
                size=int.from_bytes(f.read(2),'big')
                if size<2 or tag in (b'\xda',b'\xd9'):break
                if tag in (b'\xc0',b'\xc1',b'\xc2'):
                    f.read(1)
                    h,w=(int.from_bytes(f.read(2),'big') for _ in range(2))
                    return w,h
                f.seek(size-2,1)
    raise ValueError(f'{path.name} 帧头有误')

def pack(stage,folder,width,work):
    src=[folder/f'{i:05d}.jpg' for i in range(1,TOTAL+1)]
    missing=[p.name for p in src if not p.exists() or p.stat().st_size<1000]
    if missing:raise ValueError(f'缺 {len(missing)} 帧，首个为 {missing[0]}')
    for frame in src:
        if frame_size(frame)!=(width,round(width*9/16)):
            raise ValueError(f'分辨率有误，请复核 {frame.name}。')
    sound=stage!='灰模'
    out=DEST/stage/FILES[stage]
    temp=out.with_name('.合片中-'+out.name)
    track=work/'风入山门.wav'
    if sound and not track.exists():
        run(sys.executable,'-B',HERE/'回音.py','--仅混音',env={**os.environ,'STL_FILM_TEMP':str(work)})
    # 原生逐帧渲染。只做视频信号色域转换和轻量抑噪，无变速、补帧、裁切或缩放。
    filters='scale=iw:ih:in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p'
    if stage=='终渲':filters+=',hqdn3d=0.46:0.34:1.54:1.15'
    cuts=','.join(f"{(s['first']-1)/RATE:.6f}" for i,s in enumerate(PLAN) if i and (i!=7 or stage=='别景实机'))
    crf={'终渲':14,'实机':16,'别景实机':16,'灰模':20}[stage]
    # 固定机位的别景运动量较小，限制编码队列，给同时工作的三维场景留出统一内存。
    threads=['-threads','2','-x264-params','rc-lookahead=20:sync-lookahead=2'] if stage=='别景实机' else ['-threads','5']
    run('ffmpeg','-nostdin','-loglevel','error','-xerror','-y','-filter_threads',1,'-threads',1,
        '-framerate',RATE,'-start_number',1,
        '-i',folder/'%05d.jpg',*(['-i',track,'-c:a','aac','-b:a','256k'] if sound else ['-an']),
        '-frames:v',TOTAL,'-vf',filters,'-c:v','libx264','-preset','slow' if sound else 'medium',
        *threads,'-pix_fmt','yuv420p','-crf',crf,'-force_key_frames',cuts,
        '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart',
        '-metadata','title=第九声 · 入岭听泉 · '+stage,temp)
    check(temp,width,sound)
    temp.replace(out)
    if stage=='灰模':
        for s in PLAN:shutil.copyfile(src[s['mid']-1],out.parent/(s['label']+'.jpg'))
    if stage in ('实机','别景实机'):
        path=folder/'取景实测.csv'
        if len(path.read_text(encoding='utf-8-sig').splitlines())!=TOTAL+1:raise ValueError('实机轨迹记录不全')
        shutil.copyfile(path,DEST/'测量'/(stage+'机位.csv'))
    print(out.name,width,'×',round(width*9/16),TOTAL,'帧',TOTAL/RATE,'秒，',out.stat().st_size,'字节。',flush=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('阶段',choices=(*FILES,*STILL))
    ap.add_argument('--临时目录',type=Path,default=Path('/private/tmp/stl-art'))
    ap.add_argument('--宽',type=int)
    ap.add_argument('--采样',type=int)
    ap.add_argument('--用处理器',action='store_true')
    ap.add_argument('--重渲',action='store_true')
    ap.add_argument('--镜号',type=int,nargs='+',choices=range(1,len(PLAN)+1))
    group=ap.add_mutually_exclusive_group()
    group.add_argument('--只取景',action='store_true')
    group.add_argument('--只合片',action='store_true')
    opt=ap.parse_args()
    stage=opt.阶段
    if opt.只合片 and stage in STILL:ap.error('这个阶段仅输出静态图片')
    if opt.镜号 and stage in ('实机','别景实机'):ap.error('实机按完整时间线录制')
    width=opt.宽 or WIDTH[stage]
    work=opt.临时目录.resolve()
    folder=DEST/STILL[stage] if stage in STILL else work/CACHE[stage]
    for d in (folder,DEST/'测量',DEST/STILL.get(stage,stage)):d.mkdir(parents=True,exist_ok=True)
    if not opt.只合片:render(stage,folder,width,opt)
    if stage not in STILL and not opt.只取景 and not opt.镜号:pack(stage,folder,width,work)

if __name__=='__main__':main()
