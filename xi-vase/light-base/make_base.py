"""双喜花瓶 · 发光底座（概念版，尺寸待电路板实测后再定）
外壳：透明/白色 TPU，倒过来打（顶面贴平台）
底板：PLA，装 18650、电路板、LED 灯丝卡座
坐标：x 左右，y 前后（+y 是背面），z 向上
"""
import numpy as np, trimesh, os
from shapely.geometry import box, Point
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__))
L, Wd, Hh, R = 100.0, 72.0, 32.0, 6.0          # 外形
WALL, TOP = 2.5, 2.5                            # TPU 壁厚、顶厚
PLATE_T = 3.0
BAT_L, BAT_W, BAT_H = 77.0, 21.0, 20.0          # 18650 电池座
BRD_W, BRD_D, BRD_T = 45.0, 25.0, 1.6           # 电路板（估计，等实测）
FIL_Z, FIL_LEN = 22.0, 130.0                    # 灯丝高度、长度
USB_W, USB_H, USB_Z = 11.0, 5.0, PLATE_T + 4.0  # Type-C 孔

def rrect(l, w, r): return box(-l / 2, -w / 2, l / 2, w / 2).buffer(-r).buffer(r, quad_segs=8)
def prism(poly, z0, z1):
    m = trimesh.creation.extrude_polygon(poly, z1 - z0); m.apply_translation([0, 0, z0]); return m
B = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")

def shell():
    out = rrect(L, Wd, R); inn = rrect(L - 2 * WALL, Wd - 2 * WALL, R - WALL)
    s = D(prism(out, 0, Hh), prism(inn, -1, Hh - TOP))
    # 顶边小圆角（用台阶近似倒角）
    for k, dz in enumerate((0.6, 1.2)):
        ring = D(prism(out, Hh - dz, Hh + 1), prism(out.buffer(-(1.2 - k * 0.6)), Hh - dz - 1, Hh + 2))
        s = D(s, ring)
    # 背面 Type-C 孔（圆角长孔）
    slot = prism(rrect(USB_W, USB_H, 2.2), -5, 5)
    slot.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    slot.apply_translation([12, Wd / 2, USB_Z])
    s = D(s, slot)
    # 内壁卡槽（底板卡进去）
    groove = D(prism(inn.buffer(0.8), PLATE_T - 1.6, PLATE_T - 0.4), prism(inn, PLATE_T - 2, PLATE_T + 1))
    return D(s, groove)

def plate_parts():
    inn = rrect(L - 2 * WALL - 0.4, Wd - 2 * WALL - 0.4, R - WALL)
    p = prism(inn, 0, PLATE_T)
    ridge = D(prism(inn.buffer(0.7), PLATE_T - 1.4, PLATE_T - 0.6), prism(inn.buffer(-0.5), 0, PLATE_T))
    p = B([p, ridge])
    feet = [prism(Point(x, y).buffer(4, 24), -1.0, 0.01) for x in (-40, 40) for y in (-26, 26)]
    # 电池座卡爪
    by = -6.0
    clips = [prism(box(-BAT_L / 2 - 2, by - BAT_W / 2 - 2, -BAT_L / 2, by + BAT_W / 2 + 2), PLATE_T, PLATE_T + 8),
             prism(box(BAT_L / 2, by - BAT_W / 2 - 2, BAT_L / 2 + 2, by + BAT_W / 2 + 2), PLATE_T, PLATE_T + 8)]
    # 灯丝卡座：四根小柱，顶上有 U 槽
    posts = []
    LX, LY = L / 2 - WALL - 7, Wd / 2 - WALL - 7            # 灯丝环线（离外壳 7 mm）
    for (x, y, along_x) in [(-LX, 0, False), (LX, 0, False), (-20, -LY, True), (20, -LY, True), (-20, LY, True), (20, LY, True)]:
        c = prism(rrect(5, 5, 1.2), PLATE_T, FIL_Z + 1.5)
        slot = box(-3, -0.9, 3, 0.9) if along_x else box(-0.9, -3, 0.9, 3)
        c = D(c, prism(slot, FIL_Z - 0.6, FIL_Z + 3))
        c.apply_translation([x, y, 0]); posts.append(c)
    # 电路板支撑
    bx, byy = 12, Wd / 2 - WALL - BRD_D / 2 - 1
    stand = [prism(Point(bx + sx, byy + sy).buffer(2.2, 16), PLATE_T, PLATE_T + 3) for sx in (-16, 16) for sy in (-6,)]
    plate = B([p] + feet + clips + posts + stand)
    bat = prism(rrect(BAT_L, BAT_W, 3), PLATE_T, PLATE_T + BAT_H); bat.apply_translation([0, by, 0])
    brd_poly = affinity.translate(box(-BRD_W / 2, -BRD_D / 2, BRD_W / 2, BRD_D / 2).intersection(Point(0, -40).buffer(60, 64)), bx, byy)
    brd = prism(brd_poly, PLATE_T + 3, PLATE_T + 3 + BRD_T)
    usb = prism(box(bx - 4.5, Wd / 2 - WALL - 8, bx + 4.5, Wd / 2 - WALL + 0.5), PLATE_T + 4.6, PLATE_T + 7.8)
    chip = prism(box(bx - 5, byy - 6, bx + 5, byy + 2), PLATE_T + 4.6, PLATE_T + 6)
    fils = []
    LX, LY, RC = L / 2 - WALL - 7, Wd / 2 - WALL - 7, 8.0
    loop = rrect(2 * LX, 2 * LY, RC).exterior            # 两条 130 mm 灯丝绕一圈，各走半圈
    n = 120; pts = [loop.interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, n + 1)]
    for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
        seg = trimesh.creation.cylinder(radius=1.0, height=float(np.hypot(xb - xa, yb - ya)) + 0.3, sections=10)
        seg.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
        seg.apply_transform(trimesh.transformations.rotation_matrix(np.arctan2(yb - ya, xb - xa), [0, 0, 1]))
        seg.apply_translation([(xa + xb) / 2, (ya + yb) / 2, FIL_Z + 0.4]); fils.append(seg)
    print("灯丝环线总长", round(loop.length, 1), "mm（2 条 × 130 mm）")
    return plate, bat, trimesh.util.concatenate([brd, chip]), usb, trimesh.util.concatenate(fils)

if __name__ == "__main__":
    s = shell(); plate, bat, brd, usb, fil = plate_parts()
    print("shell", s.is_watertight, s.extents.round(1), "plate", plate.is_watertight, plate.extents.round(1))
    out = os.environ.get("OUT", HERE)
    for n, m in (("shell", s), ("plate", plate), ("bat", bat), ("brd", brd), ("usb", usb), ("fil", fil)):
        m.export(os.path.join(out, f"lb_{n}.stl"))
