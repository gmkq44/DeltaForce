"""X4 Pro 阅读器底座 v4：照原装照片（含磁吸充电头的样子）。
- 前面托槽：阅读器几乎直立（后仰 8°），底边站在槽底；前沿中间低、两端高。
- 后墙顶部一条横槽：磁吸充电头（金属圆条 ≈ Ø8 × 31）横躺在里面，触点面朝前、从后墙中间的 U 形缺口露出来，贴住阅读器背面的触点。
- USB-C 插头从充电头右端插入，线沿后墙顶的槽从右边出去。
所有尺寸从照片估算，可用环境变量调整。"""
import os, numpy as np, trimesh
from shapely.geometry import Polygon, box
HERE = os.path.dirname(os.path.abspath(__file__))
E = lambda k, v: float(os.environ.get(k, v))
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
I = lambda a, b: trimesh.boolean.intersection([a, b], engine="manifold")
DEV_W, DEV_H, DEV_T = 69.0, 111.0, 5.95
SW = DEV_W + 1.4                         # 托槽内宽
TILT = np.radians(E("TILT", 8.0))
BW, BD = SW + 2 * 3.5, E("BD", 64.0)     # 外宽 77.4，深 64
TOP = E("TOP", 21.0)                     # 后平台高
FLOOR = 3.0                              # 槽底
FY0 = 3.0                                # 前壁厚
TRAY_D = DEV_T + 4.0                     # 托槽前后（槽底处）
FRONT_LO, FRONT_HI = 10.0, 15.0          # 前沿中间 / 两端高度
# 磁吸充电头（照片估算）
BAR_R = E("BAR_D", 8.0) / 2 + 0.4        # 圆条半径（含间隙）
BAR_L = E("BAR_L", 31.0) + 1.0           # 圆条长
PLUG_W, PLUG_H = 13.0, 8.0               # USB-C 插头槽 宽 × 高
NOTCH_W = E("NOTCH_W", 22.0)             # 后墙 U 缺口宽（触点面露出）
def side_prism(poly_yz, x0, x1):
    m = trimesh.creation.extrude_polygon(poly_yz, x1 - x0)
    m.apply_transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)); return m
def front_prism(poly_xz, y0, y1):
    m = trimesh.creation.extrude_polygon(poly_xz, y1 - y0)
    m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0], [0, 0, 0, 1]], float)); return m
