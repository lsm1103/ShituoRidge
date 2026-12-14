"""沿实景中的同一批岩石、木料和墙面追踪明暗。只读取像素用于测量，不修改渲染图或影片。"""
import argparse
import csv
import subprocess
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
import cv2 as cv
from 验视差 import W, H, HALF, PLAN, STEP, DEST, FILES, readcameras
from 成片 import RATE, CACHE

OUT=DEST/'测量'
cv.setNumThreads(1)
size=(W,H)
poses=readcameras()

def screen(f,points):
    p=np.array(poses[f])
    z=p[3:6]/np.linalg.norm(p[3:6])
    x=np.cross([0,1,0],z)
    x/=np.linalg.norm(x)
    y=np.cross(z,x)
    pos=points-p[:3]
    return (np.array(size)-1)/2+(p[6]*W/36)*(pos@np.stack((x,-y)).T)/(pos@z)[:,None]

def tracks(shot,cache):
    f=shot['mid']
    with np.load(cache/'视差'/(shot['label']+'.npz')) as data:
        rays=data['rays']
        names=data['labels'][rays[:,8].astype(int)]
        if not np.allclose(data['poses'],[poses[f],poses[f+HALF]],rtol=0,atol=1e-5):raise ValueError('镜头已经改变，请先更新几何取样点')
    # 首先剔除木缝、边沿、深度陡变和装饰物，只选原地不动的大面。
    wall={'Crag','Layer','Lichen','Rift','Slate','Pine','Scarp','Cavern','Bark','Oak','Beam','Planks','Deck','Roof','Wall','Block','Brick','Mortar','Stone','Distant'}
    same=np.zeros((H,W),np.int32)-1
    depth=np.zeros((H,W),np.float32)
    x,y,ids=rays[:,[0,1,8]].T.astype(int)
    same[y,x]=ids
    depth[y,x]=rays[:,4]
    ok=np.array([t.split('·')[-1] in wall for t in names])
    for i,j in ((0,STEP),(STEP,0),(-STEP,0),(0,-STEP)):
        ok &= (same[y+j,x+i]==ids)&(np.abs(depth[y+j,x+i]-rays[:,4])<.09*rays[:,4])
    names=names[ok]
    rays=rays[ok]
    xy=np.array([screen(k,rays[:,5:8]) for k in range(f,f+HALF+1)],np.float32)
    if not len(names) or not np.allclose(xy[0],rays[:,:2],rtol=0,atol=.04) or not np.allclose(xy[-1],rays[:,2:4],rtol=0,atol=.04):
        raise ValueError('三维坐标与镜头不一致')
    if np.any(xy<6) or np.any(xy>np.array(size)-7):
        raise ValueError('跟踪位置已接近图像边界')
    return xy,names

def sample(xy,frames):
    mean=[]
    contrast=[]
    for k,frame in enumerate(frames):
        def look(img):
            return cv.remap(img,xy[k][:,None,:],None,cv.INTER_LINEAR)[:,0]
        f=frame.astype(np.float32)
        avg=look(cv.GaussianBlur(f,(11,11),1.75))
        sq=look(cv.GaussianBlur(f*f,(11,11),1.75))
        mean.append(avg)
        contrast.append(np.sqrt(np.maximum(0,sq-avg*avg)))
    if len(mean)!=HALF+1:raise ValueError("未能读完半秒")
    contrast=np.array(contrast)
    diff=np.diff(np.array(mean),axis=0)
    # 只记下变亮又变暗、变暗又变亮的幅度。匀速的曝光变化不计入。
    jump=np.where(diff[1:]*diff[:-1]<0,np.minimum(abs(diff[1:]),abs(diff[:-1])),0)
    return jump,np.max(contrast,axis=0)<12.

def played(shot,kind='实机',path=None,mid=None):
    pos=(mid if mid is not None else shot['mid']-1)/RATE
    src=path or DEST/kind/FILES[kind]
    data=subprocess.check_output([
        'ffmpeg','-nostdin','-v','error','-xerror','-filter_threads','1','-threads','2',
        '-ss',str(pos),'-i',str(src),'-an','-frames:v',str(1+HALF),
        '-vf',f'extractplanes=y,scale={W}:{H}:flags=area,format=gray','-threads','1','-f','rawvideo','-'])
    return np.frombuffer(data,np.uint8).reshape(1+HALF,H,W)

