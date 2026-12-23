"""☁️ 圆鼓鼓的隐藏按键云朵钥匙扣（配一粒 MX 青轴）
  cloud3_base_PLA.stl    底座：一圈小台 + 中间藏轴的方塔，左边耳朵穿钥匙圈（正着打）
  cloud3_dome_PLA.stl    云朵：一团一团圆鼓鼓的，带笑脸；整朵云就是按键（正着打，不用支撑）
  cloud3_insert_PLA.stl  小插件：十字孔接青轴，压进云朵肚子里的方孔（倒着打）
云朵罩在底座外面上下滑，按下去 3.9 mm → 轴「哒」；看不到按键，也没有缝。
"""
import os, numpy as np, trimesh
from skimage import measure
from shapely.geometry import box, Point, LineString
from shapely.ops import unary_union
from make_switch_keychain import prism, U, D, HOLE, PLATE, CLIP_W, POCKET, FLOOR, DEPTH, X_L, X_W, X_D, STEM_OD
HERE = os.path.dirname(os.path.abspath(__file__))
PUFFS = [(0, 0, 15.0), (-16, -4, 9.5), (16, -4, 9.5), (-8.5, 11, 8.5), (9.5, 11.5, 8.0), (-23, -7, 5.5), (23, -7, 5.5), (-8, -8, 9.0), (8, -8, 9.0)]
K = 2.5                          # 云团之间圆滑连接
H = FLOOR + DEPTH + PLATE        # 板面 14.1
LB = 8.0                         # 底座直墙高度
ZB = 4.4                         # 云朵下沿（静止）
TRAVEL = 3.9
ZC = 18.0                        # 云团球心高度
S = H + 11.6                     # 杆顶 25.7
WALL, CLR = 1.6, 0.3
RES = 0.3
EAR_C = (-32.0, -7.0)

def smin(a, b, k=K):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)

def grid():
    xs = np.arange(-38, 38, RES); ys = np.arange(-22, 26, RES); zs = np.arange(-1, 36, RES)
    return xs, ys, zs, np.meshgrid(xs, ys, zs, indexing="ij")

def fields():
    xs, ys, zs, (X, Y, Z) = grid()
    d2 = None; o = None
    for cx, cy, r in PUFFS:
        dxy = np.hypot(X - cx, Y - cy)
        a2 = dxy - r; a3 = np.sqrt(dxy ** 2 + np.maximum(Z - ZC, 0) ** 2) - r
        d2 = a2 if d2 is None else smin(d2, a2); o = a3 if o is None else smin(o, a3)
    return xs, ys, zs, X, Y, Z, d2, o

def mc(field, xs, ys, zs):
    field = np.pad(field, 1, constant_values=1.0)
    v, f, _, _ = measure.marching_cubes(field, 0.0, spacing=(RES, RES, RES))
    v += [xs[0] - RES, ys[0] - RES, zs[0] - RES]
    m = trimesh.Trimesh(v, f, process=True); m.merge_vertices(); m.update_faces(m.nondegenerate_faces())
    if m.volume < 0: m.invert()
    return m

def slim(m, target):
    if len(m.faces) > target:
        m2 = m.simplify_quadric_decimation(face_count=target)
        if m2.is_volume: return m2
    return m

def cut_below(m, z):
    """在 z 处平切，切口补平（边缘干净）"""
    return trimesh.intersections.slice_mesh_plane(m, [0, 0, 1], [0, 0, z], cap=True)

def rsq(w): return box(-w / 2, -w / 2, w / 2, w / 2).buffer(-1.0).buffer(1.0, quad_segs=6)

