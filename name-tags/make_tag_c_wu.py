"""小吊牌 C：吴霆言 6K（v1）。字凸起 0.8 mm；左边挂孔。"""
import os, sys, numpy as np, trimesh
from shapely.geometry import Point, box
from shapely import affinity
sys.argv = ["x"]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_tags.py")).read().split("out = {}")[0]
exec(src)
VER = os.environ.get("VER", "1")
NAME, CLS = "吴霆言", "6K"
PW, PH, PT, TX = float(os.environ.get("PW", 60)), float(os.environ.get("PH", 22)), 2.4, 0.8
plate = rrect(PW, PH, 5.5).union(Point(-PW / 2, 0).buffer(6.5, quad_segs=16))
hole = Point(-PW / 2 - 1.5, 0).buffer(2.6, quad_segs=24)
rim = plate.difference(plate.buffer(-1.4, quad_segs=12)).difference(hole.buffer(1.4))
nm = fit(text(NAME, 10), float(os.environ.get("NW", 40)), 14.0).buffer(-float(os.environ.get("THIN", 0.2))); cl = fit(text(CLS, 10), 13, 10.0)
gap = 3.0; tot = (nm.bounds[2] - nm.bounds[0]) + gap + (cl.bounds[2] - cl.bounds[0])
x0 = -PW / 2 + 4.5 + (PW - 6.5 - tot) / 2
nm = affinity.translate(nm, x0 - nm.bounds[0], 0); cl = affinity.translate(cl, nm.bounds[2] + gap - cl.bounds[0], 0)
bar = box(nm.bounds[2] + gap / 2 - 0.5, -6, nm.bounds[2] + gap / 2 + 0.5, 6)         # 名字和班级中间一条小竖线
tag = U([ext(plate.difference(hole), PT), ext(rim.union(nm).union(cl).union(bar), TX, PT)])
p = os.path.join(HERE, f"tag_C_wu_6K_v{VER}.stl"); tag.export(p)
print("尺寸", tag.extents.round(1), "watertight", tag.is_watertight, os.path.getsize(p) // 1024, "KB", "块数", len(tag.split(only_watertight=False)))
for nm_, g in (("名字", nm), ("6K", cl)):
    print(nm_, "字高", round(g.bounds[3] - g.bounds[1], 1), "宽", round(g.bounds[2] - g.bounds[0], 1),
          "| 笔画细于 0.8：", round((g.area - g.buffer(-0.4).buffer(0.4).area) / g.area * 100, 1), "%",
          "| 字里空隙窄于 0.5（会糊在一起）：", round(g.buffer(0.25).buffer(-0.25).area - g.area, 2), "mm²")
import pickle; pickle.dump(dict(plate=plate.difference(hole), top=rim.union(nm).union(cl).union(bar), PT=PT, TX=TX), open("/tmp/claude-0/s/864081222298/scratchpad/tagc.pkl", "wb"))
