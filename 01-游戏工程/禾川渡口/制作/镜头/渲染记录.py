"""在清理临时序列以前，从 Blender 原始帧头读取拍摄机位、时间线、画幅、采样上限和渲染用时。"""
from pathlib import Path
from collections import Counter
from statistics import median
import argparse, csv, json, math, struct
from 成片 import HERE, DEST, PLAN, TOTAL, CACHE, WIDTH, frame_size

OUT = DEST / '测量'
BASE = ('初见狮驼岭', '禾川渡口')


def metadata(path):
    # 直接读取 JPEG 的注释段或 PNG 的文本块，不依赖文件名称猜测帧号。
    fields = {}
    with path.open('rb') as fp:
        if fp.read(2) == b'\xff\xd8':
            while True:
                tag = fp.read(2)
                if len(tag)!=2 or tag[0]!=0xff or tag[1] in (0xda,0xd9):
                    break
                n = int.from_bytes(fp.read(2),'big')
                if n<2:
                    raise ValueError(f'{path} 的帧头不完整')
                data = fp.read(n-2)
                if tag[1]==0xfe and data.startswith(b'Blender:'):
                    k,v = data[8:].decode('utf-8').split(':',1)
                    fields[k] = v
            size = frame_size(path)
        else:
            fp.seek(0)
            if fp.read(8)!=b'\x89PNG\r\n\x1a\n':
                raise ValueError(f'{path} 不是可用的原始帧')
            size = None
            while True:
                n,tag = struct.unpack('>I4s',fp.read(8))
                if tag in (b'IDAT',b'IEND'):
                    break
                if tag==b'IHDR':
                    size = struct.unpack('>II',fp.read(8))
                    fp.seek(n-8,1)
                elif tag==b'tEXt':
                    k,v = fp.read(n).decode('utf-8').split('\x00',1)
                    fields[k] = v
                else:
                    fp.seek(n,1)
                fp.seek(4,1)
    return size,fields


def elapsed(string):
    s=0.
    for item in string.split(':'):
        s=s*60+float(item)
    if not math.isfinite(s) or s<=0:
        raise ValueError(f'帧头中的时间有误 {string}')
    return s


def inspect(stage,path,cam,model,index):
    size,m = metadata(path)
    w = WIDTH[stage]
    if size!=(w,w*9//16) or m['Camera']!=cam or int(m['Frame'])!=index:
        raise ValueError(f'{path} 分辨率、相机或帧号与分镜不符')
    if Path(m['File']).name!=model+'.blend' or m['Scene']!=model+' · 第九声':
        raise ValueError(f'{path} 未来自目标总景')
    count = int(m['cycles.ViewLayer.samples'])
    if count<=0 or stage!='终渲' and count!=64:
        raise ValueError(f'{path} 采样上限异常 {count}')
    return [stage if stage!='终渲' else '影片',index,cam,m['Scene'],*size,count,elapsed(m['RenderTime'])]


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--临时目录',type=Path,default=Path('/private/tmp/stl-art'))
    ap.add_argument('--记录',action='store_true',help='全部镜头完成后才把结果写入影册')
    args=ap.parse_args()
    folder = args.临时目录 / CACHE['终渲']
    views = json.loads((HERE/'别景.json').read_text())
    if len(views)!=len(PLAN):
        raise ValueError('别景数量改变，请核对分镜')
    cards,frames=[],[]
    for j,s in enumerate(PLAN):
        model=BASE[s['place']]
        side=f"{j+1:02d}-"+views[j]['title']
        for stage,d,name in (('定景','终渲',s['label']),('别景','别景',side)):
            cards.append(inspect(stage,DEST/d/(name+'.png'),name,model,s['mid']))
        for num in range(s['first'],s['last']+1):
            file=folder/f'{num:05d}.jpg'
            if file.is_file():
                frames.append(inspect('终渲',file,s['label'],model,num))
    print(f'静帧已经核对 {len(cards)} 张，影片已核对 {len(frames)} / {TOTAL} 帧。')
    if not args.记录:
        return
    if len(frames)!=TOTAL:
        raise ValueError('序列尚未完成，保留已有的正式记录')
    limit=Counter(r[-2] for r in frames)
    summary=['入岭听泉 · 离线渲染记录','',
        '逐一读取封装影片前的 JPEG 帧和正式 PNG 静图。核对帧号、总景、相机名和画幅。采样列取自 Cycles 的帧头，是每像素采样上限，实际计算会自适应提前停止。',
        f'主镜与别景共 {len(cards)} 张原生 2560 × 1440，采样上限均为 64。影片 {len(frames)} 帧，每帧 {frames[0][4]} × {frames[0][5]}。'+ '、'.join(f'上限为 {n} 的有 {k} 帧' for n,k in sorted(limit.items()))+'。',
        '以下只相加本片采用的帧头所记耗时。未计入试装、重拍中舍弃的帧、进程启动、编码和实机录制。文件中的时间来自 Blender 的计时器，帧内暂停也可能计入其中，不能直接当作显卡工作时长。','']
    for title,data in [('静图',cards),('影片',frames)]:
        t=[r[-1] for r in data]
        summary.append(f'{title}累计 {sum(t)/3600:.2f} 小时。单张中位用时 {median(t):.2f} 秒。')
    for s in PLAN:
        t=[r[-1] for r in frames if r[2]==s['label']]
        summary.append(f"{s['label']}　{s['first']} 至 {s['last']} 帧，单帧中位用时 {median(t):.2f} 秒。")
    with (OUT/'离线逐帧记录.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(('种类','帧号','相机','总景','宽','高','采样上限','渲染用时秒'))
        out.writerows(cards+frames)
    (OUT/'离线渲染记录.txt').write_text('\n'.join(summary)+'\n')
    print('\n'.join(summary[6:8]))


if __name__=='__main__':
    main()
