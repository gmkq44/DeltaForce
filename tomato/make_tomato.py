"""🍅 番茄按键钥匙扣（配一粒 MX 青轴，按键藏在里面）
红色 PLA（一次打完）：tomato_red_PLA.stl = 番茄身体 + 圆底盖 + 青轴座
绿色 PLA（一次打完）：tomato_green_PLA.stl = 按钮（蒂头中间 + 茎 + 小圈 + 里面的蘑菇帽）+ 五片圆叶子
结构（剖面见 tomato_section.png）：
  - 青轴装在底盖的板上，底盖从番茄底部装进去（底部是圆的，不是平的）
  - 按钮从番茄里面往上穿出顶孔；里面的蘑菇帽比顶孔大，卡在番茄壳的 45° 内顶上 → 钥匙圈拉不出来，青轴不受拉力
  - 五片叶子粘在番茄顶上，盖住按钮四周的缝
  - 青轴的热插拔座要拔掉（只留轴本身）
"""
import os, numpy as np, trimesh
from skimage import measure
from shapely.geometry import box, Point, Polygon
from shapely.ops import unary_union
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__))
T = trimesh.transformations
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
def prism(p, z0, z1):
    m = trimesh.creation.extrude_polygon(p, z1 - z0); m.apply_translation([0, 0, z0]); return m

A, C, ZC = 18.5, 16.8, 17.0      # 番茄：横半径、竖半径、中心高
WALL = 2.0
ZT = 30.4                        # 顶面稍微压平（放叶子）
ZS = 6.1                         # 底盖分开的高度（很低，缝几乎看不到）
BORE = 12.8                      # 底部开口半径（装青轴座）
HOLE = 5.0                       # 顶孔半径
ZR = 32.9                        # 里面 45° 内顶：z = ZR - r
CLR = 0.4
ZP = 11.2                        # 青轴板面高度（板厚 1.5）
STEM_TOP = ZP + 11.6             # 22.8
MB = STEM_TOP - 0.8              # 蘑菇帽底面 22.0（底下有 0.8 深的十字定位槽）
RM = 9.0                         # 蘑菇帽半径
BTN_R = 4.6
RES = 0.25

def grid(x0, x1, z0, z1):
    xs = np.arange(x0, x1, RES); zs = np.arange(z0, z1, RES)
    X, Y, Z = np.meshgrid(xs, xs, zs, indexing="ij"); return xs, zs, X, Y, Z

def mc(f, xs, zs):
    f = np.pad(f, 1, constant_values=1.0)
    v, fa, _, _ = measure.marching_cubes(f, 0, spacing=(RES,) * 3)
    v += [xs[0] - RES, xs[0] - RES, zs[0] - RES]
    m = trimesh.Trimesh(v, fa); m.merge_vertices(); m.update_faces(m.nondegenerate_faces())
    if m.volume < 0: m.invert()
    return m

def ell(X, Y, Z, a, c, lobes=0.012):
    r = np.hypot(X, Y); th = np.arctan2(Y, X)
    aa = a * (1 - lobes * np.cos(6 * th) * np.clip(r / a, 0, 1))
    return (np.sqrt((r / aa) ** 2 + ((Z - ZC) / c) ** 2) - 1) * min(a, c), r

def simplify(m, tol):
    import manifold3d as mf
    M = mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32))).simplify(tol)
    t = M.to_mesh(); return trimesh.Trimesh(np.asarray(t.vert_properties)[:, :3], np.asarray(t.tri_verts))

def body_and_cap():
    xs, zs, X, Y, Z = grid(-20, 20, -0.5, 32)
    fo, r = ell(X, Y, Z, A, C)
    fo = np.maximum(fo, Z - ZT)
    fi, _ = ell(X, Y, Z, A - WALL, C - WALL, lobes=0.0)
    cav = np.maximum(fi, Z - (ZR - r))                               # 里面空腔，顶是 45°
    cav = np.minimum(cav, np.maximum(r - BORE, Z - (ZP + 0.4)))      # 底部直孔（装底盖）
    cav = np.minimum(cav, r - HOLE)                                  # 顶孔
    body_f = np.maximum.reduce([fo, -cav, ZS - Z])
    cap_f = np.maximum(fo, Z - ZS)                                   # 底盖：完全圆的一块（倒过来打，平面贴床）
    body = mc(body_f, xs, zs); cap = mc(cap_f, xs, zs)
    cap = D(cap, prism(box(-7.1, -7.1, 7.1, 7.1), 2.6, ZS + 1))      # 让开青轴的脚
    # 青轴座：圆筒 + 顶上 1.5 mm 板（14×14 孔），塞进番茄底部的直孔里
    hold = prism(Point(0, 0).buffer(BORE - 0.25, 96), ZS, ZP)
    hold = D(hold, prism(box(-7, -7, 7, 7), ZP - 1.5 - 0.01, ZP + 1))
    hold = D(hold, prism(box(-7.9, -7.9, 7.9, 7.9), ZP - 1.5 - 3.0, ZP - 1.5))
    hold = D(hold, prism(box(-7.1, -7.1, 7.1, 7.1), ZS - 1, ZP - 4.5 + 0.01))
    return body, cap, hold

