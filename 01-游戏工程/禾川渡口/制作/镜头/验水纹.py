"""核对第九个别景里，钟声在真实渲染画面上激起的水纹是否向外走。"""
from pathlib import Path
import argparse, json, subprocess as sp
import numpy as np
from 成片 import PLAN, RATE, SCAPE
from 验片 import OUT, load_pose, store, report

SHOT = PLAN[8]
W,H = 2560,1440
STRIDE = 3
FRAMES = np.arange(SHOT['first'],SHOT['last']+1)
RING = 855
RADII = np.arange(40,151)/10
KEYS = ('横向','高度','纵深','朝右','朝上','朝前','焦距毫米')


def field(view):
    water = json.loads((SCAPE/'Echo.json').read_text())
    eye,forward = view[:3],view[3:6]
    forward = forward/np.linalg.norm(forward)
    right = np.cross([0.,1.,0.],forward)
    right /= np.linalg.norm(right)
    up = np.cross(forward,right)
    y,x = np.ogrid[0:H:STRIDE,0:W:STRIDE]
    tx = (x+.5-W/2)*36/(view[6]*W)
    ty = (H/2-y-.5)*36/(view[6]*W)
    def ray(k):
        return forward[k]+tx*right[k]+ty*up[k]
    depth = (water['level']-eye[1])/ray(1)
    center = water['pivot']
    r = np.hypot(eye[0]+ray(0)*depth-center[0],eye[2]+ray(2)*depth-center[2])
    zone = np.rint(10*r).astype(int)-40
    visible = (zone>=0)&(zone<len(RADII))&(depth>0)
    return zone,visible


def capture(path):
    return sp.Popen(['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-filter_threads','1',
        '-start_number',str(FRAMES[0]),'-i',str(path/'%05d.jpg'),'-frames:v',str(len(FRAMES)),
        '-pix_fmt','rgb24','-f','rawvideo','pipe:1'],stdout=sp.PIPE)


def read(pipe):
    data = pipe.stdout.read(W*H*3)
    if len(data)!=W*H*3:
        raise ValueError('第九景解码不完整，请复查两次逐帧读取游戏画面')
    return np.frombuffer(data,dtype=np.uint8).reshape(H,W,3)[::STRIDE,::STRIDE].astype(np.int16)


def measure(work):
    base,quiet = work/'movieSide',work/'calmSide'
    a = load_pose(base/'取景实测.csv')[FRAMES[0]-1:FRAMES[-1]]
    b = load_pose(quiet/'取景实测.csv')
    if a!=b or len(a)!=len(FRAMES) or any(int(r['帧'])!=i for r,i in zip(a,FRAMES)):
        raise ValueError('两次取景的帧号和相机有差别')
    views = np.array([[float(r[k]) for k in KEYS] for r in a])
    if abs(views[0]-views).max()>1e-6:
        raise ValueError('固定机位在镜内移动了')
    zone,visible = field(views[0])
    bands = zone[visible]
    population = np.bincount(bands,minlength=len(RADII))
    values = []
    with capture(base) as on,capture(quiet) as off:
        for _ in FRAMES:
            gap = np.abs(read(on)-read(off)).sum(axis=2)/3
            row = np.bincount(bands,weights=gap[visible],minlength=len(RADII))
            values.append(row/np.maximum(1,population))
    if on.returncode or off.returncode:
        raise ValueError('逐帧解码器提前退出')
    return np.array(values),population


def estimate(data,pop):
    # 在不知道波速的情况下，把每个圆环上的画面差异当权重，找它集中在哪个时刻。
    before = data[FRAMES<RING].mean(axis=0)
    activity = np.maximum(0,data-before[None,:])
    activity[FRAMES<RING]=0
    seconds = (FRAMES-RING)/RATE
    peak = activity.max(axis=0)
    valid = (RADII>=6.6)&(RADII<=12.6)&(pop>=180)&(peak>.45)&(peak>6*before)
    if valid.sum()<25:
        raise ValueError('可辨的径向段不足 25 段，需复看原图。')
    times = (activity*seconds[:,None]).sum(axis=0)/np.maximum(.001,activity.sum(axis=0))
    slope,offset = np.polyfit(RADII[valid],times[valid],1)
    if slope<=0:
        raise ValueError('画面未测出向外传播')
    prediction = slope*RADII+offset
    error = np.abs(times[valid]-prediction[valid])
    first,last = np.flatnonzero(valid)[[0,-1]]
    # 复看对照时优先选择实测有效区间首尾两圈及中间的一圈。
    middle = np.flatnonzero(valid)[valid.sum()//2]
    return valid,times,slope,offset,error,[first,middle,last]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--临时目录',type=Path,default=Path('/private/tmp/stl-art'))
    ap.add_argument('--缓存',type=Path,help='保留画面采样矩阵供复算，未指定时始终重新读取游戏画面')
    opt = ap.parse_args()
    if opt.缓存 and opt.缓存.exists():
        raw = np.load(opt.缓存)
        a,pop = raw['gap'],raw['count']
    else:
        a,pop = measure(opt.临时目录)
        if opt.缓存:
            np.savez(opt.缓存,gap=a,count=pop)
    good,times,slope,offset,err,which = estimate(a,pop)
    store('水环传播.csv',['半径米','采样像素','画面差异加权时刻秒','采用拟合',*[f'第{i}帧' for i in FRAMES]],
          [[f'{d:.1f}',int(count),f'{t:.5f}',int(ok),*[f'{v:.5f}' for v in row]]
           for d,count,t,ok,row in zip(RADII,pop,times,good,a.T)])
    proof = [f'距钟心 {RADII[k]:.1f} 米，钟响后约 {times[k]:.2f} 秒，约为第 {round(RING+times[k]*RATE)} 帧。' for k in which]
    speed = 1/slope
    title = ['入岭听泉 · 钟声水环的画面复测','',
          f'按取景画面估计水纹每秒向外走 {speed:.2f} 米。材质的波包中心设为每秒 3.56 米，差约 {abs(speed/3.56-1)*100:.1f}%。',
          '这是从画面反推的近似值，会受水面反光、石头遮挡和波形衰减影响，不代表真实水体的波速。','',
          *proof,'',
          f'取第 {FRAMES[0]} 至 {FRAMES[-1]} 帧，两次游戏取景均为 {W} × {H}，每秒 {RATE} 帧。相同机位和同一时刻，只关掉水面上的钟声项。两条序列以质量 97 的 JPEG 在合片前分别读出，逐帧比对。',
          '按相机射线投到静水面，按距钟心的距离以 0.1 米为一圈，每三行三列取一个像素。每圈先对 RGB 通道绝对差取平均，再扣掉钟响前的背景差。',
          f'钟响前 14 帧各圈平均差的总体均值为 {a[FRAMES<RING].mean():.5f} 级，钟响后最明显一圈的单帧均值为 {a[FRAMES>=RING].max():.2f} 级。量程是 0 到 255。',
          '每圈以扣除背景后的非负差异为权重，计算时间重心。选用半径 6.6 到 12.6 米，每圈至少 180 个采样像素，峰值超过 0.45 级且超过背景均值六倍。对时间与距离做一次线性拟合，斜率的倒数是测得的速度。设定波速未参与拟合。',
          f'采用 {good.sum()} 圈，拟合时间误差的中位数 {np.median(err)*1000:.1f} 毫秒，九十五分位 {np.quantile(err,.95)*1000:.1f} 毫秒。原始按圈数据见水环传播.csv。']
    report('水环传播.txt',title)


if __name__=='__main__':
    main()
