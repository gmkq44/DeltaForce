"""☁️ 小云朵按键钥匙扣（配一粒 MX 青轴）
  cloud_body_PLA.stl   云朵外壳：中间放轴，旁边几团小云，左边那团有钥匙圈孔
  cloud_cap_PLA.stl    键帽 = 中间最大那团云，顶上有笑脸（凹下去，用黑笔点）；空心 → 哒声更响
"""
import os, numpy as np, trimesh
from shapely.geometry import box, Point, LineString
from shapely.ops import unary_union
from make_switch_keychain import prism, U, D, HOLE, PLATE, CLIP_W, POCKET, FLOOR, DEPTH, X_L, X_W, X_D, STEM_OD
HERE = os.path.dirname(os.path.abspath(__file__))
H = FLOOR + DEPTH + PLATE            # 14.1
RING = (-19.0, -3.0)

def cloud_outline():
    puffs = [((0, 0), 15.0), ((-17, -3), 9.0), ((17, -3), 9.0), ((-9.5, 11), 8.5), ((10, 11.5), 8.0), ((-24, -6), 5.0), ((24, -6), 5.0)]
    return unary_union([Point(c).buffer(r, 64) for c, r in puffs] + [box(-24, -11, 24, -4).buffer(0)]).buffer(1.2, 16).buffer(-1.2, 16).simplify(0.04)

def body():
    o = cloud_outline(); R = 3.0; n = 8; ms = []
    ms.append(prism(o.buffer(-0.8, join_style=2), 0, 0.8))                       # 底边 45° 小倒角
    ms.append(prism(o, 0.79, H - R))
    for i in range(n):                                                           # 顶边圆角 R3
        a1 = (i + 1) / n * np.pi / 2
        ms.append(prism(o.buffer(-(R - R * np.cos(a1))), H - R + R * np.sin(i / n * np.pi / 2) - 0.001, H - R + R * np.sin(a1)))
    m = U(ms)
    zt = H
    m = D(m, prism(box(-HOLE / 2, -HOLE / 2, HOLE / 2, HOLE / 2), zt - PLATE - 0.01, zt + 1))
    m = D(m, prism(box(-CLIP_W / 2, -CLIP_W / 2, CLIP_W / 2, CLIP_W / 2), zt - PLATE - 3.0, zt - PLATE))
    k = 4; dz = (POCKET - CLIP_W) / 2
    for i in range(k):
        w = POCKET - (POCKET - CLIP_W) * (i + 1) / k
        m = D(m, prism(box(-w / 2, -w / 2, w / 2, w / 2), zt - PLATE - 3.0 - dz * (k - i) / k, zt - PLATE - 3.0 - dz * (k - i - 1) / k + 0.01))
    m = D(m, prism(box(-POCKET / 2, -POCKET / 2, POCKET / 2, POCKET / 2), FLOOR, zt - PLATE - 3.0 - dz + 0.01))
    m = D(m, prism(Point(0, 0).buffer(3.0, 32), -1, FLOOR + 1))                   # 出声孔
    m = D(m, prism(Point(RING).buffer(2.3, 32), -1, H + 1))                      # 钥匙圈孔
    # 两颗小雨滴刻在右边那团云上（装饰）
    for cx, cy in ((19, -2), (14.5, -6.5)):
        drop = unary_union([Point(cx, cy).buffer(1.3, 24), box(cx - 0.01, cy, cx + 0.01, cy + 2.8)]).convex_hull
        m = D(m, prism(drop, H - 0.6, H + 1))
    return m

# ---- 键帽：圆圆的一团云，平顶 + 45° 肩 + 直边；里面空心 ----
CR, CT, CH = 13.0, 9.0, 8.6           # 底半径 13、顶半径 9、高 8.6（按到底时裙边离板面 0.6 mm）
TOP_T, SKIRT_R = 1.6, 11.5            # 裙边内半径 11.5（让开轴的方形外壳对角）
def cap():
    prof = np.array([[0, 0], [CR, 0], [CR, CH - (CR - CT)], [CT, CH], [0, CH]])
    m = trimesh.creation.revolve(prof, sections=96)
    m = D(m, prism(Point(0, 0).buffer(SKIRT_R, 96), -1, CH - TOP_T))
    stem = prism(Point(0, 0).buffer(STEM_OD / 2, 48), CH - TOP_T - X_D, CH - TOP_T + 0.01)
    cross = prism(box(-X_L / 2, -X_W / 2, X_L / 2, X_W / 2).union(box(-X_W / 2, -X_L / 2, X_W / 2, X_L / 2)), CH - TOP_T - X_D - 1, CH - TOP_T)
    m = U([m, D(stem, cross)])
    # 笑脸：两只眼睛 + 微笑 + 两个腮红小圆，凹 0.5 mm
    face = [Point(-3.2, 1.6).buffer(1.1, 24), Point(3.2, 1.6).buffer(1.1, 24),
            LineString([(1.6 * np.cos(t), -0.6 + 1.6 * np.sin(t)) for t in np.linspace(np.pi * 1.1, np.pi * 1.9, 16)]).buffer(0.4, cap_style=1),
            Point(-5.6, -0.6).buffer(0.9, 24), Point(5.6, -0.6).buffer(0.9, 24)]
    for f in getattr(unary_union(face), "geoms", [unary_union(face)]): m = D(m, prism(f, CH - 0.5, CH + 1))
    return m

def overhang(m):
    nn = m.face_normals; c = m.triangles_center
    return round(m.area_faces[(nn[:, 2] < -0.72) & (c[:, 2] > 0.3)].sum(), 1)

if __name__ == "__main__":
    b, k = body(), cap()
    kp = k.copy(); kp.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])); kp.apply_translation([0, 0, -kp.bounds[0][2]])
    for nm, m in (("cloud_body_PLA", b), ("cloud_cap_PLA", kp)):
        p = os.path.join(HERE, nm + ".stl"); m.export(p)
        print(nm, m.is_watertight, m.extents.round(1), "overhang", overhang(m), os.path.getsize(p) // 1024, "KB")
    # 按到底时裙边底 = 板面上 11.6-4-(CH-TOP_T) ；轴上壳对角半径约 11.0
    print("skirt bottom pressed above plate:", round(11.6 - 4 - (CH - TOP_T), 2))
    out = os.environ.get("OUT")
    if out:
        b.export(os.path.join(out, "cc_body.stl"))
        kk = k.copy(); kk.apply_translation([0, 0, H + 11.6 - (CH - TOP_T)]); kk.export(os.path.join(out, "cc_cap.stl"))
