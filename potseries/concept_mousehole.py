"""老鼠洞自吸水盆：底座储水 + 棉绳吸水；底座前面有个老鼠洞，水够时小老鼠（浮标）从洞里探出头，水快没了老鼠就缩下去不见。"""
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
def rev(pts, n=128): return trimesh.creation.revolve(np.array(pts, float), sections=n)
rng = np.random.default_rng(3)
RB, HB = 31.0, 28.5
base = rev([[0, 0], [RB - 3, 0], [RB, 3], [RB, HB - 1.5], [RB - 1.5, HB], [RB - 3, HB], [RB - 3, 2.5], [0, 2.5]])
# 老鼠洞：前面的拱形洞，后面是浮标小房间
arch = Point(0, 21).buffer(6.2, 48).union(sbox(-6.2, 15, 6.2, 21))   # 洞底 15 mm，高过最高水位 13 mm，不会漏水
hole = trimesh.creation.extrude_polygon(arch, 12); hole.apply_transform(R(np.pi / 2, [1, 0, 0])); hole.apply_translation([0, -RB + 5, 0])
room = trimesh.creation.cylinder(radius=8.5, height=HB, sections=64); room.apply_translation([0, -RB + 11, HB / 2 + 2.5])
roomw = D(trimesh.creation.cylinder(radius=10, height=HB - 2.5, sections=64).apply_translation([0, -RB + 11, (HB - 2.5) / 2 + 2.5]), room)
base = D(U([base, roomw]), hole)
water = rev([[0, 2.5], [RB - 3.1, 2.5], [RB - 3.1, 13], [0, 13]])
pot = rev([[0, HB], [22, HB], [23.5, HB + 1.5], [25, HB + 30], [23.5, HB + 31], [23, HB + 30], [21, HB + 3], [0, HB + 3]])
soil = rev([[0, HB + 3], [21, HB + 3], [22.9, HB + 27], [0, HB + 27]])
plant = []
for k in range(16):
    a = rng.uniform(0, 2 * np.pi); tilt = rng.uniform(0.25, 0.95); Lg = rng.uniform(9, 15)
    lf = ell([3, 1.3, Lg / 2], [0, 0, Lg / 2]); lf.apply_transform(R(tilt, [1, 0, 0])); lf.apply_transform(R(a, [0, 0, 1])); lf.apply_translation([rng.uniform(-5, 5), rng.uniform(-5, 5), HB + 27]); plant.append(lf)
def mouse(z):
    c = np.array([0, -RB + 9.5, z])
    head = ell([5.6, 5.2, 5.0], c); snout = ell([2.6, 3.2, 2.4], c + [0, -4.6, -1.0])
    ears = [ell([3.0, 1.0, 3.0], c + [s * 4.3, 0.5, 4.4]) for s in (-1, 1)]; inner = [ell([1.9, 0.5, 1.9], c + [s * 4.3, -0.4, 4.5]) for s in (-1, 1)]
    eyes = [ell([0.9, 0.6, 1.1], c + [s * 2.3, -4.6, 1.3]) for s in (-1, 1)]; nose = ell([1.0, 0.8, 0.9], c + [0, -7.6, -0.6])
    paws = [ell([1.6, 1.2, 1.0], c + [s * 3.2, -4.5, -4.6]) for s in (-1, 1)]
    flt = trimesh.creation.cylinder(radius=7.6, height=9, sections=48); flt.apply_translation(c + [0, 1.5, -10])
    return [(U([head, snout] + ears + paws), 0xB9B9BF, 0.6), (inner, 0xF4A6B8, 0.6), (eyes, 0x222222, 0.3), (nose, 0xF48FB1, 0.4), (flt, 0xB9B9BF, 0.6)]
def save(tag, z, cut=False, cam=(25, -150, 45), at=(0, 0, 24)):
    parts = [(base, 0x8FD0EA, 0.5), (water, 0x4FA3E0, 0.3), (pot, 0xF7F5F0, 0.5), (soil, 0x5A3B26, 0.9), (plant, 0x7DB24A, 0.6)] + mouse(z)
    lst = []
    for i, (m, c, rough) in enumerate(parts):
        m = trimesh.util.concatenate(m) if isinstance(m, list) else m
        if cut: m = trimesh.intersections.slice_mesh_plane(m, [1, 0, 0], [0, 0, 0], cap=True)
        if len(m.faces) == 0: continue
        f = f"mh_{tag}_{i}.stl"; m.export(os.path.join(OUT, f)); lst.append({"f": f, "c": c, "rough": rough})
    L = [{"c": 16777215, "i": 14000, "p": [-90, -140, 170]}, {"c": 16777215, "i": 8000, "p": [140, -40, 60]}]
    json.dump({"parts": lst, "cam": list(cam), "at": list(at), "fov": 36, "lights": L}, open(os.path.join(OUT, f"lb_spec_mh_{tag}.json"), "w"))
save("full", 21); save("empty", 12); save("cut", 21, True, (-160, -30, 40), (0, -5, 24))
print("ok")
