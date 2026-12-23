"""雪人按键钥匙扣 · 外观概念（先看样子，确认后再做可打印的结构）"""
import numpy as np, trimesh, os
S = os.environ.get("OUT", ".")
T = trimesh.transformations
def sph(r, c, n=4): m = trimesh.creation.icosphere(subdivisions=n, radius=r); m.apply_translation(c); return m
def cyl(r, h, c, n=64): m = trimesh.creation.cylinder(radius=r, height=h, sections=n); m.apply_translation(c); return m
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")

# 白：身体 + 头
body = D(sph(15.5, [0, 0, 15.5]), cyl(30, 2, [0, 0, 0]))
head = sph(12.0, [0, 0, 40.0])
white = U([body, head])
# 黑：帽子、眼睛、嘴巴、扣子
hat = U([cyl(10.5, 1.6, [0, 0, 50.0]), cyl(7.2, 9.0, [0, 0, 55.0])])
hat = D(hat, D(cyl(7.3, 1.6, [0, 0, 51.8]), cyl(7.21, 2, [0, 0, 51.8])))
blk = [hat]
for x in (-4.2, 4.2): blk.append(sph(1.5, [x, -10.6, 43.0], 3))
for a in np.linspace(-0.9, 0.9, 5): blk.append(sph(0.75, [5.2 * np.sin(a), -11.3 * np.cos(a * 0.35), 37.2 - 1.6 * np.cos(a)], 2))
for z in (22.0, 15.5, 9.0):
    y = -np.sqrt(15.5 ** 2 - (z - 15.5) ** 2) + 0.3
    blk.append(sph(1.6, [0, y, z], 3))
black = U(blk)
# 帽带（蓝）
band = D(cyl(7.4, 2.2, [0, 0, 51.9]), cyl(7.0, 3, [0, 0, 51.9]))
# 橙：胡萝卜鼻子
nose = trimesh.creation.cone(radius=2.0, height=7.5, sections=32)
nose.apply_transform(T.rotation_matrix(np.pi / 2, [1, 0, 0])); nose.apply_translation([0, -10.8, 40.3])
# 蓝：围巾（脖子一圈 + 背后垂下的尾巴，尾巴尖有孔穿钥匙圈）
scarf = trimesh.creation.torus(major_radius=11.5, minor_radius=3.4, major_sections=72, minor_sections=24); scarf.apply_translation([0, 0, 29.0])
tail = trimesh.creation.box([7.0, 3.0, 16.0]); tail.apply_transform(T.rotation_matrix(0.18, [1, 0, 0])); tail.apply_translation([4.5, 13.6, 22.0])
tip = cyl(3.5, 3.0, [0, 0, 0]); tip.apply_transform(T.rotation_matrix(np.pi / 2, [1, 0, 0])); tip.apply_translation([4.5, 14.4, 13.6])
hole = cyl(1.8, 8, [0, 0, 0]); hole.apply_transform(T.rotation_matrix(np.pi / 2, [1, 0, 0])); hole.apply_translation([4.5, 14.4, 13.6])
knot = sph(3.6, [4.0, 11.0, 28.5], 3)
blue = D(U([scarf, tail, tip, knot]), hole)
blue = U([blue, band])
for nm, m in (("white", white), ("black", black), ("orange", nose), ("blue", blue)): m.export(os.path.join(S, f"sm_{nm}.stl"))
print("height", round(max(m.bounds[1][2] for m in (white, black, blue)), 1), "width", round(white.extents[0], 1))
