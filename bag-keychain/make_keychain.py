"""多面硬壳背包钥匙扣（TPU）v2
- 正面硬壳：圆边厚壳，几块大的平面切出来（像照片那样几块大斜面，不是很多小三角）
- 后面软包身 + 一圈拉链缝；顶部提手 = 钥匙圈孔；背面刻肩带
- 背面平贴打印床，不用支撑；没有做品牌 logo
"""
import numpy as np, trimesh, os
from shapely.geometry import box, LineString
HERE = os.path.dirname(os.path.abspath(__file__))
S = float(os.environ.get("SCALE", "1"))
W, L, R = 30 * S, 43 * S, 7 * S
BODY_T = 6.0 * S          # 后面软包身厚
SHELL_T = 8.0 * S         # 硬壳最厚处
RIM = 3.0 * S             # 壳边圆角

def rrect(l, w, r): return box(-l / 2, -w / 2, l / 2, w / 2).buffer(-r).buffer(r, quad_segs=10)
def prism(poly, z0, z1):
    m = trimesh.creation.extrude_polygon(poly, z1 - z0); m.apply_translation([0, 0, z0]); return m
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
I = lambda a, b: trimesh.boolean.intersection([a, b], engine="manifold")

# 切面：(朝向角度°, 斜度 mm/半宽, 高度 mm)。z = c - s*(u cosθ + v sinθ)，取最低 → 几块大平面
PLANES = [(100, 3.0, 7.4), (15, 3.2, 7.3), (190, 2.6, 6.8), (240, 3.4, 7.0),
          (305, 2.8, 7.1), (150, 4.0, 8.6), (55, 4.2, 8.9)]

def shell(z0):
    out = rrect(W, L, R)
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
    out = rrect(W, L, R)
    body = U([prism(out.buffer(-0.9 * S), 0, 0.5 * S), prism(out.buffer(-0.4 * S), 0.5 * S, BODY_T)])   # 软包身略小一圈
    zip_ = D(prism(out.buffer(1), BODY_T - 1.8 * S, BODY_T - 1.0 * S), prism(out.buffer(-1.0 * S), 0, 99))  # 拉链缝
    body = D(body, zip_)
    sh = shell(BODY_T - 0.01)
    # 提手：顶部一个扁拱形环（也是钥匙圈孔）
    hw, hh, ht = 17 * S, 8.5 * S, 3.6 * S
    arch = D(prism(rrect(hw, hh * 2, 6.5 * S), 0, ht), prism(rrect(hw - 6.4 * S, (hh - 3.0 * S) * 2, 3.2 * S), -1, ht + 1))
    arch.apply_translation([0, L / 2 - 1.5 * S, 0.4 * S])
    arch = D(arch, prism(out.buffer(-0.5 * S), -1, 99))
    usb = trimesh.creation.box([2.0 * S, 4.6 * S, 1.6 * S]); usb.apply_translation([W / 2 - 0.4 * S, 6 * S, BODY_T * 0.5])
    m = U([body, sh, arch])
    return D(D(m, usb), back_grooves())

if __name__ == "__main__":
    k = keychain()
    print(k.is_watertight, k.extents.round(2), len(k.faces))
    n = k.face_normals; c = k.triangles_center
    print("overhang mm2", round(k.area_faces[(n[:, 2] < -0.72) & (c[:, 2] > 0.3)].sum(), 2))
    k.export(os.path.join(HERE, "bag_keychain_TPU.stl"))
    if os.environ.get("OUT"): k.export(os.path.join(os.environ["OUT"], "kc.stl"))
