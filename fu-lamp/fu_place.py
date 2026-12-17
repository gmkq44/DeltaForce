import numpy as np, pickle
from scipy import ndimage
from fu_an import glyph, raster
from shapely.geometry import box
from shapely import affinity
def place(g, L, W, angs, res=0.5):
    best = None
    for ang in angs:
        r = affinity.rotate(g, -ang, origin=(0, 0)); a = raster(r, res, pad=5)
        er = ndimage.binary_erosion(a, np.ones((int(W / res), int(L / res)), bool))
        if not er.any(): continue
        dt = ndimage.distance_transform_edt(er); iy, ix = np.unravel_index(dt.argmax(), dt.shape)
        rx0, ry0, _, _ = r.bounds
        cx = rx0 - 5 + (ix + 0.5) * res; cy = ry0 - 5 + (a.shape[0] - iy - 0.5) * res
        if best is None or dt.max() > best[0]:
            best = (dt.max(), affinity.rotate(box(cx - L/2, cy - W/2, cx + L/2, cy + W/2), ang, origin=(0, 0)), ang)
    return best
out = {}
for f, bold, a0 in [("MaShanZheng", 3, 80), ("ZhiMangXing", 3, 80), ("ZCOOLKuaiLe", 2, 60)]:
    g = glyph(f"fonts/{f}-Regular.ttf", bold=bold)
    b = place(g, 72, 23, range(a0 - 12, a0 + 13, 3))
    c = place(g.difference(b[1].buffer(3)), 34, 22, range(0, 180, 15))
    print(f, b[0], b[2], None if c is None else (c[0], c[2]), flush=True)
    out[f] = (g, b[1], None if c is None else c[1])
pickle.dump(out, open("fu_place.pkl", "wb"))
