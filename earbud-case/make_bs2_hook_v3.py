"""Baseus Bass BS2 Lite 耳机盒 —— 下半截 TPU 挂钩套 v3（照用户手画：高 24、USB 封闭孔、转轴下缺口）
用户实测：宽 50、高 51、厚 24，盖缝离底 30。
照片按比例估（50 mm 宽当比例尺，是估的）：
- 正面圆角方形，下角半径约 10；侧面下圆角约 8
- 背面转轴片从盖缝往下约 6.5 mm（到离底约 23.5）
- USB-C 在背面正中，中心离底约 13.5，口约 10×3（插头外壳约 12×6.5）
套子高 20（低过转轴片 3.5 mm，盖子照常打开）。
内侧比盒子每边小 0.25（TPU 会撑开、夹紧）；壁 2.0；底有 1.6 厚的底，中间开窗。
挂钩：右侧一片竖的耳朵，穿钥匙圈的孔 Ø5.5。"""
import os, numpy as np, trimesh
from skimage.measure import marching_cubes
HERE = os.path.dirname(os.path.abspath(__file__)); VER = os.environ.get("VER", "3"); RING = os.environ.get("RING") == "1"
W, H, Tk = 50.0, 51.0, 24.0
RF_BOT, RS_BOT, RTOP = 10.0, 8.0, 12.0
FIT, WALL, FLOOR = 0.25, 2.0, 1.6
SLEEVE_H = 24.0                      # v3：用户画的，套高 24
USB_Z0, USB_W = 9.0, 14.0            # USB 口 U 形缺口：从离底 9 mm 开到顶，宽 14
WIN_M = 7.0                          # 底窗离边 7 mm
TAB_OUT, TAB_T, TAB_Z, HOLE_D = 11.0, 5.0, 12.0, 5.5
RES = 0.25
def rr(a, b, ha, hb, cz, rtop, rbot):
    r = np.where(b > cz, rtop, rbot)
    qa = np.abs(a) - (ha - r); qb = np.abs(b - cz) - (hb - r)
    return np.sqrt(np.maximum(qa, 0)**2 + np.maximum(qb, 0)**2) + np.minimum(np.maximum(qa, qb), 0) - r
xs = np.arange(-W/2 - 4, W/2 + TAB_OUT + 4, RES); ys = np.arange(-Tk/2 - 4, Tk/2 + 4, RES); zs = np.arange(-FLOOR - 3, SLEEVE_H + 3, RES)
X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
RPLAN = 11.0                                         # v2：用户描底部轮廓，量到四角约 R11（厚 24，两头差不多是半圆）
def plan(X, Y, off=0.0):
    r = RPLAN; qa = np.abs(X) - (W/2 - r); qb = np.abs(Y) - (Tk/2 - r)
    return np.sqrt(np.maximum(qa, 0)**2 + np.maximum(qb, 0)**2) + np.minimum(np.maximum(qa, qb), 0) - r - off
def case_sdf(X, Y, Z):
    return np.maximum.reduce([rr(X, Z, W/2, H/2, H/2, RTOP, RF_BOT), rr(Y, Z, Tk/2, H/2, H/2, RTOP, RS_BOT), plan(X, Y)])
S = case_sdf(X, Y, Z)
outer = S - (WALL - FIT)                              # 外表面
outer = np.maximum(outer, -FLOOR - (Z - 0) + 0 * Z)   # 底面压平
outer = np.maximum(outer, -(Z + FLOOR - 0.0) * 1.0)
O2 = plan(X, Y, WALL - FIT)                           # 外壁竖直部分的平面轮廓
CH = 2.5                                              # 底部改成 45° 倒角，不用支撑
outer = np.minimum(outer, np.maximum.reduce([O2, O2 + CH - (Z + FLOOR) * 1.0, -(Z + FLOOR)]))
inner = -(S + FIT)                                    # 里面（盒子缩 0.25）
sleeve = np.maximum.reduce([outer, inner, Z - SLEEVE_H])
# 底的板：z -FLOOR..0 全部实心（在外轮廓内），之后开窗
floorslab = np.maximum.reduce([outer, Z - 0.0, -(Z + FLOOR)])
sleeve = np.minimum(sleeve, floorslab)
def rect2(a, b, ha, hb, r):
    qa = np.abs(a) - (ha - r); qb = np.abs(b) - (hb - r)
    return np.sqrt(np.maximum(qa, 0)**2 + np.maximum(qb, 0)**2) + np.minimum(np.maximum(qa, qb), 0) - r
