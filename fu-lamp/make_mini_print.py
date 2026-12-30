"""福字小灯 · 测试版打印文件 v1（对应效果图 mini v2）
零件 1：字壳（红色 PLA，背面朝下打印）——空心，里面放 USB 铜线灯。
零件 2：背盖（平放打印）——跟字外形一样大，背面有一圈插进字壳里的边；有 USB 线孔和挂钉孔。
字壳里面的天花板做成 45° 斜顶（中间薄 1.2 mm 透光，边上厚），打印时不用支撑。"""
import os, sys, numpy as np, trimesh, shapely
from shapely.geometry import Point, box
from skimage.measure import marching_cubes
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fu_an import glyph
HERE = os.path.dirname(os.path.abspath(__file__)); VER = os.environ.get("VER", "1")
g = glyph(os.path.join(HERE, "fonts/MaShanZheng-Regular.ttf"), size=86.0)
g = g.buffer(1.9, quad_segs=8).buffer(1.4, quad_segs=8).buffer(-2.8, quad_segs=8).buffer(1.4, quad_segs=8)
H, RT, WALL, TOP, ZC = 12.0, 4.0, 2.0, 1.2, 7.2
COV_T, RIM_H, RIM_W, FIT = 1.6, 1.5, 2.0, 0.5
RES = 0.25
x0, y0, x1, y1 = g.bounds
xs = np.arange(x0 - 2, x1 + 2, RES); ys = np.arange(y0 - 2, y1 + 2, RES); zs = np.arange(-0.6, H + 1.0, RES)
Xg, Yg = np.meshgrid(xs, ys, indexing="ij"); shapely.prepare(g)
dist = shapely.distance(shapely.points(Xg.ravel(), Yg.ravel()), g.boundary).reshape(Xg.shape)
inside = shapely.contains_xy(g, Xg.ravel(), Yg.ravel()).reshape(Xg.shape)
e = np.where(inside, dist, -dist)                       # 离字边多远（里面为正）
def outer_h(e):
    t = np.clip(RT - e, 0, RT); return np.where(e < 0, -1.0, H - RT + np.sqrt(np.maximum(RT ** 2 - t ** 2, 0)))
zo = outer_h(e)
zc = np.minimum(zo - TOP, ZC + (e - WALL))              # 斜顶 + 不薄于 1.2
Z = zs[None, None, :]
Fo = np.maximum(-e[..., None], np.maximum(Z - zo[..., None], -Z))
Fi = np.maximum(WALL - e[..., None], Z - zc[..., None])
F = np.maximum(Fo, -Fi)
F = np.pad(F, 1, constant_values=1.0)
v, f, _, _ = marching_cubes(F, 0.0, spacing=(RES,) * 3)
shell = trimesh.Trimesh(v + np.array([xs[0], ys[0], zs[0]]) - RES, f); shell.merge_vertices(); shell.update_faces(shell.nondegenerate_faces()); shell.fill_holes()
if shell.volume < 0: shell.invert()
shell = trimesh.intersections.slice_mesh_plane(shell, [0, 0, 1], [0, 0, 0], cap=True)
# ---------- 背盖 ----------
inner = g.buffer(-WALL - FIT, quad_segs=8)                       # 插进字壳那一圈的外边
rim2 = inner.difference(inner.buffer(-RIM_W, quad_segs=8))
# USB 线孔：最下面那一笔里面最宽的地方；挂钉孔：上面三分之一里面最宽的地方
from scipy import ndimage
def best(mask):
    ee = np.where(mask, e, -1); i = np.unravel_index(np.argmax(ee), ee.shape); return Xg[i], Yg[i], ee[i]
cx, cy, ce = best(Yg < y0 + 18); kx, ky, ke = best(Yg > y1 - 32)
usb = Point(cx, cy).buffer(2.4, quad_segs=16)                                  # Ø4.8，线 Ø3 左右
key = Point(kx, ky - 2.5).buffer(4.2, quad_segs=16).union(box(kx - 1.8, ky - 2.5, kx + 1.8, ky + 3.5)).union(Point(kx, ky + 3.5).buffer(1.8, quad_segs=16))
plate2 = g.difference(usb).difference(key).simplify(0.04)
rim2 = rim2.difference(usb.buffer(1.0)).difference(key.buffer(1.0)).simplify(0.04)
def ext(geom, h):
    return trimesh.util.concatenate([trimesh.creation.extrude_polygon(p, h) for p in getattr(geom, "geoms", [geom]) if p.area > 0.5])
plate = ext(plate2, COV_T)
rim = ext(rim2, RIM_H); rim.apply_translation([0, 0, COV_T])
cover = trimesh.boolean.union([plate, rim], engine="manifold")
cover = simp(cover, 0.02) if False else cover
import manifold3d as mf
def simp(m, tol):
    M = mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32))).simplify(tol).to_mesh()
    s = trimesh.Trimesh(np.asarray(M.vert_properties)[:, :3], np.asarray(M.tri_verts)); return s if s.is_volume else m
def decimate(m, n):
    for fc in (n, n - 300, n + 300, n - 600, n + 600):
        s = m.simplify_quadric_decimation(face_count=fc); s.merge_vertices(); s.update_faces(s.nondegenerate_faces()); s.fill_holes()
        M = mf.Manifold(mf.Mesh(np.asarray(s.vertices, np.float32), np.asarray(s.faces, np.uint32)))
        if M.status().name != "NoError": continue
        mm = M.to_mesh(); t = trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts))
        if t.is_volume and len(t.faces) < n + 1000:
            p, _ = trimesh.sample.sample_surface(m, 20000); dv = np.abs(trimesh.proximity.signed_distance(t, p))
            print("字壳减面", len(m.faces), "→", len(t.faces), "最大偏差", round(dv.max(), 3), "mm"); return t
    raise SystemExit("减面失败")
shell = decimate(simp(shell, 0.1), 8800)
for nm, m in (("shell", shell), ("cover", cover)):
    p = os.path.join(HERE, f"fu_mini_{nm}_v{VER}.stl"); m.export(p)
    print(nm, "watertight", m.is_watertight, "尺寸", m.extents.round(1), os.path.getsize(p) // 1024, "KB")
print("USB 孔在笔画里离边", round(ce, 1), "mm；挂钉孔离边", round(ke, 1), "mm")
import pickle; pickle.dump(dict(e=e, zc=zc, zo=zo, Xg=Xg, Yg=Yg, usb=(cx, cy), key=(kx, ky)), open("/tmp/claude-0/s/864081222298/scratchpad/mini_print.pkl", "wb"))
