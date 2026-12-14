"""从已封装的影片解码核查，再对照 Blender 与游戏各自实际导出的摄影机数据。"""
from pathlib import Path
from collections import Counter, deque
import argparse, csv, json, subprocess as sp, sys
from fractions import Fraction
import numpy as np
from 成片 import PLAN, FILES, RATE, TOTAL, DEST, WIDTH, check

OUT=DEST/'测量'
SHOTS=[s for s in PLAN for f in range(s['first'],s['last']+1)]
CUTS={s['first'] for n,s in enumerate(PLAN) if n!=7}
JOIN=PLAN[7]['first']

def store(name,header,rows):
    with (OUT/name).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(header);w.writerows(rows)

def report(name,lines):
    text='\n'.join(lines)+'\n'
    (OUT/name).write_text(text,encoding='utf-8')
    print(text,flush=True)

def shots():
    for s in PLAN:yield s,slice(s['first']-1,s['last'])

def load_pose(path):
    with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))

def pose(rows,sequence=SHOTS):
    if len(rows)!=TOTAL:raise ValueError('机位不全')
    for i,(row,s) in enumerate(zip(rows,SHOTS)):
        if int(row['帧'])!=i+1 or abs(float(row['时间秒'])-i/RATE)>.000001 or row['场名']!=s['name']:
            raise ValueError(f'第 {i+1} 帧场名或时间不符')
        if abs(float(row['焦距毫米'])-sequence[i]['lens'])>.0001:
            raise ValueError(f'第 {i+1} 帧焦距不符')
    a=np.array([[float(row[k]) for k in ('横向','高度','纵深','朝右','朝上','朝前','焦距毫米','水平视角','垂直视角')] for row in rows])
    n=np.linalg.norm(a[:,3:6],axis=1)
    if not np.isfinite(a).all() or abs(n-1).max()>.00005:raise ValueError('光轴无效')
    a[:,3:6]/=n[:,None]
    return a

def angle(a,b):
    return np.degrees(2*np.arcsin(np.minimum(1,np.linalg.norm(a-b,axis=1)*.5)))

def cameras():
    b=pose(load_pose(OUT/'山岭机位.csv')+load_pose(OUT/'渡口机位.csv'))
    u=pose(load_pose(OUT/'实机机位.csv'))
    delta=np.abs(b-u)
    diff=np.column_stack([np.linalg.norm(delta[:,:3],axis=1)*1000,angle(b[:,3:6],u[:,3:6]),delta[:,6:]])
    worst=diff.max(axis=0)
    translations=(b-np.roll(b,1,axis=0))[:,:3]*RATE
    speed=np.linalg.norm(translations,axis=1)
    turn=angle(b[:,3:6],np.roll(b[:,3:6],1,axis=0))*RATE
    cols=['位置差毫米','光轴差度','焦距差毫米','水平视角差度','垂直视角差度']
    rows=[]
    for i,(v,s) in enumerate(zip(diff,SHOTS)):
        jump=i+1 in CUTS
        rows.append([i+1,s['name'],*[f'{x:.8f}' for x in v],*(['',''] if jump else [f'{speed[i]:.5f}',f'{turn[i]:.5f}'])])
    store('逐帧对机位.csv',['帧','镜头',*cols,'移速米每秒','转速度每秒'],rows)
    details=[f'共 {TOTAL} 帧，逐帧以两边实际记录的场名、时间、位置、方向、焦距和水平、垂直视角核对。',
             '位置按欧氏距离，角度按两个归一化光轴的夹角。保存的小数位和引擎浮点精度会产生微小差异。']
    for label,measure in zip(cols,diff.T):
        details.append(f'{label}，最高 {measure.max():.7f}，见第 {measure.argmax()+1} 帧。')
    details.append('各镜路程与最快速度只统计镜内移动。')
    for s,sl in shots():
        v=speed[sl][1:]
        details.append(f'{s["label"]}，{s["first"]}–{s["last"]} 帧，{s["lens"]} 毫米。路程 {v.sum()/RATE:.3f} 米，最高 {v.max():.3f} 米每秒，最大转速 {turn[sl][1:].max():.3f} 度每秒。')
    k=JOIN-1
    details.append(f'穿过暗河至听泉洞连续点，前一帧、衔接帧、后一帧的移速分别为 {speed[k-1]:.4f}、{speed[k]:.4f}、{speed[k+1]:.4f} 米每秒。')
    details.append('以上只比较两台摄影机。灯光、材质、雾、行人和水面仍由不同的引擎绘制。')
    report('双端机位.txt',details)
    if (worst>np.array([.15,.001,.0005,.002,.002])).any() or abs(speed[k]-speed[k-1])>.1 or abs(speed[k]-speed[k+1])>.1:
        raise ValueError('机位误差或相邻速度偏大，请回看')

