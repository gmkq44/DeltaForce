"""🐰 小白兔狸藻浸水盆（可打印版）
outer_pot_PETG.stl  外盆：储水 + 兔耳 + 小尾巴 + 胡萝卜管（白色 PETG，填充 100% 防漏）
inner_pot_PETG.stl  内盆：种植篮，底部细缝吸水（白色 PETG）
carrot_float_PLA.stl 胡萝卜浮标：底下是密封空心浮子，水够时胡萝卜从土里冒出来（橙色 PLA）
"""
import os, numpy as np, trimesh
from skimage import measure
from shapely.geometry import Point, box
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__))
T = trimesh.transformations
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
def prism(p, z0, z1):
    if p.geom_type == "MultiPolygon":
        return trimesh.util.concatenate([prism(g, z0, z1) for g in p.geoms])
    m = trimesh.creation.extrude_polygon(p, z1 - z0); m.apply_translation([0, 0, z0]); return m
def rev(pts, n=160): return trimesh.creation.revolve(np.array(pts, float), sections=n)

R, H, WALL, FLOOR = 30.0, 44.0, 2.4, 2.4
RI = R - WALL                         # 外盆内壁 27.6
TA = np.radians(-125)                 # 胡萝卜管位置（前左）
TR_IN, TR_OUT = 7.0, 8.4              # 已经打印好的外盆尺寸，不能改
TC = (RI - TR_OUT + 0.6)              # 管中心离圆心 20.2（管子跟外壁连在一起）
TX, TY = TC * np.cos(TA), TC * np.sin(TA)
WATER = 19.0                          # 满水高度（离桌面，内盆底泡水约 1.5 cm）
GAP = 0.6
IN_BOT = FLOOR + 2.0                  # 内盆底面 4.4（下面 2 mm 小脚）
IN_TOP = H - 1.0
SOIL = IN_TOP - 4.0                   # 土面大约 39
FL = 40.4                             # 浮标总长（底到胡萝卜顶）

def outer_pot():
    o = [[0, 0], [R - 4, 0], [R - 1, 3], [R + 0.6, 22], [R, H - 2.0], [R - 0.5, H - 0.6], [R - 1.2, H]]
    i = [[RI - 1.2, H], [RI - 0.4, H - 0.6], [RI, H - 2.0], [RI, FLOOR], [0, FLOOR]]
    pot = rev(o + i[0:0] + [[RI - 1.2 + 1.2, H]] + i[1:])
    # 胡萝卜管：立在盆底，跟外壁连成一体；底部 4 个进水口
    tube = prism(Point(TX, TY).buffer(TR_OUT, 96).difference(Point(TX, TY).buffer(TR_IN, 96)), FLOOR - 0.5, H - 3.0)
    tube = D(tube, prism(Point(0, 0).buffer(R + 5, 96).difference(Point(0, 0).buffer(RI - 0.01, 160)), 0, H + 1))
    for k in range(4):
        a = np.radians(45 + 90 * k)
        w = affinity.rotate(box(0, -1.8, TR_OUT + 1, 1.8), np.degrees(a), origin=(0, 0)); w = affinity.translate(w, TX, TY)
        tube = D(tube, prism(w, FLOOR - 1, FLOOR + 3.5))
    feet = []
    for k in range(4):
        a = np.radians(0 + 90 * k); feet.append(prism(Point(15 * np.cos(a), 15 * np.sin(a)).buffer(2.5, 32), FLOOR - 0.5, IN_BOT))
    return U([pot, tube, ears(), tail()] + feet)

def ears():
    """长兔耳：上面 1.2 cm 竖出盆边，下面 1.5 cm 贴着盆背当浮雕，跟盆壁大面积连在一起，不容易断。
    耳朵稍微往后仰、往外张；正面（朝盆中间）有 0.4 mm 浅凹，可以涂粉红。竖直打印不用支撑。"""
    res = 0.15; out = []; SPL, LEAN = 0.15, 0.12
    for sx in (-1, 1):
        u0 = sx * 10.0
        xs = np.arange(-8, 8, res); ts = np.arange(-6, 6, res); zs = np.arange(H - 18, H + 14, res)
        X, Tt, Z = np.meshgrid(xs, ts, zs, indexing="ij")
        Xr = X * np.cos(sx * SPL) - (Z - H) * np.sin(sx * SPL); Zr = X * np.sin(sx * SPL) + (Z - H) * np.cos(sx * SPL)
        tc = Tt - (Z - H) * np.tan(LEAN)
        d2 = (np.sqrt((Xr / 4.6) ** 2 + ((Zr + 1.5) / 13.5) ** 2) - 1) * 4.6
        dt = np.abs(tc) - 1.5; rr = 1.0
        f = np.hypot(np.maximum(d2 + rr, 0), np.maximum(dt + rr, 0)) + np.minimum(np.maximum(d2 + rr, dt + rr), 0) - rr
        pink = np.maximum((np.sqrt((Xr / 2.6) ** 2 + ((Zr - 5.5) / 5.0) ** 2) - 1) * 2.6, np.abs(tc + 1.5) - 0.4)
        f = np.maximum(f, -pink)
        fp = np.pad(f, 1, constant_values=1.0); v, fa, _, _ = measure.marching_cubes(fp, 0, spacing=(res,) * 3)
        v += [xs[0] - res, ts[0] - res, zs[0] - res]
        m = trimesh.Trimesh(v, fa); m.merge_vertices(); m.update_faces(m.nondegenerate_faces())
        if m.volume < 0: m.invert()
        ang = np.arctan2(np.sqrt(R ** 2 - u0 ** 2), u0); rc = 29.8
        m.apply_transform(T.rotation_matrix(ang - np.pi / 2, [0, 0, 1]))
        m.apply_translation([rc * np.cos(ang), rc * np.sin(ang), 0]); out.append(m)
    e = U(out)
    return D(e, rev([[0, FLOOR], [RI, FLOOR], [RI, H + 0.01], [0, H + 0.01]]))    # 盆里面不留耳朵

