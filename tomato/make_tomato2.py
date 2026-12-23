"""🍅 番茄按键钥匙扣 v2：所有接口都藏在绿色蒂头下面，番茄底部完全没有缝
红色 PLA（一次打完）tomato2_red_PLA.stl ：番茄（倒过来打）+ 青轴座
绿色 PLA（一次打完）tomato2_green_PLA.stl：蒂头（圆盘 + 五片圆叶，扭一下卡住）+ 按钮（茎 + 小圈 + 里面的蘑菇帽）
组装（全部从顶上装）：青轴座+青轴 → 按钮 → 蒂头对准 3 个缺口压下去、顺时针扭 60° 卡住
拉钥匙圈：茎 → 蘑菇帽 → 顶住蒂头圆盘 → 3 个卡榫 → 番茄身体；青轴不受力
"""
import os, numpy as np, trimesh
from skimage import measure
from shapely.geometry import box, Point
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__))
T = trimesh.transformations
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
def prism(p, z0, z1):
    m = trimesh.creation.extrude_polygon(p, z1 - z0); m.apply_translation([0, 0, z0]); return m
def sector(r0, r1, a0, a1, n=24):
    t = np.radians(np.linspace(a0, a1, n))
    from shapely.geometry import Polygon
    return Polygon(np.vstack([np.column_stack([r1 * np.cos(t), r1 * np.sin(t)]), np.column_stack([r0 * np.cos(t[::-1]), r0 * np.sin(t[::-1])])]))

A, C, ZC = 18.5, 16.8, 17.0
ZT = 29.3                   # 顶口高度：番茄圆弧在 r=12.5 的位置（顶上不再压平，红绿交界是连续的圆弧）
OPEN = 12.5                 # 顶部大开口（蒂头圆盘装进去）
DISK_R, DISK_T = 12.25, 3.0
HB = 12.3                   # 青轴座的孔
LUG_A = (0, 120, 240)
RM, FT = 9.0, 1.5           # 蘑菇帽半径、厚
FLANGE_TOP = ZT - DISK_T - 0.2
MB = FLANGE_TOP - FT        # 蘑菇帽底 23.35
REC = 0.5                   # 底下十字定位槽深
S = MB + REC                # 杆顶
ZP = S - 11.6               # 板面
BTN_R = 4.6; HOLE = 5.0
RES = 0.25

def mc(f, o, res):
    f = np.pad(f, 1, constant_values=1.0); v, fa, _, _ = measure.marching_cubes(f, 0, spacing=(res,) * 3)
    m = trimesh.Trimesh(v + o - res, fa); m.merge_vertices(); m.update_faces(m.nondegenerate_faces())
    if not m.is_watertight: m.fill_holes(); m.fix_normals()
    if m.volume < 0: m.invert()
    return m
def simplify(m, tol):
    import manifold3d as mf
    M = mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32))).simplify(tol)
    t = M.to_mesh(); return trimesh.Trimesh(np.asarray(t.vert_properties)[:, :3], np.asarray(t.tri_verts))

def body():
    xs = np.arange(-20, 20, RES); zs = np.arange(-0.6, 31, RES)
    X, Y, Z = np.meshgrid(xs, xs, zs, indexing="ij"); r = np.hypot(X, Y); th = np.arctan2(Y, X)
    aa = A * (1 - 0.012 * np.cos(6 * th) * np.clip(r / A, 0, 1))
    fo = np.maximum.reduce([(np.sqrt((r / aa) ** 2 + ((Z - ZC) / C) ** 2) - 1) * min(A, C), 0.8 - Z, Z - (ZT + 0.35)])   # 最底下 Ø10 小平底（挂着看不到）
    cav = np.maximum(r - OPEN, (ZT - DISK_T - 0.3) - Z)                       # 蒂头圆盘的位置
    cav = np.minimum(cav, np.maximum(r - HB, 8.0 - Z))                         # 青轴座的直孔
    cav = np.minimum(cav, np.maximum.reduce([r - (10.0 + (Z - 5.7)), 5.0 - Z, Z - 8.2]))       # 下面 45° 收 + 平底
    cav = np.minimum(cav, np.maximum(r - 6.0, 3.6 - Z))                        # 青轴脚
    m = mc(np.maximum(fo, -cav), np.array([xs[0], xs[0], zs[0]]), RES)
    lugs = [prism(sector(OPEN - 0.8, OPEN + 0.3, a - 10, a + 10), ZT - 1.9, ZT - 1.1) for a in LUG_A]
    return U([m] + lugs)

