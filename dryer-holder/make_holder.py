"""吹风机壁挂架（手柄 45mm），带侧边挂线钩。适配 Entina TINA2S (100x105x100)。
坐标：x 左右，y 离墙方向（y=0 贴墙），z 向上。打印时背板（贴墙面）朝下平放：底面最平整、贴墙最稳，支架和挂钩都是往上长，无需支撑。
"""
import numpy as np, trimesh, os
from shapely.geometry import Polygon, box as sbox

GAP = 45.0            # 两支架间开口 = 手柄直径（已含松动）
ARM_W = 14.0          # 每个支架厚度
PLATE_T = 5.0         # 背板厚
TOP = 72.0            # 支架顶面高度
PLATE_TOP = 85.0      # 背板顶
DEPTH = 70.0          # 支架伸出长度（离墙）
TIP_H = 12.0          # 支架前端高度
LEFT_FLANGE = 3.0
HOOK_X0, HOOK_W = 46.0, 11.0   # 挂线钩位置（右侧）
PLATE_RIGHT = HOOK_X0 + HOOK_W + 2.0
SCREW_D, CSK_D = 4.5, 9.0
HEAD_D, HANDLE_Y = 78.0, PLATE_T + 40.5   # 机头直径；手柄中心离墙距离（机头贴背板）
CRADLE = 6.0          # 支架顶面弧形下凹深度（贴合机头圆弧）
SEAT_Z0 = 40.0        # 中间 U 形托座的底

def yz_prism(poly_yz, x0, x1):
    """把 (y,z) 平面的多边形沿 x 方向拉伸成实体。"""
    m = trimesh.creation.extrude_polygon(Polygon(poly_yz), x1 - x0)
    m.apply_transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    return m

def arm_profile():
    c = 4.0   # 前端顶部倒角
    return [(PLATE_T - 0.5, 0), (DEPTH, TOP - TIP_H), (DEPTH, TOP - c), (DEPTH - c, TOP), (PLATE_T - 0.5, TOP)]

def hook_profile(dz=16.0):
    """J 字形圆弧挂钩（y-z 平面）。内侧上翘弧线坡度不超过 45°，背板朝下打印时不需要支撑。"""
    pts = []
    for p in np.linspace(0, np.pi / 2, 16):                 # 外侧：圆润的 J 字底弧
        pts.append((PLATE_T - 0.5 + 37.5 * np.sin(p), 30 - 16 * np.cos(p)))
    for p in np.linspace(0, 0.75 * np.pi, 12):              # 钩尖：圆头（只到 45° 切线处）
        pts.append((39 + 3 * np.cos(p), 34 + 3 * np.sin(p)))
    r = 6.66                                                # 45° 斜线接内侧圆弧
    for t in np.linspace(np.pi / 4, 0, 8):                  # 内侧弧：坡度 45° → 0
        pts.append((24 + r * np.sin(t), 26 + r * (1 - np.cos(t))))
    pts.append((PLATE_T - 0.5, 26))
    return [(y, z + dz) for y, z in pts]

def plate():
    x0, x1 = -(GAP / 2 + ARM_W + LEFT_FLANGE), PLATE_RIGHT
    p = sbox(x0, 0, x1, PLATE_TOP).buffer(-6).buffer(6, quad_segs=6)
    m = trimesh.creation.extrude_polygon(p, PLATE_T)
    m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, -1, PLATE_T], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    return m

def screw(z):
    prof = [(0, -1), (SCREW_D / 2, -1), (SCREW_D / 2, PLATE_T - (CSK_D - SCREW_D) / 2), (CSK_D / 2, PLATE_T), (CSK_D / 2, PLATE_T + 1), (0, PLATE_T + 1)]
    s = trimesh.creation.revolve(np.array(prof), sections=48)       # 沿 z 轴，转成沿 y
    s.apply_transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, z], [0, 0, 0, 1.0]]))
    return s

def holder():
    parts = [plate()]
    for x0 in (-(GAP / 2 + ARM_W), GAP / 2):
        parts.append(yz_prism(arm_profile(), x0, x0 + ARM_W))
    parts.append(yz_prism(hook_profile(), HOOK_X0, HOOK_X0 + HOOK_W))
    # 中间 U 形托座：连接两支架，弧面包住手柄上端
    seat = trimesh.creation.box(bounds=[[-GAP / 2 - 0.5, PLATE_T - 0.5, SEAT_Z0], [GAP / 2 + 0.5, HANDLE_Y, TOP]])
    parts.append(seat)
    m = trimesh.boolean.union(parts, engine="manifold")
    cuts = [screw(8.0), screw(PLATE_TOP - 7.0)]
    # 机头弧形托面：沿 x 的圆柱，顶面下凹 CRADLE
    R = HEAD_D / 2
    head = trimesh.creation.cylinder(radius=R, height=GAP + 2 * ARM_W + 2, sections=128)
    head.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
    head.apply_translation([0, HANDLE_Y, TOP + R - CRADLE]); cuts.append(head)
    # 手柄 U 形弧面：沿 z 的圆柱
    hd = trimesh.creation.cylinder(radius=GAP / 2, height=200, sections=128)
    hd.apply_translation([0, HANDLE_Y, 0]); cuts.append(hd)
    # 开口前端内侧倒角，手柄更容易放进去
    for s in (-1, 1):
        x = s * GAP / 2
        tri = [(DEPTH - 6, 0), (DEPTH + 1, 0), (DEPTH + 1, 7)]
        pr = trimesh.creation.extrude_polygon(Polygon([(x, DEPTH - 6), (x + s * 7, DEPTH + 1), (x - s * 1, DEPTH + 1), (x - s * 1, DEPTH - 6)]).buffer(0), TOP + 2)
        pr.apply_translation([0, 0, -1]); cuts.append(pr)
    m = trimesh.boolean.difference([m, trimesh.boolean.union(cuts, engine="manifold")], engine="manifold")
    return m

if __name__ == "__main__":
    out = os.path.dirname(os.path.abspath(__file__))
    m = holder()
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))   # 背板朝下（打印方向）
    m.apply_translation(-m.bounds[0])
    print("watertight", m.is_watertight, m.is_winding_consistent, "size", m.extents.round(1), len(m.faces), "faces")
    m.export(os.path.join(out, "dryer_holder_45mm.stl"))
