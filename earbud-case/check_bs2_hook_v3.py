import pickle, numpy as np, trimesh, sys
W,H,Tk,RP=50,51,24,11.0
def rr(a,b,ha,hb,cz,rt,rb):
    r=np.where(b>cz,rt,rb); qa=np.abs(a)-(ha-r); qb=np.abs(b-cz)-(hb-r)
    return np.sqrt(np.maximum(qa,0)**2+np.maximum(qb,0)**2)+np.minimum(np.maximum(qa,qb),0)-r
def plan(x,y):
    qa=np.abs(x)-(W/2-RP); qb=np.abs(y)-(Tk/2-RP)
    return np.sqrt(np.maximum(qa,0)**2+np.maximum(qb,0)**2)+np.minimum(np.maximum(qa,qb),0)-RP
case=lambda P: np.maximum.reduce([rr(P[:,0],P[:,2],W/2,H/2,H/2,12,10),rr(P[:,1],P[:,2],Tk/2,H/2,H/2,12,8),plan(P[:,0],P[:,1])])
for nm in ("hook",):
    d=pickle.load(open(f"/tmp/claude-0/s/864081222298/bs2{nm}.pkl","rb")); s=d["sleeve"]
    off = 1.6 if nm=="hook" else -6.0
    P,_=trimesh.sample.sample_surface_even(s,60000); P=P-[0,0,off]; dd=case(P)
    print(f"[{nm}] 最深伸进盒子 {-dd.min():.2f} mm（设计 0.25）; 尺寸 {s.extents.round(1)}; 块数 {len(s.split(only_watertight=False))}; 重 {s.volume/1000*1.21:.1f} g")
    n=s.face_normals; c=s.triangles_center
    print(f"   悬空 {s.area_faces[(n[:,2]<-0.72)&(c[:,2]>0.3)].sum():.1f} mm²")
    if nm=="hook":
        plug=trimesh.creation.box([12.5,15,7]); plug.apply_translation([0,Tk/2+7.5-1,15+off])
        print("   USB 插头∩套 %.3f mm³; 套顶离盒底 %.1f "%(trimesh.boolean.intersection([s,plug],engine="manifold").volume, s.bounds[1][2]-off))

    # USB 孔上缘到缺口底的那条横梁
    sec=s.section([0,1,0],[0,Tk/2+0.5,0])
    print("   背面中线截面 z 范围:", sorted(set(np.round(sec.vertices[np.abs(sec.vertices[:,0])<0.5][:,2]-off,1))))
