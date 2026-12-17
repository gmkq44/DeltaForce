import pickle, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from shapely.geometry import Polygon
out = pickle.load(open("fu_place.pkl", "rb"))
PX = 3.2; S = 820
def polys(g, dx=0, dy=0):
    res = []
    for p in getattr(g, "geoms", [g]):
        T = lambda cs: [(S/2 + (x + dx) * PX, S/2 - (y + dy) * PX) for x, y in cs]
        res.append((T(p.exterior.coords), [T(h.coords) for h in p.interiors]))
    return res
def mask(g, dx=0, dy=0, outline_only=False):
    m = Image.new("L", (S, S), 0); d = ImageDraw.Draw(m)
    for e, hs in polys(g, dx, dy):
        d.polygon(e, fill=255)
        for h in hs: d.polygon(h, fill=0)
    return m
def solid(c): return Image.new("RGB", (S, S), c)
def letter(g, lit):
    bg = (236, 230, 220) if not lit else (58, 52, 50)
    img = solid(bg)
    sh = mask(g, 4, -6).filter(ImageFilter.GaussianBlur(10))
    img = Image.composite(solid((0, 0, 0)), img, sh.point(lambda v: int(v * (0.3 if not lit else 0.5))))
    if lit:   # 光从字的正面向外散一点
        glow = mask(g).filter(ImageFilter.GaussianBlur(26))
        img = Image.composite(solid((255, 120, 50)), img, glow.point(lambda v: int(v * 0.55)))
    side = (120, 14, 20) if not lit else (70, 10, 14)
    for k in range(14, 0, -1):            # 立体侧面（约 40 mm 厚，斜着看）
        img.paste(solid(side), mask=mask(g, -k * 0.55, k * 0.35))
    if not lit:
        img.paste(solid((190, 26, 34)), mask=mask(g))
        img.paste(solid((206, 40, 46)), mask=mask(g.buffer(-2.5)))
    else:
        m = mask(g)
        img.paste(solid((255, 150, 80)), mask=m)
        img = Image.composite(solid((255, 214, 150)), img, mask(g.buffer(-3)).filter(ImageFilter.GaussianBlur(6)))
        img = Image.composite(solid((255, 240, 205)), img, mask(g.buffer(-7)).filter(ImageFilter.GaussianBlur(8)))
    return img
def xray(g, bat, brd):
    img = solid((250, 250, 250)); d = ImageDraw.Draw(img)
    for e, hs in polys(g):
        d.polygon(e, fill=(253, 226, 226), outline=(190, 26, 34), width=3)
        for h in hs: d.polygon(h, fill=(250, 250, 250), outline=(190, 26, 34), width=3)
    F = ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 22)
    for r, col, t in ((bat, (50, 130, 220), "18650 电池"), (brd, (30, 130, 60), "充电板")):
        if r is None: continue
        e = polys(r)[0][0]; d.polygon(e, fill=col)
        c = r.centroid; d.text((S/2 + c.x * PX + 30, S/2 - c.y * PX - 12), t, fill=(20, 20, 20), font=F)
    # 200 mm 比例尺
    d.line([(60, S - 40), (60 + 50 * PX, S - 40)], fill=(0, 0, 0), width=4); d.text((60, S - 75), "50 mm", fill=(0, 0, 0), font=F)
    return img
names = {"MaShanZheng": "① 毛笔楷书（马善政体）", "ZhiMangXing": "② 行书毛笔（志莽行书）", "ZCOOLKuaiLe": "③ 圆润可爱（站酷快乐体）"}
FT = ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 40)
sheet = Image.new("RGB", (3 * S + 40, 3 * (S + 70) + 110), "white"); d = ImageDraw.Draw(sheet)
d.text((20, 25), "福字发光灯（无外框，约 200 mm 高）    左：不开灯    中：开灯    右：内部透视（电池/电路板位置）", fill=(20, 20, 20), font=FT)
for i, (k, (g, bat, brd)) in enumerate(out.items()):
    y = 100 + i * (S + 70)
    d.text((20, y), names[k], fill=(160, 20, 20), font=FT)
    sheet.paste(letter(g, False), (0, y + 60)); sheet.paste(letter(g, True), (S + 20, y + 60)); sheet.paste(xray(g, bat, brd), (2 * S + 40, y + 60))
sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS).save("/home/user/DeltaForce/fu-lamp/letter_styles.png")