def tail():
    z = 20.0
    s = trimesh.creation.icosphere(subdivisions=3, radius=4.5); s.apply_translation([0, R + 2.0, z])
    pts = np.vstack([s.vertices, [[x, R - 1.5, z - 9.0] for x in (-2.5, 2.5)], [[x, R - 1.5, z + 2] for x in (-3, 3)]])
    return trimesh.convex.convex_hull(pts)

def inner_pot():
    out = Point(0, 0).buffer(RI - GAP, 160).difference(Point(TX, TY).buffer(TR_OUT + GAP, 96))
    inn = out.buffer(-1.6, join_style=1)
    m = U([prism(out.difference(inn), IN_BOT, IN_TOP), prism(out, IN_BOT, IN_BOT + 1.6)])
    # 底部 1 mm 细缝（土漏不出去，水可以进来）
    slots = [box(-30, y - 0.5, 30, y + 0.5) for y in np.arange(-22, 23, 3.5)]
    sl = prism(inn.buffer(-1.5).intersection(__import__("shapely").ops.unary_union(slots)), IN_BOT - 1, IN_BOT + 2.6)
    m = D(m, sl)
    # 侧面下方一圈小窗（1 mm 高）
    for k in range(18):
        a = np.radians(10 + 20 * k); x, y = (RI - GAP - 0.8) * np.cos(a), (RI - GAP - 0.8) * np.sin(a)
        if np.hypot(x - TX, y - TY) < TR_OUT + 6: continue
        w = affinity.rotate(box(-2.5, -1.5, 2.5, 1.5), np.degrees(a) + 90, origin=(0, 0)); w = affinity.translate(w, x, y)
        m = D(m, prism(w, IN_BOT + 2.5, IN_BOT + 3.5))
    return m

FR, HF, CH = 6.2, float(os.environ.get('HF', 20.0)), 9.4   # 浮子半径、直筒高度、胡萝卜高度（管内径 14 不变）

def float_profile(off=0.0):
    sh = FR - 3.0
    return [[0, off], [FR - off, off], [FR - off, HF], [3.0 - off * 0.4, HF + sh]]

def carrot_float():
    """v4：占满管子的密封空心浮子 + 卡通胡萝卜（上胖下尖、圆顶、几道浅纹）+ 三片圆圆的卡通叶子。没有细杆。"""
    z0 = HF + FR - 3.0                                   # 浮子收口的位置
    body = [[2.6, z0], [3.2, z0 + 2.0], [4.1, z0 + 5.0], [4.6, z0 + 6.8], [4.6, z0 + 7.6], [4.2, z0 + 8.5], [3.2, z0 + 9.1], [1.6, z0 + CH], [0, z0 + CH]]
    outer = rev(float_profile() + body, 128)
    void = rev([[0, 0.8], [FR - 0.8, 0.8], [FR - 0.8, HF - 0.2], [2.2, HF - 0.2 + FR - 3.0], [0, HF - 0.2 + FR - 3.0]], 128)
    m = D(outer, void)
    ribs = []
    for k in range(3):
        rb = prism(box(FR - 0.4, -0.45, TR_IN - 0.45, 0.45), 1.0, HF - 1.0); rb.apply_transform(T.rotation_matrix(k * 2 * np.pi / 3 + 0.5, [0, 0, 1])); ribs.append(rb)
    m = U([m] + ribs)
    # 胡萝卜上的浅横纹：短短的弧，不是整圈，比较自然
    rng = np.random.default_rng(7); cuts = []
    for z, a0 in ((z0 + 2.6, 20), (z0 + 4.4, 170), (z0 + 6.0, 290)):
        th = np.radians(np.linspace(a0, a0 + rng.uniform(50, 70), 14))
        arc = trimesh.creation.cylinder(radius=0.35, height=1, sections=12)
        for t in th:
            seg = trimesh.creation.icosphere(subdivisions=1, radius=0.35); seg.apply_scale([1, 1, 0.7])
            rr = np.interp(z, [p[1] for p in body], [p[0] for p in body])
            seg.apply_translation([rr * np.cos(t), rr * np.sin(t), z]); cuts.append(seg)
    m = D(m, U(cuts))
    # 一小撮叶子：5 片圆头小叶（厚 1.2），从顶上散开（可以涂绿色）
    leaves = []
    from shapely.geometry import Point as P
    import shapely.ops as so
    for k, (hgt, rad, tilt) in enumerate(((7.0, 1.7, 0.10), (5.8, 1.5, 0.45), (5.8, 1.5, 0.45), (5.2, 1.4, 0.55), (5.2, 1.4, 0.55))):
        shp = so.unary_union([P(0, hgt).buffer(rad, 32), P(0, hgt - rad * 0.9).buffer(rad * 0.75, 24), P(0, 0).buffer(0.7, 16)]).convex_hull
        lf = trimesh.creation.extrude_polygon(shp, 1.2); lf.apply_translation([0, 0, -0.6])
        lf.apply_transform(T.rotation_matrix(np.pi / 2, [1, 0, 0]))
        lf.apply_transform(T.rotation_matrix(-tilt, [0, 1, 0]))
        lf.apply_transform(T.rotation_matrix(k * 2 * np.pi / 5 + 0.3, [0, 0, 1]))
        lf.apply_translation([0, 0, z0 + CH - 0.8]); leaves.append(lf)
    return U([m] + leaves), z0 + CH

