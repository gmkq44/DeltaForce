"""多面硬壳背包钥匙扣（TPU）
- 背面平贴打印床，不用支撑
- 正面是多面切角硬壳（低多边形），一圈拉链缝，顶部提手 = 钥匙圈孔
- 没有做品牌 logo
"""
import numpy as np, trimesh, os
from shapely.geometry import box, Point
from scipy.spatial import Delaunay
HERE = os.path.dirname(os.path.abspath(__file__))
S = float(os.environ.get("SCALE", "1"))
W, L, R = 30 * S, 42 * S, 6 * S          # 包身宽、高、圆角
BODY_T, SEAM = 8.5 * S, 0.7 * S            # 包身厚、拉链缝
EDGE_H, PEAK = 1.2 * S, 4.2 * S            # 壳边高、最高面高

def rrect(l, w, r): return box(-l / 2, -w / 2, l / 2, w / 2).buffer(-r).buffer(r, quad_segs=8)
def prism(poly, z0, z1):
    m = trimesh.creation.extrude_polygon(poly, z1 - z0); m.apply_translation([0, 0, z0]); return m
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")

def faceted_shell(z0):
    """凸轮廓 + 里面几个高低不同的点 → 三角面，每个面都是平的"""
    out = rrect(W, L, R)
    bnd = np.array(out.exterior.coords)[:-1]
    # 里面的点（按 -1..1 归一），仿照照片：左上到右下一条斜脊，左下一块斜面
    pts = [(-0.05, 0.62, 1.00), (0.42, 0.15, 0.92), (-0.48, 0.05, 0.70), (0.10, -0.30, 0.82),
           (-0.30, -0.70, 0.45), (0.55, -0.68, 0.55), (0.60, 0.72, 0.62), (-0.62, 0.70, 0.55)]
    inn = np.array([(x * W / 2 * 0.82, y * L / 2 * 0.86) for x, y, _ in pts])
    hin = np.array([h for *_, h in pts])
    xy = np.vstack([bnd, inn])
    z = np.concatenate([np.full(len(bnd), z0 + EDGE_H), z0 + EDGE_H + (PEAK - EDGE_H) * hin])
    tri = Delaunay(xy).simplices
    nb = len(xy)
    top = np.column_stack([xy, z]); bot = np.column_stack([xy, np.full(nb, z0)])
    V = np.vstack([top, bot])
    F = [t for t in tri] + [t[::-1] + nb for t in tri]
    n = len(bnd)
    for i in range(n):
        a, b = i, (i + 1) % n
        F += [[a, a + nb, b], [b, a + nb, b + nb]]
    m = trimesh.Trimesh(V, np.array(F), process=True)
    m.fix_normals()
    return m

def keychain():
    out = rrect(W, L, R)
    body = prism(out.buffer(-0.5 * S), 0, 0.5 * S)                     # 底边小倒角，防象脚
    body = U([body, prism(out, 0.5 * S, BODY_T)])
    seam = D(prism(out.buffer(1), BODY_T - SEAM * 1.6, BODY_T - SEAM * 0.6), prism(out.buffer(-SEAM), 0, 99))
    body = D(body, seam)                                               # 拉链缝
    shell = faceted_shell(BODY_T - 0.01)
    # 提手 = 钥匙圈孔
    hw, hh, ht = 14 * S, 9 * S, 4.0 * S
    ring = D(prism(rrect(hw, hh * 2, hh * 0.75), 0, ht), prism(rrect(hw - 6.4 * S, (hh - 3.2 * S) * 2, 2.5 * S), -1, ht + 1))
    ring.apply_translation([0, L / 2 - 1.0 * S, 0])
    ring = D(ring, prism(out.buffer(-0.01), -1, 99))
    # 侧面 USB 口
    usb = trimesh.creation.box([2.0 * S, 5.0 * S, 1.6 * S]); usb.apply_translation([W / 2, 4 * S, BODY_T * 0.5])
    m = U([body, shell, ring])
    return D(D(m, usb), back_grooves())

def strap(sx):
    """一条肩带：上端在提手旁边，S 形往下到底角（贴着背面）"""
    from shapely.geometry import LineString
    t = np.linspace(0, 1, 40)
    x = sx * (3.2 + 7.5 * (3 * t**2 - 2 * t**3) + 1.2 * np.sin(np.pi * t)) * S
    y = (L / 2 - 2.5 * S) - t * (L - 9 * S)
    return LineString(np.column_stack([x, y])).buffer(2.6 * S, cap_style=1)

def back_grooves():
    """背面（贴床那面）刻线：肩带轮廓 + 背垫轮廓。只刻 0.8 mm，顶上 0.8 mm 宽，不用支撑"""
    gw, gd = 0.5 * S, 1.2 * S
    st = strap(1).union(strap(-1))
    pad = rrect(W - 5 * S, L - 7 * S, R - 2 * S)
    lines = st.boundary.buffer(gw).union(pad.boundary.difference(st.buffer(0.6 * S)).buffer(gw))
    # 肩带下端的扣环横线
    for sx in (1, -1):
        g = strap(sx); b = g.bounds
        yb = b[1] + 5 * S
        lines = lines.union(box(b[0], yb - gw, b[2], yb + gw).intersection(g))
    return prism(lines.intersection(rrect(W, L, R).buffer(-1.0 * S)), -1, gd)

if __name__ == "__main__":
    k = keychain()
    print(k.is_watertight, k.extents.round(2), len(k.faces))
    n = k.face_normals; c = k.triangles_center
    print("overhang mm2", round(k.area_faces[(n[:, 2] < -0.72) & (c[:, 2] > 0.3)].sum(), 2))
    k.export(os.path.join(HERE, "bag_keychain_TPU.stl"))
    if os.environ.get("OUT"): k.export(os.path.join(os.environ["OUT"], "kc.stl"))
