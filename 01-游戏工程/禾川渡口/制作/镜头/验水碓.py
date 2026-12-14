"""复核禾川水碓。读取实机网格，在轮轴坐标中检查整圈扫过范围及水帘落点。"""
import argparse
import collections
import math
import re
from pathlib import Path

import 验泊 as mesh

STAND = '盐碓·支架和水槽'
STORE = '盐碓·小仓'
WATERLINE = '盐碓·水线'
SPRAY = '盐碓·接水与抛水'
WHEEL = '水碓·木轮'
CHECK = ('水槽', '左平台', '右平台', '左石墩', '右石墩', '左柱脚', '右柱脚')
EPS = 1e-7


class Parts:
    def __contains__(self, name):
        return name in (WHEEL, STAND, STORE, WATERLINE, SPRAY) or name.startswith(('瀑·', '悬壁·驳岸'))


def read(path):
    return mesh.geometry(path, groups=Parts())


def movement():
    stage = (mesh.ASSETS/'Scripts/FerryStage.cs').read_text(encoding='utf-8')
    shader = (mesh.ASSETS/'Resources/Shaders/Cataract.shader').read_text(encoding='utf-8')
    code, water = (re.sub(r'\s+', '', s) for s in (stage, shader))
    center = re.search(r'wheel\.position=newVector3\(([^)]+)\)', code)
    spin = re.search(r'wheel\.rotation=Quaternion\.Euler\(0,([.\d-]+)f?,0\)\*'
                     r'Quaternion\.AngleAxis\((-?)clockTime\*\(360f?/([.\d]+)f?\),Vector3\.forward\)', code)
    tick = re.search(r'floattick=_Tide\*\(?([.\d]+)f?(?:/([.\d]+)f?)?\)?-t\*', water)
    if not (center and spin and tick):
        raise ValueError('水轮或水花时钟的写法有变化，请复核 FerryStage.cs 与 Cataract.shader')
    cx, cy, cz = (float(s.rstrip('f')) for s in center[1].split(','))
    angle = math.radians(float(spin[1]))
    co, si = math.cos(angle), math.sin(angle)

    def local(p):
        x, y, z = p[0]-cx, p[1]-cy, p[2]-cz
        return x*co-z*si, y, x*si+z*co

    return local, -1 if spin[2] else 1, float(spin[3]), float(tick[1])/float(tick[2] or 1)


def radius(p):
    return math.hypot(p[0], p[1])


def annulus(poly):
    """凸多边形投向轮面所得的半径区间。最近点可在边中或轴心。"""
    inside, reverse, area = True, True, 0.
    high, low2 = 0., math.inf
    a = poly[-1]
    for b in poly:
        side = a[0]*b[1]-a[1]*b[0]
        inside &= side >= -1e-12
        reverse &= side <= 1e-12
        area += side
        u, v = b[0]-a[0], b[1]-a[1]
        t = max(0., min(1., -(a[0]*u+a[1]*v)/max(1e-24, u*u+v*v)))
        low2 = min(low2, (a[0]+u*t)**2 + (a[1]+v*t)**2)
        high = max(high, radius(b))
        a = b
    centered = (inside or reverse) and abs(area) > 1e-12
    return 0. if centered else math.sqrt(low2), high


def span(face, a, b):
    if a == b:
        # 在截面上直接求线段交点，避免先后两次裁切的浮点舍入误差。
        clipped = [p for p in face if p[2] == a]
        for v, w in zip(face, face[1:]+face[:1]):
            if (v[2]-a)*(w[2]-a) < 0:
                u = (a-v[2])/(w[2]-v[2])
                clipped.append((v[0]+u*(w[0]-v[0]), v[1]+u*(w[1]-v[1]), a))
        return annulus(clipped) if clipped else (math.inf, -math.inf)
    clipped = mesh.clip(mesh.clip(face, 2, 1, a), 2, -1, b)
    return annulus(clipped) if clipped else (math.inf, -math.inf)


def overlap(fixed, moving, a, b):
    # 绕轴整圈时，同一轴向截面上两个半径区间重叠，就存在使两面相交的角度。
    # 先保守包住整个轴向区间，无法排除的再细分。低于一微米的疑点单独提示。
    lo, hi = span(fixed, a, b)
    other_lo, other_hi = span(moving, a, b)
    if min(hi, other_hi) < max(lo, other_lo) - EPS:
        return 0
    mid = (a+b)*.5
    for z in (mid, a, b):
        lo, hi = span(fixed, z, z)
        other_lo, other_hi = span(moving, z, z)
        if min(hi, other_hi) >= max(lo, other_lo) - EPS:
            return 2
    if b-a <= 1e-6:
        return 1
    first = overlap(fixed, moving, a, mid)
    return first if first == 2 else max(first, overlap(fixed, moving, mid, b))


