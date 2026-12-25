"""老鼠洞盆 v3：盆身外面完全没有洞（不会漏水）。老鼠洞在盆里面的土面上，小老鼠浮标从洞里探头。"""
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
FLOOR2, SOIL = 17.0, H - 8.0
pot = rev([[0, 0], [RB0 - 1.5, 0], [RB0, 1.5], [RT, H - 2.0], [RT + 0.6, H - 1.2], [RT + 0.6, H], [RT - WL, H], [rof(2) - WL, 2], [0, 2]])
shelf = rev([[0, FLOOR2], [rof(FLOOR2) - WL + 0.1, FLOOR2], [rof(FLOOR2 + 2) - WL + 0.1, FLOOR2 + 2], [0, FLOOR2 + 2]])
ang = np.radians(105); rc = RB0 - WL - 6.2
FC = np.array([rc * np.cos(ang), rc * np.sin(ang), 0])
tube = D(trimesh.creation.cylinder(radius=7.0, height=SOIL - 2, sections=64).apply_translation(FC + [0, 0, (SOIL - 2) / 2 + 2]),
         trimesh.creation.cylinder(radius=5.6, height=SOIL + 4, sections=64).apply_translation(FC + [0, 0, (SOIL - 2) / 2 + 2]))
# 土面上的小洞口：一个小拱门罩，开口朝盆中心
arch = Point(0, 4.0).buffer(5.4, 48).union(sbox(-5.4, 0, 5.4, 4.0))
hood = trimesh.creation.extrude_polygon(arch.buffer(1.3).difference(sbox(-20, -20, 20, 0)), 11.5)
hood = D(hood, trimesh.creation.extrude_polygon(arch, 20).apply_translation([0, 0, -1]))
cap = trimesh.creation.extrude_polygon(arch.buffer(1.3).difference(sbox(-20, -20, 20, 0)), 1.4); cap.apply_translation([0, 0, 11.5])
hood = U([hood, cap]); hood.apply_transform(R(np.pi / 2, [1, 0, 0])); hood.apply_translation([0, 4.0, 0])
hood.apply_translation([0, 0, 0])
cdir = np.array([-np.cos(ang), -np.sin(ang)])
cen = hood.center_mass[:2]; od = -cen / (np.linalg.norm(cen) + 1e-9)        # 开口方向 = 远离封闭端
rot = np.arctan2(cdir[1], cdir[0]) - np.arctan2(od[1], od[0])
hood.apply_transform(R(rot, [0, 0, 1])); hood.apply_translation(FC + [0, 0, SOIL - 0.3] - np.r_[cdir * 0.0, 0])
pot = U([pot, shelf, tube, hood])
water = rev([[0, 2], [rof(10) - WL - 0.1, 2], [rof(13) - WL - 0.1, 13], [0, 13]])
soil = D(rev([[0, FLOOR2 + 2], [rof(FLOOR2 + 2) - WL - 0.1, FLOOR2 + 2], [rof(SOIL) - WL - 0.1, SOIL], [0, SOIL]]), trimesh.creation.cylinder(radius=7.2, height=100, sections=48).apply_translation(FC))
wick = trimesh.creation.cylinder(radius=1.3, segment=[[6, 6, 2.5], [6, 6, FLOOR2 + 12]], sections=10)
plant = []
for k in range(16):
    a = rng.uniform(0, 2 * np.pi); tilt = rng.uniform(0.25, 0.95); Lg = rng.uniform(8, 12)
    lf = ell([3, 1.3, Lg / 2], [0, 0, Lg / 2]); lf.apply_transform(R(tilt, [1, 0, 0])); lf.apply_transform(R(a, [0, 0, 1])); lf.apply_translation([5 + rng.uniform(-3, 3), -10 + rng.uniform(-3, 3), SOIL]); plant.append(lf)
def mouse(z):
    face = np.array([-np.cos(ang), -np.sin(ang), 0.0])                      # 面向盆中心
    c = FC + face * 1.2 + [0, 0, z]
    Rz = R(np.arctan2(face[1], face[0]) + np.pi / 2, [0, 0, 1])
    def at(p): return (Rz[:3, :3] @ np.array(p)) + c
    head = ell([4.0, 3.8, 3.6], at([0, 0, 0])); snout = ell([1.9, 2.4, 1.8], at([0, -3.4, -0.7]))
    ears = [ell([2.2, 0.8, 2.2], at([s * 3.1, 0.4, 3.2])) for s in (-1, 1)]; inner = [ell([1.4, 0.4, 1.4], at([s * 3.1, -0.3, 3.3])) for s in (-1, 1)]
    eyes = [ell([0.65, 0.45, 0.8], at([s * 1.7, -3.4, 0.9])) for s in (-1, 1)]; nose = ell([0.75, 0.6, 0.65], at([0, -5.6, -0.4]))
    paws = [ell([1.2, 0.9, 0.7], at([s * 2.3, -3.3, -3.3])) for s in (-1, 1)]
    for m in [snout] + ears + inner + eyes + [nose] + paws: pass
    return [(U([head, snout] + ears + paws), 0xB9B9BF, 0.6), (inner, 0xF4A6B8, 0.6), (eyes, 0x222222, 0.3), (nose, 0xF48FB1, 0.4)]
def save(tag, z, cut=False, cam=(25, -150, 70), at=(0, 0, 32)):
    parts = [(pot, 0xF4F1EA, 0.5), (water, 0x4FA3E0, 0.3), (soil, 0x5A3B26, 0.9), (wick, 0xE9DCC2, 0.8), (plant, 0x7DB24A, 0.6)] + mouse(z)
    lst = []
    for i, (m, c, rough) in enumerate(parts):
        m = trimesh.util.concatenate(m) if isinstance(m, list) else m
        if cut:
            nrm = [np.sin(ang), -np.cos(ang), 0]
            m = trimesh.intersections.slice_mesh_plane(m, nrm, FC.tolist(), cap=True)
        if len(m.faces) == 0: continue
        f = f"mh3_{tag}_{i}.stl"; m.export(os.path.join(OUT, f)); lst.append({"f": f, "c": c, "rough": rough})
    L = [{"c": 16777215, "i": 14000, "p": [-90, -140, 170]}, {"c": 16777215, "i": 8000, "p": [140, -40, 60]}]
    json.dump({"parts": lst, "cam": list(cam), "at": list(at), "fov": 36, "lights": L}, open(os.path.join(OUT, f"lb_spec_mh3_{tag}.json"), "w"))
save("full", SOIL + 3.0); save("close", SOIL + 3.0, False, (0, -60, 110), (-4, 10, 52))
save("empty", SOIL - 6.0, False, (0, -60, 110), (-4, 10, 52))
save("cut", SOIL + 3.0, True, (float(-np.sin(ang) * 160), float(np.cos(ang) * 160), 40), (0, 0, 30))
print("ok")
