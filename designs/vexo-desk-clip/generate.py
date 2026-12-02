"""Build the VEXO desk clip STEP and STL files from the same steps as the Fusion script.

    pip install cadquery
    python generate.py

Writes next to this file:
  vexo_desk_clip.step       everything, assembled (Fusion: File > Open)
  print/clip.stl            the clip, lying on its left side (strongest for clamp and hook)
  print/clip_body.stl + print/clip_logo.stl   the clip in two parts, for a two-colour logo
  print/screw.stl           clamp screw, standing on its knob
  print/nut.stl             nut, flat
  print/pad.stl             pressure pad, flat face down
The printed threads get thread_clear extra room on each side so they turn freely.
"""
import importlib.util
import math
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


def thread_ridge(r_root, r_crest, w_root, w_crest, z0, length):
    """A helical ridge: trapezoid (root at r_root, crest at r_crest) swept along a helix."""
    pitch = P["pitch"]
    helix = cq.Wire.makeHelix(pitch, length, r_root)
    prof = (cq.Workplane("XZ")
            .polyline([(r_root, -w_root / 2), (r_crest, -w_crest / 2), (r_crest, w_crest / 2), (r_root, w_root / 2)])
            .close())
    ridge = prof.sweep(cq.Workplane().add(helix), isFrenet=True)
    return ridge.translate((0, 0, z0))


def make_thread(st):
    """Return (solid to join, solid to cut) for one thread step, at the origin axis."""
    pitch, c = P["pitch"], P["thread_clear"]
    R = P["thread_d"] / 2
    h = 0.6134 * pitch
    z0, L = st["z0"], st["length"]
    if st["internal"]:
        # nut: open the bore out to the major radius, then add ridges pointing inward
        bore_r = R - h + c
        trim = (cq.Workplane("XY").workplane(offset=z0).circle(R + c).extrude(L))
        # start the nut ridge half a pitch from the screw ridge so they mesh as assembled
        screw_start = F.screw_levels(P)["shaft_bottom"] + pitch / 2
        start = z0 - pitch
        start += ((screw_start + pitch / 2) - start) % pitch - pitch
        ridge = thread_ridge(R + c + 0.3, bore_r, 0.875 * pitch - 2 * c + 0.3, 0.125 * pitch + 0.3, start, L + 3 * pitch)
        keep = (cq.Workplane("XY").workplane(offset=z0).circle(R + c + 1).circle(bore_r - 0.01).extrude(L))
        return ridge.intersect(keep), trim
    # screw: core already at R; turn it down to the root, then add the ridge
    core_r = R - h - c
    trim = (cq.Workplane("XY").workplane(offset=z0).circle(R + 1).circle(core_r).extrude(L))
    ridge = thread_ridge(core_r - 0.3, R - c, 0.875 * pitch - 2 * c + 0.3, 0.125 * pitch + 0.3, z0 + pitch / 2, L - pitch)
    # keep the ridge inside the shaft length
    clip_box = cq.Workplane("XY").workplane(offset=z0 + 0.5).circle(R + 1).extrude(L - 1.0)
    return ridge.intersect(clip_box), trim


bodies = {}
logo = None
for st in F.STEPS(P):
    key = st["body"]
    if st["op"] == "logo":
        cx, cz, h = F.logo_place(P)
        logo = solid(cq.Plane(origin=(cx, P["front_y"], cz), xDir=(1, 0, 0), normal=(0, -1, 0)),
                     F.logo_shapes(h), P["logo_depth"])
        continue
    if st["op"] == "thread":
        cx, cy = st["center"]
        add, cut = make_thread(st)
        bodies[key] = bodies[key].cut(cut.translate((cx, cy, 0)))
        if add is not None:
            bodies[key] = bodies[key].union(add.translate((cx, cy, 0)))
        continue
    start = st.get("start")
    s = solid(plane(st["plane"], start[1] if start else 0.0), st["shapes"], st["dist"][1])
    if st["op"] == "new":
        bodies[key] = s
    elif st["op"] == "join":
        bodies[key] = bodies[key].union(s)
    else:
        bodies[key] = bodies[key].cut(s)

clip_body = bodies["clip"]
clip = clip_body.union(logo)

assembly = cq.Assembly()
assembly.add(clip, name="VEXO Desk Clip", color=cq.Color(0.2, 0.21, 0.23))
assembly.add(bodies["nut"], name="Clamp Nut", color=cq.Color(0.6, 0.6, 0.62))
assembly.add(bodies["screw"], name="Clamp Screw", color=cq.Color(0.1, 0.1, 0.1))
assembly.add(bodies["pad"], name="Pressure Pad", color=cq.Color(0.1, 0.1, 0.1))
assembly.save(os.path.join(HERE, "vexo_desk_clip.step"))

out = os.path.join(HERE, "print")
os.makedirs(out, exist_ok=True)
stl = dict(tolerance=0.02, angularTolerance=0.08)


def on_bed(w, ref=None):
    bb = (ref or w).val().BoundingBox()
    return w.translate((-bb.xmin, -bb.ymin, -bb.zmin))


def on_side(w):
    """Clip lies on its left side: model X becomes print Z."""
    ref = clip.rotate((0, 0, 0), (0, 1, 0), -90)
    return on_bed(w.rotate((0, 0, 0), (0, 1, 0), -90), ref)


cq.exporters.export(on_side(clip), os.path.join(out, "clip.stl"), **stl)
cq.exporters.export(on_side(clip_body), os.path.join(out, "clip_body.stl"), **stl)
cq.exporters.export(on_side(logo), os.path.join(out, "clip_logo.stl"), **stl)
cq.exporters.export(on_bed(bodies["screw"]), os.path.join(out, "screw.stl"), **stl)
cq.exporters.export(on_bed(bodies["nut"]), os.path.join(out, "nut.stl"), **stl)
cq.exporters.export(on_bed(bodies["pad"].rotate((0, 0, 0), (1, 0, 0), 180)), os.path.join(out, "pad.stl"), **stl)

if os.environ.get("PREVIEW_DIR"):   # upright copies for the preview render
    d = os.environ["PREVIEW_DIR"]
    cq.exporters.export(clip_body, os.path.join(d, "body.stl"), **stl)
    cq.exporters.export(logo, os.path.join(d, "logo.stl"), **stl)
    cq.exporters.export(bodies["screw"].union(bodies["pad"]), os.path.join(d, "screw.stl"), **stl)
    cq.exporters.export(bodies["nut"], os.path.join(d, "nut.stl"), **stl)

for name, w in [("clip", clip), ("nut", bodies["nut"]), ("screw", bodies["screw"]), ("pad", bodies["pad"])]:
    v = w.val()
    bb = v.BoundingBox()
    print(f"{name:6s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f} mm  {v.Volume() / 1000:6.1f} cm3  "
          f"valid {v.isValid()}  solids {len(w.solids().vals())}")
