"""COB 灯带固定夹 v2：v1 卡得进但不紧 → 槽改成 7.9×1.9（比灯带 8×2 每边小 0.05、高度压 0.1），唇压进 1.0
原 v1 说明：COB 灯带固定夹 v1（样子跟 Cat5 卡扣 v3 一样：底板 + 卡口 + 正中间 M3 沉头孔）
- 灯带：宽 8、厚约 2（用户说的，厚度用户也不太确定）
- 槽：内宽 8.4（每边 0.2）、内高 2.4；上面两边各压进 0.8 的唇 → 开口 6.8
  开口 6.8 > 沉头螺丝头 5.5：先从上面放螺丝、直接用一般螺丝刀拧，再把灯带压进去
- TPU 95A：唇会弯，灯带一边塞进唇下、另一边压下去就卡住
- 打印方向：侧站（灯带方向朝上），每一层都是完整的截面，没有悬空
坐标：x 横过灯带，y 安装后往上，z 沿灯带（=打印高度）"""
import os, numpy as np, trimesh
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); VER = os.environ.get("VER", "2")
SW, ST = float(os.environ.get("SW", "8.0")), float(os.environ.get("ST", "2.0"))
CW, CHH = SW - 0.1, ST - 0.1                   # v2：比灯带小一点，TPU 撑开夹紧
LIPIN, LIPT, WALL, PT, PW, L = 1.0, 1.4, 1.6, 2.6, 15.0, 10.0
OPEN = CW - 2 * LIPIN
top = PT + CHH + LIPT
OW = CW + 2 * WALL
plate = box(-PW/2, 0, PW/2, PT).buffer(-1.0).buffer(1.0)
walls = box(-OW/2, PT - 0.5, OW/2, top).buffer(-0.6).buffer(0.6)
body = unary_union([plate, walls, box(-OW/2, PT - 1, OW/2, PT + 1)])
chan = box(-CW/2, PT, CW/2, PT + CHH)
opening = box(-OPEN/2, PT + CHH - 0.01, OPEN/2, top + 1)
lead = Polygon([(-OPEN/2, top - 0.7), (OPEN/2, top - 0.7), (OPEN/2 + 0.7, top + 0.01), (-OPEN/2 - 0.7, top + 0.01)])   # 唇上 45° 导入
prof = body.difference(unary_union([chan, opening, lead])).simplify(0.01)
assert prof.geom_type == "Polygon"
m = trimesh.creation.extrude_polygon(prof, L)
R = trimesh.transformations.rotation_matrix(-np.pi/2, [1, 0, 0])
hole = trimesh.creation.cylinder(radius=1.7, height=20, sections=40)
cone = trimesh.creation.cone(radius=5.8, height=5.8, sections=40)
cone.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])); cone.apply_translation([0, 0, 2.9])
for t in (hole, cone): t.apply_transform(R)
cone.apply_translation([0, PT, 0])
for t in (hole, cone): t.apply_translation([0, 0, L/2])
cap = trimesh.creation.box([20, 10, 20]); cap.apply_translation([0, PT - 5 + 0.01, L/2])
cone = trimesh.boolean.intersection([cone, cap], engine="manifold")
m = trimesh.boolean.difference([m, hole, cone], engine="manifold")
p = os.path.join(HERE, f"cob_strip_clip_v{VER}_TPU.stl"); m.export(p)
print("槽", CW, "x", CHH, "开口", OPEN, "外形", m.extents.round(2), m.is_watertight, os.path.getsize(p)//1024, "KB")
