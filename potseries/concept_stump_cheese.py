"""两个新造型：树桩盆（老鼠从树洞探头）、芝士盆（老鼠从芝士洞探头）。洞都在土面以上，水不会漏出来。"""
import numpy as np, trimesh, json, os
from shapely.geometry import Polygon, Point
T = trimesh.transformations; OUT = os.environ["OUT"]
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
R = lambda a, ax: T.rotation_matrix(a, ax)
def ell(s, p, rot=None, sub=3):
    m = trimesh.creation.icosphere(subdivisions=sub, radius=1); m.apply_scale(s)
    if rot is not None: m.apply_transform(rot)
    m.apply_translation(p); return m
rng = np.random.default_rng(11)
L = [{"c": 16777215, "i": 14000, "p": [-90, -140, 170]}, {"c": 16777215, "i": 8000, "p": [140, -40, 60]}]
def save(tag, parts, cam, at, fov=36):
    lst = []
    for i, (m, c, rough) in enumerate(parts):
        m = trimesh.util.concatenate(m) if isinstance(m, list) else m
        f = f"sc_{tag}_{i}.stl"; m.export(os.path.join(OUT, f)); lst.append({"f": f, "c": c, "rough": rough})
    json.dump({"parts": lst, "cam": cam, "at": at, "fov": fov, "lights": L}, open(os.path.join(OUT, f"lb_spec_sc_{tag}.json"), "w"))
def mouse(c, face, s=1.0):
    Rz = R(np.arctan2(face[1], face[0]) + np.pi / 2, [0, 0, 1])
    at = lambda p: (Rz[:3, :3] @ (np.array(p) * s)) + c
    head = ell(np.array([4.0, 3.8, 3.6]) * s, at([0, 0, 0])); snout = ell(np.array([1.9, 2.4, 1.8]) * s, at([0, -3.4, -0.7]))
    ears = [ell(np.array([2.3, 0.8, 2.3]) * s, at([sx * 3.1, 0.4, 3.3])) for sx in (-1, 1)]; inner = [ell(np.array([1.5, 0.4, 1.5]) * s, at([sx * 3.1, -0.3, 3.4])) for sx in (-1, 1)]
    eyes = [ell(np.array([0.65, 0.45, 0.8]) * s, at([sx * 1.7, -3.4, 0.9])) for sx in (-1, 1)]; nose = ell(np.array([0.75, 0.6, 0.65]) * s, at([0, -5.6, -0.4]))
    paws = [ell(np.array([1.2, 0.9, 0.7]) * s, at([sx * 2.3, -3.6, -3.0])) for sx in (-1, 1)]
    return [(U([head, snout] + ears + paws), 0xB9B9BF, 0.6), (inner, 0xF4A6B8, 0.6), (eyes, 0x222222, 0.3), (nose, 0xF48FB1, 0.4)]
def plant(c, z, n=14, sc=1.0):
    out = []
    for k in range(n):
        a = rng.uniform(0, 2 * np.pi); tilt = rng.uniform(0.25, 0.95); Lg = rng.uniform(9, 14) * sc
        lf = ell([2.8 * sc, 1.2 * sc, Lg / 2], [0, 0, Lg / 2]); lf.apply_transform(R(tilt, [1, 0, 0])); lf.apply_transform(R(a, [0, 0, 1])); lf.apply_translation([c[0] + rng.uniform(-3, 3), c[1] + rng.uniform(-3, 3), z]); out.append(lf)
    return out

# ================= 树桩盆 =================
H, RS = 58.0, 27.0
th = np.linspace(0, 2 * np.pi, 180, endpoint=False)
def ring(r, z, k):
    rr = r * (1 + 0.035 * np.sin(5 * th + 1.3) + 0.02 * np.sin(11 * th + k))
    return np.column_stack([rr * np.cos(th), rr * np.sin(th), np.full_like(th, z)])
# 侧面：树皮纵纹（半径随角度起伏）+ 底部树根外扩
zs = np.linspace(0, H, 30); V = []; F = []
for i, z in enumerate(zs):
    flare = 4.5 * np.exp(-z / 6.0)
    bark = 0.9 * np.sign(np.sin(26 * th + 0.4 * np.sin(z / 7))) * (np.abs(np.sin(26 * th + 0.4 * np.sin(z / 7))) ** 0.3)
    roots = flare * (0.6 + 0.4 * np.cos(4 * th + 0.5)) ** 2
    r = RS + bark * 0.6 + roots + 0.6 * np.sin(5 * th + 1.3)
    V.append(np.column_stack([r * np.cos(th), r * np.sin(th), np.full_like(th, z)]))
V = np.vstack(V); n = len(th)
for i in range(len(zs) - 1):
    for j in range(n):
        a, b, c, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j
        F += [[a, b, c], [a, c, d]]
