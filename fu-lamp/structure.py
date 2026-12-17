"""福字灯 A 款（菱形）结构示意图"""
import os
from PIL import Image, ImageDraw, ImageFont
import concept as C
from shapely.geometry import Polygon

F = lambda s: ImageFont.truetype(C.LABEL, s)
PX = 4; W = 1300; H = 1150
def P(x, y, ox, oy): return (ox + x * PX, oy - y * PX)

sheet = Image.new("RGB", (W * 2 + 60, H * 2 + 40), "white"); d = ImageDraw.Draw(sheet)

# ---------- 1. 正面：分 4 块打印 ----------
ox, oy = 650, 600
d.text((40, 30), "① 正面：190 mm 太大，分 4 块打印（每块 95×95 mm，放得进打印机）", fill=(20, 20, 20), font=F(40))
dia = [(0, 95), (95, 0), (0, -95), (-95, 0)]
d.polygon([P(x, y, ox, oy) for x, y in dia], fill=(178, 22, 30))
for ext, holes in C.to_px(C.A_ch):
    d.polygon([(ox + (x - C.S / 2), oy + (y - C.S / 2)) for x, y in ext], fill=(160, 18, 26))
    for h in holes: d.polygon([(ox + (x - C.S / 2), oy + (y - C.S / 2)) for x, y in h], fill=(178, 22, 30))
for a, b in (((0, 95), (0, -95)), ((-95, 0), (95, 0))):
    pa, pb = P(*a, ox, oy), P(*b, ox, oy)
    n = 40
    for i in range(0, n, 2):
        d.line([(pa[0] + (pb[0] - pa[0]) * i / n, pa[1] + (pb[1] - pa[1]) * i / n),
                (pa[0] + (pb[0] - pa[0]) * (i + 1) / n, pa[1] + (pb[1] - pa[1]) * (i + 1) / n)], fill=(255, 255, 255), width=5)
for k, (x, y) in enumerate([(-40, 40), (40, 40), (-40, -40), (40, -40)]):
    cx, cy = P(x, y, ox, oy); d.ellipse([cx - 32, cy - 32, cx + 32, cy + 32], fill="white"); d.text((cx - 12, cy - 24), str(k + 1), fill=(150, 20, 20), font=F(42))
d.text((40, 1030), "白色虚线 = 拼接缝（背面有卡榫 + 胶水，正面只剩一条细线）", fill=(90, 90, 90), font=F(32))

# ---------- 2. 侧面剖视 ----------
ox2 = W + 60
d.text((ox2 + 20, 30), "② 侧面剖视：三层，前面亮、后面藏电池", fill=(20, 20, 20), font=F(40))
def rect(x0, y0, x1, y1, fill, outline=None): d.rectangle([ox2 + x0, y0, ox2 + x1, y1], fill=fill, outline=outline, width=3)
Y0, Y1 = 180, 980            # 190 mm 高
s = (Y1 - Y0) / 190
wall_x = 1150
rect(wall_x, 120, wall_x + 40, 1040, (215, 208, 196)); d.text((ox2 + wall_x - 10, 1050), "墙", fill=(80, 80, 80), font=F(34))
# 前面板
fx = 250
rect(fx, Y0, fx + 3 * s * 2, Y1, (178, 22, 30))
for yy in (360, 480, 620, 760):                 # 字的位置：只剩 0.6 mm 薄皮
    rect(fx + 1.2 * s, yy, fx + 6 * s + 1, yy + 70, (255, 200, 120))
# 灯箱侧壁
rect(fx, Y0, fx + 20 * s * 2 + 10, Y0 + 12, (178, 22, 30)); rect(fx, Y1 - 12, fx + 20 * s * 2 + 10, Y1, (178, 22, 30))
lp = fx + 20 * s * 2 + 10
rect(lp, Y0, lp + 14, Y1, (245, 245, 240), (160, 160, 160))         # LED 白色板
for yy in range(Y0 + 40, Y1 - 20, 70):
    d.rectangle([ox2 + lp - 12, yy, ox2 + lp, yy + 16], fill=(255, 220, 80), outline=(200, 150, 0))
    d.polygon([(ox2 + lp - 12, yy + 8), (ox2 + fx + 30, yy - 30), (ox2 + fx + 30, yy + 46)], fill=None, outline=(255, 210, 120))
