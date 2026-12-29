"""福字灯 · 小型测试版 v1（概念效果图）
- 不放电池，USB 线从底边接出来供电；字里面只放一条细灯带（USB 铜线灯 / 3 mm COB）。
- 尺寸缩到一块就能打完：约 88 × 92 mm，总厚约 13 mm。"""
import os, sys, numpy as np, trimesh, shapely
from scipy import ndimage
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize
from shapely.geometry import Polygon
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fu_an import glyph
OUT = os.environ.get("OUT", "/tmp/claude-0/s/864081222298/scratchpad")
SIZE = 78.0                                   # 字高
g = glyph(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts/MaShanZheng-Regular.ttf"), size=SIZE)
g = g.buffer(1.9, quad_segs=8).buffer(1.4, quad_segs=8).buffer(-2.8, quad_segs=8).buffer(1.4, quad_segs=8)
base = Polygon(g.buffer(5.0, quad_segs=8).exterior)
BASE_T, LET_H, RR, SHELL = 3.0, 9.0, 3.5, 1.0
RES = 0.25; x0, y0, x1, y1 = base.bounds; PAD = 3
def R(geom):
    from PIL import Image, ImageDraw
    W, H = int((x1 - x0 + 2 * PAD) / RES), int((y1 - y0 + 2 * PAD) / RES)
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    T = lambda c: [((x - x0 + PAD) / RES, H - (y - y0 + PAD) / RES) for x, y in c]
    for p in getattr(geom, "geoms", [geom]):
        d.polygon(T(p.exterior.coords), fill=1)
        for h in p.interiors: d.polygon(T(h.coords), fill=0)
    return np.array(im, bool)
L = R(g); B = R(base)
H, W = B.shape; yy, xx = np.mgrid[0:H, 0:W]; X = x0 - PAD + (xx + 0.5) * RES; Y = y1 + PAD - (yy + 0.5) * RES
dL = np.zeros(L.shape); dL[L] = shapely.distance(shapely.points(X[L], Y[L]), g.boundary)
dB = ndimage.distance_transform_edt(B) * RES; dOut = ndimage.distance_transform_edt(~L) * RES
ZW = BASE_T + LET_H - RR
zL = ZW + RR * np.sqrt(1 - (1 - np.clip(dL / RR, 0, 1)) ** 2) + 1.0 * np.clip(dL / 6, 0, 1)
rng = np.random.default_rng(3); pts = rng.uniform([x0, y0], [x1, y1], (130, 2))
dd, _ = cKDTree(pts).query(np.c_[X.ravel(), Y.ravel()], k=2); edge = (dd[:, 1] - dd[:, 0]).reshape(H, W)
zB = np.full(B.shape, 1.0) + 1.4 * (edge < 1.1)
zB = np.where(dB < 1.6, BASE_T, zB); zB = np.where((dOut < 1.8) & ~L, BASE_T + 0.8, zB); zB = ndimage.gaussian_filter(zB, 0.8)
def hmesh(mask, Z):
    idx = -np.ones(mask.shape, int); n = mask.sum(); idx[mask] = np.arange(n)
    V = np.c_[X[mask], Y[mask], Z[mask]]
    a = idx[:-1, :-1]; b = idx[:-1, 1:]; c = idx[1:, :-1]; d = idx[1:, 1:]
    ok = (a >= 0) & (b >= 0) & (c >= 0) & (d >= 0)
    return trimesh.Trimesh(V, np.r_[np.c_[a[ok], c[ok], b[ok]], np.c_[b[ok], c[ok], d[ok]]], process=False)
mL = hmesh(L, zL); mB = hmesh(B & ~ndimage.binary_erosion(L, iterations=2), zB)
wall = trimesh.creation.extrude_polygon(g, ZW - 0.3); wall.apply_translation([0, 0, 0.3])
bslab = trimesh.creation.extrude_polygon(base, 1.0)
# 灯带路径：沿笔画中心线，每 7 mm 一颗灯
sk = skeletonize(L & (ndimage.distance_transform_edt(L) * RES > 1.5))
P = np.c_[X[sk], Y[sk]]; keep = []
for p in P[np.lexsort((P[:, 0], -P[:, 1]))]:
    if all(np.hypot(*(p - q)) > 7.0 for q in keep): keep.append(p)
leds = [trimesh.creation.icosphere(subdivisions=2, radius=1.3).apply_translation([x, y, BASE_T + 1.6]) for x, y in keep]
wire = []
for p in P[::3]: wire.append(trimesh.creation.box([0.6, 0.6, 0.6]).apply_translation([p[0], p[1], BASE_T + 1.0]))
# USB 线：从底边中间接出去
by = base.bounds[1]; cx = base.centroid.x
cable = trimesh.creation.cylinder(radius=1.6, segment=[[cx, by + 6, 1.8], [cx, by - 40, 1.8]], sections=24)
plug = trimesh.creation.box([12, 20, 4.5]).apply_translation([cx, by - 50, 1.8])
print("外形", np.round([x1 - x0, y1 - y0], 1), "mm；总厚", round(zL.max(), 1), "mm；灯珠", len(keep), "颗；笔画最窄",
      round(2 * (ndimage.distance_transform_edt(L) * RES)[sk].min(), 1), "mm")
sc = trimesh.Scene(); sc.add_geometry(mL, node_name="letter"); sc.add_geometry(wall, node_name="letterwall"); sc.add_geometry(mB, node_name="base")
sc.add_geometry(bslab, node_name="baseslab")
sc.export(os.path.join(OUT, "fu_mini.glb"))
# 透视图（字面半透明，看里面的灯带）用 lb.js
import json
for nm, m in (("mini_letter", trimesh.util.concatenate([mL, wall])), ("mini_base", trimesh.util.concatenate([mB, bslab])),
              ("mini_leds", trimesh.util.concatenate(leds)), ("mini_wire", trimesh.util.concatenate(wire)), ("mini_cable", trimesh.util.concatenate([cable, plug]))):
    m.export(os.path.join(OUT, nm + ".stl"))
Lt = [{"c": 16777215, "i": 14000, "p": [-90, -140, 170]}, {"c": 16777215, "i": 8000, "p": [140, -40, 60]}]
json.dump({"parts": [{"f": "mini_base.stl", "c": 0xD9A441, "rough": 0.35}, {"f": "mini_letter.stl", "c": 0xE02020, "rough": 0.4, "o": 0.3},
                     {"f": "mini_leds.stl", "c": 0xFFE080, "rough": 0.2}, {"f": "mini_wire.stl", "c": 0xB87333, "rough": 0.3}, {"f": "mini_cable.stl", "c": 0x202020, "rough": 0.5}],
           "cam": [30, -150, 160], "at": [0, -8, 0], "fov": 36, "lights": Lt}, open(os.path.join(OUT, "lb_spec_mini_xray.json"), "w"))
json.dump({"parts": [{"f": "mini_base.stl", "c": 0xD9A441, "rough": 0.35}, {"f": "mini_letter.stl", "c": 0xD01820, "rough": 0.4},
                     {"f": "mini_cable.stl", "c": 0x202020, "rough": 0.5}],
           "cam": [150, -110, 60], "at": [0, -5, 3], "fov": 30, "lights": Lt}, open(os.path.join(OUT, "lb_spec_mini_side.json"), "w"))
