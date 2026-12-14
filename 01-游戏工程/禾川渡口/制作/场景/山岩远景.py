"""山岭静物的远景索引表。

使用独立环境中的 numpy==1.26.4 和 meshoptimizer==0.2.30a0。
先更新 Ridge.bytes 和 ViewBlocks.bytes，再运行本文件。默认只统计，
加 --write 写入远景表，--输出 可指定临时表，--复测 对照重算结果。
"""
import argparse
import io
from pathlib import Path
import struct
import zlib

import numpy as np

import 可见分块 as blocks
from 街客远景 import Reader, check, joins, mo, model_stamp


SCAPE = blocks.SCAPE
MAGIC = b'RLD1'
RESERVED = ('听泉·', '幽窟·', '山径', '峰壁·松涧断口', '临渊·苔痕', '临渊·石隙',
            '回廊·挡土墙脚', '檐下·吊脚栈房', '檐下·雨过茶楼', '崖冠·')
ROCK = {'Crag', 'Distant', 'Rift', 'Scarp', 'Layer', 'Shelf', 'Slate', 'Field'}
WOOD = {'Pine', 'Oak', 'Bark', 'Cord', 'Beam', 'Roof', 'Iron', 'Gold',
        'Brick', 'Gloss', 'Thicket', 'CanopyRed', 'Sack', 'Deck', 'Mortar'}


def read_plans(root):
    raw = zlib.decompress((root / 'ViewBlocks.bytes').read_bytes(), -15)
    r = Reader(raw)
    check(r.read(4) == b'VB01', '可见分块表版本不符')
    result = {}
    while r.tell() < len(raw):
        key = r.word()
        size = r.number()
        if key.startswith('Ridge/'):
            result[key[6:]] = r.read(size)
        else:
            r.seek(size, 1)
    return result


def source_meshes(root):
    # HC07 按组读取。只保留当前物件的顶点属性和各材质原索引。
    with (root / 'Ridge.bytes').open('rb') as src:
        zipdata = zlib.decompressobj(-15)
        buf = io.BytesIO()

        def read(count):
            nonlocal buf
            parts = [buf.read(count)]
            count -= len(parts[0])
            while count:
                chunk = src.read(131072)
                if not chunk:
                    raise EOFError('山岭网格读取中断')
                buf = io.BytesIO(zipdata.decompress(chunk))
                parts.append(buf.read(count))
                count -= len(parts[-1])
            return b''.join(parts)

        def number():
            return int.from_bytes(read(4), 'little')

        def word():
            return read(number()).decode()

        check(read(4) == b'HC07', '山岭网格版本不符')
        for _ in range(number()):
            name = word()
            check(number() == 0, name + ' 并非静物')
            n = number()
            data = np.frombuffer(read(n * 32), '<f4').reshape(n, 8)
            color = np.frombuffer(read(n * 4), 'u1').reshape(n, 4)
            sub = []
            for _ in range(number()):
                key = word()
                ids = np.frombuffer(read(number() * 4), '<u4').reshape(-1, 3)
                check(ids.max() < n, name + ' 的源索引越界')
                sub.append((key, ids))
            yield name, data, color, sub


def fragments(name, data, color, sub, plan):
    # 与 ViewBlocks.Fill 按原有材质、连续区间、首次访问顺序紧排的次序一致。
    parent = (data[:, :3].min(0), data[:, :3].max(0))
    if plan is None:
        yield name, data, color, sub, parent
        return
    r = Reader(plan)
    check(r.number() == len(data) and r.number() == len(sub), name + ' 分块数目不符')
    for key, ids in sub:
        check(key == r.word() and len(ids) == r.number(), name + ' 分块材质不符')
    for index in range(r.number()):
        n, length, slots = r.number(), r.number(), r.number()
        padding = struct.unpack('<f', r.read(4))[0]
        group = []
        for _ in range(slots):
            key, ids = sub[r.number()]
            runs = r.array('<i4', r.number(), 2)
            spans = np.concatenate([ids[first:first+count] for first, count in runs])
            group.append((key, spans))
        joined = np.concatenate([ids.ravel() for _, ids in group])
        used, first = np.unique(joined, return_index=True)
        check(len(used) == n and len(joined) == length, name + ' 分块顶点数不符')
        used = used[np.argsort(first)]
        index_map = np.empty(len(data), np.uint32)
        index_map[used] = np.arange(n, dtype=np.uint32)
        groups = [(key, index_map[ids]) for key, ids in group]
        child = name if index == 0 else name + '·分块' + str(index)
        xyz = data[used, :3]
        box = parent if padding < 0 else (
            np.maximum(parent[0], xyz.min(0) - padding), np.minimum(parent[1], xyz.max(0) + padding))
        yield child, data[used], color[used], groups, box
    check(r.tell() == len(plan), name + ' 分块表尾部异常')


