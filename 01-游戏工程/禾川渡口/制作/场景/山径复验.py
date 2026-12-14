"""复验已导出的山岭。使用 Blender 自带的三角面包围体层次树，不重新造景。

在禾川渡口工程内运行
    blender -b --factory-startup --python-exit-code 2 -P 制作/场景/山径复验.py

默认读主工程的 Ridge.bytes、Paths.bytes、Journey.json。检查其他导出时可在末尾加上
    -- --资源目录 /导出目录/Scape --报告 /临时目录/山径复验.json

主路默认测到洞口前的深度 92.90 米，支路测到听瀑台。加 --含洞段 可延伸到主路末端。
检查器按游戏的横、高、深坐标计算。忽略透叶、软布、绳索、液体、灯芯和火焰。
几何抽样不能替代实际操控和画面复核。加 --输出路缘 时从实心模型计算两侧通行半宽并复测。
"""
import argparse
import bisect
import json
import struct
import sys
import zlib
from pathlib import Path

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SCAPE = Path(__file__).resolve().parents[2] / 'Hechuan/Assets/Resources/Scape'
SKIP = {'Cedar', 'Leaf', 'Grass', 'Fern', 'Cloth', 'Spray', 'Flag', 'Cord',
        'Glint', 'Veil', 'Paper', 'Flame', 'Drizzle', 'Fire', 'Torrent', 'CavePool'}
UP = Vector((0, 1, 0))
STEP, START = .078, .04
FOOT, HEAD, PROBE = .18, 2.155, .667
NEAR = .239


class Reader:
    """按游戏的无头压缩格式解包。先校验数据和索引，避免把坏网格送入空间查询。"""

    def __init__(self, path, magic, compressed=False):
        raw = path.read_bytes()
        self.path = path
        self.data = memoryview(zlib.decompress(raw, -15) if compressed else raw)
        self.index = 0
        if self.take(4) != magic:
            raise ValueError(f'{path} 的格式标记与检查器不符')

    def take(self, n):
        start = self.index
        self.index += n
        if n < 0 or self.index > len(self.data):
            raise ValueError(f'{self.path} 的第 {start} 字节后数据不完整')
        return self.data[start:self.index]

    def number(self):
        return struct.unpack('<I', self.take(4))[0]

    def word(self):
        return self.take(self.number()).tobytes().decode('utf-8')

    def array(self, count, width, kind='<f4'):
        return np.frombuffer(self.take(4*count*width), kind).reshape(count, width)


