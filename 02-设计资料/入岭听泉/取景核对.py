"""复核《入岭听泉》的机位与画面。默认只读，结果发往标准输出。

python3 -B 取景核对.py                             核对离线轨迹，31 列
python3 -B 取景核对.py --样片 目录                  主镜试片与定景，47 列
python3 -B 取景核对.py --完整 --镜号 13 --局部       只解码第 13 镜的图
python3 -B 取景核对.py --完整 --输出 候选.csv        根据本轮四组图和六幅定景重算 81 列

完整模式使用两份总景导出的机位、实机主片和别景片的逐帧表、游戏留影表。
请在重拍和导入留影结束后运行。脚本核对镜号、帧时刻、镜位、标题与尺寸，
无法仅靠文件名识别机位相同的旧景。复看实际画面后再更新手记中的人工读点和评价。
"""
import argparse
import csv
import json
import math
import statistics
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[1] / '01-游戏工程/禾川渡口'
RECORD = GAME / '实机记录/入岭听泉'
STUDY = HERE.parent / '镜头研究'
ROUTE = GAME / 'Hechuan/Assets/Resources/Scape/Journey.json'
# 原预告表序号用于回看方法。只有六个镜头有同名定景。
REFERENCE = (7, 11, 13, 3, 37, 69, 35, 9, 10, 86, 49, 41, 23, 30)
IMAGE_FIELDS = '亮05 亮50 亮95 暗部百分比 亮部百分比 暖亮百分比 底四分之一亮50'.split()
EXTRA_FIELDS = ('主镜离线与实机最大位置差毫米 主镜离线与实机最大朝向差度 '
                '别景标题 别景定格帧 别景焦距毫米 别景机位 别景偏航 别景仰角 '
                '别景离线与实机位置差毫米 别景离线与实机朝向差度').split()


def image_header(prefix):
    file = '定景' if prefix == '定景' else prefix + '取样文件'
    return [file, *(prefix + key for key in IMAGE_FIELDS)]


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def norm(v):
    return math.sqrt(sum(a*a for a in v))


def subtract(a,b):
    return tuple(x-y for x,y in zip(a,b))


def angle(a,b):
    cross = [a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3)]
    return math.degrees(math.atan2(norm(cross),sum(x*y for x,y in zip(a,b))))


def pan(heading):
    x,y,z = heading
    return math.degrees(math.atan2(x,z)), math.degrees(math.atan2(y,math.hypot(x,z)))


def point(controls,u):
    return [(1-u)**2*controls[i]+2*u*(1-u)*controls[i+3]+u*u*controls[i+6] for i in range(3)]


def sample_image(path, *, regions=()):
    # 固定同一采样尺寸。只解码和统计图像，不改写图像。
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-filter_threads','1','-i',str(path),
         '-vf','scale=512:288:flags=area','-frames:v','1','-threads','1','-pix_fmt','rgb24','-f','rawvideo','pipe:1']
    pix=subprocess.check_output(cmd)
    n=512*288
    if len(pix)!=n*3:raise ValueError(f'读取图像失败 {path}')
    dark=light=warm=0
    y=[]
    for r,g,b in zip(pix[0::3],pix[1::3],pix[2::3]):
        k=(2126*r+7152*g+722*b)/10000
        dark+=k<32
        light+=k>=192
        warm+=k>=128 and r-b>45 and r-g>12
        y.append(k)
    if regions:
        report_regions(path,pix,y,regions)
    ground=statistics.median(y[-72*512:])
    y.sort()
    return [round(y[int((n-1)*q)],1) for q in (.05,.5,.95)]+[
        round(dark*100/n,2),round(light*100/n,2),round(warm*100/n,2),round(ground,1)]


