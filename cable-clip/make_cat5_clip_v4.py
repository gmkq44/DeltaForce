"""Cat5 网线固定卡扣 v4 —— v3 卡得进但不紧：槽的圆心往下移（网线被槽底和卡唇上下夹住），入口 4.0→3.6
旧 v3 说明：Cat5 网线固定卡扣 v3 —— TPU 95A，螺丝孔回到正中间（照 v1 / 参考图的样子）
v1 入口 5.0 卡不住 → v3 入口 4.0；槽底 5.6 宽让 M3 沉头螺丝头（5.5）从一端滑进去
原 v1 说明：（参考用户给的 0612 灯带扣：底板 + U 形卡口 + M3 沉头孔）
- 网线直径：Cat5/Cat5e 圆线一般 5.0–5.5 mm（估的，请用户量）；设计按 D=5.5
- 卡口内宽 5.8（网线放进去有 0.15 余量），入口收窄到 5.0，网线「啪」一声压进去
- 臂厚 1.6；底板 2.6（M3 沉头螺丝头高约 1.7，沉进去不顶网线）
- M3 沉头孔：孔 3.4，沉头口 5.8（不比槽宽），90°（参考图 ⌀3.3）
- 打印方向：**侧着站**（网线方向朝上），这样每一层都是完整的 U 形，卡臂弯的时候不会沿层线裂开
坐标：x = 横过网线，y = 安装后「往上」，z = 沿网线（也是打印高度）"""
import os, numpy as np, trimesh
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); VER = os.environ.get("VER", "4")
D = float(os.environ.get("D", "5.5"))
CH = 5.6                          # v3：槽内宽 5.6（沉头螺丝头 5.5 要滑得进去；网线 ≤5.0 有余量）
OPEN = 3.6                        # v4：入口 3.6
ARM, PT, PW, L = 1.6, 2.6, 15.0, 12.0
cy = PT + 2.02                    # v4：槽圆心低过网线中心 → Ø5.0 网线坐在槽底时，卡唇刚好压在网线上（压 0.05）
OW = CH + 2 * ARM                 # 卡口外宽
top = cy + np.sqrt((CH/2)**2 - (OPEN/2)**2) + 1.2   # 卡口顶（唇上再高 1.2 做导入斜口）
plate = box(-PW/2, 0, PW/2, PT).buffer(-1.0).buffer(1.0)
arms = box(-OW/2, PT - 0.5, OW/2, top).buffer(-0.6).buffer(0.6)
body = unary_union([plate, arms, box(-OW/2, PT - 1, OW/2, PT + 1)])
chan = unary_union([Point(0, cy).buffer(CH/2, 64), box(-CH/2, PT, CH/2, cy)])      # 平底 U 形槽
slot = box(-OPEN/2, cy, OPEN/2, top + 1)
lead = Polygon([(-OPEN/2, top - 1.2), (OPEN/2, top - 1.2), (OPEN/2 + 1.3, top + 0.01), (-OPEN/2 - 1.3, top + 0.01)])  # 导入斜口
prof = body.difference(unary_union([chan, slot, lead])).buffer(0.2).buffer(-0.2).simplify(0.015)   # 减点数，文件小
assert prof.geom_type == "Polygon", prof.geom_type
m = trimesh.creation.extrude_polygon(prof, L)
# M3 沉头孔（沿 y 穿底板，在 z 中间）
hole = trimesh.creation.cylinder(radius=1.7, height=20, sections=48)
cone = trimesh.creation.cone(radius=3.1 + 3.1, height=6.2, sections=48)   # 90° 锥：半径=高
cone.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))   # 尖朝下
cone.apply_translation([0, 0, 2.9])                                               # 锥面在底板顶处直径 5.8（M3 沉头头径约 5.5）
R = trimesh.transformations.rotation_matrix(-np.pi/2, [1, 0, 0])
for t in (hole, cone): t.apply_transform(R)
# rotation: z→y。cone 尖朝 -y；把锥放到底板顶 y=PT 处直径 6.2
cone.apply_translation([0, PT - 0.0 + 0.0, 0])
hole.apply_translation([0, 0, L/2]); cone.apply_translation([0, 0, L/2])
cap = trimesh.creation.box([20, 10, 20]); cap.apply_translation([0, PT - 5 + 0.01, L/2])
cone = trimesh.boolean.intersection([cone, cap], engine="manifold")           # 锥只在底板里，不切到卡臂
m = trimesh.boolean.difference([m, hole, cone], engine="manifold")
p = os.path.join(HERE, f"cat5_clip_v{VER}_TPU.stl"); m.export(p)
print("D", D, "卡口内宽", CH, "入口", OPEN, "外宽", OW, "高", round(top, 2), "watertight", m.is_watertight, m.extents.round(2), os.path.getsize(p)//1024, "KB")
