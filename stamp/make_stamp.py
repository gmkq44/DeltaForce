"""可换章面的印章
- 章身（PLA/PETG）：一个就好，底部有燕尾槽
- 章面（TPU 最好）：一块底板 + 凸字。底板两边是斜边（燕尾），从章身侧面推进去；随时换
用法：
  python3 make_stamp.py handle
  python3 make_stamp.py face "霆轩" [square|round] [输出名]
"""
import sys, os, numpy as np, trimesh
from shapely.geometry import box, Point, Polygon
from shapely import affinity
from shapely.ops import unary_union
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "MaShanZheng-Regular.ttf")
FALLBACK = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"      # 字库里没有的字（比如「囍」）用这个

def font_for(ch):
    from fontTools.ttLib import TTFont
    return FONT if ord(ch) in TTFont(FONT).getBestCmap() else FALLBACK

def glyph_poly(ch, px=900):
    """用 FreeType 把字画成高清图（填充规则跟字库一致），再描边成多边形"""
    from PIL import Image, ImageDraw, ImageFont
    import contourpy
    f = ImageFont.truetype(font_for(ch), px)
    im = Image.new("L", (int(px * 1.4), int(px * 1.4)), 0)
    ImageDraw.Draw(im).text((px * 0.2, px * 0.2), ch, font=f, fill=255)
    a = np.asarray(im, float) / 255.0
    a = np.pad(a, 2)
    lines = contourpy.contour_generator(z=a).lines(0.5)
    sh = None
    for ln in lines:
        if len(ln) < 4: continue
        p = Polygon(np.column_stack([ln[:, 0], -ln[:, 1]])).buffer(0)
        sh = p if sh is None else sh.symmetric_difference(p)
    return sh.simplify(px / 900 * 0.8)

PW, PL = 36.0, 36.0          # 章面底板：宽（燕尾方向）× 长（推进方向）
DOVE, PT = 1.5, 3.0          # 燕尾斜边 1.5 mm（45°），底板厚 3
RELIEF = 1.8                 # 字凸起高度
CLR = 0.2                    # 每边间隙
HW, HL = PW + 8, PL + 3      # 章身底座：宽 44，长 39（一头封住当挡块）

def prism(poly, z0, z1):
    out = []
    for g in getattr(poly, "geoms", [poly]):
        m = trimesh.creation.extrude_polygon(g, z1 - z0); m.apply_translation([0, 0, z0]); out.append(m)
    return out[0] if len(out) == 1 else trimesh.boolean.union(out, engine="manifold")
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
def rrect(l, w, r): return box(-l / 2, -w / 2, l / 2, w / 2).buffer(-r).buffer(r, quad_segs=8)

def dove_plate(w, l, t, dove, z0=0.0):
    """底板：贴床那面宽 w，往上 dove 高度内每边收 dove（45°），再直上到 t"""
    xs = [(-w / 2, z0), (w / 2, z0), (w / 2 - dove, z0 + dove), (w / 2 - dove, z0 + t), (-w / 2 + dove, z0 + t), (-w / 2 + dove, z0 + dove)]
    m = trimesh.creation.extrude_polygon(Polygon([(x, z) for x, z in xs]), l)   # 在 xz 截面，沿 y 拉
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    m.apply_translation([0, l / 2, 0])
    return m

def text_shape(txt, size, bold=0.25):
    """多个字：2 字竖排（印章习惯从右到左、从上到下），其他横排"""
    chars = list(txt)
    polys = []
    for ch in chars:
        sh = glyph_poly(ch)
        x0, y0, x1, y1 = sh.bounds
        polys.append(affinity.translate(sh, -(x0 + x1) / 2, -(y0 + y1) / 2))
    n = len(polys)
    if n == 4:      # 四字：右上、右下、左上、左下
        pos = [(0.5, 0.5), (0.5, -0.5), (-0.5, 0.5), (-0.5, -0.5)]; cell = size / 2
    elif n == 2:    # 二字竖排
        pos = [(0, 0.5), (0, -0.5)]; cell = size / 2
    else:
        pos = [((i - (n - 1) / 2), 0) for i in range(n)]; cell = size / n
    out = []
    for p, (px, py) in zip(polys, pos):
        x0, y0, x1, y1 = p.bounds; s = cell * 0.92 / max(x1 - x0, y1 - y0)
        if n == 2: s = min(cell * 0.94 / (y1 - y0), size * 0.92 / (x1 - x0))
        q = affinity.scale(p, s, s, origin=(0, 0))
        out.append(affinity.translate(q, px * cell, py * cell))
    g = unary_union(out)
    return g.buffer(bold, quad_segs=4).buffer(-0.15).buffer(0.15) if bold else g

