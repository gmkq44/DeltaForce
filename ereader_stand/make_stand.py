"""X4 Pro 阅读器底座 v3：照原装照片的样子——后面一大块平台，前面一个带围边的托槽，后墙中间一个 U 形缺口（放磁吸充电头），底下走线槽通到后面。
原装比 10 cm 深，打印机放不下，所以深度压到 10 cm。机身 69 × 111 × 5.95 mm。"""
import os, numpy as np, trimesh
from shapely.geometry import Polygon, box
HERE = os.path.dirname(os.path.abspath(__file__))
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
I = lambda a, b: trimesh.boolean.intersection([a, b], engine="manifold")
DEV_W, DEV_H, DEV_T = 69.0, 111.0, 5.95
SW = DEV_W + 1.4                               # 托槽内宽 70.4
TILT = np.radians(12.0)
BW, BD = 82.0, 100.0                           # 宽、深
TOP, RIM = 20.0, 14.0                          # 后平台高、前围边高
FLOOR = 4.0                                    # 托槽底
PY0, PY1 = 5.0, 30.0                           # 托槽前后（顶部位置）
NW, NZ, ND = 30.0, 8.0, 12.0                   # 后墙 U 缺口：宽、缺口底高度、往后挖深
CW, CH = 11.0, 7.0                             # 底部走线槽
def side_prism(poly_yz, x0, x1):
    m = trimesh.creation.extrude_polygon(poly_yz, x1 - x0)
    m.apply_transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)); return m
def rr(w, d, r, y0=0.0): return box(-w / 2, y0, w / 2, y0 + d).buffer(-r).buffer(r, 48)
def stand():
    t = np.tan(TILT)
    # 侧面轮廓：后平台 20 高，前围边 14 高，顶边倒角 1.5
    c = 1.5
    prof = Polygon([(0, 0), (BD, 0), (BD, TOP - c), (BD - c, TOP), (PY1 + 2, TOP), (PY1 - 1, TOP - 3), (PY1 - 1, RIM), (c, RIM), (0, RIM - c)])
    body = I(side_prism(prof, -BW / 2, BW / 2), trimesh.creation.extrude_polygon(rr(BW, BD, 12), 40))
    # 底部一圈小裙边（照片上底边外扩一点）
    skirt = trimesh.creation.extrude_polygon(rr(BW + 2.0, BD + 2.0, 13, -1.0), 2.0)
    body = U([body, skirt])
    # 托槽：前壁直，后壁往后仰 12°（阅读器靠在后壁上）
    pocket = Polygon([(PY0, FLOOR), (PY1 - (40 - FLOOR) * t * 0 - (TOP - FLOOR) * t, FLOOR), (PY1 + (40 - TOP) * t, 40), (PY0, 40)])
    body = D(body, side_prism(pocket, -SW / 2, SW / 2))
    # 槽底前面一道小坎，挡住阅读器底边不往前滑
    back_floor_y = PY1 - (TOP - FLOOR) * t
    ridge = side_prism(Polygon([(back_floor_y - DEV_T - 1.0 - 2.0, FLOOR - 0.1), (back_floor_y - DEV_T - 1.0, FLOOR - 0.1), (back_floor_y - DEV_T - 1.0, FLOOR + 2.5), (back_floor_y - DEV_T - 1.0 - 2.0, FLOOR + 2.5)]), -SW / 2, SW / 2)
    body = U([body, ridge])
    # 后墙 U 形缺口 + 充电头凹位（从底下打通，不用支撑）
    notch = Polygon([(back_floor_y - 1, NZ), (back_floor_y + ND, NZ), (back_floor_y + ND, 40), (back_floor_y - 1, 40)])
    body = D(body, side_prism(notch, -NW / 2, NW / 2))
    well = Polygon([(back_floor_y + 1, -1), (back_floor_y + ND, -1), (back_floor_y + ND, NZ + 0.1), (back_floor_y + 1, NZ + 0.1)])
    body = D(body, side_prism(well, -NW / 2 + 4, NW / 2 - 4))
    body = D(body, side_prism(Polygon([(back_floor_y + 2, -1), (BD + 2, -1), (BD + 2, CH), (back_floor_y + 2, CH)]), -CW / 2, CW / 2))
    for x in (-30, 30):
        for y in (12, BD - 12):
            body = D(body, trimesh.creation.cylinder(radius=5.2, height=1.6, sections=48).apply_translation([x, y, 0]))
    return body, back_floor_y
def device(bfy):
    b = trimesh.creation.box([DEV_W, DEV_T, DEV_H]); b.apply_translation([0, -DEV_T / 2, 0]); b.apply_translation([0, 0, DEV_H / 2])
    b.apply_transform(trimesh.transformations.rotation_matrix(-TILT, [1, 0, 0])); b.apply_translation([0, bfy - 0.3, FLOOR + 0.05]); return b
if __name__ == "__main__":
    s, bfy = stand(); nn = s.face_normals; c = s.triangles_center
    ov = s.area_faces[(nn[:, 2] < -0.72) & (c[:, 2] > 2.2)].sum()
    p = os.path.join(HERE, "x4pro_stand.stl"); s.export(p)
    dv = device(bfy)
    print(s.is_watertight, s.extents.round(1), "overhang", round(ov, 1), os.path.getsize(p) // 1024, "KB", "dev∩stand", round(I(dv, s).volume, 3), "CG y", round(dv.center_mass[1], 1))
    dv.export("/tmp/claude-0/s/864081222298/scratchpad/x4dev.stl")
