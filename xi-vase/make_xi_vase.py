"""囍 花瓶：前后两片囍字板 + 左右两片单喜侧板（底部空心），适配 Entina TINA2S (100 x 105 x 100 mm)。
每片侧板平躺打印：粗糙的贴床面 = 花瓶内侧，光滑的顶面 = 花瓶外侧。
四角为 45° 斜接，接缝只在转角棱线上；连接用藏在斜面里的 1.75mm 耗材销钉。
"""
import numpy as np, trimesh
from shapely.geometry import box as sbox, Point
from shapely.ops import unary_union

W, H, T = 94.0, 100.0, 7.0          # 侧板外宽、高、厚 (mm)
# 单个「喜」13 列；每行 (图案, 高度单位)，# = 实体。粗笔画 + 细缝，接近照片风格
A_ROWS = [
 ("....#####....", 2),   # 十 顶
 ("#############", 3),   # 长横（两个喜相连）
 (".....###.....", 1),   # 细缝
 (".###########.", 2),   # 士 下横
 (".##.......##.", 1),   # 细缝
 (".###########.", 2),   # 口 上
 (".##.......##.", 1),   # 口 中缝
 (".###########.", 2),   # 口 下
 ("..###...###..", 1),   # 丷
 ("#############", 3),   # 长横（两个喜相连）
 ("..###...###..", 1),   # 细缝（两侧开口）
 ("#############", 2),   # 下口 上
 ("##.........##", 1),   # 下口 中缝
 ("#############", 3),   # 下口 下
]
JOIN_ROWS = {1, 9}                    # 两个喜之间相连的行
A = [p for p, h in A_ROWS]
ROW_H = [h for p, h in A_ROWS]
BITMAP = [a + ("#" if r in JOIN_ROWS else ".") + a for r, a in enumerate(A)]
# 侧面：单个「喜」
SIDE = A
NC, NR = len(BITMAP[0]), len(BITMAP)
cw, uh = W / NC, H / sum(ROW_H)
_top = np.concatenate([[0], np.cumsum(ROW_H)]) * uh
D = len(SIDE[0]) * cw                # 侧板外宽

# 斜接/销钉/底槽参数
PIN_D, PIN_DEPTH = 2.1, 4.0          # 1.75mm 耗材当销钉，孔径 2.1
EAR_R, EAR_T, EAR_CLIP = 5.0, 0.4, 2.0   # 防翘圆片半径/厚度/超出上下边的上限
PIN_Z = 1.9                          # 销孔中心离内侧面高度

def row_y(r):  # 行 r 的 y 范围（y=0 为花瓶底）
    return H - _top[r + 1], H - _top[r]

def panel(bm, W):
    cells = [sbox(c * cw, row_y(r)[0], (c + 1) * cw, row_y(r)[1])
             for r, line in enumerate(bm) for c, ch in enumerate(line) if ch == "#"]
    poly = unary_union(cells).buffer(0.01).buffer(-0.01)
    m = trimesh.creation.extrude_polygon(poly, T)          # z=0 内侧(贴床), z=T 外侧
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
    # 防翘「老鼠耳朵」：贴床面外角各放一片 0.4mm 薄圆片，打完掰掉（在花瓶内侧，看不到）
    foot = poly.intersection(sbox(T, 0, W - T, H))
    ears = []
    for g in getattr(foot, "geoms", [foot]):
        pts = list(g.exterior.coords)[:-1]
        for i, (x, y) in enumerate(pts):
            convex = g.intersection(Point(x, y).buffer(0.5)).area < 0.3 * np.pi * 0.25
            onedge = min(abs(x - T), abs(x - (W - T)), abs(y), abs(y - H)) < 1e-6
            if convex and onedge:
                ears.append(Point(x, y).buffer(EAR_R, 32))
    if ears:
        e = unary_union(ears).intersection(sbox(-1, -EAR_CLIP, W + 1, H + EAR_CLIP))
        m = trimesh.boolean.union([m, trimesh.creation.extrude_polygon(e, EAR_T) if e.geom_type == "Polygon"
                                   else trimesh.util.concatenate([trimesh.creation.extrude_polygon(q, EAR_T) for q in e.geoms])],
                                  engine="manifold")
    return m, ys

def assembly(front, side):
    parts = []
    R = trimesh.transformations.rotation_matrix
    for k, (p, w, dist) in enumerate([(front, W, D), (side, D, W), (front, W, D), (side, D, W)]):
        M = np.array([[1, 0, 0, -w / 2], [0, 0, -1, T - dist / 2], [0, 1, 0, 0], [0, 0, 0, 1.0]])
        q = p.copy(); q.apply_transform(M); q.apply_transform(R(k * np.pi / 2, [0, 0, 1]))
        parts.append(q)
    return trimesh.util.concatenate(parts)

if __name__ == "__main__":
    import os
    out = os.path.dirname(os.path.abspath(__file__))
    p, ys = panel(BITMAP, W); sd, _ = panel(SIDE, D)
    for n, m in (("front", p), ("side", sd)):
        print(n, "watertight", m.is_watertight, "bounds", m.bounds.round(2).tolist())
    print("pin y", [round(y, 1) for y in ys])
    p.export(f"{out}/xi_front_back.stl"); sd.export(f"{out}/xi_side_single.stl")
    s2 = sd.copy(); s2.apply_translation([D + 3, 0, 0])
    trimesh.util.concatenate([sd, s2]).export(f"{out}/xi_sides_2pcs.stl")
    assembly(p, sd).export(f"{out}/xi_assembly_preview.stl")
