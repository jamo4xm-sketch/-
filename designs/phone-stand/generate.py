"""Build the phone stand STEP and STL from the same geometry as the Fusion script.

    pip install cadquery matplotlib
    python generate.py

Writes phone_stand.step, phone_stand.stl and preview.png next to this file.
"""
import importlib.util
import os

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("fusion", os.path.join(HERE, "PhoneStand_Fusion.py"))
fusion = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fusion)          # only the geometry runs; Fusion's API loads inside run()

P = fusion.PARAMS
outer, hole = fusion.profile(P)
w, s = P["width"], P["slot_width"]

solid = cq.Workplane("XY").polyline(outer).close().extrude(w)
if hole:
    solid = solid.cut(cq.Workplane("XY").polyline(hole).close().extrude(w))
x0, y0, x1, y1 = fusion.slot_box(P)
slot = cq.Workplane("XY").box(x1 - x0, y1 - y0, s, centered=False).translate((x0, y0, (w - s) / 2))
solid = solid.cut(slot)

# Stand it up for printing: profile height (y) becomes Z.
solid = solid.rotate((0, 0, 0), (1, 0, 0), 90)

cq.exporters.export(solid, os.path.join(HERE, "phone_stand.step"))
cq.exporters.export(solid, os.path.join(HERE, "phone_stand.stl"), tolerance=0.05, angularTolerance=0.1)

bb = solid.val().BoundingBox()
print(f"size {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, volume {solid.val().Volume() / 1000:.1f} cm3")