def holder():
    h = prism(Point(0, 0).buffer(HB - 0.15, 96), 8.0, ZP)
    h = D(h, prism(box(-7, -7, 7, 7), ZP - 1.5 - 0.01, ZP + 1))
    h = D(h, prism(box(-7.9, -7.9, 7.9, 7.9), 7.0, ZP - 1.5))
    return h

def calyx():
    z0 = ZT - DISK_T
    d = prism(Point(0, 0).buffer(DISK_R, 128), z0, ZT + 0.01)
    d = D(d, prism(Point(0, 0).buffer(DISK_R + 1, 128).difference(Point(0, 0).buffer(OPEN - 1.0, 128)), ZT - 2.0, ZT - 1.0))   # 扭转槽
    for a in LUG_A: d = D(d, prism(sector(OPEN - 1.05, DISK_R + 1, a - 13, a + 13), z0 - 1, ZT - 1.0))                         # 入口缺口
    # 上面：接着番茄的圆弧做成圆顶（同一个曲面，红绿交界不会有台阶），五片圆胖叶子贴在圆顶上
    xs = np.arange(-13.5, 13.5, 0.15); zs = np.arange(ZT - 1.2, ZC + C + 4.6, 0.15)
    X, Y, Z = np.meshgrid(xs, xs, zs, indexing="ij"); r = np.hypot(X, Y); th = np.arctan2(Y, X)
    aa = A * (1 - 0.012 * np.cos(6 * th) * np.clip(r / A, 0, 1))
    dome = (np.sqrt((r / aa) ** 2 + ((Z - ZC) / C) ** 2) - 1) * min(A, C)
    sz = lambda rr: ZC + C * np.sqrt(np.clip(1 - (rr / A) ** 2, 0, 1))          # 圆顶表面高度
    def smin(a, b, k=1.0):
        h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
    f = dome
    for k in range(5):
        ang = np.radians(90 + 72 * k); u = X * np.cos(ang) + Y * np.sin(ang) - 6.6; v = -X * np.sin(ang) + Y * np.cos(ang)
        zz = sz(6.6) + 0.5 + (u) * (-0.30)                                                # 叶子顺着圆顶往下斜
        f = smin(f, (np.sqrt((u / 5.2) ** 2 + (v / 3.9) ** 2 + ((Z - zz) / 2.5) ** 2) - 1) * 2.5, k=0.6)   # 叶子加厚、更鼓
    f = smin(f, (np.sqrt((r / 6.4) ** 2 + ((Z - sz(0) - 0.6) / 2.6) ** 2) - 1) * 2.6, k=0.6)
    f = np.maximum.reduce([f, r - DISK_R, ZT - 1.0 - Z])
    lv = mc(f, np.array([xs[0], xs[0], zs[0]]), 0.15)
    m = U([d, lv])
    return D(m, prism(Point(0, 0).buffer(HOLE, 64), z0 - 1, ZT + 20))

