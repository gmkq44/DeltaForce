"""X4 Pro 阅读器底座 v2（竖放，像原装：前低后高的一块）。
机身 69 × 111 × 5.95 mm。槽后面中间有一个凹位放磁吸充电头，底下有走线槽通到后面。"""
import os, numpy as np, trimesh
from shapely.geometry import Polygon, box
HERE = os.path.dirname(os.path.abspath(__file__))
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
DEV_W, DEV_H, DEV_T = 69.0, 111.0, 5.95
SW, ST = DEV_W + 1.4, DEV_T + 1.5             # 槽 70.4 × 7.45
TILT = np.radians(12.0)
BW, BD = 84.0, 70.0                           # 底座宽、深
FRONT_H, BACK_H = 12.0, 24.0                  # 前沿高、后靠高
FLOOR_Z, SLOT_Y = 4.0, 17.0                   # 槽底高度、槽底中心离前边
# 充电头凹位（可用环境变量改）：宽 × 进深 × 高
PW = float(os.environ.get("PW", 34)); PD = float(os.environ.get("PD", 13)); PH = float(os.environ.get("PH", 20))
CW, CH = 11.0, 7.0                            # 底部走线槽
def side_prism(poly_yz, x0, x1):
    """在 YZ 平面画截面，沿 X 拉伸。"""
    m = trimesh.creation.extrude_polygon(poly_yz, x1 - x0)          # 截面在 XY，拉伸沿 Z
    m.apply_transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float))  # (y,z,x)
    return m
def stand():
    # 侧面轮廓：前沿 12 高，后面 24 高，中间斜过渡；顶边小倒角
    prof = Polygon([(0, 0), (BD, 0), (BD, BACK_H - 2), (BD - 2, BACK_H), (SLOT_Y + 8, BACK_H), (SLOT_Y + 2, FRONT_H), (2, FRONT_H), (0, FRONT_H - 2)])
    body = side_prism(prof, -BW / 2, BW / 2)
    # 俯视圆角
    foot = box(-BW / 2, 0, BW / 2, BD).buffer(-10).buffer(10, 32)
    body = trimesh.boolean.intersection([body, trimesh.creation.extrude_polygon(foot, 40)], engine="manifold")
    # 槽：往后仰 12°
    t = np.tan(TILT); top = 60
    slot = Polygon([(SLOT_Y - ST / 2, FLOOR_Z), (SLOT_Y + ST / 2, FLOOR_Z), (SLOT_Y + ST / 2 + top * t, FLOOR_Z + top), (SLOT_Y - ST / 2 + top * t, FLOOR_Z + top)])
    body = D(body, side_prism(slot, -SW / 2, SW / 2))
    # 充电头凹位：在槽后面中间，从底面打通（不用支撑），顶部 45° 斜顶
    y0 = SLOT_Y + ST / 2 - 0.5
    pk = Polygon([(y0, -1), (y0 + PD, -1), (y0 + PD, FLOOR_Z + PH - PD * 0.0 - 6), (y0 + PD - 6, FLOOR_Z + PH), (y0 + (FLOOR_Z + PH) * t, FLOOR_Z + PH), (y0, FLOOR_Z)])
    pk = pk.union(Polygon([(y0 - 1, -1), (y0 + 1, -1), (y0 + 1, FLOOR_Z), (y0 - 1, FLOOR_Z)])) if False else pk
    body = D(body, side_prism(pk, -PW / 2, PW / 2))
    # 走线槽：底面一条槽从凹位通到后面
    body = D(body, side_prism(Polygon([(y0 + 2, -1), (BD + 1, -1), (BD + 1, CH), (y0 + 2, CH)]), -CW / 2, CW / 2))
    # 防滑垫凹位
    for x in (-30, 30):
        for y in (12, BD - 12):
            body = D(body, trimesh.creation.cylinder(radius=5.2, height=1.6, sections=48).apply_translation([x, y, 0]))
    return body
def device():
    b = trimesh.creation.box([DEV_W, DEV_T, DEV_H]); b.apply_translation([0, 0, DEV_H / 2])
    b.apply_transform(trimesh.transformations.rotation_matrix(-TILT, [1, 0, 0])); b.apply_translation([0, SLOT_Y, FLOOR_Z + DEV_T / 2 * np.sin(TILT) + 0.02]); return b
if __name__ == "__main__":
    s = stand(); nn = s.face_normals; c = s.triangles_center
    ov = s.area_faces[(nn[:, 2] < -0.72) & (c[:, 2] > 1.7)].sum()
    p = os.path.join(HERE, "x4pro_stand.stl"); s.export(p)
    dv = device(); print(s.is_watertight, s.extents.round(1), "overhang", round(ov, 1), os.path.getsize(p) // 1024, "KB", "dev∩stand", round(trimesh.boolean.intersection([dv, s], engine="manifold").volume, 3))
    print("device CG y", round(dv.center_mass[1], 1))
    dv.export("/tmp/claude-0/s/864081222298/scratchpad/x4dev.stl")
