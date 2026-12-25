"""小老鼠盆 v2：盆身本身是老鼠的形状（后圆前尖的水滴身体），耳朵和尾巴都贴在盆身上，打印结实不易断。"""
import numpy as np, trimesh, json, os
from skimage.measure import marching_cubes
from shapely.geometry import Polygon
T = trimesh.transformations; OUT = os.environ["OUT"]
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
R = lambda a, ax: T.rotation_matrix(a, ax)
def smin(a, b, k): h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def ellsd(P, c, r):
    q = (P - c) / r; k0 = np.linalg.norm(q, axis=-1); k1 = np.linalg.norm(q / r, axis=-1); return k0 * (k0 - 1) / (k1 + 1e-9)
def capsule(P, a, b, r):
    pa = P - a; ba = b - a; h = np.clip((pa @ ba) / (ba @ ba), 0, 1); return np.linalg.norm(pa - h[..., None] * ba, axis=-1) - r
H = 32.0; S = 0.45; kz = H / 46.0
xs = np.arange(-38, 38, S); ys = np.arange(-46, 40, S); zs = np.arange(-2, 62, S)
X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij"); P = np.stack([X, Y, Z], -1)
# 身体：俯视是水滴形（后面圆、前面收成鼻尖），侧面微微鼓起，盆口还是够大
def plan(x, y):
    a = np.sqrt(x ** 2 + (y - 6) ** 2) - 27.0; b = np.sqrt(x ** 2 + (y + 25) ** 2) - 9.0
    return smin(a, b, 14.0)
def bodysd(X, Y, Z):
    sc = 1.0 - 0.12 * ((Z - 15) / 17.0) ** 2
    return plan(X / sc, Y / sc) * sc
body = bodysd(X, Y, Z); snout = body
outer = smin(body, 4.0 - Z, 4.0) * 0 + np.maximum(body, -Z)
outer = np.maximum(outer, -Z)                       # 平底
outer = np.maximum(outer, Z - H)                    # 平口

# 尾巴：一条贴着盆身绕到侧面的凸起（一半埋在盆壁里）
tt = np.linspace(0, 1, 14)
ang = np.radians(90 + 130 * tt); zz = 3.0 + 6.0 * np.sin(np.pi * tt * 0.9)
def surf_r(a, z):
    for rr in np.arange(40, 10, -0.2):
        p = np.array([[rr * np.cos(a), rr * np.sin(a), z]])
        if bodysd(p[:, 0], p[:, 1], p[:, 2])[0] < 0: return rr
pts = np.array([[surf_r(a, z) * np.cos(a), surf_r(a, z) * np.sin(a), z] for a, z in zip(ang, zz)])
tail = 1e9
for i in range(len(pts) - 1):
    r = 2.0 - 1.1 * (i / (len(pts) - 1)); tail = np.minimum(tail, capsule(P, pts[i], pts[i + 1], r))
outer = smin(outer, tail, 1.0)
# 耳朵：厚 3.6 mm 的圆片，整片贴在盆身外壁上（像小白兔盆的耳朵），只露出上面一点点，不容易断
EARS = []
ear = 1e9
for s_ in (-1, 1):
    a = np.radians(-90 + s_ * 58); n = np.array([np.cos(a), np.sin(a), 0.0])
    c = n * (surf_r(a, H - 3) + 0.4) + [0, 0, H - 2.0]; EARS.append((c, n))
    d = P - c; dn = d @ n; rad = np.linalg.norm(d - dn[..., None] * n, axis=-1)
    e = np.maximum(rad - 9.5, np.abs(dn) - 1.8); ear = np.minimum(ear, e)
outer = smin(outer, ear, 2.0)

# 掏空：壁厚 2.4，底厚 2.4
inner = body + 2.4
inner = np.maximum(inner, 2.4 - Z)
sdf = np.maximum(outer, -inner)
# 眼睛：小圆凹坑；胡须：浅刻线（都是往里凹，不会断）
for s in (-1, 1):
    sdf = np.maximum(sdf, -ellsd(P, np.array([s * 9.5, -24.0, 29 * kz]), np.array([1.9, 1.9, 2.3])))
    for dz in (-2.0, 1.0):
        sdf = np.maximum(sdf, -capsule(P, np.array([s * 4.5, -33.0, 21 * kz + dz * 0.3]), np.array([s * 13.0, -26.0, 21 * kz + dz * 1.4]), 0.45))
