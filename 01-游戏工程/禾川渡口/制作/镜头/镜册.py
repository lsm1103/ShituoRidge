"""用两份 Blender 实录轨迹更新本机可直接打开的镜册，只依赖 Python 标准库和 FFmpeg。"""
from pathlib import Path
import csv, json, math, re, subprocess as sp
from 成片 import PLAN, ROOT, DEST, RATE, TOTAL, FILES, WIDTH, SCAPE

def records(name):
    with (DEST/'测量'/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))

def preview(src,name):
    out=DEST/'小图'/name
    if not src.exists():return
    if out.exists() and out.stat().st_mtime>=src.stat().st_mtime:return
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(src),'-frames:v','1','-vf','scale=384:216:flags=lanczos','-q:v','3',str(out)],check=True)

def movement(rows,first,last):
    # 从重开的三维机位记录计算。只在连拍的 7、8 镜之间保留越过分镜的速度。
    def read(r):
        p=[float(r[k]) for k in ('横向','高度','纵深')]
        v=[float(r[k]) for k in ('朝右','朝上','朝前')]
        size=math.hypot(*v)
        return p,[a/size for a in v]
    out=[]
    for i in range(first-1,last):
        a,b=i-1,i
        if b==first-1 and first!=721:a,b=b,b+1
        (p,u),(q,v)=map(read,(rows[a],rows[b]))
        eye,direction=read(rows[i])
        yaw=math.degrees(math.atan2(direction[0],direction[2]))
        tilt=math.degrees(math.asin(direction[1]))
        arc=2*math.asin(min(1,math.dist(u,v)/2))
        out.append([*[round(number,3) for number in eye],
                    round(yaw,2),round(tilt,2),round(math.dist(p,q)*RATE,4),round(math.degrees(arc)*RATE,4)])
    return out

def side_views(shots):
    views=json.loads(Path(__file__).with_name('别景.json').read_text())
    rooms=json.loads((SCAPE/'VistaRoom.json').read_text())['shots']
    assert len(views)==len(rooms)==len(shots)
    other=[]
    for i,(s,v,r) in enumerate(zip(shots,views,rooms),1):
        assert s['name']==r['name']==v['shot'] and r['eye']==v['eye'] and r['aim']==v['aim'] and r['lens']==v['lens']
        label=f"{i:02d}-"+v['title']
        image=DEST/'别景'/(label+'.png')
        if not image.exists():image=DEST/'别景实机'/(label+'.png')
        preview(image,'别景'+label+'.jpg')
        x,y,z=(b-a for a,b in zip(v['eye'],v['aim']))
        pose=[*v['eye'],round(math.degrees(math.atan2(x,z)),2),
              round(math.degrees(math.atan2(y,math.hypot(x,z))),2),0,0]
        other.append({'label':label,'pose':pose,'name':v['title'],'mid':s['mid'],'lens':v['lens'],
                      'fov':round(math.degrees(2*math.atan(18/v['lens'])),1),
                      'focus':v['focus'],'stop':v['stop'],'range':r['roomMm']/1000,
                      'offset':round(math.dist(v['eye'],s['center']),2)})
    return other

def old_and_new():
    old=DEST.parent/'山岭与渡口'
    # 两期行走记录均以米为单位，位置保留两位小数。只说明记录精度内的差异。
    def marks(path):
        d={}
        for line in path.read_text().splitlines():
            if '落脚点' not in line or '镜头 (' not in line:continue
            key=line.split('　')[0]
            d[key]=[tuple(map(float,xyz.split(','))) for xyz in re.findall(r'\(([-., 0-9]+)\)',line)[:2]]
        return d
    a=marks(old/'记录/双景行走与镜头.txt')
    b=marks(DEST/'测量/山口实测.txt')
    pairs=[]
    for shot in sorted((DEST/'沿路').glob('*.jpg')):
        key=shot.stem
        if not (old/'实景'/(key+'.png')).is_file():raise ValueError('上版实景未找到 '+key)
        step,lens=[round(math.dist(x,y),2) for x,y in zip(a[key],b[key])]
        pairs.append({'label':key,'step':step,'lens':lens})
        preview(shot,'沿路'+key+'.jpg')
    return pairs

