"""小老鼠自吸水盆（打印文件）
外盆 = 老鼠（PETG），底部 3 根小柱子托住内盆；内盆 = 同形状小一圈，平底，带导管（PETG）；
浮标 = 底部空心浮盘 + 红蘑菇帽（PLA），中间用一根普通吸管连接（剪成 STRAW_L 长）。
吸管外径用环境变量 STRAW（默认 6.0 mm）。"""
import os, numpy as np, trimesh
from skimage.measure import marching_cubes
from shapely.geometry import Point
import manifold3d as mf
HERE = os.path.dirname(os.path.abspath(__file__))
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
I = lambda a, b: trimesh.boolean.intersection([a, b], engine="manifold")
def smin(a, b, k): h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def ellsd(P, c, r):
    q = (P - c) / r; k0 = np.linalg.norm(q, axis=-1); k1 = np.linalg.norm(q / r, axis=-1); return k0 * (k0 - 1) / (k1 + 1e-9)
def capsule(P, a, b, r):
    pa = P - a; ba = b - a; h = np.clip((pa @ ba) / (ba @ ba), 0, 1); return np.linalg.norm(pa - h[..., None] * ba, axis=-1) - r
def cyl(r, z0, z1, x=0.0, y=0.0, n=64):
    c = trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=n); c.apply_translation([x, y, (z0 + z1) / 2]); return c
def simp(m, tol):
    M = mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32))).simplify(tol)
    t = M.to_mesh(); r = trimesh.Trimesh(np.asarray(t.vert_properties)[:, :3], np.asarray(t.tri_verts)); return r if r.is_volume else m

# ---------------- 尺寸 ----------------
H = 34.0; WALL = 2.4; FLOOR = 2.4
GAP, IWALL = 0.6, 1.6            # 内外盆间隙、内盆壁厚
IN_BOT = 15.0                    # 内盆底（下面是储水层）
SOIL = H - 4.0                   # 建议土面高度
WATER = 12.0                     # 建议最高水位
STRAW = float(os.environ.get("STRAW", 6.0))
GUIDE_IN = STRAW / 2 + 0.8       # 导管内半径（吸管周围留 0.8 mm）
GUIDE_OUT = GUIDE_IN + 1.2
TC = np.array([0.0, 18.5])       # 导管 / 浮标位置（盆后面）
DR, DT = 9.0, 4.0                # 浮盘半径、厚度
SOCK = STRAW / 2 + 0.12          # 插吸管的孔半径（紧配）
CAP_R, CAP_H = 4.5, 3.4          # 蘑菇帽

S = float(os.environ.get("RES", 0.4))
xs = np.arange(-38, 38, S); ys = np.arange(-46, 40, S); zs = np.arange(-2, 46, S)
X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij"); P = np.stack([X, Y, Z], -1)
ORG = np.array([xs[0], ys[0], zs[0]]) - S
def mc(field):
    v, f, _, _ = marching_cubes(np.pad(field, 1, constant_values=1.0), 0.0, spacing=(S, S, S))
    m = trimesh.Trimesh(v + ORG, f[:, ::-1]); m.merge_vertices(); m.update_faces(m.nondegenerate_faces())
    if not m.is_watertight: trimesh.repair.fill_holes(m)
    if m.volume < 0: m.invert()
    return m
def plan(x, y):
    a = np.sqrt(x ** 2 + (y - 6) ** 2) - 27.0; b = np.sqrt(x ** 2 + (y + 25) ** 2) - 9.0
    return smin(a, b, 14.0)
def bodysd(X, Y, Z):
    sc = 1.0 - 0.12 * ((Z - 16) / 18.0) ** 2
    return plan(X / sc, Y / sc) * sc
def surf_r(a, z):
    for rr in np.arange(40, 10, -0.1):
        if bodysd(np.array([rr * np.cos(a)]), np.array([rr * np.sin(a)]), np.array([z]))[0] < 0: return rr
body = bodysd(X, Y, Z)

