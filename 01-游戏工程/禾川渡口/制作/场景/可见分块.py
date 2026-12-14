"""从实录机位估计切块收益。只决定如何重排索引，不记录任何机位可见表。

用带 numpy 的 Python 直接运行，默认仅演算。加 --write 写入 Scape/ViewBlocks.bytes。
真实绘制仍由每一台相机独立做包围盒检测，未采样的自由视角、倒影、阴影同样有效。
"""
import argparse
import csv
import io
import struct
import zlib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SCAPE = ROOT / "Hechuan/Assets/Resources/Scape"
TRACE = ROOT / "实机记录/入岭听泉/测量/行路逐帧.csv"
STATIC_EXCEPT = {"Veil", "Torrent", "Drizzle", "CavePool"}
WIND = {"Fire", "Flag", "Sumac", "Spray", "Elm", "Cedar", "Fern", "Grass", "Leaf"}
PAD = 0.14
# 仅作候选筛选的成本权重，单位为三角面。不能由此换算帧率。
DRAW = 4500
EXTRA = 700


def meshes(scene):
    """按物件读取运行时 HC07。整座山不同时驻留内存。"""
    with (SCAPE / (scene + ".bytes")).open("rb") as src:
        z = zlib.decompressobj(-15)
        buf = io.BytesIO()

        def read(n):
            nonlocal buf
            first = buf.read(n)
            if len(first) == n:
                return first
            chunks = [first]
            n -= len(first)
            while n:
                raw = src.read(65536)
                if not raw:
                    raise EOFError(scene)
                buf = io.BytesIO(z.decompress(raw))
                chunks.append(buf.read(n))
                n -= len(chunks[-1])
            return b"".join(chunks)

        def u():
            return int.from_bytes(read(4), "little")

        def word():
            return read(u()).decode()

        if read(4) != b"HC07":
            raise ValueError(scene)
        for _ in range(u()):
            name = word()
            if u() != 0:
                raise ValueError(name)
            count = u()
            xyz = np.frombuffer(read(count * 32), "<f4").reshape(-1, 8)[:, :3].copy()
            read(count * 4)
            sub = []
            for _ in range(u()):
                key = word()
                faces = np.frombuffer(read(u() * 4), "<i4").reshape(-1, 3)
                sub.append((key, faces))
            yield name, xyz, sub


def locked(name, sub):
    # 保留摄像机用的原始网格碰撞体，以及按名控制、倒影水面和透明瀑布。
    return ("山径" in name and "岩基" in name
            or name.startswith(("临渊·岩基", "听松楼", "崖门", "听泉·九响", "听泉·引灯", "听泉·伏流"))
            # 拆开冠顶岩面会改变第二级阴影的截断位置。保留茶楼顶上整片山崖的投影。
            or name.startswith("崖冠·")
            or name == "听瀑·松亭"
            or any(key in STATIC_EXCEPT for key, _ in sub))