def mesh_queries(path, skip=SKIP):
    src = Reader(path, b'HC07', True)
    groups = src.number()
    points, faces, labels, ends = [], [], [], []
    total = checked = 0
    for _ in range(groups):
        name = src.word()
        skin = src.number()
        count = src.number()
        vertices = src.array(count, 8)
        if not count or not np.isfinite(vertices).all():
            raise ValueError(f'{name} 的顶点为空或包含非法数值')
        src.take(count*4)
        if skin:
            src.take(count*32)
        points.append(vertices[:, :3])
        for _ in range(src.number()):
            key = src.word()
            n = src.number()
            if n % 3:
                raise ValueError(f'{name} 的 {key} 索引数不能被三整除')
            tri = src.array(n//3, 3, '<i4')
            if not n:
                continue
            if tri.min() < 0 or tri.max() >= count:
                raise ValueError(f'{name} 的 {key} 三角面索引越界')
            if key in skip:
                continue
            faces.append(tri + total)
            checked += len(tri)
            ends.append(checked)
            labels.append(name + '·' + key)
        total += count
    if not checked:
        raise ValueError('没有可检测的实心几何')
    print(f'已读入 {groups} 个部件，{total} 个顶点，检测 {checked} 个实心三角面。', flush=True)
    tree = BVHTree.FromPolygons(np.concatenate(points), np.concatenate(faces), all_triangles=True)

    def ray(origin, direction, distance):
        _, _, triangle, length = tree.ray_cast(origin, direction, distance)
        if triangle is None:
            return None, None
        return labels[bisect.bisect_right(ends, triangle)], length

    def nearest(origin, distance):
        _, _, triangle, length = tree.find_nearest(origin, distance)
        if triangle is None:
            return None, distance
        return labels[bisect.bisect_right(ends, triangle)], length

    return ray, nearest, {'部件': groups, '顶点': total, '实心三角面': checked}


def read_mesh(path):
    ray, _, info = mesh_queries(path)
    return ray, info


def read_paths(path):
    src = Reader(path, b'LR01')
    paths = []
    for name in ('主路', '支路'):
        p = src.array(src.number(), 4).astype('f8')
        if len(p) < 2 or not np.isfinite(p).all() or (np.diff(p[:, 2]) <= 0).any() or (p[:, 3] <= .509).any():
            raise ValueError(f'{name} 的路点、顺序或半宽无效')
        paths.append(p)
    return paths


def walk(name, p, ray, full):
    # 以平面弧长得到与制景时相同的中心点和朝向。端点处短距离外推，避免法线跳变。
    ds = np.r_[0., np.cumsum(np.linalg.norm(np.diff(p[:, [0, 2]], axis=0), axis=1))]
    end = ds[-1] if full else np.interp(92.9, p[:, 2], ds)
    samples = np.arange(START, end, STEP)

    def at(d):
        i = np.clip(np.searchsorted(ds, d), 1, len(ds)-1)
        t = (d-ds[i-1])/(ds[i]-ds[i-1])
        return p[i-1] + t[:, None]*(p[i]-p[i-1])

    mid = at(samples)
    tangent = at(samples+.31) - at(samples-.31)
    lateral = tangent[:, [2, 0]] * [1., -1.]
    lateral /= np.linalg.norm(lateral, axis=1, keepdims=True)
    hits, edge, missing, levels = [], [], [], []
    for d, (x, y, z, w), (dx, dz) in zip(samples, mid, lateral):
        for index, offset in enumerate((0., -.73, .73, .509-w, w-.509)):
            pos = (float(x+dx*offset), float(y+FOOT), float(z+dz*offset))
            key, h = ray(pos, UP, HEAD)
            ground, below = ray(pos, -UP, PROBE)
            if key or not ground:
                spot = {'里程米': round(float(d), 3), '横偏米': round(float(offset), 3),
                        '落脚坐标': [round(float(q), 3) for q in (pos[0], y, pos[2])]}
                if key:
                    target = edge if index >= 3 else hits
                    target.append(dict(spot, 部件=key, 离脚米=round(FOOT+h, 3)))
                if not ground:
                    missing.append(spot)
            if ground:
                levels.append(FOOT-below)
    count = 5*len(samples)
    print(f'{name}检测 {count} 点，脚下漏空 {len(missing)}，路中净空不足 {len(hits)}，路缘命中 {len(edge)}。')
    if hits or missing:
        print(f'{name}首个异常位置为 {(hits or missing)[0]}')
    return {'路段': name, '检测点': count, '漏空': missing, '路中净空不足': hits, '路缘命中': edge,
            '落脚高度差米': [round(v, 4) for v in (min(levels), max(levels))] if levels else []}


def curb(name, p, ray):
    # 与游戏逐线段投影一致。沿中心线等距切片，左右独立向外扫到第一件硬物。
    ds = np.r_[0., np.cumsum(np.linalg.norm(np.diff(p[:, [0, 2]], axis=0), axis=1))]
    length = float(ds[-1])
    count = int(np.ceil(length/.042))+1
    step = length/(count-1)
    def sections(arc):
        j = np.clip(np.searchsorted(ds, arc), 1, len(ds)-1)
        v = p[j]-p[j-1]
        pos = p[j-1]+v*((arc-ds[j-1])/(ds[j]-ds[j-1]))[:, None]
        right = v[:, [2, 0]]*[1., -1.]/(ds[j]-ds[j-1])[:, None]
        return zip(pos.tolist(), right.tolist())
    arc = np.linspace(0, length, count)
    limit = np.full((count, 2), 4., dtype='<f4')
    shoulder = .287
    for i, ((x,y,z,w), (dx,dz)) in enumerate(sections(arc)):
        for side, sign in enumerate((-1.,1.)):
            for n in range(int((w-.509+shoulder-.42)/.031)+2):
                d = .42+n*.031
                pos = (x+dx*sign*d, y+FOOT, z+dz*sign*d)
                if ray(pos, UP, HEAD)[0] or not ray(pos, -UP, PROBE)[0]:
                    limit[i,side] = max(.38, d-shoulder-.038)
                    break
    # 接近突出的栏柱时平缓内收，避免贴边移动时突然被推回路心。
    for order in (limit, limit[::-1]):
        for i in range(1, count):
            order[i] = np.minimum(order[i], order[i-1]+step*.85)
    # 用另一组纵向位置复验实际插值后的左右边和内侧，不重复用于烘焙的采样点。
    check = (np.arange((count-1)*2)+.5)*step*.5
    radii = np.column_stack([np.interp(check,arc,r) for r in limit.T])
    faults, missing, narrow, changed = [], [], 20., 0
    for i, ((x,y,z,w), (dx,dz)) in enumerate(sections(check)):
        lr = [min(w-.509,r) for r in radii[i].tolist()]
        narrow = min(narrow, sum(lr))
        for r, sign in zip(lr,(-1.,1.)):
            changed += int(r < w-.509-1e-5)
            for d in (.54*r, .85*r, r):
                pos = (x+dx*sign*d, y+FOOT, z+dz*sign*d)
                key = ray(pos, UP, HEAD)[0]
                if key:
                    faults.append([round(float(check[i]),3),round(d*sign,3),key])
                if not ray(pos, -UP, PROBE)[0]:
                    missing.append([round(float(check[i]),3),round(d*sign,3)])
    details = {'路段':name,'切片数':count,'切片间隔米':round(step,6),'复测点':len(check)*6,
               '收窄侧次':changed,'最窄可走宽度米':round(narrow,3),'漏空':missing,'撞物':faults}
    print(f'{name}扣除障碍后复测 {len(check)*6} 点，最窄 {narrow:.3f} 米，漏空 {len(missing)}，撞物 {len(faults)}。',flush=True)
    return struct.pack('<Iff',count,step,length)+limit.tobytes(), details


def inspect_shots(path, ray):
    # 与 Journey.cs 同步。24 帧时间基准、二次贝塞尔轨迹、机位与焦点分别插值。
    atlas = json.loads(path.read_text(encoding='utf-8-sig'))
    shots = [item for item in atlas['shots'] if item['place'] == 0]
    if len(shots) != 10:
        raise ValueError(f'预期山岭十个镜头，实际读到 {len(shots)} 个，请检查镜头表')
    results = []
    for shot in shots:
        title = shot['name']
        frames = round(shot['seconds'] * atlas['rate'])
        eye = np.asarray(shot['path'], 'f8').reshape(3, 3)
        focus = np.asarray(shot['aim'], 'f8').reshape(3, 3)
        if frames < 2 or shot['lens'] <= 0 or not np.isfinite([eye, focus]).all():
            raise ValueError(f'{title} 的轨迹、时长或焦距无效')
        half = 18./shot['lens']
        nearest = None
        blocked = []
        for frame in range(frames):
            t = frame/(frames-1)
            u = .48*t+.52*t*t*(3.-2.*t)
            weights = np.array([(1-u)**2, 2*u*(1-u), u*u])
            origin = Vector(weights @ eye)
            forward = (Vector(weights @ focus)-origin).normalized()
            right = UP.cross(forward).normalized()
            if right.length < .99:
                raise ValueError(f'{title} 第 {frame+1} 帧无法计算镜头朝向')
            up = forward.cross(right)
            closest = None
            for j in range(-3, 4):
                for i in range(-4, 5):
                    direction = forward + right*(half*i/4.) + up*(half*j*3./16.)
                    label, dist = ray(origin, direction.normalized(), 321.)
                    if label is None:
                        continue
                    depth = dist/direction.length
                    if closest is None or depth < closest[0]:
                        closest = (depth, label, frame+1)
            if closest is not None:
                if nearest is None or closest[0] < nearest[0]:
                    nearest = closest
                if closest[0] < NEAR:
                    blocked.append({'镜内帧': frame+1, '部件': closest[1], '轴向米': round(closest[0], 4)})
        if nearest is None:
            raise ValueError(f'{title} 所有射线均未命中，请检查数据与视线')
        print(f'{title}共 {frames} 帧，最近实物位于第 {nearest[2]} 帧，轴向 {nearest[0]:.3f} 米，遮挡 {len(blocked)} 帧。')
        results.append({'镜头': title, '帧数': frames, '射线数': frames*63, '遮挡': blocked,
                        '最近帧': nearest[2], '最近部件': nearest[1], '最近轴向米': round(nearest[0], 4)})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--资源目录', type=Path, default=SCAPE, help='包含网格与路点的导出目录')
    parser.add_argument('--镜头', type=Path, help='指定其他镜头表')
    parser.add_argument('--含洞段', action='store_true', help='延伸到主路最末端')
    parser.add_argument('--输出路缘', action='store_true', help='生成并独立检查游戏的 Edges.bytes 通行半宽表')
    parser.add_argument('--报告', type=Path, help='将详细结果另写为新的 JSON 文件')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    folder = args.资源目录.resolve()
    atlas = args.镜头 or folder/'Journey.json'
    if not args.镜头 and not atlas.exists():
        atlas = SCAPE/'Journey.json'
    print(f'网格与路径取自 {folder}，镜头取自 {atlas}。', flush=True)
    ray, summary = read_mesh(folder/'Ridge.bytes')
    primary, side = read_paths(folder/'Paths.bytes')
    roads = [walk('主路' if args.含洞段 else '主路至洞前', primary, ray, args.含洞段),
             walk('支路', side, ray, True)]
    shots = inspect_shots(atlas, ray)
    frames = sum(item['帧数'] for item in shots)
    passed = not any(item['漏空'] or item['路中净空不足'] for item in roads) and not any(item['遮挡'] for item in shots)
    edges = []
    if args.输出路缘:
        blocks = [curb('主路', primary, ray),curb('支路', side, ray)]
        edges = [item for _,item in blocks]
        passed = passed and not any(item['漏空'] or item['撞物'] for item in edges)
        if passed:
            temp = folder/'.Edges.tmp'
            temp.write_bytes(b'EG01'+b''.join(block for block,_ in blocks))
            temp.replace(folder/'Edges.bytes')
    print(f'合计 {frames} 帧，{frames*63} 条镜头射线。')
    if args.报告:
        if args.报告.suffix.lower() != '.json' or args.报告.resolve() == atlas.resolve():
            raise ValueError('请给报告指定独立的 JSON 文件名')
        report = {'通过': passed, '资源目录': str(folder), '镜头表': str(atlas.resolve()), '网格': summary,
                  '纵向间隔米': STEP, '近景阈值米': NEAR, '山路': roads, '限位后独立复测': edges, '镜头': shots}
        args.报告.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    if not passed:
        raise RuntimeError('山径复验未通过，请根据异常位置重新检查。')
    print('山径与十镜几何复验通过。')


if __name__ == '__main__':
    main()
