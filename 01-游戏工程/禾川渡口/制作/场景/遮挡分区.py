"""离线验证相机小区到几何包围盒之间存在连续岩面，默认仅核验。

依赖 numpy 和本机 C 编译器，不用图形设备。山岭网格更新后加 --write 重建数据。
一张小表只记录已证实的区域，未覆盖的位置、尚有缝隙的视线均保留原有绘制。
"""
import argparse
import ctypes as ct
import io
import itertools
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

import numpy as np

from 可见分块 import meshes, SCAPE, word

STONE = set("Scarp Shelf Layer Root RootDark Cavern Rift Lichen Slate Crag Silt".split())
INNER = set("""崖门·听水栈桥 听泉·麻结与钉头 崖门·钟台 听泉·九响铜钟 崖门·九响台 听泉·捆梁与红绸
听泉·钟台守灯 听泉·栈阁木架 听泉·格窗和货架 听泉·转运吊篮 听泉·钟台石座 听泉·伏流 听泉·岸根""".split())
OUTSIDE = set("""山径1·铺路 山径2·铺路 山径3·铺路 石门·风幡 石门·盘枝 峰壁·松涧断口 石门·斜脉
石门·苍松鳞裂 石门·湿壁 山径1·崖沿 山径2·崖沿 山径3·崖沿 石门·松根抱石""".split())


def blocking_object(name, deep):
    if deep:
        return name.startswith(("崖门·", "听泉·", "山径6", "山径7", "幽窟·"))
    return name.startswith(("山径", "临渊·岩基", "临渊·苔痕", "临渊·石隙", "崖门·洞顶",
                            "峰壁·松涧断口", "回廊·挡土墙脚", "檐下·吊脚栈房",
                            "崖门·盐道", "崖门·穿堂", "幽窟·"))


def adjacency(faces, points, offset):
    # 只允许原始顶点索引完全相同且恰好有两面的内边通过。接缝或非流形一律当作缺口。
    i, j = faces, np.roll(faces, -1, axis=1)
    edges = (np.minimum(i, j).astype(np.int64) * points + np.maximum(i, j)).ravel()
    order = np.argsort(edges, kind="stable")
    boundaries = np.r_[0, np.flatnonzero(np.diff(edges[order])) + 1, len(order)]
    paired = boundaries[:-1][np.diff(boundaries) == 2]
    px, py = order[paired], order[paired + 1]
    links = np.full(len(order), -1, np.int32)
    links[px] = py // 3 + offset
    links[py] = px // 3 + offset
    return links.reshape(-1, 3)


def prepare(deep, signature):
    triangles, links, objects = [], [], []
    offset = 0
    for name, x, sub in meshes("Ridge"):
        bounds = np.r_[x.min(0), x.max(0)]
        count = sum(len(f) for _, f in sub)
        if name in (OUTSIDE if deep else INNER):
            # 钟绕悬点摆动至 6.11 度。其他余量覆盖水波、风动和浮点误差。
            pad = .8 if name == "听泉·九响铜钟" else .2
            target = bounds.astype("d") + np.array([-1, -1, -1, 1, 1, 1]) * pad
            if deep and target[4] >= 8.35:
                # 潭面为 8.59 米，倒影斜裁切面为 8.604 米。只剔除始终在其下方的室外物体。
                continue
            objects.append((name, count, target))
            signature[name] = (count, bounds)
            continue
        if not blocking_object(name, deep):
            continue
        for key, f in sub:
            if key not in STONE:
                continue
            p = x[f]
            lo = np.minimum(np.minimum(p[:, 0], p[:, 1]), p[:, 2])
            hi = np.maximum(np.maximum(p[:, 0], p[:, 1]), p[:, 2])
            mask = ((hi[:, 2] > (65 if deep else 25)) & (lo[:, 2] < (145 if deep else 117))
                    & (lo[:, 1] < 35) & (hi[:, 1] > -5) & (hi[:, 0] > -10) & (lo[:, 0] < 60))
            if not mask.any():
                continue
            signature[name] = (count, bounds)
            links.append(adjacency(f[mask], len(x), offset))
            triangles.append(p[mask])
            offset += len(links[-1])
    return np.concatenate(triangles), np.concatenate(links), objects


def room_boxes(deep):
    # 以下只限制搜索预算。实际安全性逐盒验证，镜头在区域外时不作额外剔除。
    starts = ((20, 9, 110), (36, 18, 146)) if deep else ((-8, -1, -12), (32, 14, 54))
    step = np.array([4., 3., 6.])
    for p in itertools.product(*(range(a, b, int(s)) for a, b, s in zip(*starts, step))):
        x, y, z = p
        if not deep and (x > 10 + .48 * max(z, 0) or x < -8 + .16 * z or y > 7 + .17 * z):
            continue
        yield np.r_[np.asarray(p, float), p + step]


def ptr(x):
    return ct.c_void_p(x.ctypes.data)


def covered(lib, eye, bounds, depth):
    if lib.prove(ptr(eye), ptr(bounds)):
        return True
    if depth <= 0:
        return False
    # 允许同一件物体的不同部分各自被不同山石挡住，两边都要完整通过。
    axis = np.argmax((bounds[3:] - bounds[:3]) * [1, 1, .45])
    mid = (bounds[axis] + bounds[axis + 3]) * .5
    piece = bounds.copy()
    piece[axis + 3] = mid
    if not covered(lib, eye, piece, depth - 1):
        return False
    piece[axis + 3] = bounds[axis + 3]
    piece[axis] = mid
    return covered(lib, eye, piece, depth - 1)


def bake(lib, deep, signature, names):
    triangles, links, objects = prepare(deep, signature)
    lib.init(ptr(triangles), ptr(links), len(triangles))
    shift = len(names)
    names.extend(name for name, _, _ in objects)
    records = []
    try:
        for box in room_boxes(deep):
            eye = box + [-.01, -.01, -.01, .01, .01, .01]
            mask = faces = 0
            for i, (_, count, bounds) in enumerate(objects):
                if covered(lib, eye, bounds, 6):
                    mask |= 1 << (shift + i)
                    faces += count
            if mask:
                records.append((box, mask, faces))
    finally:
        lib.finish()
    print("洞内回看" if deep else "山口入岭", "通过区域数", len(records),
          "最多可排除", max((r[2] for r in records), default=0), "面")
    return records


def build():
    with tempfile.TemporaryDirectory(prefix="ridge-screen-") as temp:
        library = Path(temp) / "room.so"
        flags = ["-dynamiclib"] if sys.platform == "darwin" else ["-shared", "-fPIC"]
        subprocess.run(["cc", "-O2", *flags, str(Path(__file__).with_name("岩面相交.c")),
                        "-o", str(library), "-lm"], check=True)
        lib = ct.CDLL(str(library))
        lib.init.restype = lib.finish.restype = None
        signature, names = {}, []
        records = bake(lib, False, signature, names)
        records += bake(lib, True, signature, names)
    if len(names) > 32 or len(set(names)) != len(names):
        raise ValueError("分区掩码无法容纳全部目标")
    out = io.BytesIO()
    out.write(b"CV01")
    out.write(struct.pack("<III", len(names), len(signature), len(records)))
    for name in names + sorted(set(signature).difference(names)):
        count, bounds = signature[name]
        out.write(word(name) + struct.pack("<I6f", count, *bounds))
    for box, mask, _ in records:
        out.write(struct.pack("<6fI", *box, mask))
    return out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="写入山岭遮挡分区")
    opts = parser.parse_args()
    data = build()
    print("分区表字节数", len(data))
    if opts.write:
        (SCAPE / "CaveCells.bytes").write_bytes(data)
