"""从本地逐帧表和人工笔记生成浏览器可用的紧凑索引及分段统计。"""
import base64
import csv
import json
from pathlib import Path
import struct
import subprocess

import numpy as np

HERE=Path(__file__).resolve().parent
FPS=60
SOURCE=HERE/'gamesci_2024PV08_ZH.mp4'

def med(w):
    return np.median(np.lib.stride_tricks.sliding_window_view(np.pad(w,(6,6),mode='edge'),13),axis=1)

def candidates(x):
    """候选帧只表示变化强，不假定每次都是剪切。"""
    d,z,q=x[:,20],x[:,21],x[:,23]
    dr=(d+3)/(med(d)+3)
    zr=(z+.03)/(med(z)+.03)
    score=(1-q/100)*(.5*dr+.5*zr)*np.minimum((d+z*40)/12,1.)
    found=np.where((score>=2.1)|((q<12)&(z>.11)&(d>12))|((q==0)&(d>16)&(dr>1.25)))[0]
    sel=[]
    for i in found:
        if sel and i-sel[-1]<9:
            if score[i]>score[sel[-1]]:sel[-1]=int(i)
        else:sel.append(int(i))
    return sel

def fmt(i):
    return f'{i//3600:02d}:{i%3600/60:06.3f}'

def quant(x,p):
    return round(float(np.percentile(x,p)),2) if len(x) else None

def check_time(n):
    r=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=time_base,nb_frames,r_frame_rate:packet=pts,duration','-of','json',str(SOURCE)],capture_output=True,check=True)
    d=json.loads(r.stdout)
    st=d['streams'][0]
    assert st['time_base']=='1/60000' and int(st['nb_frames'])==n and st['r_frame_rate']=='60/1'
    assert sorted(int(k['pts']) for k in d['packets'])==list(range(0,n*1000,1000))
    assert all(int(k['duration'])==1000 for k in d['packets'])

def read(name,sep=','):
    with (HERE/name).open(encoding='utf-8-sig') as f:return list(csv.reader(f,delimiter=sep))[1:]

def make():
    x=np.genfromtxt(HERE/'逐帧测量.csv',skip_header=1,delimiter=',',encoding='utf-8-sig')
    n=len(x)
    assert n==17148 and np.all(x[:,0]==np.arange(n)) and np.max(np.abs(x[:,0]/FPS-x[:,1]))<.000051
    check_time(n)
    notes=read('读片笔记.tsv','\t')
    assert notes[0][0]=='0' and all(len(m)==9 for m in notes)
    cuts=candidates(x)
    ranges=[]
    for j,row in enumerate(notes):
        a,v=map(int,row[:2])
        b=int(notes[j+1][0]) if j+1<len(notes) else n
        assert a<=v<b and b>a
        z=x[a:b]
        motion=z[1:][(z[1:,23]>=35)&np.isfinite(z[1:,24:29]).all(axis=1)]
        stat={k:quant(z[:,i],50) for i,k in [(2,'mean'),(3,'low'),(4,'mid'),(5,'high'),(7,'dark'),(8,'light'),(9,'r'),(10,'g'),(11,'b'),(30,'detail')]}
        stat.update({k:quant(motion[:,i],p) for k,i,p in [('speed10',28,10),('speed50',28,50),('speed90',28,90),('right',24,50),('down',25,50),('zoom',26,50),('roll',27,50)]})
        stat['valid']=round(100*len(motion)/max(1,len(z)-1),2)
        ranges.append(dict(start=a,end=b,key=v,kind=row[2],name=row[3],lens=row[4],notes=row[5:],stats=stat,changes=[i for i in cuts if a<=i<b]))
    with (HERE/'分段测量.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(('序号','片段','类别','起点','终点不含','时长秒','起帧','末帧含','查看帧','试拍毫米','均亮','亮05','亮50','亮95','暗区%','亮区%','红','绿','蓝','纹理','速度10','速度50','速度90','右移%宽每秒','下移%高每秒','扩张%每秒','顺转度每秒','有效运动%','变化候选帧','构图与尺度','机位与运动','光色与表面','狮驼岭的检验点'))
        for j,m in enumerate(ranges):
            a,b=m['start'],m['end']
            out.writerow((j+1,m['name'],m['kind'],fmt(a),fmt(b),round((b-a)/60,4),a,b-1,m['key'],m['lens'],*m['stats'].values(),' '.join(map(str,m['changes'])),*m['notes']))
    # 亮度与色值 8 位，面积占比精确至 0.01%，速度为百分之一画宽每秒。
    packed=bytearray()
    for z in x:
        valid=z[23]>=35 and np.isfinite(z[24:29]).all()
        speed=min(65534,round(z[28]*100)) if valid else 65535
        packed+=struct.pack('<9B3H',*[round(z[k]) for k in [2,3,4,5,9,10,11,23,20]],round(z[7]*100),round(z[8]*100),speed)
    assert len(packed)==15*n
    payload=dict(parts=ranges,n=n,cuts=cuts,fields=read('局部视差.csv'),measure=base64.b64encode(packed).decode('ascii'))
    data='const reviewData='+json.dumps(payload,ensure_ascii=False,allow_nan=False,separators=(',',':'))+';\n'
    (HERE/'分镜索引.js').write_text(data,encoding='utf-8')
    print(f'已验证 {n} 帧，{len(notes)} 段，{len(cuts)} 处强变化候选，{len(payload["fields"])} 组局部跟踪。')

if __name__=='__main__':make()
