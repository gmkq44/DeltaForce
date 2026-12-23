"""按下去会「哒哒哒」的钥匙扣 · 测试版（全部打印，不用键盘轴）
零件：
  1. clicker_body_PLA.stl   杯身：里面两片弹性舌片 + 两道导向墙 + 钥匙圈耳朵（站着打）
  2. clicker_button_PLA.stl 按键帽 + 带齿的杆（帽子顶面贴床，杆朝上打）
  3. clicker_spring_TPU.stl 小弹簧管（TPU，站着打）
原理：杆两边一排 45° 小齿，按下去一格一格刮过舌片的小凸点 → 哒哒哒；TPU 管把按键弹回来
"""
import os, numpy as np, trimesh
from shapely.geometry import box, Point, Polygon
HERE = os.path.dirname(os.path.abspath(__file__))
def prism(poly, z0, z1):
    m = trimesh.creation.extrude_polygon(poly, z1 - z0); m.apply_translation([0, 0, z0]); return m
U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
D = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
def xz_bar(sec, y0, y1):
    """xz 截面沿 y 拉伸"""
    m = trimesh.creation.extrude_polygon(sec, y1 - y0)
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    m.apply_translation([0, y1, 0]); return m

# ---- 尺寸 ----
CUP_OD, CUP_ID, FLOOR, CUP_H = 26.0, 22.0, 2.0, 20.0
SH = 4.0                 # 杆半宽（8 × 8）
TOOTH = 0.8              # 齿高
PITCH = 2.0
TRAVEL = 7.5             # 按下行程
SPRING_H = 12.0
SB = FLOOR + SPRING_H    # 静止时杆底高度 14
SHOULDER = 1.5           # 杆底挡肩（防止按键弹出去）
ZN = SB + SHOULDER + 0.35 # 凸点中心高度：静止时挡肩正好顶在凸点平底下面
BEAM_T, BEAM_W = 1.2, 6.0
GAP = 0.3
BX = SH + TOOTH + GAP    # 舌片内面 x
NUB = 0.8                # 凸点伸出量：尖在 x=4.3，不碰杆身，跟齿尖重叠 0.5 mm
CAP_D, CAP_T, SKIRT = 30.0, 4.0, 11.0
REST = CUP_H + TRAVEL + 1.0          # 静止时帽子底面高度 28.5

def seam_notch(r, z0, z1, d=0.6):
    """背面（+y，笑脸对面）一道竖的 V 槽：凹角，切片软件通常会把接缝放进去 → 人为接缝"""
    v = prism(Polygon([(0, r - d), (d, r + 0.5), (-d, r + 0.5)]), z0, z1)
    return v

def body():
    m = U([prism(Point(0, 0).buffer(CUP_OD / 2, 64), 0, CUP_H),
           prism(Point(CUP_OD / 2 + 3, 0).buffer(4.0, 32).union(box(CUP_OD / 2 - 1, -4, CUP_OD / 2 + 3, 4)), 0, 3.0)])
    m = D(m, prism(Point(0, 0).buffer(CUP_ID / 2, 64), FLOOR, CUP_H + 1))
    m = D(m, prism(Point(CUP_OD / 2 + 3, 0).buffer(1.8, 24), -1, 5))                 # 钥匙圈孔
    parts = [m]
    for sx in (1, -1):
        # 舌片：从底板竖起来的薄片，顶上有一道 45° 三角凸点朝杆
        beam = prism(box(min(sx * BX, sx * (BX + BEAM_T)), -BEAM_W / 2, max(sx * BX, sx * (BX + BEAM_T)), BEAM_W / 2), FLOOR - 0.01, ZN + NUB + 0.8)
        # 凸点：上面 45° 斜（齿往下刮），下面平的（卡住挡肩，按键不会被弹簧顶出去）
        nub = xz_bar(Polygon([(sx * (BX + 0.01), ZN - 0.3), (sx * (BX - NUB), ZN - 0.3), (sx * (BX - NUB), ZN), (sx * (BX + 0.01), ZN + NUB)]), -BEAM_W / 2, BEAM_W / 2)
        parts += [beam, nub]
        # 导向墙（y 两边夹住杆，杆不会转）
        parts.append(prism(box(-SH - 1, sx * (SH + GAP) if sx > 0 else -(SH + GAP + 1.6), SH + 1, sx * (SH + GAP + 1.6) if sx > 0 else -(SH + GAP)), FLOOR - 0.01, ZN + 2))
    # 弹簧定位圈
    parts.append(D(prism(Point(0, 0).buffer(6.2, 48), FLOOR - 0.01, FLOOR + 1.2), prism(Point(0, 0).buffer(4.8, 48), 0, 9)))
    m = U(parts)
    # 脸：两个眼睛 + 一个微笑，凹 0.6 mm（之后用黑色马克笔点）
    face = []
    for ex in (-4.5, 4.5):
        e = trimesh.creation.cylinder(radius=1.4, height=4, sections=24)
        e.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0])); e.apply_translation([ex, -CUP_OD / 2, 12.0]); face.append(e)
    from shapely.geometry import LineString
    t = np.linspace(np.pi * 1.15, np.pi * 1.85, 20)
    smile = LineString(np.column_stack([3.2 * np.cos(t), 9.6 + 3.2 * np.sin(t) + 1.2])).buffer(0.55, cap_style=1)
    sm = trimesh.creation.extrude_polygon(smile, 4); sm.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0])); sm.apply_translation([0, -CUP_OD / 2 + 0.6, 0])
    face.append(sm)
    for f in face: m = D(m, f)
    m = D(m, seam_notch(CUP_OD / 2, -1, CUP_H + 1))
    return m

