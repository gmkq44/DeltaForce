"""小动物花盆系列 · 概念图（不是打印文件）"""
import numpy as np, trimesh, json, os
T = trimesh.transformations
OUT = os.environ["OUT"]
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
def ell(s, p, rot=None, sub=3):
    m = trimesh.creation.icosphere(subdivisions=sub, radius=1); m.apply_scale(s)
    if rot is not None: m.apply_transform(rot)
    m.apply_translation(p); return m
def rev(pts, n=96): return trimesh.creation.revolve(np.array(pts, float), sections=n)
def cyl(r, h, p, rot=None, n=24):
    m = trimesh.creation.cylinder(radius=r, height=h, sections=n)
    if rot is not None: m.apply_transform(rot)
    m.apply_translation(p); return m
def cone(r, h, p, rot=None):
    m = trimesh.creation.cone(radius=r, height=h, sections=12)
    if rot is not None: m.apply_transform(rot)
    m.apply_translation(p); return m
R = lambda a, ax: T.rotation_matrix(a, ax)
rng = np.random.default_rng(5)
SPEC = {}
def save(name, parts, cam, at, fov=34):
    lst = []
    for i, (m, c, rough, *o) in enumerate(parts):
        f = f"ps_{name}_{i}.stl"; (trimesh.util.concatenate(m) if isinstance(m, list) else m).export(os.path.join(OUT, f))
        d = {"f": f, "c": c, "rough": rough}
        if o: d["o"] = o[0]
        lst.append(d)
    L = [{"c": 16777215, "i": 14000, "p": [-90, -140, 170]}, {"c": 16777215, "i": 8000, "p": [140, -40, 60]}]
    json.dump({"parts": lst, "cam": cam, "at": at, "fov": fov, "lights": L}, open(os.path.join(OUT, f"lb_spec_ps_{name}.json"), "w"))

def soil_disk(r, z): return cyl(r, 1.2, [0, 0, z])

# ---------- 1 青蛙捕蝇草 ----------
G, DG = 0x7CC25A, 0x5EA645
body = rev([[0, 0], [24, 0]] + [[24 + 6 * np.sin(a), 6 - 6 * np.cos(a)] for a in np.linspace(0, np.pi / 2, 6)] + [[31, 16], [29, 28], [26, 33], [23.5, 34], [23, 31], [0, 31]])
body.apply_scale([1.12, 0.95, 1])
eyes = [ell([8, 8, 8], [sx * 14, -10, 36]) for sx in (-1, 1)]
whites = [ell([5.2, 3, 5.2], [sx * 14, -16.5, 37.5]) for sx in (-1, 1)]
pupils = [ell([2.8, 1.5, 3.2], [sx * 14, -19.2, 37.5]) for sx in (-1, 1)]
smile = []
for t in np.linspace(-0.7, 0.7, 40):
    x = 13 * np.sin(t); z = 21.5 + 9 * t * t
    yy = -np.sqrt(max(1, (31 * 1.12) ** 2 - x * x)) * 0.95 * 0.86 - 1.0
    smile.append(ell([1.0, 1.0, 1.0], [x, yy, z], sub=1))
smile = U(smile); smile = [smile]
blush = [ell([3.5, 1, 2.2], [sx * 21, -25, 20]) for sx in (-1, 1)]
feet = []
for sx in (-1, 1):
    for k in range(3):
        feet.append(ell([3, 3.5, 2], [sx * (14 + (k - 1) * 5.5), -28 + abs(k - 1) * 1.5, 1.5]))
soil = soil_disk(22, 30)
traps, stalks = [], []
for k in range(6):
    a = k * np.pi / 3 + rng.uniform(-.2, .2); L = rng.uniform(10, 16); tilt = rng.uniform(0.5, 0.9)
    base = np.array([0, 0, 31]); d = np.array([np.cos(a) * np.sin(tilt), np.sin(a) * np.sin(tilt), np.cos(tilt)])
    tip = base + d * L
    st = trimesh.creation.cylinder(radius=1.2, segment=[base, tip], sections=8); stalks.append(st)
    for side in (-1, 1):
        lobe = ell([4.5, 1.0, 3.6], [0, 0, 0]); lobe = trimesh.intersections.slice_mesh_plane(lobe, [0, 0, 1], [0, 0, 0], cap=True)
        lobe.apply_transform(R(side * 0.55, [1, 0, 0])); lobe.apply_transform(R(np.arctan2(d[1], d[0]) + np.pi / 2, [0, 0, 1]))
        lobe.apply_translation(tip + d * 3.5); traps.append(lobe)
        for j in range(7):
            t = -4.2 + j * 1.4
            tooth = cyl(0.25, 2.5, [t, 0, 3.6 + 1.0], None, 6); tooth.apply_transform(R(side * 0.55, [1, 0, 0]))
            tooth.apply_transform(R(np.arctan2(d[1], d[0]) + np.pi / 2, [0, 0, 1])); tooth.apply_translation(tip + d * 3.5); stalks.append(tooth)
