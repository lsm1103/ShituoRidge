"""从现有旅客网格生成背景人物用的单档远景索引。

在独立环境安装 numpy==1.26.4 meshoptimizer==0.2.30a0，再运行本文件。
更换 Travelers.bytes 或 Grip.bytes 后重跑。--输出 可先写临时样本，
--复测 只核对已有索引与本次重算是否一致，--明细 列出各材质结果。
网格位置、法线、纹理坐标、颜色、骨权和手型仍由游戏从原人物取。
"""
import argparse
import ctypes as ct
import io
from pathlib import Path
import struct
import zlib

import meshoptimizer as mo
from meshoptimizer.simplifier import lib
import numpy as np


SCAPE = Path(__file__).resolve().parents[2] / 'Hechuan/Assets/Resources/Scape'
MAGIC = b'GLD1'

# 0.2.30a0 的绑定遗漏了这个函数的签名，尤其是浮点误差和 64 位长度。
_simplify = lib.meshopt_simplifyWithAttributes
if _simplify.argtypes is None:
    _n, _f, _p = ct.c_size_t, ct.c_float, ct.c_void_p
    _simplify.argtypes = [_p, _p, _n, _p, _n, _n, _p, _n, _p, _n, _p, _n, _f, ct.c_uint, _p]
    _simplify.restype = _n


def check(test, message):
    if not test:
        raise ValueError(message)


class Reader(io.BytesIO):
    def number(self):
        return struct.unpack('<I', self.read(4))[0]

    def word(self):
        return self.read(self.number()).decode('utf-8')

    def array(self, dtype, n, width=1):
        size = np.dtype(dtype).itemsize * n * width
        return np.frombuffer(self.read(size), dtype).reshape(n, width)


def grips(root):
    stream = Reader((root / 'Grip.bytes').read_bytes())
    stream.number()
    stream.seek(stream.number() * 16, 1)  # 缺耳提铃
    result = {}
    for _ in range(stream.number()):
        name, gesture = stream.word(), stream.word()
        n, count = stream.number(), stream.number()
        records = np.frombuffer(stream.read(count * 16), [('i', '<u4'), ('d', '<f4', 3)])
        delta = np.zeros((n, 3), np.float32)
        delta[records['i']] = records['d']
        result.setdefault(name, {})[gesture] = delta
    return result


def people(root):
    stream = Reader(zlib.decompress((root / 'Travelers.bytes').read_bytes(), -15))
    check(stream.read(4) == b'HC07', '人物网格的文件版本已变')
    hands = grips(root)
    for role in range(stream.number()):
        name, actor, n = stream.word(), stream.number(), stream.number()
        check(actor == 1, name + ' 缺少骨骼')
        data = stream.array('<f4', n, 8)
        stream.seek(4 * n, 1)  # 颜色与顶点逐一对应，不在此处重新量化
        bones = stream.array('u1', n, 4)
        weights = stream.array('<f4', n, 4)
        parts = []
        for _ in range(stream.number()):
            material = stream.word()
            indices = stream.array('<u4', stream.number()).ravel()
            check(len(indices) % 3 == 0 and indices.max() < n, name + ' 源索引无效')
            parts.append((material, indices))
        if role < 2:
            continue
        check(n < 65535, name + ' 顶点数超过远景索引范围')
        poses = hands.get(name, {})
        check(all(len(p) == n for p in poses.values()), name + ' 与手型表不匹配')
        yield role, name, data, bones, weights, parts, poses


def attributes(data, bones, weights, poses):
    # 简化度量最多容纳十六个属性。每根骨骼用五位独立编码，按原权重
    # 混合后作为关节处的误差提示。只用于选点，不取代实际的四骨权重。
    check(bones.max() < 32 and len(poses) <= 2, '骨骼或手势超出当前误差度量的范围')
    bits = (bones[:, :, None] >> np.arange(5, dtype=np.uint8)) & 1
    skin = np.sum(bits * weights[:, :, None], axis=1)
    values = [data[:, 3:8], skin, *poses.values()]
    scale = [.017] * 3 + [.025] * 2 + [.036] * 5 + [1.] * (3 * len(poses))
    return np.ascontiguousarray(np.column_stack(values), np.float32), np.array(scale, np.float32)


def joins(xyz, parts):
    # 同一位置即使因材质或 UV 分成了不同顶点，跨材质交界也不能各自收缩。
    _, inverse = np.unique(xyz, axis=0, return_inverse=True)
    touches = np.zeros(len(xyz), np.uint16)
    for _, ids in parts:
        touches[np.unique(inverse[ids])] += 1
    return np.ascontiguousarray(touches[inverse] > 1, np.uint8)


