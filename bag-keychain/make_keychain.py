"""多面硬壳背包钥匙扣（TPU）v2
- 正面硬壳：圆边厚壳，几块大的平面切出来（像照片那样几块大斜面，不是很多小三角）
- 后面软包身 + 一圈拉链缝；顶部提手 = 钥匙圈孔；背面凸起肩带
- v3：上薄下厚（侧面楔形），肩带凸起；站着打印（底面贴床），不用支撑；没有做品牌 logo
"""
import numpy as np, trimesh, os
from shapely.geometry import box, LineString
HERE = os.path.dirname(os.path.abspath(__file__))
S = float(os.environ.get("SCALE", "1"))
W, L, R = 30 * S, 43 * S, 7 * S
R_BOT = 4 * S             # 底部圆角小一点（站着打，少悬空）
TAPER = 0.5               # 顶部厚度 = 底部的 50%
CUT = 1.2 * S             # 底面切平
BODY_T = 6.0 * S          # 后面软包身厚
SHELL_T = 8.0 * S         # 硬壳最厚处
RIM = 3.0 * S             # 壳边圆角

def rrect(l, w, r): return box(-l / 2, -w / 2, l / 2, w / 2).buffer(-r).buffer(r, quad_segs=10)
def outline(inset=0.0):
    """背包轮廓：上圆角大、下圆角小"""
    from shapely.geometry import Point
    from shapely.ops import unary_union
    a = W / 2 - R; b = L / 2 - R; c = W / 2 - R_BOT; d = -L / 2 + R_BOT
    pts = [Point(-a, b).buffer(R, 24), Point(a, b).buffer(R, 24), Point(-c, d).buffer(R_BOT, 16), Point(c, d).buffer(R_BOT, 16)]
    return unary_union(pts).convex_hull.buffer(-inset) if inset else unary_union(pts).convex_hull
def prism(poly, z0, z1):
    m = trimesh.creation.extrude_polygon(poly, z1 - z0); m.apply_translation([0, 0, z0]); return m
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
I = lambda a, b: trimesh.boolean.intersection([a, b], engine="manifold")

# 切面：(朝向角度°, 斜度 mm/半宽, 高度 mm)。z = c - s*(u cosθ + v sinθ)，取最低 → 几块大平面
PLANES = [(100, 3.0, 7.4), (15, 3.2, 7.3), (190, 2.6, 6.8), (240, 3.4, 7.0),
          (305, 2.8, 7.1), (150, 4.0, 8.6), (55, 4.2, 8.9)]

def shell(z0):
    out = outline()
    pts = []
    for k in range(7):                                   # 圆边：几圈轮廓叠起来取凸包
        a = np.pi / 2 * k / 6
        ring = out.buffer(-RIM * (1 - np.cos(a)))
        xy = np.array(ring.exterior.coords)[:-1]
        pts.append(np.column_stack([xy, np.full(len(xy), z0 + RIM * np.sin(a))]))
    top = out.buffer(-RIM); xy = np.array(top.exterior.coords)[:-1]
    pts.append(np.column_stack([xy, np.full(len(xy), z0 + SHELL_T + 3)]))
    sh = trimesh.convex.convex_hull(np.vstack(pts))
    for th, s, c in PLANES:
        t = np.radians(th)
        gx, gy = -s * np.cos(t) / (W / 2), -s * np.sin(t) / (L / 2)
        n = np.array([-gx, -gy, 1.0]); n /= np.linalg.norm(n)
        p = np.array([0, 0, z0 + c * S])
        sh = trimesh.intersections.slice_mesh_plane(sh, -n, p, cap=True).convex_hull
    return sh

def strap(sx):
    t = np.linspace(0, 1, 40)
    x = sx * (3.2 + 7.5 * (3 * t**2 - 2 * t**3) + 1.2 * np.sin(np.pi * t)) * S
    y = (L / 2 - 2.5 * S) - t * (L - 9 * S)
    return LineString(np.column_stack([x, y])).buffer(2.6 * S, cap_style=1)

def _path(sx, t0, t1, n=40):
    """肩带中心线：上端靠近中间（提手下），往下往外弯到底角"""
    t = np.linspace(t0, t1, n)
    x = sx * (3.0 + 7.8 * (3 * t**2 - 2 * t**3) + 1.6 * np.sin(np.pi * t)) * S
    y = (L / 2 - 2.0 * S) - t * (L - 3.2 * S)
    return np.column_stack([x, y])

def _layers(poly, h, steps, y_end, z0=0.3):
    """圆鼓鼓的截面：一层层往里缩；下端每层往上退一点（45°），站着打不悬空"""
    ms, dz = [], h / steps
    for k in range(steps):
        inset = 0.9 * S * (k / steps) ** 1.6
        p = poly.buffer(-inset, 4).simplify(0.06 * S).intersection(box(-99, y_end + k * dz, 99, 99))
        if p.is_empty: continue
        for g in getattr(p, "geoms", [p]):
            ms.append(prism(g, -(k + 1) * dz, z0 if k == 0 else -k * dz + 0.01))
    return ms

