"""水壶 TPU 底套：瓶底直径 78mm，包 30mm 高，侧面凸字名字。开口朝上直立打印，不需要支撑。"""
import numpy as np, trimesh, os
from shapely.geometry import Polygon
from shapely.ops import unary_union
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

NAME = "霆轩"
FONT = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
T = float(os.environ.get("BOOT_T", "2"))          # 壁厚 = 底厚 (mm)，默认 2，可用 BOOT_T=3 加厚
H, WALL, BASE, FILLET = 30.0, T, T, 5.0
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


LABEL_HALF = np.radians(30)           # 名字所在区域（正面 ±30°）不放花纹

def in_label(th):
    return abs((th + np.pi) % (2 * np.pi) - np.pi) < LABEL_HALF

def place(m, th, r, z):
    """把沿 +Y 方向（径向）建好的零件，转到角度 th（0 = 正面 -Y）、半径 r、高度 z。"""
    m = m.copy(); m.apply_translation([0, r, z])
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi + th, [0, 0, 1]))
    return m

def ribs(Ro, n=44, z0=4.0, z1=26.0, rr=1.1):
    out = []
    for k in range(n):
        th = 2 * np.pi * k / n
        if in_label(th): continue
        c = trimesh.creation.capsule(height=z1 - z0 - 2 * rr, radius=rr, count=[6, 6])
        c.apply_translation([0, 0, (z0 + z1) / 2])
        out.append(place(c, th, Ro - 0.3, 0))
    return out

def hex_holes(Ro, R=3.6, rows=(12.5, 19.5)):
    out, pitch = [], np.sqrt(3) * R + 1.6           # 孔与孔之间留 1.6mm 筋
    n = int(2 * np.pi * Ro / pitch)
    for i, z in enumerate(rows):
        for k in range(n):
            th = 2 * np.pi * (k + 0.5 * i) / n
            if in_label(th): continue
            ang = np.radians(90 + 60 * np.arange(6))           # 尖角朝上，打印不悬空
            hx = trimesh.creation.extrude_polygon(Polygon(np.c_[R * np.cos(ang), R * np.sin(ang)]), 12)
            hx.apply_translation([0, 0, -6])
            hx.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))  # 六角形竖起来，沿径向穿透
            out.append(place(hx, th, Ro, z))
    return out

def wave_cuts(Ro, n=6, depth=3.5, R=16.0):
    out = []
    for k in range(n):
        th = 2 * np.pi * (k + 0.5) / n                 # 正面中间是波峰
        c = trimesh.creation.cylinder(radius=R, height=14, sections=64)
        c.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
        out.append(place(c, th, Ro - 3, H + R - depth))
    return out

def clean(m, tol=0.05):
    """用 manifold 的 simplify 合并极短的边（布尔运算留下的细碎三角形），避免切片软件报错。"""
    import manifold3d as mf
    man = mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))
    man = man.simplify(tol)
    out = man.to_mesh()
    return trimesh.Trimesh(np.asarray(out.vert_properties)[:, :3], np.asarray(out.tri_verts), process=True)

def build(inner_d, style):
    b, Ro = boot(inner_d)
    add, cut = [wrapped_text(Ro)], []
    if style in ("ribs", "wave"): add += ribs(Ro, z1=(22.0 if style == "wave" else 26.0))
    if style == "hex": cut += hex_holes(Ro)
    if style == "wave": cut += wave_cuts(Ro)
    m = trimesh.boolean.union([b] + add, engine="manifold")
    if cut: m = trimesh.boolean.difference([m, trimesh.boolean.union(cut, engine="manifold")], engine="manifold")
    return clean(m)

if __name__ == "__main__":
    import sys
    out = os.path.dirname(os.path.abspath(__file__))
    styles = sys.argv[1:] or ["plain"]
    for style in styles:
        for tag, d in (("77mm_snug", 77.0), ("78mm_exact", 78.0)):
            m = build(d, style)
            name = f"bottle_boot_{style}_{tag}.stl" if style != "plain" else f"bottle_boot_77mm_snug_name.stl".replace("77mm_snug", tag)
            if T != 2: name = name.replace(".stl", f"_{T:g}mm_thick.stl")
            m.export(os.path.join(out, name))
            print(name, m.is_watertight, m.is_winding_consistent, "minedge", round(m.edges_unique_length.min(), 4), "tiny", int((m.area_faces < 1e-4).sum()), m.extents.round(1), len(m.faces), os.path.getsize(os.path.join(out, name)) // 1024, "KB")
