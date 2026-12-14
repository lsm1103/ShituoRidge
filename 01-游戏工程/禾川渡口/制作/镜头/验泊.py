"""单线程读取实机网格，复查河街行镜期间船、岸台及外排桩绳的空间关系。"""
import argparse
import collections
import json
import math
import re
import struct
import zlib
from pathlib import Path

GAME = Path(__file__).resolve().parents[2]
ASSETS = GAME / 'Hechuan/Assets'
SCAPE = ASSETS / 'Resources/Scape'
NEAR = ('禾川埠', '落叶与纤道', '渡船')


def geometry(path, groups=NEAR):
    """按 WharfAssets.LoadPart 的 HC07 布局，只保留参与检查的物件坐标与面号。"""
    with path.open('rb') as f:
        unpacker = zlib.decompressobj(-15)
        buf = bytearray()

        def get(n):
            while len(buf) < n:
                chunk = f.read(8192)
                if not chunk:
                    raise ValueError(f'{path.name} 数据不完整')
                buf.extend(unpacker.decompress(chunk))
            out = buf[:n]
            del buf[:n]
            return out

        def skip(n):
            while n > 0:
                get(min(n, 65536))
                n -= 65536

        def count():
            return struct.unpack('<I', get(4))[0]

        def text():
            return get(count()).decode()

        if get(4) != b'HC07':
            raise ValueError(f'{path.name} 的网格格式已变化')
        for _ in range(count()):
            name, rig, size = text(), count(), count()
            if name in groups:
                pos = list(struct.iter_unpack('<3f20x', get(size * 32)))
            else:
                skip(size * 32)
            skip(size * (24 if rig else 4))
            for _ in range(count()):
                material, n = text(), count()
                if name in groups:
                    ids = struct.iter_unpack('<3I', get(4 * n))
                    yield name, material, [tuple(pos[j] for j in tri) for tri in ids]
                else:
                    skip(n * 4)


def motion():
    """读取位置和分镜范围。运动公式有改动时停止，避免沿用旧的摆幅上界。"""
    scripts = ASSETS / 'Scripts'
    stage = (scripts / 'FerryStage.cs').read_text(encoding='utf-8')
    walk = (scripts / 'FerryWalk.cs').read_text(encoding='utf-8')
    stage, walk = (re.sub(r'\s+', '', s) for s in (stage, walk))
    anchor = re.search(r'Moored=newVector3\(([^)]+)\)', stage)
    if not anchor or any(s not in walk for s in (
        'boat=Moored+newVector3(3.31f*E(0,6.27f,walk),',
        'turn=17.83f*E(0,2.7f,walk)*(1-E(2.7f,6.12f,walk))',
        '.039f*Mathf.Sin(life*1.827f)+.019f*Mathf.Sin(life*.622f)',
        'Quaternion.Euler(.431f*Mathf.Sin(life*1.087f),turn,.917f*Mathf.Sin(life*1.553f))')):
        raise ValueError('请核对 FerryWalk 与 FerryStage 的停泊公式后更新脚本')
    center = tuple(float(s.rstrip('f')) for s in anchor.group(1).split(','))
    tour = json.loads((SCAPE / 'Journey.json').read_text(encoding='utf-8'))
    fps = tour['rate']
    result, mid = [], []
    start = 1
    for shot in tour['shots']:
        end = start + round(fps * shot['seconds'])
        if shot['place'] == 1:
            result.extend(range(start, end))
            mid.append((start + end)//2)
        start = end
    if not result:
        raise ValueError('未找到河街游览镜头')
    return center, fps, result, mid


def pose(t):
    # Unity 先绕纵深轴横摇，再绕横轴俯仰。游览时离岸时间恒为零。
    pitch = math.radians(.431) * math.sin(t * 1.087)
    roll = math.radians(.917) * math.sin(t * 1.553)
    height = .039 * math.sin(t * 1.827) + .019 * math.sin(t * .622)
    return height, math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)


def envelope(p, origin):
    # 用 |sin a| ≤ |a|、1−cos a ≤ a²/2 分别包住每个坐标的最大偏移。
    x, y, z = map(abs, p)
    a, b = math.radians(.917), math.radians(.431)
    dx = x * a*a/2 + y*a
    dy = .058 + x*a + y*(a*a + b*b)/2 + z*b
    dz = x*a*b + y*b + z*b*b/2
    x, y, z = (u+v for u, v in zip(p, origin))
    return x-dx, y-dy, z-dz, y+dy, z+dz


