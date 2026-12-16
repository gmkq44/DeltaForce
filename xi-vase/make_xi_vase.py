"""囍 花瓶：前后两片囍字板 + 左右两片单喜侧板（底部空心），适配 Entina TINA2S (100 x 105 x 100 mm)。
每片侧板平躺打印：粗糙的贴床面 = 花瓶内侧，光滑的顶面 = 花瓶外侧。
四角为 45° 斜接，接缝只在转角棱线上；连接用藏在斜面里的 1.75mm 耗材销钉。
"""
import numpy as np, trimesh
from shapely.geometry import box as sbox
from shapely.ops import unary_union

W, H, T = 94.0, 100.0, 7.0          # 侧板外宽、高、厚 (mm)
# 单个「喜」13 列；每行 (图案, 高度单位)，# = 实体。粗笔画 + 细缝，接近照片风格
A_ROWS = [
 ("....#####....", 2),   # 十 顶
 ("#############", 3),   # 长横（两个喜相连）
 (".....###.....", 1),   # 细缝
 (".###########.", 2),   # 士 下横
 ("....#####....", 1),   # 细缝（士 与 口 分开，中间相连）
 (".###########.", 2),   # 口 上
 (".##.......##.", 1),   # 口 中缝
 (".###########.", 2),   # 口 下
 ("..###...###..", 1),   # 丷
 ("#############", 3),   # 长横（两个喜相连）
 ("....#####....", 1),   # 细缝（一 与 下口 分开，中间相连）
 ("#############", 2),   # 下口 上
 ("##.........##", 1),   # 下口 中缝
 ("#############", 3),   # 下口 下
]
JOIN_ROWS = {1, 9}                    # 两个喜之间相连的行
import sys
DEFAULT = "wide"                      # 正式版本：侧面加宽
VARIANT = sys.argv[1] if len(sys.argv) > 1 else DEFAULT   # std / wide / bold / wide_bold
if "bold" in VARIANT:
    # 粗笔画版：细缝变得更细（0.6 单位），槽口变短，笔画相对更粗
    A_ROWS = [(p, 0.6 if h == 1 else h) for p, h in A_ROWS]
    A_ROWS[6] = (".###.....###.", 0.6)
    A_ROWS[12] = ("###.......###", 0.6)
A = [p for p, h in A_ROWS]
ROW_H = [h for p, h in A_ROWS]
BITMAP = [a + ("#" if r in JOIN_ROWS else ".") + a for r, a in enumerate(A)]
# 侧面：单个「喜」
SIDE = A
NC, NR = len(BITMAP[0]), len(BITMAP)
cw, uh = W / NC, H / sum(ROW_H)
_top = np.concatenate([[0], np.cumsum(ROW_H)]) * uh
FRONT_COLW = [cw] * NC
# 加宽侧面版：只把第 3、9 列（横笔画和槽口所在）拉宽，竖笔画粗细不变
SIDE_COLW = [cw * (4.0 if ("wide" in VARIANT and c in (3, 9)) else 1.0) for c in range(len(SIDE[0]))]
D = sum(SIDE_COLW)                   # 侧板外宽

# 斜接/销钉/底槽参数
R_IN, R_OUT, CH = 1.0, 1.5, 0.8     # 内凹圆角、外凸圆角、正面倒角 (mm)
PIN_D, PIN_DEPTH = 2.1, 4.0          # 1.75mm 耗材当销钉，孔径 2.1
PIN_Z = 1.9                          # 销孔中心离内侧面高度

def row_y(r):  # 行 r 的 y 范围（y=0 为花瓶底）
    return H - _top[r + 1], H - _top[r]

def ext(p, z0, z1):
    gs = getattr(p, "geoms", [p])
    ms = [trimesh.creation.extrude_polygon(g, z1 - z0) for g in gs if g.area > 0.01]
    m = trimesh.util.concatenate(ms); m.apply_translation([0, 0, z0]); return m