class Survey:
    def __init__(self, scene):
        hill = scene == "Ridge"
        with TRACE.open(encoding="utf-8-sig") as f:
            rows = [r for r in csv.reader(f) if r[3] in ("山口", "上山", "沿街")
                    and (r[2] == "山岭") == hill][::6]
        self.count = len(rows)
        yaw, pitch, fov, distance, lift = (
            (1.1, 6.7, 46.81, 5.98, .223) if hill else (-7.871, 1.66, 43.21, 6.419, .188))
        yaw, pitch = np.radians([yaw, pitch])
        vf = np.tan(.5 * np.radians(fov))
        hf = vf * (3420 / 2148)
        cam = np.array([r[13:16] for r in rows], float)
        aim = np.array([r[10:13] for r in rows], float) - cam
        # 首帧使用 FollowShot 的初始朝向。后续俯仰由视点和脚下点估算，忽略收臂和跳跃。
        aim[:, 1] += .694 + distance * lift
        aim[0] = [np.sin(yaw) * np.cos(pitch), -np.sin(pitch), np.cos(yaw) * np.cos(pitch)]
        weights = np.full(len(cam), .65 / len(cam))
        weights[0] += .20
        if not hill:
            cam = np.vstack((cam, cam * [1, -1, 1]))
            aim = np.vstack((aim, aim * [1, -1, 1]))
            weights = np.tile(weights * .5, 2)
        # 补充环顾、回头看所代表的绘制成本，以免只针对前行方向过细拆分。
        reverse = np.arange(0, self.count, 4)
        cam = np.vstack((cam, cam[reverse]))
        aim = np.vstack((aim, aim[reverse] * [-1, 1, -1]))
        self.weights = np.r_[weights, np.full(len(reverse), .15 / len(reverse))]
        fw = aim / np.linalg.norm(aim, axis=1)[:, None]
        rt = np.cross([0, 1, 0], fw)
        rt /= np.linalg.norm(rt, axis=1)[:, None]
        up = np.cross(fw, rt)
        normals = np.stack((fw * hf + rt, fw * hf - rt, fw * vf + up,
                            fw * vf - up, fw, -fw), axis=1)
        t = np.sum(normals * cam[:, None], axis=-1) + [0, 0, 0, 0, .062, -880]
        if not hill:
            t[self.count:2 * self.count, 4:] += [.028, 256]
        self.planes = normals.reshape(-1, 3).T
        self.planes_abs = np.abs(self.planes)
        self.t = t.ravel()

    def inside(self, lo, hi):
        # 每个盒子沿每个视锥面的最远支撑点仍在外，才允许整体剔除。
        d = ((lo + hi) * .5) @ self.planes + ((hi - lo) * .5) @ self.planes_abs
        return (d >= self.t).reshape(-1, len(self.weights), 6).all(2)

    def split(self, low, high, centers, ids, seen, pad, depth=0):
        if len(ids) <= 5200 or depth >= 5 or not seen.any():
            return [(ids, seen)]
        # 每个轴仅试 11 个切口。分到同一侧的三角形总是完整保留，允许两侧盒子重叠。
        options = []
        c = centers[ids]
        a, b = low[ids], high[ids]
        for axis in range(3):
            start, stop = c[:, axis].min(), c[:, axis].max()
            if stop - start < 4.:
                continue
            bucket = np.clip(((c[:, axis] - start) * (12 / (stop - start))).astype(int), 0, 11)
            order = np.argsort(bucket, kind="stable")
            hist = np.bincount(bucket, minlength=12)
            bins = np.flatnonzero(hist)
            counts = hist[bins]
            if len(bins) < 2:
                continue
            prefix = counts.cumsum()[:-1]
            cuts = np.r_[0, prefix]
            lo = np.minimum.reduceat(a[order], cuts, axis=0)
            hi = np.maximum.reduceat(b[order], cuts, axis=0)
            left_lo = np.minimum.accumulate(lo, axis=0)[:-1]
            left_hi = np.maximum.accumulate(hi, axis=0)[:-1]
            right_lo = np.minimum.accumulate(lo[::-1], axis=0)[-2::-1]
            right_hi = np.maximum.accumulate(hi[::-1], axis=0)[-2::-1]
            left = self.inside(left_lo - pad, left_hi + pad) & seen
            right = self.inside(right_lo - pad, right_hi + pad) & seen
            right_size = len(ids) - prefix
            cost = (prefix + DRAW) * (left @ self.weights) + (right_size + DRAW) * (right @ self.weights)
            gain = (len(ids) + DRAW) * (seen @ self.weights) - cost - EXTRA
            gain[np.minimum(prefix, right_size) < 1200] = -1
            i = np.argmax(gain)
            if gain[i] > 0:
                options.append((gain[i], bucket <= bins[i], left[i], right[i]))
        if not options:
            return [(ids, seen)]
        _, mask, ls, rs = max(options, key=lambda r: r[0])
        return (self.split(low, high, centers, ids[mask], ls, pad, depth + 1)
                + self.split(low, high, centers, ids[~mask], rs, pad, depth + 1))

    def part(self, group, x, sub):
        original = self.inside(x.min(0), x.max(0))[0]
        total = sum(len(f) for _, f in sub)
        baseline = np.stack((original * total, original * len(sub)))
        if locked(group, sub) or total < 11000:
            return [], baseline, baseline
        updated = np.zeros_like(baseline)
        plan, rest = [], []
        for index, (key, faces) in enumerate(sub):
            if len(faces) < 1200:
                rest.append(index)
                continue
            pad = PAD if key in WIND else .01
            p = x[faces]
            low = np.minimum(np.minimum(p[:, 0], p[:, 1]), p[:, 2])
            high = np.maximum(np.maximum(p[:, 0], p[:, 1]), p[:, 2])
            center = (p[:, 0] + p[:, 1] + p[:, 2]) / 3
            del p
            visible = self.inside(low.min(0) - pad, high.max(0) + pad)[0] & original
            blocks = self.split(low, high, center, np.arange(len(faces)), visible, pad)
            gain = (len(faces) + DRAW) * (original @ self.weights)
            gain -= sum((len(ids) + DRAW) * (seen @ self.weights) + EXTRA for ids, seen in blocks)
            if gain <= 0 and not (len(sub) == 1 and len(blocks) > 1):
                rest.append(index)
                continue
            for ids, seen in blocks:
                plan.append([(index, ids)])
                updated[0] += seen * len(ids)
                updated[1] += seen
        if not plan:
            return [], baseline, baseline
        if rest:
            plan.insert(0, [(i, np.arange(len(sub[i][1]))) for i in rest])
            updated[0] += original * sum(len(sub[i][1]) for i in rest)
            updated[1] += original * len(rest)
        gain = (baseline - updated) @ self.weights
        if len(plan) < 2 or gain[0] + DRAW * gain[1] < (len(plan) - 1) * EXTRA + 600:
            return [], baseline, baseline
        return plan, baseline, updated


