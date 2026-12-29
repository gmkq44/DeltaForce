"""福字小人 v1：方块风「福」字身体 + 两只手（跟身体一体）+ 两条会动的腿（大腿、小腿、脚，用 1.75 mm 耗材当销子）。
身体背面朝下平放打印；腿的零件平放打印。都不用支撑。"""
import os, sys, numpy as np, trimesh
from shapely.geometry import box, Polygon, Point, LineString
from shapely.ops import unary_union
from shapely import affinity
from scipy import ndimage
from skimage.measure import marching_cubes
HERE = os.path.dirname(os.path.abspath(__file__)); VER = os.environ.get("VER", "1")
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
I = lambda a, b: trimesh.boolean.intersection([a, b], engine="manifold")
# ---------------- 尺寸 ----------------
DEPTH = 16.0      # 身体厚
ARM_D = 10.0      # 手臂厚（从背面算）
R_EDGE = 2.0
HR = 4.5          # 关节半径 = 腿厚/2
LEG_W, LEG_T = 11.0, 9.0
TONG = 5.2        # 舌片宽
GAP = 5.8         # 叉口宽（每边 0.3 间隙）
CLR = 1.2         # 关节圆头到对面零件的间隙
PIN_FORK, PIN_TONG = 1.9, 2.3   # 1.75 耗材：叉上紧、舌片上松
SC = 0.86         # 身体缩放
# ---------------- 「福」字（方块风，先在 66×70 的格子里画） ----------------
def P(*pts): return Polygon(pts)
S = []
S += [box(9, 58, 16, 70), box(2, 54, 22, 61), P((15, 54), (22, 54), (8, 35), (1, 35)), box(10, 0, 17, 50),
      P((16, 41), (16, 33), (32, 37), (32, 45))]                            # 礻
S += [box(27, 62, 66, 69)]                                                   # 一
S += [box(31, 37, 62, 56).difference(box(37, 43, 56, 50))]                   # 口
S += [box(27, 0, 66, 32).difference(box(33, 9, 60, 26)), box(44, 9, 49, 26), box(33, 15, 60, 20)]   # 田（底边 9 高，放胯关节）
S += [box(44, 55, 49, 63), box(44, 31, 49, 38)]                              # 连接短柱
body2 = affinity.scale(unary_union(S), SC, SC, origin=(0, 0))
arms2 = affinity.scale(unary_union([
    LineString([(4, 38), (-3, 22), (-8.5, 7)]).buffer(3.2),                           # 左臂
    LineString([(63, 26), (71, 18), (75.5, 7)]).buffer(3.2),                          # 右臂
]), SC, SC, origin=(0, 0))
def hand(cx, sgn):
    palm = Point(cx, 5.0).buffer(6.0); fingers = [Point(cx + sgn * 6.0, 2.2 + k * 3.0).buffer(2.3) for k in range(3)]
    return unary_union([palm] + fingers).intersection(box(-100, 0, 200, 100))
arms2 = unary_union([arms2, hand(-8.5 * SC - 1, -1), hand(75.5 * SC + 1, 1)])
X0 = -18; X1 = 76; Y1 = 64
HIPS = [13.5 * SC, 52.5 * SC]
print("身体+手 宽", round(unary_union([body2, arms2]).bounds[2] - unary_union([body2, arms2]).bounds[0], 1),
      "高", round(body2.bounds[3], 1), "身体部件数", len(getattr(body2, "geoms", [body2])))
# ---------------- SDF ----------------
RES = 0.3
def sdf2(geom, xs, ys):
    """精确的 2D 有符号距离（避免锯齿台阶）"""
    import shapely
    Xg, Yg = np.meshgrid(xs, ys, indexing="ij")
    pts = shapely.points(Xg.ravel(), Yg.ravel()); shapely.prepare(geom)
    d = shapely.distance(pts, geom.boundary); inside = shapely.contains_xy(geom, Xg.ravel(), Yg.ravel())
    return np.where(inside, -d, d).reshape(Xg.shape)
def ext_round(d2, Z, z0, z1, r):
    h = (z1 - z0) / 2; c = (z0 + z1) / 2
    wx = d2[..., None] + r; wy = np.abs(Z - c) - h + r
    return np.sqrt(np.maximum(wx, 0) ** 2 + np.maximum(wy, 0) ** 2) + np.minimum(np.maximum(wx, wy), 0) - r
def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def mc(F, org, res):
    F = np.pad(F, 1, constant_values=1.0)
    v, f, _, _ = marching_cubes(F, 0.0, spacing=(res, res, res))
    m = trimesh.Trimesh(v + np.array(org) - res, f); m.merge_vertices(); m.update_faces(m.nondegenerate_faces()); m.fill_holes()
    if m.volume < 0: m.invert()
    return m