def outer_pot():
    o = np.maximum(np.maximum(body, -Z), Z - H)
    # 尾巴：贴着盆脚、躺在桌面上绕半圈（底面就是打印平台，不用支撑）
    tt = np.linspace(0, 1, 16); ang = np.radians(90 + 130 * tt); rr_ = 2.0 - 1.0 * tt; zz = rr_
    pts = np.array([[(surf_r(a, z + 1.0) + 0.6) * np.cos(a), (surf_r(a, z + 1.0) + 0.6) * np.sin(a), z] for a, z in zip(ang, zz)])
    tail = 1e9
    for i in range(len(pts) - 1):
        tail = np.minimum(tail, capsule(P, pts[i], pts[i + 1], 2.0 - 1.0 * i / (len(pts) - 1)))
    o = smin(o, np.maximum(tail, -Z), 1.0)
    # 耳朵：3.6 mm 厚圆片，下半整片贴在盆壁上
    ear = 1e9
    for s in (-1, 1):
        a = np.radians(-90 + s * 44); n = np.array([np.cos(a), np.sin(a), 0.0])
        c = n * (surf_r(a, H - 3) + 0.4) + [0, 0, H - 0.5]
        d = P - c; dn = d @ n; rad = np.linalg.norm(d - dn[..., None] * n, axis=-1)
        ear = np.minimum(ear, np.maximum(rad - 8.0, np.abs(dn) - 1.8))
    o = smin(o, ear, 2.0)
    inner = np.maximum(body + WALL, FLOOR - Z)
    sdf = np.maximum(o, -inner)
    for s in (-1, 1):   # 眼睛凹坑（深 1 mm）、胡须刻线
        sdf = np.maximum(sdf, -ellsd(P, np.array([s * 9.5, -24.6, 20.5]), np.array([1.8, 1.4, 2.2])))
        for dz in (-2.0, 1.0):
            sdf = np.maximum(sdf, -capsule(P, np.array([s * 4.5, -33.0, 14.8 + dz * 0.3]), np.array([s * 13.0, -26.0, 14.8 + dz * 1.4]), 0.45))
    sdf = np.minimum(sdf, np.maximum(ellsd(P, np.array([0, -33.6, 15.5]), np.array([3.2, 2.6, 2.8])), -inner))  # 鼻子
    m = mc(sdf)
    posts = [cyl(2.2, FLOOR - 0.5, IN_BOT, x, y, 32) for x, y in POSTS]       # 3 根小柱子托住内盆（避开浮盘）
    return U([m] + posts)

POSTS = ((-12, -6), (12, -6), (0, -20))
def inner_pot():
    # v2：外盆中间鼓、盆口收窄，所以内盆必须按「盆口」的形状做成直筒，才能从盆口放进去
    sc_top = 1.0 - 0.12 * ((H - 16) / 18.0) ** 2
    cav = plan(X / sc_top, Y / sc_top) * sc_top + WALL + GAP + 0.3 + 0 * Z
    shell = np.maximum(np.maximum(cav, -(cav + IWALL)), np.maximum(IN_BOT - Z, Z - (H - 0.5)))
    floor = np.maximum(cav, np.maximum(IN_BOT - Z, Z - (IN_BOT + 1.6)))
    m = mc(np.minimum(shell, floor))
    gx, gy = TC
    guide = D(cyl(GUIDE_OUT, IN_BOT + 0.5, SOIL + 0.5, gx, gy), cyl(GUIDE_IN, IN_BOT - 1, SOIL + 2, gx, gy))
    m = U([m, guide])
    holes = [cyl(GUIDE_IN, IN_BOT - 2, IN_BOT + 3, gx, gy), cyl(2.2, IN_BOT - 2, IN_BOT + 3, -6, -10, 24)]        # 导管孔、棉绳孔
    for (x, y) in ((8, 2), (-8, 6), (6, 12) if False else (10, 10), (-12, -2), (2, -4)):                            # 漏水小孔 Ø1.6
        holes.append(cyl(0.8, IN_BOT - 2, IN_BOT + 3, x, y, 12))
    return D(m, U(holes))

def float_disk():
    """空心浮盘：外 Ø18 × 4，壁 0.8，里面 6 条筋（打印时顶面跨度短，不塌）；顶上中间一个吸管插孔。"""
    outer = cyl(DR, 0, DT, n=96)
    void = D(cyl(DR - 0.8, 0.8, DT - 0.8, n=96), cyl(SOCK + 0.8, -1, DT + 1, n=48))
    for k in range(6):
        rib = trimesh.creation.box([DR * 2, 0.8, DT]); rib.apply_translation([0, 0, DT / 2]); rib.apply_transform(trimesh.transformations.rotation_matrix(np.pi * k / 6, [0, 0, 1]))
        void = D(void, rib)
    boss = cyl(SOCK + 1.2, DT - 0.1, DT + 1.5, n=48)
    m = U([D(outer, void), boss])
    return D(m, cyl(SOCK, 0.8, DT + 2, n=48))               # 插孔深 4.7 mm，底部封住