def rotor(path):
    faces, shaft = [], []
    for _, _, tris in read(path):
        for t in tris:
            lo, hi = annulus(t)
            z = [p[2] for p in t]
            # 只有细长传动轴、木楔、轴端和抱箍允许进入轴承与仓内。
            if hi < .36 and max(map(abs, z)) > .8:
                shaft.append(t)
            else:
                faces.append((lo, hi, min(z), max(z), t))
    if not faces or not shaft:
        raise ValueError('未读到木轮主体或传动轴')
    tips = max(f[1] for f in faces)
    edge = {p for *_, t in faces for p in t if radius(p) > tips-.0001}
    front, back = min(p[2] for p in edge), max(p[2] for p in edge)
    angles = sorted(math.atan2(p[1], p[0]) for p in edge)
    blades = sum(y-x > .06 for x, y in zip(angles, angles[1:]+[angles[0]+math.tau]))
    if blades < 3 or back-front < .1:
        raise ValueError('叶板外圈不完整，请核对木轮轮廓')
    grid = collections.defaultdict(list)
    for lo, hi, a, b, t in faces:
        for k in mesh.cells(lo, a, hi, b):
            grid[k].append((lo, hi, a, b, t))
    return grid, tips, front, back, blades, max(max(abs(a), abs(b)) for _, _, a, b, _ in faces)


def label(part, mat, t):
    if part != STAND:
        return {STORE: '仓檐', WATERLINE: '水线石木'}.get(part, '驳岸')
    x, y, z = zip(*t)
    if mat == 'Slate':
        return '轴墩帽'
    if mat == 'Mortar' and max(map(abs, x)) < 1.5:
        return '轴墩'
    if mat == 'Planks' and min(y)>3.4 and min(x)>.25 and max(x)<1.9 and min(z)>-.95:
        return '水槽'
    if min(map(abs, x)) > 3 and (min(x)>0 or max(x)<0):
        side = '左' if x[0]<0 else '右'
        if mat == 'Mortar':
            return side+'石墩'
        if mat == 'Planks' and min(y)>-1.35 and max(y)<-.90:
            return side+'平台'
        if mat in ('Planks', 'Oak') and min(y)<0:
            return side+'柱脚'
    return '轮架与屋面'

def ribbons(faces):
    """按连接关系分水帘，同一排横向采样点等高。无需知道网格的出点顺序。"""
    adj = collections.defaultdict(set)
    for t in faces:
        for p in t:
            adj[p].update(t)
    strips = []
    while adj:
        todo = [next(iter(adj))]
        rows = collections.defaultdict(list)
        while todo:
            p = todo.pop()
            if p in adj:
                todo.extend(adj.pop(p))
                rows[p[1]].append(p)
        lines = [sorted(rows[y]) for y in sorted(rows, reverse=True)]
        if len(lines)<2 or len({len(row) for row in lines}) != 1:
            raise ValueError('水帘的排布已改变，请按当前水流线重新核对')
        strips.append(list(zip(*lines)))
    return sorted(strips, key=len, reverse=True)


def crossing(points, level):
    for a, b in zip(points, points[1:]):
        if radius(a) >= level > radius(b):
            low, high = a, b
            for _ in range(24):
                m = tuple((x+y)/2 for x, y in zip(low, high))
                if radius(m) > level:
                    low = m
                else:
                    high = m
            return high
    return None


def drops(tris, tips, front, back, sign):
    strips = ribbons(tris)
    if not strips:
        raise ValueError('未找到水槽下的水帘')
    matched = True
    for level in (tips, tips-.12):
        pts = [crossing(col, level) for group in strips for col in group]
        valid = [p is not None and front<=p[2]<=back for p in pts]
        n = len(strips[0])
        print(f'半径 {level:.3f} 米处，落入叶宽的水帘纵线 {sum(valid)}/{len(valid)}，其中主帘 {sum(valid[:n])}/{n}。')
        matched &= all(valid[:n])
    # 从河面看，局部正横向位于画面右边。此处切向速度的竖直分量为角速度乘横坐标。
    hits = [p for p, keep in zip(pts, valid) if keep]
    right = bool(hits) and all(sign*p[0]<0 and p[1]>0 for p in hits)
    print('水帘落在叶板下行一侧。' if right else '落水与叶板下行方向需复核。')
    return matched and right


