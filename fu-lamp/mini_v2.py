"""福字灯 · 小型测试版 v2（概念效果图）
- 不要金色底座、不要外框：整个灯就是一个「福」字。
- 字是空心的壳，LED 铜线灯藏在里面，背面一块跟字同形状的背盖；USB 线从字底部背面出来。"""
import os, sys, json, numpy as np, trimesh, shapely
from skimage.measure import marching_cubes
from skimage.morphology import skeletonize
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fu_an import glyph
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OUT", "/tmp/claude-0/s/864081222298/scratchpad")
g = glyph(os.path.join(HERE, "fonts/MaShanZheng-Regular.ttf"), size=86.0)
g = g.buffer(1.9, quad_segs=8).buffer(1.4, quad_segs=8).buffer(-2.8, quad_segs=8).buffer(1.4, quad_segs=8)
H, RT, WALL, TOP = 12.0, 4.0, 1.6, 1.2          # 总厚、顶部圆角、侧壁、顶面
RES = 0.3
x0, y0, x1, y1 = g.bounds
xs = np.arange(x0 - 3, x1 + 3, RES); ys = np.arange(y0 - 3, y1 + 3, RES); zs = np.arange(-1, H + 1.5, RES)
Xg, Yg = np.meshgrid(xs, ys, indexing="ij"); shapely.prepare(g)
d = shapely.distance(shapely.points(Xg.ravel(), Yg.ravel()), g.boundary).reshape(Xg.shape)
d2 = np.where(shapely.contains_xy(g, Xg.ravel(), Yg.ravel()).reshape(Xg.shape), -d, d)
def ext(d2, Z, z0, z1, r):
    h = (z1 - z0) / 2; c = (z0 + z1) / 2; wx = d2[..., None] + r; wy = np.abs(Z - c) - h + r
    return np.sqrt(np.maximum(wx, 0) ** 2 + np.maximum(wy, 0) ** 2) + np.minimum(np.maximum(wx, wy), 0) - r
Z = zs[None, None, :]
Fo = np.maximum(ext(d2, Z, -RT - 1, H, RT), -Z)
Fi = ext(d2 + WALL, Z, -RT - 2, H - TOP, RT - 1.0)
def mc(F):
    F = np.pad(F, 1, constant_values=1.0); v, f, _, _ = marching_cubes(F, 0.0, spacing=(RES,) * 3)
    m = trimesh.Trimesh(v + np.array([xs[0], ys[0], zs[0]]) - RES, f); m.merge_vertices(); m.fill_holes()
    if m.volume < 0: m.invert()
    return m
solid = mc(Fo); shell = mc(np.maximum(Fo, -Fi))
cover2 = g.buffer(-WALL - 0.3, quad_segs=8)
cover = trimesh.creation.extrude_polygon(cover2, 1.6)
# 铜线灯：沿笔画中线，每 6 mm 一颗
L = ~(d2 > -2.2); inside = d2 < -2.2
sk = skeletonize(inside); P = np.c_[Xg[sk], Yg[sk]]; keep = []
for p in P[np.lexsort((P[:, 0], -P[:, 1]))]:
    if all(np.hypot(*(p - q)) > 6.0 for q in keep): keep.append(p)
leds = trimesh.util.concatenate([trimesh.creation.icosphere(subdivisions=2, radius=1.2).apply_translation([x, y, 3.2]) for x, y in keep])
wire = trimesh.util.concatenate([trimesh.creation.box([0.5, 0.5, 0.5]).apply_translation([x, y, 2.6]) for x, y in P[::2]])
# USB 线：从字最低那一笔的背面出来，往下
low = min((p for p in getattr(g, "geoms", [g])), key=lambda p: p.bounds[1]) if hasattr(g, "geoms") else g
bx = np.mean([c[0] for c in g.exterior.coords if c[1] < y0 + 1.5]) if not hasattr(g, "geoms") else low.centroid.x
cable = trimesh.creation.cylinder(radius=1.6, segment=[[bx, y0 + 6, 0.9], [bx, y0 - 45, 0.9]], sections=24)
plug = trimesh.creation.box([12, 20, 4.5]).apply_translation([bx, y0 - 55, 0.9])
print("外形", np.round([x1 - x0, y1 - y0], 1), "厚", H, "灯珠", len(keep), "笔画内部最窄", round(2 * (-d2[sk]).min() - 2 * WALL, 1), "mm")
for nm, m in (("m2_shell", shell), ("m2_solid", solid), ("m2_cover", cover), ("m2_leds", leds), ("m2_wire", wire), ("m2_cable", trimesh.util.concatenate([cable, plug]))):
    m.export(os.path.join(OUT, nm + ".stl"))
sc = trimesh.Scene(); sc.add_geometry(solid, node_name="letter"); sc.add_geometry(trimesh.util.concatenate([cable, plug]), node_name="base_cable")
sc.export(os.path.join(OUT, "fu_mini2.glb"))
# 剖开（切掉上半个字的前面，看里面的灯）
cut = trimesh.intersections.slice_mesh_plane(shell, [0, 0, -1], [0, 0, H - 4.0], cap=True)
cut.export(os.path.join(OUT, "m2_cut.stl"))
Lt = [{"c": 16777215, "i": 14000, "p": [-90, -140, 170]}, {"c": 16777215, "i": 8000, "p": [140, -40, 60]}]
json.dump({"parts": [{"f": "m2_cut.stl", "c": 0xD01820, "rough": 0.45}, {"f": "m2_leds.stl", "c": 0xFFE080, "rough": 0.2},
                     {"f": "m2_wire.stl", "c": 0xB87333, "rough": 0.3}, {"f": "m2_cable.stl", "c": 0x202020, "rough": 0.5}],
           "cam": [20, -140, 170], "at": [0, -8, 0], "fov": 38, "lights": Lt}, open(os.path.join(OUT, "lb_spec_m2_cut.json"), "w"))
# 背面：翻过来看背盖
F = np.diag([1, -1, -1, 1.0]); F[2, 3] = H
for nm in ("m2_shell", "m2_cover", "m2_cable"):
    m = trimesh.load(os.path.join(OUT, nm + ".stl")); m.apply_transform(F); m.export(os.path.join(OUT, nm + "_back.stl"))
json.dump({"parts": [{"f": "m2_shell_back.stl", "c": 0xD01820, "rough": 0.45}, {"f": "m2_cover_back.stl", "c": 0xF2F0EA, "rough": 0.6},
                     {"f": "m2_cable_back.stl", "c": 0x202020, "rough": 0.5}],
           "cam": [-30, -120, 150], "at": [0, 5, 0], "fov": 40, "lights": Lt}, open(os.path.join(OUT, "lb_spec_m2_back.json"), "w"))
