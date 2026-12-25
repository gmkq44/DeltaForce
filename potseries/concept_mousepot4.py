"""小老鼠盆 v4：蘑菇浮标 + 内部结构剖面。v2：盆身本身是老鼠的形状（后圆前尖的水滴身体），耳朵和尾巴都贴在盆身上，打印结实不易断。"""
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
H = 34.0; S = 0.45; kz = H / 46.0
xs = np.arange(-38, 38, S); ys = np.arange(-46, 40, S); zs = np.arange(-2, 62, S)
X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij"); P = np.stack([X, Y, Z], -1)
# 身体：俯视是水滴形（后面圆、前面收成鼻尖），侧面微微鼓起，盆口还是够大
def plan(x, y):
    a = np.sqrt(x ** 2 + (y - 6) ** 2) - 27.0; b = np.sqrt(x ** 2 + (y + 25) ** 2) - 9.0
    return smin(a, b, 14.0)
def bodysd(X, Y, Z):
    sc = 1.0 - 0.12 * ((Z - 16) / 18.0) ** 2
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
    a = np.radians(-90 + s_ * 44); n = np.array([np.cos(a), np.sin(a), 0.0])
    c = n * (surf_r(a, H - 3) + 0.4) + [0, 0, H - 0.5]; EARS.append((c, n))
    d = P - c; dn = d @ n; rad = np.linalg.norm(d - dn[..., None] * n, axis=-1)
    e = np.maximum(rad - 8.0, np.abs(dn) - 1.8); ear = np.minimum(ear, e)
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
print("pot", pot.is_watertight, pot.extents.round(1))

def icos(s, p): m = trimesh.creation.icosphere(subdivisions=3, radius=1); m.apply_scale(s); m.apply_translation(p); return m
def mc(field):
    v, f, _, _ = marching_cubes(np.pad(field, 1, constant_values=1.0), 0.0, spacing=(S, S, S))
    m = trimesh.Trimesh(v + np.array([xs[0], ys[0], zs[0]]) - S, f[:, ::-1]); m.merge_vertices(); return m
FLOOR = 2.4; WMAX = 12.0; IN_BOT = 14.0; SOIL = H - 4.0
TC = np.array([0.0, 20.0])                       # 浮标位置：盆后面
DR, DT = 9.5, 4.0                               # 浮盘：半径 11，厚 4（很扁很宽 -> 浮力大、吃水浅）
SR, GR = 1.8, 2.5                                # 蘑菇柄半径 / 导管内半径
# 内盆：跟老鼠身体同形，缩进 0.6 间隙，壁 1.6；中间一根细导管让蘑菇柄穿过
cav = body + 3.0
ip = np.maximum(np.maximum(cav, -(cav + 1.6)), np.maximum(IN_BOT - Z, Z - (H - 1.0)))
ip = np.minimum(ip, np.maximum(np.maximum(cav, np.abs(Z - IN_BOT - 0.8) - 0.8), 0))   # 内盆底
rr = np.sqrt((X - TC[0]) ** 2 + (Y - TC[1]) ** 2)
guide = np.maximum(np.maximum(rr - (GR + 1.0), -(rr - GR)), np.maximum(IN_BOT - Z, Z - SOIL))
ip = np.minimum(ip, guide); ip = np.maximum(ip, -np.maximum(rr - GR, np.abs(Z - 20) - 30))
for px, py in ((-12, -6), (12, -6), (0, -20)):     # 3 只脚，站在外盆底上，避开浮盘
    ip = np.minimum(ip, np.maximum(np.sqrt((X - px) ** 2 + (Y - py) ** 2) - 2.2, np.maximum(FLOOR - Z, Z - IN_BOT - 0.5)))