def measure(route,rows,samples,door):
    rate=route['rate']
    index=0
    previous=None
    footage=read(STUDY/'分段测量.csv')
    head=('镜号 场名 首帧 中帧 末帧 起秒 结束秒不含 毫米 水平视角 垂直视角 '
          '起位 中位 末位 起偏航 末偏航 起仰角 末仰角 路程米 首速 峰速 末速 峰速帧 '
          '光轴峰值度每秒 前镜末至本镜首米 前镜末至本镜首光轴夹角 '
          '逐帧最大位置误差毫米 逐帧最大方向误差度 参考片段 参考帧 参考片试拍毫米 参考画宽百分比每秒').split()
    if samples:head+=image_header('')+image_header('定景')
    yield head
    for no,shot in enumerate(route['shots'],1):
        name=shot['name']
        count=round(rate*shot['seconds'])
        lens=shot['lens']
        ref=footage[REFERENCE[no-1]-1]
        middle=index+1+count//2
        fx,fy=(2*math.degrees(math.atan(h/lens)) for h in (18,10.125))
        p=[];d=[];errors=[];angles=[]
        for j in range(count):
            t=j/(count-1)
            u=.48*t+.52*t*t*(3-2*t)
            pos=point(shot['path'],u)
            aim=point(shot['aim'],u)
            if rows is None:
                view=subtract(aim,pos)
                p.append(pos)
                d.append([v/norm(view) for v in view])
                continue
            if index+j>=len(rows):
                raise ValueError(f'{name} 缺少第 {index+j+1} 帧的记录')
            row=rows[index+j]
            if (int(row['帧'])!=index+j+1 or row['场名']!=name
                    or abs(float(row['时间秒'])-(index+j)/rate)>1.e-5):
                raise ValueError(f'{name} 第 {j+index+1} 帧的时间或编号不符')
            p.append(tuple(float(row[k]) for k in ('横向','高度','纵深')))
            d.append(tuple(float(row[k]) for k in ('朝右','朝上','朝前')))
            errors.append(norm(subtract(pos,p[-1])))
            angles.append(angle(subtract(aim,pos),d[-1]))
            for key,h in (('水平视角',18),('垂直视角',10.125)):
                if abs(float(row[key])-2*math.degrees(math.atan(h/lens)))>.001:
                    raise ValueError(f'{name} 的视角与 16 比 9 曲线不一致')
            if abs(float(row['焦距毫米'])-lens)>.001:raise ValueError(f'{name} 焦距不符')
        if errors and (max(errors)>.0001 or max(angles)>.001):
            raise ValueError(f'{name} 的机位记录与当前曲线不同步，请先重新导出机位记录')
        lengths=[norm(subtract(a,b)) for a,b in zip(p,p[1:])]
        speeds=[v*rate for v in lengths]
        turns=[angle(a,b)*rate for a,b in zip(d,d[1:])]
        jump=turn=''
        if previous:
            if previous[0]==shot['place']:
                jump=round(norm(subtract(p[0],previous[1])),3)
                turn=round(angle(previous[2],d[0]),3)
            else:jump=turn='换场'
        previous=shot['place'],p[-1],d[-1]
        pos=[' / '.join(f'{v:.3f}' for v in item) for item in (p[0],p[count//2],p[-1])]
        data=[no,name,index+1,middle,index+count,index/rate,(index+count)/rate,lens,
              round(fx,2),round(fy,2),*pos,
              *[round(pan(d[j])[a],2) for a in (0,1) for j in (0,-1)],
              round(sum(lengths),3),round(speeds[0],3),round(max(speeds),3),round(speeds[-1],3),
              index+2+speeds.index(max(speeds)),round(max(turns),3),jump,turn,
              round(max(errors)*1000,5) if errors else '未比对',
              round(max(angles),7) if angles else '未比对',ref['片段'],ref['查看帧'],ref['试拍毫米'],ref['速度50']]
        if samples:
            path=samples/f'{no:02d}-{name}.png'
            if no==6 and door:path=door/f'{no:02d}-{name}-{middle:04d}.png'
            candidate=next((HERE/'定景').glob('??-'+name+'.png'),None)
            data.extend([path.name,*sample_image(path)])
            data.extend([candidate.name,*sample_image(candidate)] if candidate else ['']*(1+len(IMAGE_FIELDS)))
        yield data
        index+=count
    if rows is not None and index!=len(rows):raise ValueError('镜头总长与取样帧数不符')


# 《取景手记》中的六个框。按缩小图计，左上角为原点，不含右边和下边。
REGIONS = {
    1: [('左谷云隙',114,58,204,108)],
    3: [('桥板中央',208,188,280,272)],
    4: [('左下树根',64,190,124,232)],
    8: [('天窗下的瀑口',348,28,414,80)],
    13: [('全幅',0,0,512,288), ('左岸上层窗',12,48,172,92), ('船灯及篷口',320,130,390,160)],
}


def report_regions(path,pixels,y,regions):
    for name,x1,y1,x2,y2 in regions:
        values=[]
        light=warm=0
        for j in range(y1,y2):
            for i in range(512*j+x1,512*j+x2):
                r,g,b=pixels[3*i:3*i+3]
                values.append(y[i])
                light+=y[i]>=192
                warm+=y[i]>=128 and r-b>45 and r-g>12
        n=len(values)
        print(f'{path.parent.name}/{path.name}　{name}　亮度中位 {statistics.median(values):.1f}，'
              f'亮部 {light}/{n}（{100*light/n:.2f}%），暖亮 {warm}/{n}（{100*warm/n:.2f}%）',
              file=sys.stderr)


def camera(row,label):
    p=tuple(float(row[k]) for k in ('横向','高度','纵深'))
    d=tuple(float(row[k]) for k in ('朝右','朝上','朝前'))
    lens=float(row['焦距毫米'])
    if not all(map(math.isfinite,(*p,*d,lens))) or lens<=0 or abs(norm(d)-1)>.0001:
        raise ValueError(f'{label} 的坐标、朝向或焦距无效')
    if '帧' in row:
        for key,half in (('水平视角',18),('垂直视角',10.125)):
            if not abs(float(row[key])-2*math.degrees(math.atan(half/lens)))<.001:
                raise ValueError(f'{label} {key}与焦距不符')
    return p,d,lens


def deviation(a,b,label):
    # 两份表的坐标单位是米。沿用原复测的容差，先比较原值，最后才舍入。
    distance=norm(subtract(a[0],b[0]))*1000
    turn=angle(a[1],b[1])
    if distance>=.1 or turn>=.001 or abs(a[2]-b[2])>=.001:
        raise ValueError(f'{label} 机位不同步，位置差 {distance:.6f} 毫米，'
                         f'方向差 {turn:.8f} 度，焦距差 {abs(a[2]-b[2]):.6f} 毫米')
    return distance,turn


def camera_fields(table,offline,folder):
    # 主镜按全段取两个独立峰值。别景按总景定格和游戏留影对照，
    # 再核对别景片每一帧均停留在该留影机位。
    main=read(folder/'实机机位.csv')
    fixed=read(folder/'别景实机机位.csv')
    sides=read(folder/'山岭别景.csv')+read(folder/'渡口别景.csv')
    photos=read(folder/'留影机位.csv')
    plans=json.loads((GAME/'制作/镜头/别景.json').read_text(encoding='utf-8-sig'))
    if not len(offline)==len(main)==len(fixed):
        raise ValueError('两部实机逐帧表与总景的帧数不符')
    if not len(table)==len(sides)==len(photos)==len(plans)==len(REFERENCE):
        raise ValueError('分镜、别景、留影或参考片段的镜头数不符')
    result=[]
    for row,side,photo,plan in zip(table,sides,photos,plans):
        no,name,first,mid,last=row[:5]
        for item in (side,photo):
            if (int(item['编号']),item['原镜'],int(item['定格帧']))!=(no,name,mid):
                raise ValueError(f'{name} 的别景或留影编号、原镜、定格时刻不符')
        if plan['shot']!=name or plan['title']!=side['标题']:
            raise ValueError(f'{name} 的别景标题与分镜不一致')
        scene=camera(side,name+'别景')
        still=camera(photo,name+'留影')
        aim=subtract(plan['aim'],plan['eye'])
        if norm(aim)==0:
            raise ValueError(f'{name} 别景的观察目标与机位重合')
        deviation(scene,(plan['eye'],aim,plan['lens']),name+'别景与分镜')
        gap,arc=deviation(scene,still,name+'别景与留影')
        distances=[]
        turns=[]
        for i in range(first-1,last):
            label=f'{name} 第 {i+1} 帧'
            for item in (main[i],fixed[i]):
                if (int(item['帧'])!=i+1 or item['场名']!=name
                        or float(item['时间秒'])!=float(offline[i]['时间秒'])):
                    raise ValueError(f'{label} 的实机编号、场名或时间不符')
            diff,turn=deviation(camera(offline[i],label),camera(main[i],label),label+'主镜')
            distances.append(diff)
            turns.append(turn)
            deviation(camera(fixed[i],label),still,label+'别景与留影')
        result.append([round(max(distances),6),round(max(turns),8),side['标题'],mid,
                       round(scene[2],3),' / '.join(f'{v:.3f}' for v in scene[0]),
                       *[round(v,3) for v in pan(scene[1])],round(gap,6),round(arc,8)])
    return result


def image_stamp(path):
    stat=path.stat()
    return stat.st_ino,stat.st_size,stat.st_mtime_ns


def check_png(path,size):
    with path.open('rb') as f:
        header=f.read(24)
        if (len(header)!=24 or header[:8]!=b'\x89PNG\r\n\x1a\n' or header[12:16]!=b'IHDR'
                or struct.unpack('>II',header[16:])!=size):
            raise ValueError(f'{path} 需要 {size[0]} × {size[1]} 的 PNG 原图')
        f.seek(-12,2)
        if f.read(12)!=b'\x00\x00\x00\x00IEND\xaeB\x60\x82':
            raise ValueError(f'{path} 未完整写出')


def full_table(route,offline,selected=None,regions=False):
    head,*table=measure(route,offline,None,None)
    extra=camera_fields(table,offline,RECORD/'测量')
    for prefix in ('','定景','实机','别景','别景实机'):
        head.extend(image_header(prefix))
    head.extend(EXTRA_FIELDS)
    # 定景名称与场名对应，编号顺序与主镜不同。另八镜留空。
    refs={}
    for path in (HERE/'定景').glob('[0-9][0-9]-*.png'):
        name=path.stem[3:]
        if name in refs:
            raise ValueError(f'{name} 有多幅同名定景')
        refs[name]=path
    if len(refs)!=6 or not refs.keys() <= {r[1] for r in table}:
        raise ValueError('六幅同名定景有缺失或名称与分镜不符')
    jobs=[]
    stamps={}
    for row,tail in zip(table,extra):
        no,name=row[:2]
        if selected and no not in selected:
            continue
        main=f'{no:02d}-{name}.png'
        side=f'{no:02d}-{tail[2]}.png'
        images=[RECORD/'终渲'/main,refs.get(name),RECORD/'实机'/main,
                RECORD/'别景'/side,RECORD/'别景实机'/side]
        for path in images:
            if path:
                stamps[path]=image_stamp(path)
                check_png(path,(1672,941) if path==refs.get(name) else (2560,1440))
        jobs.append((row,images,tail))
    out=[head]
    for row,images,tail in jobs:
        data=row.copy()
        for path in images:
            if not path:
                data.extend(['']*(1+len(IMAGE_FIELDS)))
                continue
            boxes=REGIONS.get(row[0],()) if regions and path.parent.name in ('终渲','实机') else ()
            data.extend([path.name,*sample_image(path,regions=boxes)])
        data.extend(tail)
        if len(data)!=len(head) or len(head)!=81:
            raise ValueError(f'{row[1]} 复测字段数量不符')
        out.append(data)
    for path,stamp in stamps.items():
        if image_stamp(path)!=stamp:
            raise ValueError(f'{path} 在取样期间已更换，请等重拍结束再复测')
    return out


def save_table(path,table):
    # 完成全部计算后才生成文件。中断或遇到缺图时保留原来的正式表。
    if path.suffix.lower()!='.csv':
        raise ValueError('输出文件请使用 .csv 后缀')
    if path.exists() and path.stat().st_size:
        with path.open(encoding='utf-8-sig',newline='') as f:
            old=csv.reader(f)
            if next(old,None)!=table[0]:
                raise ValueError(f'{path} 已有其他格式的数据，请另选输出文件')
            if [r[0] for r in old]!=[str(r[0]) for r in table[1:]]:
                raise ValueError(f'{path} 与本次测量的镜号范围不符，请另选输出文件')
    tmp=None
    try:
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8-sig',newline='',
                                         dir=path.parent,delete=False) as fp:
            tmp=Path(fp.name)
            csv.writer(fp,lineterminator='\n').writerows(table)
        tmp.replace(path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--仅曲线',action='store_true',help='只根据当前分镜试算，误差栏标记为未比对')
    parser.add_argument('--样片',type=Path,help='按镜号和场名存放的中帧图目录')
    parser.add_argument('--铜门',type=Path,help='第六镜另用带帧号的样片目录')
    parser.add_argument('--完整',action='store_true',help='复核四组画面与六张定景，生成完整 81 列')
    parser.add_argument('--镜号',type=int,nargs='+',metavar='编号',choices=range(1,len(REFERENCE)+1),
                        help='完整模式下只读指定镜号的图片，机位仍逐帧核对')
    parser.add_argument('--局部',action='store_true',help='在标准错误流列出手记的局部统计，不改变表格列数')
    parser.add_argument('--输出',type=Path,help='完整模式写入指定的 CSV，默认只输出到终端')
    args=parser.parse_args()
    if args.完整 and (args.仅曲线 or args.样片 or args.铜门):
        parser.error('完整复测使用正式的四组图和机位表，请勿同时指定试镜选项')
    if not args.完整 and (args.镜号 or args.局部 or args.输出):
        parser.error('--镜号、--局部和 --输出 需要配合 --完整 使用')
    try:
        rows=None if args.仅曲线 else read(RECORD/'测量/山岭机位.csv')+read(RECORD/'测量/渡口机位.csv')
        route=json.loads(ROUTE.read_text(encoding='utf-8-sig'))
        if args.完整:
            table=full_table(route,rows,args.镜号,args.局部)
        else:
            table=list(measure(route,rows,args.样片,args.铜门))
        if args.输出:
            save_table(args.输出,table)
            print(f'已写出 {len(table)-1} 镜、{len(table[0])} 列到 {args.输出}',file=sys.stderr)
        else:
            csv.writer(sys.stdout,lineterminator='\n').writerows(table)
    except (OSError,ValueError,KeyError,IndexError,csv.Error,subprocess.CalledProcessError) as exc:
        parser.exit(1,f'取景复核未完成，{exc}\n')
