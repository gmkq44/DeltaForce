"""老鼠盆：内盆后半部的支撑脚（v1）。
外盆只有前面 3 根小柱子（为了避开后面的浮盘），内盆后半部悬空，放土后会往后沉、变歪。
这两根脚站在外盆底上，顶住内盆底的后半部，高度跟前面柱子顶一样（12.6 mm）。外盆、内盆 v2 都不用重打。"""
import os, numpy as np, trimesh
from shapely.geometry import Point
HERE = os.path.dirname(os.path.abspath(__file__))
I = lambda a, b: trimesh.boolean.intersection([a, b], engine="manifold")
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
FLOOR, IN_BOT = 2.4, 15.0
PEG_H = IN_BOT - FLOOR                      # 12.6
PEG_XY = [(-15.0, 11.0), (15.0, 11.0)]
TC, DR = np.array([0.0, 18.5]), 9.0         # 浮盘中心、半径
def peg():
    col = trimesh.creation.cylinder(radius=3.0, height=PEG_H, sections=48); col.apply_translation([0, 0, PEG_H / 2])
    foot = trimesh.creation.cylinder(radius=4.5, height=1.2, sections=48); foot.apply_translation([0, 0, 0.6])
    cone = trimesh.creation.cone(radius=4.5, height=3.5, sections=48); cone.apply_translation([0, 0, 1.2])   # 脚和柱子之间 45° 过渡，不用支撑
    return U([col, foot, cone])
if __name__ == "__main__":
    o = trimesh.load(os.path.join(HERE, "mouse_outer_pot_PETG.stl"))
    i = trimesh.load(os.path.join(HERE, "mouse_inner_pot_v2_PETG.stl")); i.apply_translation([0, 0, IN_BOT])
    p = peg()
    for x, y in PEG_XY:
        q = p.copy(); q.apply_translation([x, y, FLOOR])
        print(f"脚 ({x},{y}): 跟外盆相交 {I(o, q).volume:.2f} mm³，跟内盆相交 {I(i, q).volume:.2f} mm³，"
              f"离浮盘边 {np.hypot(x - TC[0], y - TC[1]) - DR - 4.5:.1f} mm（按底座最宽 Ø9 算）")
        s = i.section(plane_origin=[0, 0, IN_BOT + 0.3], plane_normal=[0, 0, 1]); s2, M = s.to_2D()
        g = max(s2.polygons_full, key=lambda g: g.area); qq = (np.linalg.inv(M) @ [x, y, IN_BOT + 0.3, 1])[:2]
        print(f"   顶在内盆底上：{g.contains(Point(qq))}，离内盆边 {g.exterior.distance(Point(qq)):.1f} mm")
        # 外盆底在脚的位置是不是平的 2.4
        hit = o.ray.intersects_location([[x, y, 10]], [[0, 0, -1]])[0]
        print(f"   外盆底高度 {hit[:, 2].max():.2f} mm")
    # 支撑点 = 前 3 柱 + 后 2 脚，看内盆重心在不在里面
    from shapely.geometry import MultiPoint
    sup = MultiPoint([(-12, -6), (12, -6), (0, -20)] + PEG_XY).convex_hull
    print("内盆重心", i.center_mass[:2].round(1), "在支撑范围内:", sup.contains(Point(i.center_mass[:2])), " 支撑范围 y", np.round(sup.bounds[1::2], 1))
    plate = U([p.copy().apply_translation([-8, 0, 0]), p.copy().apply_translation([8, 0, 0])])
    out = os.path.join(HERE, "mouse_back_pegs_v1_PLA.stl"); plate.export(out)
    nn = plate.face_normals; c = plate.triangles_center
    print("文件", plate.is_watertight, plate.extents.round(1), "悬空", round(plate.area_faces[(nn[:, 2] < -0.72) & (c[:, 2] > 0.3)].sum(), 1), os.path.getsize(out) // 1024, "KB")