save("frog", [(U([body] + eyes), G, 0.5), (whites, 0xFFFFFF, 0.3), (pupils, 0x222222, 0.3), (smile, 0x3B6E2A, 0.6), (blush, 0xF4A0A8, 0.7),
              (feet, DG, 0.5), (soil, 0x5A3B26, 0.9), (stalks, 0x8BC34A, 0.6), (traps, 0xD9443A, 0.5)], [40, -140, 90], [0, 0, 28])

# ---------- 2 小刺猬仙人掌 ----------
BR, CR = 0xC89B6D, 0xF3E2C7
hb = ell([30, 24, 22], [0, 4, 18]); hb = trimesh.intersections.slice_mesh_plane(hb, [0, 0, 1], [0, 0, 0.5], cap=True)
hb = trimesh.intersections.slice_mesh_plane(hb, [0, 0, -1], [0, 0, 30], cap=True)
face = ell([13, 12, 12], [0, -18, 17]); snout = ell([5, 8, 4.5], [0, -28, 15], R(-0.2, [1, 0, 0])); nose = ell([2.6, 2.2, 2.2], [0, -35.5, 16.5])
heyes = [ell([1.9, 1.2, 2.3], [sx * 6, -28.5, 21]) for sx in (-1, 1)]
ears = [ell([3.2, 1.6, 3], [sx * 10, -20, 27]) for sx in (-1, 1)]
hfeet = [ell([4, 5, 3], [sx * 14, y, 2]) for sx in (-1, 1) for y in (-14, 14)]
leaf = ell([44, 36, 2.0], [0, 0, -1.2]); veins = [cyl(0.5, 70, [0, 0, 0.5], R(np.pi / 2, [0, 1, 0]), 8)]
soil = soil_disk(24, 29)
cacti, spines, flowers = [], [], []
for (x, y, s) in ((-11, 6, 9), (6, 10, 11), (14, -4, 7), (-2, -6, 6.5), (-16, -7, 5.5)):
    c = ell([s, s, s * 1.1], [x, y, 29 + s * 0.8]); cacti.append(c)
    for k in range(int(s * 4)):
        th, ph = rng.uniform(0, 2 * np.pi), rng.uniform(0.1, 1.5)
        p = np.array([x + s * np.sin(ph) * np.cos(th), y + s * np.sin(ph) * np.sin(th), 29 + s * 0.8 + s * 1.1 * np.cos(ph)])
        spines.append(ell([0.6, 0.6, 0.6], p, sub=1))
    if s > 8: flowers.append(ell([2.5, 2.5, 1.5], [x, y, 29 + s * 0.8 + s * 1.1 + 0.5]))
save("hedgehog", [(U([hb, face, snout] + ears), BR, 0.6), (nose, 0x2A2A2A, 0.3), (heyes, 0x2A2A2A, 0.3), (hfeet, CR, 0.6),
                  ([leaf], 0x8FCB6B, 0.6), (veins, 0x6FAE4E, 0.6), (soil, 0x5A3B26, 0.9), (cacti, 0x3E9B57, 0.6), (spines, 0xFFFFFF, 0.5), (flowers, 0xF06292, 0.5)],
     [60, -140, 80], [0, 0, 24])

# ---------- 3 猫爪生石花 ----------
PK = 0xF6C3CF
pad = rev([[0, 0], [17, 0], [19, 2], [19, 16], [17.5, 18], [15.5, 18], [15.5, 3], [0, 3]]); pad.apply_scale([1.25, 1.0, 1]); pad.apply_translation([0, -6, 0])
toes = []; toe_c = []
for k, a in enumerate(np.radians([-55, -20, 20, 55])):
    x, y = 31 * np.sin(a), 8 + 22 * np.cos(a) * 0.9 + 2
    t = rev([[0, 0], [8, 0], [9.5, 1.5], [9.5, 14], [8.3, 15.5], [7.2, 15.5], [7.2, 3], [0, 3]]); t.apply_translation([x, y, 0]); toes.append(t); toe_c.append((x, y))
