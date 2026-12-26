"""X4 Pro 阅读器底座（竖放）。机身 69 × 111 × 5.95 mm，背面有磁吸充电口 -> 槽的后壁中间整片开窗，磁吸头和线都能过。"""
import os, numpy as np, trimesh
from shapely.geometry import box
HERE = os.path.dirname(os.path.abspath(__file__))
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
Rx = lambda a: trimesh.transformations.rotation_matrix(np.radians(a), [1, 0, 0])
DEV_W, DEV_H, DEV_T = 69.0, 111.0, 5.95
CLR_W, CLR_T = 1.4, 1.5                      # 左右总间隙、前后总间隙
SW, ST = DEV_W + CLR_W, DEV_T + CLR_T        # 槽宽 70.4，槽厚 7.45
TILT = 14.0                                  # 往后仰 14°
BW, BD, BH = 86.0, 80.0, 7.0                 # 底板
CR_D, CR_H = 30.0, 21.0                      # 前面托座的深度、高度
FLOOR_Z = 7.0                                # 槽底高度
SLOT_Y = 15.0                                # 槽底中心离前边的距离
def rrect(w, d, r, y0=0.0, h=1.0, z0=0.0, inset=0.0):
    p = box(-w / 2 + inset, y0 + inset, w / 2 - inset, y0 + d - inset).buffer(-r).buffer(r, 32)
    m = trimesh.creation.extrude_polygon(p, h); m.apply_translation([0, 0, z0]); return m
def tbox(sx, sy, sz, y_at_bottom, z_bottom, x=0.0):
    """沿槽的角度倾斜的方块：底面中心在 (x, y_at_bottom, z_bottom)。"""
    b = trimesh.creation.box([sx, sy, sz]); b.apply_translation([0, 0, sz / 2]); b.apply_transform(Rx(-TILT)); b.apply_translation([x, y_at_bottom, z_bottom]); return b
def stand():
    base = U([rrect(BW, BD, 12, 0, BH - 1.2), rrect(BW, BD, 12, 0, 1.2, BH - 1.2, inset=1.2)])
    cradle = U([rrect(BW, CR_D, 10, 0, CR_H - 1.2), rrect(BW, CR_D, 10, 0, 1.2, CR_H - 1.2, inset=1.2)])
    # 靠背：槽后面两根斜柱，中间空出来给磁吸充电头
    back_y = SLOT_Y + ST / 2
    posts = [tbox(13, 7, 52, back_y + 3.5 * np.cos(np.radians(TILT)), 0, x) for x in (-28.5, 28.5)]
    for p in posts: p.apply_translation([0, 0, -3.5 * np.sin(np.radians(TILT)) * 0])
    posts = [D(p, trimesh.creation.box([200, 200, 50]).apply_translation([0, 0, -25])) for p in posts]
    s = U([base, cradle] + posts)
    slot = tbox(SW, ST, 120, SLOT_Y, FLOOR_Z); s = D(s, slot)
    # 后壁中间开窗（宽 40）：磁吸头、线从这里出去
    win = tbox(40, 30, 120, SLOT_Y + ST / 2 + 15, FLOOR_Z + 2.5); s = D(s, win)
    # 前沿中间挖一个弧口，看得到屏幕下面、也方便拿
    scoop = trimesh.creation.cylinder(radius=26, height=2 * (SLOT_Y - ST / 2) - 0.6, sections=96); scoop.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    scoop.apply_translation([0, 0, CR_H + 26 - 9]); s = D(s, scoop)
    # 底面 4 个防滑垫凹位（可贴硅胶脚垫，直径 10）
    for x in (-32, 32):
        for y in (12, 68):
            s = D(s, trimesh.creation.cylinder(radius=5.2, height=1.6, sections=48).apply_translation([x, y, 0]))
    return s
if __name__ == "__main__":
    s = stand()
    nn = s.face_normals; c = s.triangles_center
    ov = s.area_faces[(nn[:, 2] < -0.72) & (c[:, 2] > 1.7)].sum()
    p = os.path.join(HERE, "x4pro_stand.stl"); s.export(p)
    print(s.is_watertight, s.extents.round(1), "overhang", round(ov, 1), os.path.getsize(p) // 1024, "KB")
    # 摆一台假机身检查
    dev = tbox(DEV_W, DEV_T, DEV_H, SLOT_Y, FLOOR_Z + 0.01)
    print("dev∩stand", round(trimesh.boolean.intersection([dev, s], engine="manifold").volume, 3))
    dev.export("/tmp/claude-0/s/864081222298/scratchpad/x4dev.stl")
    # 重心检查：机身重心投影要在底板里
    cg = dev.center_mass; print("device CG y", round(cg[1], 1), "base depth", BD)
