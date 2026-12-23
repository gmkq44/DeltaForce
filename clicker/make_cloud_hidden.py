"""☁️ 隐藏按键的小云朵钥匙扣（配一粒 MX 青轴，按键完全看不到）
  cloud2_base_PLA.stl  下半：云朵底座，轴藏在里面；左边小耳朵穿钥匙圈
  cloud2_top_PLA.stl   上半：整朵云的上半身（带笑脸），罩在底座上 —— 整朵云就是按键
结构：上半的裙边套在底座内缩的墙外面（间隙 0.3 mm）上下滑动；
      中间那道 3.9 mm 的凹线 = 行程，按下去凹线合起来，同时轴「哒」一声。
      上半里面是大空腔，像小音箱，声音会比较响。
"""
import os, numpy as np, trimesh
from shapely.geometry import box, Point, LineString
from shapely.ops import unary_union
from make_switch_keychain import prism, U, D, HOLE, PLATE, CLIP_W, POCKET, FLOOR, DEPTH, X_L, X_W, X_D, STEM_OD
HERE = os.path.dirname(os.path.abspath(__file__))
H = FLOOR + DEPTH + PLATE        # 板面高度 14.1
LEDGE = 4.0                      # 底座外缘高度
TRAVEL = 3.9                     # 上半能按下去的距离（比轴的 4 mm 少一点 → 由云朵顶住，不压坏轴）
WALL, CLR = 1.6, 0.3
STEM_TOP = 11.6                  # MX 杆顶在板面上 11.6 mm
TOP_T, CH = 1.6, 4.0             # 顶厚、顶边 45° 大倒角（看起来比较圆、比较蓬）
EAR_C = (-30.5, -6.0)

def outline():
    puffs = [((0, 0), 15.0), ((-16, -4), 9.5), ((16, -4), 9.5), ((-8.5, 11), 8.5), ((9.5, 11.5), 8.0), ((-23, -7), 5.5), ((23, -7), 5.5)]
    return unary_union([Point(c).buffer(r, 28) for c, r in puffs] + [box(-23, -12.5, 23, -5)]).buffer(1.5, 12).buffer(-1.5, 12).simplify(0.04)

def steps(poly, z0, z1, d, n=4, grow=False):
    """z0→z1 之间外形内缩 d（45°），分 n 层"""
    ms = []
    for i in range(n):
        f = (i + 1) / n if not grow else (n - i) / n
        ms.append(prism(poly.buffer(-d * f, join_style=1, quad_segs=4).simplify(0.05), z0 + (z1 - z0) * i / n - 0.001, z0 + (z1 - z0) * (i + 1) / n))
    return ms

def base():
    O = outline()
    ear = Point(EAR_C).buffer(4.5, 32).union(box(EAR_C[0], EAR_C[1] - 4.5, -24, EAR_C[1] + 4.5))
    lower = O.union(ear)
    inset = O.buffer(-(WALL + CLR), join_style=1, quad_segs=4).simplify(0.05)
    ms = steps(lower, 0, 1.5, 1.5, n=4, grow=True) + [prism(lower, 1.49, LEDGE), prism(inset, LEDGE - 0.01, H)]
    m = U(ms)
    m = D(m, prism(Point(EAR_C).buffer(2.2, 32), -1, LEDGE + 1))                      # 钥匙圈孔
    zt = H
    m = D(m, prism(box(-HOLE / 2, -HOLE / 2, HOLE / 2, HOLE / 2), zt - PLATE - 0.01, zt + 1))
    m = D(m, prism(box(-CLIP_W / 2, -CLIP_W / 2, CLIP_W / 2, CLIP_W / 2), zt - PLATE - 3.0, zt - PLATE))
    k = 4; dz = (POCKET - CLIP_W) / 2
    for i in range(k):
        w = POCKET - (POCKET - CLIP_W) * (i + 1) / k
        m = D(m, prism(box(-w / 2, -w / 2, w / 2, w / 2), zt - PLATE - 3.0 - dz * (k - i) / k, zt - PLATE - 3.0 - dz * (k - i - 1) / k + 0.01))
    m = D(m, prism(box(-POCKET / 2, -POCKET / 2, POCKET / 2, POCKET / 2), FLOOR, zt - PLATE - 3.0 - dz + 0.01))
    m = D(m, prism(Point(0, 0).buffer(3.0, 32), -1, FLOOR + 1))                       # 出声孔
    return m

def top(rest=True):
    """装好、静止时的位置"""
    O = outline()
    zs = LEDGE + TRAVEL                      # 裙边底
    ceil = H + STEM_TOP                      # 里面天花板 = 杆顶
    zt = ceil + TOP_T
    m = U([prism(O, zs, zt - CH)] + steps(O, zt - CH, zt, CH, n=6))
    cav = O.buffer(-WALL, join_style=1, quad_segs=4).simplify(0.05)
    m = D(m, U([prism(cav, zs - 1, ceil - (CH - 0.6))] + steps(cav, ceil - (CH - 0.6), ceil, CH - 0.6, n=5)))
    stem = prism(Point(0, 0).buffer(STEM_OD / 2, 48), ceil - X_D, ceil + 0.01)
    cross = prism(box(-X_L / 2, -X_W / 2, X_L / 2, X_W / 2).union(box(-X_W / 2, -X_L / 2, X_W / 2, X_L / 2)), ceil - X_D - 1, ceil)
    m = U([m, D(stem, cross)])
    # 笑脸在中间那团云上，凹 0.5 mm
    face = [Point(-4.0, 2.0).buffer(1.4, 24), Point(4.0, 2.0).buffer(1.4, 24),
            LineString([(2.0 * np.cos(t), -0.4 + 2.0 * np.sin(t)) for t in np.linspace(np.pi * 1.1, np.pi * 1.9, 16)]).buffer(0.5, cap_style=1),
            Point(-7.0, -0.8).buffer(1.2, 24), Point(7.0, -0.8).buffer(1.2, 24)]
    for f in getattr(unary_union(face), "geoms", [unary_union(face)]): m = D(m, prism(f, zt - 0.5, zt + 1))
    return m

def overhang(m):
    nn = m.face_normals; c = m.triangles_center
    return round(m.area_faces[(nn[:, 2] < -0.72) & (c[:, 2] > 0.3)].sum(), 1)

if __name__ == "__main__":
    b, t = base(), top()
    O = outline(); inset = O.buffer(-(WALL + CLR))
    print("min wall around switch pocket:", round(inset.exterior.distance(box(-POCKET/2, -POCKET/2, POCKET/2, POCKET/2)), 2))
    for nm, dz in (("rest", 0), ("pressed", -TRAVEL)):
        tt = t.copy(); tt.apply_translation([0, 0, dz]); i = trimesh.boolean.intersection([b, tt], engine="manifold")
        print(nm, "base∩top", round(i.volume, 3) if len(i.faces) else 0)
    tp = t.copy(); tp.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])); tp.apply_translation([0, 0, -tp.bounds[0][2]])
    for nm, m in (("cloud2_base_PLA", b), ("cloud2_top_PLA", tp)):
        p = os.path.join(HERE, nm + ".stl"); m.export(p)
        print(nm, m.is_watertight, m.extents.round(1), "overhang", overhang(m), os.path.getsize(p) // 1024, "KB")
    print("total height", round(t.bounds[1][2], 1))
    out = os.environ.get("OUT")
    if out:
        b.export(os.path.join(out, "c2_base.stl")); t.export(os.path.join(out, "c2_top.stl"))