inpot = mc(ip)
wick = trimesh.creation.cylinder(radius=1.4, segment=[[-6, -10, FLOOR + 0.3], [-6, -10, SOIL - 3]], sections=10)
water = {k: mc(np.maximum(body + 2.45, np.maximum(FLOOR - Z, Z - w))) for k, w in ((1, WMAX), (0, FLOOR + 1.2))}
soil = mc(np.maximum(np.maximum(cav + 1.65, np.maximum(IN_BOT + 1.6 - Z, Z - SOIL)), -(rr - (GR + 1.05))))
def mushroom(lift):
    zb = FLOOR + lift
    disk = trimesh.creation.cylinder(radius=DR, height=DT, sections=64); disk.apply_translation([TC[0], TC[1], zb + DT / 2])
    stem_top = SOIL + 0.6 + lift
    stem = trimesh.creation.cylinder(radius=SR, segment=[[TC[0], TC[1], zb + DT - 0.5], [TC[0], TC[1], stem_top + 1.5]], sections=32)
    cap = icos([4.4, 4.4, 3.2], [TC[0], TC[1], stem_top + 0.5]); cap = trimesh.intersections.slice_mesh_plane(cap, [0, 0, 1], [0, 0, stem_top + 0.5], cap=True)
    dots = [icos([0.8, 0.8, 0.35], [TC[0] + 2.9 * np.cos(t), TC[1] + 2.9 * np.sin(t), stem_top + 0.5 + 2.15]) for t in np.linspace(0, 2 * np.pi, 5, endpoint=False)] + [icos([0.85, 0.85, 0.4], [TC[0], TC[1], stem_top + 3.55])]
    return [(trimesh.util.concatenate([disk, stem]), 0xF3EEE4, 0.5), (cap, 0xD8352E, 0.45), (dots, 0xFFFFFF, 0.5)]
pinks = []
for c, n in EARS:
    d = trimesh.creation.cylinder(radius=5.3, height=0.4, sections=64)
    d.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], n)); d.apply_translation(c + n * 1.85); pinks.append(d)
nosep = icos([3.25, 2.65, 2.85], [0, -33.6, 22.0 * kz]); eyep = [icos([1.5, 1.2, 1.9], [sx * 9.5, -23.6, 29 * kz]) for sx in (-1, 1)]
rng = np.random.default_rng(5); plant = []
for k in range(14):
    a = rng.uniform(0, 2 * np.pi); tilt = rng.uniform(0.25, 0.95); Lg = rng.uniform(8, 12)
    lf = icos([2.6, 1.1, Lg / 2], [0, 0, Lg / 2]); lf.apply_transform(R(tilt, [1, 0, 0])); lf.apply_transform(R(a, [0, 0, 1])); lf.apply_translation([-3 + rng.uniform(-3, 3), -6 + rng.uniform(-3, 3), SOIL]); plant.append(lf)
L = [{"c": 16777215, "i": 14000, "p": [-90, -140, 170]}, {"c": 16777215, "i": 8000, "p": [140, -40, 60]}]
LIFT = 6.0
def save(tag, lift, cam, at, cut=False, extra=True):
    parts = [(pot, 0xC4C4CA, 0.6), (pinks, 0xF4A6B8, 0.6), (nosep, 0xF48FB1, 0.4), (eyep, 0x222222, 0.3), (soil, 0x4A3020, 0.9), (plant, 0x7DB24A, 0.6)] + mushroom(lift)
    if cut: parts += [(inpot, 0x8FD0EA, 0.5), (water[1 if lift > 0 else 0], 0x4FA3E0, 0.3, 0.55), (wick, 0xE9DCC2, 0.8)]
    lst = []
    for i, pr in enumerate(parts):
        m, c, r = pr[:3]
        m = trimesh.util.concatenate(m) if isinstance(m, list) else m
        if cut: m = trimesh.intersections.slice_mesh_plane(m, [1, 0, 0], [0.01, 0, 0], cap=True)
        if len(m.faces) == 0: continue
        fn = f"mp4_{tag}_{i}.stl"; m.export(os.path.join(OUT, fn)); lst.append({"f": fn, "c": c, "rough": r, **({"o": pr[3]} if len(pr) > 3 else {})})
    json.dump({"parts": lst, "cam": cam, "at": at, "fov": 36, "lights": L}, open(os.path.join(OUT, f"lb_spec_mp4_{tag}.json"), "w"))
save("full", LIFT, [55, -135, 75], [0, 0, 18]); save("empty", 0.0, [55, -135, 75], [0, 0, 18])
save("cutfull", LIFT, [-115, 4, 24], [0, 0, 18], True); save("cutempty", 0.0, [-115, 4, 24], [0, 0, 18], True)
# 浮力估算
vol_disk = np.pi * DR ** 2 * DT; shell = np.pi * DR ** 2 * 0.8 * 2 + 2 * np.pi * DR * DT * 0.8
mass = (shell + np.pi * SR ** 2 * (SOIL - FLOOR - DT) * 0.6 + 2 / 3 * np.pi * 4.4 ** 2 * 3.2 * 0.4) * 1.24e-3
sink = mass / (np.pi * DR ** 2 * 1e-3)
print(f"float mass {mass:.2f} g, sinks {sink:.1f} mm, rises at full water {WMAX - FLOOR - sink:.1f} mm (disk top {FLOOR + WMAX - FLOOR - sink + DT:.1f} < inner floor {IN_BOT})")
