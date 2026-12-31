import pickle, numpy as np, trimesh, sys
sys.path.insert(0, ".")
d = pickle.load(open("/tmp/claude-0/s/864081222298/bs2hook.pkl", "rb")); s = d["sleeve"]; FL = d["FLOOR"]
from skimage.measure import marching_cubes
W,H,Tk=50,51,24
def rr(a,b,ha,hb,cz,rt,rb):
    r=np.where(b>cz,rt,rb); qa=np.abs(a)-(ha-r); qb=np.abs(b-cz)-(hb-r)
    return np.sqrt(np.maximum(qa,0)**2+np.maximum(qb,0)**2)+np.minimum(np.maximum(qa,qb),0)-r
R=0.3; xs=np.arange(-27,27,R); ys=np.arange(-14,14,R); zs=np.arange(-1,53,R)
X,Y,Z=np.meshgrid(xs,ys,zs,indexing="ij")
S=np.maximum(rr(X,Z,W/2,H/2,H/2,12,10),rr(Y,Z,Tk/2,H/2,H/2,12,8))
v,f,_,_=marching_cubes(np.pad(S,1,constant_values=1),0,spacing=(R,)*3)
case=trimesh.Trimesh(v+[xs[0]-R,ys[0]-R,zs[0]-R],f[:,::-1]); case.merge_vertices(); case.fill_holes(); case.fix_normals(); print("case vol", case.is_volume); case.apply_translation([0,0,FL])
print("split 块数", len(s.split(only_watertight=False)))
inter=trimesh.boolean.intersection([s,case],engine="manifold").volume
print(f"盒子∩套 {inter:.0f} mm³（TPU 每边紧 0.25，会撑开）")
# 盖缝/转轴：套子最高点 vs 转轴片底 (离底 23.5)
print("套子顶 离盒底", round(s.bounds[1][2]-FL,2), "mm；转轴片底约 23.5 → 余", round(23.5-(s.bounds[1][2]-FL),2))
# USB 插头外壳 12.5×7 中心离底 13.5，后面伸出 → 跟套子相交?
plug=trimesh.creation.box([12.5,15,7]); plug.apply_translation([0,Tk/2+7.5-1,13.5+FL])
print("USB 插头∩套", round(trimesh.boolean.intersection([s,plug],engine="manifold").volume,3), "mm³")
# 往下套进去的路径：TPU 套装上时，盒子从上往下放 —— 盒子最宽处 vs 套口
n=s.face_normals; a=s.area_faces
print("悬空面积(nz<-0.72，不含贴桌底面)", round(a[(n[:,2]<-0.72)&(s.triangles_center[:,2]>0.3)].sum(),1),"mm²")
print("尺寸", s.extents.round(1), "体积", round(s.volume/1000,2),"cm³ ≈", round(s.volume/1000*1.2,1),"g TPU")
