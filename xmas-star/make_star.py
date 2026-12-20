"""圣诞树顶发光星星：套在发光棒顶上（棒子的 LED / 电池 / 开关都不用拆）
- 星星分前后两片，打好后粘起来（A 片有一圈定位边）
- 每片都是「星星面贴床」打：面 + 侧墙，开口朝上，不用支撑；贴床那面带磨砂纹，刚好让光更柔
- 星星下面是套筒（八角外形 + 圆孔），两片各一半；套在棒子顶上 28 mm 的白色杯口
"""
import os, numpy as np, trimesh
from shapely.geometry import Polygon, box, Point
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__))
R_OUT, R_IN = 47.0, 21.5          # 星星外角半径、内角半径
WALL = 1.4                        # 墙厚（白 PETG 透光均匀；合缝处一半做定位边）
CUP_D, CLR = 28.0, 0.3            # 棒子杯口直径
BORE = CUP_D + 2 * CLR            # 套筒孔 28.6（内壁有 3 条压紧筋）
SOCK_W = BORE + 2 * 1.8           # 八角外形宽 32.2
H2 = SOCK_W / 2                   # 每片高度 = 套筒半宽 16.1 → 星星总厚 32.2
SOCK_DEPTH = 15.0                 # 杯口套进去的深度（用户指定 15 mm）
STOP_R = 12.0                     # 套筒顶上挡圈（杯口顶到这里停）

def prism(poly, z0, z1):
    ms = []
    for g in getattr(poly, "geoms", [poly]):
        m = trimesh.creation.extrude_polygon(g, z1 - z0); m.apply_translation([0, 0, z0]); ms.append(m)
    return ms[0] if len(ms) == 1 else trimesh.boolean.union(ms, engine="manifold")
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")

def star():
    pts = []
    for i in range(10):
        a = np.pi / 2 + i * np.pi / 5
        r = R_OUT if i % 2 == 0 else R_IN
        pts.append((r * np.cos(a), r * np.sin(a)))
    return Polygon(pts).buffer(-2.0, join_style=1).buffer(2.0, quad_segs=8)   # 角稍微圆一点

def along_y(sec, y0, y1):
    """xz 截面沿 y 拉伸"""
    m = trimesh.creation.extrude_polygon(sec, y1 - y0)
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))    # 截面 y → z，拉伸方向 → -y
    m.apply_translation([0, y1, 0])
    return m

def half(lip):
    s = star()
    y_top = -R_IN + 4.0                                  # 套筒伸进星星一点
    y_bot = y_top - SOCK_DEPTH - 6.0
    body = U([prism(s, 0, WALL), prism(s.difference(s.buffer(-WALL)), 0, H2)])
    # 套筒：八角外形（下面 45° 斜角，贴床打不悬空），中心在合缝面 z = H2
    c = 6.6                                                # 底面平段半宽；斜面正好 45°
    ze = SOCK_W / 2 - c
    octa = Polygon([(-SOCK_W / 2, H2), (-SOCK_W / 2, ze), (-c, 0.0), (c, 0.0), (SOCK_W / 2, ze), (SOCK_W / 2, H2)])
    sock = along_y(octa, y_bot, y_top)
    body = U([body, sock])
    # 孔：杯口段 28.6，上面挡圈 24 → 再通进星星里面
    bore = along_y(Point(0, H2).buffer(BORE / 2, 64), y_bot - 1, y_bot + SOCK_DEPTH)
    ring = along_y(Point(0, H2).buffer(STOP_R, 64), y_bot + SOCK_DEPTH - 0.01, y_top + 8)
    body = D(D(body, bore), ring)
    # 压紧筋：3 条（这一片里在孔底附近）
    ribs = []
    for ang in (-35, 0, 35):
        a = np.radians(ang - 90)
        cx, cz = (BORE / 2) * np.cos(a), H2 + (BORE / 2) * np.sin(a)
        ribs.append(along_y(Point(cx, cz).buffer(0.55, 12), y_bot + 1.5, y_bot + SOCK_DEPTH))
    body = U([body] + ribs)
    body = trimesh.intersections.slice_mesh_plane(body, [0, 0, -1], [0, 0, H2], cap=True)   # 合缝面以上切掉
    # 定位：A 片墙的内半边往上伸 1.6 mm；B 片墙的内半边往下让 1.7 mm
    keep = box(-99, y_top + 1, 99, 99).union(box(-99, -99, -SOCK_W / 2 - 1, 99)).union(box(SOCK_W / 2 + 1, -99, 99, 99))
    inner_half = s.buffer(-WALL / 2).difference(s.buffer(-WALL)).intersection(keep)
    if lip:
        body = U([body, prism(s.buffer(-WALL / 2 - 0.12).difference(s.buffer(-WALL)).intersection(keep), H2 - 0.01, H2 + 1.6)])
    else:
        body = D(body, prism(inner_half, H2 - 1.7, H2 + 1))
    return body

if __name__ == "__main__":
    for nm, lip in (("A", True), ("B", False)):
        m = half(lip)
        n = m.face_normals; c = m.triangles_center
        ov = m.area_faces[(n[:, 2] < -0.72) & (c[:, 2] > 0.3)].sum()
        print(nm, m.is_watertight, m.extents.round(1), len(m.faces), "overhang", round(ov, 1))
        m.export(os.path.join(HERE, f"star_half_{nm}.stl"))
        if os.environ.get("OUT"): m.export(os.path.join(os.environ["OUT"], f"star_{nm}.stl"))