def button():
    prof = np.array([[0, MB], [RM, MB], [RM, MB + FT], [0, MB + FT]])
    fl = trimesh.creation.revolve(prof, sections=96)
    top_z = ZC + C + 3.0
    col = prism(Point(0, 0).buffer(BTN_R, 64), MB + FT - 0.01, top_z)
    dome = trimesh.creation.icosphere(subdivisions=3, radius=1.0); dome.apply_scale([BTN_R, BTN_R, 1.2]); dome.apply_translation([0, 0, top_z])
    stem = trimesh.creation.capsule(height=3.0, radius=1.9, count=[24, 12]); stem.apply_translation([0, 0, top_z + 2.8])
    loop = trimesh.creation.torus(major_radius=2.6, minor_radius=1.0, major_sections=48, minor_sections=16)
    loop.apply_transform(T.rotation_matrix(np.pi / 2, [1, 0, 0])); loop.apply_translation([0, 0, top_z + 7.0])
    m = U([fl, col, dome, stem, loop])
    cross = box(-2.08, -0.68, 2.08, 0.68).union(box(-0.68, -2.08, 0.68, 2.08))
    return D(m, prism(cross, MB - 1, MB + REC))

def turn(m, deg):
    m = m.copy(); m.apply_transform(T.rotation_matrix(np.radians(deg), [0, 0, 1])); return m
def overhang(m):
    nn = m.face_normals; c = m.triangles_center
    return round(m.area_faces[(nn[:, 2] < -0.72) & (c[:, 2] > m.bounds[0][2] + 0.3)].sum(), 1)
def flip(m):
    m = m.copy(); m.apply_transform(T.rotation_matrix(np.pi, [1, 0, 0])); m.apply_translation([0, 0, -m.bounds[0][2]]); return m
def drop(m):
    m = m.copy(); m.apply_translation([0, 0, -m.bounds[0][2]]); return m
def plate(parts, gap=4.0):
    out = []; x = 0
    for m in parts:
        m = m.copy(); b = m.bounds; m.apply_translation([x - b[0][0], -(b[0][1] + b[1][1]) / 2, 0]); x += m.extents[0] + gap; out.append(m)
    P = trimesh.util.concatenate(out); P.apply_translation([-(P.bounds[0][0] + P.bounds[1][0]) / 2, 0, 0]); return P
def vol(a, b):
    i = trimesh.boolean.intersection([a, b], engine="manifold"); return round(i.volume, 2) if len(i.faces) else 0

if __name__ == "__main__":
    print("ZP", round(ZP, 2), "switch bottom", round(ZP - 5, 2), "pins", round(ZP - 8.3, 2), "housing top", round(ZP + 6.6, 2))
    b = body(); b = next(x for x in (simplify(b, t) for t in (0.06, 0.05, 0.07, 0.04, 0.08, 0.03)) if x.is_volume); h = holder(); cx = simplify(calyx(), 0.06); bt = button()
    cl = turn(cx, 60)                                   # 扭好锁住的位置
    print("calyx(锁好)∩body", vol(cl, b), " calyx(入口位置)∩body", vol(cx, b), " holder∩body", vol(h, b))
    for nm, dz in (("rest", 0), ("pressed", -4.0)):
        bb = bt.copy(); bb.apply_translation([0, 0, dz])
        print(nm, "button∩body", vol(bb, b), "∩holder", vol(bb, h), "∩calyx", vol(bb, cl))
    bb = bt.copy(); bb.apply_translation([0, 0, 0.4]); print("button lifted 0.4 hits calyx (want >0):", vol(bb, cl))
    cu = cl.copy(); cu.apply_translation([0, 0, 0.3]); print("calyx locked, lifted 0.3 hits lugs (want >0):", vol(cu, b))
    parts = {"body": drop(b), "holder": flip(h), "calyx": drop(cx), "button": drop(bt)}
    for k, m in parts.items(): print(k, m.is_watertight, m.extents.round(1), "overhang", overhang(m))
    red = plate([parts["body"], parts["holder"]]); green = plate([parts["calyx"], parts["button"]])
    for nm, m in (("tomato2_red_PLA", red), ("tomato2_green_PLA", green)):
        p = os.path.join(HERE, nm + ".stl"); m.export(p); print(nm, m.extents.round(1), os.path.getsize(p) // 1024, "KB")
    out = os.environ.get("OUT")
    if out:
        for k, m in (("body", b), ("hold", h), ("calyx", cl), ("btn", bt)): m.export(os.path.join(out, f"t2_{k}.stl"))