def body_mesh():
    xs = np.arange(X0, X1, RES); ys = np.arange(-1, Y1, RES); zs = np.arange(-1, DEPTH + 1, RES)
    db = sdf2(body2, xs, ys); da = sdf2(arms2, xs, ys)
    Z = zs[None, None, :]
    F = smin(ext_round(db, Z, -3, DEPTH, R_EDGE), ext_round(da, Z, -3, ARM_D, R_EDGE), 1.2)
    F = np.maximum(F, -Z)                                                 # 背面平
    F = np.maximum(F, -(np.arange(-1, Y1, RES)[None, :, None] - 0.0))      # 底面切平（坐得稳）
    m = mc(F, (xs[0], ys[0], zs[0]), RES)
    # 胯关节舌片（在身体正面底部往外伸）
    AZ = DEPTH + HR + CLR
    for hx in HIPS:
        neck = trimesh.creation.box([TONG, 2 * HR, AZ - (DEPTH - 2)]); neck.apply_translation([hx, HR, (AZ + DEPTH - 2) / 2])
        cyl = trimesh.creation.cylinder(radius=HR, height=TONG, sections=64); cyl.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0])); cyl.apply_translation([hx, HR, AZ])
        hole = trimesh.creation.cylinder(radius=PIN_TONG / 2, height=TONG + 2, sections=32); hole.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0])); hole.apply_translation([hx, HR, AZ])
        m = D(U([m, neck, cyl]), hole)
    return m
# ---------------- 腿零件 ----------------
def xcyl(r, w, y, z, x0=0.0):
    c = trimesh.creation.cylinder(radius=r, height=w, sections=48); c.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0])); c.apply_translation([x0, y, z]); return c
def xknuckle(r, w, y, zc):
    """平放打印的关节圆头：下面补成 45° 斜面到床面，避免悬空（最远离轴 1.08r）。"""
    import manifold3d as mf
    c = mf.Manifold.cylinder(w, r, r, 96).rotate([0, 90, 0]).translate([-w / 2, y, zc])
    t = (np.sqrt(2) - 1) * r
    bar = mf.Manifold.cube([w, 2 * t, 0.01]).translate([-w / 2, y - t, zc - r])
    mm = mf.Manifold.batch_hull([c, bar]).to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts))
def rbox(x0, x1, y0, y1, z0, z1, r=1.2):
    """底面平、竖边和上边圆角的方块"""
    import manifold3d as mf
    ps = []
    for x in (x0 + r, x1 - r):
        for y in (y0 + r, y1 - r):
            ps.append(mf.Manifold.sphere(r, 24).translate([x, y, z1 - r]))
            ps.append(mf.Manifold.cylinder(0.01, r, r, 24).translate([x, y, z0]))
    mm = mf.Manifold.batch_hull(ps).to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts))
def segment(L, top="fork", bottom="tongue"):
    """局部坐标：上关节轴在 y=0，下关节轴在 y=-L；轴沿 X，z 中心 = HR。"""
    zc = HR; parts = []
    y_top = 0.0 if top == "fork" else -(HR + CLR)
    y_bot = -L + HR + CLR if bottom == "tongue" else -L
    parts.append(rbox(-LEG_W / 2, LEG_W / 2, y_bot, min(y_top, -1.0), 0, LEG_T))
    if top == "fork": parts.append(xknuckle(HR, LEG_W, 0, zc))
    if bottom == "tongue":
        parts.append(trimesh.creation.box([TONG, HR + CLR + 0.5, LEG_T]).apply_translation([0, -L + (HR + CLR + 0.5) / 2, zc]))
        parts.append(xknuckle(HR, TONG, -L, zc))
    m = U(parts)
    if top == "fork":
        g = trimesh.creation.box([GAP, 2 * (HR + CLR), LEG_T + 2]); g.apply_translation([0, 0, zc]); m = D(m, g)
        m = D(m, xcyl(PIN_FORK / 2, LEG_W + 2, 0, zc))
    if bottom == "tongue": m = D(m, xcyl(PIN_TONG / 2, TONG + 2, -L, zc))
    return m
def foot():
    m = segment(HR + CLR + 2, top="fork", bottom=None)
    e = trimesh.creation.icosphere(subdivisions=4, radius=1.0); e.apply_scale([8.5, 11.5, 10.5]); e.apply_translation([0, -16.5, 3.0])
    e = I(e, trimesh.creation.box([40, 40, 40]).apply_translation([0, 0, 20]))       # 后面切平贴床
    m = U([m, e]); g = trimesh.creation.box([GAP, 2 * (HR + CLR), LEG_T + 2]); g.apply_translation([0, 0, HR])
    m = D(m, g); return D(m, xcyl(PIN_FORK / 2, LEG_W + 2, 0, HR))
THIGH_L, SHIN_L = 22.0, 26.0
if __name__ == "__main__":
    body = body_mesh()
    thigh = segment(THIGH_L); shin = segment(SHIN_L); ft = foot()
    plate = []
    for k, (m, dx) in enumerate([(thigh, 0), (shin, 0), (ft, 0)]):
        for j in range(2):
            q = m.copy(); q.apply_translation([(k * 2 + j) * 15.0, 0, 0]); plate.append(q)
    legs = U(plate)
    import manifold3d as mf
    def simp(m, tol):
        M = mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32))).simplify(tol).to_mesh()
        s = trimesh.Trimesh(np.asarray(M.vert_properties)[:, :3], np.asarray(M.tri_verts)); return s if s.is_volume else m
    body = simp(body, float(os.environ.get("TB", 0.12))); legs = simp(legs, 0.05)
    out = {}
    for nm, m in (("body", body), ("legs", legs)):
        p = os.path.join(HERE, f"fu_figure_{nm}_v{VER}.stl"); m.export(p); out[nm] = m
        print(nm, "watertight", m.is_watertight, "尺寸", m.extents.round(1), os.path.getsize(p) // 1024, "KB")
    import pickle; pickle.dump(dict(thigh=thigh, shin=shin, foot=ft, body=body), open("/tmp/claude-0/s/864081222298/scratchpad/fig_parts.pkl", "wb"))