# 鼻子：鼻尖一个小圆球，大部分埋在里面
nose = ellsd(P, np.array([0, -33.6, 22.0 * kz]), np.array([3.2, 2.6, 2.8]))
sdf = np.minimum(sdf, np.maximum(nose, -inner))
sdf = np.pad(sdf, 1, constant_values=1.0)
v, f, _, _ = marching_cubes(sdf, 0.0, spacing=(S, S, S))
v += np.array([xs[0], ys[0], zs[0]]) - S
pot = trimesh.Trimesh(v, f[:, ::-1]); pot.merge_vertices()
print("pot watertight", pot.is_watertight, pot.extents.round(1))
# 渲染用：土、植物、芝士浮标、耳朵粉色内侧、鼻子粉色
def icos(s, p): m = trimesh.creation.icosphere(subdivisions=3, radius=1); m.apply_scale(s); m.apply_translation(p); return m
soil = D(trimesh.creation.cylinder(radius=29, height=2, sections=96).apply_translation([0, 0, H - 6]), trimesh.creation.cylinder(radius=1, height=1).apply_translation([0, 0, -50]))
soil = trimesh.boolean.intersection([soil, trimesh.Trimesh(*marching_cubes(np.pad(inner, 1, constant_values=1.0), 0.0, spacing=(S, S, S))[:2]).apply_translation(np.array([xs[0], ys[0], zs[0]]) - S)], engine="manifold") if False else None
iv, ifc, _, _ = marching_cubes(np.pad(np.maximum(body + 2.5, np.maximum(Z - (H - 5), 3 - Z)), 1, constant_values=1.0), 0.0, spacing=(S, S, S))
soil = trimesh.Trimesh(iv + np.array([xs[0], ys[0], zs[0]]) - S, ifc[:, ::-1])
pinks = []
for c, n in EARS:
    d = trimesh.creation.cylinder(radius=6.3, height=0.4, sections=64)
    d.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], n)); d.apply_translation(c + n * 1.85 + [0, 0, 0.8]); pinks.append(d)
nosep = icos([3.25, 2.65, 2.85], [0, -33.6, 22.0 * kz])
eyep = [icos([1.5, 1.2, 1.9], [sx * 9.5, -23.6, 29 * kz]) for sx in (-1, 1)]
rng = np.random.default_rng(5); plant = []
for k in range(16):
    a = rng.uniform(0, 2 * np.pi); tilt = rng.uniform(0.25, 0.95); Lg = rng.uniform(9, 13)
    lf = icos([2.8, 1.2, Lg / 2], [0, 0, Lg / 2]); lf.apply_transform(R(tilt, [1, 0, 0])); lf.apply_transform(R(a, [0, 0, 1])); lf.apply_translation([-5 + rng.uniform(-3, 3), 12 + rng.uniform(-3, 3), H - 5]); plant.append(lf)
def cheese(z):
    tri = Polygon([(-6, -4.5), (6, -4.5), (0, 6.5)]).buffer(-0.8).buffer(0.8)
    ch = trimesh.creation.extrude_polygon(tri, 9); ch.apply_transform(R(np.pi / 2, [1, 0, 0])); ch.apply_translation([0, 4.5, 0])
    for (x, zz_, r) in ((-2.2, 2.0, 1.4), (2.6, 4.0, 1.0), (0.5, 0.0, 0.9)): ch = D(ch, icos([r, r, r], [x, -4.5, zz_]))
    ch.apply_transform(R(np.radians(-25), [0, 0, 1])); ch.apply_translation([9, -8, z]); return ch
L = [{"c": 16777215, "i": 14000, "p": [-90, -140, 170]}, {"c": 16777215, "i": 8000, "p": [140, -40, 60]}]
def save(tag, cam, at, z=H - 3):
    parts = [(pot, 0xC4C4CA, 0.6), (pinks, 0xF4A6B8, 0.6), (nosep, 0xF48FB1, 0.4), (eyep, 0x222222, 0.3), (soil, 0x4A3020, 0.9), (plant, 0x7DB24A, 0.6), (cheese(z), 0xF7C948, 0.5)]
    lst = []
    for i, (m, c, r) in enumerate(parts):
        m = trimesh.util.concatenate(m) if isinstance(m, list) else m
        fn = f"mp2_{tag}_{i}.stl"; m.export(os.path.join(OUT, fn)); lst.append({"f": fn, "c": c, "rough": r})
    json.dump({"parts": lst, "cam": cam, "at": at, "fov": 36, "lights": L}, open(os.path.join(OUT, f"lb_spec_mp2_{tag}.json"), "w"))
save("front", [55, -135, 70], [0, -3, 17]); save("side", [-150, -20, 45], [0, -3, 17]); save("top", [0, -25, 165], [0, -3, 14])