def deck(quad):
    corners = set(p for tri in quad for p in tri)
    if len(corners) != 8:
        raise ValueError('跳板的构造已改变')
    edges = sorted(set((x, z) for x, _, z in corners))
    if len(edges) != 4:
        raise ValueError('请复核跳板上下边是否对齐')
    a, b = sorted(edges[-2:], key=lambda v: v[1])
    width = math.dist(a, b)
    if abs(a[0]-b[0]) > .004 or not .18 < width < .31:
        raise ValueError('跳板朝向或宽度超出接岸筛查范围')
    co, si = (b[1]-a[1])/width, (b[0]-a[0])/width
    h = [p[1] for p in corners]
    return a[0], a[1], co, si, width, min(h), max(h), min(a[0], b[0]), max(a[0], b[0]), edges[1][0]


def clip(poly, axis, sign, value):
    if not poly:
        return []
    out = []
    a = poly[-1]
    da = sign*(a[axis]-value)
    for b in poly:
        db = sign*(b[axis]-value)
        if da * db < 0:
            u = da / (da-db)
            out.append(tuple(a[j]+u*(b[j]-a[j]) for j in range(3)))
        if db >= 0:
            out.append(b)
        a, da = b, db
    return out


def signed_gap(tri, board):
    # 在板端自身的坐标系中裁去板厚和板宽之外的部分，再取船面离板端最近的点。
    x, z, co, si, width, low, high = board[:7]
    ps = [((u-x)*co-(w-z)*si, v, (u-x)*si+(w-z)*co) for u,v,w in tri]
    for axis, sign, bound in ((1,1,low), (1,-1,high), (2,1,0), (2,-1,width)):
        ps = clip(ps, axis, sign, bound)
        if not ps:
            return math.inf
    return min(v[0] for v in ps)