side = trimesh.Trimesh(V, F); bot = trimesh.Trimesh(np.vstack([V[:n], [[0, 0, 0]]]), [[n, (j + 1) % n, j] for j in range(n)])
top = trimesh.Trimesh(np.vstack([V[-n:], [[0, 0, H]]]), [[j - 0, (j + 1) % n, n] for j in range(n)])
stump = trimesh.util.concatenate([side, bot, top]); stump.merge_vertices(); stump.fix_normals()
inner = trimesh.creation.cylinder(radius=RS - 4.2, height=H, sections=128); inner.apply_translation([0, 0, H / 2 + 3])
stump = D(stump, inner)
# 树洞（老鼠窗口）：在土面以上
ang = np.radians(-90 + 25); hz = 48.0
hole = ell([5.0, 12, 5.8], [0, 0, 0]); hole.apply_transform(R(ang + np.pi / 2, [0, 0, 1])); hole.apply_translation([RS * np.cos(ang), RS * np.sin(ang), hz])
lip = trimesh.creation.torus(major_radius=5.6, minor_radius=1.3, major_sections=48, minor_sections=12); lip.apply_scale([1, 1, 1]); lip.apply_transform(R(np.pi / 2, [1, 0, 0]))
lip.apply_scale([1, 1, 1.15]); lip.apply_transform(R(ang + np.pi / 2, [0, 0, 1])); lip.apply_translation([(RS + 0.6) * np.cos(ang), (RS + 0.6) * np.sin(ang), hz])
stump = U([D(stump, hole), lip])
rings = []
for k, rr in enumerate((RS - 3.4, RS - 2.2, RS - 1.0)):
    t = trimesh.creation.torus(major_radius=rr, minor_radius=0.22, major_sections=128, minor_sections=6); t.apply_translation([0, 0, H]); rings.append(t)
soil = trimesh.creation.cylinder(radius=RS - 4.3, height=2, sections=96); soil.apply_translation([0, 0, H - 9])
face = np.array([np.cos(ang), np.sin(ang), 0])
mz = mouse(np.array([(RS - 4.0) * np.cos(ang), (RS - 4.0) * np.sin(ang), hz - 0.5]), face, 1.05)
pl = plant([-4, 6], H - 8, 16)
mossy = [ell([2.2, 2.2, 1.0], [(RS + 0.5) * np.cos(a), (RS + 0.5) * np.sin(a), 6 + rng.uniform(0, 4)]) for a in rng.uniform(0, 2 * np.pi, 0)]
save("stump", [(stump, 0x9C6B43, 0.85), (rings, 0x7A4E2E, 0.8), (trimesh.creation.annulus(r_min=RS - 4.2, r_max=RS - 0.3, height=0.3, sections=128).apply_translation([0, 0, H + 0.1]), 0xE3C192, 0.7),
               (soil, 0x4A3020, 0.9), (pl, 0x7DB24A, 0.6)] + mz, [35, -140, 75], [0, 0, 30])
save("stump_close", [(stump, 0x9C6B43, 0.85), (soil, 0x4A3020, 0.9), (pl, 0x7DB24A, 0.6)] + mz, [30, -75, 55], [8, -18, 46], 34)

# ================= 芝士盆 =================
CH = 48.0
tri = Polygon([(-34, -22), (34, -22), (0, 34)]).buffer(-4).buffer(4)          # 圆角三角形（一块芝士）
cheese = trimesh.creation.extrude_polygon(tri, CH)
cav = trimesh.creation.extrude_polygon(tri.buffer(-3.2), CH); cav.apply_translation([0, 0, 3])
cheese = D(cheese, cav)
holes = []
for (x, z, r) in ((-18, 14, 5.5), (10, 30, 4.0), (22, 10, 3.2), (-4, 8, 2.6), (-24, 34, 3.0)):
    holes.append(ell([r, r, r], [x, -22.5, z]))
for (t, z, r) in ((0.3, 20, 4.5), (0.65, 34, 3.5), (0.5, 8, 3.0)):
    x, y = 34 - 34 * t, -22 + 56 * t
    holes.append(ell([r, r, r], [x + 1.5, y + 1.0, z]))
for (t, z, r) in ((0.35, 26, 4.0), (0.7, 12, 3.2)):
    x, y = -34 + 34 * t, -22 + 56 * t
    holes.append(ell([r, r, r], [x - 1.5, y + 1.0, z]))
cheese = D(cheese, U(holes))
# 老鼠洞：前面右上，土面以上
MX, MZ = 8.0, 38.0
mh = ell([5.6, 8, 5.6], [MX, -22, MZ]); cheese = D(cheese, mh)
soilc = trimesh.creation.extrude_polygon(tri.buffer(-3.3), 1.5); soilc.apply_translation([0, 0, CH - 13])
mzc = mouse(np.array([MX, -19.5, MZ - 0.8]), np.array([0, -1, 0]), 1.05)
plc = plant([0, 4], CH - 12, 14)
save("cheese", [(cheese, 0xF7C948, 0.55), (soilc, 0x4A3020, 0.9), (plc, 0x7DB24A, 0.6)] + mzc, [40, -140, 80], [0, 0, 24])
save("cheese_close", [(cheese, 0xF7C948, 0.55), (soilc, 0x4A3020, 0.9), (plc, 0x7DB24A, 0.6)] + mzc, [25, -70, 50], [6, -20, 34], 34)
print("ok")
