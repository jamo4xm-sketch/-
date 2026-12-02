"""VEXO desk clip v3: the premium version, soft and rounded like the product images.

    pip install cadquery
    python build.py

Writes:
  VEXO_Desk_Clip.step   ONE file with every part, coloured; open it in Fusion
                        (File > Open > Open from my computer)
  print/*.stl           print-ready parts (clip, logo inlay, screw, nut, pad)

Parts (all printed, no bought hardware):
  clip    tray, curved phone / iPad rest, front lip, pen cup, clamp block, strong J-hook
  logo    VEXO inlay, flush with the front of the pen cup (second colour)
  screw   M20 x 2.5 printed screw with a knurled knob, from under the desk
  nut     printed M20 nut, drops into a hex pocket on top of the clamp jaw
  pad     pressure pad on the screw tip

Axes: X left to right, Y toward the back of the desk, Z up.
Desk top is Z = 0, the desk's front edge is Y = 0. All sizes in mm.
"""
import importlib.util
import math
import os

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "geo", os.path.join(HERE, "..", "vexo-desk-clip", "VexoClip_Fusion.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)          # 2D helpers and the VEXO logo outlines

P = {
    # body
    "x0": 0.0, "x1": 140.0, "front": -22.0, "back": 60.0, "plan_r": 20.0,
    "tray_h": 14.0, "tray_top_r": 4.0,
    # pen cup
    "cup_x0": 74.0, "cup_h": 46.0, "cup_r": 16.0, "cup_top_r": 2.6, "wall": 3.2,
    "floor": 4.0, "floor_r": 3.0, "divider_y": 20.0, "divider_h": 30.0,
    # phone / iPad stand
    "rest_x0": 6.0, "rest_x1": 75.5, "rest_edge_r": 3.0,
    "lip_x0": 8.0, "lip_x1": 72.0, "lip_back": -15.0, "lip_top": 21.0,
    "notch_x0": 34.0, "notch_w": 12.0,
    # logo inlay
    "logo_h": 7.0, "logo_z": 26.0, "logo_depth": 0.8,
    # clamp
    "clamp_x0": 40.0, "clamp_w": 56.0, "spine_front": -18.0, "desk_max": 50.0,
    "jaw_t": 18.0, "jaw_len": 50.0, "screw_y": 28.0, "clamp_edge_r": 3.0,
    # hook (round section swept along a J)
    "hook_t": 14.0, "hook_w": 28.0, "hook_inner_r": 12.0, "hook_top": -40.0,
    "hook_bend_z": -80.0, "hook_tip_z": -64.0, "hook_edge_r": 3.5,
    # printed screw set (same as v2)
    "thread_d": 20.0, "pitch": 2.5, "thread_clear": 0.25, "hole_d": 21.0,
    "nut_af": 30.0, "nut_h": 12.0, "pocket_clear": 0.3,
    "knob_d": 44.0, "knob_h": 14.0, "shaft_len": 55.0,
    "pin_d": 8.0, "pin_h": 5.0, "pad_d": 30.0, "pad_h": 6.0, "demo_desk": 30.0,
}


def rrect(x0, y0, x1, y1, r, z0, h):
    """Rounded rectangle in plan, from z0 up by h."""
    return (cq.Workplane("XY").workplane(offset=z0).center((x0 + x1) / 2, (y0 + y1) / 2)
            .rect(x1 - x0, y1 - y0).extrude(h).edges("|Z").fillet(r))


def yz(x):
    return cq.Workplane(cq.Plane(origin=(x, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0)))


def path_solid(plane, path, dist):
    wp = cq.Workplane(plane).moveTo(*path["start"])
    for sg in path["segs"]:
        wp = wp.lineTo(*sg[1]) if sg[0] == "L" else wp.threePointArc(sg[1], sg[2])
    return wp.close().extrude(dist)


# ------------------------------------------------------------------ tray and cup
def tray():
    t = rrect(P["x0"], P["front"], P["x1"], P["back"], P["plan_r"], 0, P["tray_h"])
    return t.faces(">Z").edges().fillet(P["tray_top_r"]).faces("<Z").edges().fillet(1.0)


def cup():
    c = rrect(P["cup_x0"], P["front"], P["x1"], P["back"], P["cup_r"], 0, P["cup_h"])
    c = c.faces(">Z").edges().fillet(P["cup_top_r"])
    w = P["wall"]
    pocket = rrect(P["cup_x0"] + w, P["front"] + w, P["x1"] - w, P["back"] - w, P["cup_r"] - w,
                   P["floor"], P["cup_h"] + 5)
    pocket = pocket.faces("<Z").edges().fillet(P["floor_r"])
    return c, pocket


def divider():
    d = rrect(P["cup_x0"] + 1, P["divider_y"], P["x1"] - 1, P["divider_y"] + 3, 1.4, 0, P["divider_h"])
    return d.faces(">Z").edges().fillet(1.2)


# ------------------------------------------------------------------ phone stand
def rest():
    """Curved back panel: a smooth spline profile (Y, Z), leaning back like the image,
    with a rounded top and a flared foot; extruded across the shelf, side edges rounded."""
    pts = [(1.0, 32.0), (7.0, 50.0), (12.0, 63.0), (16.0, 68.5), (20.0, 67.0),
           (22.0, 60.0), (17.0, 46.0), (12.5, 32.0), (14.0, 21.0)]
    prof = (yz(P["rest_x0"]).moveTo(-3.0, 8.0).lineTo(-3.0, 14.0)
            .spline(pts + [(26.0, 14.0)], tangents=[(0.2, 1.0), (1.0, -0.15)], includeCurrent=True)
            .lineTo(26.0, 8.0).close())
    r = prof.extrude(P["rest_x1"] - P["rest_x0"])
    for sel in ("<X", ">X"):
        try:
            r = r.faces(sel).edges().fillet(P["rest_edge_r"])
        except Exception:
            r = r.faces(sel).edges().fillet(P["rest_edge_r"] / 2)
    return r


def lip():
    """Front lip with a fully rounded top; its front is flush with the tray."""
    f, b, top = P["front"], P["lip_back"], P["lip_top"]
    rr = (b - f) / 2
    prof = (yz(P["lip_x0"]).moveTo(f, 8.0).lineTo(f, top - rr)
            .threePointArc((f + rr, top), (b, top - rr)).lineTo(b, 8.0).close())
    l = prof.extrude(P["lip_x1"] - P["lip_x0"])
    for sel in ("<X", ">X"):
        l = l.faces(sel).edges().fillet(2.5)
    return l


def notch():
    """U-shaped cable notch through the lip."""
    x0, w = P["notch_x0"], P["notch_w"]
    z0, z1 = P["tray_h"] + 0.5, P["lip_top"] + 5
    y0, y1 = P["front"] - 1, P["lip_back"] + 1
    n = cq.Workplane("XY").box(w, y1 - y0, z1 - z0).translate((x0 + w / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return n.edges("|Y and <Z").fillet(w / 2 - 0.05)


# ------------------------------------------------------------------ clamp and hook
def clamp():
    f, d, j = P["spine_front"], P["desk_max"], P["jaw_t"]
    pts = [(f, 4.0), (0.0, 4.0), (0.0, -d + 5), (5.0, -d), (P["jaw_len"], -d),
           (P["jaw_len"], -d - j), (f, -d - j)]
    c = path_solid(cq.Plane(origin=(P["clamp_x0"], 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0)),
                   G.rounded_poly(pts, [0, 0, 4, 4, 8, 8, 12]), P["clamp_w"])
    for sel in ("<X", ">X"):
        c = c.faces(sel).edges().fillet(P["clamp_edge_r"])
    return c


def hook():
    """Strong flat J-hook (like v2, thicker): a 14 mm thick, 28 mm wide band down the
    front of the clamp, round the bend and up to a round tip; all edges softened."""
    f, t, ri = P["spine_front"], P["hook_t"], P["hook_inner_r"]
    ro = ri + t
    yc, zc = f - ri, P["hook_bend_z"]
    zt, ztip = P["hook_top"], P["hook_tip_z"]
    back = f + t
    s2 = 0.7071
    path = {"start": (back, zt), "segs": [
        ("L", (back, zc)),
        ("A", (yc + ro * s2, zc - ro * s2), (yc - ro, zc)),            # outside of the bend
        ("L", (yc - ro, ztip)),
        ("A", (yc - ro + t / 2, ztip + t / 2), (yc - ri, ztip)),        # round tip
        ("L", (yc - ri, zc)),
        ("A", (yc - ri * s2, zc - ri * s2), (f, zc)),                   # inside of the bend
        ("L", (f, zt)),
        ("L", (back, zt))]}
    x0 = P["clamp_x0"] + (P["clamp_w"] - P["hook_w"]) / 2
    h = path_solid(cq.Plane(origin=(x0, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0)), path, P["hook_w"])
    for sel in ("<X", ">X"):
        try:
            h = h.faces(sel).edges().fillet(P["hook_edge_r"])
        except Exception:
            h = h.faces(sel).edges().fillet(P["hook_edge_r"] / 2)
    return h


def screw_c():
    return (P["clamp_x0"] + P["clamp_w"] / 2, P["screw_y"])


def levels():
    jaw_top = -P["desk_max"]
    shaft_top = -P["demo_desk"] - P["pad_h"]
    return dict(jaw_top=jaw_top, jaw_bottom=jaw_top - P["jaw_t"], nut_bottom=jaw_top - P["nut_h"],
                shaft_top=shaft_top, shaft_bottom=shaft_top - P["shaft_len"],
                knob_bottom=shaft_top - P["shaft_len"] - P["knob_h"])


# ------------------------------------------------------------------ logo inlay
def logo_solid(depth_into, depth_out=0.0):
    """VEXO letters on the front face of the cup, from depth_into inside to depth_out outside."""
    cx = (P["cup_x0"] + P["cup_r"] + P["x1"] - P["cup_r"]) / 2
    pl = cq.Plane(origin=(cx, P["front"] - depth_out, P["logo_z"]), xDir=(1, 0, 0), normal=(0, 1, 0))
    out = None
    for sh in G.logo_shapes(P["logo_h"]):
            # with normal +Y and xDir +X the plane's local y points down; flip v so the text is upright
        flip = lambda pth: {"start": (pth["start"][0], -pth["start"][1]),
                            "segs": [(sg[0],) + tuple((q[0], -q[1]) for q in sg[1:]) for sg in pth["segs"]]}
        wp = cq.Workplane(pl)
        for pth in [sh["outer"]] + sh["holes"]:
            fp = flip(pth)
            wp = wp.moveTo(*fp["start"])
            for sg in fp["segs"]:
                wp = wp.lineTo(*sg[1]) if sg[0] == "L" else wp.threePointArc(sg[1], sg[2])
            wp = wp.close()
        s = wp.extrude(depth_into + depth_out)
        out = s if out is None else out.union(s)
    return out


# ------------------------------------------------------------------ threads (as v2)
def thread_ridge(r_root, r_crest, w_root, w_crest, z0, length):
    helix = cq.Wire.makeHelix(P["pitch"], length, r_root)
    prof = (cq.Workplane("XZ").polyline([(r_root, -w_root / 2), (r_crest, -w_crest / 2),
                                         (r_crest, w_crest / 2), (r_root, w_root / 2)]).close())
    return prof.sweep(cq.Workplane().add(helix), isFrenet=True).translate((0, 0, z0))


def screw_set():
    pitch, c, R = P["pitch"], P["thread_clear"], P["thread_d"] / 2
    h = 0.6134 * pitch
    z = levels()
    cx, cy = screw_c()
    # nut
    nut = (cq.Workplane("XY").workplane(offset=z["nut_bottom"]).polygon(6, P["nut_af"] * 2 / 3 ** 0.5)
           .extrude(P["nut_h"]))
    nut = nut.edges("not |Z").chamfer(0.8)
    nut = nut.cut(cq.Workplane("XY").workplane(offset=z["nut_bottom"] - 1).circle(R + c).extrude(P["nut_h"] + 2))
    bore_r = R - h + c
    screw_start = z["shaft_bottom"] + pitch / 2
    start = z["nut_bottom"] - pitch
    start += ((screw_start + pitch / 2) - start) % pitch - pitch
    ridge = thread_ridge(R + c + 0.3, bore_r, 0.875 * pitch - 2 * c + 0.3, 0.125 * pitch + 0.3,
                         start, P["nut_h"] + 3 * pitch)
    keep = (cq.Workplane("XY").workplane(offset=z["nut_bottom"]).circle(R + c + 1).circle(bore_r - 0.01)
            .extrude(P["nut_h"]))
    nut = nut.union(ridge.intersect(keep))
    # screw: knob, threaded shaft, pin
    knob = (cq.Workplane("XY").workplane(offset=z["knob_bottom"]).circle(P["knob_d"] / 2).extrude(P["knob_h"]))
    for i in range(12):
        a = math.radians(30 * i)
        knob = knob.cut(cq.Workplane("XY").workplane(offset=z["knob_bottom"] - 1)
                        .center(P["knob_d"] / 2 * math.cos(a), P["knob_d"] / 2 * math.sin(a))
                        .circle(3.5).extrude(P["knob_h"] + 2))
    try:
        knob = knob.faces("<Z").edges().fillet(1.2)
    except Exception:
        pass
    core_r = R - h - c
    shaft = cq.Workplane("XY").workplane(offset=z["shaft_bottom"]).circle(core_r).extrude(P["shaft_len"])
    sridge = thread_ridge(core_r - 0.3, R - c, 0.875 * pitch - 2 * c + 0.3, 0.125 * pitch + 0.3,
                          z["shaft_bottom"] + pitch / 2, P["shaft_len"] - pitch)
    sridge = sridge.intersect(cq.Workplane("XY").workplane(offset=z["shaft_bottom"] + 0.5)
                              .circle(R + 1).extrude(P["shaft_len"] - 1.0))
    pin = cq.Workplane("XY").workplane(offset=z["shaft_top"]).circle(P["pin_d"] / 2).extrude(P["pin_h"])
    screw = knob.union(shaft).union(sridge).union(pin)
    # pad
    pad = (cq.Workplane("XY").workplane(offset=z["shaft_top"]).circle(P["pad_d"] / 2).extrude(P["pad_h"])
           .faces(">Z").edges().fillet(1.5)
           .cut(cq.Workplane("XY").workplane(offset=z["shaft_top"]).circle(P["pin_d"] / 2 + 0.2)
                .extrude(P["pin_h"] + 0.4)))
    mv = lambda w: w.translate((cx, cy, 0))
    return mv(nut), mv(screw), mv(pad)


# ------------------------------------------------------------------ build
def build():
    c, pocket = cup()
    body = tray().union(c).union(rest()).union(lip()).union(clamp()).union(hook())
    body = body.cut(pocket).union(divider()).cut(notch())
    # anti-slip pad recess on the ledge
    body = body.cut(rrect(P["lip_x0"] + 4, P["lip_back"] + 0.5, P["lip_x1"] - 4, -3.5, 3,
                          P["tray_h"] - 0.8, 2))
    # nut pocket on top of the jaw and the screw hole through the jaw floor
    z = levels()
    cx, cy = screw_c()
    af = P["nut_af"] + 2 * P["pocket_clear"]
    body = body.cut(cq.Workplane("XY").workplane(offset=z["nut_bottom"]).center(cx, cy)
                    .polygon(6, af * 2 / 3 ** 0.5).extrude(P["nut_h"] + 1))
    body = body.cut(cq.Workplane("XY").workplane(offset=z["jaw_bottom"] - 1).center(cx, cy)
                    .circle(P["hole_d"] / 2).extrude(P["jaw_t"] + 2))
    # flush logo inlay
    body = body.cut(logo_solid(P["logo_depth"]))
    logo = logo_solid(P["logo_depth"])
    nut, screw, pad = screw_set()
    return body, logo, nut, screw, pad


if __name__ == "__main__":
    body, logo, nut, screw, pad = build()
    asm = cq.Assembly(name="VEXO Desk Clip")
    asm.add(body, name="VEXO Clip", color=cq.Color(0.17, 0.18, 0.20))
    asm.add(logo, name="VEXO Logo", color=cq.Color(0.80, 0.81, 0.84))
    asm.add(nut, name="Clamp Nut", color=cq.Color(0.55, 0.56, 0.58))
    asm.add(screw, name="Clamp Screw", color=cq.Color(0.08, 0.08, 0.09))
    asm.add(pad, name="Pressure Pad", color=cq.Color(0.08, 0.08, 0.09))
    asm.export(os.path.join(HERE, "VEXO_Desk_Clip.step"))

    out = os.path.join(HERE, "print")
    os.makedirs(out, exist_ok=True)
    stl = dict(tolerance=0.02, angularTolerance=0.08)
    ref = body.rotate((0, 0, 0), (0, 1, 0), -90).val().BoundingBox()
    side = lambda w: w.rotate((0, 0, 0), (0, 1, 0), -90).translate((-ref.xmin, -ref.ymin, -ref.zmin))

    def flat(w):
        bb = w.val().BoundingBox()
        return w.translate((-bb.xmin, -bb.ymin, -bb.zmin))

    cq.exporters.export(side(body), os.path.join(out, "clip.stl"), **stl)
    cq.exporters.export(side(logo), os.path.join(out, "clip_logo_inlay.stl"), **stl)
    cq.exporters.export(flat(screw), os.path.join(out, "screw.stl"), **stl)
    cq.exporters.export(flat(nut), os.path.join(out, "nut.stl"), **stl)
    cq.exporters.export(flat(pad.rotate((0, 0, 0), (1, 0, 0), 180)), os.path.join(out, "pad.stl"), **stl)
    # tidy the meshes (the sphere pole on the hook tip can leave one degenerate edge)
    try:
        import trimesh
        for fn in os.listdir(out):
            m = trimesh.load(os.path.join(out, fn))
            m.merge_vertices()
            m.update_faces(m.nondegenerate_faces())
            trimesh.repair.fill_holes(m)
            trimesh.repair.fix_normals(m)
            m.export(os.path.join(out, fn))
            print(f"{fn:22s} watertight {m.is_watertight}")
    except ImportError:
        pass
    if os.environ.get("PREVIEW_DIR"):
        d = os.environ["PREVIEW_DIR"]
        cq.exporters.export(body, os.path.join(d, "body.stl"), **stl)
        cq.exporters.export(logo, os.path.join(d, "logo.stl"), **stl)
        cq.exporters.export(screw.union(pad), os.path.join(d, "screw.stl"), **stl)
        cq.exporters.export(nut, os.path.join(d, "nut.stl"), **stl)
    for n, w in [("clip", body), ("logo", logo), ("nut", nut), ("screw", screw), ("pad", pad)]:
        v = w.val()
        bb = v.BoundingBox()
        print(f"{n:6s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f}  {v.Volume() / 1000:6.1f} cm3  "
              f"valid {v.isValid()}  solids {len(w.solids().vals())}")
