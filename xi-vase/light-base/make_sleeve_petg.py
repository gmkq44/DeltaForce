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

def sleeve_rigid():
    s = prism(rrect(OUT_X, OUT_Y, OUT_R), 0, H)
    s = D(s, prism(rrect(IN_X, IN_Y, 0.6), TOP_Z, H + 1))            # 顶盖位 95 × 67
    s = D(s, prism(rrect(CAV_X, CAV_Y, 0.8), LIP_T, TOP_Z + 0.01))    # 内腔
    s = D(s, prism(rrect(HOLE_X, HOLE_Y, 3), -1, LIP_T + 0.01))       # 底部开口
    s = D(s, D(prism(rrect(OUT_X + 2, OUT_Y + 2, 3), H - 0.8, H + 1), prism(rrect(OUT_X - 1.6, OUT_Y - 1.6, 2.2), H - 2, H + 2)))
    s = D(s, ywall_hole(13.0, 7.5, BRD_X, USB_Z + LIP_T))             # Type-C 孔跟着底板抬高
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