def word(text):
    b = text.encode("utf8")
    return struct.pack("<I", len(b)) + b


def pack(x, sub, plan):
    """保存每一块引用的原三角形连续区间。所有位置、法线、颜色、UV 均来自原网格。"""
    data = io.BytesIO()
    data.write(struct.pack("<II", len(x), len(sub)))
    for key, faces in sub:
        data.write(word(key) + struct.pack("<I", len(faces)))
    data.write(struct.pack("<I", len(plan)))
    checks = [np.zeros(len(faces), np.uint8) for key, faces in sub]
    vertices = 0
    for block in plan:
        refs = np.concatenate([sub[i][1][ids].ravel() for i, ids in block])
        if refs.min() < 0 or refs.max() >= len(x):
            raise ValueError("索引越界")
        count = np.unique(refs).size
        vertices += count
        if count > 65534:
            raise ValueError("分块超过 16 位索引容量")
        pad = PAD if sub[block[0][0]][0] in WIND else .01
        if len(block) > 1:
            pad = -1.0  # 多材质余组沿用原始包围盒
        data.write(struct.pack("<IIIf", count, len(refs), len(block), pad))
        for i, ids in block:
            if not np.all(np.diff(ids) > 0):
                raise ValueError("块内面序不连续递增")
            checks[i][ids] += 1
            boundaries = np.r_[0, np.flatnonzero(np.diff(ids) != 1) + 1, len(ids)]
            runs = np.column_stack((ids[boundaries[:-1]], np.diff(boundaries))).astype("<i4")
            data.write(struct.pack("<II", i, len(runs)))
            data.write(runs.tobytes())
    if any(np.any(x != 1) for x in checks):
        raise ValueError("原始三角面有遗漏或重复")
    return data.getvalue(), vertices - len(x)


def generate():
    out = io.BytesIO()
    out.write(b"VB01")
    for scene in ("Ridge", "Hechuan"):
        survey = Survey(scene)
        before, after = [], []
        groups = blocks = extra = 0
        for name, x, sub in meshes(scene):
            if name.startswith("听泉·引灯"):
                continue
            plan, old, new = survey.part(name, x, sub)
            before.append(old)
            after.append(new)
            if not plan:
                continue
            chunk, added = pack(x, sub, plan)
            out.write(word(scene + "/" + name) + struct.pack("<I", len(chunk)) + chunk)
            extra += added
            groups += 1
            blocks += len(plan) - 1
        print(f"{scene}  选择 {groups} 组，新增 {blocks} 个渲染器，重复顶点 {extra}")
        n = survey.count
        for label, matrix in (("分块前", sum(before)), ("分块后", sum(after))):
            def line(a):
                return f"{a[0]:.0f} 面 / {a[1]:.1f} 次提交"
            print(label, "主镜首帧", line(matrix[:, 0]), "主镜均值", line(matrix[:, :n].mean(1)))
            if scene == "Hechuan":
                print(label, "倒影均值", line(matrix[:, n:2*n].mean(1)))
    z = zlib.compressobj(6, zlib.DEFLATED, -15)
    return z.compress(out.getvalue()) + z.flush()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="写入静态索引分块数据")
    opts = parser.parse_args()
    payload = generate()
    print("压缩计划字节数", len(payload))
    if opts.write:
        (SCAPE / "ViewBlocks.bytes").write_bytes(payload)
