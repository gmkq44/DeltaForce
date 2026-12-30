"""小吊牌 C：吴霆言 6K（v2 凹字，不用涂色）
牌子厚 2.4 mm，字凹进去 1.2 mm。打印到 1.2 mm 高时暂停换另一种颜色的料：
下面 1.2 mm 是字的颜色，上面 1.2 mm 是牌子的颜色，字就是两色而且永远不会掉色。"""
import os, sys, numpy as np, trimesh
from shapely.geometry import Point, box
from shapely import affinity
from shapely.ops import unary_union
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_tags.py")).read().split("out = {}")[0])
VER = os.environ.get("VER", "2")
NAME, CLS = "吴霆言", "6K"
PW, PH, PT, DEP = 68.0, 22.0, 2.4, 1.2
THIN = float(os.environ.get("THIN", 0.2))
plate = rrect(PW, PH, 5.5).union(Point(-PW / 2, 0).buffer(6.5, quad_segs=16))
hole = Point(-PW / 2 - 1.5, 0).buffer(2.6, quad_segs=24)
nm = fit(text(NAME, 10), 40, 14.0).buffer(-THIN); cl = fit(text(CLS, 10), 13, 10.0)
gap = 3.0; tot = (nm.bounds[2] - nm.bounds[0]) + gap + (cl.bounds[2] - cl.bounds[0])
x0 = -PW / 2 + 4.5 + (PW - 6.5 - tot) / 2
nm = affinity.translate(nm, x0 - nm.bounds[0], 0); cl = affinity.translate(cl, nm.bounds[2] + gap - cl.bounds[0], 0)
bar = box(nm.bounds[2] + gap / 2 - 0.5, -6, nm.bounds[2] + gap / 2 + 0.5, 6)
letters = unary_union([nm, cl, bar])
frame = plate.difference(plate.buffer(-1.4)).difference(hole.buffer(1.4))     # 外圈一道细凹线，跟字同色
groove = plate.buffer(-1.4).difference(plate.buffer(-2.2))
cut = unary_union([letters, groove])
lower = ext(plate.difference(hole), PT - DEP)
upper = ext(plate.difference(hole).difference(cut), DEP, PT - DEP)
tag = U([lower, upper])
p = os.path.join(HERE, f"tag_C_wu_6K_v{VER}.stl"); tag.export(p)
print("尺寸", tag.extents.round(1), "watertight", tag.is_watertight, os.path.getsize(p) // 1024, "KB", "块数", len(tag.split(only_watertight=False)))
top = plate.difference(hole).difference(cut)
print("凹下去的笔画细于 0.6 mm 的比例", round((letters.area - letters.buffer(-0.3).buffer(0.3).area) / letters.area * 100, 1), "%（太细的凹槽会被填平）")
print("笔画之间剩下的牌面细于 0.5 mm 的面积", round(top.area - top.buffer(-0.25).buffer(0.25).area, 2), "mm²（太细的会打不出来）")
print("换料高度：", PT - DEP, "mm（第", int(round((PT - DEP) / 0.2)), "层打完、第", int(round((PT - DEP) / 0.2)) + 1, "层开始前，按 0.2 mm 层高）")
import pickle; pickle.dump(dict(lower=lower, upper=upper), open("/tmp/claude-0/s/864081222298/tagc2.pkl", "wb"))
