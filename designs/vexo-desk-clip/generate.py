"""Build the VEXO desk clip STEP and STL from the same geometry as the Fusion script.

    pip install cadquery
    python generate.py

Writes next to this file:
  vexo_desk_clip.step   solid model, opens in Fusion as one body
  vexo_desk_clip.stl    print-ready, lying on its left side (strongest for the clamp and hook)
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


def xy(z=0.0):
    return cq.Plane(origin=(0, 0, z), xDir=(1, 0, 0), normal=(0, 0, 1))


def yz(x=0.0):
    return cq.Plane(origin=(x, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0))


bt, jaw_bottom = P["base_t"], -(P["desk_max"] + P["jaw_t"])
body = solid(xy(), [F.base_shape()], bt)
body = body.union(solid(yz(), [F.stand_profile()], P["stand_w"]))
body = body.union(solid(yz((P["stand_w"] - P["brace_w"]) / 2), [F.brace_profile()], P["brace_w"]))
body = body.cut(solid(xy(bt), [F.notch_shape()], P["lip_h"] + 1))
body = body.union(solid(xy(), [F.cup_shape()], P["cup_h"]))
body = body.cut(solid(xy(bt), F.pocket_shapes(), P["cup_h"]))
body = body.union(solid(yz(P["clamp_x0"]), [F.clamp_profile()], P["clamp_w"]))
body = body.union(solid(yz(P["clamp_x0"] + (P["clamp_w"] - P["hook_w"]) / 2), [F.hook_profile()], P["hook_w"]))
body = body.cut(solid(xy(jaw_bottom), [F.screw_shape()], P["jaw_t"]))
body = body.cut(solid(xy(jaw_bottom), [F.nut_shape()], P["nut_depth"]))

logo = None
for _, cx, cz, h in F.logo_places():
    plane = cq.Plane(origin=(cx, P["front_y"], cz), xDir=(1, 0, 0), normal=(0, -1, 0))
    s = solid(plane, F.logo_shapes(h), P["logo_depth"])
    logo = s if logo is None else logo.union(s)

whole = body.union(logo)


def for_print(w):
    """Lie it on its left side: model X becomes print Z, flat on the bed."""
    w = w.rotate((0, 0, 0), (0, 1, 0), -90)
    bb = whole.rotate((0, 0, 0), (0, 1, 0), -90).val().BoundingBox()
    return w.translate((-bb.xmin, -bb.ymin, -bb.zmin))


cq.exporters.export(whole, os.path.join(HERE, "vexo_desk_clip.step"))
stl = dict(tolerance=0.03, angularTolerance=0.1)
cq.exporters.export(for_print(whole), os.path.join(HERE, "vexo_desk_clip.stl"), **stl)
cq.exporters.export(for_print(body), os.path.join(HERE, "vexo_body.stl"), **stl)
cq.exporters.export(for_print(logo), os.path.join(HERE, "vexo_logo.stl"), **stl)
# upright copies for the preview only
if os.environ.get("PREVIEW_DIR"):
    cq.exporters.export(body, os.path.join(os.environ["PREVIEW_DIR"], "body.stl"), **stl)
    cq.exporters.export(logo, os.path.join(os.environ["PREVIEW_DIR"], "logo.stl"), **stl)

bb = whole.val().BoundingBox()
print(f"size {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, volume {whole.val().Volume() / 1000:.1f} cm3, "
      f"valid {whole.val().isValid()}, solids {len(whole.solids().vals())}")