def survey(path, local, grid, tips, front, back, reach):
    distance = collections.defaultdict(lambda: math.inf)
    status = collections.defaultdict(int)
    curtain, spray = [], set()
    seen = set()
    for part, mat, tris in read(path):
        if part == SPRAY:
            # 水碓.py 中槽口反溅水带共用局部 3.25 米的起始高度。
            spray.update(p for t in tris for p in map(local, t) if abs(p[1]-3.25)<1e-5)
            continue
        if part.startswith('瀑·'):
            if mat == 'Torrent':
                faces = [tuple(map(local, face)) for face in tris]
                if any(abs(x)<2 and 2<y<5 and abs(z)<2 for t in faces for x,y,z in t):
                    curtain.extend(faces)
            continue
        if mat in ('Drizzle','Spray','Leaf','Flag','Flame'):
            continue
        for raw in tris:
            t = tuple(map(local, raw))
            z = [p[2] for p in t]
            a, b = min(z), max(z)
            if a>reach or b<-reach:
                continue
            name = label(part, mat, t)
            seen.add(name)
            if name in CHECK:
                low, _ = span(t, front, back)
                distance[name] = min(distance[name], low-tips)
            if status[name] == 2:
                continue
            low, high = annulus(t)
            if low > tips:
                continue
            done = set()
            for k in mesh.cells(low, a, high, b):
                for r0, r1, z0, z1, turning in grid.get(k, ()):
                    if r0>high or low>r1 or z0>b or a>z1 or turning in done:
                        continue
                    done.add(turning)
                    result = overlap(t, turning, max(a,z0), min(b,z1))
                    status[name] = max(status[name], result)
                    if result == 2:
                        break
                if status[name] == 2:
                    break
    if not (all(math.isfinite(distance[k]) for k in CHECK)
            and {'轴墩帽', '轴墩', '仓檐', '轮架与屋面'} <= seen and spray):
        raise ValueError('缺少构件或结构已变化，请复核轮架分组及槽口位置')
    print('在叶板前后边缘之间，沿半径量到叶尖扫掠圆柱的余量（毫米）')
    print('，'.join(f'{k} {distance[k]*1000:.1f}' for k in CHECK)+'。')
    risk = [k for k, v in status.items() if v == 1]
    contact = [k for k, v in status.items() if v == 2]
    if contact:
        print('、'.join(sorted(contact))+'与转动面接触或交叠。')
    if risk:
        print('、'.join(sorted(risk))+'在轴向细分至一微米后仍不能排除接触。')
    if not contact and not risk:
        print('轮辋、叶板、辐条、轮毂和铁销转过整圈，未碰到槽、支架、柱脚、平台、石墩、仓檐和近岸石木。')
    return curtain, spray, not (risk or contact)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--场景', type=Path, default=mesh.SCAPE, help='含 Hechuan.bytes、Wheel.bytes 的目录')
    folder = parser.parse_args().场景
    local, sign, period, tick = movement()
    grid, tips, front, back, blades, reach = rotor(folder/'Wheel.bytes')
    print(f'禾川水碓，{blades} 片木叶，最大半径 {tips:.4f} 米，叶宽 {back-front:.3f} 米。')
    curtain, spray, clear = survey(folder/'Hechuan.bytes', local, grid, tips, front, back, reach)
    print('传动轴、轴端和轴箍与支座及仓内按装配连接处理，不参与叶轮检查。')
    hits = drops(curtain, tips, front, back, sign)
    launch = sum(front<=p[2]<=back and radius(p)<=tips for p in spray)
    print(f'反溅水带起点位于轮缘以内的采样点 {launch}/{len(spray)}。')
    direction = '顺时针' if sign<0 else '逆时针'
    print(f'从河面正对轮子看为{direction}，每圈 {period:g} 秒，每秒 {360/period:.3f} 度，叶尖每秒 {math.tau*tips/period:.3f} 米。')
    rate = blades/period
    print(f'每秒经过槽口 {rate:.4f} 片叶，实机水花每秒 {tick:.4f} 次，节拍相差 {abs(tick/rate-1)*100:.3f}%。')
    print('水帘按网格静态纵线计数，不代表水量。未计入着色器扰动、水雾和单片叶板的瞬时相位。')
    passed = clear and hits and launch == len(spray) and abs(tick/rate-1)<.01
    print('通过' if passed else '需要复核')
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
