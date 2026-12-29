"""福字小人：几种字体的「福」对比（2D 立体效果示意）"""
import numpy as np, sys
from shapely.geometry import Polygon
from shapely import affinity
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from PIL import Image, ImageDraw, ImageFont, ImageFilter
LAB = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
def glyph(font, size=100.0, bold=0.0, rnd=0.0):
    tp = TextPath((0, 0), "福", size=100, prop=FontProperties(fname=font))
    sh = None
    for r in tp.to_polygons():
        if len(r) < 3: continue
        p = Polygon(r).buffer(0); sh = p if sh is None else sh.symmetric_difference(p)
    x0, y0, x1, y1 = sh.bounds; s = size / max(x1 - x0, y1 - y0)
    sh = affinity.scale(affinity.translate(sh, -(x0 + x1) / 2, -(y0 + y1) / 2), s, s, origin=(0, 0))
    if bold: sh = sh.buffer(bold, quad_segs=8)
    if rnd: sh = sh.buffer(-rnd, quad_segs=8).buffer(2 * rnd, quad_segs=8).buffer(-rnd, quad_segs=8)
    return sh
OPTS = [("A 黑体（粗）", "fonts/NotoSansSC-Black.otf", 0.0, 0.8),
        ("B 方块圆角", "fonts/ZCOOLQingKeHuangYou-Regular.ttf", 0.0, 0.8),
        ("C 可爱圆体", "/home/user/DeltaForce/fu-lamp/fonts/ZCOOLKuaiLe-Regular.ttf", 0.5, 0.8),
        ("D 毛笔圆润", "/home/user/DeltaForce/fu-lamp/fonts/MaShanZheng-Regular.ttf", 1.2, 1.0),
        ("E 宋体（粗）", "fonts/NotoSerifSC-Black.otf", 0.0, 0.5),
        ("F 小薇（书法感）", "fonts/ZCOOLXiaoWei-Regular.ttf", 0.6, 0.8)]
def tile(g, title):
    S = 600; PX = 5.0; im = Image.new("RGB", (S, S + 70), (238, 234, 228)); d = ImageDraw.Draw(im)
    def poly(off, col):
        for p in getattr(g, "geoms", [g]):
            T = lambda cs: [(S / 2 + x * PX + off, S / 2 - y * PX + off) for x, y in cs]
            d.polygon(T(p.exterior.coords), fill=col)
            for h in p.interiors: d.polygon(T(h.coords), fill=(238, 234, 228) if off == 0 else None)
    sh = Image.new("L", im.size, 0); ds = ImageDraw.Draw(sh)
    for p in getattr(g, "geoms", [g]):
        ds.polygon([(S / 2 + x * PX + 22, S / 2 - y * PX + 26) for x, y in p.exterior.coords], fill=90)
    im.paste((180, 170, 160), mask=sh.filter(ImageFilter.GaussianBlur(10)))
    for k in range(16, 0, -1): poly(k, (150, 18, 18))
    poly(0, (226, 44, 36))
    d.text((20, S + 10), title, fill=(120, 20, 20), font=ImageFont.truetype(LAB, 40))
    return im
W = Image.new("RGB", (3 * 620 + 20, 2 * 690 + 100), "white"); d = ImageDraw.Draw(W)
d.text((24, 20), "福字小人：选一个字体（之后再加手和腿）", fill=(20, 20, 20), font=ImageFont.truetype(LAB, 48))
for k, (t, f, b, r) in enumerate(OPTS):
    g = glyph(f, 96, b, r); print(t, "部件数", len(getattr(g, "geoms", [g])))
    W.paste(tile(g, t), (20 + (k % 3) * 620, 90 + (k // 3) * 690))
W.save("fu_figure_fonts_v1.png")
