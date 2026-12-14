"""从采样列直接提取同一帧和同一对部位的修前、修后数据。"""
from pathlib import Path
BASE=Path(__file__).resolve().parents[3]/'实机记录/角色复核'
# 帧号沿用采样文件，从零开始。展示时加一，以便在制作时间线上查找。
views=[
 ('举铃','缺耳提铃','左手×右手',38,(.01,1.206,.236),.782,19,14),
 ('蓝补丁','阿衡扯袖','左手×右袖',163,(.128,1.314,.137),.629,34,10),
 ('步行与起跳','缺耳迈步','右手×右腿',17,(.198,.8,.064),.542,41,16),
 ('船客1','船客落座','左手×右袖',27,(.0,1.07,.256),.872,24,28),
 ('撑篙','船工撑篙','左手×头颈',91,(.0,1.456,.264),.955,-43,1),
 ('核账','账房核账','左手×右手',95,(.0,1.191,.255),.641,18,-13)]
def compare(spec):
    clip,title,group,frame,*_=spec
    columns=[]
    for edition in ('初版','新版'):
        with (BASE/edition/(clip+'.tsv')).open() as fp:
            i=fp.readline().strip().split('\t').index(group)
            columns.append([int(line.split('\t')[i]) for line in fp if line.strip()])
    n=min(map(len,columns))
    if frame>=n:raise ValueError(clip+'采样长度不足')
    return [clip,title,group,frame+1,n,*[sum(x>0 for x in a[:n]) for a in columns],*[a[frame] for a in columns]]
if __name__=='__main__':
    for item in views:print(*compare(item))
