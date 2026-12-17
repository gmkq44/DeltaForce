from fu_an import glyph
from fu_place import place
import pickle
def puffy(size=184, bold=4.0):
    g = glyph("fonts/MaShanZheng-Regular.ttf", size=size)
    g = g.buffer(bold, quad_segs=8)
    g = g.buffer(3, quad_segs=8).buffer(-6, quad_segs=8).buffer(3, quad_segs=8)   # 圆润化
    return g
if __name__ == "__main__":
    g = puffy()
    print("bounds", [round(v) for v in g.bounds], "comps", len(getattr(g, "geoms", [g])))
    b = place(g, 72, 23, range(60, 100, 3)); print("bat", b and (b[0], b[2]))
    b2 = place(g, 72, 23, range(-15, 16, 3)); print("bat2", b2 and (b2[0], b2[2]))
