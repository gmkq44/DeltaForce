"""双喜花瓶 · 发光底座 v3（底座凸起插进花瓶里面）
- 外套：TPU，正着打（开口朝上），只有四面墙，没有悬空，好打
- 顶盖 = 柔光板 + 凸起的插头（一个 8 mm 高的方框），插进花瓶底部里面；平放打印，没有悬空
- 顶盖放在外套内壁的台阶上，和外套顶面齐平
- 底板：PLA，装 18650、电路板、灯丝卡座，从下面卡进外套
坐标：x 左右，y 前后（+y 背面），z 向上
"""
import numpy as np, trimesh, os
from shapely.geometry import box, Point
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__))
VASE_X, VASE_Y = 94.0, 66.15             # 花瓶外形
CLR = 0.4                                 # 每边间隙
WALL = 2.5
PLUG_H, PLUG_W = 8.0, 2.0                 # 凸起插头高度、壁厚
VASE_IN_X, VASE_IN_Y = 80.0, 52.15       # 花瓶内口（实测模型）
LEDGE = 2.0                               # 内壁台阶宽度（柔光板搁在上面）
DIFF_T = 2.0                              # 柔光板厚
DIFF_Z = 28.0                             # 顶盖底面高度
H = DIFF_Z + DIFF_T                       # 外套高 30（插头再凸出 8）
PLATE_T = 3.0
BAT_L, BAT_W, BAT_H = 77.0, 21.0, 20.0
BRD_W, BRD_D, BRD_T = 45.0, 25.0, 1.6     # 电路板（估计，等实测）
FIL_Z = 14.0
USB_W, USB_H, USB_Z = 11.0, 5.0, PLATE_T + 4.0

IN_X, IN_Y = 95.0, 67.0                                  # 上段内口（顶盖位）
OUT_X, OUT_Y = 100.0, 72.0                               # 外形
LO_X, LO_Y = IN_X - 2 * LEDGE, IN_Y - 2 * LEDGE          # 下段内腔 90.8 × 62.95

def rrect(l, w, r): return box(-l / 2, -w / 2, l / 2, w / 2).buffer(-r).buffer(r, quad_segs=8) if r > 0 else box(-l / 2, -w / 2, l / 2, w / 2)
def prism(poly, z0, z1):
    m = trimesh.creation.extrude_polygon(poly, z1 - z0); m.apply_translation([0, 0, z0]); return m
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")

def sleeve():
    s = prism(rrect(OUT_X, OUT_Y, 3.0), 0, H)
    s = D(s, prism(rrect(IN_X, IN_Y, 0.6), DIFF_Z, H + 1))                 # 上段：花瓶插口 + 柔光板位
    s = D(s, prism(rrect(LO_X, LO_Y, 0.6), -1, DIFF_Z + 0.01))             # 下段：电子零件
    # 顶边外侧小倒角
    s = D(s, D(prism(rrect(OUT_X + 2, OUT_Y + 2, 3), H - 0.8, H + 1), prism(rrect(OUT_X - 1.6, OUT_Y - 1.6, 2.2), H - 2, H + 2)))
    # 背面 Type-C 孔
    slot = prism(rrect(USB_W, USB_H, 2.2), -6, 6)
    slot.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    slot.apply_translation([12, OUT_Y / 2, USB_Z]); s = D(s, slot)
    # 底部内壁卡槽（底板卡进去）
    s = D(s, prism(rrect(LO_X + 1.6, LO_Y + 1.6, 1.4), PLATE_T - 1.6, PLATE_T - 0.4))
    return s

def diffuser():
    top = prism(rrect(IN_X - 0.6, IN_Y - 0.6, 0.6), DIFF_Z, DIFF_Z + DIFF_T)
    PX, PY = VASE_IN_X - 2 * CLR, VASE_IN_Y - 2 * CLR                 # 插头外形 79.2 × 51.35
    ring = D(prism(rrect(PX, PY, 1.0), H - 0.01, H + PLUG_H), prism(rrect(PX - 2 * PLUG_W, PY - 2 * PLUG_W, 0.6), H - 1, H + PLUG_H + 1))
    # 插头顶边外侧倒角 1.2 mm，方便套进去
    cham = D(prism(rrect(PX + 2, PY + 2, 1), H + PLUG_H - 1.2, H + PLUG_H + 1), prism(rrect(PX - 1.2, PY - 1.2, 0.6), H + PLUG_H - 2, H + PLUG_H + 2))
    for k in range(4):
        cham_k = D(prism(rrect(PX + 2, PY + 2, 1), H + PLUG_H - 1.2 + k * 0.3, H + PLUG_H + 1), prism(rrect(PX - k * 0.6 - 0.3, PY - k * 0.6 - 0.3, 0.6), H, H + PLUG_H + 2))
        ring = D(ring, cham_k)
    return U([top, ring])

