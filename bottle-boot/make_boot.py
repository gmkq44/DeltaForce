"""水壶 TPU 底套：瓶底直径 78mm，包 30mm 高，侧面凸字名字。开口朝上直立打印，不需要支撑。"""
import numpy as np, trimesh, os
from shapely.geometry import Polygon
from shapely.ops import unary_union
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

NAME = "霆轩"
FONT = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
H, WALL, BASE, FILLET = 30.0, 2.0, 2.0, 5.0
TEXT_H, TEXT_Z, EMBOSS = 16.0, 15.0, 0.8     # 字高、字中心高度、凸出高度 (mm)

def boot(inner_d, n=160):
    Ri, Ro = inner_d / 2, inner_d / 2 + WALL
    pts = [(0, 0), (Ro - 1.2, 0), (Ro, 1.2), (Ro, H - WALL / 2)]
    for a in np.linspace(0, np.pi, 9)[1:-1]:            # 顶部圆唇
        pts.append((Ri + WALL / 2 + WALL / 2 * np.cos(a), H - WALL / 2 + WALL / 2 * np.sin(a)))
    pts.append((Ri, H - WALL / 2))
    for a in np.linspace(0, np.pi / 2, 10):              # 内底圆角
        pts.append((Ri - FILLET + FILLET * np.cos(a), BASE + FILLET - FILLET * np.sin(a)))
    pts.append((0, BASE))
    return trimesh.creation.revolve(np.array(pts), sections=n), Ro

def text_poly():
    tp = TextPath((0, 0), NAME, size=10, prop=FontProperties(fname=FONT))
    shape = None
    for ring in tp.to_polygons():
        if len(ring) < 3: continue
        p = Polygon(ring).buffer(0)
        shape = p if shape is None else shape.symmetric_difference(p)   # 外框/内洞
    shape = shape.buffer(0.02)
    x0, y0, x1, y1 = shape.bounds
    s = TEXT_H / (y1 - y0)
    from shapely import affinity
    shape = affinity.translate(shape, -(x0 + x1) / 2, -(y0 + y1) / 2)
    shape = affinity.scale(shape, s, s, origin=(0, 0))
    return shape.buffer(0.15).simplify(0.05)              # 稍微加粗笔画，方便打印

def wrapped_text(Ro):
    poly = text_poly()
    parts = [trimesh.creation.extrude_polygon(g, EMBOSS + 0.4) for g in getattr(poly, "geoms", [poly])]
    m = trimesh.util.concatenate(parts)
    v, f = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, max_edge=1.5)
    x, y, z = v[:, 0], v[:, 1], v[:, 2]
    r = Ro - 0.4 + z
    th = x / Ro
    v2 = np.c_[r * np.sin(th), -r * np.cos(th), TEXT_Z + y]   # 贴在朝 -Y 的一面
    return trimesh.Trimesh(v2, f, process=True)

out = os.path.dirname(os.path.abspath(__file__))
for old in ("bottle_boot_77mm_snug.stl", "bottle_boot_78mm_exact.stl"):
    if os.path.exists(os.path.join(out, old)): os.remove(os.path.join(out, old))
for name, d in (("bottle_boot_77mm_snug_name.stl", 77.0), ("bottle_boot_78mm_exact_name.stl", 78.0)):
    b, Ro = boot(d)
    t = wrapped_text(Ro)
    m = trimesh.boolean.union([b, t], engine="manifold")
    print(name, m.is_watertight, m.is_winding_consistent, m.extents.round(1), len(m.faces),
          os.path.getsize(os.path.join(out, name)) // 1024 if os.path.exists(os.path.join(out, name)) else "")
    m.export(os.path.join(out, name))
