"""Cat5 网线卡扣 v2（PLA）
v1 卡不住 → v2 改成 C 形环：
- 环里面 Ø5.1，入口只有 4.4（v1 是 5.0）→ 网线 4.6–5.3 都卡得住
- PLA 比 PETG 硬、脆，所以卡臂改成「C 形环只在底部一小段接底板」，两边环臂从底部一路弯上去，
  臂长约 8 mm（v1 只有 4.4），撑开同样多但弯曲应变小很多，不会断
- 螺丝孔移到旁边的耳片（M3 沉头），螺丝刀从上面直接拧，不用从卡口里面穿
- 打印方向：侧站（网线方向朝上），每一层都是完整的 C 形
坐标：x 横过网线，y 安装后往上，z 沿网线（=打印高度）"""
import os, numpy as np, trimesh
from shapely.geometry import Point, box, Polygon
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); VER = os.environ.get("VER", "2")
ID, OPEN, RING, PT, L = 5.1, 4.4, 1.4, 2.4, 12.0     # 环臂 1.4：PLA 卡臂要有弹性（卡扣弹片例外，不照 1.6 规则）
RI = ID / 2; RO = RI + RING
NECK_W, NECK_H = 3.2, 1.6
cy = PT + NECK_H + RO                       # 环用一段 3.2 宽、1.6 高的颈连到底板 → 两边环臂从颈一路弯上去，比较长、比较软
TAB_X0, TAB_X1, HX = -RO - 0.8, RO + 10.5, RO + 5.6    # 底板左右；螺丝孔中心 x
plate = box(TAB_X0, 0, TAB_X1, PT).buffer(-1.0).buffer(1.0)
ring = Point(0, cy).buffer(RO, 96).difference(Point(0, cy).buffer(RI, 96))
ytop = cy + RO
slot = box(-OPEN/2, cy, OPEN/2, ytop + 1)
vcut = Polygon([(-OPEN/2, ytop - 1.0), (OPEN/2, ytop - 1.0), (OPEN/2 + 1.6, ytop + 0.6), (-OPEN/2 - 1.6, ytop + 0.6)])   # 导入 V 口
neck = box(-NECK_W/2, PT - 0.2, NECK_W/2, cy - RO + 0.6)
prof = unary_union([plate, ring, neck]).difference(unary_union([slot, vcut, Point(0, cy).buffer(RI, 96)]))
# 环臂跟底板之间的缝口处做小圆角（减少应力集中）
prof = prof.buffer(0.4, 32).buffer(-0.8, 32).buffer(0.4, 32)
prof = prof.simplify(0.015)                        # 减少点数，文件小一点（误差 ≤0.015 mm）
assert prof.geom_type == "Polygon", prof.geom_type
m = trimesh.creation.extrude_polygon(prof, L)
# M3 沉头孔（沿 y 穿耳片）
R = trimesh.transformations.rotation_matrix(-np.pi/2, [1, 0, 0])      # z→y
hole = trimesh.creation.cylinder(radius=1.7, height=20, sections=48)
cone = trimesh.creation.cone(radius=5.8, height=5.8, sections=48)     # 90°
cone.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])); cone.apply_translation([0, 0, 2.9])
for t in (hole, cone): t.apply_transform(R)
cone.apply_translation([0, PT, 0])                                     # 沉头口 Ø5.8 在底板顶
for t in (hole, cone): t.apply_translation([HX, 0, L/2])
cap = trimesh.creation.box([20, 10, 20]); cap.apply_translation([HX, PT - 5 + 0.01, L/2])
cone = trimesh.boolean.intersection([cone, cap], engine="manifold")
m = trimesh.boolean.difference([m, hole, cone], engine="manifold")
p = os.path.join(HERE, f"cat5_clip_v{VER}_PLA.stl"); m.export(p)
import pickle; pickle.dump(dict(NECK_W=NECK_W, prof=prof, cy=cy, RI=RI, RO=RO, OPEN=OPEN, PT=PT, HX=HX), open("/tmp/claude-0/s/864081222298/clip2.pkl", "wb"))
print("环内 Ø", ID, "入口", OPEN, "网线中心高", round(cy, 2), "总高", round(ytop, 2), "尺寸", m.extents.round(2), "watertight", m.is_watertight, os.path.getsize(p)//1024, "KB")