def face(txt, shape="square", name=None):
    area = PW - 2 * DOVE - 2.0                       # 可刻范围 31
    if shape == "round":
        border = Point(0, 0).buffer(area / 2, 64).difference(Point(0, 0).buffer(area / 2 - 1.4, 64))
        inner = area - 2 * 1.4 - 3.0
        t = text_shape(txt, inner / 1.15)
    else:
        border = rrect(area, area, 1.5).difference(rrect(area - 2.8, area - 2.8, 0.8))
        inner = area - 2 * 1.4 - 2.4
        t = text_shape(txt, inner)
    art = unary_union([border, t])
    art = affinity.scale(art, -1, 1, origin=(0, 0))   # 左右反过来，盖出来才是正的
    plate = dove_plate(PW, PL, PT, DOVE)
    relief = prism(art.intersection(box(-PW / 2, -PL / 2, PW / 2, PL / 2)), PT - 0.01, PT + RELIEF)
    # 底板背面刻一个小箭头：指向字的上方（推进去时朝封口那头）
    arrow = Polygon([(-2.5, PL / 2 - 7), (2.5, PL / 2 - 7), (0, PL / 2 - 3)])
    m = D(U([plate, relief]), prism(arrow, -1, 0.6))
    name = name or f"stamp_face_{txt}_{shape}"
    m.export(os.path.join(HERE, name + ".stl"))
    print(name, m.is_watertight, m.extents.round(2), len(m.faces))
    return m

def handle():
    """章身：截面是蘑菇形握把，沿推进方向（y）拉伸；站着打（一头贴床），全部没有悬空
       燕尾槽开在底面（z=0），y=+ 那头封住当挡块，从 y=- 那头推进章面"""
    prof = unary_union([
        rrect(HW, 12.0, 2.0).intersection(box(-HW, 0, HW, 12.0)).union(box(-HW / 2 + 2, 0, HW / 2 - 2, 2)),
    ])
    base = box(-HW / 2, 0, HW / 2, 11.0).buffer(-2).buffer(2, quad_segs=6)
    base = base.union(box(-HW / 2, 0, HW / 2, 4))
    neck = Polygon([(-HW / 2 + 4, 9), (HW / 2 - 4, 9), (11, 26), (-11, 26)])
    bulb = Point(0, 34).buffer(13.5, 48).intersection(box(-99, 22, 99, 99))
    knob = unary_union([base, neck.buffer(3, quad_segs=6).intersection(box(-99, 6, 99, 30)), bulb])
    knob = knob.buffer(-1.5).buffer(1.5, quad_segs=8).union(box(-HW / 2, 0, HW / 2, 4))
    m = trimesh.creation.extrude_polygon(knob, HL)                      # xz 截面
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    m.apply_translation([0, HL / 2, 0])
    # 燕尾槽：章面倒过来插进去（字朝下）。槽口窄、里面宽
    w0 = PW - 2 * DOVE + 2 * CLR             # 槽口（底面）宽 = 底板直段宽
    w1 = PW + 2 * CLR                        # 槽顶宽 = 底板背面宽
    hd = PT + CLR                            # 槽深
    sec = Polygon([(-w0 / 2, -1), (w0 / 2, -1), (w0 / 2, hd - DOVE - CLR), (w1 / 2, hd - CLR), (w1 / 2, hd), (-w1 / 2, hd), (-w1 / 2, hd - CLR), (-w0 / 2, hd - DOVE - CLR)])
    slot = trimesh.creation.extrude_polygon(sec, PL + CLR + 5)
    slot.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    slot.apply_translation([0, HL / 2 - 3 + CLR, 0])                # 槽从 y=-HL/2 开到 y=HL/2-3
    m = D(m, slot)
    # 握把顶上封口那头刻一道小缺口 = 字的上方
    notch = trimesh.creation.box([3, 6, 6]); notch.apply_translation([0, HL / 2, 47.5])
    m = D(m, notch)
    if os.environ.get("OUT"): m.export(os.path.join(os.environ["OUT"], "st_handle.stl"))
    p = m.copy()                                     # 打印方向：封口那头贴床，站着打
    p.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
    p.apply_translation(-p.bounds[0] * [0, 0, 1] - [p.centroid[0], p.centroid[1], 0])
    p.export(os.path.join(HERE, "stamp_handle_PLA.stl"))
    n = p.face_normals; c = p.triangles_center
    print("handle", p.is_watertight, p.extents.round(2), len(p.faces), "overhang", round(p.area_faces[(n[:, 2] < -0.72) & (c[:, 2] > 0.3)].sum(), 1))
    return m

if __name__ == "__main__":
    if sys.argv[1] == "handle": handle()
    else: face(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "square", sys.argv[4] if len(sys.argv) > 4 else None)
