"""验收两个引擎的别景机位、原生留影画幅，以及同一镜头有无钟声水环的差异。"""
from pathlib import Path
import argparse, json, shutil, struct, subprocess as sp
import numpy as np
from 成片 import PLAN, RATE, DEST, SCAPE, frame_size
from 验片 import angle, load_pose, report, store, OUT

EXTRA = json.loads(Path(__file__).with_name('别景.json').read_text())
LABELS = [f"{i:02d}-"+r['title'] for i,r in enumerate(EXTRA,1)]
SIZE=(2560,1440)
PHOTOS=DEST/'别景实机'
DRY=OUT/'静潭原图.png'

def read_image(path,large=True):
    dims=SIZE if large else (1280,720)
    if path.suffix=='.png':
        with path.open('rb') as src:
            header=src.read(24)
        if header[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError(f'不是 PNG 文件 {path}')
        shape=struct.unpack('>II',header[16:24])
    else:shape=frame_size(path)
    if shape!=dims:raise ValueError(f'{path.name} 预期 {dims}，实际 {shape}')
    raw=sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(path),'-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'])
    pixels=np.frombuffer(raw,np.uint8).reshape(dims[1],dims[0],3)
    check=pixels[::6,::6].astype('f4')
    luma=check@np.array([.2126,.7152,.0722],'f4')
    if np.ptp(luma)<18 or luma.std()<3:raise ValueError(f'{path.name} 接近空白')
    return pixels

def pair_rows(folder):
    b=load_pose(OUT/'山岭别景.csv')+load_pose(OUT/'渡口别景.csv')
    u=load_pose(folder/'留影机位.csv')
    rooms=json.loads((SCAPE/'VistaRoom.json').read_text())['shots']
    if not len(b)==len(u)==len(LABELS)==len(rooms)==len(PLAN):raise ValueError('别景实测记录不全')
    def vec(d):
        return np.array([[float(row[k]) for k in ('横向','高度','纵深','朝右','朝上','朝前','焦距毫米')] for row in d])
    for i,(shot,alt,source,game,room) in enumerate(zip(PLAN,EXTRA,b,u,rooms),1):
        if source['标题']!=alt['title'] or room['eye']!=alt['eye'] or room['aim']!=alt['aim']:raise ValueError(alt['title'])
        for row in source,game:
            if int(row['编号'])!=i or row['原镜']!=shot['name'] or int(row['定格帧'])!=shot['mid']:
                raise ValueError(f'第 {i} 景原镜或时刻不同')
        if not 0<float(game['平移实测米'])<=float(game['可移动米'])+.00011<=room['roomMm']*.001+.0003:
            raise ValueError(f'第 {i} 景移机未通过')
    x,y=vec(b),vec(u)
    for z in x,y:
        n=np.linalg.norm(z[:,3:6],axis=1)
        if not np.isfinite(z).all() or abs(n-1).max()>.00005:raise ValueError('别景光轴无效')
        z[:,3:6]/=n[:,None]
    difference=np.column_stack([1000*np.linalg.norm(x[:,:3]-y[:,:3],axis=1),angle(x[:,3:6],y[:,3:6]),abs(x[:,6]-y[:,6])])
    if (difference.max(axis=0)>[.12,.001,.001]).any():raise ValueError(f'摄影机差异过大 {difference.max(axis=0)}')
    return u,difference,y

def abs_diff(x,y):
    return np.abs(x.astype('i2')-y).mean(axis=2,dtype='f4')

def wallmark(source,control):
    # 上排为两张完整原生图的缩略图，下排为相同区域的原大裁切和绝对差分。
    graph=('[0:v]format=gbrp,split=2[up][base];[1:v]format=gbrp,split=2[down][ref];'
           '[up]scale=960:540:flags=lanczos[one];[down]scale=960:540:flags=lanczos[two];'
           '[base]crop=960:540:992:686,split=2[three][before];[ref]crop=960:540:992:686[after];'
           r'[before][after]blend=all_expr=min(255\,8*abs(A-B))[four];'
           '[one][two]hstack[hi];[three][four]hstack[lo];[hi][lo]vstack[out]')
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-filter_complex_threads','1','-i',str(source),'-i',str(control),
            '-filter_complex',graph,'-map','[out]','-q:v','2','-frames:v','1',str(OUT/'水环复看.jpg')],check=True)

