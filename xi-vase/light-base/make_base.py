"""双喜花瓶 · 发光底座 v4（按实测零件）
零件（3 个打印件）：
  1. xi_base_sleeve_TPU.stl   外套：半透明 TPU，开口朝上直接打，没有悬空
  2. xi_base_top_plug.stl     顶盖 + 凸起插头（插进花瓶里面 8 mm）：白色 PLA/TPU，平放打
  3. xi_base_plate_PLA.stl    底板：PLA，装电池座、电路板、2 条灯丝卡座，从下面卡进外套
实测：电池座 78×21×21，电路板约 36×18（Type-C 在弧形长边中间），灯丝 80 mm × 2 条（前后各一）
坐标：x 左右，y 前后（+y 背面），z 向上
"""
import numpy as np, trimesh, os
from shapely.geometry import box, Point
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__))
VASE_IN_X, VASE_IN_Y = 80.0, 52.15        # 花瓶内口（从花瓶模型量）
CLR = 0.4
OUT_X, OUT_Y, OUT_R = 100.0, 72.0, 3.0    # 外形
WALL, LEDGE = 2.5, 2.0
IN_X, IN_Y = OUT_X - 2 * WALL, OUT_Y - 2 * WALL           # 上段内口 95 × 67（顶盖位）
LO_X, LO_Y = IN_X - 2 * LEDGE, IN_Y - 2 * LEDGE           # 下段内腔 91 × 63
TOP_Z, TOP_T = 28.0, 2.0                  # 顶盖底面高度、厚度
H = TOP_Z + TOP_T                         # 外套高 30
PLUG_H, PLUG_W = 8.0, 2.0
PLATE_T = 3.0
BAT_L, BAT_W, BAT_H, BAT_Y = 78.0, 21.0, 21.0, -8.5        # 电池座（实测）
BRD_W, BRD_D, BRD_X = 36.0, 18.0, 10.0                    # 电路板（实测约值）
PAD_H, PCB_T = 2.0, 1.0
USB_Z = PLATE_T + PAD_H + PCB_T + 1.6                     # Type-C 中心高度
FIL_L, FIL_Z = 80.0, 14.0
FIL_Y = (-25.0, 25.0)                                     # 2 条灯丝：前、后各一条

def rrect(l, w, r): return box(-l / 2, -w / 2, l / 2, w / 2).buffer(-r).buffer(r, quad_segs=8) if r > 0 else box(-l / 2, -w / 2, l / 2, w / 2)
def prism(poly, z0, z1):
    m = trimesh.creation.extrude_polygon(poly, z1 - z0); m.apply_translation([0, 0, z0]); return m
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
def ywall_hole(w, h, x, z):               # 穿过背面墙的圆角长孔
    s = prism(rrect(w, h, h / 2 - 0.01), -8, 8)
    s.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    s.apply_translation([x, OUT_Y / 2, z]); return s

def sleeve():
    s = prism(rrect(OUT_X, OUT_Y, OUT_R), 0, H)
    s = D(s, prism(rrect(IN_X, IN_Y, 0.6), TOP_Z, H + 1))
    s = D(s, prism(rrect(LO_X, LO_Y, 0.6), -1, TOP_Z + 0.01))
    s = D(s, D(prism(rrect(OUT_X + 2, OUT_Y + 2, 3), H - 0.8, H + 1), prism(rrect(OUT_X - 1.6, OUT_Y - 1.6, 2.2), H - 2, H + 2)))
    s = D(s, ywall_hole(13.0, 7.5, BRD_X, USB_Z))                       # 充电孔：插头外壳也进得去
    s = D(s, prism(rrect(LO_X + 1.6, LO_Y + 1.6, 1.4), PLATE_T - 1.6, PLATE_T - 0.6))   # 底板卡槽
    return s

def top_plug():
    top = prism(rrect(IN_X - 0.6, IN_Y - 0.6, 0.6), 0, TOP_T)
    PX, PY = VASE_IN_X - 2 * CLR, VASE_IN_Y - 2 * CLR
    ring = D(prism(rrect(PX, PY, 1.0), TOP_T - 0.01, TOP_T + PLUG_H), prism(rrect(PX - 2 * PLUG_W, PY - 2 * PLUG_W, 0.6), 0.5, TOP_T + PLUG_H + 1))
    for k in range(4):                                                  # 插头顶边外倒角
        ring = D(ring, D(prism(rrect(PX + 2, PY + 2, 1), TOP_T + PLUG_H - 1.2 + k * 0.3, TOP_T + PLUG_H + 1), prism(rrect(PX - k * 0.6 - 0.3, PY - k * 0.6 - 0.3, 0.6), 0, TOP_T + PLUG_H + 2)))
    return U([top, ring])