# 电池盒
bx0, bx1 = lp + 14, wall_x
rect(bx0, 380, bx1, 780, (90, 90, 95))
rect(bx0 + 40, 430, bx1 - 40, 560, (60, 140, 220)); d.text((ox2 + bx0 + 60, 470), "18650 电池", fill="white", font=F(30))
rect(bx0 + 40, 600, bx1 - 160, 660, (30, 120, 60)); d.text((ox2 + bx0 + 50, 610), "充电+升压板", fill="white", font=F(24))
rect(bx1 - 140, 690, bx1 - 60, 780, (40, 40, 40)); d.text((ox2 + bx1 - 230, 790), "Type-C 充电口（朝下）", fill=(40, 40, 40), font=F(26))
def lab(x, y, tx, ty, t):
    d.line([(ox2 + x, y), (ox2 + tx, ty)], fill=(60, 60, 60), width=2); d.text((ox2 + tx - 5, ty - 40 if ty < y else ty + 5), t, fill=(30, 30, 30), font=F(28))
lab(fx + 5, 400, 20, 215, "红色前板 3 mm\n字的地方只剩 0.6 mm → 透光")
lab(fx + 60, Y1 - 6, 120, 1060, "灯箱厚约 20 mm（混光，字亮得均匀）")
lab(lp + 5, 250, 560, 140, "白色 LED 板 + 暖白灯带")
lab(bx0 + 100, 380, 760, 300, "后面藏一个小盒子：\n电池、电路板、开关")
d.text((ox2 + 20, 1100), "总厚度约 45 mm；从正面看灯箱像“浮”在墙上", fill=(90, 90, 90), font=F(30))

# ---------- 3. 背面 ----------
oy3 = H + 40
d.text((40, oy3 + 20), "③ 背面：电子零件都在中间的小盒子里", fill=(20, 20, 20), font=F(40))
ox, oy = 650, oy3 + 600
d.polygon([P(x, y, ox, oy) for x, y in dia], fill=(225, 220, 212), outline=(150, 150, 150))
def r(x0, y0, x1, y1, fill, t=None, tc="white", fs=26):
    d.rectangle([*P(x0, y1, ox, oy), *P(x1, y0, ox, oy)], fill=fill, outline=(60, 60, 60), width=2)
    if t: d.text((P(x0, y1, ox, oy)[0] + 8, P(x0, y1, ox, oy)[1] + 6), t, fill=tc, font=F(fs))
r(-55, -40, 55, 35, (120, 120, 125))
d.text((P(-55, -44, ox, oy)[0], P(-55, -44, ox, oy)[1] + 30), "后盒 110×75×22 mm", fill=(30, 30, 30), font=F(26))
r(-40, 0, 40, 22, (60, 140, 220), "18650 电池座 77×21")
r(-40, -30, -5, -8, (30, 120, 60), "充电板", fs=24)
r(10, -30, 30, -16, (230, 230, 230), "开关", tc=(30, 30, 30), fs=24)
cx, cy = P(-22, -40, ox, oy); d.rectangle([cx - 22, cy - 8, cx + 22, cy + 8], fill=(20, 20, 20)); d.text((cx - 70, cy + 14), "Type-C 口", fill=(30, 30, 30), font=F(26))
for x in (-30, 30):                                            # 葫芦孔挂墙
    cx, cy = P(x, 26, ox, oy); d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(30, 30, 30)); d.rectangle([cx - 6, cy - 40, cx + 6, cy], fill=(30, 30, 30))
d.text((P(-60, 50, ox, oy)[0], P(-60, 50, ox, oy)[1] - 40), "葫芦孔 ×2：钉子/螺丝挂墙", fill=(30, 30, 30), font=F(28))

# ---------- 4. 零件清单 ----------
ox4 = W + 80; y = oy3 + 30
d.text((ox4, y), "④ 需要买的电子零件（网上都买得到）", fill=(20, 20, 20), font=F(40)); y += 80
items = [("18650 电池 ×1", "3000 mAh 左右，带保护板的更安全"),
         ("18650 单节电池座 ×1", "带引线"),
         ("Type-C 充电 + 5V 升压二合一板 ×1", "关键词：18650 充放电一体 5V 升压 Type-C"),
         ("5V 暖白 COB 灯带 约 50 cm", "COB 灯带没有一粒一粒的光点，发光更均匀"),
         ("小拨动开关 ×1", "或买带 USB 调光器的灯带"),
         ("导线、热熔胶 / 双面胶", "")]
for a, b in items:
    d.text((ox4, y), "- " + a, fill=(150, 20, 20), font=F(32)); y += 44
    if b: d.text((ox4 + 40, y), b, fill=(80, 80, 80), font=F(26)); y += 46
y += 20
d.text((ox4, y), "续航估算：灯带开中等亮度约 1 W", fill=(20, 20, 20), font=F(32)); y += 48
d.text((ox4, y), "→ 充满一次大约亮 8–10 小时", fill=(20, 20, 20), font=F(32)); y += 48
d.text((ox4, y), "打印零件：前板 4 块 + LED 板 4 块 + 后盒 + 盖 ≈ 10 次打印", fill=(20, 20, 20), font=F(30))

sheet = sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS)
sheet.save(os.path.join(C.HERE, "structure_A.png")); print("ok")
