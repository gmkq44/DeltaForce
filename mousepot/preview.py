import numpy as np, trimesh, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_mousepot import FLOOR, IN_BOT, SOIL, TC, STRAW, DT, H
OUT = os.environ["OUT"]; HERE = os.path.dirname(os.path.abspath(__file__))
ld = lambda n: trimesh.load(os.path.join(HERE, n + ".stl"))
op, ip, fd, cp = ld("mouse_outer_pot_PETG"), ld("mouse_inner_pot_PETG"), ld("float_disk_white_PLA"), ld("mushroom_cap_red_PLA")
L = [{"c": 16777215, "i": 14000, "p": [-90, -140, 170]}, {"c": 16777215, "i": 8000, "p": [140, -40, 60]}]
def assembled(lift):
    i2 = ip.copy(); i2.apply_translation([0, 0, IN_BOT])
    f2 = fd.copy(); f2.apply_translation([TC[0], TC[1], FLOOR + lift])
    zs0 = FLOOR + lift + 0.8; zs1 = SOIL + 1.0 + 2.4 + lift
    st = trimesh.creation.annulus(r_min=STRAW / 2 - 0.3, r_max=STRAW / 2, height=zs1 - zs0, sections=48); st.apply_translation([TC[0], TC[1], (zs0 + zs1) / 2])
    c2 = cp.copy(); c2.apply_translation([TC[0], TC[1], SOIL + 1.0 + lift])
    return [(op, 0xC4C4CA, 0.6), (i2, 0x8FD0EA, 0.5), (f2, 0xF3EEE4, 0.5), (st, 0xFFFFFF, 0.3), (c2, 0xD8352E, 0.45)]
def save(tag, parts, cam, at, cut=False):
    lst = []
    for i, (m, c, r) in enumerate(parts):
        if cut: m = trimesh.intersections.slice_mesh_plane(m, [1, 0, 0], [0.01, 0, 0], cap=True)
        fn = f"mpp_{tag}_{i}.stl"; m.export(os.path.join(OUT, fn)); lst.append({"f": fn, "c": c, "rough": r})
    json.dump({"parts": lst, "cam": cam, "at": at, "fov": 36, "lights": L}, open(os.path.join(OUT, f"lb_spec_mpp_{tag}.json"), "w"))
save("asm", assembled(5.4), [55, -135, 75], [0, 0, 18])
save("cut", assembled(5.4), [-115, 4, 24], [0, 0, 18], True)
# 打印摆放
i3 = ip.copy(); i3.apply_translation([0, 0, 0])
f3 = fd.copy(); f3.apply_translation([45, 10, 0]); c3 = cp.copy(); c3.apply_translation([45, -12, 0])
o3 = op.copy(); o3.apply_translation([-60, 0, 0])
save("plate", [(o3, 0xC4C4CA, 0.6), (i3, 0x8FD0EA, 0.5), (f3, 0xF3EEE4, 0.5), (c3, 0xD8352E, 0.45)], [0, -170, 120], [-5, 0, 10])