def passage():
    """通关片有独立的播放节奏，章节取合片时的真实时间，灯序和按键取游戏的同一轮记录。"""
    film=DEST/'行路/从山口到渡口.mp4'
    if not film.exists():return None
    rows=records('行路逐帧.csv')
    metadata=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','stream=width,height,nb_frames,avg_frame_rate:chapter=start_time,end_time:chapter_tags=title',
        '-of','json',str(film)]))
    v=metadata['streams'][0]
    rate,base=map(int,v['avg_frame_rate'].split('/'))
    fps=rate/base
    if int(v['nb_frames'])!=len(rows) or fps!=30:raise ValueError('通关片画面数与逐帧记录不符')
    lights=[int(b['帧']) for a,b in zip(rows,rows[1:]) if b['已亮灯']!=a['已亮灯']]
    taps=[int(row['帧']) for row in rows if row['交互键']=='1']
    parts=[[round(float(q['start_time'])*fps)+1,q['tags']['title']] for q in metadata['chapters']]
    if len(parts)!=7 or len(lights)!=8 or len(taps)!=5 or parts[0][0]!=1 or parts[-1][0]>len(rows):
        raise ValueError('需核对通关片章节、引灯或操作记录')
    return {'src':str(film.relative_to(DEST)),'fps':fps,'count':len(rows),'size':[v['width'],v['height']],
            'lamps':lights,'keys':taps,'chapters':parts}

def main():
    views=records('山岭机位.csv')+records('渡口机位.csv')
    if len(views)!=TOTAL:raise ValueError('镜头帧数不全')
    art=ROOT.parents[1]/'02-设计资料/入岭听泉'
    ref={p.stem[3:]:p.name for p in (art/'定景').glob('*.png')}
    study={}
    if (art/'取景复测.csv').is_file():
        with (art/'取景复测.csv').open(encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                if row.get('参考帧'):
                    study[row['场名']]={'scene':row['参考片段'],'frame':int(row['参考帧'])}
    (DEST/'小图').mkdir(exist_ok=True)
    output=[];frames=[]
    for s in PLAN:
        rows=views[s['first']-1:s['last']]
        frames.extend(movement(views,s['first'],s['last']))
        if not all(r['场名']==s['name'] and int(r['帧'])==s['first']+i for i,r in enumerate(rows)):raise ValueError(s['name'])
        xyz=[[float(r[k]) for k in ('横向','高度','纵深')] for r in rows]
        speeds=[math.dist(a,b)*RATE for a,b in zip(xyz,xyz[1:])]
        r=views[s['mid']-1]
        label=s['label']
        output.append({k:s[k] for k in ('name','place','seconds','lens','first','last','mid','label')}|{
            'ref':ref.get(s['name']),'study':study.get(s['name']),'fov':round(float(r['水平视角']),1),'length':round(sum(speeds)/RATE,2),
            'speed':[round(v,2) for v in (speeds[0],max(speeds),speeds[-1])],
            'center':[round(v,2) for v in xyz[len(xyz)//2]]
        })
        preview(DEST/'终渲'/(label+'.png'),label+'.jpg')
    journey=[p.stem for p in sorted((DEST/'行路').glob('*.jpg'))]
    for label in journey:preview(DEST/'行路'/(label+'.jpg'),'行路'+label+'.jpg')
    pairs=old_and_new()
    side=side_views(output)
    assert len(frames)==TOTAL
    files={k:name for k,name in FILES.items() if (DEST/k/name).is_file()}
    side_types=[k for k,path,ext in [('终渲','别景','.png'),('实机','别景实机','.png'),('灰模','别景灰模','.jpg')]
                if all((DEST/path/(s['label']+ext)).is_file() for s in side)]
    gallery={'rate':RATE,'total':TOTAL,'files':files,'widths':WIDTH,'shots':output,'play':journey,'pairs':pairs,'journey':passage(),
             'side':side,'sideTypes':side_types,'wave':(DEST/'测量/静潭原图.png').is_file(),'frames':frames}
    (DEST/'镜头表.js').write_text('const book = '+json.dumps(gallery,ensure_ascii=False,separators=(',',':'))+';\n')
    print(f'镜册收录 {len(output)} 镜、{len(side)} 处别景、{len(frames)} 帧轨迹、{len(ref)} 幅定景、{len(journey)} 幅行路记录、{len(pairs)} 组新旧实机。')

if __name__=='__main__':main()
