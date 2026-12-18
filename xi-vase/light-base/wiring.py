"""接线图"""
from PIL import Image, ImageDraw, ImageFont
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", s)
W, H = 1800, 1500
im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
RED, BLK, GRY = (210, 30, 30), (30, 30, 30), (120, 120, 120)
d.text((40, 30), "双喜发光底座 · 接线图", fill=(20, 20, 20), font=F(52))
# 电路板
bx, by, bw, bh = 640, 430, 520, 260
d.rounded_rectangle([bx, by, bx + bw, by + bh], 30, fill=(250, 250, 250), outline=GRY, width=4)
d.text((bx + 170, by + 105), "触摸调光充电板", fill=(60, 60, 60), font=F(32))
d.rectangle([bx + 220, by + bh - 10, bx + 300, by + bh + 25], fill=(170, 170, 180), outline=GRY, width=2)
d.text((bx + 205, by + bh + 35), "Type-C 充电", fill=(60, 60, 60), font=F(28))
d.ellipse([bx + 400, by + 190, bx + 420, by + 210], fill=(230, 60, 60)); d.text((bx + 340, by + 215), "充电指示灯", fill=(60, 60, 60), font=F(22))
pads = {"BAT+": (bx + 450, by + 40, RED), "BAT-": (bx + 450, by + 85, BLK),
        "LED+": (bx + 70, by + 40, RED), "LED-": (bx + 70, by + 85, BLK), }
for k, (x, y, c) in pads.items():
    d.rectangle([x - 14, y - 12, x + 14, y + 12], fill=(230, 190, 90), outline=(150, 110, 30), width=2)
    d.text((x + 22 if "BAT" not in k else x - 150, y - 16), {"BAT+": "锂电 BAT+", "BAT-": "锂电 BAT-", "LED+": "OUT LED+", "LED-": "OUT LED-", "触摸": "触摸"}[k], fill=c, font=F(26))
# 电池座
cx, cy = 1350, 270
d.rounded_rectangle([cx, cy, cx + 400, cy + 110], 14, fill=(40, 40, 40))
d.rounded_rectangle([cx + 20, cy + 20, cx + 380, cy + 90], 30, fill=(230, 120, 170))
d.text((cx + 120, cy + 35), "18650 电池", fill="white", font=F(30))
d.text((cx + 365, cy - 48), "+", fill=RED, font=F(40)); d.text((cx + 8, cy - 48), "-", fill=BLK, font=F(40))
def wire(pts, c): d.line(pts, fill=c, width=7, joint="curve")
wire([(cx + 390, cy + 55), (cx + 430, cy + 55), (cx + 430, by + 40), (bx + 464, by + 40)], RED)
wire([(cx + 10, cy + 55), (cx - 30, cy + 55), (cx - 30, by + 85), (bx + 464, by + 85)], BLK)
# 灯丝
def filament(x, y, label):
    d.rectangle([x, y - 7, x + 600, y + 7], fill=(255, 190, 80), outline=(220, 140, 30))
    d.rectangle([x - 40, y - 16, x, y - 4], fill=(200, 160, 60)); d.ellipse([x - 34, y - 14, x - 26, y - 6], fill="white")
    d.rectangle([x - 40, y + 4, x, y + 16], fill=(200, 160, 60))
    d.text((x - 46, y - 52), "+ 有孔", fill=RED, font=F(24)); d.text((x - 46, y + 22), "- 没孔", fill=BLK, font=F(24))
    d.text((x + 620, y - 18), label, fill=(150, 90, 0), font=F(28))
    return (x - 40, y - 10), (x - 40, y + 10)
p1, n1 = filament(260, 860, "前面灯丝 80 mm")
p2, n2 = filament(260, 1010, "后面灯丝 80 mm")
lx = pads["LED+"][0]; ly = pads["LED+"][1]; nx = pads["LED-"][0]; ny = pads["LED-"][1]
wire([(lx - 14, ly), (520, ly)], RED)
d.rounded_rectangle([420, ly - 14, 520, ly + 14], 10, fill=(235, 215, 170), outline=(150, 120, 60), width=2)
for k, c in enumerate([(120, 70, 20), (20, 20, 20), (20, 20, 20), (200, 160, 40)]): d.rectangle([440 + k * 18, ly - 14, 448 + k * 18, ly + 14], fill=c)
d.text((330, ly - 50), "你已经焊上的限流电阻（保留）", fill=(120, 70, 20), font=F(22))
wire([(420, ly), (150, ly), (150, p1[1]), p1], RED); wire([(150, p1[1]), (150, p2[1]), p2], RED)
wire([(nx - 14, ny), (110, ny), (110, n1[1] + 0), n1], BLK); wire([(110, n1[1]), (110, n2[1]), n2], BLK)
for x, y in ((150, p1[1]), (110, n1[1])): d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(80, 80, 80))
# 触摸：板上标 TOUCH / 触摸 的是一个小圆孔（箭头指着），不是方形焊盘
tx, ty = bx + 70, by + 160
d.ellipse([tx - 12, ty - 12, tx + 12, ty + 12], fill=(230, 190, 90), outline=(150, 110, 30), width=3); d.ellipse([tx - 4, ty - 4, tx + 4, ty + 4], fill="white")
d.text((tx + 22, ty - 16), "TOUCH 触摸（小圆孔）", fill=(200, 140, 0), font=F(24))
# 背面 K 焊盘、+5V/-5V
d.rectangle([bx + bw + 30, by + 160, bx + bw + 50, by + 180], fill=(230, 190, 90)); d.rectangle([bx + bw + 55, by + 160, bx + bw + 75, by + 180], fill=(230, 190, 90))
d.text((bx + bw + 85, by + 155), "背面 K 焊盘：可另接一个按钮（选用）", fill=(110, 110, 110), font=F(22))
wire([(tx - 14, ty), (450, ty), (450, 720)], (200, 140, 0))
d.rectangle([400, 720, 500, 780], fill=(205, 125, 60), outline=(150, 80, 30), width=3)
d.text((520, 725), "铜箔，贴在外套前面内侧\n（细线焊进 TOUCH 小圆孔）", fill=(120, 70, 20), font=F(24))
# 注意
notes = ["① 两条灯丝「并联」：LED+ → 电阻 → 两个 +；两个 - 一起接 LED-",
         "② 电池红线 → BAT+，黑线 → BAT-，千万不要接反",
         "③ 背面 +5V / -5V 不用接（那是另一个充电输入，用 Type-C 就好）；每个焊点套热缩管",
         "④ 先不装进底座，接好后先试：摸一下开 / 调光 / 充电灯亮不亮",
         "⑤ 开到最亮 10 分钟，摸灯丝、两个 3R00 小电阻、电池，不烫手才装进去"]
for k, t in enumerate(notes): d.text((60, 1130 + k * 62), t, fill=(30, 30, 30), font=F(27))
im.save("wiring.png")