def frame_times(path):
    info=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time',
             '-of','json',str(path)]))['packets']
    times=sorted(float(p['pts_time']) for p in info)
    if len(times)!=TOTAL or max(abs(x-i/RATE) for i,x in enumerate(times))>.000001:raise ValueError('显示时间戳不连续')

def decode(path):
    proc=sp.Popen(['ffmpeg','-nostdin','-loglevel','error','-xerror','-threads','4','-i',str(path),'-map','0:v:0',
                   '-vf','scale=320:180:flags=area,format=rgb24','-fps_mode','passthrough','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
    try:
        while True:
            data=proc.stdout.read(180*320*3)
            if not data:break
            yield np.frombuffer(data,dtype='u1').reshape(180,320,3)
    finally:
        proc.stdout.close()
        if proc.wait()!=0:raise ValueError('解码失败')

def audio_info(path):
    data=sp.check_output(['ffmpeg','-nostdin','-loglevel','error','-xerror','-i',str(path),'-map','0:a:0','-f','f32le','pipe:1'])
    x=np.frombuffer(data,dtype='<f4').reshape(-1,2)
    peak=float(abs(x).max())
    if not np.isfinite(x).all() or peak>=1 or peak<.004:raise ValueError('音频过载或接近静音')
    if abs(len(x)-round(TOTAL/RATE*48000))>1200:raise ValueError('音轨长度异常')
    return f'双声道 48 千赫，解码峰值 {20*np.log10(peak):.2f} 分贝（相对于满刻度）。'

def reference(phase,s):
    picture=DEST/phase/(s['label']+('.jpg' if phase=='灰模' else '.png'))
    info=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
                    'stream=width,height','-of','json',str(picture)]))['streams'][0]
    expected=WIDTH['定景'] if phase=='终渲' else WIDTH[phase]
    if (info['width'],info['height'])!=(expected,round(expected*9/16)):
        raise ValueError(f'{picture.name} 画幅与预定尺寸不符')
    rgb=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-filter_threads','1',
        '-i',str(picture),'-vf','scale=320:180:flags=area,format=rgb24','-f','rawvideo','pipe:1'])
    return np.frombuffer(rgb,dtype='u1').reshape(180,320,3).astype('f4')

def brief_changes(window,lum,i,cuts):
    # 移动的亮物也会经过暗处。这里只圈出需逐帧复看的区域，不能凭一次高值判成闪烁。
    if i in cuts:window.clear()
    window.append(lum.reshape(18,10,32,10).mean(axis=(1,3)))
    if len(window)<3:return
    a,b,c=window
    pulse=np.maximum(0,np.maximum(np.minimum(a,c)-b,b-np.maximum(a,c)))
    pulse[np.abs(a-c)>8]=0
    y,x=np.unravel_index(pulse.argmax(),pulse.shape)
    return (i-1,float(pulse.mean()),float(pulse[y,x]),x+1,y+1,int((pulse>6).sum()))

