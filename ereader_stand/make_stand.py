"""X4 Pro 阅读器底座 v5：圆润版（照原装的感觉）。
- 低矮圆角底板；一圈圆边的托槽围住阅读器底部；后面一个圆鼓鼓的靠背，跟底板圆滑接在一起。
- 磁吸充电头横躺在靠背顶的槽里，触点从 U 缺口朝前露出；USB-C 线从右边出去。"""
import os, numpy as np, trimesh
from skimage.measure import marching_cubes
import manifold3d as mf
HERE = os.path.dirname(os.path.abspath(__file__))
E = lambda k, v: float(os.environ.get(k, v))
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
I = lambda a, b: trimesh.boolean.intersection([a, b], engine="manifold")
def smin(a, b, k): h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def rrect2(x, y, cx, cy, hx, hy, r):
    qx = np.abs(x - cx) - hx + r; qy = np.abs(y - cy) - hy + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
def extrude_round(d2, z, z0, z1, r):
    """2D 距离场 d2 沿 z 拉伸，上下边圆角 r。"""
    qx = d2 + r; qz = np.abs(z - (z0 + z1) / 2) - (z1 - z0) / 2 + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0) - r
DEV_W, DEV_H, DEV_T = 69.0, 111.0, 5.95
SW = DEV_W + 1.4; HX = SW / 2                     # 托槽内半宽 35.2
TILT = np.radians(E("TILT", 8.0)); t = np.tan(TILT)
FLOOR = 3.0
TY0, TY1 = 4.0, 4.0 + DEV_T + 3.0                 # 托槽内 前/后（槽底处）
RIM = 4.0                                         # 围边厚
BACK_T, BACK_H = E("BACK_T", 18.5), 23.0                       # 靠背厚、高
BW, BD, BH = 2 * (HX + RIM) + 2.0, E("BD", 52.0), E("BH", 5.5)      # 底板 76.4 × 50 × 5.5
BAR_R = E("BAR_D", 8.0) / 2 + 0.4; BAR_L = E("BAR_L", 31.0) + 1.0
PLUG_W, PLUG_H = 12.0, 8.0; NOTCH_W = E("NOTCH_W", 33.0)   # v8：缺口跟充电头圆条一样宽，前面不会留下 1 mm 薄墙
S = float(os.environ.get("RES", 0.3))
xs = np.arange(-42, 42, S); ys = np.arange(-4, BD + 6, S); zs = np.arange(-1, 30, S)
X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
def back_face_y(z): return TY1 + (z - FLOOR) * t
# v8：照片量出来（以托槽内宽 70.4 mm 为比例）：触点模块底边离槽底约 3 mm，触点中心约 7.6 mm，圆条中心约 13.4 mm
PIN_Z = FLOOR + E("PIN_H", 7.6)                    # 触点中心高度
MOD_BOT = FLOOR + E("MOD_BOT", 2.0)                # U 缺口底（比触点模块底边再低 1 mm）
BAR_Z = FLOOR + E("BAR_H", 13.4)
BAR_Y = back_face_y(BAR_Z) + 1.5 + BAR_R           # 圆条比后壁面往后缩 1.5 mm，触点模块在前面垂下来
def body_sdf():
    slab = extrude_round(rrect2(X, Y, 0, BD / 2, BW / 2, BD / 2, 14), Z, -2, BH, 2.5)
    # 托槽外围：圆角矩形环，前面矮(11)、往后渐高接到靠背；顶边全圆
    oy0, oy1 = TY0 - RIM, TY1 + BACK_T
    outer2 = rrect2(X, Y, 0, (oy0 + oy1) / 2, HX + RIM, (oy1 - oy0) / 2, 8)
    s = np.clip((Y - (TY0 + 2)) / (TY1 + 3 - (TY0 + 2)), 0, 1); s = s * s * (3 - 2 * s)
    ztop = 11.0 + (BACK_H - 11.0) * s
    side_dip = 1.5 * np.clip(1 - np.abs(X) / HX, 0, 1) ** 2 * (1 - s)        # 前沿中间稍微低一点
    ztop = ztop - side_dip
    cup = np.hypot(np.maximum(outer2 + 2, 0), np.maximum(Z - ztop + 2, 0)) + np.minimum(np.maximum(outer2 + 2, Z - ztop + 2), 0) - 2   # 顶边圆角 2
    cup = np.maximum(cup, -Z - 2)
    b = smin(slab, cup, 6.0)                                                  # 跟底板圆滑接起来
    # 托槽内腔（后壁后仰 8°），内角圆角 2
    yy = Y - np.maximum(Z - FLOOR, 0) * t
    cav = np.maximum(rrect2(X, yy, 0, (TY0 + TY1) / 2, HX, (TY1 - TY0) / 2, 2.0), FLOOR - Z)
    return np.maximum(np.maximum(b, -cav), -Z)