def panel(bm, colw):
    W = sum(colw); xs = np.concatenate([[0], np.cumsum(colw)])
    cells = [sbox(xs[c], row_y(r)[0], xs[c + 1], row_y(r)[1])
             for r, line in enumerate(bm) for c, ch in enumerate(line) if ch == "#"]
    poly = unary_union(cells).buffer(0.01, join_style=2).buffer(-0.01, join_style=2)
    # 圆角：内凹角 R_IN、外凸角 R_OUT（槽口两头也会变圆），像照片那样柔和
    q = dict(quad_segs=4)            # 圆角分段少一点，文件小、切片软件好读
    poly = poly.buffer(R_IN, **q).buffer(-R_IN, join_style=2).buffer(-R_OUT, join_style=2).buffer(R_OUT, **q).simplify(0.02)
    # 正面（z=T）边缘倒角：按 0.2mm 层高做成台阶；转角斜接处不倒角，保持接缝严密
    keep = sbox(-1, -1, CH + 0.5, H + 1).union(sbox(W - CH - 0.5, -1, W + 1, H + 1))
    n = int(round(CH / 0.2))
    slabs = [ext(poly, 0, T - CH)]
    for k in range(n):
        p = poly.buffer(-0.2 * (k + 1), join_style=2).union(poly.intersection(keep)).simplify(0.02)
        slabs.append(ext(p, T - CH + 0.2 * k, T - CH + 0.2 * (k + 1)))
    m = trimesh.boolean.union(slabs, engine="manifold")   # z=0 内侧(贴床), z=T 外侧
    cut = []
    # 45° 斜接：去掉 x+z<T（左）和 (W-x)+z<T（右）
    for s in (0, 1):
        pts = []
        for y in (-1, H + 1):
            for (x, z) in ((-1, -1), (T + 1, -1), (-1, T + 1)):
                pts.append((W - x if s else x, y, z))
        cut.append(trimesh.convex.convex_hull(np.array(pts)))
    # 销孔：垂直于斜面
    # 销钉：放在转角处实体段的中间（段长 >20mm 放两颗）
    ys, r = [], 0
    while r < NR:
        if bm[r][0] == "#":
            r2 = r
            while r2 + 1 < NR and bm[r2 + 1][0] == "#": r2 += 1
            y0, y1 = row_y(r2)[0], row_y(r)[1]
            ys += [y0 + (y1 - y0) * f for f in ((0.25, 0.75) if y1 - y0 > 20 else (0.5,))]
            r = r2 + 1
        else: r += 1
    for s in (0, 1):
        x0 = T - PIN_Z
        d = np.array([1.0, 0, 1.0]) / np.sqrt(2)
        if s: x0, d = W - x0, np.array([-1.0, 0, 1.0]) / np.sqrt(2)
        for y in ys:
            c = np.array([x0, y, PIN_Z])
            L = PIN_DEPTH + 1
            cyl = trimesh.creation.cylinder(radius=PIN_D / 2, height=L, sections=32)
            cyl.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], d))
            cyl.apply_translation(c + d * (L / 2 - 1))
            cut.append(cyl)
    m = m.difference(trimesh.boolean.union(cut, engine="manifold"), engine="manifold")
    return m, ys

def assembly(front, side):
    parts = []
    R = trimesh.transformations.rotation_matrix
    for k, (p, w, dist) in enumerate([(front, W, D), (side, D, W), (front, W, D), (side, D, W)]):
        M = np.array([[1, 0, 0, -w / 2], [0, 0, -1, T - dist / 2], [0, 1, 0, 0], [0, 0, 0, 1.0]])
        q = p.copy(); q.apply_transform(M); q.apply_transform(R(k * np.pi / 2, [0, 0, 1]))
        parts.append(q)
    return trimesh.util.concatenate(parts)

INITIALS = "JYQ"                     # 新人名字简写，放在中间那条长横上
TEXT_CAP, TEXT_DEPTH = 9.0, 0.8      # 字高、凸出/凹进深度 (mm)

def initials_poly(text=INITIALS):
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    from shapely.geometry import Polygon
    from shapely import affinity
    tp = TextPath((0, 0), text, size=10, prop=FontProperties(fname="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
    shape = None
    for ring in tp.to_polygons():
        if len(ring) < 3: continue
        p = Polygon(ring).buffer(0)
        shape = p if shape is None else shape.symmetric_difference(p)
    x0, y0, x1, y1 = shape.bounds
    k = TEXT_CAP / (y1 - y0)
    shape = affinity.scale(affinity.translate(shape, -(x0 + x1) / 2, -(y0 + y1) / 2), k, k, origin=(0, 0))
    yb0, yb1 = row_y(9)                                  # 中间长横（两个喜相连）
    return affinity.translate(shape, W / 2, (yb0 + yb1) / 2).simplify(0.03)

def front_with_initials(p, mode):
    poly = initials_poly()
    gs = getattr(poly, "geoms", [poly])
    if mode == "raised":
        t = trimesh.util.concatenate([ext(g, T - 0.2, T + TEXT_DEPTH) for g in gs])
        return trimesh.boolean.union([p, t], engine="manifold")
    t = trimesh.util.concatenate([ext(g, T - TEXT_DEPTH, T + 1) for g in gs])
    return trimesh.boolean.difference([p, t], engine="manifold")

if __name__ == "__main__":
    import os
    out = os.path.dirname(os.path.abspath(__file__))
    if VARIANT != DEFAULT:
        out = os.path.join(out, "variants", VARIANT); os.makedirs(out, exist_ok=True)
    p, ys = panel(BITMAP, FRONT_COLW); sd, _ = panel(SIDE, SIDE_COLW)
    for n, m in (("front", p), ("side", sd)):
        print(n, "watertight", m.is_watertight, "bounds", m.bounds.round(2).tolist())
    print("pin y", [round(y, 1) for y in ys])
    p.export(f"{out}/xi_front_back.stl"); sd.export(f"{out}/xi_side_single.stl")
    if 2 * D + 3 <= 98:                # 两片侧板放得下一盘才输出
        s2 = sd.copy(); s2.apply_translation([D + 3, 0, 0])
        trimesh.util.concatenate([sd, s2]).export(f"{out}/xi_sides_2pcs.stl")
    assembly(p, sd).export(f"{out}/xi_assembly_preview.stl")
    if VARIANT == DEFAULT:
        for mode, tag in (("raised", "raised_凸字"), ("engraved", "engraved_凹字")):
            pm = front_with_initials(p, mode)
            fn = f"{out}/xi_front_{INITIALS}_{mode}.stl"
            pm.export(fn)
            print(fn, pm.is_watertight, pm.is_winding_consistent, pm.extents.round(2), os.path.getsize(fn) // 1024, "KB",
                  "minedge", round(pm.edges_unique_length.min(), 4))
            if mode == "raised":
                assembly(pm, sd).export(f"{out}/xi_assembly_{INITIALS}_preview.stl")
