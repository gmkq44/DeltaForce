"""一粒机械键盘轴（MX 十字接口，青轴）的按键钥匙扣
  switch_keychain_body_PLA.stl  外壳：14×14 方孔、1.5 mm 板厚让轴的卡扣卡住；下面留空间放轴脚 + 热插拔座
  switch_keycap_PLA.stl         键帽：MX 十字孔（顶面贴床打）
MX 标准：板孔 14.0、板厚 1.5、轴在板面以下 5 mm、杆顶在板面以上 11.6 mm、行程 4 mm
"""
import os, numpy as np, trimesh
from shapely.geometry import box, Point
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__))
def prism(poly, z0, z1):
    m = trimesh.creation.extrude_polygon(poly, z1 - z0); m.apply_translation([0, 0, z0]); return m
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
def rr(w, h, r): return box(-w / 2, -h / 2, w / 2, h / 2).buffer(-r).buffer(r, quad_segs=12)
def chamfered(poly, z0, z1, c, top=True, bot=False):
    """多边形拉伸，上（下）边 45° 倒角，分层做"""
    n = 6; ms = []
    zs0, zs1 = z0 + (c if bot else 0), z1 - (c if top else 0)
    ms.append(prism(poly, zs0, zs1))
    for i in range(n):
        if top: ms.append(prism(poly.buffer(-c * (i + 1) / n, join_style=2), zs1 + c * i / n - 0.001, zs1 + c * (i + 1) / n))
        if bot: ms.append(prism(poly.buffer(-c * (n - i) / n, join_style=2), z0 + c * i / n, z0 + c * (i + 1) / n + 0.001))
    return U(ms)

HOLE, PLATE = 14.0, 1.5
CLIP_W = 15.8            # 板下面让卡扣张开的空间
POCKET = 17.6            # 再下面放热插拔座（拔掉也可以）
FLOOR = 1.6
DEPTH = 11.0             # 板面以下的深度：轴 5 mm + 热插拔座约 5 mm + 余量
H = FLOOR + DEPTH + PLATE
BW = 23.0                # 外壳 23 × 23
EAR = 6.0

def body():
    outline = rr(BW, BW, 4.0).union(Point(0, BW / 2 + EAR - 1).buffer(4.5, 48)).union(box(-4.5, BW / 2 - 3, 4.5, BW / 2 + EAR - 1))
    m = chamfered(outline, 0, H, 1.0, top=True, bot=True)
    # 钥匙圈耳朵：降低成 5 mm 厚，穿圈的孔
    ear_cut = prism(box(-10, BW / 2 + 0.6, 10, BW / 2 + 20), 5.0, H + 1)
    m = D(m, ear_cut)
    m = D(m, prism(Point(0, BW / 2 + EAR - 1).buffer(2.0, 32), -1, 10))
    # 方孔 + 卡扣空间 + 下面的大空间（之间 45° 过渡，不用支撑）
    zt = H
    m = D(m, prism(box(-HOLE / 2, -HOLE / 2, HOLE / 2, HOLE / 2), zt - PLATE - 0.01, zt + 1))
    m = D(m, prism(box(-CLIP_W / 2, -CLIP_W / 2, CLIP_W / 2, CLIP_W / 2), zt - PLATE - 3.0, zt - PLATE))
    n = 4; dz = (POCKET - CLIP_W) / 2
    for i in range(n):
        w = POCKET - (POCKET - CLIP_W) * (i + 1) / n
        m = D(m, prism(box(-w / 2, -w / 2, w / 2, w / 2), zt - PLATE - 3.0 - dz * (n - i) / n, zt - PLATE - 3.0 - dz * (n - i - 1) / n + 0.01))
    m = D(m, prism(box(-POCKET / 2, -POCKET / 2, POCKET / 2, POCKET / 2), FLOOR, zt - PLATE - 3.0 - dz + 0.01))
    # 底部小孔：声音比较响，也可以用牙签把热插拔座顶出来
    m = D(m, prism(Point(0, 0).buffer(3.0, 32), -1, FLOOR + 1))
    return m

# ---- 键帽 ----
KC_B, KC_T, KC_H = 18.0, 14.6, 8.4      # 底 18、顶 14.6、高 8.4
TOP_T = 1.6               # 键帽是空心的壳：会把青轴的哒声放大（像小音箱），所以保留空心、不填实
SKIRT_IN = 16.4
STEM_OD, X_L, X_W, X_D = 5.6, 4.15, 1.35, 3.8

def keycap():
    """装好的方向（顶在上）。外形：平头方锥，四边圆角"""
    # 平滑的方锥（凸包），顶边 0.6 mm 倒角
    m = trimesh.util.concatenate([prism(rr(KC_B, KC_B, 3.2), 0, 0.01), prism(rr(KC_T, KC_T, 3.2), KC_H - 0.61, KC_H - 0.6),
                                  prism(rr(KC_T - 1.2, KC_T - 1.2, 2.6), KC_H - 0.01, KC_H)]).convex_hull
    inner = prism(rr(SKIRT_IN, SKIRT_IN, 1.5), -1, KC_H - TOP_T)
    m = D(m, inner)
    stem = prism(Point(0, 0).buffer(STEM_OD / 2, 48), KC_H - TOP_T - X_D, KC_H - TOP_T + 0.01)
    cross = prism(box(-X_L / 2, -X_W / 2, X_L / 2, X_W / 2).union(box(-X_W / 2, -X_L / 2, X_W / 2, X_L / 2)), KC_H - TOP_T - X_D - 1, KC_H - TOP_T - 0.0)
    m = U([m, D(stem, cross)])
    return m

def overhang(m):
    nn = m.face_normals; c = m.triangles_center
    return round(m.area_faces[(nn[:, 2] < -0.72) & (c[:, 2] > 0.3)].sum(), 1)

if __name__ == "__main__":
    b = body(); k = keycap()
    kp = k.copy(); kp.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])); kp.apply_translation([0, 0, -kp.bounds[0][2]])
    for nm, m in (("switch_keychain_body_PLA", b), ("switch_keycap_PLA", kp)):
        m.export(os.path.join(HERE, nm + ".stl")); print(nm, m.is_watertight, m.extents.round(1), "overhang", overhang(m), os.path.getsize(os.path.join(HERE, nm + ".stl")) // 1024, "KB")
    out = os.environ.get("OUT")
    if out:
        b.export(os.path.join(out, "sk_body.stl"))
        # 轴（示意）：板上 11.6，板下 5
        sw = U([prism(box(-7.8, -7.8, 7.8, 7.8), H, H + 1.0), prism(rr(15.0, 15.0, 1).buffer(0), H + 0.99, H + 4.0).union(trimesh.Trimesh()) if False else prism(box(-7.3, -7.3, 7.3, 7.3), H + 0.99, H + 6.6),
                prism(box(-6.9, -6.9, 6.9, 6.9), H - 5.0, H), prism(Point(0, 0).buffer(2.6), H + 6.5, H + 11.6)])
        sw.export(os.path.join(out, "sk_switch.stl"))
        kk = k.copy(); kk.apply_translation([0, 0, H + 11.6 - (KC_H - TOP_T)]); kk.export(os.path.join(out, "sk_cap.stl"))