def float_check(f):
    PLA = 1.24e-3  # g/mm3
    mass = f.volume * PLA
    zs = np.linspace(0, 10, 201)
    for z in zs:
        sub = trimesh.intersections.slice_mesh_plane(f, [0, 0, -1], [0, 0, z], cap=True)
        if sub.volume * 1e-3 >= mass: return mass, z
    return mass, None

def overhang(m):
    nn = m.face_normals; c = m.triangles_center
    return round(m.area_faces[(nn[:, 2] < -0.72) & (c[:, 2] > m.bounds[0][2] + 0.3)].sum(), 1)

if __name__ == "__main__":
    import manifold3d as mf
    def simp(m, tol):
        M = mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32))).simplify(tol)
        t = M.to_mesh(); r = trimesh.Trimesh(np.asarray(t.vert_properties)[:, :3], np.asarray(t.tri_verts)); return r if r.is_volume else m
    op = simp(outer_pot(), 0.05); ip = simp(inner_pot(), 0.03); cf, FL = carrot_float(); cf = simp(cf, 0.02)
    mass, sink = float_check(cf)
    # 浮子的外体积（含空气）用来算吃水
    solid = rev(float_profile() + [[0, HF + FR - 3.0]], 128)
    for z in np.linspace(0.2, 12, 119):
        if trimesh.intersections.slice_mesh_plane(solid, [0, 0, -1], [0, 0, z], cap=True).volume * 1e-3 >= mass: break
    print(f"float mass {mass:.2f} g, sinks {z:.1f} mm → floats when water > {FLOOR + z:.1f} mm; full water {WATER} → carrot rises {WATER - FLOOR - z:.1f} mm")
    fz_full = WATER - z
    print("carrot head bottom/top full:", round(fz_full + FL - 10, 1), round(fz_full + FL, 1), " empty:", round(FLOOR + FL - 10, 1), round(FLOOR + FL, 1), " soil", SOIL)
    print("inner∩outer", round(trimesh.boolean.intersection([op, ip], engine="manifold").volume, 2))
    c2 = cf.copy(); c2.apply_translation([TX, TY, FLOOR]); print("float∩outer", round(trimesh.boolean.intersection([op, c2], engine="manifold").volume, 2), " float∩inner", round(trimesh.boolean.intersection([ip, c2], engine="manifold").volume, 2))
    ipd = ip.copy(); ipd.apply_translation([0, 0, -ipd.bounds[0][2]])
    for nm, m in (("outer_pot_PETG", op), ("inner_pot_PETG", ipd), ("carrot_float_PLA", cf)):
        p = os.path.join(HERE, nm + ".stl"); m.export(p)
        print(nm, m.is_watertight, m.extents.round(1), "overhang", overhang(m), os.path.getsize(p) // 1024, "KB")
    out = os.environ.get("OUT")
    if out:
        op.export(f"{out}/bpp_outer.stl"); ip.export(f"{out}/bpp_inner.stl"); c3 = cf.copy(); c3.apply_translation([TX, TY, fz_full]); c3.export(f"{out}/bpp_float.stl")
        for n, m in (("outer", op), ("inner", ip), ("float", c3)):
            ang = TA; nrm = [-np.sin(ang), np.cos(ang), 0]
            trimesh.intersections.slice_mesh_plane(m, nrm, [TX, TY, 0], cap=True).export(f"{out}/bpp_{n}_half.stl")