def rr(w, d, r, y0=0.0): return box(-w / 2, y0, w / 2, y0 + d).buffer(-r).buffer(r, 48)
t = np.tan(TILT)
BACK_Y = FY0 + TRAY_D                    # 托槽后壁（槽底处）
def back_face_y(z): return BACK_Y + (z - FLOOR) * t
BAR_Z = TOP - BAR_R + 0.6                # 圆条中心高度（顶面略低于平台）
BAR_Y = back_face_y(BAR_Z) + BAR_R - 1.2 # 圆条前缘比后壁突出 1.2 mm（触点面贴住阅读器）
def stand():
    c = 1.5
    prof = Polygon([(0, 0), (BD, 0), (BD, TOP - c), (BD - c, TOP), (0 + c, TOP), (0, TOP - c)])
    body = I(side_prism(prof, -BW / 2, BW / 2), trimesh.creation.extrude_polygon(rr(BW, BD, 10), 40))
    body = U([body, trimesh.creation.extrude_polygon(rr(BW + 2.0, BD + 2.0, 11, -1.0), 2.0)])      # 底边小裙边
    # 托槽（后壁后仰）
    tray = Polygon([(FY0, FLOOR), (BACK_Y, FLOOR), (back_face_y(60), 60), (FY0, 60)])
    body = D(body, side_prism(tray, -SW / 2, SW / 2))
    # 前沿：两端高 15，中间低 10（斜坡过渡）；侧壁到 15
    lo = Polygon([(-SW / 2 + 9, FRONT_LO), (SW / 2 - 9, FRONT_LO), (SW / 2 - 4, FRONT_HI), (SW / 2 + 10, FRONT_HI), (SW / 2 + 10, 40), (-SW / 2 - 10, 40), (-SW / 2 - 10, FRONT_HI), (-SW / 2 + 4, FRONT_HI)])
    body = D(body, front_prism(lo, -1, FY0 + 0.01))
    side_cut = Polygon([(-1, FRONT_HI), (BACK_Y - 0.5, FRONT_HI), (back_face_y(TOP) + 0.5, TOP + 1), (-1, TOP + 1)])
    body = D(body, side_prism(side_cut, -BW, BW))
    # 充电头横槽（顶部开口，直接放进去）
    bar = trimesh.creation.cylinder(radius=BAR_R, height=BAR_L, sections=48)
    bar.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0])); bar.apply_translation([0, BAR_Y, BAR_Z])
    above = trimesh.creation.box([BAR_L, 2 * BAR_R, 20]); above.apply_translation([0, BAR_Y, BAR_Z + 10])
    body = D(body, U([bar, above]))
    # 后墙 U 缺口：触点面从这里朝前露出
    notch = trimesh.creation.box([NOTCH_W, BAR_Y - BACK_Y + 4, 40]); notch.apply_translation([0, (BACK_Y + BAR_Y) / 2 - 1, BAR_Z - 5.0 + 20])
    body = D(body, notch)
    # USB-C 插头 + 线：从圆条右端一直通到右边外面
    plug = trimesh.creation.box([BW, PLUG_W, PLUG_H + 20]); plug.apply_translation([BAR_L / 2 + BW / 2 - 0.5, BAR_Y, BAR_Z - PLUG_H / 2 + (PLUG_H + 20) / 2])
    body = D(body, plug)
    for x in (-28, 28):
        for y in (12, BD - 12):
            body = D(body, trimesh.creation.cylinder(radius=5.2, height=1.6, sections=48).apply_translation([x, y, 0]))
    return body
def device():
    b = trimesh.creation.box([DEV_W, DEV_T, DEV_H]); b.apply_translation([0, -DEV_T / 2, DEV_H / 2])
    b.apply_transform(trimesh.transformations.rotation_matrix(-TILT, [1, 0, 0])); b.apply_translation([0, BACK_Y - 1.25, FLOOR + 0.05]); return b
def adapter():
    bar = trimesh.creation.cylinder(radius=4.0, height=31, sections=48); bar.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0])); bar.apply_translation([0, BAR_Y, BAR_Z])
    face = trimesh.creation.box([18.5, 3, 6.5]); face.apply_translation([0, BAR_Y - 4.0, BAR_Z - 1.5])
    plug = trimesh.creation.box([18, 12, 7]); plug.apply_translation([15.5 + 9, BAR_Y, BAR_Z - 0.5])
    return [U([bar, face]), plug]
if __name__ == "__main__":
    s = stand(); nn = s.face_normals; c = s.triangles_center
    ov = s.area_faces[(nn[:, 2] < -0.72) & (c[:, 2] > 2.2)].sum()
    p = os.path.join(HERE, "x4pro_stand.stl"); s.export(p)
    dv = device(); ad = adapter()
    print(s.is_watertight, s.extents.round(1), "overhang", round(ov, 1), os.path.getsize(p) // 1024, "KB")
    print("dev∩stand", round(I(dv, s).volume, 2), "adapter∩stand", round(I(ad[0], s).volume, 2), "plug∩stand", round(I(ad[1], s).volume, 2))
    print(f"触点中心高度（离阅读器底边）≈ {BAR_Z - 1.5 - FLOOR:.1f} mm；CG y {dv.center_mass[1]:.1f}")
    sp = "/tmp/claude-0/s/864081222298/scratchpad/"
    dv.export(sp + "x4dev.stl"); ad[0].export(sp + "x4ad.stl"); ad[1].export(sp + "x4plug.stl")
