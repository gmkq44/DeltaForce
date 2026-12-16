"""水壶 TPU 底套：瓶底直径 78mm，包 30mm 高。开口朝上直立打印，不需要支撑。"""
import numpy as np, trimesh, sys, os

def boot(inner_d, H=30.0, wall=2.0, base=2.0, fillet=5.0, n=160):
    Ri, Ro = inner_d / 2, inner_d / 2 + wall
    pts = [(0, 0), (Ro - 1.2, 0), (Ro, 1.2), (Ro, H - wall / 2)]
    # 顶部圆唇
    for a in np.linspace(0, np.pi, 9)[1:-1]:
        pts.append((Ri + wall / 2 + wall / 2 * np.cos(a), H - wall / 2 + wall / 2 * np.sin(a)))
    pts.append((Ri, H - wall / 2))
    # 内底圆角，贴合瓶底的圆边
    for a in np.linspace(0, np.pi / 2, 10):
        pts.append((Ri - fillet + fillet * np.cos(a), base + fillet - fillet * np.sin(a)))
    pts.append((0, base))
    return trimesh.creation.revolve(np.array(pts), sections=n)

out = os.path.dirname(os.path.abspath(__file__))
for name, d in (("bottle_boot_77mm_snug.stl", 77.0), ("bottle_boot_78mm_exact.stl", 78.0)):
    m = boot(d)
    print(name, m.is_watertight, m.is_winding_consistent, m.extents.round(1), len(m.faces), round(m.volume / 1000, 1), "cm3")
    m.export(os.path.join(out, name))