def sub(a, b):
    return a[0]-b[0], a[1]-b[1], a[2]-b[2]


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def dot(a, b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


def pierces(a, b, tri):
    # 只计穿入。共面、平行或仅在端点相切的边不算穿入。
    d = sub(b, a)
    e, f = sub(tri[1], tri[0]), sub(tri[2], tri[0])
    h = cross(d, f)
    det = dot(e, h)
    if abs(det) < 1e-15:
        return False
    w = sub(a, tri[0])
    u = dot(w, h)/det
    if not 0 <= u <= 1:
        return False
    k = cross(w, e)
    v = dot(d, k)/det
    return 0 <= v <= 1-u and 0 < dot(f, k)/det < 1


def intersects(a, b):
    for k in range(3):
        if pierces(a[k-1], a[k], b) or pierces(b[k-1], b[k], a):
            return True
    return False


def cells(y0, z0, y1, z1):
    for r in range(math.floor(8*y0), math.floor(8*y1)+1):
        for t in range(math.floor(8*z0), math.floor(8*z1)+1):
            yield r, t


def candidates(shore, boat, center):
    boards, beams, fixtures = [], {}, []
    for part, mat, triangles in geometry(shore):
        if part == '禾川埠' and mat == 'Oak':
            boards = [deck(triangles[j:j+12]) for j in range(0, len(triangles), 12)]
            continue
        if mat not in ('Beam', 'Cord', 'Iron'):
            continue
        for tri in triangles:
            x, y, z = zip(*tri)
            if part == '禾川埠' and mat == 'Beam' and max(z)-min(z)>7 and max(y) < .82 \
                    and max(x)-min(x) > .19 and max(y)-min(y) < 1e-5:
                key = round((min(x)+max(x))/2, 3)
                beams[key] = max((max(y), min(z), max(z)), beams.get(key, (-math.inf, 0, 0)))
            if max(x) > 4.4 and min(z) < 32 and max(z) > 19 and min(y) < 3.3:
                fixtures.append((mat, tri))
    if len(boards) != 31 or not beams or not fixtures:
        raise ValueError('未找到完整泊位，请检查场景分组和跳板结构')
    boards.sort(key=lambda t: t[1])
    if len(beams) != 3:
        raise ValueError(f'纵梁数量异常，测得 {sorted(beams)}')
    support = []
    for board in boards:
        x, z, co, si, width = board[:5]
        for x0, (top, a, b) in beams.items():
            # 在每根纵梁中线上核对板宽中点确实落到梁上。
            along = z + (width/2 - (x0-x)*si)/co
            if not a <= along <= b or not board[9] < x0 < board[7]:
                raise ValueError('跳板与纵梁在水平面上未对齐')
            support.append(top - board[5])
    cut = max(max(b[8] for b in boards), max(p[0] for _,t in fixtures for p in t)) + .16
    hull, grid, vertices = [], collections.defaultdict(list), {}
    for _, mat, triangles in geometry(boat):
        for tri in triangles:
            a, b, c, d, e = zip(*(envelope(p, center) for p in tri))
            x, y0, z0, y1, z1 = min(a), min(b), min(c), max(d), max(e)
            if x > cut or z0 > 32 or z1 < 19:
                continue
            ids = tuple(vertices.setdefault(p, len(vertices)) for p in tri)
            possible = [(j, board) for j,board in enumerate(boards, 1)
                        if board[5]<=y1 and board[6]>=y0
                        and board[1]-.01<=z1 and board[1]+board[4]+.01>=z0]
            if possible:
                hull.append((mat, ids, possible))
            for key in cells(y0, z0, y1, z1):
                grid[key].append((x,y0,z0,y1,z1,ids,mat))
    # 高度、纵深包络都相交时，横向差给出保守下界。差为负的面另逐帧做边面相交检查。
    pairs = set()
    bound = .16
    for kind, tri in fixtures:
        x, y, z = zip(*tri)
        right, low, start, high, end = max(x), min(y), min(z), max(y), max(z)
        for key in cells(low, start, high, end):
            for left, y0, z0, y1, z1, ids, mat in grid.get(key, ()):
                if low>y1 or high<y0 or start>z1 or end<z0:
                    continue
                bound = min(bound, left-right)
                if left<=right:
                    pairs.add((kind,tri,right,ids,mat))
    return boards, support, list(vertices), hull, pairs, bound, fixtures


def departure(boards, fixtures, boat, center):
    """给任意起始摇摆相位估算离岸横向余量。忽略纵深差，保留高度差。"""
    names = {'Oak': '板端', 'Beam': '桩梁', 'Cord': '绳圈', 'Iron': '铁件'}
    shore = {'Oak': (max(b[8] for b in boards), min(b[5] for b in boards), max(b[6] for b in boards))}
    for kind, tri in fixtures:
        x, y, _ = zip(*tri)
        right, low, high = shore.get(kind, (-math.inf, math.inf, -math.inf))
        shore[kind] = max(right, max(x)), min(low, min(y)), max(high, max(y))
    near = {k: set() for k in shore}
    for _, _, faces in geometry(boat):
        for tri in faces:
            env = [envelope(p, (0, center[1], 0)) for p in tri]
            bottom, top = min(p[1] for p in env), max(p[3] for p in env)
            for k, (_, low, high) in shore.items():
                if bottom <= high and low <= top:
                    near[k].update((min(p[0], 0), min(p[2], 0)) for p in env)

    def ease(a, b, t):
        u = max(0, min(1, (t-a)/(b-a)))
        return u*u*(3-2*u)

    def yaw(t):
        return math.radians(17.83)*ease(0, 2.7, t)*(1-ease(2.7, 6.12, t))

    # 横移单调，偏航先增后减，峰值恰在第 648 个区间端点。
    # 七秒后横坐标恒定，偏航恒为零，此时同一下界仍有效。
    steps = []
    for i in range(7*240):
        a, b = i/240, (i+1)/240
        left, right = sorted((yaw(a), yaw(b)))
        steps.append((center[0]+3.31*ease(0, 6.27, a), math.cos(left), math.sin(right)))
    bounds = []
    for k, (edge, _, _) in shore.items():
        # 转角在第一象限。若某点横向和纵深都更大，它不会更靠岸。
        corners = []
        for x, z in sorted(near[k]):
            if not corners or z < corners[-1][1]:
                corners.append((x, z))
        distance = min(ox+x*c+z*s for ox, c, s in steps for x, z in corners) - edge
        bounds.append(distance)
        print(f'离岸时对{names[k]}的横向下界为 {math.floor(distance*10000)/10:.1f} 毫米。')
    return min(bounds)


def audit(shore, boat, leave=False):
    center, fps, frames, mid = motion()
    boards, support, vertices, hull, pairs, bound, fixtures = candidates(shore, boat, center)
    ox, oy, oz = center
    gaps = []
    faces = collections.defaultdict(set)
    hits, materials = set(), set()
    for n in frames:
        h, cx, sx, cz, sz = pose((n-1)/fps)
        points = [(ox+x*cz-y*sz, oy+h+(x*sz+y*cz)*cx-z*sx, oz+(x*sz+y*cz)*sx+z*cx)
                  for x,y,z in vertices]
        best = math.inf, n, 0
        for material, (i,j,k), possible in hull:
            tri = points[i], points[j], points[k]
            bottom = min(p[1] for p in tri)
            top = max(p[1] for p in tri)
            for no, board in possible:
                if top < board[5] or bottom > board[6]:
                    continue
                distance = signed_gap(tri, board)
                if distance < 0:
                    faces[material].add(n)
                if distance < best[0]:
                    best = distance, n, no
        if best[0] >= .15:
            raise ValueError('超出本泊位的测量距离，请复核几何与坐标')
        gaps.append(best)
        for bank_mat, shore_tri, right, (i,j,k), ship_mat in pairs:
            tri = points[i], points[j], points[k]
            if min(p[0] for p in tri)<=right and intersects(shore_tri, tri):
                hits.add(n)
                materials.add((bank_mat, ship_mat))
    low, high = min(gaps), max(gaps)
    print(f'第 {frames[0]} 至 {frames[-1]} 帧，共 {len(frames)} 帧，每秒 {fps} 帧。')
    print(f'板端横向位置为 {min(b[7] for b in boards):.5f} 至 {max(b[8] for b in boards):.5f} 米。')
    print(f'船面到板端的逐帧最小有向距离为 {1000*low[0]:.2f} 至 {1000*high[0]:.2f} 毫米。'
          f'最小值在第 {low[1]} 帧第 {low[2]} 块板，最大值在第 {high[1]} 帧。')
    print('各镜中帧间隙（毫米）为' + '、'.join(f'第 {n} 帧 {d*1000:.2f}' for d, n, _ in gaps if n in mid) + '。')
    print(f'船木穿板 {len(faces["Beam"])} 帧，船绳穿板 {len(faces["Cord"])} 帧。')
    if bound > 0:
        print(f'桩、梁、系绳与铁件的包络横向余量不小于 {math.floor(bound*100000)/100:.2f} 毫米。')
    else:
        print(f'桩绳等部件有 {len(pairs)} 对候选面，逐帧实测表面相交 {len(hits)} 帧。')
        if hits:
            print('相交材质为' + '、'.join(f'岸侧 {a} 与船侧 {b}' for a,b in sorted(materials)) + '。')
            print('相交帧为' + '、'.join(str(n) for n in sorted(hits)) + '。')
    print(f'三道纵梁托入板底的厚度为 {min(support)*1000:.2f} 至 {max(support)*1000:.2f} 毫米，负值为留缝。')
    extra = departure(boards, fixtures, boat, center) if leave else math.inf
    return low[0] > 0 and bound > 0 and min(support) >= 0 and extra > 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--场景', type=Path, default=SCAPE, help='含 Hechuan.bytes 与 Boat.bytes 的目录')
    parser.add_argument('--上轮岸景', type=Path, help='可选，用同一渡船比较修改前的 Hechuan.bytes')
    parser.add_argument('--离岸', action='store_true', help='对本次岸台另算游戏起航过程的横向下界')
    args = parser.parse_args()
    boat = args.场景/'Boat.bytes'
    if args.上轮岸景:
        print('上轮岸台')
        audit(args.上轮岸景, boat)
    print('本次岸台')
    passed = audit(args.场景/'Hechuan.bytes', boat, args.离岸)
    print('通过' if passed else '需要复查，注意包络重叠与实际面片相交的区别。')
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())

