"""跟踪同一镜头中选定区域的特征。结果包含对象运动，不直接等同于景深或物距。"""
import argparse
import csv
from pathlib import Path
import cv2 as cv
import numpy as np

HERE=Path(__file__).resolve().parent
cv.setNumThreads(1)
# 左、上、右、下为画幅百分数。
AREAS=[
 (12.5,13.,'峡谷','左近壁',(5,12,34,95)),(12.5,13.,'峡谷','中央远峰',(51,23,62,54)),(12.5,13.,'峡谷','右崖标志',(64,38,72,57)),
 (16.5,17.,'崖面','左侧墙体',(7,8,36,78)),(16.5,17.,'崖面','中间远峰',(43,8,56,42)),(16.5,17.,'崖面','右崖标志',(64,28,76,59)),
 (25.5,26.,'林谷','左树冠',(20,5,42,38)),(25.5,26.,'林谷','天际缺口',(42,22,62,51)),(25.5,26.,'林谷','右坡',(70,9,95,38)),
 (35.2,35.7,'石窟','左侧雕面',(5,27,35,76)),(35.2,35.7,'石窟','中央座像',(40,24,59,66)),(35.2,35.7,'石窟','右侧岩顶',(76,12,95,64)),
 (42.,42.5,'层崖','左下立像',(25,39,36,66)),(42.,42.5,'层崖','高处龛群',(41,13,55,38)),(42.,42.5,'层崖','右下树冠',(53,59,78,88)),
 (51.5,52.,'落日','左侧岩面',(4,18,27,85)),(51.5,52.,'落日','中段檐口',(32,35,49,62)),(51.5,52.,'落日','右远坡',(77,18,95,47)),
 (104.4,104.9,'湖岸','前景树干',(45,36,95,80)),(104.4,104.9,'湖岸','水面屋顶',(17,47,36,69)),(104.4,104.9,'湖岸','远山',(51,3,88,33)),
 (129.3,129.6,'门灯','檐瓦',(24,4,75,17)),(129.3,129.6,'门灯','右侧石基',(74,42,94,71)),
 (263.5,264.,'院落','前景肩背',(17,28,41,68)),(263.5,264.,'院落','中景石桌',(51,48,65,83)),(263.5,264.,'院落','背景屋瓦',(52,5,93,21)),
 (269.5,270.,'退镜','前景石砖',(30,72,78,90)),(269.5,270.,'退镜','中央石桌',(43,48,64,62)),(269.5,270.,'退镜','远侧长墙',(57,15,97,30)),
]

def track(folder,t0,t1,rect):
    frames=[cv.imread(str(folder/f'{i:05}.jpg'),cv.IMREAD_GRAYSCALE) for i in range(round(t0*60),round(t1*60)+1,6)]
    if any(f is None for f in frames):raise FileNotFoundError('请先运行逐帧取样并指定 --previews')
    h,w=frames[0].shape
    x,y,r,b=np.rint(np.array(rect)*[w,h,w,h]/100).astype(int)
    mask=np.zeros((h,w),np.uint8)
    mask[y:b,x:r]=255
    pts=cv.goodFeaturesToTrack(frames[0],180,.015,4,mask=mask,blockSize=4)
    if pts is None:return [0,0]+['']*4
    a=pts.copy()
    cur=a.copy()
    kw=dict(winSize=(15,15),maxLevel=3,criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,20,.02))
    for x,y in zip(frames[:-1],frames[1:]):
        if len(a)<1:break
        nxt,st,err=cv.calcOpticalFlowPyrLK(x,y,cur,None,**kw)
        back,bt,_=cv.calcOpticalFlowPyrLK(y,x,nxt,None,**kw)
        ok=((st[:,0]>0)&(bt[:,0]>0)&(np.linalg.norm(cur-back,axis=2).ravel()<.75)&(err[:,0]<15))
        a,cur=a[ok],nxt[ok]
    if len(a)<6:return [len(pts),len(a)]+['']*4
    d=(cur[:,0]-a[:,0])*100./(t1-t0)
    v=np.linalg.norm(d,axis=1)/w
    return [len(pts),len(a),*[round(float(i),3) for i in [np.median(d[:,0])/w,np.median(d[:,1])/h,np.median(v),np.percentile(v,75)-np.percentile(v,25)]]]

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('previews',type=Path)
    opt=p.parse_args()
    with (HERE/'局部视差.csv').open('w',encoding='utf-8-sig',newline='') as file:
        writer=csv.writer(file,lineterminator='\n')
        writer.writerow(['起秒','止秒','场景','部位','左%','上%','右%','下%','初始点','留存点','右移%宽每秒','下移%高每秒','特征速度%宽每秒','速度四分位距'])
        for t0,t1,section,zone,rect in AREAS:
            writer.writerow([t0,t1,section,zone,*rect,*track(opt.previews,t0,t1,rect)])