def button():
    # 蘑菇帽：上面 45°（贴着番茄内顶），下面平，底下十字定位槽
    prof = np.array([[0, MB], [RM, MB], [RM, ZR - CLR - RM], [BTN_R, ZR - CLR - BTN_R], [0, ZR - CLR - BTN_R]])
    mush = trimesh.creation.revolve(prof, sections=96)
    col = trimesh.creation.cylinder(radius=BTN_R, height=ZT + 2.0 - (ZR - CLR - BTN_R) + 0.4, sections=64)
    col.apply_translation([0, 0, (ZR - CLR - BTN_R + ZT + 2.4) / 2 - 0.2])
    top = trimesh.creation.icosphere(subdivisions=3, radius=1.0); top.apply_scale([BTN_R, BTN_R, 1.2]); top.apply_translation([0, 0, ZT + 2.2])
    stem = trimesh.creation.capsule(height=3.0, radius=1.9, count=[24, 12]); stem.apply_translation([0, 0, ZT + 5.0])
    loop = trimesh.creation.torus(major_radius=2.6, minor_radius=1.0, major_sections=48, minor_sections=16)
    loop.apply_transform(T.rotation_matrix(np.pi / 2, [1, 0, 0])); loop.apply_translation([0, 0, ZT + 9.2])
    m = U([mush, col, top, stem, loop])
    cross = box(-2.08, -0.68, 2.08, 0.68).union(box(-0.68, -2.08, 0.68, 2.08))
    return D(m, prism(cross, MB - 1, MB + 0.8))

def leaves():
    """五片圆胖叶子：扁椭球（底平），中间一圈，平底贴在番茄顶上"""
    xs = np.arange(-13, 13, 0.15); zs = np.arange(ZT - 0.3, ZT + 2.6, 0.15)
    X, Y, Z = np.meshgrid(xs, xs, zs, indexing="ij"); f = None
    def smin(a, b, k=1.2):
        h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
    for k in range(6):
        if k < 5:
            ang = np.radians(90 + 72 * k); u = X * np.cos(ang) + Y * np.sin(ang) - 6.3; v = -X * np.sin(ang) + Y * np.cos(ang)
            e = (np.sqrt((u / 5.4) ** 2 + (v / 3.7) ** 2 + ((Z - ZT) / 1.9) ** 2) - 1) * 1.9
        else:
            e = (np.sqrt((np.hypot(X, Y) / 6.8) ** 2 + ((Z - ZT) / 2.2) ** 2) - 1) * 2.2
        f = e if f is None else smin(f, e)
    f = np.maximum.reduce([f, ZT - Z, HOLE + 0.0 - np.hypot(X, Y)])
    f = np.pad(f, 1, constant_values=1.0)
    v, fa, _, _ = measure.marching_cubes(f, 0, spacing=(0.15,) * 3)
    v += [xs[0] - 0.15, xs[0] - 0.15, zs[0] - 0.15]
    m = trimesh.Trimesh(v, fa); m.merge_vertices(); m.update_faces(m.nondegenerate_faces())
    if m.volume < 0: m.invert()
    return trimesh.intersections.slice_mesh_plane(m, [0, 0, 1], [0, 0, ZT], cap=True)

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

if __name__ == "__main__":
    body, cap, hold = body_and_cap(); btn = button(); lv = leaves()
    body = simplify(body, 0.07); cap = simplify(cap, 0.08); btn = simplify(btn, 0.03); lv = simplify(lv, 0.03)
    for nm, dz in (("rest", 0), ("pressed", -4.0)):
        b2 = btn.copy(); b2.apply_translation([0, 0, dz])
        for o, on in ((body, "body"), (cap, "cap"), (hold, "holder"), (lv, "leaves")):
            i = trimesh.boolean.intersection([o, b2], engine="manifold"); v = i.volume if len(i.faces) else 0
            print(nm, "button∩" + on, round(v, 2))
    b3 = btn.copy(); b3.apply_translation([0, 0, 0.6]); i = trimesh.boolean.intersection([body, b3], engine="manifold")
    print("pull up 0.6 → mushroom hits roof (want > 0):", round(i.volume, 2) if len(i.faces) else 0)
    for x, y, n in ((body, cap, "body∩cap"), (body, hold, "body∩holder"), (cap, hold, "cap∩holder")):
        i = trimesh.boolean.intersection([x, y], engine="manifold"); print(n, round(i.volume, 2) if len(i.faces) else 0)
    parts = {"body": drop(body), "cap": flip(cap), "holder": flip(hold), "button": drop(btn), "leaves": drop(lv)}
    for k, m in parts.items(): print(k, m.is_watertight, m.extents.round(1), "overhang", overhang(m))
    col = parts["cap"].copy(); h2 = parts["holder"].copy()
    col.apply_translation([-(col.bounds[0][0] + col.bounds[1][0]) / 2, -col.bounds[0][1], 0])
    h2.apply_translation([-(h2.bounds[0][0] + h2.bounds[1][0]) / 2, -h2.bounds[1][1] - 4.0, 0])
    red = plate([parts["body"], trimesh.util.concatenate([col, h2])]); green = plate([parts["button"], parts["leaves"]])
    for nm, m in (("tomato_red_PLA", red), ("tomato_green_PLA", green)):
        p = os.path.join(HERE, nm + ".stl"); m.export(p); print(nm, m.extents.round(1), os.path.getsize(p) // 1024, "KB")
    out = os.environ.get("OUT")
    if out:
        for k, m in (("body", body), ("cap", cap), ("hold", hold), ("btn", btn), ("leaves", lv)): m.export(os.path.join(out, f"tp_{k}.stl"))