def build():
    xs, ys, zs, X, Y, Z, d2, o = fields()
    # ---- 底座 ----
    dB = d2 + WALL + CLR                                     # 底座外形 = 云朵内缩 1.9
    b = np.maximum.reduce([dB, (Z - LB + dB) / np.sqrt(2), Z - H])  # 直墙 + 45° 斜顶 + 底边小倒角
    base = cut_below(mc(b, xs, ys, zs), 0.0)
    base = U([base, prism(rsq(POCKET + 4.0), 0, H)])         # 中间方塔
    ear = Point(EAR_C).buffer(4.2, 40).union(box(EAR_C[0], EAR_C[1] - 4.2, -24, EAR_C[1] + 4.2))
    base = U([base, D(prism(ear, 0, 3.0), prism(Point(EAR_C).buffer(2.2, 32), -1, 5))])
    zt = H
    base = D(base, prism(box(-HOLE / 2, -HOLE / 2, HOLE / 2, HOLE / 2), zt - PLATE - 0.01, zt + 1))
    base = D(base, prism(box(-CLIP_W / 2, -CLIP_W / 2, CLIP_W / 2, CLIP_W / 2), zt - PLATE - 3.0, zt - PLATE))
    k = 4; dz = (POCKET - CLIP_W) / 2
    for i in range(k):
        w = POCKET - (POCKET - CLIP_W) * (i + 1) / k
        base = D(base, prism(box(-w / 2, -w / 2, w / 2, w / 2), zt - PLATE - 3.0 - dz * (k - i) / k, zt - PLATE - 3.0 - dz * (k - i - 1) / k + 0.01))
    base = D(base, prism(box(-POCKET / 2, -POCKET / 2, POCKET / 2, POCKET / 2), FLOOR, zt - PLATE - 3.0 - dz + 0.01))
    base = D(base, prism(Point(0, 0).buffer(3.0, 32), -1, FLOOR + 1))
    # ---- 云朵 ----
    cav = np.maximum(d2 + WALL, Z - np.minimum(LB + TRAVEL + CLR - (d2 + WALL + CLR), H + TRAVEL + CLR))   # 里面空腔：贴着底座斜顶、上移 4.2（也是 45°）
    dome_f = np.maximum(o, -cav)
    dome = cut_below(mc(dome_f, xs, ys, zs), ZB)
    # 中间：让开方塔 + 插件方孔 + 45° 顶 + 10 mm 小桥
    T = POCKET + 4.0 + 2 * CLR; SK = 18.2
    cut = [prism(rsq(T), ZB - 1, H + TRAVEL + 1.6)]
    n = 6
    for i in range(n):
        w = T - (T - SK) * (i + 1) / n
        cut.append(prism(rsq(w), H + TRAVEL + 1.6 + 2.0 * i / n - 0.01, H + TRAVEL + 1.6 + 2.0 * (i + 1) / n))
    z0 = H + TRAVEL + 3.6
    cut.append(prism(rsq(SK), z0 - 0.01, S + 1.6))
    for i in range(n):
        w = SK - (SK - 10.0) * (i + 1) / n
        cut.append(prism(rsq(w), S + 1.6 + 4.1 * i / n - 0.01, S + 1.6 + 4.1 * (i + 1) / n))
    dome = D(dome, U(cut))
    # 耳朵经过的小拱门
    dome = D(dome, prism(box(-40, EAR_C[1] - 5.0, -22, EAR_C[1] + 5.0), ZB - 1, ZB + 3.0 + CLR - TRAVEL + TRAVEL))
    # 笑脸（刻在中间那团的顶上，偏前面）
    def surf(x, y):
        i = np.argmin(abs(xs - x)); j = np.argmin(abs(ys - y)); col = dome_f[i, j]; kk = np.where(col < 0)[0]; return zs[kk.max()]
    feats = [Point(-4.6, -3.0).buffer(1.5, 24), Point(4.6, -3.0).buffer(1.5, 24), Point(-8.2, -5.4).buffer(1.3, 24), Point(8.2, -5.4).buffer(1.3, 24)]
    for p in feats:
        c = p.centroid; zt_ = surf(c.x, c.y); dome = D(dome, prism(p, zt_ - 0.7, zt_ + 3))
    sm = LineString([(2.2 * np.cos(t), -5.8 + 2.2 * np.sin(t)) for t in np.linspace(np.pi * 1.1, np.pi * 1.9, 16)]).buffer(0.55, cap_style=1)
    zs_ = min(surf(-2.0, -6.6), surf(0, -8.0)); dome = D(dome, prism(sm, zs_ - 0.6, zs_ + 4))
    # ---- 插件（装好的位置） ----
    ins = U([prism(rsq(18.0), S - 4.0, S + 1.6)])
    ins = D(ins, prism(rsq(16.4), S - 5, S))
    stem = prism(Point(0, 0).buffer(STEM_OD / 2, 48), S - X_D, S + 0.01)
    cross = prism(box(-X_L / 2, -X_W / 2, X_L / 2, X_W / 2).union(box(-X_W / 2, -X_L / 2, X_W / 2, X_L / 2)), S - X_D - 1, S)
    ins = U([ins, D(stem, cross)])
    return base, dome, ins

def mf_simplify(m, tol=0.08):
    import manifold3d as mf
    M = mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32))).simplify(tol)
    t = M.to_mesh(); return trimesh.Trimesh(np.asarray(t.vert_properties)[:, :3], np.asarray(t.tri_verts))

def overhang(m):
    nn = m.face_normals; c = m.triangles_center
    return round(m.area_faces[(nn[:, 2] < -0.72) & (c[:, 2] > m.bounds[0][2] + 0.3)].sum(), 1)

if __name__ == "__main__":
    base, dome, ins = build()
    for nm, dzz in (("rest", 0), ("pressed", -TRAVEL)):
        for a, an in ((dome, "dome"), (ins, "insert")):
            t = a.copy(); t.apply_translation([0, 0, dzz]); i = trimesh.boolean.intersection([base, t], engine="manifold")
            print(nm, "base∩" + an, round(i.volume, 2) if len(i.faces) else 0)
    i = trimesh.boolean.intersection([dome, ins], engine="manifold"); print("dome∩insert", round(i.volume, 2) if len(i.faces) else 0)
    ip = ins.copy(); ip.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])); ip.apply_translation([0, 0, -ip.bounds[0][2]])
    dp = dome.copy(); dp.apply_translation([0, 0, -dp.bounds[0][2]])
    base = mf_simplify(base); dp = mf_simplify(dp)
    for nm, m in (("cloud3_base_PLA", base), ("cloud3_dome_PLA", dp), ("cloud3_insert_PLA", ip)):
        p = os.path.join(HERE, nm + ".stl"); m.export(p)
        print(nm, m.is_watertight, m.extents.round(1), "overhang", overhang(m), os.path.getsize(p) // 1024, "KB")
    print("height", round(dome.bounds[1][2], 1))
    out = os.environ.get("OUT")
    if out:
        base.export(os.path.join(out, "c3_base.stl")); dome.export(os.path.join(out, "c3_dome.stl")); ins.export(os.path.join(out, "c3_ins.stl"))
        t = dome.copy(); t.apply_translation([0, 0, -TRAVEL]); t.export(os.path.join(out, "c3_dome_p.stl"))
