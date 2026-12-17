import numpy as np, sys
from shapely.geometry import Polygon
from shapely import affinity
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from PIL import Image, ImageDraw
from scipy import ndimage
def glyph(font, size=200.0, bold=0.0):
    tp = TextPath((0, 0), "福", size=100, prop=FontProperties(fname=font))
    sh = None
    for r in tp.to_polygons():
        if len(r) < 3: continue
        p = Polygon(r).buffer(0); sh = p if sh is None else sh.symmetric_difference(p)
    x0, y0, x1, y1 = sh.bounds; s = size / max(x1 - x0, y1 - y0)
    sh = affinity.scale(affinity.translate(sh, -(x0 + x1) / 2, -(y0 + y1) / 2), s, s, origin=(0, 0))
    return sh.buffer(bold, quad_segs=4) if bold else sh
def raster(g, res=0.25, pad=10):
    x0, y0, x1, y1 = g.bounds; W, H = int((x1 - x0 + 2 * pad) / res), int((y1 - y0 + 2 * pad) / res)
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    T = lambda c: [((x - x0 + pad) / res, H - (y - y0 + pad) / res) for x, y in c]
    for p in getattr(g, "geoms", [g]):
        d.polygon(T(p.exterior.coords), fill=1)
        for h in p.interiors: d.polygon(T(h.coords), fill=0)
    return np.array(im, bool)
def analyse(g, need_w=24.0, res=0.25):
    a = raster(g, res); dt = ndimage.distance_transform_edt(a) * res
    big = dt >= need_w / 2
    lab, n = ndimage.label(big); best = 0
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i); P = np.c_[xs, ys] * res
        if len(P) < 3: continue
        P = P - P.mean(0); u = np.linalg.svd(P, full_matrices=False)[2][0]
        best = max(best, np.ptp(P @ u))
    comps = len(getattr(g, "geoms", [g]))
    return dict(maxw=round(2 * dt.max(), 1), comps=comps, run=round(best + need_w, 1))
if __name__ == "__main__":
    import glob
    for f in sorted(glob.glob("fonts/*.ttf")):
        for b in (0, 2):
            print(f.split("/")[-1][:22], "bold+%d" % b, analyse(glyph(f, bold=b)))
