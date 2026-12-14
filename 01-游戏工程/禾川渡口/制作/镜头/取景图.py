"""只读游戏路线、行路记录和双景逐帧机位，给静态镜册生成俯视图数据。

从任意目录运行 python3 制作/镜头/取景图.py 即可，无须启动游戏或加载场景。
"""
import csv
import json
import math
import re
import struct
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'Hechuan/Assets'
SCAPE = ASSETS / 'Resources/Scape'
DEST = ROOT / '实机记录/入岭听泉'
LOG = DEST / '测量'


def measured(file):
    """按行首的取景名读落脚点。省略相机、朝向和船的位置。"""
    text = (LOG / file).read_text(encoding='utf-8-sig')
    rows = re.findall(r'^([^　\n]+)　(?:落脚点|主角) \(([-.\d]+), [-.\d]+, ([-.\d]+)\)', text, re.M)
    return {key: [float(x), float(z)] for key, x, z in rows}


def simplify(points):
    """仅简化道路示意线，俯视误差不超过三厘米。摄影机保留逐帧位置。"""
    a, b = points[0], points[-1]
    dx, dz = b[0]-a[0], b[1]-a[1]
    denom = max(1e-12, dx*dx+dz*dz)
    best, cut = .03, 0
    for i, (x, z) in enumerate(points[1:-1], 1):
        u = ((x-a[0])*dx+(z-a[1])*dz)/denom
        t = min(1, max(0, u))
        error = math.hypot(x-a[0]-t*dx, z-a[1]-t*dz)
        if error > best:
            best, cut = error, i
    if not cut:
        return [a, b]
    return simplify(points[:cut+1])[:-1] + simplify(points[cut:])


def mountain():
    spot = measured('山口实测.txt')
    with (SCAPE / 'Paths.bytes').open('rb') as f:
        if f.read(4) != b'LR01':
            raise ValueError('山路格式不符')

        def path():
            n, = struct.unpack('<I', f.read(4))
            raw = list(struct.iter_unpack('<4f', f.read(16*n)))
            if len(raw) != n or n < 2 or any(a[2] >= b[2] for a, b in zip(raw, raw[1:])):
                raise ValueError('山路坐标不完整或纵深顺序有误')
            return [[round(x, 3), round(z, 3)] for x, _, z, _ in raw]

        main, branch = path(), path()
    # 路模在山口外还延伸近十米，按玩家开始、停步的实测位置裁去两端。
    a, b = spot['01-初见狮驼岭'], spot['洞-钟台']
    main = [a] + [p for p in main if a[1]+1 < p[1] < b[1]] + [b]
    pavilion = spot['亭-栏外']
    gate = min(branch, key=lambda p: abs(p[1]-pavilion[1]))
    roads = [simplify(main), simplify(branch), [gate, pavilion]]
    marks = {'山口': a, '松亭': pavilion, '茶楼': spot['10-茶楼前'],
             '洞口': spot['11-洞口'], '钟台': b}
    return {'name': '山岭', 'roads': roads, 'marks': marks}


def river():
    spot = measured('渡口实测.txt')
    walk = (ASSETS / 'Scripts/FerryWalk.cs').read_text(encoding='utf-8-sig')
    stage = (ASSETS / 'Scripts/FerryStage.cs').read_text(encoding='utf-8-sig')
    route = re.search(r'\bPathDown\s*=\s*\{(.*?)\}', walk, re.S).group(1)
    goals = [[float(x), float(z)] for x, z in
             re.findall(r'Vector2\(\s*([-.\d]+)f?,\s*([-.\d]+)f?\)', route)]
    if len(goals) < 2 or math.dist(goals[-1], spot['06-回头']) > .3:
        raise ValueError('码头循路点与实测停步点不符')
    wheel = re.search(r'wheel\.position\s*=\s*new Vector3\(([^)]+)\)', stage).group(1)
    x, _, z = (float(s.strip().rstrip('f')) for s in wheel.split(','))
    # 河街用游戏的循路节点，盐行支路采用自由行走复核时的四个落脚点。
    start, end = spot['01-街口'], spot['06-回头']
    branch = [start, spot['街口左转'], spot['30-挑担石阶'], spot['31-盐行上堂']]
    roads = [[start, *goals, end], branch]
    marks = {'街口': start, '盐行': branch[-1], '水碓': [x, z], '码头': end}
    return {'name': '禾川', 'roads': roads, 'marks': marks}


def cameras():
    plan = json.loads((SCAPE / 'Journey.json').read_text(encoding='utf-8'))
    rows = []
    for side, file in enumerate(('山岭机位.csv', '渡口机位.csv')):
        with (LOG / file).open(encoding='utf-8-sig', newline='') as f:
            rows.extend((side, row) for row in csv.DictReader(f))
    result = []
    index = 0
    for shot in plan['shots']:
        count = round(plan['rate'] * shot['seconds'])
        start = index+1
        track = []
        prev = (0, 0, 0)
        for _ in range(count):
            side, row = rows[index]
            index += 1
            if side != shot['place'] or int(row['帧']) != index or row['场名'] != shot['name']:
                raise ValueError(f'第 {index} 帧与镜头表不一致')
            x, z, right, front = (float(row[k]) for k in ('横向', '纵深', '朝右', '朝前'))
            if math.hypot(right, front) < 1e-6:
                raise ValueError(f'第 {index} 帧光轴无水平投影')
            # 每镜单独差分。单位为毫米、毫米、百分之一度，朝向来自光轴而非移动切线。
            yaw = math.degrees(math.atan2(right, front))
            sample = round(x*1000), round(z*1000), round(yaw*100)
            track.extend(a-b for a, b in zip(sample, prev))
            prev = sample
        result.append({'name': shot['name'], 'place': shot['place'], 'first': start, 'delta': track})
    if index != len(rows):
        raise ValueError('多出的机位记录没有对应镜头')
    return result


if __name__ == '__main__':
    data = {'maps': [mountain(), river()], 'shots': cameras()}
    source = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(',', ':'))
    target = DEST / '取景图数据.js'
    target.write_text('// 制作/镜头/取景图.py 生成。轨迹为横向、纵深、朝向的逐帧增量。\n'
                      'window.shotMapData = ' + source + ';\n', encoding='utf-8')
    print(f"已写入 {len(data['shots'])} 镜，共 {sum(len(s['delta'])//3 for s in data['shots'])} 帧。")