def inspect_regions(phase,peaks,plan,cuts):
    rows=[]
    for shot in plan:
        inside=[p for p in peaks if shot['first']<=p[0]<=shot['last']]
        area=max(inside,key=lambda p:p[1])
        local=max(inside,key=lambda p:p[2])
        many=max(inside,key=lambda p:p[5])
        rows.append([shot['label'],len(inside),f"{np.median([p[1] for p in inside]):.4f}",
                     area[0],f'{area[1]:.4f}',local[0],f'{local[2]:.3f}',local[3],local[4],many[0],many[5]])
    store(phase+'局部复看.csv',['镜头','可测帧数','全景中位','全景峰值所在帧','全景峰值','单格峰值所在帧',
          '单格峰值','列','行','超六级最多所在帧','超六级格数'],rows)
    assert len(peaks)==TOTAL-2*len(cuts)
    high=max(peaks,key=lambda p:p[1])
    return ['局部复看把画面分为 32 列、18 行，左上角从 1 开始。每格比较连续三帧，若前后一帧的差不超过 8 级，记录中间帧超过两侧区间的亮度，其他记零。主动切镜两侧不跨镜计算。',
            f'共检查 {len(peaks)} 个三帧组合。各格取均值后，最高在第 {high[0]} 帧，为 {high[1]:.3f} 级。逐镜峰值另见{phase}局部复看.csv。亮物、树枝随镜头掠过也会产生峰值。']

def fixed_cameras():
    layout=json.loads(Path(__file__).with_name('别景.json').read_text())
    shots=[]
    for i,(s,v) in enumerate(zip(PLAN,layout),1):
        if v['shot']!=s['name']:raise ValueError('原镜与别景编号没有对应')
        shots.append({**s,'label':f"{i:02d}-"+v['title'],'name':v['title'],'lens':v['lens']})
    if len(shots)!=len(PLAN):raise ValueError('别景缺失')
    rows=load_pose(OUT/'别景实机机位.csv')
    # 成片沿用主镜的场名标识时间，核对报告用别景名。
    timeline=[s for s in shots for _ in range(s['first'],s['last']+1)]
    trace=pose(rows,timeline)
    worst=np.zeros(4)
    for s,v in zip(shots,layout):
        a=trace[s['first']-1:s['last']]
        f=np.array(v['aim'])-np.array(v['eye'])
        f/=np.linalg.norm(f)
        delta=np.linalg.norm(a[:,:3]-v['eye'],axis=1)
        axis=angle(a[:,3:6],f[None,:])
        intended=np.degrees(2*np.arctan(np.array([18.,10.125])/v['lens']))
        drift=np.abs(a[:,:3]-a[0,:3]).max()
        worst=np.maximum(worst,[delta.max()*1000,axis.max(),np.abs(a[:,7:]-intended).max(),drift*1000])
    if any(worst>np.array([.1,.002,.002,.001])):raise ValueError(f'别景机位不符 {worst}')
    return shots,timeline,f'核对 14 个固定机位的 {len(rows)} 帧。与设计位置最多相差 {worst[0]:.4f} 毫米、光轴 {worst[1]:.6f} 度、视角 {worst[2]:.6f} 度，镜内位置单轴最大漂移 {worst[3]:.4f} 毫米。'