def stand():
    f = np.pad(body_sdf(), 1, constant_values=1.0)
    v, fc, _, _ = marching_cubes(f, 0.0, spacing=(S, S, S))
    m = trimesh.Trimesh(v + np.array([xs[0], ys[0], zs[0]]) - S, fc[:, ::-1]); m.merge_vertices()
    m.update_faces(m.nondegenerate_faces())
    if not m.is_watertight: trimesh.repair.fill_holes(m)
    if m.volume < 0: m.invert()
    print("mc", m.is_watertight, m.is_volume)
    # 充电头横槽（顶部开口）
    bar = trimesh.creation.cylinder(radius=BAR_R, height=BAR_L, sections=48)
    bar.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0])); bar.apply_translation([0, BAR_Y, BAR_Z])
    above = trimesh.creation.box([BAR_L, 2 * BAR_R, 20]); above.apply_translation([0, BAR_Y, BAR_Z + 10])
    ny0, ny1 = TY1 - 3, BAR_Y + BAR_R
    notch = trimesh.creation.box([NOTCH_W, ny1 - ny0, 40]); notch.apply_translation([0, (ny0 + ny1) / 2, MOD_BOT + 20])
    # 插头槽：从托槽后壁一直开到圆条后面（前面不留薄墙，像原装那样插头坐在后墙右上角的凹位里）
    py0, py1 = TY1 - 3, BAR_Y + 6.0
    plug = trimesh.creation.box([BW, py1 - py0, PLUG_H + 20]); plug.apply_translation([BAR_L / 2 + BW / 2 - 0.5, (py0 + py1) / 2, BAR_Z - PLUG_H / 2 + (PLUG_H + 20) / 2])
    # 线槽出口：把出口后面那片越来越薄的尖角整块切掉，留一个平的端面
    tip = trimesh.creation.box([20, 12, 40]); tip.apply_translation([BW / 2 - 4.5 + 10, BAR_Y + 6.0, BAR_Z - PLUG_H / 2 + 20])
    m = D(m, U([bar, above, notch, plug, tip]))
    # 底下配重仓：4 格（隔筋让顶面跨度只有 ~14 mm，不用支撑），放钢垫片 / 螺母 / 硬币，再用胶带或防滑垫封住
    W_Y0, W_Y1, W_H = 22.0, BD - 6.0, 5.0
    if os.environ.get("POCKET", "0") == "1":
        pocket = trimesh.creation.box([60, W_Y1 - W_Y0, 2 * W_H]); pocket.apply_translation([0, (W_Y0 + W_Y1) / 2, 0])
        ribs = [trimesh.creation.box([1.2, W_Y1 - W_Y0 + 2, 2 * W_H + 2]).apply_translation([x, (W_Y0 + W_Y1) / 2, 0]) for x in (-15, 0, 15)]
        m = D(m, D(pocket, U(ribs)))
    for x in (-27, 27):                                     # 前面两个防滑垫凹位
        m = D(m, trimesh.creation.cylinder(radius=5.2, height=1.2, sections=48).apply_translation([x, 8, 0]))
    M = mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32))).simplify(float(os.environ.get("TOL", 0.03)))
    tm = M.to_mesh(); r = trimesh.Trimesh(np.asarray(tm.vert_properties)[:, :3], np.asarray(tm.tri_verts))
    return r if r.is_volume else m
def device():
    b = trimesh.creation.box([DEV_W, DEV_T, DEV_H]); b.apply_translation([0, -DEV_T / 2, DEV_H / 2])
    b.apply_transform(trimesh.transformations.rotation_matrix(-TILT, [1, 0, 0])); b.apply_translation([0, TY1 - 1.0, FLOOR + 0.05]); return b
def adapter():
    bar = trimesh.creation.cylinder(radius=4.0, height=31, sections=48); bar.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0])); bar.apply_translation([0, BAR_Y, BAR_Z])
    fy = back_face_y(PIN_Z) + 0.3; dep = BAR_Y - fy
    face = trimesh.creation.box([18.5, dep, BAR_Z - (MOD_BOT + 1.0)]); face.apply_translation([0, fy + dep / 2, (BAR_Z + MOD_BOT + 1.0) / 2])
    plug = trimesh.creation.box([18, 11, 7]); plug.apply_translation([15.5 + 9, BAR_Y, BAR_Z - 0.5])
    return [U([bar, face]), plug]
if __name__ == "__main__":
    s = stand(); nn = s.face_normals; c = s.triangles_center
    ov = s.area_faces[(nn[:, 2] < -0.72) & (c[:, 2] > 2.2)].sum()
    p = os.path.join(HERE, f"x4pro_stand_v{os.environ.get("VER", "6")}.stl"); s.export(p)
    dv = device(); ad = adapter()
    print(s.is_watertight, s.extents.round(1), "overhang", round(ov, 1), os.path.getsize(p) // 1024, "KB")
    print("dev∩stand", round(I(dv, s).volume, 2), "adapter∩stand", round(I(ad[0], s).volume, 2), "plug∩stand", round(I(ad[1], s).volume, 2))
    # 稳定性：点屏幕时往后翻倒需要多大的力
    V, A = s.volume, s.area; m_st = (A * 0.8 + (V - A * 0.8) * 0.3) * 1.24e-3; cs = s.center_mass; cd = dv.center_mass; yb = s.bounds[1][1]
    pv = (60 - 3.6) * (BD - 6 - 22) * 5.0
    for nm, mw in (("不放配重", 0), ("放钢垫片/螺母约 60% 填满", pv * 7.85e-3 * 0.6)):
        Mr = m_st * (yb - cs[1]) + 72 * (yb - cd[1]) + mw * (yb - (BD - 6 + 22) / 2)
        print(f"{nm}: 底座 {m_st:.0f} g + 配重 {mw:.0f} g → 点屏幕中间(高 60) 要 {Mr / 60:.0f} g力、点屏幕顶(高 105) 要 {Mr / 105:.0f} g力 才会往后翻")
    print(f"触点中心离阅读器底边 ≈ {PIN_Z - FLOOR:.1f} mm，U 缺口底离槽底 {MOD_BOT - FLOOR:.1f} mm；CG y {dv.center_mass[1]:.1f}")
    sp = "/tmp/claude-0/s/864081222298/scratchpad/"
    dv.export(sp + "x4dev.stl"); ad[0].export(sp + "x4ad.stl"); ad[1].export(sp + "x4plug.stl")