win = np.maximum(rect2(X, Y, W/2 - WIN_M, Tk/2 - WIN_M, 4.0), np.abs(Z) - 5)
# v3：USB-C 改成封闭的孔（用户量：口高 4，口底离盒底 13 → 中心 15）；孔 14×8 让插头外壳进得去
USB_ZC, USB_HW, USB_HH = 15.0, 14.0, 8.0
usb = np.maximum(rect2(X, Z - USB_ZC, USB_HW/2, USB_HH/2, 3.0), -Y)
# 转轴片（用户量：中间 14 宽）下面留 16 宽、2 深的缺口，盖子翻开时不刮到套子
NOTCH_W, NOTCH_Z = 16.0, SLEEVE_H - 2.0
usb = np.minimum(usb, np.maximum.reduce([np.abs(X) - NOTCH_W/2, NOTCH_Z - Z, -Y]))
sleeve = np.maximum.reduce([sleeve, -win, -usb])
# 挂钩耳朵：右侧，竖片（xz 平面），从桌面一直到 TAB_Z+5，圆头
ex = W/2 + WALL - FIT - 1.0
tab2d = np.minimum(np.maximum.reduce([X - (ex + TAB_OUT - TAB_Z * 0 - 6.0), ex - 4 - X, Z - TAB_Z, -(Z + FLOOR)]),
                   np.sqrt((X - (ex + TAB_OUT - 6.0))**2 + np.maximum(Z - TAB_Z, 0)**2 + 0 * Z) - 6.0)
tab2d = np.maximum(tab2d, -(Z + FLOOR))
tab = np.maximum(tab2d, np.abs(Y) - TAB_T/2)
hole = np.maximum(np.sqrt((X - (ex + TAB_OUT - 6.0))**2 + (Z - TAB_Z)**2) - HOLE_D/2, np.abs(Y) - 10)
tab = np.maximum(tab, -hole)
tab = np.maximum(tab, -(S + FIT))                      # 不要伸进盒子里
F = np.minimum(sleeve, tab)
if RING:                                              # 试戴圈：只要 z 6..11 那一圈壁
    F = np.maximum.reduce([outer, inner, Z - 11.0, 6.0 - Z])
F = np.maximum(F, -(Z + FLOOR))
F = np.pad(F, 1, constant_values=1.0)
v, f, _, _ = marching_cubes(F, 0.0, spacing=(RES,)*3)
m = trimesh.Trimesh(v + np.array([xs[0], ys[0], zs[0]]) - RES, f); m.merge_vertices(); m.update_faces(m.nondegenerate_faces()); m.fill_holes()
if m.volume < 0: m.invert()
import manifold3d as mf
def mani(t):
    M = mf.Manifold(mf.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))
    mm = M.to_mesh(); return M, trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts))
M, full = mani(m)
best = full
for tol in (0.02, 0.04, 0.06):
    _, s = mani(full); Ms = M.simplify(tol); mm = Ms.to_mesh()
    s = trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts))
    if s.is_volume and len(s.faces) * 50 + 200 < 460_000: best = s; break
best.apply_translation([0, 0, -best.bounds[0][2]])                   # 底面放在 z=0
p = os.path.join(HERE, f"bs2_fit_ring_v{VER}_TPU.stl" if RING else f"bs2_hook_sleeve_v{VER}_TPU.stl"); best.export(p)
print("faces", len(best.faces), "volume", best.is_volume, "extents", best.extents.round(2), os.path.getsize(p)//1024, "KB")
import pickle; pickle.dump(dict(sleeve=best, FLOOR=FLOOR), open("/tmp/claude-0/s/864081222298/bs2%s.pkl" % ("ring" if RING else "hook"), "wb"))
