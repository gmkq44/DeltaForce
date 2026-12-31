"""Baseus Bass BS2 Lite 耳机盒 —— 下半截 TPU 挂钩套 v10（v9 + 只收紧侧面、底部不收紧，盒子坐到正确高度；壁改 1.2 mm 比较软、每边紧 0.4；v7 改正圆孔，没有尖角；耳朵跟套子一样高 24、平顶；更小：孔 Ø4，外梁 3，只凸出约 7 mm）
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
HERE = os.path.dirname(os.path.abspath(__file__)); VER = os.environ.get("VER", "10"); RING = os.environ.get("RING") == "1"
W, H, Tk = 50.0, 51.0, 24.0
RF_BOT, RS_BOT, RTOP = 10.0, 8.0, 12.0
FIT, WALL, FLOOR = 0.4, 1.2, 1.2              # v9：TPU 95A 太硬 → 壁 1.2、底 1.2，每边紧 0.4
SLEEVE_H = 24.0                      # v3：用户画的，套高 24
USB_Z0, USB_W = 9.0, 14.0            # USB 口 U 形缺口：从离底 9 mm 开到顶，宽 14
WIN_M = 7.0                          # 底窗离边 7 mm
TAB_OUT, TAB_T, TAB_Z, HOLE_D = 16.0, 5.0, 12.0, 6.0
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
inner = -(case_sdf(X, Y, Z + FIT) + FIT)             # v10：盒子先往下移 FIT 再缩 FIT → 侧面紧 FIT，底面不紧（不会把盒子顶高）
sleeve = np.maximum.reduce([outer, inner, Z - SLEEVE_H])
# 底的板：z -FLOOR..0 全部实心（在外轮廓内），之后开窗
floorslab = np.maximum.reduce([outer, Z - 0.0, -(Z + FLOOR)])
sleeve = np.minimum(sleeve, floorslab)
def rect2(a, b, ha, hb, r):
    qa = np.abs(a) - (ha - r); qb = np.abs(b) - (hb - r)
    return np.sqrt(np.maximum(qa, 0)**2 + np.maximum(qb, 0)**2) + np.minimum(np.maximum(qa, qb), 0) - r
win = np.maximum(rect2(X, Y, W/2 - WIN_M, Tk/2 - WIN_M, 4.0), np.abs(Z) - 5)
# v3：USB-C 改成封闭的孔（用户量：口高 4，口底离盒底 13 → 中心 15）；孔 14×8 让插头外壳进得去
USB_ZC, USB_HW, USB_HH = 14.25, 15.0, 10.5   # v10：孔加大到 15×10.5（离盒底 9–19.5），口中心在 13 或 15 都插得进
usb = np.maximum(rect2(X, Z - USB_ZC, USB_HW/2, USB_HH/2, 3.0), -Y)
# 转轴片（用户量：中间 14 宽）下面留 16 宽、2 深的缺口，盖子翻开时不刮到套子
NOTCH_W, NOTCH_Z = 16.0, SLEEVE_H - 2.0
usb = np.minimum(usb, np.maximum.reduce([np.abs(X) - NOTCH_W/2, NOTCH_Z - Z, -Y]))
sleeve = np.maximum.reduce([sleeve, -win, -usb])
# v4 挂钩耳朵：照用户两张手画 —— 从上面看是跟套子连成一体的水滴形，有厚度
#   耳朵中心离盒边 7 mm，外圆 R7.5，平滑接进套子（smin k=10）；竖孔 Ø6（钥匙圈绕过外面 4.5 mm 的梁）
#   高度：贴墙处 19 mm，往外斜下来（顶面斜 30°），好看也不会悬空
EAR_CX, EAR_R, HOLE_R, EAR_H, EAR_K = W/2 + 3.55, 5.0, 2.0, SLEEVE_H, 7.0   # v7：孔 Ø4 贴墙（离盒子 ≥1.8），外梁 3
HOLE_Z = 11.0                                         # v7：孔放在耳朵高度中间
def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
ear_c = np.sqrt((X - EAR_CX)**2 + Y**2) - EAR_R
ear2d = smin(O2, ear_c, EAR_K)
ear2d = np.maximum.reduce([ear2d, (W/2 - 12) - X, -(O2 + 0.5)])    # 只在右边、只长在套子外面（不填 USB 孔、底窗）
top = Z - EAR_H                                       # v7：平顶，跟套子一样高
tab = np.maximum.reduce([ear2d, ear2d + CH - (Z + FLOOR), top, -(Z + FLOOR)])   # 底部也做 45° 倒角，跟套子一样
hole = np.sqrt((X - EAR_CX)**2 + (Z - HOLE_Z)**2) - HOLE_R   # v5：孔沿 y（前后）穿
# v8：正圆孔（用户要求，没有尖角，避免应力集中）
tab = np.maximum(tab, -hole)
tab = np.maximum(tab, inner)                           # 不要伸进盒子里（跟 v10 的内腔一致）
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
