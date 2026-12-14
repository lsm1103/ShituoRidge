"""只读图片，按同一显示亮度测量框架汇总静帧。"""
import argparse
import csv
from pathlib import Path
import cv2 as cv
import numpy as np

def metric(f):
    im=cv.imread(str(f),cv.IMREAD_COLOR)
    if im is None:raise ValueError(f'无法读取 {f}')
    h,w=im.shape[:2]
    im=cv.resize(im,(512,288),interpolation=cv.INTER_AREA)
    y=cv.transform(im,np.array([[.0722,.7152,.2126]],np.float32))
    q=np.percentile(y,[5,50,95,99])
    dark=np.mean(y<32)*100.
    light=np.mean(y>=192)*100.
    b,g,r,_=cv.mean(im)
    bb,gg,rr=cv.split(im)
    chroma=cv.mean(cv.max(cv.max(bb,gg),rr)-cv.min(cv.min(bb,gg),rr))[0]
    warm=(rr.astype(float)>bb+36.) & (y>108)
    regions=[z.mean() for z in (y[:,:170],y[:,170:341],y[:,341:],y[:96,:],y[-96:,:])]
    edges=cv.mean(cv.absdiff(cv.GaussianBlur(y,(5,5),1.2),y))[0]
    return [f.stem,w,h,*[round(float(v),2) for v in (y.mean(),*q,dark,light,r,g,b,chroma,warm.mean()*100.,*regions,edges)]]

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folders',type=Path,nargs='+')
    p.add_argument('--output',type=Path,default=Path('静帧测量.csv'))
    args=p.parse_args()
    with args.output.open('w',encoding='utf-8-sig',newline='') as output:
        writer=csv.writer(output,lineterminator='\n')
        writer.writerow(('文件','宽','高','均亮','亮05','亮50','亮95','亮99','暗区%','亮区%','红','绿','蓝','平均色差','暖亮区%','左亮','中亮','右亮','上亮','下亮','纹理'))
        for folder in args.folders:
            for f in sorted(folder.iterdir()):
                if f.suffix.lower() in {'.jpg','.jpeg','.png','.webp'}:writer.writerow(metric(f))
