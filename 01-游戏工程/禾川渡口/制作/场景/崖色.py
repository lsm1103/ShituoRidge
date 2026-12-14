"""茶楼外的斜层崖。只在洞顶外露的母岩上增加分辨率，岩缝从同一组层面和横向断裂产生。"""
import random
import numpy as np
from 坊 import add, sub, m, tint, rot, O, tau
from 层峦 import grain, band


def _apron(p, path):
    """下界沿盐道上升，洞门、候门廊、亭子和路面上方留出净空。"""
    x, y, z = p.T
    center = np.interp(z, path[:, 2], path[:, 0])
    road = np.interp(z, path[:, 2], path[:, 1])
    shoulder = 1. - band(abs(center - x), 4.4, 8.2)
    clearance = 8.81 + shoulder * (road + 5.34 - 8.81)
    reach = band(x, 6.6, 9.8) * (1 - band(x, 48., 54.))
    reach *= band(y, clearance, clearance + 1.87) * (1 - band(y, 29., 34.6))
    flank = 1 - band(x, 16.3, 22.)
    reach *= band(z, 76.4, 78.6) * (1 - band(z, 89.7 + 8.3*flank, 92.5 + 8.3*flank))
    reach *= 1 - band(z, 89.4, 90.96) * (1 - band(abs(x-28.914), 4.8, 7.1))
    return reach


def _exposure(points, faces):
    """从谷底的三个方位找裸露层。被前排山石遮住的背坡降低细分密度。"""
    tri = points[faces]
    samples = np.concatenate([tri[:, 0], tri.mean(axis=1),
                              (tri[:, 0] + tri[:, 1]) * .5, (tri[:, 1] + tri[:, 2]) * .5,
                              (tri[:, 2] + tri[:, 0]) * .5], axis=0)
    lookups = []
    for a, b in ((.132, .991), (.685, .729), (.908, .419)):
        def coords(p, a=a, b=b):
            x, y, z = p.T
            return (np.clip(((b*x - a*z + 96.) * 2.).astype('i4'), 0, 399),
                    np.clip(((y + 9.) * 2.).astype('i4'), 0, 139), a*x + b*z)
        i, j, depth = coords(samples)
        surface = np.full((400, 140), 1e4)
        np.minimum.at(surface, (i, j), depth)
        pad = np.pad(surface, 1, mode='edge')
        surface = np.minimum.reduce([pad[dy:dy+400, dx:dx+140]
                                     for dx in range(3) for dy in range(3)])
        lookups.append((coords, surface))

    def open_air(p):
        gap = np.full(len(p), 100.)
        for coords, surface in lookups:
            i, j, d = coords(p)
            gap = np.minimum(gap, d - surface[i, j])
        return 1 - band(gap, .67, 2.36)
    return open_air


def _refine(data, faces, path, exposed, threshold, room):
    """同一条边只插一个中点。邻面跟随切分，原有纹理坐标、染色和洞口接缝一起传递。"""
    edge = faces[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2)
    p, q = data[edge[:, 0]], data[edge[:, 1]]
    mid = (p[:, :3] + q[:, :3]) * .5
    x, y, z = mid.T
    length = np.linalg.norm(p[:, :3] - q[:, :3], axis=1)
    face = exposed(mid)
    # 山门上方有反坡，从下方看得到露出来的岩唇，不能一律当成背坡处理。
    brow = band(x, 21., 25.) * (1. - band(x, 30., 35.)) * band(y, 17., 20.) * (1. - band(y, 23., 26.))
    face = np.maximum(face, .68 * brow)
    score = length * np.sqrt(_apron(mid, path)) * (.159 + .841 * face)
    priority = 1. + .36 * (1. - band(x, 16., 22.)) * (1. - band(y, 17., 21.))
    priority += .27 * band(x, 20., 24.) * (1. - band(x, 30., 34.)) * (1. - band(y, 23., 28.))
    score *= priority
    take = (score > threshold) & ((p[:, 9] + q[:, 9]) > 0)
    if not take.any():
        return data, faces
    lo, hi = np.minimum(edge[:, 0], edge[:, 1]), np.maximum(edge[:, 0], edge[:, 1])
    key = lo.astype('i8') * len(data) + hi
    which = np.flatnonzero(take)
    keys, first = np.unique(key[take], return_index=True)
    selected = which[first]
    if len(selected) > room:
        value = score[selected]
        # 同一个位置的纹理断边一起入选，预算边缘的并列项目留到原密度。
        cutoff = np.partition(value, -room-1)[-room-1]
        selected = selected[value > cutoff]
    count = len(selected)
    if not count:
        return data, faces
    new = (p[selected] + q[selected]) * .5
    keys = key[selected]
    index = np.searchsorted(keys, key)
    cut = np.where((index < count) & (keys[np.minimum(index, count-1)] == key),
                   index + len(data), -1).reshape(-1, 3)
    degree = (cut >= 0).sum(axis=1)
    out = [faces[degree == 0]]

    def emit(*values):
        out.append(np.stack(values, axis=1).reshape(-1, 3))

    # 旋转原面，使第一条边已切开、最后一条未切开。不改变正反面顺序。
    for i in range(3):
        mask = (cut[:, i] >= 0) & (cut[:, (i+2) % 3] < 0)
        a, b, c = np.roll(faces[mask], -i, axis=1).T
        u, v, _ = np.roll(cut[mask], -i, axis=1).T
        j = v < 0
        emit(a[j], u[j], c[j], u[j], b[j], c[j])
        j = ~j
        emit(u[j], b[j], v[j], a[j], u[j], v[j], a[j], v[j], c[j])
    full = degree == 3
    a, b, c = faces[full].T
    u, v, w = cut[full].T
    emit(a, u, w, u, b, v, w, v, c, u, v, w)
    return np.concatenate([data, new]), np.concatenate(out)


