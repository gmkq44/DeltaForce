"""福字小人 v4：身体放大（字高 66）、腿和脚缩小（腿宽 8.5、厚 7，脚小一号）。以下同 v2：照用户参考图，粗宋体「福」（Noto Serif SC Black 加粗 1 mm），身体厚 18 mm；
手臂从字两边伸下来，手掌平贴桌面；两条腿（大腿、小腿、蛋形脚）用 1.75 mm 耗材当销子。
身体背面朝下打印，腿零件平放打印，都不用支撑。"""
import os, numpy as np, trimesh, shapely
from shapely.geometry import box, Point, LineString, Polygon
from shapely.ops import unary_union
from shapely import affinity
from font_compare import glyph
import make_fu_figure as V1
from make_fu_figure import segment, ext_round, smin, mc, sdf2, U, D, I, PIN_TONG, PIN_FORK
# 腿缩小：模块里的全局尺寸改掉，segment() 用的就是新尺寸
HR, LEG_W, LEG_T, TONG, CLR = 3.5, 8.5, 7.0, 4.0, 1.0
V1.HR, V1.LEG_W, V1.LEG_T, V1.TONG, V1.GAP, V1.CLR = HR, LEG_W, LEG_T, TONG, TONG + 0.6, CLR
THIGH_L, SHIN_L = 18.0, 20.0
def foot():
    m = segment(HR + CLR + 1.5, top="fork", bottom=None)
    e = trimesh.creation.icosphere(subdivisions=4, radius=1.0); e.apply_scale([6.6, 8.8, 8.2]); e.apply_translation([0, -12.6, 2.4])
    e = I(e, trimesh.creation.box([40, 40, 40]).apply_translation([0, 0, 20]))
    m = U([m, e]); gb = trimesh.creation.box([V1.GAP, 2 * (HR + CLR), LEG_T + 2]); gb.apply_translation([0, 0, HR])
    return D(D(m, gb), V1.xcyl(PIN_FORK / 2, LEG_W + 2, 0, HR))
HERE = os.path.dirname(os.path.abspath(__file__)); VER = os.environ.get("VER", "4")
DEPTH = 18.0; ARM_D = 11.0; R_EDGE = 1.2; HAND_T = 3.6
FONT = os.path.join(HERE, "fonts/NotoSerifSC-Black.otf")
GS = 66.0; K = GS / 60.0
g = glyph(FONT, GS, 1.0, 0.4)
x0, y0 = g.bounds[0], g.bounds[1]
g = affinity.translate(g, -x0, -y0)
CUT = 2.6
# 田中间那一竖往下补到底（腿接在这里）
mid = g.intersection(box(0, 12, 200, 14))
cand = [p for p in getattr(mid, "geoms", [mid]) if 0.55 * g.bounds[2] < p.centroid.x < 0.8 * g.bounds[2]]
cx = cand[0].centroid.x; w = cand[0].bounds[2] - cand[0].bounds[0]
g = unary_union([g, box(cx - w / 2, 0, cx + w / 2, 12)])
g = g.intersection(box(-10, CUT, 200, 200)); g = affinity.translate(g, 0, -CUT)
W, H = g.bounds[2], g.bounds[3]
HD = float(os.environ.get("HD", 14.3 * K))
HIPS = [W / 2 - HD, W / 2 + HD]            # 两条腿对称在字的正中间两边
for hx in HIPS:                            # 胯关节底下要实心（补一点点）
    pad = box(hx - TONG / 2 - 0.4, 0, hx + TONG / 2 + 0.4, 2 * HR + 0.4)
    print("胯", round(hx, 1), "补料面积", round(pad.difference(g).area, 1), "mm²")
    g = unary_union([g, pad])
print("字 宽", round(W, 1), "高", round(H, 1), "部件", len(getattr(g, "geoms", [g])), "胯位置", np.round(HIPS, 1), "田中竖宽", round(w, 1))
# 手臂（在字的平面里，从字两边伸到桌面）
LH, RH = -6.0, W + 6.0            # 手掌中心 x
arms = unary_union([LineString([(5.5 * K, 24 * K), (-1, 14 * K), (LH + 1, 3)]).buffer(3.4, quad_segs=12),
                    LineString([(W - 4 * K, 22 * K), (W + 3, 13 * K), (RH - 1, 3)]).buffer(3.4, quad_segs=12)])
