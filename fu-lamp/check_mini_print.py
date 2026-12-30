import pickle, numpy as np, trimesh
from skimage.morphology import skeletonize
I = lambda a, b: trimesh.boolean.intersection([a, b], engine="manifold")
P = pickle.load(open("/tmp/claude-0/s/864081222298/scratchpad/mini_print.pkl", "rb"))
s = trimesh.load("fu_mini_shell_v1.stl"); c = trimesh.load("fu_mini_cover_v1.stl")
# 1 装配路径：背盖从后面 6 mm 外一路推进去
worst = 0
for dz in np.arange(-8.0, -1.59, 0.5):
    q = c.copy(); q.apply_translation([0, 0, dz]); worst = max(worst, I(s, q).volume)
q = c.copy(); q.apply_translation([0, 0, -1.6]); fin = I(s, q).volume
print("背盖推进去全程 与字壳相交最大", round(worst, 3), "mm³；装好后", round(fin, 3), "mm³")
# 间隙：背盖那圈边 到 字壳内壁
import shapely
from shapely.ops import unary_union
from shapely.geometry import Polygon
def sec(m, z):
    p = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]); p2, M = p.to_2D()
    return [shapely.affinity.affine_transform(g, [M[0,0], M[0,1], M[1,0], M[1,1], M[0,3], M[1,3]]) for g in p2.polygons_full]
S = sec(s, 0.8); C = sec(q, 0.8)
print("背盖那圈边 到 字壳内壁 最小间隙", round(unary_union(C).distance(unary_union(S)), 2), "mm（设计 0.4）")
# 2 顶面厚度、灯的空间
e, zc, zo = P["e"], P["zc"], P["zo"]; cav = e > 2.0
t = (zo - zc)[cav]; print("正面厚度：最薄", round(t.min(), 2), "mm；笔画中间（离边>5.4）都是", round(np.median((zo - zc)[e > 5.4]), 2), "mm")
print("放灯的空间：全宽高度", round(7.2 - 1.5, 1), "mm（扣掉背盖那圈边）")
sk = skeletonize(e > 3.0); Xg, Yg = P["Xg"], P["Yg"]
print("沿笔画中线总长约", round(sk.sum() * 0.25 / 10, 0), "cm（买 1 m 铜线灯够）")
# 3 悬空
for nm, m in (("字壳", s), ("背盖", c)):
    n = m.face_normals; ct = m.triangles_center
    a = m.area_faces[(n[:, 2] < -0.72) & (ct[:, 2] > 0.3)].sum()
    print(nm, "朝下面积", round(a, 1), "mm²；重量", round(m.volume * 1.24e-3, 1), "g（100% 填充）")
n = s.face_normals; ct = s.triangles_center; flat = (n[:, 2] < -0.95) & (ct[:, 2] > 0.3)
print("其中完全水平的天花板（要搭桥）", round(s.area_faces[flat].sum(), 1), "mm²")
from scipy import ndimage
flat = (zc >= zo - 1.2 - 1e-6) & (e > 2.0) & (zo >= 11.99)
print("水平天花板最宽的一段（搭桥长度）约", round(2 * (ndimage.distance_transform_edt(flat) * 0.25).max(), 1), "mm")