def candidates(root):
    plans = read_plans(root)
    for name, data, color, sub in source_meshes(root):
        if name.startswith(RESERVED) or blocks.locked(name, sub):
            continue
        if name.startswith('石门·') and name != '石门·迎客松':
            continue
        for item in fragments(name, data, color, sub, plans.get(name)):
            if sum(len(ids) for key, ids in item[3] if key in ROCK or key in WOOD) >= 1800:
                yield item


def compact(indices):
    # 记录原网格内相邻索引之差。保留来源编号，载入时按首次引用顺序重排。
    diff = np.diff(indices.ravel().astype(np.int32), prepend=np.int32(0))
    values = ((diff << 1) ^ (diff >> 31)).astype(np.uint32)
    check(values.max() < 1 << 21, '当前物件超出三字节变长索引的范围')
    need = (values >= 128).astype(np.int32) + (values >= 16384).astype(np.int32)
    start = np.cumsum(need + 1, dtype=np.int32) - need - 1
    buf = np.empty(len(need) + need.sum(), np.uint8)
    buf[start] = (values & 127) | ((need > 0) * 128)
    second, third = need > 0, need > 1
    buf[start[second] + 1] = ((values[second] >> 7) & 127) | (third[second] * 128)
    buf[start[third] + 2] = values[third] >> 14
    return buf.tobytes()


def simplify(key, indices, positions, features, locked):
    if len(indices) < 400 or key not in ROCK | WOOD:
        return indices, 0.
    # 山脚位于场景原点附近。按离山脚最近的表面顶点为每个材质选择一个远档，
    # 越靠近山口、越精细的物件保留越多。没有绑定观察方向、位置表或镜头时序。
    # 运行时无论朝哪条路走，都以眼下镜头、分辨率和实际距离决定能否用远档。
    reach = np.sqrt(np.sum(positions[indices.ravel()] ** 2, axis=1).min())
    if key in ROCK:
        limit = np.clip(.000635 * reach, .011, .165 if key == 'Distant' else .078)
        weights = [.024] * 3 + [.006] * 2 + [.024] * 3
    else:
        limit = np.clip(.00061 * reach, .010, .017)
        weights = [.006] * 3 + [.002] * 2 + [.008] * 3
    out = np.empty(indices.size, dtype=np.uint32)
    err = np.zeros(1, np.float32)
    size = mo.simplify_with_attributes(
        out, indices.ravel(), positions, features, np.array(weights, np.float32),
        vertex_lock=locked, target_index_count=3 * round(.112 * len(indices)),
        options=mo.SIMPLIFY_SPARSE | mo.SIMPLIFY_ERROR_ABSOLUTE | mo.SIMPLIFY_LOCK_BORDER,
        target_error=float(limit), result_error=err)
    if size >= .865 * indices.size:
        return indices, 0.
    check(0 < size < indices.size and size % 3 == 0, key + ' 远景三角形无效')
    check(np.isin(out[:size], indices).all(), key + ' 引用了其他材质的顶点')
    check(0. <= err[0] <= limit + .00001, key + ' 简化误差超限')
    return out[:size].reshape(-1, 3), float(err[0])


def affected_boxes(xyz, faces):
    # 环形峭壁的总包围盒可能包含整条山路。只为改变过的部分存少量小盒，
    # 同时包含原三角面和新三角面。运行时不依赖任何预录路径。
    points = xyz[np.concatenate(faces)]
    low = points.min(1)
    high = points.max(1)
    origin = low.min(0)
    step = max(6., (high.max(0) - origin).max() / 5.)
    bins = np.minimum(((points.mean(1) - origin) / step).astype(np.int32), 4)
    marks = bins[:, 0] + 5 * bins[:, 1] + 25 * bins[:, 2]
    order = np.argsort(marks, kind='stable')
    split = np.r_[0, np.flatnonzero(np.diff(marks[order])) + 1]
    return np.column_stack((np.minimum.reduceat(low[order], split, axis=0),
                            np.maximum.reduceat(high[order], split, axis=0))).astype('<f4')


def lamp_frames(xyz, sub):
    # 灯纸本身没有简化。另锁住灯罩外 8 厘米内的编篾、木骨和金属箍，
    # 避免切档后黄光忽然少几道深色横纹。各盏灯在生成时连续写入。
    fixed = np.zeros(len(xyz), dtype=bool)
    for key, ids in sub:
        if key != 'Flame':
            continue
        points = xyz[np.unique(ids)]
        split = np.nonzero(np.sum(np.diff(points, axis=0) ** 2, axis=1) > .7**2)[0] + 1
        for group in np.split(points, split):
            lo, hi = group.min(0) - .08, group.max(0) + .08
            fixed |= ((xyz >= lo) & (xyz <= hi)).all(1)
    return fixed


