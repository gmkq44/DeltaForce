"""硬外套版（PETG / PLA）：底板和顶盖都从上面放进去，不用卡扣
- 底部一圈 1.6 mm 内缘托住底板（底板已打好，不用重打）
- z=28 一圈台阶托住顶盖
- 直立打印，开口朝上，没有悬空
"""
import os
from make_base import *

LIP_T = 1.6                       # 底部托边厚度（底板放在上面）
CAV_X, CAV_Y = LO_X + 1.4, LO_Y + 1.4      # 92.4 × 64.4：比底板（含凸边 91.8 × 63.8）每边宽 0.3
HOLE_X, HOLE_Y = 86.0, 58.0       # 底部开口：比底板本体 90.6 × 62.6 小，托得住

W = float(os.environ.get("PETG_W", "1.6"))   # 墙厚（内尺寸不变，外形跟着变小）
OX, OY = IN_X + 2 * W, IN_Y + 2 * W
BAND = LIP_T + PLATE_T + 1.0               # 底部定位圈高度（藏在底板后面）
LED = (IN_X - CAV_X) / 2                   # 顶盖台阶宽 1.3

def sleeve_rigid():
    s = prism(rrect(OX, OY, OUT_R), 0, H)
    s = D(s, prism(rrect(IN_X, IN_Y, 0.6), BAND, H + 1))              # 薄墙段：内口 95 × 67
    s = D(s, prism(rrect(CAV_X, CAV_Y, 0.8), LIP_T, BAND + 0.01))     # 底部定位圈：对准底板
    s = D(s, prism(rrect(HOLE_X, HOLE_Y, 3), -1, LIP_T + 0.01))       # 底部开口
    # 顶盖台阶：下面 45° 斜撑，不悬空
    n = 6
    for k in range(n):
        z0 = TOP_Z - LED + LED * k / n
        g = D(prism(rrect(IN_X, IN_Y, 0.6), z0, TOP_Z), prism(rrect(CAV_X + 2 * LED * (n - k - 0.5) / n, CAV_Y + 2 * LED * (n - k - 0.5) / n, 0.8), z0 - 1, TOP_Z + 1))
        s = U([s, g])
    s = D(s, D(prism(rrect(OX + 2, OY + 2, 3), H - 0.8, H + 1), prism(rrect(OX - 1.6, OY - 1.6, 2.2), H - 2, H + 2)))
    hole = ywall_hole(14.5, 9.5, BRD_X, USB_Z + LIP_T - 0.9); hole.apply_translation([0, OY / 2 - OUT_Y / 2, 0]); s = D(s, hole)   # v2：插头外壳碰到孔下沿 → 孔加大、往下 0.9
    return s

if __name__ == "__main__":
    s = sleeve_rigid()
    print("sleeve", s.is_watertight, s.extents.round(2), len(s.faces))
    s.export(os.path.join(HERE, "xi_base_sleeve_PETG.stl"))
    # 干涉检查
    p = plate(); bat, brd, fil = mock(); t = top_plug()
    for m in (p, bat, brd, fil): m.apply_translation([0, 0, LIP_T])
    t.apply_translation([0, 0, TOP_Z])
    for n, m in (("plate", p), ("bat", bat), ("brd", brd), ("fil", fil), ("top", t)):
        i = trimesh.boolean.intersection([s, m], engine="manifold")
        print(n, "overlap", round(abs(i.volume), 3) if len(i.faces) else 0, "top z", round(m.bounds[1][2], 2))
    n = s.face_normals; c = s.triangles_center
    print("overhang mm2", round(s.area_faces[(n[:, 2] < -0.72) & (c[:, 2] > 0.3)].sum(), 2))
    out = os.environ.get("OUT")
    if out:
        for nm, m in (("sleeve", s), ("diffuser", t), ("plate", p), ("bat", bat), ("brd", brd), ("fil", fil)):
            m.export(os.path.join(out, f"lb_{nm}.stl"))
