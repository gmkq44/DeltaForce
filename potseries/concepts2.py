"""口渴小鸟盆 + 自吸水小老鼠盆 · 概念图"""
import numpy as np, trimesh, json, os
T = trimesh.transformations; OUT = os.environ["OUT"]
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
R = lambda a, ax: T.rotation_matrix(a, ax)
def ell(s, p, rot=None, sub=3):
    m = trimesh.creation.icosphere(subdivisions=sub, radius=1); m.apply_scale(s)
    if rot is not None: m.apply_transform(rot)
    m.apply_translation(p); return m
def rev(pts, n=96): return trimesh.creation.revolve(np.array(pts, float), sections=n)
def box(e, p): m = trimesh.creation.box(e); m.apply_translation(p); return m
rng = np.random.default_rng(2)
L = [{"c": 16777215, "i": 14000, "p": [-90, -140, 170]}, {"c": 16777215, "i": 8000, "p": [140, -40, 60]}]
def save(name, parts, cam, at, fov=34):
    lst = []
    for i, (m, c, rough, *o) in enumerate(parts):
        f = f"c2_{name}_{i}.stl"; (trimesh.util.concatenate(m) if isinstance(m, list) else m).export(os.path.join(OUT, f))
        d = {"f": f, "c": c, "rough": rough}
        if o: d["o"] = o[0]
        lst.append(d)
    json.dump({"parts": lst, "cam": cam, "at": at, "fov": fov, "lights": L}, open(os.path.join(OUT, f"lb_spec_c2_{name}.json"), "w"))
def plant(z, r):
    out = []
    for k in range(14):
        a = rng.uniform(0, 2 * np.pi); tilt = rng.uniform(0.3, 1.0); Lg = rng.uniform(7, 12)
        lf = ell([2.6, 1.1, Lg / 2], [0, 0, Lg / 2]); lf.apply_transform(R(tilt, [1, 0, 0])); lf.apply_transform(R(a, [0, 0, 1]))
        lf.apply_translation([rng.uniform(-r, r) * 0.4, rng.uniform(-r, r) * 0.4, z]); out.append(lf)
    return out
W, BL, OR = 0xF4F2EC, 0x8FD0EA, 0xF0A030

# ---------------- 口渴小鸟（两个状态） ----------------
def bird_scene(tilt, tag):
    base = box([78, 30, 4], [0, 0, 2]); base = trimesh.creation.box([78, 30, 4]); base.apply_translation([0, 0, 2])
    piv = trimesh.creation.extrude_polygon(__import__("shapely").geometry.Polygon([(-6, 0), (6, 0), (0, 12)]), 20); piv.apply_transform(R(np.pi / 2, [1, 0, 0])); piv.apply_translation([0, 10, 4])
    beam = box([84, 16, 3], [0, 0, 1.5])
    pot = rev([[0, 3], [19, 3], [21, 5], [22, 30], [20, 31], [19.5, 30], [19.5, 6], [0, 6]]); pot.apply_translation([-24, 0, 0])
    soil = rev([[0, 6], [19.4, 6], [19.4, 27], [0, 27]]); soil.apply_translation([-24, 0, 0])
    pl = plant(27, 14); [p.apply_translation([-24, 0, 0]) for p in pl]
    body = ell([7.5, 6, 6.5], [32, 0, 9]); head = ell([5, 5, 5], [36, 0, 17])
    beak = trimesh.creation.cone(radius=1.8, height=4.5, sections=16); beak.apply_transform(R(np.pi / 2, [0, 1, 0])); beak.apply_translation([40.5, 0, 17])
    eyes = [ell([1, 0.6, 1.2], [38.5, s * 3.6, 18.5]) for s in (-1, 1)]
    tailw = ell([5, 1.5, 2], [24.5, 0, 12], R(-0.5, [0, 1, 0]))
    wings = [ell([4.5, 1.2, 3.2], [31, s * 5.8, 9.5], R(0.3, [0, 1, 0])) for s in (-1, 1)]
    legs = [trimesh.creation.cylinder(radius=0.5, segment=[[32, s * 2, 3], [32, s * 2, 4]], sections=6) for s in (-1, 1)]
    coins = [trimesh.creation.cylinder(radius=6, height=1.6, sections=32) for _ in range(3)]
    for i, c in enumerate(coins): c.apply_translation([32, 0, -2 - i * 1.7 + 3.4])
    cup = rev([[0, -3.5], [7.5, -3.5], [7.5, 0.2], [6.6, 0.2], [6.6, -2.8], [0, -2.8]]); cup.apply_translation([32, 0, 0])
    moving = [beam, pot, soil] + pl + [body, head, beak, tailw] + wings + eyes + coins + [cup]
    M = T.concatenate_matrices(T.translation_matrix([0, 0, 16]), R(tilt, [0, 1, 0]))
    for m in moving: m.apply_transform(M)
    parts = [([base, piv], 0xE8DCC8, 0.6), ([beam, cup], 0xE8DCC8, 0.6), (pot, W, 0.5), (soil, 0x5A3B26, 0.9), (pl, 0x7DB24A, 0.6),
             ([body, head, tailw] + wings, BL, 0.5), (beak, OR, 0.5), (eyes, 0x222222, 0.3), (coins, 0xB8B8B8, 0.3)]
    save("bird_" + tag, parts, [0, -160, 35], [4, 0, 20], 38)
