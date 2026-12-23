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
tom = trimesh.intersections.slice_mesh_plane(tom, [0, 0, 1], [0, 0, zc - 16.8 * np.sqrt(0.5)], cap=True)   # 平底（45° 处切平，不用支撑，也可以站在桌上）
# 绿：五片尖叶子的蒂 + 小茎（这就是按键）
def top_z(rho): return zc + 16.8 * np.sqrt(max(1 - (rho / 18.5) ** 2, 0)) - 0.05 * 16.8 * np.exp(-(rho / 5.0) ** 2) * 0.9
def leaf(a, rho=6.2):
    """圆圆胖胖的叶子：扁椭球，贴着番茄顶面往下垂"""
    m = trimesh.creation.icosphere(subdivisions=3, radius=1.0); m.apply_scale([6.0, 3.6, 1.3])
    slope = (top_z(rho + 0.5) - top_z(rho - 0.5))
    m.apply_transform(T.rotation_matrix(-np.arctan(slope), [0, 1, 0]))
    m.apply_translation([rho, 0, top_z(rho) + 0.35]); m.apply_transform(T.rotation_matrix(a, [0, 0, 1])); return m
cal = [leaf(a) for a in np.linspace(0, 2 * np.pi, 5, endpoint=False) + np.pi / 2]
c0 = trimesh.creation.icosphere(subdivisions=3, radius=1.0); c0.apply_scale([4.2, 4.2, 2.0]); c0.apply_translation([0, 0, top_z(0) + 0.6]); cal.append(c0)
stem = trimesh.creation.capsule(height=3.0, radius=1.9, count=[24, 12]); stem.apply_translation([0, 0, top_z(0) + 3.4]); cal.append(stem)
green = U(cal)
# 茎顶一个小圈穿钥匙圈（蒂头下面有暗扣卡住，拉不出来）
loop = trimesh.creation.torus(major_radius=2.6, minor_radius=0.95, major_sections=48, minor_sections=16)
loop.apply_transform(T.rotation_matrix(np.pi / 2, [1, 0, 0])); loop.apply_translation([0, 0, top_z(0) + 7.6])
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
