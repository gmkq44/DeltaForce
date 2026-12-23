"""番茄按键钥匙扣 · 外观概念（按绿色的蒂头 → 哒）"""
import numpy as np, trimesh, os
from skimage import measure
S = os.environ.get("OUT", ".")
T = trimesh.transformations
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
def sph(r, c, n=3): m = trimesh.creation.icosphere(subdivisions=n, radius=r); m.apply_translation(c); return m
def mc(f, o, res):
    f = np.pad(f, 1, constant_values=1.0); v, fa, _, _ = measure.marching_cubes(f, 0, spacing=(res,) * 3)
    m = trimesh.Trimesh(v + o - res, fa); m.merge_vertices(); return m if m.volume > 0 else m.invert() or m
res = 0.35
xs = np.arange(-22, 22, res); zs = np.arange(-1, 38, res)
X, Y, Z = np.meshgrid(xs, xs, zs, indexing="ij")
r = np.hypot(X, Y); th = np.arctan2(Y, X)
# 番茄：扁圆 + 6 道浅浅的瓣 + 顶上凹一点
R = 18.5 * (1 - 0.012 * np.cos(6 * th) * np.clip(r / 18.5, 0, 1))   # 更圆：瓣很浅
zc = 17.0
f = np.sqrt((r / R) ** 2 + ((Z - zc) / 16.8) ** 2) - 1 + 0.05 * np.exp(-(r / 5.0) ** 2) * (Z > zc)
tom = mc(f, np.array([xs[0], xs[0], zs[0]]), res)
tom = trimesh.intersections.slice_mesh_plane(tom, [0, 0, 1], [0, 0, 1.6], cap=True)
# 绿：五片尖叶子的蒂 + 小茎（这就是按键）
def leaf(a):
    pts = np.array([[0, -2.2], [6, -1.6], [11, 0], [6, 1.6], [0, 2.2]])
    from shapely.geometry import Polygon
    m = trimesh.creation.extrude_polygon(Polygon(pts).buffer(0.6), 1.4)
    m.apply_transform(T.rotation_matrix(-0.32, [0, 1, 0])); m.apply_transform(T.rotation_matrix(a, [0, 0, 1])); m.apply_translation([0, 0, 32.6]); return m
cal = [leaf(a) for a in np.linspace(0, 2 * np.pi, 5, endpoint=False) + 0.3]
cal.append(trimesh.creation.cylinder(radius=4.2, height=2.0, sections=48)); cal[-1].apply_translation([0, 0, 33.6])
stem = trimesh.creation.cylinder(radius=1.6, height=6.0, sections=32); stem.apply_transform(T.rotation_matrix(0.25, [1, 0, 0])); stem.apply_translation([0, 0.6, 37.0])
cal.append(stem)
green = U(cal)
# 茎顶一个小圈穿钥匙圈（蒂头下面有暗扣卡住，拉不出来）
loop = trimesh.creation.torus(major_radius=2.6, minor_radius=0.95, major_sections=48, minor_sections=16)
loop.apply_transform(T.rotation_matrix(np.pi / 2, [1, 0, 0])); loop.apply_translation([0, 1.3, 41.6])
green2 = loop
# 黑：眼睛 + 微笑；粉：腮红
def ys(x, z, inset=0.35):
    t = 1 - ((z - zc) / 16.8) ** 2
    return -(np.sqrt(max(t, 0)) * 18.6) ** 1 * np.sqrt(max(1 - (x / 18.6) ** 2 / max(t, 1e-3), 0)) + inset
blk = [sph(2.3, [-5.6, ys(-5.6, 20.0, 0.9), 20.0]), sph(2.3, [5.6, ys(5.6, 20.0, 0.9), 20.0])]
for a in np.linspace(-0.9, 0.9, 7):
    x = 3.0 * np.sin(a); z = 16.4 - 1.4 * np.cos(a); blk.append(sph(0.65, [x, ys(x, z, 0.25), z], 2))
black = U(blk)
pink = U([sph(2.6, [-9.8, ys(-9.8, 17.0, 1.5), 17.0]), sph(2.6, [9.8, ys(9.8, 17.0, 1.5), 17.0])])
shine = U([sph(0.8, [-4.9, ys(-4.9, 20.9, -1.0) , 20.9], 2), sph(0.8, [6.3, ys(6.3, 20.9, -1.0), 20.9], 2)])
shine.export(os.path.join(S, 'tm_white.stl'))
for nm, m in (("red", tom), ("green", U([green, green2])), ("black", black), ("pink", pink)): m.export(os.path.join(S, f"tm_{nm}.stl"))
print("size", tom.extents.round(1), "top", round(green.bounds[1][2], 1))