bird_scene(-0.16, "wet")      # 浇过水：盆重 → 盆那边低，小鸟抬头
bird_scene(0.16, "dry")     # 土干了：盆轻 → 小鸟那边低，小鸟低头

# ---------------- 自吸水小老鼠 ----------------
GR = 0xBFBFC4
res = rev([[0, 0], [27, 0], [29, 2], [29, 22], [27.5, 23], [26.5, 22], [26.5, 2.5], [0, 2.5]])           # 储水盘（天蓝）
water = rev([[0, 2.5], [26.4, 2.5], [26.4, 14], [0, 14]])
pot = rev([[0, 21], [20, 21], [21.5, 22], [24, 50], [22.5, 51], [22, 50], [19.5, 24], [0, 24]])
soil = rev([[0, 24], [19.4, 24], [21.8, 47], [0, 47]])
ears = [ell([7, 2.4, 7], [s * 13, 13, 54]) for s in (-1, 1)]; inner = [ell([4.6, 0.8, 4.6], [s * 13, 11.2, 54.5]) for s in (-1, 1)]
eyes = [ell([1.3, 0.8, 1.6], [s * 6, -23.4, 41]) for s in (-1, 1)]; nose = ell([2.2, 1.3, 1.8], [0, -24.2, 37])
whisk = [trimesh.creation.cylinder(radius=0.25, segment=[[s * 3, -24.5, 37 + dz], [s * 11, -25.5, 38 + dz * 2.5]], sections=6) for s in (-1, 1) for dz in (-0.8, 0.8)]
# 尾巴 = 棉绳：从盆底穿出，弯出外面，再从储水盘上的小孔垂进水里
pts = [[0, 0, 30], [0, 0, 22], [0, 8, 21], [0, 20, 22], [0, 30, 25], [0, 35, 22], [0, 34, 16], [0, 30, 10], [0, 27, 4]]
pts = np.array(pts, float); pts[:, 0] = -2.0; tail = []
from scipy.interpolate import splprep, splev
tck, _ = splprep(pts.T, s=0); P = np.array(splev(np.linspace(0, 1, 80), tck)).T
for i in range(len(P) - 1):
    tail.append(trimesh.creation.cylinder(radius=1.3, segment=[P[i], P[i + 1]], sections=10)); tail.append(ell([1.3] * 3, P[i + 1], sub=1))
pl = plant(47, 16)
def cut(m): return trimesh.intersections.slice_mesh_plane(m, [1, 0, 0], [0, 0, 0], cap=True)
parts = [(res, BL, 0.5), (water, 0x4FA3E0, 0.3, 0.55), (pot, W, 0.5), (soil, 0x5A3B26, 0.9), (ears, GR, 0.6), (inner, 0xF4A6B8, 0.6),
         (eyes, 0x222222, 0.3), (nose, 0xF48FB1, 0.4), (whisk, 0x888888, 0.5), (tail, 0xE9DCC2, 0.8), (pl, 0x7DB24A, 0.6)]
save("mouse", parts, [60, -150, 90], [0, 5, 28], 36)
cparts = [(cut(res), BL, 0.5), (cut(water), 0x4FA3E0, 0.3, 0.7), (cut(pot), W, 0.5), (cut(soil), 0x5A3B26, 0.9), (ears, GR, 0.6), (tail, 0xE9DCC2, 0.8), (pl, 0x7DB24A, 0.6)]
save("mouse_cut", cparts, [-170, -40, 50], [0, 10, 26], 36)
print("ok")
