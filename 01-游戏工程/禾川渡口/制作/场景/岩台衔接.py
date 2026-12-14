"""检查钟台侧面能看到的泉口石唇是否实际接触山体。只读正式运行网格。

在「禾川渡口」用带 numpy 的 Python 运行本文件。默认打印逐块结果。
可用 --输出 指定表格。只统计穿过另一面内部的棱，接近、包围盒重叠不算接触。
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np
from 可见分块 import meshes


def pieces():
    walls = {}
    points = faces = None
    for name, xyz, batches in meshes("Ridge"):
        if name == "听泉·泉口石唇和垂根":
            points = xyz
            faces = dict(batches)["Lichen"]
            continue
        if (xyz.max(0) < [34, 13, 138]).any() or (xyz.min(0) > [47, 25, 152]).any():
            continue
        for material, indexes in batches:
            if material not in {"Cavern", "Rift", "Scarp", "Lichen", "Granite", "Layer", "Shelf", "Rock", "Moss", "RainRock"}:
                continue
            triangles = xyz[indexes]
            valid = ((triangles.max(1) > [34, 13, 138]).all(1)
                     & (triangles.min(1) < [47, 25, 152]).all(1))
            if valid.any():
                walls[name + " " + material] = triangles[valid]
    if points is None or faces is None or not len(faces) or not walls:
        raise ValueError("泉口或周边岩体缺失，请检查对象名和实际范围")
    # 只合并相距约十微米以内的接缝顶点，再沿共边或共点传播编号。
    unique, remap = np.unique(points.astype("f8").round(5), axis=0, return_inverse=True)
    tri = remap.ravel()[faces]
    roots = np.arange(len(unique))
    while True:
        minimum = roots[tri].min(1)
        old = roots.copy()
        for i in range(3):
            np.minimum.at(roots, tri[:, i], minimum)
        roots = roots[roots]
        if np.array_equal(roots, old):
            break
    groups = roots[tri[:, 0]]
    return [points[faces[groups == number]] for number in np.unique(groups)], walls


def through(side, base):
    """从一侧三角形的三条棱，依次求穿过另一侧三角形的交点。"""
    origin, y, z = base.transpose(1, 0, 2)
    u_axis, v_axis = y - origin, z - origin
    mask = np.zeros(len(side), bool)
    for k in range(3):
        p = side[:, k]
        direction = side[:, (k + 1) % 3] - p
        delta = p - origin
        h = np.cross(direction, v_axis)
        det = (h * u_axis).sum(1)
        usable = abs(det) > 1e-12
        det[~usable] = 1.
        u = (delta * h).sum(1) / det
        q = np.cross(delta, u_axis)
        v = (direction * q).sum(1) / det
        t = (v_axis * q).sum(1) / det
        mask |= usable & (u > 0) & (v > 0) & (u + v < 1) & (t > 0) & (t < 1)
    return mask


def crossings(a, b):
    upper, lower = a.max((0, 1)), a.min((0, 1))
    if (upper < b.min((0, 1))).any() or (lower > b.max((0, 1))).any():
        return 0
    b = b[(b.min(1) < upper).all(1) & (b.max(1) > lower).all(1)]
    if not len(b):
        return 0
    i, j = np.where((a.max(1)[:, None] >= b.min(1)[None]).all(2)
                    & (a.min(1)[:, None] <= b.max(1)[None]).all(2))
    if not len(i):
        return 0
    u, v = a[i].astype("f8"), b[j].astype("f8")
    return int((through(u, v) | through(v, u)).sum())


def check(output):
    parts, walls = pieces()
    adjacent = [set() for _ in parts]
    direct = []
    for i, triangles in enumerate(parts):
        for j, other in enumerate(parts[:i]):
            if crossings(triangles, other):
                adjacent[i].add(j)
                adjacent[j].add(i)
        hits = {name: crossings(triangles, base) for name, base in walls.items()}
        direct.append({name: count for name, count in hits.items() if count})
    anchored = {i for i, hits in enumerate(direct) if hits}
    while True:
        update = anchored | {i for i, links in enumerate(adjacent) if links & anchored}
        if update == anchored:
            break
        anchored = update
    writer = csv.writer(output)
    writer.writerow(["编号", "三角面数", "包围盒中心横向米", "高度米", "纵深米", "相交的石块编号", "基体名称与相交面片对数", "检查"])
    for i, sample in enumerate(parts):
        center = .5 * (sample.max((0, 1)) + sample.min((0, 1)))
        state = "与基体直接相交" if direct[i] else "通过邻石连接" if i in anchored else "未检出连接"
        writer.writerow([i + 1, len(sample), *[f"{x:.3f}" for x in center],
                         "、".join(str(j + 1) for j in sorted(adjacent[i])),
                         "、".join(f"{k}（{v}）" for k, v in direct[i].items()), state])
    if len(anchored) != len(parts):
        raise ValueError("存在未检出连接的石唇，请复核表内位置")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--输出", type=Path)
    args = parser.parse_args()
    if args.输出:
        with args.输出.open("w", encoding="utf-8-sig", newline="") as stream:
            check(stream)
    else:
        check(sys.stdout)
