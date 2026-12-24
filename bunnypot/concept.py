"""小白兔狸藻浸水盆 —— 外观概念图（不是打印文件）"""
import numpy as np, trimesh, os
T = trimesh.transformations
OUT = os.environ.get("OUT", ".")
IN = os.environ.get("CARROT") == "in"     # 胡萝卜放在盆里面（前左边）
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
def rev(pts, n=128): return trimesh.creation.revolve(np.array(pts), sections=n)
def ell(r, s, p, rot=None):
    m = trimesh.creation.icosphere(subdivisions=3, radius=1); m.apply_scale(s)
    if rot is not None: m.apply_transform(rot)
    m.apply_translation(p); return m
R, H = 30.0, 44.0
# 外盆：圆滚滚的杯子
prof = [[0, 0], [R - 6, 0]] + [[R - 6 + 6 * np.sin(a), 6 - 6 * np.cos(a)] for a in np.linspace(0, np.pi / 2, 8)] + \
       [[R + 1.5, H * 0.55], [R, H - 1.5], [R - 1.5, H], [R - 3.0, H - 1.5], [R - 3.2, 3], [0, 3]]
outer = rev(prof)
# 胡萝卜水位管（贴在前面）
tx = R + 1
TH = 26.0
tube = trimesh.creation.cylinder(radius=5.5, height=TH, sections=64); tube.apply_translation([0, -tx, TH / 2])
tube_in = trimesh.creation.cylinder(radius=4.0, height=TH, sections=64); tube_in.apply_translation([0, -tx, TH / 2 + 3])
if IN:
    ang = np.radians(-125); cx, cy = 21.0 * np.cos(ang), 21.0 * np.sin(ang)
    tube = trimesh.creation.annulus(r_min=4.0, r_max=5.2, height=H - 4, sections=64); tube.apply_translation([cx, cy, 3 + (H - 4) / 2])
    outer = U([outer, tube])
else:
    cx, cy = 0, -tx
    outer = D(U([outer, tube]), tube_in)
# 连通小孔示意 + 兔耳 + 尾巴
ears, pinks = [], []
for sx in (-1, 1):
    rot = T.concatenate_matrices(T.rotation_matrix(sx * 0.28, [0, 1, 0]), T.rotation_matrix(-0.15, [1, 0, 0]))
    ears.append(ell(1, [5.0, 3.6, 8.0], [sx * 8.5, R - 2.2, H + 1.0], rot))          # 短短胖胖、圆头，一半埋在盆边里
    pinks.append(ell(1, [3.0, 1.0, 5.0], [sx * 8.7, R - 5.4, H + 2.2], rot))
tail = ell(1, [5, 4, 5], [0, R + 1, H * 0.5])
water = rev([[0, 3], [R - 3.5, 3], [R - 3.5, 15], [0, 15]]); 
wt = trimesh.creation.cylinder(radius=5.2, height=12, sections=48); wt.apply_translation([cx, cy, 9])
# 内盆 + 泥 + 苔
inner = rev([[0, 5], [R - 7, 5], [R - 5, 7], [R - 5, H - 3], [R - 7, H - 3], [R - 7, 8], [0, 8]])
soil = rev([[0, 8], [R - 7.2, 8], [R - 7.2, H - 7], [0, H - 6]])
if IN:
    cut = trimesh.creation.cylinder(radius=6.6, height=200, sections=64); cut.apply_translation([cx, cy, 0])
    inner = D(inner, cut); soil = D(soil, cut)
rng = np.random.default_rng(3); moss = []
for _ in range(35):
    a, rr = rng.uniform(0, 2 * np.pi), np.sqrt(rng.uniform(0, 1)) * (R - 10)
    if IN and np.hypot(rr * np.cos(a) - cx, rr * np.sin(a) - cy) < 8.5: continue
    moss.append(ell(1, [2.6, 2.6, 1.4], [rr * np.cos(a), rr * np.sin(a), H - 6.2]))
leaves = []
for _ in range(45):
    a, rr = rng.uniform(0, 2 * np.pi), np.sqrt(rng.uniform(0, 1)) * (R - 11)
    if IN and np.hypot(rr * np.cos(a) - cx, rr * np.sin(a) - cy) < 8: continue
    leaves.append(ell(1, [1.6, 0.9, 0.4], [rr * np.cos(a), rr * np.sin(a), H - 5.0], T.rotation_matrix(rng.uniform(0, 3), [0, 0, 1])))
# 小白兔花：细茎 + 两只耳朵 + 身体
stems, flowers = [], []
for _ in range(9):
    a, rr = rng.uniform(0, 2 * np.pi), np.sqrt(rng.uniform(0.05, 1)) * (R - 14)
    x, y = rr * np.cos(a), rr * np.sin(a); h = rng.uniform(12, 20); z0 = H - 5
    if IN and np.hypot(x - cx, y - cy) < 9: continue
    s = trimesh.creation.cylinder(radius=0.45, height=h, sections=8); s.apply_translation([x, y, z0 + h / 2]); stems.append(s)
    face = rng.uniform(0, 2 * np.pi); rz = T.rotation_matrix(face, [0, 0, 1])
    def at(p): return (rz[:3, :3] @ np.array(p)) + [x, y, z0 + h]
    flowers.append(ell(1, [2.2, 1.4, 2.6], at([0, 0, 0.5])))
    for sx in (-1, 1):
        flowers.append(ell(1, [0.9, 0.6, 2.6], at([sx * 1.1, 0, 3.6]), T.concatenate_matrices(T.rotation_matrix(face, [0, 0, 1]), T.rotation_matrix(sx * 0.25, [0, 1, 0]))))
# 胡萝卜浮标（浮起来露出头 = 水够）
carrot = rev([[0, 0], [0.8, 0.5], [2.6, 8], [3.3, 13], [3.1, 15], [2.2, 15.8], [0, 16]], 48); carrot.apply_translation([cx, cy, H - 7 if IN else 14])
cl = []
for k in range(3):
    r_ = T.concatenate_matrices(T.rotation_matrix(k * 2.1, [0, 0, 1]), T.rotation_matrix(0.35, [1, 0, 0]))
    cl.append(ell(1, [1.1, 0.8, 4.2], [0, 0, 0], r_)); cl[-1].apply_translation([cx, cy, (H - 7 if IN else 14) + 16 + 3.4])
SUF = '_in' if IN else ''
for nm, m in dict(bp_outer=outer, bp_ears=U(ears + [tail]), bp_pink=U(pinks), bp_water=U([water, wt]), bp_inner=inner, bp_soil=soil,
                  bp_moss=trimesh.util.concatenate(moss + leaves), bp_stem=trimesh.util.concatenate(stems), bp_flower=trimesh.util.concatenate(flowers),
                  bp_carrot=carrot, bp_carrotleaf=trimesh.util.concatenate(cl)).items():
    m.export(os.path.join(OUT, nm + SUF + ".stl"))
    if nm in ("bp_outer", "bp_inner", "bp_soil", "bp_water"):
        trimesh.intersections.slice_mesh_plane(m, [1, 0, 0], [0, 0, 0], cap=True).export(os.path.join(OUT, nm + SUF + "_half.stl"))
