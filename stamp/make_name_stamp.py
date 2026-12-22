"""横的名字章（印作业簿）：长条章身 + 可换长条章面
- 章面 64 × 24 mm，字横排；中文、英文、或「中文|English」两行
- 章面沿长边推进章身（燕尾槽），随时换
用法：
  python3 make_name_stamp.py handle
  python3 make_name_stamp.py face "霆轩|TING XUAN" 文件名 [frame|noframe]
"""
import sys, os, numpy as np, trimesh
from shapely.geometry import box, Polygon
from shapely import affinity
from shapely.ops import unary_union
from make_stamp import dove_plate, prism, U, D, rrect, DOVE, PT, RELIEF, CLR, HERE

MINI = os.environ.get("MINI") == "1"  # 小号：字高最多 12 mm、3 个字
PW, PL = (19.0, 44.0) if MINI else (24.0, 64.0)   # 章面：宽（燕尾方向 = 字高方向）× 长（推进方向 = 横排方向）
HW, HL = (PW + 6, PL + 3) if MINI else (PW + 8, PL + 3)
K = 0.78 if MINI else 1.0             # 握把截面缩放
ZH = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"                  # 中文：黑体，小字也清楚
EN = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"          # 英文：粗体

def line_poly(s, px=600):
    """整行字一起画（字距由字库决定），再描成多边形"""
    from PIL import Image, ImageDraw, ImageFont
    import contourpy
    font = ImageFont.truetype(EN if all(ord(c) < 128 for c in s) else ZH, px)
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), s, font=font)
    im = Image.new("L", (x1 - x0 + 40, y1 - y0 + 40), 0)
    ImageDraw.Draw(im).text((20 - x0, 20 - y0), s, font=font, fill=255)
    a = np.pad(np.asarray(im, float) / 255.0, 2)
    sh = None
    for ln in contourpy.contour_generator(z=a).lines(0.5):
        if len(ln) < 4: continue
        p = Polygon(np.column_stack([ln[:, 0], -ln[:, 1]])).buffer(0)
        sh = p if sh is None else sh.symmetric_difference(p)
    sh = sh.simplify(px / 600 * 5.0)
    b = sh.bounds
    return affinity.translate(sh, -(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)

def fit(p, w, h):
    b = p.bounds; s = min(w / (b[2] - b[0]), h / (b[3] - b[1]))
    return affinity.scale(p, s, s, origin=(0, 0))

def art(text, frame=True):
    """盖出来的样子（正的）：X 横向，Y 向上"""
    AW, AH = PL - 4.0, PW - 2 * DOVE - 2.0          # 60 × 19
    parts = []
    if frame:
        parts.append(rrect(AW, AH, 2.0).difference(rrect(AW - 2.4, AH - 2.4, 1.0)))
        tw, th = AW - 6.0, AH - 5.0
    else:
        tw, th = AW - 2.0, AH - 2.0
    if os.environ.get("TEXT_H"): th = min(th, float(os.environ["TEXT_H"]))   # 指定字高
    lines = text.split("|")
    if len(lines) == 1:
        parts.append(fit(line_poly(lines[0]), tw, th))
    else:
        h1, gap = th * 0.58, th * 0.08; h2 = th - h1 - gap
        a1 = fit(line_poly(lines[0]), tw, h1); a2 = fit(line_poly(lines[1]), tw, h2)
        parts += [affinity.translate(a1, 0, th / 2 - h1 / 2), affinity.translate(a2, 0, -th / 2 + h2 / 2)]
    g = unary_union(parts)
    return g.buffer(0.2, quad_segs=2).buffer(-0.1, quad_segs=2).buffer(0.1, quad_segs=2).simplify(0.04)   # 加粗一点点，打印比较稳

def face(text, name, frame=True):
    a = art(text, frame)
    a = affinity.rotate(a, -90, origin=(0, 0))       # 装好后：字横排沿长边，字的上方 = 章身有三角记号那边（+x）
    a = affinity.scale(a, -1, 1, origin=(0, 0))      # 打印时章面是翻过来的 → 左右反
    plate = dove_plate(PW, PL, PT, DOVE)
    relief = prism(a, PT - 0.01, PT + RELIEF)
    arrow = Polygon([(-PW / 2 + 9, -3), (-PW / 2 + 9, 3), (-PW / 2 + 4.5, 0)])   # 背面箭头（打印时朝 -x = 装好后朝 +x）
    m = D(U([plate, relief]), prism(arrow, -1, 0.6))
    m.export(os.path.join(HERE, name + ".stl"))
    print(name, m.is_watertight, m.extents.round(2), len(m.faces), os.path.getsize(os.path.join(HERE, name + ".stl")) // 1024, "KB")
    return m

def handle():
    """长条握把：截面（短边方向）蘑菇形，沿长边拉伸；站着打，一头贴床"""
    from shapely.geometry import Point
    base = box(-HW / 2, 0, HW / 2, 10.0 * K).buffer(-2).buffer(2, quad_segs=6).union(box(-HW / 2, 0, HW / 2, 4))
    neck = Polygon([(-HW / 2 + 3, 8 * K), (HW / 2 - 3, 8 * K), (8 * K, 22 * K), (-8 * K, 22 * K)]).buffer(2.5 * K, quad_segs=6).intersection(box(-99, 5 * K, 99, 26 * K))
    bulb = Point(0, 29 * K).buffer(10.5 * K, 48).intersection(box(-99, 18 * K, 99, 99))
    prof = unary_union([base, neck, bulb]).buffer(-1.5).buffer(1.5, quad_segs=8).union(box(-HW / 2, 0, HW / 2, 4))
    m = trimesh.creation.extrude_polygon(prof, HL)
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    m.apply_translation([0, HL / 2, 0])
    w0, w1, hd = PW - 2 * DOVE + 2 * CLR, PW + 2 * CLR, PT + CLR
    sec = Polygon([(-w0 / 2, -1), (w0 / 2, -1), (w0 / 2, hd - DOVE - CLR), (w1 / 2, hd - CLR), (w1 / 2, hd), (-w1 / 2, hd), (-w1 / 2, hd - CLR), (-w0 / 2, hd - DOVE - CLR)])
    slot = trimesh.creation.extrude_polygon(sec, PL + CLR + 5)
    slot.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    slot.apply_translation([0, HL / 2 - 3 + CLR, 0])
    m = D(m, slot)
    # +x 侧面刻一个三角 = 字的上方
    tri = prism(Polygon([(-3.5, 4.5), (3.5, 4.5), (0, 9.0)]), -1, 0.8)   # 在 yz 平面
    tri.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))   # 法线朝 +x
    tri.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    tri.apply_translation([HW / 2 - 0.6, 0, 0])
    m = D(m, tri)
    # 两侧底座正中刻一道 V 槽 = 字的中心，盖的时候对准位置用
    for sx in (1, -1):
        v = prism(Polygon([(0, -1.2), (1.2, 0), (0, 1.2), (-1.2, 0)]), -1, 99)          # xy 菱形 → 竖直的 V 槽
        v.apply_translation([sx * HW / 2, 0, 0])
        m = D(m, D(v, prism(box(-99, -99, 99, 99), 6.0 * K, 200)))
    if os.environ.get("OUT"): m.export(os.path.join(os.environ["OUT"], "ns_handle.stl"))
    p = m.copy()
    p.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
    p.apply_translation([-p.centroid[0], -p.centroid[1], -p.bounds[0][2]])
    p.export(os.path.join(HERE, "mini_stamp_handle_PLA.stl" if MINI else "name_stamp_handle_PLA.stl"))
    n = p.face_normals; c = p.triangles_center
    print("handle", p.is_watertight, p.extents.round(2), "overhang", round(p.area_faces[(n[:, 2] < -0.72) & (c[:, 2] > 0.3)].sum(), 1))
    return m

if __name__ == "__main__":
    if sys.argv[1] == "handle": handle()
    else: face(sys.argv[2], sys.argv[3], (sys.argv[4] if len(sys.argv) > 4 else "frame") == "frame")