def plate_parts():
    inn = rrect(LO_X - 0.4, LO_Y - 0.4, 0.6)
    p = prism(inn, 0, PLATE_T)
    ridge = D(prism(inn.buffer(0.7), PLATE_T - 1.4, PLATE_T - 0.6), prism(inn.buffer(-0.5), 0, PLATE_T))
    feet = [prism(Point(x, y).buffer(4, 24), -1.0, 0.01) for x in (-38, 38) for y in (-24, 24)]
    by = -4.0
    clips = [prism(box(-BAT_L / 2 - 2, by - BAT_W / 2 - 2, -BAT_L / 2, by + BAT_W / 2 + 2), PLATE_T, PLATE_T + 8),
             prism(box(BAT_L / 2, by - BAT_W / 2 - 2, BAT_L / 2 + 2, by + BAT_W / 2 + 2), PLATE_T, PLATE_T + 8)]
    LX, LY = LO_X / 2 - 7, LO_Y / 2 - 7
    posts = []
    for (x, y, ax) in [(-LX, 0, False), (LX, 0, False), (-20, -LY, True), (20, -LY, True), (-20, LY, True), (20, LY, True)]:
        c = prism(rrect(5, 5, 1.2), PLATE_T, FIL_Z + 1.5)
        c = D(c, prism(box(-3, -0.9, 3, 0.9) if ax else box(-0.9, -3, 0.9, 3), FIL_Z - 0.6, FIL_Z + 3))
        c.apply_translation([x, y, 0]); posts.append(c)
    bx, byy = 12, LO_Y / 2 - BRD_D / 2 - 0.5
    stand = [prism(Point(bx + sx, byy - 6).buffer(2.2, 16), PLATE_T, PLATE_T + 3) for sx in (-16, 16)]
    plate = U([p, ridge] + feet + clips + posts + stand)
    bat = prism(rrect(BAT_L, BAT_W, 3), PLATE_T, PLATE_T + BAT_H); bat.apply_translation([0, by, 0])
    brd_poly = affinity.translate(box(-BRD_W / 2, -BRD_D / 2, BRD_W / 2, BRD_D / 2).intersection(Point(0, -40).buffer(60, 64)), bx, byy)
    brd = U([prism(brd_poly, PLATE_T + 3, PLATE_T + 3 + BRD_T),
             prism(box(bx - 4.5, OUT_Y / 2 - WALL - 8, bx + 4.5, OUT_Y / 2 - WALL + 0.5), PLATE_T + 4.6, PLATE_T + 7.8)])
    loop = rrect(2 * LX, 2 * LY, 8.0).exterior
    pts = [loop.interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, 121)]
    fils = []
    for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
        seg = trimesh.creation.cylinder(radius=1.0, height=float(np.hypot(xb - xa, yb - ya)) + 0.3, sections=10)
        seg.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
        seg.apply_transform(trimesh.transformations.rotation_matrix(np.arctan2(yb - ya, xb - xa), [0, 0, 1]))
        seg.apply_translation([(xa + xb) / 2, (ya + yb) / 2, FIL_Z + 0.4]); fils.append(seg)
    print("灯丝环线", round(loop.length), "mm")
    return plate, bat, brd, trimesh.util.concatenate(fils)

if __name__ == "__main__":
    s, dfu = sleeve(), diffuser(); plate, bat, brd, fil = plate_parts()
    print("sleeve", s.is_watertight, s.extents.round(2), "diffuser", dfu.extents.round(2), "plate", plate.is_watertight, plate.extents.round(1))
    out = os.environ.get("OUT", HERE)
    for n, m in (("sleeve", s), ("diffuser", dfu), ("plate", plate), ("bat", bat), ("brd", brd), ("fil", fil)):
        m.export(os.path.join(out, f"lb_{n}.stl"))
