import numpy as np, trimesh
from scipy import ndimage
from scipy.spatial import Voronoi
from shapely.geometry import Polygon
from fu_an import raster
from puffy_fit import puffy
RES = 0.5
g = puffy(size=172); base = g.buffer(9, quad_segs=8)
base = Polygon(base.exterior)                       # 小洞（口、田里面）都由底座填满
x0, y0, x1, y1 = base.bounds; PAD = 4
def R(geom):                                        # 统一坐标的栅格
    from PIL import Image, ImageDraw
    W, H = int((x1 - x0 + 2 * PAD) / RES), int((y1 - y0 + 2 * PAD) / RES)
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    T = lambda c: [((x - x0 + PAD) / RES, H - (y - y0 + PAD) / RES) for x, y in c]
    for p in getattr(geom, "geoms", [geom]):
        d.polygon(T(p.exterior.coords), fill=1)
        for h in p.interiors: d.polygon(T(h.coords), fill=0)
    return np.array(im, bool)
L = R(g); B = R(base)
dL = ndimage.distance_transform_edt(L) * RES
dB = ndimage.distance_transform_edt(B) * RES
dOut = ndimage.distance_transform_edt(~L) * RES      # 离字边多远
BASE_T, LET_H, RR = 4.0, 26.0, 9.0
H, W = B.shape
yy, xx = np.mgrid[0:H, 0:W]; X = x0 - PAD + (xx + 0.5) * RES; Y = y1 + PAD - (yy + 0.5) * RES
# 字：枕头形（边缘圆角 RR，中间再鼓一点）
t = np.clip(dL / RR, 0, 1)
zL0 = BASE_T + (LET_H - RR) + RR * np.sqrt(1 - (1 - t) ** 2) + 2.5 * np.clip(dL / 14, 0, 1)
import shapely
dTrue = np.zeros(L.shape); dTrue[L] = shapely.distance(shapely.points(X[L], Y[L]), g.boundary)
ZW = BASE_T + LET_H - 7.0                               # 竖直侧壁高度
tt = np.clip(dTrue / RR, 0, 1)
zL = ZW + 7.0 * np.sqrt(1 - (1 - tt) ** 2) + 2.5 * np.clip(dTrue / 14, 0, 1)
# 底座：镂空花纹 + 外边框 + 贴字的金边
rng = np.random.default_rng(3)
pts = rng.uniform([x0, y0], [x1, y1], (520, 2))
H, W = B.shape
yy, xx = np.mgrid[0:H, 0:W]; X = x0 - PAD + (xx + 0.5) * RES; Y = y1 + PAD - (yy + 0.5) * RES
from scipy.spatial import cKDTree
dd, _ = cKDTree(pts).query(np.c_[X.ravel(), Y.ravel()], k=2)
edge = (dd[:, 1] - dd[:, 0]).reshape(H, W)            # 越小越靠近 Voronoi 边
lace = np.where(edge < 1.6, 1.0, 0.0)
zB = np.full(B.shape, 1.2) + 1.8 * lace                # 花纹筋 3 mm，中间凹 1.2 mm
zB = np.where(dB < 2.2, BASE_T + 0.6, zB)              # 外框
zB = np.where((dOut < 3.0) & ~L, BASE_T + 1.5, zB)     # 贴着字的一圈金边
zB = ndimage.gaussian_filter(zB, 0.8)
def hmesh(mask, Z):
    idx = -np.ones(mask.shape, int); n = mask.sum(); idx[mask] = np.arange(n)
    V = np.c_[X[mask], Y[mask], Z[mask]]
    a = idx[:-1, :-1]; b = idx[:-1, 1:]; c = idx[1:, :-1]; d = idx[1:, 1:]
    ok = (a >= 0) & (b >= 0) & (c >= 0) & (d >= 0)
    F = np.r_[np.c_[a[ok], c[ok], b[ok]], np.c_[b[ok], c[ok], d[ok]]]
    m = trimesh.Trimesh(V, F, process=False); return m
mL = hmesh(L, zL); mB = hmesh(B & ~ndimage.binary_erosion(L, iterations=2), zB)
wall = trimesh.creation.extrude_polygon(g, ZW - 0.5)
wall.apply_translation([0, 0, 0.5])
sc = trimesh.Scene(); sc.add_geometry(mL, node_name="letter"); sc.add_geometry(wall, node_name="letterwall"); sc.add_geometry(mB, node_name="base")
sc.export("puffy.glb"); print(base.bounds, len(mL.faces), len(mB.faces))
