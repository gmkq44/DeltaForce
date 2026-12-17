"""福字 LED 挂墙灯 —— 概念效果图（不是打印文件）"""
import numpy as np, os
from shapely.geometry import Polygon, Point, box
from shapely import affinity
from shapely.ops import unary_union
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "MaShanZheng-Regular.ttf")
LABEL = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"

def fu_poly():
    tp = TextPath((0, 0), "福", size=100, prop=FontProperties(fname=FONT))
    shape = None
    for ring in tp.to_polygons():
        if len(ring) < 3: continue
        p = Polygon(ring).buffer(0)
        shape = p if shape is None else shape.symmetric_difference(p)
    c = shape.centroid
    return affinity.translate(shape, -c.x, -c.y)

def fit(ch, region, margin):
    """把字放大到刚好放进 region（留 margin）"""
    lo, hi = 0.1, 5
    for _ in range(40):
        s = (lo + hi) / 2
        if region.buffer(-margin).contains(affinity.scale(ch, s, s, origin=(0, 0))): lo = s
        else: hi = s
    return affinity.scale(ch, lo, lo, origin=(0, 0))

PX = 4                         # 1 mm = 4 px
S = 300 * PX                   # 每格 300 mm 宽的画面
def to_px(g):
    out = []
    for p in getattr(g, "geoms", [g]):
        out.append(([(S / 2 + x * PX, S / 2 - y * PX) for x, y in p.exterior.coords],
                    [[(S / 2 + x * PX, S / 2 - y * PX) for x, y in r.coords] for r in p.interiors]))
    return out

def draw_geom(d, g, fill):
    for ext, holes in to_px(g):
        d.polygon(ext, fill=fill)
        for h in holes: d.polygon(h, fill=None)

def mask_of(g):
    m = Image.new("L", (S, S), 0); d = ImageDraw.Draw(m)
    for ext, holes in to_px(g):
        d.polygon(ext, fill=255)
        for h in holes: d.polygon(h, fill=0)
    return m

WALL = (236, 230, 220)
def panel(body, ch, lit, border=None, halo=False):
    img = Image.new("RGB", (S, S), WALL)
    if lit: img = Image.new("RGB", (S, S), (70, 62, 58))          # 晚上开灯
    # 阴影
    sh = mask_of(body).filter(ImageFilter.GaussianBlur(18))
    shadow = Image.new("RGB", (S, S), (0, 0, 0))
    img = Image.composite(shadow, img, sh.point(lambda v: int(v * (0.25 if not lit else 0.4))).transform((S, S), Image.AFFINE, (1, 0, -14, 0, 1, -22)))
    if halo and lit:                                              # 字形光晕：灯光打在墙上
        g = mask_of(body.buffer(6)).filter(ImageFilter.GaussianBlur(70))
        img = Image.composite(Image.new("RGB", (S, S), (255, 178, 90)), img, g.point(lambda v: min(255, int(v * 1.6))))
    red = (178, 22, 30) if not lit else (110, 14, 20)
    img.paste(Image.new("RGB", (S, S), red), mask=mask_of(body))
    if border is not None:
        img.paste(Image.new("RGB", (S, S), (200, 150, 60) if not lit else (120, 80, 30)), mask=mask_of(border))
    chm = mask_of(ch)
    if halo:
        img.paste(Image.new("RGB", (S, S), (205, 160, 70) if not lit else (150, 30, 30)), mask=chm)
    elif lit:
        glow = chm.filter(ImageFilter.GaussianBlur(14))
        img = Image.composite(Image.new("RGB", (S, S), (255, 110, 40)), img, glow.point(lambda v: int(v * 0.8)))
        img.paste(Image.new("RGB", (S, S), (255, 196, 110)), mask=chm)
        core = chm.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(4))
        img = Image.composite(Image.new("RGB", (S, S), (255, 238, 190)), img, core)
    else:
        img.paste(Image.new("RGB", (S, S), (166, 20, 28)), mask=chm)        # 不开灯：字几乎隐形
    return img

ch0 = fu_poly()
D = 95.0
diamond = Polygon([(0, D), (D, 0), (0, -D), (-D, 0)])
dia_border = diamond.buffer(-6).difference(diamond.buffer(-8.5))
circle = Point(0, 0).buffer(D, 128)
cir_border = circle.buffer(-6).difference(circle.buffer(-8.5))
A_ch = fit(ch0, diamond.buffer(-9), 4)
B_ch = fit(ch0, circle.buffer(-9), 5)
C_ch = fit(ch0, box(-95, -95, 95, 95), 0)
C_body = C_ch.buffer(2.5)

rows = [("A  菱形斗方灯箱  190×190 mm", diamond, A_ch, dia_border, False),
        ("B  圆形灯箱  直径 190 mm", circle, B_ch, cir_border, False),
        ("C  福字本身 + 墙面光晕  约 190 mm", C_body, C_ch.buffer(-1.2), None, True)]
f_big = ImageFont.truetype(LABEL, 54); f_sm = ImageFont.truetype(LABEL, 40)
sheet = Image.new("RGB", (2 * S + 60, 3 * (S + 90) + 120), "white")
d = ImageDraw.Draw(sheet)
d.text((30, 25), "福字 LED 挂墙灯 —— 三种造型（左：白天不开灯   右：晚上开灯）", fill=(30, 30, 30), font=f_big)
for i, (title, body, ch, border, halo) in enumerate(rows):
    y = 120 + i * (S + 90)
    d.text((30, y), title, fill=(150, 20, 20), font=f_sm)
    sheet.paste(panel(body, ch, False, border, halo), (20, y + 70))
    sheet.paste(panel(body, ch, True, border, halo), (S + 40, y + 70))
sheet = sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS)
sheet.save(os.path.join(HERE, "concept_styles.png"))
print("ok", A_ch.bounds, B_ch.bounds)
