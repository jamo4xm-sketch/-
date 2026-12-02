"""Build the VEXO desk clip STEP and STL from the same steps as the Fusion script.

    pip install cadquery
    python generate.py

Writes next to this file:
  vexo_desk_clip.step   solid model (Fusion: File > Open)
  vexo_desk_clip.stl    print-ready, lying on its left side (strongest for clamp and hook)
  vexo_body.stl + vexo_logo.stl   the same in two parts, for a two-colour logo
"""
import importlib.util
import os

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("fusion", os.path.join(HERE, "VexoClip_Fusion.py"))
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)          # only the geometry runs; Fusion's API loads inside run()
P = F.PARAMS


def wires(wp, path):
    wp = wp.moveTo(*path["start"])
    for sg in path["segs"]:
        wp = wp.lineTo(*sg[1]) if sg[0] == "L" else wp.threePointArc(sg[1], sg[2])
    return wp.close()


def solid(plane, shapes, dist):
    out = None
    for sh in shapes:
        wp = wires(cq.Workplane(plane), sh["outer"])
        for hp in sh["holes"]:
            wp = wires(wp, hp)
        s = wp.extrude(dist)
        out = s if out is None else out.union(s)
    return out


def plane(kind, offset):
    if kind == "XY":
        return cq.Plane(origin=(0, 0, offset), xDir=(1, 0, 0), normal=(0, 0, 1))
    return cq.Plane(origin=(offset, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0))


body = None
for st in F.STEPS(P):
    start = st.get("start")
    s = solid(plane(st["plane"], start[1] if start else 0.0), st["shapes"], st["dist"][1])
    if st["op"] == "new":
        body = s
    elif st["op"] == "join":
        body = body.union(s)
    else:
        body = body.cut(s)

cx, cz, h = F.logo_place(P)
logo = solid(cq.Plane(origin=(cx, P["front_y"], cz), xDir=(1, 0, 0), normal=(0, -1, 0)),
             F.logo_shapes(h), P["logo_depth"])
whole = body.union(logo)


def for_print(w):
    """Lie it on its left side: model X becomes print Z, flat on the bed."""
    bb = whole.rotate((0, 0, 0), (0, 1, 0), -90).val().BoundingBox()
    return w.rotate((0, 0, 0), (0, 1, 0), -90).translate((-bb.xmin, -bb.ymin, -bb.zmin))


cq.exporters.export(whole, os.path.join(HERE, "vexo_desk_clip.step"))
stl = dict(tolerance=0.03, angularTolerance=0.1)
cq.exporters.export(for_print(whole), os.path.join(HERE, "vexo_desk_clip.stl"), **stl)
cq.exporters.export(for_print(body), os.path.join(HERE, "vexo_body.stl"), **stl)
cq.exporters.export(for_print(logo), os.path.join(HERE, "vexo_logo.stl"), **stl)
if os.environ.get("PREVIEW_DIR"):   # upright copies for the preview render
    cq.exporters.export(body, os.path.join(os.environ["PREVIEW_DIR"], "body.stl"), **stl)
    cq.exporters.export(logo, os.path.join(os.environ["PREVIEW_DIR"], "logo.stl"), **stl)

bb = whole.val().BoundingBox()
print(f"size {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, volume {whole.val().Volume() / 1000:.1f} cm3, "
      f"valid {whole.val().isValid()}, solids {len(whole.solids().vals())}")
