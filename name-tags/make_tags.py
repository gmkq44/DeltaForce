"""开学名字牌（v1，示意名字）：
A 书包挂牌  B 水瓶名字圈（TPU，套上去）  C 小吊牌（笔袋拉链、钥匙圈）
改名字：NAME / CLS 环境变量。字是凸起 1 mm，打完可以用马克笔涂字面，或打印时换色。"""
import os, numpy as np, trimesh
from shapely.geometry import Polygon, box, Point
from shapely import affinity
from shapely.ops import unary_union
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
HERE = os.path.dirname(os.path.abspath(__file__)); VER = os.environ.get("VER", "1")
FONT = os.environ.get("FONT", "/home/user/DeltaForce/fu-figure/fonts/NotoSansSC-Black.otf")
NAME = os.environ.get("NAME", "陈小明"); CLS = os.environ.get("CLS", "三年级 2 班")
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
def text(s, h):
    tp = TextPath((0, 0), s, size=10, prop=FontProperties(fname=FONT)); sh = None
    for ring in tp.to_polygons():
        if len(ring) < 3: continue
        p = Polygon(ring).buffer(0); sh = p if sh is None else sh.symmetric_difference(p)
    x0, y0, x1, y1 = sh.bounds; k = h / 10.0 * 10 / (tp.get_extents().height or 10)
    sh = affinity.scale(affinity.translate(sh, -(x0 + x1) / 2, -(y0 + y1) / 2), h / (y1 - y0) if len(s) > 0 else 1, h / (y1 - y0), origin=(0, 0))
    return sh
def fit(sh, w, h):
    x0, y0, x1, y1 = sh.bounds; k = min(w / (x1 - x0), h / (y1 - y0))
    return affinity.scale(sh, k, k, origin=(0, 0))
def rrect(w, h, r): return box(-w / 2 + r, -h / 2 + r, w / 2 - r, h / 2 - r).buffer(r, quad_segs=12)
def ext(g, h, z0=0.0):
    m = trimesh.util.concatenate([trimesh.creation.extrude_polygon(p, h) for p in getattr(g, "geoms", [g]) if p.area > 0.2]); m.apply_translation([0, 0, z0]); return m
out = {}
# ---------- A 书包挂牌 64×38×3，顶上开孔挂钥匙圈 / 扎带 ----------
W, H, T, TXT = 64, 38, 3.0, 1.0
plate = rrect(W, H, 6).union(Point(0, H / 2).buffer(7.5, quad_segs=16))
hole = Point(0, H / 2 + 1.5).buffer(3.0, quad_segs=24)
rim = plate.difference(plate.buffer(-1.6, quad_segs=12))
name = affinity.translate(fit(text(NAME, 10), W - 12, 13), 0, 3.5)
cls = affinity.translate(fit(text(CLS, 10), W - 18, 6.5), 0, -11)
A = U([ext(plate.difference(hole), T), ext(rim.difference(hole.buffer(1.6)), TXT, T), ext(name.union(cls), TXT, T)])
out["A_bag_tag"] = A
# ---------- B 水瓶圈：内径按瓶子，TPU 套上去 ----------
BOT_D = float(os.environ.get("BOTTLE_D", 70)); RING_H, RING_T = 14.0, 1.6
ri = BOT_D / 2 - 1.0                       # 比瓶子小 2 mm，TPU 拉紧
ring = D(trimesh.creation.cylinder(radius=ri + RING_T, height=RING_H, sections=180), trimesh.creation.cylinder(radius=ri, height=RING_H + 2, sections=180))
ring.apply_translation([0, 0, RING_H / 2])
lab = fit(text(NAME + "  " + CLS, 10), np.pi * (ri + RING_T) * 0.55, 8.5)
# 把平面字包到圆柱外面（字凸 0.9）
tm = ext(lab, 0.9 + 0.4); v_, f_ = trimesh.remesh.subdivide_to_size(tm.vertices, tm.faces, max_edge=2.0); tm = trimesh.Trimesh(v_, f_)
v = tm.vertices.copy(); R0 = ri + RING_T - 0.4
ang = v[:, 0] / R0; rr = R0 + v[:, 2]
tm.vertices = np.c_[rr * np.sin(ang), -rr * np.cos(ang), v[:, 1] + RING_H / 2]
B = U([ring, tm]); out["B_bottle_ring"] = B
# ---------- C 小吊牌 40×18 ----------
plate = rrect(40, 18, 5).union(Point(-20, 0).buffer(6, quad_segs=16)); hole = Point(-21.5, 0).buffer(2.5, quad_segs=24)
nm = affinity.translate(fit(text(NAME, 10), 28, 10.5), 3, 0)
C = U([ext(plate.difference(hole), 2.4), ext(plate.difference(plate.buffer(-1.4)).difference(hole.buffer(1.4)), 0.8, 2.4), ext(nm, 0.8, 2.4)])
out["C_mini_tag"] = C
for k, m in out.items():
    p = os.path.join(HERE, f"{k}_v{VER}.stl"); m.export(p)
    print(k, m.is_watertight, m.extents.round(1), os.path.getsize(p) // 1024, "KB", "块数", len(m.split(only_watertight=False)))
