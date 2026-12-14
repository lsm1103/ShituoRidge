"""对两种预览窗的取景结果逐镜比较，两个目录均需有图片与《取景实测.csv》。"""
import argparse,csv,filecmp,subprocess as sp
from pathlib import Path
import numpy as np
from 成片 import DEST,PLAN
def views(folder):
    with (folder/'取景实测.csv').open(encoding='utf-8-sig') as f:
        return list(csv.reader(f))[1:]
def read(path):
    cmd=['ffmpeg','-nostdin','-loglevel','error','-xerror','-threads','1','-filter_threads','1','-i',str(path),
         '-pix_fmt','rgb24','-frames:v','1','-threads','1','-f','rawvideo','-']
    return np.frombuffer(sp.check_output(cmd),np.uint8).reshape(1440,2560,3)
def plate(path):
    with path.open('rb') as fp:raw=fp.read(24)
    size=(int.from_bytes(raw[16:20],'big'),int.from_bytes(raw[20:24],'big'))
    if raw[:8]!=b'\x89PNG\r\n\x1a\n' or size!=(2560,1440):raise ValueError(f'{path} 画幅异常')
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('预览甲',type=Path)
    parser.add_argument('预览乙',type=Path,nargs='?',default=DEST/'实机')
    parser.add_argument('--甲窗口',required=True)
    parser.add_argument('--乙窗口',required=True)
    parser.add_argument('--记录',action='store_true')
    opts=parser.parse_args()
    first,second=views(opts.预览甲),views(opts.预览乙)
    if [int(row[0]) for row in first]!=[s['mid'] for s in PLAN] or first!=second:raise ValueError('两份取景实测记录的帧号或相机不同')
    lines=['入岭听泉 · 预览窗口和影片画幅','',
       f'游戏预览窗口先后为 {opts.甲窗口} 和 {opts.乙窗口}。每个时刻请求正式留影相机独立绘制 2560 × 1440 的图像。',
       '两次拍摄的镜头编号、画面时刻、相机位置、光轴、焦距和横竖视角在记录精度内逐项相同。',
       '逐一核对两次拍摄的 PNG 画幅。对于文件内容不同的两张图，解码原始 RGB，比较每个像素的三色通道绝对差，量程为 0 至 255。','']
    identical=0;peak=0
    for index,row in enumerate(first,1):
        pair=[root/(f'{index:02d}-'+row[1]+'.png') for root in (opts.预览甲,opts.预览乙)]
        for path in pair:plate(path)
        if filecmp.cmp(*pair,shallow=False):difference=0;maximum=0
        else:
            data=np.abs(read(pair[0]).astype(np.int16)-read(pair[1]))
            difference=float(data.mean());maximum=int(data.max())
        peak=max(peak,difference)
        if not maximum:identical+=1
        lines.append(f'{row[1]}　第 {row[0]} 帧　均值 {difference:.6f}，最大通道差 {maximum}。')
    lines.extend(['',f'14 个机位中 {identical} 个逐像素相同。差异最大一景的通道差均值为 {peak:.6f}。'])
    print('\n'.join(lines[-3:]))
    if peak>1:raise ValueError('画面差异偏大，请复查画幅和反射相机')
    if opts.记录:(DEST/'测量/画幅复核.txt').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':main()
