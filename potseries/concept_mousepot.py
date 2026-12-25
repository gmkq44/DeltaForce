"""小老鼠盆：跟小白兔盆同一个思路。盆本身是一只圆圆的小老鼠（圆耳朵、细尾巴），浮标是一块小芝士，水够时芝士从土里冒出来。"""
import numpy as np, trimesh, json, os
from shapely.geometry import Polygon
T = trimesh.transformations; OUT = os.environ["OUT"]
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
R = lambda a, ax: T.rotation_matrix(a, ax)
def ell(s, p, sub=3):
    m = trimesh.creation.icosphere(subdivisions=sub, radius=1); m.apply_scale(s); m.apply_translation(p); return m
def rev(pts, n=160): return trimesh.creation.revolve(np.array(pts, float), sections=n)
rng = np.random.default_rng(5)
RP, H = 30.0, 44.0
pot = rev([[0, 0], [RP - 4, 0], [RP - 0.5, 3], [RP, 8], [RP, H - 3], [RP - 0.8, H], [RP - 2.4, H], [RP - 2.4, 2.4], [0, 2.4]])
ears = []; pinks = []
for s in (-1, 1):
    a = np.radians(90 + s * 38); c = np.array([(RP - 1.2) * np.cos(a), (RP - 1.2) * np.sin(a), H + 6.5])
    e = trimesh.creation.cylinder(radius=9.5, height=3.0, sections=64); e.apply_transform(R(np.pi / 2, [1, 0, 0])); e.apply_transform(R(a - np.pi / 2, [0, 0, 1])); e.apply_translation(c)
    e = D(e, trimesh.creation.box([200, 200, 200]).apply_translation([0, 0, H - 4 - 100]))
    p = trimesh.creation.cylinder(radius=6.3, height=0.6, sections=64); p.apply_transform(R(np.pi / 2, [1, 0, 0])); p.apply_transform(R(a - np.pi / 2, [0, 0, 1]))
    p.apply_translation(c + np.array([-np.cos(a), -np.sin(a), 0]) * 1.55 + [0, 0, 0.8]); ears.append(e); pinks.append(p)
pts = np.array([[0, RP - 0.5, 6], [0, RP + 6, 4], [5, RP + 11, 7], [11, RP + 10, 13]])
tail = U([trimesh.creation.cylinder(radius=1.6, segment=[pts[i], pts[i + 1]], sections=16) for i in range(3)] + [ell([1.6] * 3, p) for p in pts[1:]])
eyes = [ell([1.6, 0.8, 2.0], [s * 8, -RP + 0.3, 30]) for s in (-1, 1)]
nose = ell([2.6, 2.0, 2.0], [0, -RP - 0.6, 25]); whisk = []
for s in (-1, 1):
    for dz in (-1.5, 1.5):
        w = trimesh.creation.cylinder(radius=0.35, segment=[[s * 4, -RP - 0.1, 25 + dz * 0.4], [s * 11, -RP + 2.2, 25 + dz * 1.6]], sections=8); whisk.append(w)
pot = U([pot] + ears + [tail])
soil = rev([[0, 3], [RP - 2.5, 3], [RP - 2.5, H - 5], [0, H - 5]])
# 芝士浮标：在右前方的土里冒出来
fx, fy = 12.0, -12.0
def cheese(z):
    tri = Polygon([(-6, -4.5), (6, -4.5), (0, 6.5)]).buffer(-0.8).buffer(0.8)
    ch = trimesh.creation.extrude_polygon(tri, 9); ch.apply_transform(R(np.pi / 2, [1, 0, 0])); ch.apply_translation([0, 4.5, 0])
    for (x, zz, r) in ((-2.2, 2.0, 1.4), (2.6, 4.0, 1.0), (0.5, 0.0, 0.9)):
        ch = D(ch, ell([r, r, r], [x, -4.5, zz]))
    ch.apply_transform(R(np.radians(-30), [0, 0, 1])); ch.apply_translation([fx, fy, z]); return ch
plant = []
for k in range(16):
    a = rng.uniform(0, 2 * np.pi); tilt = rng.uniform(0.25, 0.95); Lg = rng.uniform(10, 15)
    lf = ell([2.8, 1.2, Lg / 2], [0, 0, Lg / 2]); lf.apply_transform(R(tilt, [1, 0, 0])); lf.apply_transform(R(a, [0, 0, 1])); lf.apply_translation([-6 + rng.uniform(-3, 3), 4 + rng.uniform(-3, 3), H - 5]); plant.append(lf)
L = [{"c": 16777215, "i": 14000, "p": [-90, -140, 170]}, {"c": 16777215, "i": 8000, "p": [140, -40, 60]}]
def save(tag, z, cam, at):
    parts = [(pot, 0xB9B9C0, 0.6), (pinks, 0xF4A6B8, 0.6), (eyes, 0x222222, 0.3), (nose, 0xF48FB1, 0.4), (whisk, 0x555555, 0.5), (soil, 0x4A3020, 0.9), (plant, 0x7DB24A, 0.6), (cheese(z), 0xF7C948, 0.5)]
    lst = []
    for i, (m, c, r) in enumerate(parts):
        m = trimesh.util.concatenate(m) if isinstance(m, list) else m
        f = f"mp_{tag}_{i}.stl"; m.export(os.path.join(OUT, f)); lst.append({"f": f, "c": c, "rough": r})
    json.dump({"parts": lst, "cam": cam, "at": at, "fov": 36, "lights": L}, open(os.path.join(OUT, f"lb_spec_mp_{tag}.json"), "w"))
save("full", H - 2, [30, -140, 80], [0, 0, 26]); save("empty", H - 12, [30, -140, 80], [0, 0, 26]); save("back", H - 2, [110, 100, 70], [0, 0, 26])
print("ok")