arms = arms.intersection(box(-50, 0, 200, 200))
def hand2(cxh, sgn):   # 手掌（x, z 平面），手指朝外、朝前
    palm = affinity.scale(Point(cxh, 11).buffer(1), 6.2, 7.6)
    fing = [Point(cxh + sgn * 1.0 + (k - 1) * 4.0, 19.0 - 1.2 * abs(k - 1)).buffer(2.2) for k in range(3)]   # 手指朝前
    th = Point(cxh + sgn * 6.3, 14).buffer(2.3)                                                                 # 大拇指朝外
    return unary_union([palm, th] + fing).intersection(box(-60, 0, 200, 200))
hands = unary_union([hand2(LH, -1), hand2(RH, 1)])
RES = 0.3
xs = np.arange(-25, W + 25, RES); ys = np.arange(-1, H + 1.5, RES); zs = np.arange(-1, 30, RES)
db = sdf2(g, xs, ys); da = sdf2(arms, xs, ys); dh = sdf2(hands, xs, zs)          # dh: [x, z]
Z = zs[None, None, :]; Y = ys[None, :, None]
Fb = ext_round(db, Z, -3, DEPTH, R_EDGE)
Fa = ext_round(da, Z, -3, ARM_D, 2.0)
wy = np.abs(Y - HAND_T / 2) - HAND_T / 2
dhx = dh[:, None, :]
Fh = np.sqrt(np.maximum(dhx + 1.2, 0) ** 2 + np.maximum(wy + 1.2, 0) ** 2) + np.minimum(np.maximum(dhx + 1.2, wy + 1.2), 0) - 1.2
F = smin(Fb, smin(Fa, Fh, 2.0), 1.5)
F = np.maximum(F, -Z); F = np.maximum(F, -Y)
body = mc(F, (xs[0], ys[0], zs[0]), RES)
AZ = DEPTH + HR + CLR
import manifold3d as mf
def tm(m): mm = m.to_mesh(); return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts))
for hx in HIPS:
    neck = trimesh.creation.box([TONG, 2 * HR, AZ - (DEPTH - 2)]); neck.apply_translation([hx, HR, (AZ + DEPTH - 2) / 2])
    cyl = V1.xcyl(HR, TONG, HR, AZ, hx); hole = V1.xcyl(PIN_TONG / 2, TONG + 2, HR, AZ, hx)
    body = D(U([body, neck, cyl]), hole)
def simp(m, tol):
    M = mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32))).simplify(tol); s = tm(M)
    return s if s.is_volume else m
body = simp(body, float(os.environ.get("TB", 0.15)))
thigh = segment(THIGH_L); shin = segment(SHIN_L); ft = foot()
plate = []
xpos = 0.0
for m in [thigh, thigh, shin, shin, ft, ft]:          # 每个零件之间留 3 mm 空隙（v4 的两个脚贴在一起了）
    w = m.extents[0]; q = m.copy(); q.apply_translation([xpos - m.bounds[0][0], 0, 0]); plate.append(q)
    xpos += w + 3.0
legs = simp(U(plate), 0.05)
print("腿零件分开的块数", len(legs.split(only_watertight=False)), "（应该是 6）；零件之间最小空隙",
      round(min(plate[i + 1].bounds[0][0] - plate[i].bounds[1][0] for i in range(5)), 2), "mm")
for nm, m in (("body", body), ("legs", legs)):
    p = os.path.join(HERE, f"fu_figure_{nm}_v{VER}.stl"); m.export(p)
    print(nm, "watertight", m.is_watertight, "尺寸", m.extents.round(1), os.path.getsize(p) // 1024, "KB")
import pickle; pickle.dump(dict(thigh=thigh, shin=shin, foot=ft, body=body, HIPS=HIPS, AZ=AZ, DEPTH=DEPTH, HR=HR, CLR=CLR, THIGH_L=THIGH_L, SHIN_L=SHIN_L), open("/tmp/claude-0/s/864081222298/scratchpad/fig2_parts.pkl", "wb"))
