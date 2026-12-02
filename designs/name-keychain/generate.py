"""Write name_keychain.step and .stl from the same sizes as Keychain_Fusion.py.

Run: /home/user/tools/cad/bin/python generate.py
Optional: generate.py "NAME" to make one with another name.
"""
import importlib.util
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("kf", os.path.join(HERE, "Keychain_Fusion.py"))
kf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kf)

FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"   # close to Arial Black
p = dict(kf.PARAMS)
if len(sys.argv) > 1:
    p["text"] = sys.argv[1]

base = (cq.Workplane("XY").box(p["length"], p["height"], p["base_t"], centered=False)
        .edges("|Z").fillet(p["corner_r"]))
cx, cy = kf.hole_center(p)
base = base.cut(cq.Workplane("XY").center(cx, cy).circle(p["hole_d"] / 2).extrude(p["base_t"]))

x0, y0, x1, y1 = kf.text_box(p)
size = p["letter_size"] / 0.73          # cap height -> font size (Inter caps are ~0.73 em)
letters = (cq.Workplane("XY").workplane(offset=p["base_t"]).center((x0 + x1) / 2, (y0 + y1) / 2)
           .text(p["text"], size, p["letter_t"], fontPath=FONT, halign="center", valign="center"))
bb = letters.val().BoundingBox()
if bb.xlen > x1 - x0:                    # shrink to fit the box
    size *= (x1 - x0) / bb.xlen
    letters = (cq.Workplane("XY").workplane(offset=p["base_t"]).center((x0 + x1) / 2, (y0 + y1) / 2)
               .text(p["text"], size, p["letter_t"], fontPath=FONT, halign="center", valign="center"))

name = "name_keychain"
cq.exporters.export(base, os.path.join(HERE, name + "_base.stl"))
cq.exporters.export(letters, os.path.join(HERE, name + "_letters.stl"))
whole = base.union(letters)
cq.exporters.export(whole, os.path.join(HERE, name + ".step"))
cq.exporters.export(whole, os.path.join(HERE, name + ".stl"))
b = whole.val().BoundingBox()
print(f"{b.xlen:.1f} x {b.ylen:.1f} x {b.zlen:.1f} mm, {whole.val().Volume() / 1000:.2f} cm3, letters {letters.val().BoundingBox().xlen:.1f} mm wide")
