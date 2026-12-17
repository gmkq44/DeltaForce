import pickle
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Polygon
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", s)
g, bat, brd = pickle.load(open("puffy_place.pkl", "rb"))
base = Polygon(g.buffer(9, quad_segs=8).exterior)
Wd = 2100; sheet = Image.new("RGB", (Wd, 1700), "white"); d = ImageDraw.Draw(sheet)
d.text((30, 20), "福字灯 · 白色凸字 + 金色镂空底座（约 192×198 mm，一整块）", fill=(20, 20, 20), font=F(44))
for i, (n, t) in enumerate([("day", "白天（不开灯）"), ("night", "晚上（开灯）"), ("side", "斜看：立体厚度")]):
    im = Image.open(f"p_{n}.png").resize((680, 680), Image.LANCZOS); sheet.paste(im, (20 + i * 695, 120))
    d.text((30 + i * 695, 805), t, fill=(150, 20, 20), font=F(32))
# 透视图
y0 = 870; S = 640; PX = 3.0; ox, oy = 20 + S // 2, y0 + 60 + S // 2
d.text((30, y0), "① 内部：电池、电路板藏在哪", fill=(20, 20, 20), font=F(34))
def poly(gg, fill=None, outline=None, w=3):
    for p in getattr(gg, "geoms", [gg]):
        T = lambda cs: [(ox + x * PX, oy - y * PX) for x, y in cs]
        d.polygon(T(p.exterior.coords), fill=fill, outline=outline, width=w)
        for h in p.interiors: d.polygon(T(h.coords), fill=(255, 255, 255) if fill else None, outline=outline, width=w)
poly(base, (246, 226, 170), (190, 140, 40)); poly(g, (255, 255, 255), (120, 120, 120))
poly(bat, (50, 130, 220)); poly(brd, (30, 130, 60))
c = bat.centroid; d.text((ox + c.x * PX + 40, oy - c.y * PX - 20), "18650\n电池", fill=(20, 20, 20), font=F(26))
c = brd.centroid; d.text((ox + c.x * PX - 50, oy - c.y * PX + 36), "充电板", fill=(20, 20, 20), font=F(26))
bx, by = brd.bounds[0], brd.bounds[1]
d.line([(ox + (bx + 4) * PX, oy - by * PX), (ox + (bx + 4) * PX, oy + 99 * PX)], fill=(20, 20, 20), width=3)
d.text((ox + (bx + 6) * PX, oy + 92 * PX), "Type-C 口", fill=(20, 20, 20), font=F(24))
# 剖面
x0 = 700; d.text((x0, y0), "② 剖面（切过电池那一笔）", fill=(20, 20, 20), font=F(34))
sx = 12; Y = y0 + 640; L0 = x0 + 120
def R(a, b, c, e, fill, ol=None): d.rectangle([L0 + a * sx, Y - e * sx, L0 + c * sx, Y - b * sx], fill=fill, outline=ol, width=2)
R(-9, 0, 37, 4, (217, 170, 70))                                  # 金色底座
R(0, 4, 1.6, 30, (240, 240, 240), (150, 150, 150)); R(26.4, 4, 28, 30, (240, 240, 240), (150, 150, 150))   # 白色侧壁
d.chord([L0 + 0 * sx, Y - 34 * sx, L0 + 28 * sx, Y - 26 * sx], 180, 360, fill=(255, 248, 230), outline=(150, 150, 150), width=2)
R(0, 30, 28, 30.8, (255, 248, 230))
R(3, 5, 25, 24.5, (50, 130, 220)); d.text((L0 + 6 * sx, Y - 17 * sx), "18650", fill="white", font=F(28))
R(1.6, 24.5, 26.4, 25.5, (250, 250, 250), (150, 150, 150))
for k in range(4): R(4 + k * 6, 25.5, 7 + k * 6, 26.3, (255, 200, 60))
d.line([(L0 - 12 * sx, Y), (L0 + 40 * sx, Y)], fill=(120, 120, 120), width=4); d.text((L0 - 12 * sx, Y + 8), "墙", fill=(80, 80, 80), font=F(26))
def lab(px, py, tx, ty, t): d.line([(L0 + px * sx, Y - py * sx), (tx, ty)], fill=(80, 80, 80), width=2); d.text((tx + 6, ty - 16), t, fill=(30, 30, 30), font=F(24))
lab(29, 2, x0 + 470, Y - 30, "金色底座 4 mm")
lab(27.5, 15, x0 + 470, Y - 200, "白色侧壁")
lab(20, 32, x0 + 470, Y - 430, "白色圆拱面（透光）")
lab(24, 26, x0 + 470, Y - 330, "暖白 COB 灯带")
lab(14, 25, x0 + 470, Y - 280, "白色隔板")
lab(25, 12, x0 + 470, Y - 120, "下层：电池、电线")
d.text((x0, Y + 50), "整体厚度约 35 mm，从墙面凸出", fill=(60, 60, 60), font=F(28))
# EL vs LED
x2 = 1420; d.text((x2, y0), "③ 灯光：EL 冷光片 vs LED", fill=(20, 20, 20), font=F(34))
rows = [("", "EL 冷光片", "COB LED + 白色面"),
        ("均匀度", "最均匀", "隔 8 mm 以上\n就很均匀"),
        ("亮度", "比较暗", "亮，可以调暗"),
        ("颜色", "偏蓝白/青白", "暖白、黄光都有"),
        ("声音", "升压器会嗞嗞响", "完全没声音"),
        ("弯曲", "只能单向弯，\n贴不了圆拱面", "随便弯，跟着笔画走"),
        ("寿命", "2000–5000\n小时就变暗", "2 万小时以上"),
        ("电池", "要高压逆变器", "5V 直接用")]
yy = y0 + 70
for i, (a, b, c) in enumerate(rows):
    col = (20, 20, 20) if i else (150, 20, 20)
    d.text((x2, yy), a, fill=(150, 20, 20), font=F(26)); d.multiline_text((x2 + 100, yy), b, fill=col, font=F(26)); d.multiline_text((x2 + 360, yy), c, fill=col, font=F(26))
    yy += 74 if ("\n" in b or "\n" in c) else 46
    d.line([(x2, yy - 6), (Wd - 30, yy - 6)], fill=(225, 225, 225), width=2)
d.multiline_text((x2, yy + 40), "建议：用 COB LED。\n白色拱面本身就是柔光罩，\n效果接近 EL，但更亮、更暖、没杂音。", fill=(150, 20, 20), font=F(28), spacing=12)
sheet.resize((Wd // 2 * 2 // 2, 1700 // 2), Image.LANCZOS).save("/home/user/DeltaForce/fu-lamp/puffy_gold_concept.png")
