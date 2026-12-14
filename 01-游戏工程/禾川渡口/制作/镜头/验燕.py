"""按渡口的实机三角面求 11 条飞行轨道的高度下界，用密集采样复测翼尖与屋脊之间的余量。"""
from pathlib import Path
import argparse, csv, math, json
import numpy as np
from 验泊 import geometry, SCAPE, GAME

FILE = SCAPE/'SwallowPath.json'
LOG = GAME/'实机记录/入岭听泉/测量'
COUNT, KNOTS, CHECKS = 11, 128, 4096
STEP = 2*math.pi/CHECKS
MIN_X, MIN_Z, CELL = -30., 5., .16


class All:
    def __contains__(self, name):
        return True


def field():
    """三角形按最长边分割，再取覆盖格内的最高顶点，宁可把细栏算宽。"""
    sky = np.zeros((415,455), dtype=np.float32)

    def crop(tris):
        a, b = tris.min(axis=1), tris.max(axis=1)
        return tris[(b[:,0]>-27)&(a[:,0]<41)&(a[:,2]<69)&(b[:,2]>6)&(b[:,1]>5)]

    def cover(q):
        while len(q):
            lo, hi = q.min(axis=1), q.max(axis=1)
            ok = ((hi-lo)<np.array([.30,.42,.30])).all(axis=1)
            mn = np.floor((lo[ok][:,[0,2]]-[MIN_X,MIN_Z])/CELL).astype(int)
            mx = np.floor((hi[ok][:,[0,2]]-[MIN_X,MIN_Z])/CELL).astype(int)
            if len(mn):
                heights = hi[ok,1]
                for i in range((mx[:,0]-mn[:,0]).max()+1):
                    for j in range((mx[:,1]-mn[:,1]).max()+1):
                        x, z = mn[:,0]+i, mn[:,1]+j
                        use = (x<=mx[:,0])&(z<=mx[:,1])&(x>=0)&(x<sky.shape[1])&(z>=0)&(z<sky.shape[0])
                        np.maximum.at(sky,(z[use],x[use]),heights[use])
            q = q[~ok]
            if not len(q):
                break
            edge = ((q-np.roll(q,1,axis=1))**2).sum(axis=2).argmax(axis=1)
            row = np.arange(len(q))
            half = (q[row,edge]+q[row,edge-1])*.5
            twin = q.copy()
            q[row,edge] = half
            twin[row,edge-1] = half
            q = crop(np.concatenate((q,twin)))

    for _, _, tris in geometry(SCAPE/'Hechuan.bytes', All()):
        if tris:
            cover(crop(np.asarray(tris, dtype=np.float32)))
    return sky


def top(sky,x,z):
    """外扩三格，覆盖两侧各 48 厘米，给翼尖和两采样点之间的运动留余量。"""
    ix = np.floor((x-MIN_X)/CELL).astype(int)
    iz = np.floor((z-MIN_Z)/CELL).astype(int)
    tops = np.maximum.reduce([sky[iz+i,ix+j] for i in range(-3,4) for j in range(-3,4)])
    return np.maximum(5., tops).astype(float)


def orbit(i,theta):
    return 7+np.sin(theta)*(16+1.53*i), 38+np.cos(theta)*(19+i)


def free(i,theta):
    return 11.32+np.sin(theta*3.3+i)*1.315+2.47*np.cos(theta*.81)


def sample(heights,theta):
    k = np.mod(theta/(2*math.pi),1)*KNOTS
    i = np.floor(k).astype(int)
    u = k-i
    a,b,c,d = (heights[(i+j)%KNOTS] for j in (-1,0,1,2))
    return b+.5*u*((c-a)+u*((2*a-5*b+4*c-d)+u*(3*b-3*c+d-a)))


def flight(i,heights,theta):
    floor = sample(heights,theta)
    gap = free(i,theta)-floor
    blend = np.clip((gap+1.25)/2.5,0,1)
    return floor + np.where(gap>=1.25, gap, 1.25*blend*blend)


