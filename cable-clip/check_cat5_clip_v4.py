import sys, os, numpy as np, trimesh
from shapely.geometry import Point
from shapely.ops import unary_union
f=sys.argv[1]; s=trimesh.load(f); PT=2.6; L=12
sec=s.section([0,0,1],[0,0,2.0]); P2,T=sec.to_2D(); prof=unary_union(P2.polygons_full)
import shapely.affinity as A; prof=A.affine_transform(prof,[T[0,0],T[0,1],T[1,0],T[1,1],T[0,3],T[1,3]])
print("块数",len(s.split(only_watertight=False)),"尺寸",s.extents.round(2),"重 ≈ %.1f g TPU"%(s.volume/1000*1.21),"文件 %d KB"%(os.path.getsize(f)//1024))
for d in (4.6,4.8,5.0,5.2,5.5):
    pen=0
    for y in np.arange(PT+14, PT+d/2-0.001, -0.02): pen=max(pen, d/2-prof.distance(Point(0,y)))
    seat=Point(0,PT+d/2).buffer(d/2,64); sq=prof.intersection(seat).area
    # 网线往上拔最多能动多少（碰到唇为止）
    rise=0
    for dy in np.arange(0,3,0.01):
        if prof.distance(Point(0,PT+d/2+dy))<d/2-0.001: break
        rise=dy
    print(f"网线 Ø{d}: 压进去每边撑开 {pen:.2f} mm；坐到底时被卡唇/槽压住 {max(0,d/2-prof.distance(Point(0,PT+d/2))):.2f} mm；上下能晃 {rise:.2f} mm；{'卡得住' if pen>0.05 else '卡不住'}")
# 沉头螺丝（DIN965 M3：头 5.5、高 1.65）：从一端沿槽底滑进去，再落进沉头孔
def head_at(y0,z):
    h=trimesh.creation.cone(radius=2.75,height=2.75,sections=48); h.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0])); h.apply_translation([0,0,2.75])
    c=trimesh.creation.box([10,10,1.65]); c.apply_translation([0,0,2.75-0.825]); h=trimesh.boolean.intersection([h,c],engine="manifold")
    h.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2,[1,0,0])); h.apply_translation([0,y0-2.75,z]); return h
seated=head_at(PT-0.05,L/2); print("螺丝头装好 ∩ 卡扣 %.3f mm³（头顶比槽底低 0.05）"%trimesh.boolean.intersection([s,seated],engine="manifold").volume)
# 螺丝头从上面开口压进去（TPU 撑开）：每边要撑开多少
hp=max(2.75-prof.distance(Point(0,y)) for y in np.arange(PT+1.7,PT+12,0.02))
print("螺丝头（Ø5.5）从上面开口压进去：每边撑开 %.2f mm；进到槽底以后宽 5.6，头可以平放进沉头孔"%hp)
n=s.face_normals; c=s.triangles_center; print("悬空（侧站打印）%.1f mm²"%s.area_faces[(n[:,2]<-0.72)&(c[:,2]>0.3)].sum())
for T_ in (1.6,1.5): print(f"截面薄于 {T_}: {prof.difference(prof.buffer(-T_/2).buffer(T_/2)).area:.2f} mm²")
op=min(prof.distance(Point(0,y)) for y in np.arange(PT+4,PT+9,0.02))*2; print("上面开口最窄 %.2f mm（螺丝刀杆要 ≤ 这个，或靠 TPU 撑开）"%op)
