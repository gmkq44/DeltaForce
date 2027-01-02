import sys, numpy as np, trimesh
from shapely.geometry import Point
f=sys.argv[1]; D=float(sys.argv[2]); s=trimesh.load(f)
PT=2.6; CH=D+0.3; cy=PT+CH/2; L=12
print("块数", len(s.split(only_watertight=False)), "尺寸", s.extents.round(2), "体积 %.2f cm³ ≈ %.1f g PETG"%(s.volume/1000, s.volume/1000*1.27))
# 1. 网线压进去的路径：不同直径的网线从上面往下，每 0.1 mm 算跟卡扣相交的宽度（=卡臂要被撑开多少）
for d in (D-0.5, D, D+0.3):
    worst=0
    for y in np.arange(cy+8, PT+d/2-0.001, -0.1):
        c=trimesh.creation.cylinder(radius=d/2, height=L-0.2, sections=64); c.apply_translation([0, y, L/2])
        sec=s.section([0,0,1],[0,0,L/2-3]); 
        poly=sec.to_planar()[0].polygons_full if sec is not None else []
        from shapely.ops import unary_union
        P=unary_union(poly); T=sec.to_planar()[1]
        # 截面多边形坐标 → 原坐标
        circ=Point(0,y).buffer(d/2,64)
        import shapely.affinity as A
        Pw=A.affine_transform(P,[T[0,0],T[0,1],T[1,0],T[1,1],T[0,3],T[1,3]])
        inter=Pw.intersection(circ)
        if not inter.is_empty:
            b=inter.bounds; w=(inter.area and (b[2]-b[0]))
            # 每边侵入深度
            L_=max(0, (-circ.bounds[0]) - (-(Pw.intersection(circ).bounds[0]))*0) 
        pen=0
        for side in (-1,1):
            part=inter.intersection(Point(side*5,y).buffer(5)) if not inter.is_empty else inter
            if not part.is_empty:
                xs=np.array(part.exterior.coords if part.geom_type=="Polygon" else [c for g in part.geoms for c in g.exterior.coords])[:,0]
                pen=max(pen, (d/2 - np.abs(xs).min()) if len(xs) else 0)
        worst=max(worst,pen)
    seated=Point(0,PT+d/2).buffer(d/2,64)
    print(f"网线 Ø{d:.1f}: 压进去时每边卡臂要撑开最多 {worst:.2f} mm；装好后跟卡扣相交 {Pw.intersection(seated).area:.3f} mm²，唇高过网线中心 {((cy+np.sqrt((CH/2)**2-((D-0.5)/2)**2))-(PT+d/2)):.2f} mm，入口 {D-0.5:.1f} {"<" if D-0.5<d else "≥"} 网线 {d:.1f} → {"卡得住" if D-0.5<d else "卡不住"}")
# 2. 卡臂弯曲应变（悬臂：长 L=唇到根，厚 1.6）
Larm=(cy+np.sqrt((CH/2)**2-((D-0.5)/2)**2))-PT; t=1.6; dlt=(D-(D-0.5))/2
print(f"卡臂长 {Larm:.1f} mm，撑开 {dlt:.2f} mm → 根部应变约 {1.5*t*dlt/Larm**2*100:.1f}%（PETG 屈服约 4–5%）")
# 3. 沉头螺丝：头径 5.5、高 1.65（DIN 965 M3），装好后头顶不高过底板顶
head=trimesh.creation.cone(radius=2.75, height=2.75, sections=48); head.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0]))
head.apply_translation([0,0,2.75]); cut=trimesh.creation.box([10,10,1.65]); cut.apply_translation([0,0,2.75-0.825]); head=trimesh.boolean.intersection([head,cut],engine="manifold")
head.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2,[1,0,0]))
head.apply_translation([0,PT-0.05-2.75,L/2])   # 头顶在底板顶下 0.05
print("螺丝头 ∩ 卡扣 %.3f mm³；头顶 y=%.2f（底板顶 %.1f）"%(trimesh.boolean.intersection([s,head],engine="manifold").volume, head.bounds[1][1], PT))
# 螺丝从一端滑进来（沿 z），头在槽里走：头(5.5) vs 槽宽
hz=head.copy(); hz.apply_translation([0,2.0,0])   # 头抬高到槽里
worst=0
for z in np.arange(-6,6.01,0.5):
    h2=hz.copy(); h2.apply_translation([0,0,z]); worst=max(worst,trimesh.boolean.intersection([s,h2],engine="manifold").volume)
print("螺丝从一端沿槽滑进来：最大相交 %.3f mm³"%worst)
n=s.face_normals; c=s.triangles_center
print("悬空（打印时侧站）%.1f mm²"%s.area_faces[(n[:,2]<-0.72)&(c[:,2]>0.3)].sum())
