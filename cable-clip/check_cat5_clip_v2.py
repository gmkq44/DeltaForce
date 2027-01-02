import pickle, numpy as np, trimesh, sys
from shapely.geometry import Point
d=pickle.load(open("/tmp/claude-0/s/864081222298/clip2.pkl","rb")); prof=d["prof"]; cy=d["cy"]; RI=d["RI"]; RO=d["RO"]; OPEN=d["OPEN"]; PT=d["PT"]
s=trimesh.load(sys.argv[1])
print("块数", len(s.split(only_watertight=False)), "尺寸", s.extents.round(2), "重 ≈ %.1f g PLA"%(s.volume/1000*1.24), "文件", "%d KB"%(__import__('os').path.getsize(sys.argv[1])//1024))
# 卡臂等效：根部（环外圈离开底板处）到唇的竖直力臂
lip_y = cy + np.sqrt(RI**2-(OPEN/2)**2)
root_y = cy - RO
h = lip_y - root_y
# 数值算弯曲：沿环臂中线积分 ∫h(s)² ds
Rm = (RI+RO)/2; a0 = np.arcsin(min(1,(d['NECK_W']/2+0.4)/RO)); a1 = np.pi - np.arcsin(OPEN/2/RI)   # 角度从正下方量
ang = np.linspace(a0, a1, 400); ys = cy - Rm*np.cos(ang); ds = Rm*(ang[1]-ang[0])
I2 = np.sum((lip_y-ys)**2)*ds; hroot = lip_y-ys[0]; t = RO-RI
print(f"卡臂：弧长 {Rm*(a1-a0):.1f} mm，唇高出根部 {hroot:.1f} mm，臂厚 {t:.1f}")
for dia in (4.6, 4.8, 5.0, 5.2, 5.5):
    pen=0
    for y in np.arange(cy+8, cy-(RI-dia/2)-0.001, -0.02):
        dist = prof.distance(Point(0,y)); pen=max(pen, dia/2-dist)
    seat_y = cy-(RI-dia/2) if dia<=2*RI else cy
    sq = max(0, dia/2 - prof.distance(Point(0,seat_y))) if dia>2*RI else 0
    dl = max(pen,0)   # 每边要撑开
    eps = dl*hroot*t/(2*I2)*100
    hold = "卡得住" if dia>OPEN+0.05 else "卡不住"
    print(f"网线 Ø{dia}: 压进去每边撑开 {dl:.2f} mm → 根部应变约 {eps:.1f}%（PLA 约 2.5–3% 开始变白/断）；装好后{'被环压 %.2f mm'%sq if sq else '不受压'}；{hold}")
# 螺丝头
head=trimesh.creation.cone(radius=2.75,height=2.75,sections=48); head.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0])); head.apply_translation([0,0,2.75])
cut=trimesh.creation.box([10,10,1.65]); cut.apply_translation([0,0,2.75-0.825]); head=trimesh.boolean.intersection([head,cut],engine="manifold")
head.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2,[1,0,0])); head.apply_translation([d["HX"],PT-0.05-2.75,6])
print("M3 沉头螺丝头 ∩ 卡扣 %.3f mm³，头顶比底板顶低 0.05"%trimesh.boolean.intersection([s,head],engine="manifold").volume)
print("螺丝孔中心离环外圈 %.1f mm（螺丝刀杆 ≤5 mm 粗可以直插）"%(d["HX"]-RO))
n=s.face_normals; c=s.triangles_center; print("悬空（侧站打印）%.1f mm²"%s.area_faces[(n[:,2]<-0.72)&(c[:,2]>0.3)].sum())
# 环壁厚 2D 检查
for T in (1.6,1.5):
    thin = prof.difference(prof.buffer(-T/2).buffer(T/2)); print(f"截面薄于 {T} 的面积 {thin.area:.2f} mm²")
