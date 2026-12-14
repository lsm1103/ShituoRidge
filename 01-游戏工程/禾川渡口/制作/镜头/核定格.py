"""分离静态背景和运动区域，交叉检查独立游戏留影、逐帧原图和已封装的影片。"""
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
           '把截图、压片前逐帧原图和成片都按面积缩至 1280 × 720，按 709 系数计算亮度。每张待查图片都在前后各两帧的候选图中寻找最近帧。',
           '仅由五张候选图选取最大与最小亮度之差至少 8 级的像素。若不足 10 个，标为信号弱。对同一批点分别取五次平均绝对亮度差。量程为 0 至 255。','']
    for label in ('留影与原帧','原帧与影片','留影与影片'):
        match=[r for r in rows if r[2]==label]
        off=['%s（%s）'%(r[0],r[4]) for r in match if r[4]!=0]
        notes.append(f'{label}，{len(match)-len(off)} / {len(match)} 景最接近指定帧。'+
                     ('其余景及偏移为 '+'、'.join(off)+'。' if off else ''))
    notes+=['','单独检查压制步骤。把压片前的原图按原编码设置转换到有限范围的 709 亮度平面，从成片直接取该平面，省去转回 RGB 的取整和色度采样变化。',
            '两者的亮度平面均按面积缩至 1280 × 720，在压片前五帧的亮度极差至少为 8 的位置比较。分别用原帧在影片中找、用影片反找原帧。见'+stage+'编码核对.csv。']
    for label in ('原帧找影片','影片找原帧'):
        group=[r for r in plane_rows if r[2]==label]
        off=[f'{r[0]}（{r[4]}）' for r in group if r[4]!=0]
        notes.append(f'{label}，{len(group)-len(off)} / {len(group)} 景最接近指定帧。'+('其余景及偏移为 '+'、'.join(off)+'。' if off else ''))
    notes+=['','此表检验能从画面辨认的动作。几乎静止的场景如仅有薄烟、远处水丝或树梢变化，不宜只靠亮度断定帧序。时间戳与机位另见'+stage+'验片.txt。']
    report(table+'.txt',notes)


def window_curve(src,start,rect,movie):
    x,y,w,h=rect
    flags=['-ss',f'{(start-1)/RATE:.9f}'] if movie else ['-start_number',str(start)]
    filt=f'crop={w}:{h}:{x}:{y},scale={w//4}:{h//4}:flags=area,format=gray'
    data=sp.check_output(['ffmpeg','-v','error','-nostdin','-xerror','-threads','1','-filter_threads','1',
        *flags,'-i',str(src),'-frames:v','96','-vf',filt,'-fps_mode','passthrough','-threads','1','-f','rawvideo','pipe:1'])
    return np.frombuffer(data,'u1').reshape(96,h//4,w//4).mean(axis=(1,2))


def details(work):
    stage='别景实机'
    notes=['别景实机 · 壶口热气与第一盏引灯','',
           '从原始画面和成片各取两个完整镜头。坐标从左上角起算，每个区域宽高各缩至四分之一，按面积取样，灰度量程为 0 至 255。',
           '去掉原帧序列的首尾各两帧，比较中间 92 个均值与成片提前两帧、提前一帧、对齐、推后一帧、推后两帧的相关系数。',
           '只有固定窗口中的明暗变化可据此比较，局部还包含静态的木纹、篾条与灯纸。','']
    rows=[]
    for k,region in [(4,(1164,208,72,168)),(5,(452,1084,196,272))]:
        a=PLAN[k]['first']
        if PLAN[k]['last']-a+1!=96:raise ValueError('片段长度变化，请重新选取区域')
        raw=window_curve(work/CACHE[stage]/'%05d.jpg',a,region,False)
        enc=window_curve(DEST/stage/FILES[stage],a,region,True)
        label='壶口热气' if k==4 else '铜门后第一盏引灯'
        corr=[float(np.corrcoef(raw[2:94],enc[d:d+92])[0,1]) for d in range(5)]
        if not all(np.isfinite(corr)):raise ValueError('局部亮度无起伏，请检查取景位置')
        notes.extend([label+f'　第 {a} 至 {a+95} 帧，横、纵坐标与宽高为 '+ '、'.join(map(str,region))+'。',
                     f'压片前最低在第 {a+raw.argmin()} 帧，最高在第 {a+raw.argmax()} 帧。',
                     f'成片最低在第 {a+enc.argmin()} 帧，最高在第 {a+enc.argmax()} 帧。均值范围 {enc.min():.2f} 至 {enc.max():.2f}。',
                     '五个相关系数依次为 '+'、'.join(f'{c:.5f}' for c in corr)+f'。最接近的偏移为 {int(np.argmax(corr))-2} 帧。',''])
        rows.extend([[label,a+i,round(r,5),round(e,5)] for i,(r,e) in enumerate(zip(raw,enc))])
    store('壶汽与引灯.csv',['区域','帧','压片前灰度均值','成片灰度均值'],rows)
    report('壶汽与引灯.txt',notes)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('阶段',nargs='+',choices=['实机','别景实机'])
    ap.add_argument('--临时目录',type=Path,default=Path('/private/tmp/stl-art'))
    opt=ap.parse_args()
    for stage in opt.阶段:
        check(opt.临时目录,stage)
        if stage=='别景实机':details(opt.临时目录)

