import pickle, numpy as np, trimesh, sys
sys.path.insert(0, '.')
P = pickle.load(open("/tmp/claude-0/s/864081222298/scratchpad/fig2_parts.pkl", "rb"))
I = lambda a, b: trimesh.boolean.intersection([a, b], engine="manifold")
body, thigh, shin, ft = P["body"], P["thigh"], P["shin"], P["foot"]
HIPS, AZ, DEPTH = P["HIPS"], P["AZ"], P["DEPTH"]; HR, CLR, THIGH_L, SHIN_L = P["HR"], P["CLR"], P["THIGH_L"], P["SHIN_L"]
Rx = lambda a, c: trimesh.transformations.rotation_matrix(np.radians(a), [1, 0, 0], c)
BASE = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])   # 大腿局部 → 世界（水平向前）
def pose(hx, a_hip=0, a_knee=90, a_ank=0):
    T = Rx(-a_hip, [0, HR, AZ]) @ trimesh.transformations.translation_matrix([hx, 0, AZ]) @ BASE
    th = thigh.copy(); th.apply_transform(T)
    K = T @ trimesh.transformations.translation_matrix([0, -THIGH_L, 0])
    Ks = K @ Rx(a_knee, [0, 0, HR])  # 膝关节轴：大腿局部 (0,-L,HR)
    sh = shin.copy(); sh.apply_transform(Ks @ np.linalg.inv(BASE) @ BASE)
    A = Ks @ trimesh.transformations.translation_matrix([0, -SHIN_L, 0]) @ Rx(a_ank, [0, 0, HR])
    f = ft.copy(); f.apply_transform(A); return th, sh, f
# 1) 胯：大腿从往上翘 30° 到往下垂 100°，跟身体的相交
worst = 0
for hx in HIPS:
    for a in range(-30, 91, 5):
        th, _, _ = pose(hx, a); worst = max(worst, I(body, th).volume)
print("胯关节 -30°~+90°：大腿∩身体 最大", round(worst, 3), "mm³")
# 2) 膝：小腿相对大腿 0~100°；3) 踝 -40~+40
wk = max(I(*pose(HIPS[0], 0, a)[:2]).volume for a in range(0, 101, 10))
wa = max(I(*pose(HIPS[0], 0, 90, a)[1:]).volume for a in range(-40, 41, 10))
print("膝关节 0~100°：大腿∩小腿 最大", round(wk, 3), "mm³；踝关节 ±40°：小腿∩脚 最大", round(wa, 3), "mm³")
# 坐姿：大腿平放、小腿垂直，检查各零件两两不相交，也不碰另一条腿
parts = [body]
for hx in HIPS: parts += list(pose(hx))
w = 0
for i in range(len(parts)):
    for j in range(i + 1, len(parts)): w = max(w, I(parts[i], parts[j]).volume)
print("坐姿：所有零件两两相交 最大", round(w, 3), "mm³；大腿底", round(parts[1].bounds[0][1], 2), "身体底", round(body.bounds[0][1], 2))
pickle.dump(parts, open("/tmp/claude-0/s/864081222298/scratchpad/fig2_pose.pkl", "wb"))
# 悬空
for nm, m in (("身体", body), ("大腿", thigh), ("小腿", shin), ("脚", ft)):
    n = m.face_normals; c = m.triangles_center
    print(nm, "悬空面积", round(m.area_faces[(n[:, 2] < -0.72) & (c[:, 2] > 0.4)].sum(), 1), "mm²；重量(PLA 100%)", round(m.volume * 1.24e-3, 1), "g")
# 重心 / 稳定：身体底面接触范围 z（前后）
m = body; sl = m.section(plane_origin=[0, 0.3, 0], plane_normal=[0, 1, 0])
zz = sl.vertices[:, 2]; print("底面前后接触 z", round(zz.min(), 1), "~", round(zz.max(), 1), "；身体重心 z", round(m.center_mass[2], 1))
