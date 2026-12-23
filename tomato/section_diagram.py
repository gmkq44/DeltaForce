"""番茄按键 · 剖面示意（说明按键藏在哪、哪里分开、钥匙圈拉力怎么走）"""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Polygon, Rectangle, Ellipse, FancyArrowPatch
import subprocess
F = subprocess.check_output("fc-list | grep -i zenhei | head -1 | cut -d: -f1", shell=True, text=True).strip()
fm.fontManager.addfont(F); plt.rcParams["font.family"] = fm.FontProperties(fname=F).get_name()
a, c, zc, W = 18.5, 16.8, 17.0, 2.0
ZB = zc - c * np.sqrt(0.5)            # 底面平切（45° 处）
fig, ax = plt.subplots(figsize=(11, 9))
t = np.linspace(0, 2 * np.pi, 400)
X, Z = a * np.cos(t), zc + c * np.sin(t); m = Z >= ZB
# 番茄壳（红）：外圈 - 内圈，开口在顶 r=5.2
outer = np.column_stack([X, Z])[m]; inner = np.column_stack([(a - W) * np.cos(t), zc + (c - W) * np.sin(t)])[((zc + (c - W) * np.sin(t)) >= ZB)]
for side in (1, -1):
    o = outer[(outer[:, 0] * side >= 5.2)]; i = inner[(inner[:, 0] * side >= 7.5)]
    pts = np.vstack([o[np.argsort(o[:, 1])], i[np.argsort(-i[:, 1])]])
    ax.add_patch(Polygon(pts, closed=True, fc="#ef4b3f", ec="#a8261c", lw=1))
# 顶部内侧 45° 斜唇（卡住蘑菇帽）
for s in (1, -1):
    ax.add_patch(Polygon([(s * 5.2, 33.4), (s * 5.2, 31.2), (s * 8.2, 29.4), (s * 9.5, 30.6), (s * 7.0, 32.6)], fc="#ef4b3f", ec="#a8261c"))
# 底盖 + 方塔（红）
ax.add_patch(Rectangle((-13.0, ZB - 1.6), 26.0, 1.6, fc="#e0453a", ec="#a8261c"))
for s in (1, -1): ax.add_patch(Rectangle((s * 10.8 - (2.0 if s > 0 else 0), ZB), 2.0, 18.4 - ZB - 0.0, fc="#e0453a", ec="#a8261c"))
ax.add_patch(Rectangle((-10.8, 16.9), 3.8, 1.5, fc="#e0453a", ec="#a8261c")); ax.add_patch(Rectangle((7.0, 16.9), 3.8, 1.5, fc="#e0453a", ec="#a8261c"))
# 青轴（白/蓝）
ax.add_patch(Rectangle((-7.0, 18.4 - 5.0), 14.0, 5.0, fc="#f2f2f2", ec="#999"))
ax.add_patch(Polygon([(-7.8, 18.4), (7.8, 18.4), (6.0, 25.0), (-6.0, 25.0)], fc="#dfe9ef", ec="#999"))
ax.add_patch(Rectangle((-2.0, 25.0), 4.0, 5.0, fc="#2f8fd8", ec="#1d5f91"))
# 蘑菇帽（绿，里面）+ 穿过顶孔的柱 + 外面的蒂头叶子 + 茎 + 圈
ax.add_patch(Polygon([(-9.0, 30.0), (9.0, 30.0), (9.0, 30.4), (6.2, 32.6), (-6.2, 32.6), (-9.0, 30.4)], fc="#4caf50", ec="#2e7d32"))
ax.add_patch(Rectangle((-4.6, 32.5), 9.2, 2.6, fc="#4caf50", ec="#2e7d32"))
for x0 in (-9.5, 9.5): ax.add_patch(Ellipse((x0, 34.6), 11.5, 2.4, angle=-14 * np.sign(x0), fc="#5cbf60", ec="#2e7d32"))
ax.add_patch(Ellipse((0, 35.4), 9.0, 3.0, fc="#5cbf60", ec="#2e7d32"))
ax.add_patch(Rectangle((-1.9, 35.5), 3.8, 4.0, fc="#5cbf60", ec="#2e7d32"))
ax.add_patch(matplotlib.patches.Circle((0, 41.6), 2.6, fc="none", ec="#2e7d32", lw=4))
ax.plot([-30, 30], [ZB - 1.6, ZB - 1.6], color="#bbb", lw=1, ls=":")
def note(x, y, tx, ty, s, col="#222"):
    ax.add_patch(FancyArrowPatch((tx, ty), (x, y), arrowstyle="-|>", mutation_scale=14, color=col, lw=1.2)); ax.text(tx, ty, s, fontsize=13, color=col, va="center", ha="left" if tx > x else "right")
note(4.0, 27.5, 24, 30, "① 青轴藏在番茄肚子正中间")
note(-8.5, 31.0, -24, 36, "② 绿色「蘑菇帽」比顶孔大，\n    卡在番茄里面出不来")
note(-6.0, 34.0, -24, 43, "③ 分开的地方（一）：\n    叶子下面一圈，叶子盖住看不到", "#2e7d32")
note(9.0, ZB - 1.2, 24, 2, "④ 分开的地方（二）：\n    番茄底部的平底盖（挂着时朝下）", "#a8261c")
note(0, 44, 12, 46, "⑤ 钥匙圈一拉：力 → 茎 → 蘑菇帽 → 卡在番茄壳上\n    青轴完全不受力，拉不出来", "#1d5f91")
note(11.0, 12.0, 24, 14, "方塔（跟底盖一体）：撑住青轴", "#a8261c")
ax.set_xlim(-46, 52); ax.set_ylim(-2, 49); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("番茄按键剖面示意（从中间切开看）　按绿色蒂头 → 往下压青轴 → 哒！放手青轴弹簧把它推回来", fontsize=14)
plt.tight_layout(); plt.savefig("tomato_section.png", dpi=130)