def build(item):
    name, data, color, sub, original_box = item
    xyz = np.ascontiguousarray(data[:, :3])
    features = np.column_stack((data[:, 3:8], color[:, :3].astype(np.float32) / 255))
    locked = joins(xyz, sub) if len(sub) > 1 else None
    if locked is not None:
        locked[lamp_frames(xyz, sub)] = 1
    result, changed = [], []
    error, saved = 0., 0
    for key, source in sub:
        target, err = simplify(key, source, xyz, features, locked)
        result.append(target)
        if target is not source:
            changed.extend((source, target))
            saved += len(source) - len(target)
            error = max(error, err)
    initial = sum(len(ids) for key, ids in sub)
    if saved < 950 or saved < .145 * initial:
        return None
    reduced = np.unique(np.concatenate(result))
    if len(reduced) > 65534:
        return None
    if locked is not None:
        check(np.isin(np.nonzero(locked)[0], reduced).all(), name + ' 的材质交界不完整')
    boxes = affected_boxes(xyz, changed)
    data = io.BytesIO()
    data.write(struct.pack('<6If', len(xyz), model_stamp(xyz), len(sub), len(reduced),
                           3 * (initial - saved), len(boxes), error))
    data.write(boxes.tobytes())
    for (key, source), target in zip(sub, result):
        encoded = b'' if target is source else compact(target)
        data.write(blocks.word(key))
        data.write(struct.pack('<3I', source.size, target.size, len(encoded)))
        data.write(encoded)
    payload = data.getvalue()
    return blocks.word(name) + struct.pack('<I', len(payload)) + payload, saved, boxes, error


def distance(eye, boxes):
    delta = np.maximum(np.maximum(boxes[:, :3] - eye, eye - boxes[:, 3:]), 0)
    return np.sqrt((delta ** 2).sum(1).min())


def generate(root, details):
    # 以下山口视点仅供离线估算，切换策略始终按玩家当帧位置和视角判断。
    opening = np.array([-.964, 2.5895, -4.7981])
    focal = 2148 * .537 / (2 * np.tan(np.deg2rad(46.81 / 2)))
    survey = blocks.Survey('Ridge') if blocks.TRACE.exists() else None
    chunks = []
    gains = candidates_seen = opening_gain = 0
    for item in candidates(root):
        result = build(item)
        if result is None:
            continue
        name, data, _, sub, original = item
        chunk, saved, boxes, error = result
        chunks.append(chunk)
        gains += saved
        d = distance(opening, boxes)
        far = d > max(15., error * focal / .96)
        seen = survey is not None and survey.inside(*original)[0, 0]
        if far:
            opening_gain += saved
            if seen:
                candidates_seen += saved
        if details:
            print(f'{name}　省 {saved} 面，距离 {d:.2f} 米，带属性误差 {error:.5f}，'
                  f'山口{"远" if far else "近"}，候选 {int(seen)}，索引 {len(chunk)} 字节')
    check(chunks, '未找到合适的山岭静物')
    print(f'共 {len(chunks)} 块，全用远景可省 {gains:,} 面。山口预计省 {opening_gain:,} 面。')
    if survey is not None:
        print(f'按主镜初始视锥筛选后，山口候选约少 {candidates_seen:,} 面。未计真实遮挡或阴影。')
    return MAGIC + struct.pack('<I', len(chunks)) + b''.join(chunks)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--资源', dest='root', type=Path, default=SCAPE)
    cli.add_argument('--输出', dest='out', type=Path)
    cli.add_argument('--明细', dest='details', action='store_true')
    action = cli.add_mutually_exclusive_group()
    action.add_argument('--write', action='store_true', help='更新山岭远景表')
    action.add_argument('--复测', dest='verify', action='store_true')
    args = cli.parse_args()
    output = args.out or args.root / 'RidgeLOD.bytes'
    raw = generate(args.root, args.details)
    if args.verify:
        check(zlib.decompress(output.read_bytes(), -15) == raw, '重算结果与远景表不一致')
        print('复测通过，解压后的山岭远景表逐字节一致。')
        return
    pack = zlib.compressobj(6, zlib.DEFLATED, -15)
    encoded = pack.compress(raw) + pack.flush()
    check(zlib.decompress(encoded, -15) == raw, '压缩结果不符')
    print(f'压缩后 {len(encoded):,} 字节。')
    if args.write or args.out:
        output.write_bytes(encoded)
        print('已写入', output.name)


if __name__ == '__main__':
    main()
