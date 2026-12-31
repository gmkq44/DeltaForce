"""全面核对：每个版本的套子，所有开口/高度都换算成「从耳机盒底量」，并算盒子实际会坐多高。"""
import sys, numpy as np, trimesh
W,H,Tk,RP=50,51,24,11.0
def rr(a,b,ha,hb,cz,rt,rb):
    r=np.where(b>cz,rt,rb); qa=np.abs(a)-(ha-r); qb=np.abs(b-cz)-(hb-r)
    return np.sqrt(np.maximum(qa,0)**2+np.maximum(qb,0)**2)+np.minimum(np.maximum(qa,qb),0)-r
def plan(x,y):
    qa=np.abs(x)-(W/2-RP); qb=np.abs(y)-(Tk/2-RP)
    return np.sqrt(np.maximum(qa,0)**2+np.maximum(qb,0)**2)+np.minimum(np.maximum(qa,qb),0)-RP
case=lambda P: np.maximum.reduce([rr(P[:,0],P[:,2],W/2,H/2,H/2,12,10),rr(P[:,1],P[:,2],Tk/2,H/2,H/2,12,8),plan(P[:,0],P[:,1])])
for f,floor in [a.split(":") for a in sys.argv[1:]]:
    s=trimesh.load(f); off=float(floor)
    # 1. 盒子实际坐多高：朝上的内表面（底、底圆角）是硬的托住盒子，侧壁 TPU 会撑开
    P,fi=trimesh.sample.sample_surface_even(s,80000); N=s.face_normals[fi]
    up=(N[:,2]>0.7)&(P[:,2]<off+8)   # 朝上为主的面（底、底圆角下半）撑不开，会托住盒子
    lift=0.0
    lift=None
    for dz in np.arange(0,3,0.01):
        if np.percentile(case(P[up]-[0,0,off+dz]),0.5)>=-0.05: lift=dz; break   # 用 0.5% 分位，避开网格小误差
    base=off+(lift or 0)                                   # 盒底实际所在的高度（文件坐标）
    side=(np.abs(N[:,2])<0.3)
    dd=case(P[side]-[0,0,base]); grip=-dd[(dd<0.2)]
    def run(a,b,n=400):
        pts=np.linspace(a,b,n); return pts[:,:], s.contains(pts)
    def edges(a,b):
        pts,ins=run(a,b); e=np.flatnonzero(np.diff(ins.astype(int))); return pts[e]
    print(f"\n=== {f} ===")
    print(f"盒子会被托高 {lift if lift is not None else 9:.2f} mm（底板 {off}）  侧面每边夹紧 {np.median(grip):.2f}（{grip.min():.2f}..{grip.max():.2f}）")
    print(f"套顶 离盒底 {s.bounds[1][2]-base:.1f} mm")
    yb=Tk/2+0.3                                     # 背面墙里
    zz=edges([0,yb,base-0.5],[0,yb,base+30])[:,2]-base
    print("背面中线 材料分界（离盒底）:", zz.round(1), "→ USB 孔", zz[1:3].round(1), "；转轴缺口底", zz[3].round(1) if len(zz)>3 else "-")
    xx=edges([-25,yb,base+15],[25,yb,base+15])[:,0]; print("USB 孔左右:", xx.round(1), f"宽 {xx[-1]-xx[0]:.1f}" if len(xx)>=2 else "")
    xn=edges([-25,yb,base+23.5],[25,yb,base+23.5])[:,0]; print("转轴缺口左右:", xn.round(1))
    # 挂孔
    hz=np.linspace(base,base+24,500); col=s.contains(np.c_[np.full(500,28.55),np.zeros(500),hz]); e=np.flatnonzero(np.diff(col.astype(int)))
    print("挂孔 上下边（离盒底）:", (hz[e]-base).round(2))
    print("耳朵凸出盒子 %.1f mm，总宽 %.1f"%(s.bounds[1][0]-W/2, s.extents[0]))
    # USB 插头（圆角 12.5×7，按用户量的口：口底离盒底 13、口高 4 → 中心 15）
    from shapely.geometry import box
    pl=box(-6.25,-3.5,6.25,3.5).buffer(-2.5).buffer(2.5); plug=trimesh.creation.extrude_polygon(pl,15)
    plug.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2,[1,0,0])); plug.apply_translation([0,Tk/2-1,15+base])
    print("USB 插头∩套 %.3f mm³；孔边离插头外壳 上 %.1f 下 %.1f"%(trimesh.boolean.intersection([s,plug],engine="manifold").volume, zz[2]-18.5, 11.5-zz[1]))
