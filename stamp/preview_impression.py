"""盖出来的样子（不镜像）"""
import sys, importlib.util
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Point
from shapely.ops import unary_union
spec = importlib.util.spec_from_file_location("ms", "make_stamp.py"); ms = importlib.util.module_from_spec(spec); spec.loader.exec_module(ms)
def art(t, shape):
    area = ms.PW - 2 * ms.DOVE - 2.0
    if shape == "round":
        b = Point(0, 0).buffer(area / 2, 64).difference(Point(0, 0).buffer(area / 2 - 1.4, 64)); g = ms.text_shape(t, (area - 2.8 - 3) / 1.15)
    else:
        b = ms.rrect(area, area, 1.5).difference(ms.rrect(area - 2.8, area - 2.8, 0.8)); g = ms.text_shape(t, area - 2.8 - 2.4)
    return unary_union([b, g])
items = [(a.split(":")[0], a.split(":")[1]) for a in sys.argv[1:]]
S = 14; W = 36 * S
im = Image.new("RGB", (W * len(items) + 40 * (len(items) + 1), W + 110), "white"); d = ImageDraw.Draw(im)
F = ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 30)
d.text((40, 20), "盖出来的样子（实际大小约 31 mm）", fill=(40, 40, 40), font=F)
for i, (t, sh) in enumerate(items):
    ox = 40 + i * (W + 40); oy = 80
    T = lambda c: [(ox + W / 2 + x * S, oy + W / 2 - y * S) for x, y in c]
    a = art(t, sh)
    for p in sorted(getattr(a, "geoms", [a]), key=lambda p: -p.area):
        d.polygon(T(p.exterior.coords), fill=(200, 16, 46))
        for h in p.interiors: d.polygon(T(h.coords), fill="white")
    # 再画一次小的（被大的洞盖掉的）
    for p in sorted(getattr(a, "geoms", [a]), key=lambda p: -p.area)[1:]:
        d.polygon(T(p.exterior.coords), fill=(200, 16, 46))
        for h in p.interiors: d.polygon(T(h.coords), fill="white")
im.save("impression.png")
