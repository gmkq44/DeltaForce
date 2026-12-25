"""老鼠洞盆 v2：就是一个普通的修长花盆，储水层藏在盆底里面；盆脚有一个小老鼠洞，小老鼠是浮标。"""
import numpy as np, trimesh, json, os
from shapely.geometry import Point, box as sbox
T = trimesh.transformations; OUT = os.environ["OUT"]
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
R = lambda a, ax: T.rotation_matrix(a, ax)
def ell(s, p, rot=None, sub=3):
    m = trimesh.creation.icosphere(subdivisions=sub, radius=1); m.apply_scale(s)
    if rot is not None: m.apply_transform(rot)
    m.apply_translation(p); return m
def rev(pts, n=160): return trimesh.creation.revolve(np.array(pts, float), sections=n)
rng = np.random.default_rng(3)
H = 60.0; RB0, RT = 24.0, 30.0; WL = 2.0
rof = lambda z: RB0 + (RT - RB0) * z / H
FLOOR2 = 17.0          # 种植层的底（下面是储水层）
pot = rev([[0, 0], [RB0 - 1.5, 0], [RB0, 1.5], [RT, H - 2.0], [RT + 0.6, H - 1.2], [RT + 0.6, H], [RT - WL, H], [rof(2) - WL, 2], [0, 2]])
shelf = rev([[0, FLOOR2], [rof(FLOOR2) - WL + 0.1, FLOOR2], [rof(FLOOR2 + 2) - WL + 0.1, FLOOR2 + 2], [0, FLOOR2 + 2]])
FC = np.array([0, -(RB0 - WL - 7.4), 0])                       # 老鼠小房间的位置（盆的前面）
room_wall = D(trimesh.creation.cylinder(radius=7.3, height=FLOOR2, sections=64).apply_translation(FC + [0, 0, FLOOR2 / 2 + 1]),
              trimesh.creation.cylinder(radius=5.8, height=FLOOR2 + 4, sections=64).apply_translation(FC + [0, 0, FLOOR2 / 2 + 1]))
room_open = trimesh.creation.cylinder(radius=5.8, height=4, sections=64).apply_translation(FC + [0, 0, FLOOR2 + 1])
pot = D(U([pot, shelf, room_wall]), room_open)
arch = Point(0, 15.5).buffer(4.6, 48).union(sbox(-4.6, 11.5, 4.6, 15.5))   # 小老鼠洞，洞底 11.5 > 最高水位 10
hole = trimesh.creation.extrude_polygon(arch, 14); hole.apply_transform(R(np.pi / 2, [1, 0, 0])); hole.apply_translation([0, -rof(10) + 7, 0])
pot = D(pot, hole)
water = rev([[0, 2], [rof(10) - WL - 0.1, 2], [rof(10) - WL - 0.1, 10], [0, 10]])
soil = rev([[0, FLOOR2 + 2], [rof(FLOOR2 + 2) - WL - 0.1, FLOOR2 + 2], [rof(H - 5) - WL - 0.1, H - 5], [0, H - 5]])
wick = trimesh.creation.cylinder(radius=1.3, segment=[[6, 4, 2.5], [6, 4, FLOOR2 + 12]], sections=10)
plant = []
for k in range(16):
    a = rng.uniform(0, 2 * np.pi); tilt = rng.uniform(0.25, 0.95); Lg = rng.uniform(10, 16)
    lf = ell([3, 1.3, Lg / 2], [0, 0, Lg / 2]); lf.apply_transform(R(tilt, [1, 0, 0])); lf.apply_transform(R(a, [0, 0, 1])); lf.apply_translation([rng.uniform(-5, 5), rng.uniform(-5, 5), H - 5]); plant.append(lf)
def mouse(z):
    c = FC + [0, -1.2, z]
    head = ell([4.0, 3.8, 3.6], c); snout = ell([1.9, 2.4, 1.8], c + [0, -3.4, -0.7])
    ears = [ell([2.2, 0.8, 2.2], c + [s * 3.1, 0.4, 3.2]) for s in (-1, 1)]; inner = [ell([1.4, 0.4, 1.4], c + [s * 3.1, -0.3, 3.3]) for s in (-1, 1)]
    eyes = [ell([0.65, 0.45, 0.8], c + [s * 1.7, -3.4, 0.9]) for s in (-1, 1)]; nose = ell([0.75, 0.6, 0.65], c + [0, -5.6, -0.4])
    paws = [ell([1.2, 0.9, 0.7], c + [s * 2.3, -3.3, -3.3]) for s in (-1, 1)]
    flt = trimesh.creation.cylinder(radius=5.2, height=7, sections=48); flt.apply_translation(FC + [0, 0, z - 7.5])
    return [(U([head, snout] + ears + paws), 0xB9B9BF, 0.6), (inner, 0xF4A6B8, 0.6), (eyes, 0x222222, 0.3), (nose, 0xF48FB1, 0.4), (flt, 0xB9B9BF, 0.6)]
def save(tag, z, cut=False, cam=(25, -150, 50), at=(0, 0, 28)):
    parts = [(pot, 0xF4F1EA, 0.5), (water, 0x4FA3E0, 0.3), (soil, 0x5A3B26, 0.9), (wick, 0xE9DCC2, 0.8), (plant, 0x7DB24A, 0.6)] + mouse(z)
    lst = []
    for i, (m, c, rough) in enumerate(parts):
        m = trimesh.util.concatenate(m) if isinstance(m, list) else m
        if cut: m = trimesh.intersections.slice_mesh_plane(m, [1, 0, 0], [0, 0, 0], cap=True)
        if len(m.faces) == 0: continue
        f = f"mh2_{tag}_{i}.stl"; m.export(os.path.join(OUT, f)); lst.append({"f": f, "c": c, "rough": rough})
    L = [{"c": 16777215, "i": 14000, "p": [-90, -140, 170]}, {"c": 16777215, "i": 8000, "p": [140, -40, 60]}]
    json.dump({"parts": lst, "cam": list(cam), "at": list(at), "fov": 36, "lights": L}, open(os.path.join(OUT, f"lb_spec_mh2_{tag}.json"), "w"))
save("full", 15.8); save("empty", 9.0); save("cut", 15.8, True, (-160, -20, 45), (0, -5, 28))
save("close", 15.8, False, (10, -70, 20), (0, -18, 14))
print("ok")