def mushroom_cap():
    """蘑菇帽：平底朝下打印，底部一个吸管插孔。"""
    s = trimesh.creation.icosphere(subdivisions=3, radius=1); s.apply_scale([CAP_R, CAP_R, CAP_H])
    cap = trimesh.intersections.slice_mesh_plane(s, [0, 0, 1], [0, 0, 0], cap=True)
    rim = trimesh.creation.torus(major_radius=CAP_R - 0.5, minor_radius=0.5, major_sections=48, minor_sections=8); rim.apply_translation([0, 0, 0.5])
    cap = U([cap, cyl(CAP_R - 0.5, 0, 1.0, n=64), rim])
    return D(cap, cyl(SOCK, -1, 2.4, n=48))                 # 插孔深 2.4 mm

if __name__ == "__main__" and os.environ.get("INNER_ONLY") == "1":
    op = trimesh.load(os.path.join(HERE, "mouse_outer_pot_PETG.stl"))     # 已打印，不改
    ip = simp(inner_pot(), 0.1); ip.apply_translation([0, 0, IN_BOT - ip.bounds[0][2]])
    bad = []
    for dz in np.arange(0, H, 1.0):                                         # 从盆口一路往下放，检查会不会卡
        t = ip.copy(); t.apply_translation([0, 0, dz]); v = I(op, t).volume
        if v > 0.5: bad.append((round(dz, 1), round(v, 1)))
    print("insert path collisions:", bad[:5] or "none")
    fl = float_disk(); fl.apply_translation([TC[0], TC[1], FLOOR + 0.05]); print("disk∩inner", round(I(ip, fl).volume, 2))
    ipd = ip.copy(); ipd.apply_translation([0, 0, -ipd.bounds[0][2]])
    p = os.path.join(HERE, "mouse_inner_pot_v2_PETG.stl"); ipd.export(p)
    print("inner v2", ipd.is_watertight, ipd.extents.round(1), os.path.getsize(p) // 1024, "KB")
elif __name__ == "__main__":
    op = simp(outer_pot(), float(os.environ.get("TO", 0.15))); ip = simp(inner_pot(), float(os.environ.get("TI", 0.1))); fd = float_disk(); mc_ = mushroom_cap()
    # 浮力
    mass_pla = (fd.volume + mc_.volume) * 1.24e-3
    straw_L = None
    sink = None
    # 吸管长度：空水时浮盘贴底，蘑菇帽底面在导管口上方 0.5 mm
    cap_bottom_empty = SOIL + 1.0
    straw_L = (cap_bottom_empty + 2.4) - (FLOOR + 0.8)
    mass = mass_pla + 0.005 * straw_L                         # 吸管约 0.005 g/mm
    sink = mass / (np.pi * DR ** 2 * 1e-3)
    lift = WATER - FLOOR - sink
    print(f"STRAW Ø{STRAW}: 吸管剪 {straw_L:.1f} mm；浮标总重 {mass:.2f} g，吃水 {sink:.1f} mm；水位 {WATER} 时蘑菇抬高 {lift:.1f} mm")
    print(f"浮盘顶(含凸台) 满水时 {FLOOR + lift + DT + 1.5:.1f} mm < 内盆底 {IN_BOT}")
    print("inner∩outer", round(I(op, ip).volume, 2))
    fl = fd.copy(); fl.apply_translation([TC[0], TC[1], FLOOR + 0.05]); print("disk∩outer", round(I(op, fl).volume, 2), "disk∩inner", round(I(ip, fl).volume, 2))
    ipd = ip.copy(); ipd.apply_translation([0, 0, -ipd.bounds[0][2]])
    def overhang(m):
        nn = m.face_normals; c = m.triangles_center
        return round(m.area_faces[(nn[:, 2] < -0.72) & (c[:, 2] > m.bounds[0][2] + 0.6)].sum(), 1)
    for nm, m in (("mouse_outer_pot_PETG", op), ("mouse_inner_pot_PETG", ipd), ("float_disk_white_PLA", fd), ("mushroom_cap_red_PLA", mc_)):
        p = os.path.join(HERE, nm + ".stl"); m.export(p)
        print(nm, m.is_watertight, m.extents.round(1), "overhang", overhang(m), os.path.getsize(p) // 1024, "KB")