def wave(official,control,pose,repeat=None):
    signal=read_image(official)
    delta=abs_diff(signal,read_image(control))
    baseline=abs_diff(signal,read_image(repeat)) if repeat else None
    eye=pose[:3];forward=pose[3:6];right=np.cross([0.,1.,0.],forward);right/=np.linalg.norm(right)
    up=np.cross(forward,right)
    echo=json.loads((SCAPE/'Echo.json').read_text())
    center=np.asarray(echo['pivot'])
    age=(PLAN[8]['mid']-855)/RATE
    radius=3.49+3.56*age
    # 水环法线按实际世界距离求值，像素反投影到未扰动的潭面只用于定位，不假定遮挡处也有水。
    w,h=SIZE
    y,x=np.ogrid[800:1200,1260:1540]
    dx=(x+.5-w/2)*36/(pose[6]*w)
    dy=(h/2-y-.5)*36/(pose[6]*w)
    ray=lambda j:forward[j]+dx*right[j]+dy*up[j]
    depth=(echo['level']-eye[1])/ray(1)
    error=abs(np.hypot(eye[0]+ray(0)*depth-center[0],eye[2]+ray(2)*depth-center[2])-radius)
    mask=(error<.67)&(depth>0)
    values=delta[800:1200,1260:1540][mask]
    text=[f'第 {PLAN[8]["mid"]} 帧，钟响后 {age:.4f} 秒，水环主弧的理论半径 {radius:.3f} 米。',
          '保持机位、钟身、灯影和时间一致，仅在水面材质里关闭钟声项。坐标从画面左上起算。',
          f'对照区域为横向 1260 至 1539、纵向 800 至 1199，反投影到静水面后，距主弧 0.67 米内共 {values.size:,} 个像素。',
          f'只看这段主弧，逐通道绝对差的均值 {values.mean():.4f}，第九十五百分位 {np.percentile(values,95):.2f}。亮度值范围 0 到 255。']
    if baseline is not None:
        noise=baseline[800:1200,1260:1540][mask]
        text.append(f'同一状态连拍两次，这段主弧的平均差为 {noise.mean():.4f}，全图为 {baseline.mean():.4f}。')
        if values.mean()<max(noise.mean()*2,.025):raise ValueError('水面差异接近复拍噪声，需检查材质及触发时刻')
    wallmark(official,control)
    text+=['水环复看.jpg 上排左边有钟声水环，右边关掉水环。下排左边为原大局部，右边为同一局部的绝对差放大八倍。',
           '原图与静潭可在影册「游山别景」第九景拖动比较。']
    return text

def import_pictures(folder):
    record=(folder/'留影实测.txt').read_text(encoding='utf-8-sig')
    if '未通过' in record or '试拍机位' in record or '检查 14 个别景' not in record:
        raise ValueError('请先完整运行正式版的留影实测')
    _,_,poses=pair_rows(folder)
    lines=[]
    compare=[]
    for i in range(1,15):
        pic=read_image(folder/f'别景-{i:02d}.png')
        for n,previous in enumerate(compare,1):
            if np.array_equal(pic[::17,::17],previous):raise ValueError(f'第 {n}、{i} 景画面相同')
        compare.append(pic[::17,::17].copy())
        if i in (1,8,13):
            photo=read_image(folder/f'原镜-{i:02d}.png')
            original=read_image(DEST/'实机'/(PLAN[i-1]['label']+'.png'))
            a=abs_diff(photo,original).mean()
            b=abs_diff(photo[::-1],original).mean()
            lines.append(f"{PLAN[i-1]['label']}，留影与逐帧实录的平均通道差 {a:.3f}，上下翻转后为 {b:.3f}。")
            if a>=b:raise ValueError(f'第 {i} 景留影方向存疑')
    report('水环复核.txt',wave(folder/'别景-09.png',folder/'静潭-09.png',poses[8],folder/'重复-09.png'))
    report('留影方向.txt',['从 1280 × 720 的运行窗口调用游戏留影，和 2560 × 1440 录片时的同一主镜定格对比。']+lines)
    PHOTOS.mkdir(exist_ok=True)
    for file in ('留影实测.txt','留影机位.csv'):shutil.copyfile(folder/file,OUT/file)
    for i,label in enumerate(LABELS,1):shutil.copyfile(folder/f'别景-{i:02d}.png',PHOTOS/(label+'.png'))
    shutil.copyfile(folder/'静潭-09.png',DRY)

def check_all():
    u,diff,poses=pair_rows(OUT)
    summary=['两份总景重开后读取相机，与游戏中按 F 切换后的真实相机逐一对照。每景对应同名主镜中间的定格时刻。',
             '主镜和别景的离线大图、实机大图均为 2560 × 1440。灰模为 1280 × 720。光照、景深、粒子和人物由各自引擎绘制。',
             '机位差取相机原点间的欧氏距离，光轴差取归一化方向夹角。检查时保留两份记录的小数误差。']
    limits=diff.max(axis=0)
    summary.append(f'最大位置差 {limits[0]:.6f} 毫米，最大光轴差 {limits[1]:.7f} 度，最大焦距差 {limits[2]:.7f} 毫米。')
    rows=[]
    for i,(s,label) in enumerate(zip(PLAN,LABELS)):
        for group,stem in [('终渲',s['label']),('实机',s['label']),('灰模',s['label']),
                           ('别景',label),('别景实机',label),('别景灰模',label)]:
            grey=group.endswith('灰模')
            read_image(DEST/group/(stem+('.jpg' if grey else '.png')),not grey)
        summary.append(f"{label}，第 {s['mid']} 帧，位置差 {diff[i,0]:.5f} 毫米，方向差 {diff[i,1]:.6f} 度，实测可移 {float(u[i]['可移动米']):.3f} 米。")
        rows.append([label,s['name'],s['mid'],*[f'{v:.8f}' for v in diff[i]],u[i]['可移动米'],u[i]['平移实测米']])
    store('逐景对机位.csv',['别景','原镜','帧号','位置差毫米','光轴差度','焦距差毫米','实测半径米','右移米'],rows)
    summary+=['逐张解码 28 张离线、28 张实机和 28 张灰模，尺寸和画面动态范围通过。数字检查不能替代造型与构图的人工判断。',
              *[p for p in (OUT/'留影方向.txt').read_text().splitlines()],
              *[p for p in (OUT/'水环复核.txt').read_text().splitlines()]]
    report('别景复核.txt',summary)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--导入',type=Path,help='完整 -terrain -postcards 输出目录')
    parser.add_argument('--仅导入',action='store_true')
    opt=parser.parse_args()
    if opt.导入:import_pictures(opt.导入)
    if not opt.仅导入:check_all()