def straps_raised(h):
    """真实一点的肩带：上段厚垫（2.6 mm，圆截面，有车线），扣环，下段细织带到底角"""
    from shapely.geometry import LineString, Polygon
    parts = []
    T_PAD, T_BUCK = 0.66, 0.74                      # 厚垫到 66% 长度，扣环在 66–74%
    lim = outline(0.8 * S)
    patch = rrect(12 * S, 5.5 * S, 2.0 * S); patch = affinity_t(patch, 0, L / 2 - 3.8 * S)
    parts += _layers(patch.intersection(lim), 1.2 * S, 3, -99)                       # 顶部加固布
    for sx in (1, -1):
        c = _path(sx, 0, T_PAD)
        # 厚垫：上宽 6.4 下宽 4.8（变宽），圆截面
        segs = [LineString(c[i:i + 2]).buffer((3.2 - 0.8 * i / len(c)) * S, cap_style=1) for i in range(len(c) - 1)]
        from shapely.ops import unary_union
        pad = unary_union(segs).intersection(lim)
        parts += _layers(pad, 2.6 * S, 6, c[-1][1] - 2.0 * S)
        # 车线：沿着厚垫边内 1 mm 一圈细槽（后面减掉）
        # 扣环（日字扣）
        bc = _path(sx, T_PAD, T_BUCK, 8)
        bk = LineString(bc).buffer(3.0 * S, cap_style=2)
        parts += _layers(bk.intersection(lim), 1.6 * S, 4, bc[-1][1] - 3.0 * S)
        # 织带：2.6 宽，0.9 厚，一直到底边（贴床，不悬空）
        wc = _path(sx, T_PAD - 0.02, 1.0)
        wb = LineString(wc).buffer(1.3 * S, cap_style=2).intersection(lim)
        parts += [prism(g, -0.9 * S, 0.3 * S) for g in getattr(wb, "geoms", [wb])]
        # 底角固定布
        tab = rrect(5 * S, 4 * S, 1.0 * S); tab = affinity_t(tab, wc[-1][0], -L / 2 + 2.0 * S)
        parts += _layers(tab.intersection(lim), 1.0 * S, 2, -99)
    m = U(parts)
    # 车线
    for sx in (1, -1):
        c = _path(sx, 0.03, T_PAD - 0.04)
        st = LineString(c).buffer(2.0 * S, 4).exterior.simplify(0.06 * S).buffer(0.22 * S, 2)
        gp = st.intersection(box(-99, c[-1][1], 99, c[0][1]))
        for gg in getattr(gp, "geoms", [gp]):
            m = D(m, prism(gg, -9, -2.6 * S + 0.35 * S))
    return m

def affinity_t(p, dx, dy):
    from shapely import affinity
    return affinity.translate(p, dx, dy)

def back_grooves():
    gw, gd = 0.5 * S, 1.2 * S
    st = strap(1).union(strap(-1))
    pad = rrect(W - 5 * S, L - 7 * S, R - 2 * S)
    lines = st.boundary.buffer(gw).union(pad.boundary.difference(st.buffer(0.6 * S)).buffer(gw))
    for sx in (1, -1):
        g = strap(sx); b = g.bounds; yb = b[1] + 5 * S
        lines = lines.union(box(b[0], yb - gw, b[2], yb + gw).intersection(g))
    return prism(lines.intersection(rrect(W, L, R).buffer(-1.0 * S)), -1, gd)

def keychain():
    out = outline()
    body = U([prism(out.buffer(-0.9 * S), 0, 0.5 * S), prism(out.buffer(-0.4 * S), 0.5 * S, BODY_T)])   # 软包身略小一圈
    zip_ = D(prism(out.buffer(1), BODY_T - 1.8 * S, BODY_T - 1.0 * S), prism(out.buffer(-1.0 * S), 0, 99))  # 拉链缝
    body = D(body, zip_)
    sh = shell(BODY_T - 0.01)
    usb = trimesh.creation.box([2.0 * S, 4.6 * S, 1.6 * S]); usb.apply_translation([W / 2 - 0.4 * S, -4 * S, BODY_T * 0.5])
    m = D(U([body, sh, straps_raised(2.6 * S)]), usb)
    # 上薄下厚：厚度随高度线性变小
    v = m.vertices.copy()
    f = 1 - (1 - TAPER) * (v[:, 1] + L / 2) / L
    v[:, 2] = (v[:, 2] + 3.2 * S) * f - 3.2 * S          # 以背带面为基准收窄
    m = trimesh.Trimesh(v, m.faces, process=True)
    # 提手：站着打，孔顶做成尖拱（45°），不用支撑
    from shapely.geometry import Polygon
    hw, hh = 16 * S, 10.0 * S
    outer = rrect(hw, hh * 2, 5.0 * S)
    iw, ih = 8.0 * S, 6.2 * S
    hole = Polygon([(-iw / 2, -2.5 * S), (iw / 2, -2.5 * S), (iw / 2, ih - iw / 2), (0, ih), (-iw / 2, ih - iw / 2)])
    zt = BODY_T * TAPER
    arch = prism(outer.difference(hole), 0.6 * S, 0.6 * S + 4.0 * S)
    arch.apply_translation([0, L / 2 - 1.5 * S, 0])
    arch = D(arch, prism(outline(0.5 * S), -10, 99))
    m = U([m, arch])
    # 底面切平，转成站立（y 向上）
    m = trimesh.intersections.slice_mesh_plane(m, [0, 1, 0], [0, -L / 2 + CUT, 0], cap=True)
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    m.apply_translation([0, 0, -m.bounds[0][2]])
    return m

if __name__ == "__main__":
    k = keychain()
    print(k.is_watertight, k.extents.round(2), len(k.faces))
    n = k.face_normals; c = k.triangles_center
    print("overhang mm2", round(k.area_faces[(n[:, 2] < -0.72) & (c[:, 2] > 0.3)].sum(), 2))
    k.export(os.path.join(HERE, "bag_keychain_TPU.stl"))
    if os.environ.get("OUT"): k.export(os.path.join(os.environ["OUT"], "kc.stl"))
