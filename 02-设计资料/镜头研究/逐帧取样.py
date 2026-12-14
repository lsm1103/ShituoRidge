"""只作本地分析，逐帧读入后立即释放。原片不会进入游戏与渲染工程。"""
from __future__ import annotations
import argparse
import csv
import json
import subprocess
import time
from pathlib import Path

import cv2 as cv
import numpy as np

HERE = Path(__file__).resolve().parent
SRC = HERE / "gamesci_2024PV08_ZH.mp4"
W,H = 512,288
PARAM = dict(winSize=(17,17),maxLevel=3,criteria=(cv.TERM_CRITERIA_EPS | cv.TERM_CRITERIA_COUNT,12,.05),minEigThreshold=7e-5)
cv.setNumThreads(1)
columns = ('帧','秒','均亮','亮05','亮50','亮95','亮99','暗区%','亮区%','红','绿','蓝','平均色差','亮部横%','亮部纵%','左亮','中亮','右亮','上亮','下亮',
           '帧差','直方差','匹配点','内点%','画面右移%每秒','画面下移%每秒','画面扩张%每秒','画面顺转度每秒','特征速度%宽每秒','拟合余差%宽每秒','纹理')

def raw_reader(source, hardware=False):
    p = subprocess.run(['ffprobe','-loglevel','error','-select_streams','v:0','-of','json','-show_entries','stream=width,height,nb_frames,duration,r_frame_rate,avg_frame_rate,color_space,color_range',str(source)],check=True,capture_output=True)
    meta=json.loads(p.stdout)['streams'][0]
    if meta['r_frame_rate']!=meta['avg_frame_rate'] or meta['width']*9!=meta['height']*16 or meta['color_space']!='bt709':
        raise ValueError('需要 16 比 9、恒定帧率的 BT.709 片源')
    a,b=map(int,meta['r_frame_rate'].split('/'))
    fps=a/b
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','4']
    if hardware:cmd.extend(['-hwaccel','videotoolbox'])
    cmd+=['-i',str(source),'-map','0:v:0','-an','-sn','-filter_threads','2','-vf',
          f'scale={W}:{H}:flags=area:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=full,format=bgr24',
          '-fps_mode','passthrough','-f','rawvideo','-']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=2*W*H*3) as proc:
        print(meta, flush=True)
        frame=0
        while data:=proc.stdout.read(W*H*3):
            if len(data)!=W*H*3:raise ValueError('读到不完整画面')
            yield frame,np.frombuffer(data,np.uint8).reshape(H,W,3),fps
            frame+=1
        if proc.wait()!=0 or frame!=int(meta['nb_frames']):raise ValueError('解码帧数不符')
        print(f'共解码 {frame} 帧',flush=True)

def motion(prev,im,fps):
    no=(0.,0.,np.nan,np.nan,np.nan,np.nan,np.nan,np.nan)
    if prev is None:return no
    pts = cv.goodFeaturesToTrack(prev,144,.012,14,blockSize=5)
    if pts is None or len(pts)<6:return no
    q,st,err = cv.calcOpticalFlowPyrLK(prev,im,pts,None,**PARAM)
    p,rs,re = cv.calcOpticalFlowPyrLK(im,prev,q,None,**PARAM)
    ok = ((st[:,0]>0)&(rs[:,0]>0)&(err[:,0]<18.)&(np.linalg.norm(pts-p,axis=2).ravel()<1.3))
    a,b=pts[ok,0],q[ok,0]
    if len(a)<6:return no
    mat,inside = cv.estimateAffinePartial2D(a,b,method=cv.RANSAC,ransacReprojThreshold=1.55,maxIters=350,confidence=.993,refineIters=5)
    if mat is None or not np.isfinite(mat).all():return no
    count=inside.sum()
    # 分母为所有起始特征点数。双向检验中失配的点同样降低可信度。
    score=count/len(pts)*100.
    shift=np.linalg.norm(b-a,axis=1)
    speed=np.median(shift)*fps*100./W
    residual=np.linalg.norm(b-(a@mat[:,:2].T+mat[:,2]),axis=1)
    left=np.median(residual)*fps*100./W
    if score<18 or count<9:return len(a),score,np.nan,np.nan,np.nan,np.nan,speed,left
    mid=np.array([W,H])*.5
    dx,dy=(mat[:,:2]@mid+mat[:,2]-mid) / [W,H] * fps * 100.
    scale=(np.hypot(*mat[:,0])-1.)*fps*100.
    turn=np.degrees(np.arctan2(mat[1,0],mat[0,0]))*fps
    return len(a),score,dx,dy,scale,turn,speed,left

def run(source,result,thumbs=None,hardware=False):
    start=time.monotonic()
    prev,ph=None,None
    if thumbs:thumbs.mkdir(parents=True,exist_ok=True)
    # 对每个通道独立取均值，使所得值仍按非线性视频信号量化。
    M=np.array([[.0722,.7152,.2126]],np.float32)
    with result.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(columns)
        for i,frame,fps in raw_reader(source,hardware):
            y=cv.transform(frame,M)
            hist=cv.calcHist([y],[0],None,[256],[0,256]).ravel().astype('float64')/y.size
            C=hist.cumsum()
            q=np.searchsorted(C,[.05,.5,.95,.99])
            dark=C[31]*100.
            light=(1.-C[191])*100.
            b,g,r,_=cv.mean(frame)
            bb,gg,rr=cv.split(frame)
            chroma=cv.mean(cv.max(cv.max(bb,gg),rr)-cv.min(cv.min(bb,gg),rr))[0]
            lit=cv.subtract(y,150)
            mom=cv.moments(lit)
            cx,cy=(mom['m10']/mom['m00']/W*100.,mom['m01']/mom['m00']/H*100.) if mom['m00']>1000 else (np.nan,np.nan)
            regions=[cv.mean(z)[0] for z in (y[:,:W//3],y[:,W//3:W*2//3],y[:,W*2//3:],y[:H//3,:],y[-H//3:,:])]
            diff=cv.mean(cv.absdiff(prev,y))[0] if prev is not None else 0
            hdiff=np.abs((hist-ph).reshape(32,8).sum(1)).sum()*.5 if ph is not None else 0
            metrics=motion(prev,y,fps)
            edges=cv.mean(cv.absdiff(cv.GaussianBlur(y,(5,5),1.2),y))[0]
            row=[i,i/fps,cv.mean(y)[0],*q,dark,light,r,g,b,chroma,cx,cy,*regions,diff,hdiff,*metrics,edges]
            assert len(row)==len(columns)
            writer.writerow([f'{x:.4f}'.rstrip('0').rstrip('.') if np.isfinite(x) else '' for x in row])
            if thumbs and i%6==0:
                cv.imwrite(str(thumbs/f'{i:05}.jpg'),frame,[cv.IMWRITE_JPEG_QUALITY,88])
            prev,ph=y,hist
            if i%600==0:
                f.flush()
                print(f'{i} 帧，已用 {time.monotonic()-start:.2f} 秒',flush=True)
    print(f'总用时 {time.monotonic()-start:.2f} 秒',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=SRC)
    p.add_argument('--output',type=Path,default=HERE/'逐帧测量.csv')
    p.add_argument('--previews',type=Path,help='每隔六帧输出一张临时缩图，供人工检查')
    p.add_argument('--hardware',action='store_true',help='使用苹果硬件解码')
    opt=p.parse_args()
    run(opt.source,opt.output,opt.previews,opt.hardware)