def _fracture(p, strength):
    """叠层面近乎垂直于挤压方向。先折弯，再让软带凹进、硬层外挑，水沿交叉节理染色。"""
    x, y, z = p.T
    along = .854*x - .52*z
    depth = .52*x + .854*z
    rise = y - .271*along
    fold = grain(along*.173, rise*.216 + depth*.045, 17462)
    fault = grain(along*.26 + .087*y, .19*y + .026*depth, 85968)
    shelf = rise + fold*.756 + depth*.062 + .419*np.tanh(4.*fault)
    vein = grain(along*.56 - y*.093, shelf*1.03, 71346)
    joints = grain(along*.838 + y*.327 + .298*fold, y*.312 + .084*depth, 85413)
    split = grain(along*1.13 + .12*y, shelf*2.04 + .31*vein, 76439)
    fleck = grain(along*2.63 + .287*depth, y*4.47 - .39*along, 35617)
    # 岩层厚度随断距改变，几道浅裂纹在两条沟之间逐渐合并。
    bedding = .696*shelf + .123*vein + .087*split
    thin = (1 - band(abs(np.sin(bedding*np.pi)), .061, .436)) * band(.723+fault+.363*joints, -.19, .791)
    cleft = 1 - band(abs(joints + .16*split), .024, .237)
    ledge = np.tanh(3.98*(vein + .215*split))
    wear = (.251*fold + .142*ledge + .136*joints + .091*split + .039*fleck
            - .087*thin - .134*cleft + .051*fault)
    amount = strength*wear
    p[:, 0] -= .52*amount
    p[:, 2] -= .854*amount
    p[:, 1] += strength*(.058*fold + .034*vein + .024*split + .011*fleck)
    gray = 1.084 + .174*vein + .191*split + .228*fleck - .332*thin - .359*cleft
    moss = band(fold*.39 + joints*.56 + fleck*.328 - .28*vein, .15, .647)
    rust = band(split*.46 + vein*.347 - fold*.374 + .278*fleck, .25, .74)
    wash = gray[:, None]*(1. + moss[:, None]*[.081, .147, -.189] + rust[:, None]*[.231, .038, -.127])
    return 1. + strength[:, None]*(wash - 1.)