def video(phase):
    side=phase=='别景实机'
    plan,timeline,note=fixed_cameras() if side else (PLAN,SHOTS,'')
    cuts=CUTS|{JOIN} if side else CUTS
    path=DEST/phase/FILES[phase]
    a=phase!='灰模'
    v,audio=check(path,WIDTH[phase],a)
    frame_times(path)
    data=[];prev=None;warn=Counter();events=[]
    recent=deque(maxlen=3);peaks=[]
    # 摄影机一致仍可能发生晚存一帧、续渲串片等问题。另拿独立静图找最接近的一帧。
    checks=[];errors=[];ref=None
    for i,img in enumerate(decode(path),1):
        cut=i in cuts
        rgb=img.astype('f4')
        shot=timeline[i-1]
        if abs(i-shot['mid'])<=2:
            if ref is None:ref=reference(phase,shot)
            errors.append(float(np.abs(rgb-ref).mean()))
            if i==shot['mid']+2:
                checks.append([shot['name'],shot['mid'],int(np.argmin(errors))-2,*errors])
                errors=[];ref=None
        lum=rgb[:,:,0]*.2126+rgb[:,:,1]*.7152+rgb[:,:,2]*.0722
        region=brief_changes(recent,lum,i,cuts)
        if region is not None:peaks.append(region)
        mean=lum.mean()
        delta=0. if cut else abs(rgb-prev[0]).mean()
        diff=0. if cut else abs(mean-prev[1])
        flag='首帧' if i==1 else '切镜' if cut else '连续进洞' if i==JOIN else ''
        if lum.max()<11 or mean<2:flag='近黑'
        if not cut and not delta:flag='完全相同'
        if not cut and diff>7:flag='明暗跳变'
        if flag in {'近黑','完全相同','明暗跳变'}:warn[flag]+=1;events.append((i,flag))
        data.append([i,shot['name'],mean,100*(lum<=4).mean(),100*(lum>=251).mean(),delta,diff,flag])
        prev=rgb,mean
    if len(data)!=TOTAL:raise ValueError('存在缺帧或多帧')
    if len(checks)!=len(PLAN):raise ValueError('定格对照不完整')
    store(phase+'定格.csv',['镜头','定格帧','最小差帧偏移','提前两帧','提前一帧','对应帧','推后一帧','推后两帧'],
          ([*r[:3],*[f'{n:.5f}' for n in r[3:]]] for r in checks))
    store(phase+'逐帧.csv',['帧','镜头','平均亮度','暗部百分比','亮部百分比','相邻颜色绝对差','相邻平均亮度差','说明'],
          ([*r[:2],*[f'{x:.5f}' for x in r[2:-1]],r[-1]] for r in data))
    x=np.array([r[2:7] for r in data])
    details=[path.name,f'已顺序解码并复核 {len(x)} 帧显示时间，{v["width"]} × {v["height"]}，每秒 {RATE} 帧，时长 {float(v["duration"]):g} 秒。',
             audio_info(path) if a else '灰模无声。',
             '逐帧以 320 × 180 面积缩小图统计。亮度按 709 系数，范围 0 至 255。相邻差值排除主动切镜，'+('别景在第 721 帧换固定机位。' if side else '保留第 720 至 721 帧过渡。'),
             f'近黑 {warn["近黑"]} 帧，连续画面全部采样点相同 {warn["完全相同"]} 帧，平均亮度单帧变化超过 7 级 {warn["明暗跳变"]} 帧。',
             note if side else f'进洞连续点相邻颜色平均绝对差 {x[JOIN-1,3]:.3f} 级，平均亮度变化 {x[JOIN-1,4]:.3f} 级。']
    for frame,flag in events[:15]:details.append(f'请复看第 {frame} 帧，{flag}。')
    details.append(f'对照 {len(checks)} 张静图与各自中点前后五帧，{sum(r[2]==0 for r in checks)} 镜在同编号帧的颜色平均绝对差最小。')
    details.append('静图与影片都取 320 × 180 面积缩小图，每通道 0 至 255。离线片与静图的采样、反弹次数、贴图精度和编码不同。')
    for r in checks:
        if r[2]:details.append(f'复看 {r[0]}，定格帧 {r[1]}，最接近画面相差 {r[2]} 帧。')
    for s in plan:
        m=x[s["first"]-1:s["last"]]
        k=int(m[:,3].argmax())
        details.append(f'{s["label"]}，平均亮度 {m[:,0].mean():.2f}，暗部 {m[:,1].mean():.2f}%，亮部 {m[:,2].mean():.2f}%，相邻颜色差最高 {m[k,3]:.3f}，见第 {s["first"]+k} 帧。')
    details.extend(inspect_regions(phase,peaks,plan,cuts))
    details.append('暗部统计亮度不高于 4 的像素，亮部统计不低于 251 的像素。检测只用于发现值得回看的帧，不替代目视验收。')
    report(phase+'验片.txt',details)
    if warn['近黑'] or warn['完全相同']:raise ValueError('检查黑帧或重复画面')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('对象',nargs='+',choices=['机位','全部',*FILES])
    targets=ap.parse_args().对象
    for stage in (['机位',*FILES] if '全部' in targets else targets):
        if stage=='机位':cameras()
        else:video(stage)