def profile(i,roof):
    # 绕行一圈的前后都留出上升段。两端取相同高度及斜率，经过起点不会抖一下。
    radius = min(16+1.53*i,19+i)
    increment = STEP*radius*.54
    def anticipate(y):
        offset = np.arange(len(y))*increment
        return np.maximum.accumulate(y+offset)-offset
    loft = np.tile(roof,3)
    crest = np.maximum(anticipate(loft),anticipate(loft[::-1])[::-1])[CHECKS:2*CHECKS]
    dist = np.minimum(np.arange(CHECKS),CHECKS-np.arange(CHECKS))*STEP*radius
    weight = np.exp(-.5*(dist/1.3)**2)
    weight /= weight.sum()
    curve = np.fft.irfft(np.fft.rfft(crest)*np.fft.rfft(weight))
    knots = curve[::CHECKS//KNOTS]
    # 让经过插值后的曲线也高于整圈实测的包络，向上取整到厘米。
    allowance = max(0., float(np.max(roof-sample(knots,np.arange(CHECKS)*STEP))))
    return np.ceil(100*(knots+allowance+1.10)).astype(int)


def assess(sky):
    theta = np.arange(CHECKS)*STEP
    route = []
    lines = []
    for i in range(COUNT):
        roof = top(sky,*orbit(i,theta))
        h = profile(i,roof)
        route += list(map(int,h))
        floor = sample(h/100.,theta)
        clearance = np.min(floor-roof)
        old = np.min(free(i,theta)-roof)
        speed = .15 if i<6 else .1135
        horizon = np.arange(math.ceil(2*math.pi/speed*120))/120
        a = speed*horizon+i*.184+(.473 if i<6 else 3.17)
        y = flight(i,h/100.,a)
        if clearance<1.08:
            raise ValueError(f'第 {i+1} 条曲线余量不足')
        lines.append(f'第 {i+1:02} 只　沿途最高 {max(roof):5.2f}　原零相位一圈的最小高差 {old:6.2f}　新下界最小高差 {clearance:.3f}　首圈最大升降速度 {np.max(abs(np.diff(y)))*120:.2f} 米每秒')
    return route, lines


def camera(route):
    # 成片里的中心位置和相机距离。每个时刻的振翅对身体中心另外叠加不到 6 毫米的上下运动。
    with (LOG/'实机机位.csv').open(encoding='utf-8-sig') as f:
        table = list(csv.reader(f))[1:]
    frames = np.array([int(r[0]) for r in table if int(r[0])>=1033])
    eyes = np.array([r[3:6] for r in table if int(r[0])>=1033],dtype=float)
    assert len(frames)==408
    knots = np.asarray(route).reshape(COUNT,KNOTS)/100.
    distances = []
    for i in range(COUNT):
        time = (frames-1)/24
        theta = time*(.15 if i<6 else .1135)+i*.184+(.473 if i<6 else 3.17)
        x,z = orbit(i,theta)
        pos = np.column_stack((x,flight(i,knots[i],theta),z))
        distances.append(np.linalg.norm(pos-eyes,axis=1))
    dist = np.array(distances)
    i,j = np.unravel_index(dist.argmin(),dist.shape)
    return f'渡口 408 帧共比对 {dist.size:,} 次。第 {frames[j]} 帧的第 {i+1} 只离摄影机最近，中心相距约 {dist[i,j]:.3f} 米。'


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--更新',action='store_true',help='因渡口地形变动而重算游戏使用的高度表')
    ap.add_argument('--记录',action='store_true',help='写入本机影册的测量记录')
    opt = ap.parse_args()
    route, lines = assess(field())
    data = dict(count=COUNT, knots=KNOTS, centimetres=route)
    if opt.更新:
        FILE.write_text(json.dumps(data, separators=(',',':'))+'\n')
    if data != json.loads(FILE.read_text()):
        raise ValueError('实机曲线和渡口高度不一致，请先运行本脚本的 --更新 并再构建游戏。')
    if not opt.记录:
        print(f'已按实机网格核对 {COUNT} 只水燕的 {COUNT*CHECKS} 处飞行高度。')
        return
    info = ['入岭听泉 · 水燕飞行间距','',
            '读取 Hechuan.bytes 的渡口静态网格。地面划成边长 0.16 米的方格，逐个三角面取覆盖区的高度上界，忽略 5 米以下部分。沿飞行路线向四周外扩 3 格，每只按 4096 个等角度采样点复查。单位为米。',
            '旧值为从零角度起算一圈，各位置中心高度减去这个保守上界。负值表示可能相交，不能当作精确的穿模深度。',
            '新版保留平面路线。靠近高障碍时提前爬升，绕回低处后恢复原来起伏。每只用 128 个高度控制点，闭合样条覆盖每一圈。新值取高度曲线下界，实际中心另有不足 6 毫米的振翅起伏。',
            '结果不包括其他飞鸟、运动中的船、人和飘叶。旋转水轮另测最大半径约 3.62 米，轮轴高度 3.108 米。飞行中心原始起伏最低约 7.53 米，加入地形限制后只会上抬。','',
            *lines,'',camera(route),'',
            '在禾川渡口工程目录使用随 Blender 安装的 Python 运行 制作/镜头/验燕.py --记录。更改岸景后可加 --更新 重建高度表。']
    (LOG/'水燕净空.txt').write_text('\n'.join(info)+'\n')
    print('\n'.join(lines+[info[-3]]))


if __name__=='__main__':
    main()