def button(rest=True):
    """装好的位置（静止）。帽子 + 裙边 + 杆 + 齿 + 挡肩"""
    z0 = REST
    r = CAP_D / 2
    cap = trimesh.creation.revolve(np.array([[0, z0], [r, z0], [r, z0 + CAP_T - 1.0], [r - 1.0, z0 + CAP_T], [0, z0 + CAP_T]]), sections=64)   # 顶边 45° 倒角
    skirt = D(prism(Point(0, 0).buffer(CAP_D / 2, 64), z0 - SKIRT, z0 + 0.01), prism(Point(0, 0).buffer(CUP_OD / 2 + 0.3, 64), z0 - SKIRT - 1, z0 + 0.02))
    shaft = prism(box(-SH, -SH, SH, SH), SB, z0 + 0.01)
    parts = [cap, skirt, shaft]
    for sx in (1, -1):
        for k in range(3):                                          # 3 个齿：静止时在凸点上方 1.4、3.6、5.8 mm → 按一下 哒哒哒
            zc = ZN + 1.4 + 2.2 * k
            parts.append(xz_bar(Polygon([(sx * (SH - 0.01), zc - TOOTH), (sx * (SH + TOOTH), zc), (sx * (SH - 0.01), zc + TOOTH)]), -SH + 0.6, SH - 0.6))
        # 挡肩：下面 45° 导入，上面平的（卡住凸点，按键不会弹出去）
        parts.append(xz_bar(Polygon([(sx * (SH - 0.01), SB), (sx * (SH + 0.2), SB), (sx * (SH + 1.0), SB + 0.8), (sx * (SH + 1.0), SB + SHOULDER), (sx * (SH - 0.01), SB + SHOULDER)]), -SH + 0.6, SH - 0.6))
    return D(U(parts), seam_notch(CAP_D / 2, REST - SKIRT - 1, REST + CAP_T + 1, 0.5))

def spring():
    return D(prism(Point(0, 0).buffer(4.5, 48), FLOOR, FLOOR + SPRING_H), prism(Point(0, 0).buffer(3.3, 48), 0, 99))

def overhang(m):
    n = m.face_normals; c = m.triangles_center
    return round(m.area_faces[(n[:, 2] < -0.72) & (c[:, 2] > 0.3)].sum(), 1)

if __name__ == "__main__":
    b, k, s = body(), button(), spring()
    # 检查：静止 / 按到底，除了齿和凸点的故意重叠之外有没有撞到
    for nm, dz in (("rest", 0), ("pressed", -TRAVEL)):
        kk = k.copy(); kk.apply_translation([0, 0, dz])
        i = trimesh.boolean.intersection([b, kk], engine="manifold")
        print(nm, "body∩button", round(i.volume, 2) if len(i.faces) else 0)
    out = os.environ.get("OUT")
    if out:
        for nm, m in (("body", b), ("button", k), ("spring", s)): m.export(os.path.join(out, f"ck_{nm}.stl"))
    # 打印方向
    kp = k.copy(); kp.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])); kp.apply_translation([0, 0, -kp.bounds[0][2]])
    sp = s.copy(); sp.apply_translation([0, 0, -sp.bounds[0][2]])
    for nm, m in (("clicker_body_PLA", b), ("clicker_button_PLA", kp), ("clicker_spring_TPU", sp)):
        m.export(os.path.join(HERE, nm + ".stl"))
        print(nm, m.is_watertight, m.extents.round(1), len(m.faces), "overhang", overhang(m))