def _carve(g, path, budget):
    count = len(g.verts)
    points = np.asarray(g.verts)
    faces = np.asarray(g.tri['Crag'], 'i4').reshape(-1, 3)
    exposed = _exposure(points, faces)
    lock = np.zeros(count)
    lock[faces] = 1.
    # 拱腹与坡眉重合的顶点属于两种材质。固定交界线，保持内外壁连续。
    inner = np.unique(np.asarray(g.tri.get('Cavern', ()), dtype='i4'))
    coords = {tuple(v) for v in points[inner]}
    for i in np.flatnonzero(lock):
        if tuple(points[i]) in coords:
            lock[i] = 0.
    data = np.column_stack([points, g.uv, g.col, lock])
    for step in (.69, .389, .247, .179, .134, .107):
        remaining = budget - (len(data) - count)
        if remaining < 20:
            break
        data, faces = _refine(data, faces, path, exposed, step, remaining)
    selected = np.flatnonzero((_apron(data[:, :3], path) > 0) & (data[:, 9] > 0))
    local = data[selected, :3]
    k = _apron(local, path)*data[selected, 9]
    if g.name == '崖冠·云林':
        k *= .68 * (1 - band(local[:, 1], 28., 31.))
    wash = _fracture(local, k)
    for i, q in zip(selected, local.tolist()):
        if i < count:
            g.verts[i] = q
            g.norm[i] = O
    data[selected, :3] = local
    # 母岩的原顶点色原样保留。新增的颜色只在两端插值得到的基色上叠加水痕。
    fresh = selected >= count
    data[selected[fresh], 5:8] *= wash[fresh]
    new = data[count:]
    g.verts.extend(new[:, :3].tolist())
    g.uv.extend(new[:, 3:5].tolist())
    g.norm.extend([O] * len(new))
    g.col.extend(np.clip(new[:, 5:9], 0., 255.).tolist())
    g.tri['Crag'] = faces.ravel().tolist()
    return exposed


def _cling(g, M, path, exposed):
    """从改造后的三角面重采样。积水的窄台长蕨，凹进的阴面留几束细根。"""
    rng = random.Random(30129)
    r = rng.uniform
    toss = np.random.default_rng(42513)
    tri = np.asarray(g.verts)[np.asarray(g.tri['Crag'], 'i4').reshape(-1, 3)]
    center = tri.mean(axis=1)
    x, y, z = center.T
    raw = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = np.linalg.norm(raw, axis=1)
    normal = raw / np.maximum(area[:, None], 1.e-9)
    nx, ny, nz = normal.T
    damp = grain(.57*x-.293*z, .74*y-.182*x, 5338)
    eligibility = _apron(center, path) * exposed(center)
    eligibility *= 1 - band(x, 22., 24.) * band(z, 81.7, 84.1)
    eligibility *= band(-.542*nx-.741*nz, .17, .71)
    eligibility *= band(y, 11.7, 13.1) * (1.-band(y, 24., 26.))

    def anchors(count, slope):
        weights = np.cumsum(area * eligibility * slope * band(damp, -.177, .7)**2)
        if weights[-1] < .0001:
            return
        indices = np.searchsorted(weights, toss.uniform(0., weights[-1], count))
        for i in indices:
            a, b, c = tri[i]
            u, v = r(.137, .938)**.5, r(.027, .973)
            p = (1-u)*a + u*((1-v)*b + v*c)
            yield tuple(p), tuple(normal[i])

    for p, n in anchors(219, band(ny, .102, .533)):
        base = sub(p, m(n, .008))
        h = r(.214, .697)
        a = r(0, tau)
        for j in range(5):
            theta = a + j*2.399
            size = h*r(.56, 1.078)
            outward = add(m(n, .374*size), rot((0, r(-.31, .546)*size, .682*size), theta))
            # 从叶脉下端起弯，叶尖受重力下垂。
            side = rot((.148*size, r(-.051, .057)*size, 0), theta)
            slot = rng.choice((.154, .363, .576, .783))
            M.blade(g, 'Fern', base, outward, side, (slot-.102, .067, slot+.102, .96),
                    tint('a09f64', r(.749, 1.189)), size*.307, .697)
    for p, n in anchors(34, band(-ny, .189, .699)):
        root = sub(p, m(n, .017))
        for j in range(3):
            length = r(.436, 1.557)
            axis = rot((length*r(.027, .119), 0, 0), r(0, tau))
            points = [root]
            for i in range(1, 7):
                t = i/6
                d = add(m(n, .142*t**.39), m(axis, t))
                points.append(add(p, add(d, (r(-.019, .019), -t*length, r(-.022, .022)))))
            s = r(.008, .021)
            g.tube('Pine', points, [s*(1-.918*i/6) for i in range(7)],
                   rng.choice(('8e6944', '68563a', '797043')), 4, uvsize=.72)


def build(C, M, A):
    """加密洞门外壁及其上方相连的石冠。两组共用层理函数，增量上限 98,740 点。"""
    path = np.asarray(A.points)
    before = sum(len(g.verts) for g in C.allparts)
    for g in C.allparts:
        if g.name == '崖门·洞顶褶皱':
            exposed = _carve(g, path, 77200)
            _cling(g, M, path, exposed)
        elif g.name == '崖冠·云林':
            _carve(g, path, 11400)
    print('崖色·新增顶点', sum(len(g.verts) for g in C.allparts) - before, flush=True)