paw = U([pad] + toes)
body_out = trimesh.creation.box([1, 1, 1])
soils = [soil_disk(20, 14).apply_scale([1.2, 1, 1]) or soil_disk(20, 14)]
s1 = cyl(18.6, 1.2, [0, -6, 14]); s1.apply_scale([1.22, 1, 1]); s1.apply_translation([0, 6 * 0.22 - 0 , 0])
soil_l = [s1] + [cyl(7, 1.2, [x, y, 12]) for x, y in toe_c]
lith = []
def lithops(x, y, z, s, col):
    for side in (-1, 1):
        h = ell([s, s * 0.55, s * 0.9], [x, y + side * s * 0.6, z]); h = trimesh.intersections.slice_mesh_plane(h, [0, 0, 1], [0, 0, z - 2], cap=True); lith.append(h)
for x, y in toe_c: lithops(x, y, 13.5, 4.2, 0)
for (x, y) in ((-9, -8), (0, -4), (9, -8), (-4, -14), (5, -15)): lithops(x, y, 15.5, 4.6, 0)
save("catpaw", [(paw, 0xFFFFFF, 0.5), (soil_l, 0x8B6A4A, 0.9), (lith, 0xB7C59A, 0.5)], [20, -120, 120], [0, 2, 8], 36)

# ---------- 4 小章鱼空气凤梨 ----------
PU = 0xB39DDB
head = rev([[0, 6], [13, 6], [17, 12], [18, 22], [15, 32], [9, 38], [0, 40]])
oeyes = [ell([3.3, 2, 4], [sx * 7, -15.6, 20]) for sx in (-1, 1)]; ohl = [ell([1.2, 0.6, 1.4], [sx * 7 - 1, -17.4, 21.5]) for sx in (-1, 1)]
oblush = [ell([2.6, 0.8, 1.6], [sx * 12, -14.5, 14]) for sx in (-1, 1)]
tent = []
for k in range(8):
    a = k * np.pi / 4 + np.pi / 8
    pts = []
    for t in np.linspace(0, 1, 18):
        r = 12 + 18 * t; z = 7 - 7 * t + 5 * np.sin(t * np.pi) * 0.0
        curl = 1 if t < 0.8 else 1
        aa = a + 0.4 * np.sin(t * np.pi)
        pts.append([r * np.cos(aa), r * np.sin(aa), max(z, 1.6) + (t > 0.82) * (t - 0.82) * 25])
    pts = np.array(pts)
    for i in range(len(pts) - 1):
        rr = 4.2 * (1 - 0.7 * i / len(pts)); tent.append(trimesh.creation.cylinder(radius=rr, segment=[pts[i], pts[i + 1]], sections=12)); tent.append(ell([rr] * 3, pts[i + 1], sub=2))
air = []
for k in range(26):
    th = rng.uniform(0, 2 * np.pi); tilt = rng.uniform(0.1, 1.0); L = rng.uniform(12, 22)
    d = np.array([np.cos(th) * np.sin(tilt), np.sin(th) * np.sin(tilt), np.cos(tilt)])
    base = np.array([0, 0, 37]) + d[:3] * 1.0
    air.append(trimesh.creation.cylinder(radius=0.9, segment=[base, base + d * L * 0.6], sections=6))
    air.append(trimesh.creation.cylinder(radius=0.5, segment=[base + d * L * 0.6, base + d * L], sections=6))
save("octopus", [(U([head]), PU, 0.5), (tent, 0x9E86CF, 0.5), (oeyes, 0x2A2A2A, 0.3), (ohl, 0xFFFFFF, 0.3), (oblush, 0xF48FB1, 0.7), (air, 0xA5C8A0, 0.6)],
     [40, -140, 70], [0, 0, 24])

# ---------- 5 鲸鱼水培 ----------
BL = 0x7EC8E3
wb = ell([34, 20, 19], [0, 0, 19]); wb = trimesh.intersections.slice_mesh_plane(wb, [0, 0, 1], [0, 0, 2], cap=True); wb.apply_translation([0, 0, -2])
tail = []
for sx in (-1, 1):
    tail.append(ell([4, 11, 2.5], [40, sx * 7, 30], R(sx * 0.5, [1, 0, 0]) @ R(-0.5, [0, 1, 0])))
