import sys, os, numpy as np, trimesh
from shapely.geometry import box
from shapely.ops import unary_union
import shapely.affinity as A
f=sys.argv[1]; SW=float(sys.argv[2]); ST=float(sys.argv[3]); s=trimesh.load(f); PT=2.6; L=10
sec=s.section([0,0,1],[0,0,1.5]); P2,T=sec.to_2D(); prof=A.affine_transform(unary_union(P2.polygons_full),[T[0,0],T[0,1],T[1,0],T[1,1],T[0,3],T[1,3]])
print("块数",len(s.split(only_watertight=False)),"尺寸",s.extents.round(2),"重 ≈ %.1f g TPU"%(s.volume/1000*1.21),"%d KB"%(os.path.getsize(f)//1024))
for st in (1.5, 2.0, 2.3):
    strip=box(-SW/2, PT, SW/2, PT+st)
    print(f"灯带 {SW}×{st}: 装好后被夹面积 {prof.intersection(strip).area:.3f} mm²（宽度每边压 0.05）；高度 {"被压 %.2f mm"%(st-1.9) if st>1.9 else "空 %.2f mm"%(1.9-st)}")
# 一边先塞进唇下，另一边压进去：灯带斜放、左边贴左墙，右边要越过右唇 → 右唇要弯开多少
ys=[y for y in np.arange(PT, PT+6, 0.05)]
cw=SW-0.1; op=cw-2.0
print(f"灯带一边塞进去后，另一边要压过唇：唇要弯开约 {max(0,(SW - (cw/2 + op/2))):.2f} mm（或灯带横向拱一下）；开口 {op:.1f} mm")
# 螺丝：头 5.5 从开口直接放进去、沉头装好
h=trimesh.creation.cone(radius=2.75,height=2.75,sections=48); h.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0])); h.apply_translation([0,0,2.75])
c=trimesh.creation.box([10,10,1.65]); c.apply_translation([0,0,2.75-0.825]); h=trimesh.boolean.intersection([h,c],engine="manifold")
h.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2,[1,0,0]))
worst=0
for y in np.arange(12,PT-0.05-0.001,-0.25):
    hh=h.copy(); hh.apply_translation([0,y-2.75,L/2]); v=trimesh.boolean.intersection([s,hh],engine="manifold").volume; worst=max(worst,v)
print("螺丝头从上面开口一路放下去到沉头孔：最大相交 %.3f mm³（头顶最后比槽底低 0.05）"%worst)
n=s.face_normals; cc=s.triangles_center; print("悬空（侧站打印）%.1f mm²"%s.area_faces[(n[:,2]<-0.72)&(cc[:,2]>0.3)].sum())
for T_ in (1.6,1.4,1.2): print(f"截面薄于 {T_}: {prof.difference(prof.buffer(-T_/2).buffer(T_/2)).area:.2f} mm²")
