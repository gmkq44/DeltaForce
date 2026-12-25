"""口渴小鸟盆 v2：花盆本身就是小鸟，底部是摇摇底（不倒翁）。土干变轻 → 小鸟低头啄桌子；浇水变重 → 抬头。"""
import numpy as np, trimesh, json, os
T = trimesh.transformations; OUT = os.environ["OUT"]
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
I = lambda a, b: trimesh.boolean.intersection([a, b], engine="manifold")
R = lambda a, ax: T.rotation_matrix(a, ax)
def ell(s, p, rot=None, sub=4):
    m = trimesh.creation.icosphere(subdivisions=sub, radius=1); m.apply_scale(s)
    if rot is not None: m.apply_transform(rot)
    m.apply_translation(p); return m
def cyl(r, h, p, rot=None, n=64):
    m = trimesh.creation.cylinder(radius=r, height=h, sections=n)
    if rot is not None: m.apply_transform(rot)
    m.apply_translation(p); return m
rng = np.random.default_rng(4)
# 身体（前面 = -x 是头，后面 +x 是尾巴）
body = ell([27, 22, 19], [2, 0, 19])
rock = cyl(60, 26, [0, 0, 60], R(np.pi / 2, [1, 0, 0]), 256)             # 摇摇底：只在前后方向是弧形，左右是平的，不会侧翻
rock = I(rock, trimesh.creation.box([46, 26, 20]).apply_translation([2, 0, 10]))
rock = I(rock, ell([27, 22, 30], [2, 0, 19]))
shell = U([body, rock])
shell = trimesh.intersections.slice_mesh_plane(shell, [0, 0, -1], [0, 0, 33], cap=True)
cav = cyl(15.5, 40, [7, 0, 36]); cav2 = ell([15.5, 15.5, 14], [7, 0, 25])
shell = D(shell, U([cav, cav2]))
head = ell([11.5, 11, 11], [-24, 0, 33]); tuft = ell([2.2, 1.2, 4], [-25, 0, 45], R(-0.3, [0, 1, 0]))
tail = ell([10, 3.5, 4], [30, 0, 34], R(-0.6, [0, 1, 0]))
wings = [ell([9, 2.2, 5.5], [5, s * 21.3, 24], R(-0.25, [0, 1, 0]) @ R(s * 0.12, [1, 0, 0])) for s in (-1, 1)]
beak = trimesh.creation.cone(radius=3.2, height=7, sections=24); beak.apply_transform(R(-np.pi / 2, [0, 1, 0])); beak.apply_translation([-34.5, 0, 32])
eyes = [ell([1.6, 1, 2], [-29.5, s * 8.2, 36]) for s in (-1, 1)]
blush = [ell([2.6, 0.8, 1.6], [-26, s * 10.4, 30]) for s in (-1, 1)]
soil = ell([15.4, 15.4, 13.8], [7, 0, 25]); soil = trimesh.intersections.slice_mesh_plane(soil, [0, 0, -1], [0, 0, 31], cap=True)
plant = []
for k in range(14):
    a = rng.uniform(0, 2 * np.pi); tilt = rng.uniform(0.25, 0.9); Lg = rng.uniform(8, 13)
    lf = ell([2.8, 1.2, Lg / 2], [0, 0, Lg / 2], sub=3); lf.apply_transform(R(tilt, [1, 0, 0])); lf.apply_transform(R(a, [0, 0, 1])); lf.apply_translation([7 + rng.uniform(-4, 4), rng.uniform(-4, 4), 31]); plant.append(lf)
# 头里面的配重仓（放硬币调平衡），从下巴下面的小盖子放进去
coin = [cyl(5, 1.6, [-24, 0, 26 + i * 1.7], None, 32) for i in range(4)]
BL, W, OR = 0x8FD0EA, 0xF7F5F0, 0xF0A030
def scene(tag, tilt, cut=False):
    parts = [(U([shell, head, tuft, tail] + wings), BL, 0.5), (beak, OR, 0.4), (eyes, 0x222222, 0.3), (blush, 0xF4A6B8, 0.7), (soil, 0x5A3B26, 0.9), (plant, 0x7DB24A, 0.6)]
    if cut:
        parts = [(trimesh.intersections.slice_mesh_plane(parts[0][0], [0, 1, 0], [0, 0, 0], cap=True), BL, 0.5), (beak, OR, 0.4), (trimesh.intersections.slice_mesh_plane(soil, [0, 1, 0], [0, 0, 0], cap=True), 0x5A3B26, 0.9), (coin, 0xC0C0C0, 0.3)]
    # 绕底部接触点转动
    M = R(tilt, [0, 1, 0]); allm = [p[0] for p in parts]
    flat = trimesh.util.concatenate([m if not isinstance(m, list) else trimesh.util.concatenate(m) for m in allm])
    flat2 = flat.copy(); flat2.apply_transform(M); dz = -flat2.bounds[0][2]
    lst = []
    for i, (m, c, rough) in enumerate(parts):
        m = trimesh.util.concatenate(m) if isinstance(m, list) else m.copy(); m.apply_transform(M); m.apply_translation([0, 0, dz])
        f = f"bd_{tag}_{i}.stl"; m.export(os.path.join(OUT, f)); lst.append({"f": f, "c": c, "rough": rough})
    L = [{"c": 16777215, "i": 14000, "p": [-90, -140, 170]}, {"c": 16777215, "i": 8000, "p": [140, -40, 60]}]
    cam = [-30, -150, 45] if not cut else [0, -150, 30]
    json.dump({"parts": lst, "cam": cam, "at": [0, 0, 22], "fov": 36, "lights": L}, open(os.path.join(OUT, f"lb_spec_bd_{tag}.json"), "w"))
scene("wet", 0.08)      # 浇过水：后面（土）重 → 往后仰，小鸟抬头
scene("dry", -0.24)       # 土干了：前面（头+硬币）重 → 往前倒，小鸟低头啄桌子
scene("cut", 0.0, cut=True)
print("ok")