def board_poly():
    return affinity.translate(box(-BRD_W / 2, -BRD_D / 2, BRD_W / 2, BRD_D / 2).intersection(Point(0, -38).buffer(56.5, 96)), BRD_X, LO_Y / 2 - BRD_D / 2 - 2.6)

def plate():
    inn = rrect(LO_X - 0.4, LO_Y - 0.4, 0.6)
    p = prism(inn, 0, PLATE_T)
    ridge = D(prism(inn.buffer(0.6), PLATE_T - 1.4, PLATE_T - 0.8), prism(inn.buffer(-0.5), 0, PLATE_T))
    parts = [p, ridge]
    # 电池座：两端挡块 + 两侧矮边，中间 M3 螺丝孔（电池座底部本来就有孔）
    bx0, bx1, by0, by1 = -BAT_L / 2 - 0.3, BAT_L / 2 + 0.3, BAT_Y - BAT_W / 2 - 0.3, BAT_Y + BAT_W / 2 + 0.3
    parts += [prism(box(bx0 - 2, by0 - 2, bx0, by1 + 2), PLATE_T, PLATE_T + 8), prism(box(bx1, by0 - 2, bx1 + 2, by1 + 2), PLATE_T, PLATE_T + 8),
              prism(box(bx0, by0 - 2, bx1, by0), PLATE_T, PLATE_T + 3), prism(box(bx0, by1, bx1, by1 + 2), PLATE_T, PLATE_T + 3)]
    # 电路板：一圈 2 mm 高的围边 + 2 个垫块
    bp = board_poly()
    rim = D(prism(bp.buffer(2.3), PLATE_T, PLATE_T + PAD_H + 2), prism(bp.buffer(0.4), PLATE_T - 1, PLATE_T + 9))
    rim = D(rim, prism(box(BRD_X - 6, 0, BRD_X + 6, 40), PLATE_T, PLATE_T + 9))          # Type-C 那边开口
    pads = [prism(Point(BRD_X + sx, bp.centroid.y).buffer(2.5, 16), PLATE_T, PLATE_T + PAD_H) for sx in (-12, 12)]
    parts += [rim] + pads
    # 灯丝卡座：每条灯丝 2 根柱子，顶上 2.4 mm 宽的槽
    for y in FIL_Y:
        for x in (-34, 34):
            c = prism(rrect(5, 5, 1.2), PLATE_T, FIL_Z + 1.5)
            c = D(c, prism(box(-3, -1.2, 3, 1.2), FIL_Z - 0.8, FIL_Z + 3))
            c.apply_translation([x, y, 0]); parts.append(c)
    p = U(parts)
    hole = prism(Point(0, BAT_Y).buffer(1.7, 24), -1, PLATE_T + 1)
    csk = trimesh.creation.cone(radius=3.2, height=3.2, sections=24); csk.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])); csk.apply_translation([0, BAT_Y, 1.7])
    return D(D(p, hole), csk)

def mock():
    bat = prism(rrect(BAT_L, BAT_W, 3), PLATE_T, PLATE_T + BAT_H); bat.apply_translation([0, BAT_Y, 0])
    bp = board_poly()
    brd = U([prism(bp, PLATE_T + PAD_H, PLATE_T + PAD_H + PCB_T),
             prism(box(BRD_X - 4.5, bp.bounds[3] - 5, BRD_X + 4.5, bp.bounds[3] + 2.5), USB_Z - 1.6, USB_Z + 1.6)])
    fils = []
    for y in FIL_Y:
        f = prism(box(-FIL_L / 2, y - 1, FIL_L / 2, y + 1), FIL_Z - 0.6, FIL_Z + 0.6); fils.append(f)
    return bat, brd, trimesh.util.concatenate(fils)

if __name__ == "__main__":
    s, t, p = sleeve(), top_plug(), plate()
    bat, brd, fil = mock()
    for n, m in (("sleeve", s), ("top", t), ("plate", p)):
        print(n, m.is_watertight, m.extents.round(2), len(m.faces))
    # 打印文件
    s.export(os.path.join(HERE, "xi_base_sleeve_TPU.stl"))
    t.export(os.path.join(HERE, "xi_base_top_plug.stl"))
    p.export(os.path.join(HERE, "xi_base_plate_PLA.stl"))
    # 预览用（组装位置）
    out = os.environ.get("OUT")
    if out:
        t2 = t.copy(); t2.apply_translation([0, 0, TOP_Z])
        for n, m in (("sleeve", s), ("diffuser", t2), ("plate", p), ("bat", bat), ("brd", brd), ("fil", fil)):
            m.export(os.path.join(out, f"lb_{n}.stl"))