def reduce_part(ids, material, xyz, features, scales, locked):
    # 以米约束带属性的二次误差。保持完整材质槽和表面接缝，不删小连通件。
    keep, limit = {
        'FaceA': (.25, .0024), 'Skin': (.26, .0029),
        'Eye': (.23, .0019), 'Mouth': (.33, .0019),
        'Glint': (.35, .0015), 'Linen': (.18, .0043),
        'Cord': (.21, .0035), 'Brow': (.18, .0028),
    }.get(material, (.22, .0035))
    destination = np.empty_like(ids)
    error = np.zeros(1, np.float32)
    size = mo.simplify_with_attributes(
        destination, ids, xyz, features, scales, vertex_lock=locked,
        target_index_count=3 * max(4, round(len(ids) * keep / 3)),
        target_error=limit, options=mo.SIMPLIFY_ERROR_ABSOLUTE | mo.SIMPLIFY_SPARSE,
        result_error=error)
    check(size > 0 and size % 3 == 0, material + ' 未留下完整三角形')
    reduced = destination[:size]
    check(np.isin(reduced, ids).all(), material + ' 混用了其他材质的顶点')
    reordered = np.empty_like(reduced)
    mo.optimize_vertex_cache(reordered, reduced, vertex_count=len(xyz))
    return reordered, float(error[0])


def model_stamp(xyz):
    # 与游戏端对照，防止上一版远景索引套到同顶点数的新人身上。
    sample = xyz[::97].copy().view('<u4').ravel()
    stamp = 2166136261
    for value in sample:
        stamp = (stamp ^ int(value)) * 16777619 & 0xffffffff
    return stamp


def build(source, details=False):
    role, name, data, bones, weights, parts, poses = source
    xyz = np.ascontiguousarray(data[:, :3])
    features, scales = attributes(data, bones, weights, poses)
    locked = joins(xyz, parts)
    simple = []
    for material, ids in parts:
        new, err = reduce_part(ids, material, xyz, features, scales, locked)
        if details:
            print(f'  {name} · {material}  {len(ids)//3} → {len(new)//3} 面，带属性误差 {err:.5f}')
        simple.append(new)
    # 按首次使用顺序紧排，既减少三角形，也减少逐帧蒙皮顶点。
    merged = np.concatenate(simple)
    used, first = np.unique(merged, return_index=True)
    used = used[np.argsort(first)]
    forward = np.full(len(data), 65535, dtype='<u2')
    forward[used] = np.arange(len(used), dtype='<u2')
    check((forward[locked != 0] != 65535).all(), name + ' 材质接缝有遗漏')
    dest = io.BytesIO()
    dest.write(struct.pack('<5I', role, len(data), model_stamp(xyz), len(parts), len(used)))
    dest.write(used.astype('<u2').tobytes())
    for (_, full), new in zip(parts, simple):
        dest.write(struct.pack('<2I', len(full), len(new)))
        dest.write(forward[new].tobytes())
    origin = sum(len(ids) // 3 for _, ids in parts)
    print(f'{name}　顶点 {len(data)} → {len(used)}，三角形 {origin} → {len(merged)//3}，保留 {len(merged)/3/origin:.1%}，手势 {len(poses)} 组')
    return dest.getvalue()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--资源', dest='root', type=Path, default=SCAPE)
    cli.add_argument('--输出', dest='out', type=Path)
    cli.add_argument('--明细', dest='details', action='store_true')
    cli.add_argument('--复测', dest='verify', action='store_true')
    args = cli.parse_args()
    output = args.out or args.root / 'GuestLOD.bytes'
    blocks = [build(person, args.details) for person in people(args.root)]
    raw = MAGIC + struct.pack('<I', len(blocks)) + b''.join(blocks)
    if args.verify:
        check(zlib.decompress(output.read_bytes(), -15) == raw, '远景表与本次计算不一致')
        print('复测通过，解压后的远景表逐字节一致。')
        return
    pack = zlib.compressobj(7, zlib.DEFLATED, -15)
    encoded = pack.compress(raw) + pack.flush()
    check(zlib.decompress(encoded, -15) == raw, '压缩结果损坏')
    output.write_bytes(encoded)
    print(f'已写入 {output.name}，共 {len(encoded):,} 字节。')


if __name__ == '__main__':
    main()