tail.append(ell([10, 5, 5], [33, 0, 24], R(-0.6, [0, 1, 0])))
belly = ell([28, 16.5, 9], [-2, 0, 6]); belly = trimesh.intersections.slice_mesh_plane(belly, [0, 0, 1], [0, 0, 1], cap=True)
weyes = [ell([1.8, 1.2, 2.2], [-22, sy * 15.3, 21]) for sy in (-1, 1)]
win = ell([10, 3, 7], [-2, -17.2, 18]); water = ell([8.8, 2.5, 4.5], [-2, -17.8, 15])
spout = cyl(3, 6, [-10, 0, 37])
vines = []; leaves = []
pth = [np.array([-10, 0, 40])]
for k in range(3):
    d = np.array([rng.uniform(-1, 1), rng.uniform(-0.6, 0.6), 1.0]); d /= np.linalg.norm(d)
    p = np.array([-10, 0, 39.0])
    for j in range(5):
        q = p + d * 5; d = d + np.array([rng.uniform(-.4, .4), rng.uniform(-.4, .4), -0.18]); d /= np.linalg.norm(d)
        vines.append(trimesh.creation.cylinder(radius=0.6, segment=[p, q], sections=6))
        lf = ell([4.2, 3.2, 0.5], [0, 0, 0]); lf.apply_transform(R(rng.uniform(0, 3), [0, 0, 1]) @ R(rng.uniform(-0.8, 0.8), [1, 0, 0])); lf.apply_translation(q); leaves.append(lf); p = q
roots = [trimesh.creation.cylinder(radius=0.35, segment=[[-2 + x, -18.3, 19], [-2 + x * 1.4, -18.5, 12]], sections=5) for x in (-3, 0, 3)]
save("whale", [(U([wb] + tail), BL, 0.5), (belly, 0xEAF6FB, 0.5), (weyes, 0x2A2A2A, 0.3), (win, 0xDDF3FF, 0.15, 0.45), (water, 0x4FA3E0, 0.3, 0.8), (roots, 0xF2E6C9, 0.6),
                (spout, BL, 0.5), (vines, 0x7DAA3C, 0.6), (leaves, 0x9CCC3C, 0.5)], [-60, -140, 70], [0, 0, 22])

# ---------- 6 小海龟球藻 ----------
TG = 0x8BC9A3
tank = rev([[0, 0], [19, 0], [20, 2], [20, 16], [0, 16]]); glass = rev([[0, 2], [17.5, 2], [17.5, 15.5], [0, 15.5]])
wtr = rev([[0, 3], [17, 3], [17, 13], [0, 13]])
shell = ell([24, 24, 13], [0, 0, 28]); shell = trimesh.intersections.slice_mesh_plane(shell, [0, 0, 1], [0, 0, 28], cap=True); shell.apply_translation([0, 0, -2])
rim = trimesh.creation.torus(major_radius=23.5, minor_radius=1.6, major_sections=64, minor_sections=12); rim.apply_translation([0, 0, 26.5])
hexes = []
for (x, y) in [(0, 0)] + [(11 * np.cos(a), 11 * np.sin(a)) for a in np.radians(np.arange(0, 360, 60) + 30)]:
    z = 26 + 13 * np.sqrt(max(0, 1 - (x * x + y * y) / 576)) - 0.6
    h = cyl(5.2, 1.6, [x, y, z], None, 6); hexes.append(h)
thead = ell([7, 8.5, 6.5], [0, -27, 12]); tfl = [ell([7, 3.5, 2], [sx * 19, y, 3], R(sx * 0.5, [0, 0, 1])) for sx in (-1, 1) for y in (-12, 12)]
teyes = [ell([1.4, 1, 1.8], [sx * 3.4, -34.5, 14]) for sx in (-1, 1)]
balls = [ell([4.5, 4.5, 4.5], [x, y, 7.2]) for x, y in ((-8, 0), (5, 6), (6, -7))]
holes = [cyl(1.2, 3, [x, y, 38.5], None, 12) for x, y in ((0, 0), (4, 3), (-4, 3))]
save("turtle", [([tank], 0xEAF6EE, 0.5), ([glass], 0xDDF3FF, 0.1, 0.35), ([wtr], 0x6FB7E0, 0.3, 0.5), (balls, 0x2E7D32, 0.8), (U([shell, rim]), 0x6DB38A, 0.5), (hexes, 0x5A9E76, 0.5),
                 (thead, TG, 0.5), (tfl, TG, 0.5), (teyes, 0x2A2A2A, 0.3)], [40, -130, 80], [0, 0, 18])
print("ok")