def evaluate(shot,cache,kind):
    xy,names=tracks(shot,cache)
    j,low=sample(xy,played(shot,kind))
    if not low.any():raise ValueError('没有合适的平缓纹理，请复核镜号与机位')
    k=int(np.argmax(np.where(low,j.max(axis=0),-1)))
    idx=int(j[:,k].argmax())+1
    return [kind,shot['label'],shot['mid'],len(names),int(low.sum()),
            *np.percentile(j[:,low],[95,99,100]).round(3),
            shot['mid']+idx,*xy[idx,k].round(1),names[k].rsplit('·',1)[0]]

def edges(arr):
    return np.hypot(cv.Sobel(arr,cv.CV_32F,1,0),cv.Sobel(arr,cv.CV_32F,0,1))

def compare(shot,cache):
    # 三次只改变轻量降噪的强度。采样位置和边缘区域在首组确定，后两组直接复用。
    fmt='scale=iw:ih:in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p'
    levels=[('初始','0.46:0.34:1.54:1.15'),('适中','0.46:0.34:4.6:3.2'),('较强','0.65:0.44:6.0:4.2')]
    xy,_=tracks(shot,cache)
    pic=cv.imread(str(DEST/'终渲'/(shot['label']+'.png')))
    if pic is None:raise ValueError('请先渲染主镜定格')
    ref=cv.resize(pic,size,interpolation=cv.INTER_AREA).astype(np.float32)
    ref=16+219/255*cv.transform(ref,np.array([[.0722,.7152,.2126]],np.float32))
    start=shot['mid']-14
    raw=cache/CACHE['终渲']
    if not all((raw/f'{i:05d}.jpg').is_file() for i in range(start,start+32)):
        raise ValueError(shot['label']+' 缺少连续的三十二帧')
    with TemporaryDirectory(dir=cache) as folder:
        movie=Path(folder)/'试片.mp4'
        for label,spec in levels:
            subprocess.run([
                'ffmpeg','-nostdin','-y','-v','error','-xerror','-threads','1','-filter_threads','1',
                '-framerate',str(RATE),'-start_number',str(start),'-i',str(raw/'%05d.jpg'),
                '-frames:v','32','-vf',fmt+',hqdn3d='+spec,'-c:v','libx264','-threads','2',
                '-preset','slow','-pix_fmt','yuv420p','-crf','14','-colorspace','bt709',
                '-color_trc','bt709','-color_primaries','bt709',str(movie)],check=True)
            out=played(shot,'终渲',movie,14)
            j,mask=sample(xy,out)
            if label=='初始':
                low=mask
                high=(edges(ref)>85)&(edges(out[0])>85)
                if not low.any() or not high.any():raise ValueError('缺少平缓面或显著边缘')
            diff=np.abs(out[0]-ref)
            yield [shot['label'],label,spec,int(low.sum()),*np.percentile(j[:,low],[95,99,100]).round(3),
                   int(high.sum()),round(float(edges(out[0])[high].mean()),3),
                   round(float(diff.mean()),3),round(float(np.mean(diff**2)**.5),3)]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--临时目录',type=Path,default=Path('/private/tmp/stl-art'))
    parser.add_argument('--镜号',type=int,nargs='+',choices=range(1,len(PLAN)+1))
    parser.add_argument('--试片',action='store_true',help='使用定格前后共 32 帧做局部试压，默认第 1、8、13 镜')
    parser.add_argument('--片源',choices=('终渲','实机'),nargs='+',default=['实机','终渲'])
    parser.add_argument('--记录',action='store_true')
    args=parser.parse_args()
    shots=args.镜号 or ([1,8,13] if args.试片 else range(1,len(PLAN)+1))
    if args.记录 and (args.镜号 or args.片源!=['实机','终渲']):
        parser.error('只在默认完整集合下保存记录，避免覆盖已有的整片结果')
    if args.试片:
        name='三档试片'
        rows=[['镜头','档位','降噪参数','低反差点数','九十五分位','九十九分位','最大单帧起伏',
               '边缘像素数','定格边缘强度','与静图亮度平均绝对差','与静图亮度均方根差']]
    else:
        name='定点明暗'
        rows=[['片源','镜头','起始帧','网格点数','低反差点数','九十五分位','九十九分位','最大单帧起伏',
               '峰值帧','横坐标','纵坐标','投影所在的网格']]
    for i in shots:
        shot=PLAN[i-1]
        if args.试片:
            results=compare(shot,args.临时目录)
        else:
            results=(evaluate(shot,args.临时目录,kind) for kind in args.片源)
        for r in results:
            print(*r,flush=True)
            rows.append(r)
    if args.记录:
        with (OUT/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            csv.writer(f).writerows(rows)
if __name__=='__main__':
    main()
