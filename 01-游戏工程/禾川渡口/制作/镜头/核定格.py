"""分离静态背景和运动区域，交叉检查独立游戏留影、原始逐帧读屏和已封装的影片。"""
import argparse, json, subprocess as sp
from pathlib import Path
import numpy as np
from 成片 import CACHE, PLAN, RATE, FILES, HERE, DEST
from 验片 import store, report

WIDTH,HEIGHT = 1280,720
SIDE = json.loads((HERE/'别景.json').read_text())


def image(src, start=None, movie=False, plane=False):
    opts = ['ffmpeg','-v','error','-nostdin','-xerror','-threads','1','-filter_threads','1']
    if start is not None:
        if movie:
            opts+=['-ss',f'{(start-1)/RATE:.9f}']
        else:
            opts+=['-start_number',str(start)]
    n=5 if start is not None else 1
    if plane:
        # 压片前与压片后应在同一种颜色空间中核对。使用编码器实际输入的有限范围亮度。
        filt='' if movie else 'scale=iw:ih:in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p,'
        filt+=f'extractplanes=y,scale={WIDTH}:{HEIGHT}:flags=area:in_range=full:out_range=full'
    else:
        filt=f'scale={WIDTH}:{HEIGHT}:flags=area,format=rgb24'
    result=sp.check_output(opts+['-i',str(src),'-frames:v',str(n),'-vf',filt,'-fps_mode','passthrough',
                                 '-f','rawvideo','pipe:1'])
    if plane:
        return np.frombuffer(result,'u1').reshape(n,HEIGHT,WIDTH).astype('i2')
    rgb=np.frombuffer(result,'u1').reshape(n,HEIGHT,WIDTH,3)
    return (rgb[...,0]*.2126+rgb[...,1]*.7152+rgb[...,2]*.0722).astype('f4')


def judge(target,candidates):
    # 先由五个候选帧共同确定活动像素，选择过程不看目标图，也不使用中点的帧号。
    mask=np.ptp(candidates,axis=0)>=8.
    if mask.sum()<10:
        return int(mask.sum()),[None]*5,None
    a=target[mask]
    b=candidates[:,mask]
    scores=np.abs(b-a).mean(axis=1)
    best=int(np.argmin(scores))
    return int(mask.sum()),list(scores),best-2


def check(work,stage):
    raw=work/CACHE[stage]/'%05d.jpg'
    film=DEST/stage/FILES[stage]
    rows=[]
    plane_rows=[]
    for i,shot in enumerate(PLAN):
        mid=shot['mid']
        name=shot['label'] if stage=='实机' else f"{i+1:02d}-{SIDE[i]['title']}"
        pic=image(DEST/stage/(name+'.png'))[0]
        original=image(raw,mid-2)
        encoded=image(film,mid-2,True)
        for label,test,series in [('留影与原帧',pic,original),('原帧与影片',original[2],encoded),('留影与影片',pic,encoded)]:
            count,diff,offset=judge(test,series)
            rows.append([name,mid,label,count,offset if offset is not None else '信号弱',
                         *['' if v is None else f'{v:.6f}' for v in diff]])
        src=image(raw,mid-2,plane=True)
        dst=image(film,mid-2,movie=True,plane=True)
        mask=np.ptp(src,axis=0)>=8
        for label,other in [('原帧找影片',dst[:,mask]-src[2,mask]),('影片找原帧',src[:,mask]-dst[2,mask])]:
            diff=np.abs(other).mean(axis=1) if mask.sum()>=10 else None
            plane_rows.append([name,mid,label,int(mask.sum()),int(diff.argmin()-2) if diff is not None else '信号弱',
                               *([f'{v:.6f}' for v in diff] if diff is not None else ['']*5)])
    store(stage+'编码核对.csv',['机位','定格帧','对照','活动像素数','最近帧偏移','前二','前一','同一时刻','后一','后二'],plane_rows)
    table=stage+'定格交叉复核'
    store(table+'.csv',['机位','定格帧','对照','活动像素数','最近帧偏移','前二','前一','同一时刻','后一','后二'],rows)
    notes=['入岭听泉 · '+stage+'定格交叉复核','',
           '全画面缩图对照见'+stage+'定格.csv。本表单独核对有运动信息的区域，原来的整幅测量保留。',
           '把截图、压片前逐帧读屏和成片都按面积缩至 1280 × 720，按 709 系数计算亮度。每张待查图片都在前后各两帧的候选图中寻找最近帧。',
           '仅由五张候选图选取最大与最小亮度之差至少 8 级的像素。若不足 10 个，标为信号弱。对同一批点分别取五次平均绝对亮度差。量程为 0 至 255。','']
    for label in ('留影与原帧','原帧与影片','留影与影片'):
        match=[r for r in rows if r[2]==label]
        off=['%s（%s）'%(r[0],r[4]) for r in match if r[4]!=0]
        notes.append(f'{label}，{len(match)-len(off)} / {len(match)} 景最接近指定帧。'+
                     ('其余景及偏移为 '+'、'.join(off)+'。' if off else ''))
    notes+=['','单独检查压制步骤。把压片前的读屏按原编码设置转换到有限范围的 709 亮度平面，从成片直接取该平面，省去转回 RGB 的取整和色度采样变化。',
            '两者的亮度平面均按面积缩至 1280 × 720，在压片前五帧的亮度极差至少为 8 的位置比较。分别用原帧在影片中找、用影片反找原帧。见'+stage+'编码核对.csv。']
    for label in ('原帧找影片','影片找原帧'):
        group=[r for r in plane_rows if r[2]==label]
        off=[f'{r[0]}（{r[4]}）' for r in group if r[4]!=0]
        notes.append(f'{label}，{len(group)-len(off)} / {len(group)} 景最接近指定帧。'+('其余景及偏移为 '+'、'.join(off)+'。' if off else ''))
    notes+=['','此表检验能从画面辨认的动作。几乎静止的场景如仅有薄烟、远处水丝或树梢变化，不宜只靠亮度断定帧序。时间戳与机位另见'+stage+'验片.txt。']
    report(table+'.txt',notes)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('阶段',nargs='+',choices=['实机','别景实机'])
    ap.add_argument('--临时目录',type=Path,default=Path('/private/tmp/stl-art'))
    opt=ap.parse_args()
    for stage in opt.阶段:
        check(opt.临时目录,stage)

