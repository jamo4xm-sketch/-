"""VEXO desk clip v3: the premium version, soft and rounded like the product images.

    pip install cadquery
    python build.py

Writes:
  VEXO_Desk_Clip.step   ONE file with every part, coloured; open it in Fusion
                        (File > Open > Open from my computer)
  print/*.stl           print-ready parts (clip, logo inlay, screw, nut, pad)

Parts (all printed, no bought hardware):
  clip    rounded tub: phone recess at the front left leaning on a curved wall,
          L-shaped pen area wrapping behind it, clamp block, strong J-hook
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
    # tub
    "x0": 0.0, "x1": 172.0, "front": -49.0, "back": 40.0, "plan_r": 18.0,
    "tub_h": 40.0, "rim_r": 2.2, "wall": 3.4, "floor": 4.0, "floor_r": 3.0,
    "groove_z": 9.0,
    # phone zone (front left), cut down to low_h; the pen area wraps round it
    "zone_x1": 98.0, "zone_y1": -14.0, "zone_r": 10.0, "low_h": 18.0,
    "divider_h": 27.0,
    # phone groove (recess) and the sloped support behind it
    "lean_deg": 20.0,        # phone leans back 20 deg from vertical (70 deg from the desk)
    "groove_w": 15.0,        # fits any phone, even in a thick case
    "groove_floor": 8.0,     # 10 mm deep below the shelf: the phone cannot slide out
    "groove_x0": -5.0,       # open through the left side: any phone width fits
    "groove_x1": 94.0,
    "lead_in": 2.5,          # rounded flare on the front edge for easy in and out
    "support_x0": 6.0, "support_x1": 92.0,
    "support_top": 1.5,      # rounded top edge of the support, in front of the wall
    "inner_r": 4.0,          # rounding of every inside corner of the pockets
    "blend_r": 2.0,          # blend where the clamp, hook and pen well meet the tub
    "slot_y": -42.0, "slot_floor": 8.0,
    "notch_x0": 40.0, "notch_w": 12.0,
    # deep pen well hanging off the front of the desk, right of the clamp
    "cup_x0": 106.0, "cup_back": 0.0, "cup_bottom": -60.0,  # x0 overlaps the clamp: one block, no gap
    # logo inlay
    "logo_h": 7.0, "logo_z": 25.0, "logo_cx": 131.0, "logo_depth": 0.8,
    # clamp
    "clamp_x0": 54.5, "clamp_w": 56.0, "spine_front": -18.0, "desk_max": 50.0,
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


# ------------------------------------------------------------------ tub (like the image)
def _fillet_edges_near(w, pts, r):
    """Fillet the edges whose centres are nearest to each point in pts."""
    edges = w.edges().vals()
    pick = []
    for q in pts:
        e = min(edges, key=lambda e: (e.Center() - cq.Vector(*q)).Length)
        pick.append(e)
    return w.newObject(pick).fillet(r)


def _near(items, q, tol=0.05):
    v = cq.Vertex.makeVertex(*q)
    c = [i for i in items if i.distance(v) < tol]
    if not c:
        raise RuntimeError(f"nothing at {q}")
    return min(c, key=lambda i: i.distance(v))


def _fillet_faces_at(w, pts, r, label):
    """Fillet every edge of the faces through pts (the same rule the Fusion script uses)."""
    try:
        s = w.val()
        edges = [e for q in pts for e in _near(s.Faces(), q).Edges()]
        out = s.fillet(r, edges)
        assert out.isValid()
        return cq.Workplane().add(out)
    except Exception as e:
        print(f"  ({label} fillet skipped: {e})")
        return w


def _tangent_chain(solid, seeds):
    """Grow the edge set along edges that meet tangentially (Fusion's 'tangent chain')."""
    edges = solid.Edges()
    chosen = list(seeds)

    def ends(e):
        return [(e.startPoint(), e.tangentAt(0)), (e.endPoint(), e.tangentAt(1))]

    grew = True
    while grew:
        grew = False
        for e in edges:
            if any(e.isSame(c) for c in chosen):
                continue
            for c in chosen:
                if any((pa - pb).Length < 1e-4 and abs(ta.normalized().dot(tb.normalized())) > 0.999
                       for pa, ta in ends(e) for pb, tb in ends(c)):
                    chosen.append(e)
                    grew = True
                    break
    return chosen


def UNDERSIDE_EDGE():
    """Points on the tub's outer bottom edge (convex)."""
    f, b, x1, r = P["front"], P["back"], P["x1"], P["plan_r"]
    return [(P["x0"], (f + b) / 2, 0.0), ((P["x0"] + P["cup_x0"]) / 2, f, 0.0), (x1 / 2, b, 0.0),
            (x1, (b + P["cup_back"]) / 2, 0.0)]


def UNDERSIDE_BLEND():
    """Points on the edges where the clamp and pen well meet the underside of the tub (concave)."""
    cx0, cx1 = P["clamp_x0"], P["cup_x0"]
    return [((cx0 + cx1) / 2, P["spine_front"], 0.0), (cx0, P["spine_front"] / 2, 0.0),
            ((cx0 + cx1) / 2, 0.0, 0.0), (cx1, (P["front"] + P["spine_front"]) / 2, 0.0)]


def HOOK_BLEND():
    """Points on the edges where the hook leaves the bottom of the clamp (concave)."""
    hx0 = P["clamp_x0"] + (P["clamp_w"] - P["hook_w"]) / 2
    jb = -P["desk_max"] - P["jaw_t"]
    back = P["spine_front"] + P["hook_t"]
    return [(hx0 + P["hook_w"] / 2, back, jb)]


def _fillet_edges_at(w, pts, r, label, chain=False):
    try:
        s = w.val()
        sel = [_near(s.Edges(), q) for q in pts]
        if chain:
            sel = _tangent_chain(s, sel)
        out = s.fillet(r, sel)
        assert out.isValid()
        return cq.Workplane().add(out)
    except Exception as e:
        print(f"  ({label} fillet skipped: {e})")
        return w


def phone_zone_tool(grow=0.0, z0=None):
    """Box over the front-left phone zone; inside corner rounded (plan) by zone_r + grow."""
    px, py = P["zone_x1"] + grow, P["zone_y1"] + grow
    z0 = P["low_h"] if z0 is None else z0
    t = cq.Workplane("XY").box(px + 20, py + 50, P["tub_h"] + 20 - z0).translate(
        ((px - 20) / 2, (py - 50) / 2, z0 + (P["tub_h"] + 20 - z0) / 2))
    return t, (px, py, z0)


def tub():
    """One rounded tub. The front-left phone zone is cut down to low_h with soft curved
    transitions; what stays tall is the L-shaped pen area wrapping round behind it."""
    H, f, b = P["tub_h"], P["front"], P["back"]
    body = rrect(P["x0"], f, P["x1"], b, P["plan_r"], 0, H)
    body = body.faces(">Z").edges().fillet(P["rim_r"])   # underside is blended in build()
    # lower the phone zone; round the three tool edges at the inside corner so the wall
    # sweeps down in a smooth curve (the "wave" in the image)
    tool, (px, py, z0) = phone_zone_tool()
    zr = P["zone_r"]
    tool = _fillet_edges_near(tool, [(px, (py - 50 + py) / 2 - 10, z0), ((px - 20 + px) / 2 - 10, py, z0),
                                     (px, py, z0 + 10)], zr)
    body = body.cut(tool)
    # L-shaped pen pocket: tub interior minus the phone zone grown by the wall thickness
    w = P["wall"]
    px, py, r = P["zone_x1"] + w, P["zone_y1"] + w, P["plan_r"] - w
    pts = [(P["x0"] + w, py), (px, py), (px, f + w), (P["x1"] - w, f + w), (P["x1"] - w, b - w), (P["x0"] + w, b - w)]
    prof = G.rounded_poly(pts, [P["inner_r"], zr + w, P["inner_r"], r, r, r])
    pocket = path_solid(cq.Plane(origin=(0, 0, P["floor"]), xDir=(1, 0, 0), normal=(0, 0, 1)), prof, H + 5)
    try:
        pocket = pocket.faces("<Z").edges().fillet(P["floor_r"])
    except Exception:
        pass
    body = body.cut(pocket)
    # soften the top edges of the walls (rim of the L wall and the pen pocket)
    try:
        top = [e for e in body.edges().vals() if abs(e.Center().z - H) < 0.6 and e.geomType() != "BSPLINE"]
        body = body.newObject(top).fillet(0.9)
    except Exception:
        pass
    return body


def pen_well():
    """Deep pen well: the front-right corner of the tub carries on down past the desk top,
    in front of the desk edge, so pens stand 100 mm deep. Returns (solid, inside cut)."""
    f, b, w = P["front"], P["back"], P["wall"]
    x0, yb, zb = P["cup_x0"], P["cup_back"], P["cup_bottom"]
    # back-right corner square: it sits against the desk edge, and a square corner lets the
    # underside blend run cleanly into the flush right-hand side
    prof = G.rounded_poly([(x0, f), (P["x1"], f), (P["x1"], yb), (x0, yb)], [6.0, P["plan_r"], 0, 6.0])
    outer = path_solid(cq.Plane(origin=(0, 0, zb), xDir=(1, 0, 0), normal=(0, 0, 1)), prof, 2.0 - zb)
    try:
        outer = outer.faces("<Z").edges().fillet(4.0)
    except Exception:
        pass
    ir = P["inner_r"]
    prof = G.rounded_poly([(x0 + w, f + w), (P["x1"] - w, f + w), (P["x1"] - w, yb - w), (x0 + w, yb - w)],
                          [ir, P["plan_r"] - w, ir, ir])
    inner = path_solid(cq.Plane(origin=(0, 0, zb + P["floor"]), xDir=(1, 0, 0), normal=(0, 0, 1)),
                       prof, P["floor"] + 2 - zb)
    try:
        inner = inner.faces("<Z").edges().fillet(P["floor_r"])
    except Exception:
        pass
    return outer, inner


def pen_divider():
    """Short divider: pens at the front right, bigger things in the back."""
    y = P["zone_y1"] + P["wall"]
    d = rrect(P["zone_x1"] + P["wall"] - 1, y, P["x1"] - 1, y + 3, 1.4, 0, P["divider_h"])
    return d.faces(">Z").edges().fillet(1.2)


def _plane_y(z):
    """Y of the phone support plane at height z (leans back by lean_deg from vertical)."""
    t = math.tan(math.radians(P["lean_deg"]))
    return P["zone_y1"] - P["support_top"] - (P["tub_h"] - z) * t


def phone_groove():
    """Wide groove for the bottom edge of the phone: open on the left so any width fits,
    flat floor, back face on the support plane, rounded lead-in on the front edge."""
    zf, top = P["groove_floor"], P["low_h"]
    ys = _plane_y(zf)
    yf = ys - P["groove_w"]
    lead = P["lead_in"]
    hi = top + 8
    pts = [(yf, zf), (ys, zf), (_plane_y(hi), hi), (yf - lead, hi), (yf - lead, top), (yf, top - lead)]
    prof = G.rounded_poly(pts, [2.0, 2.0, 0, 0, 0, 1.5])
    return path_solid(cq.Plane(origin=(P["groove_x0"], 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0)),
                      prof, P["groove_x1"] - P["groove_x0"])


def phone_support():
    """Sloped face the phone leans on: fills from the support plane back to the curved
    wall, so the lean angle is the same for every phone and case."""
    lo, hi = P["low_h"], P["tub_h"]
    y_wall = P["zone_y1"] + 0.5
    pts = [(_plane_y(lo - 1), lo - 1), (y_wall, lo - 1), (y_wall, hi), (_plane_y(hi), hi)]
    prof = G.rounded_poly(pts, [0, 0, 0, 1.0])
    s = path_solid(cq.Plane(origin=(P["support_x0"], 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0)),
                   prof, P["support_x1"] - P["support_x0"])
    return s


def notch():
    """U-shaped cable notch through the front wall, down to the slot floor."""
    x0, w = P["notch_x0"], P["notch_w"]
    z0, z1 = P["slot_floor"] + 2, P["low_h"] + 5
    y0, y1 = P["front"] - 1, P["slot_y"] + 1
    n = cq.Workplane("XY").box(w, y1 - y0, z1 - z0).translate((x0 + w / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return n.edges("|Y and <Z").fillet(w / 2 - 0.05)


def groove():
    """Fine decorative groove all round the outside."""
    z, gh, gd = P["groove_z"], 1.0, 0.6
    outer = rrect(P["x0"] - 1, P["front"] - 1, P["x1"] + 1, P["back"] + 1, P["plan_r"] + 1, z, gh)
    keep = rrect(P["x0"] + gd, P["front"] + gd, P["x1"] - gd, P["back"] - gd, P["plan_r"] - gd, z - 1, gh + 2)
    return outer.cut(keep)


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
    cx = P["logo_cx"]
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
    body = tub().union(clamp()).union(hook()).union(pen_divider())
    well, well_in = pen_well()
    body = body.union(well)
    # round the tub's bottom edge, then blend where the clamp and pen well meet the tub,
    # then where the hook leaves the clamp (same edges as the Fusion script)
    for label, pts in (("underside edge", UNDERSIDE_EDGE), ("underside blend", UNDERSIDE_BLEND),
                       ("hook blend", HOOK_BLEND)):
        body = _fillet_edges_at(body, pts(), P["blend_r"], label, chain=True)
    body = body.cut(well_in)
    body = body.union(phone_support())
    body = body.cut(phone_groove()).cut(notch()).cut(groove())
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
    # stand on the right end (pen well side): most bed contact, least support
    ref = body.rotate((0, 0, 0), (0, 1, 0), 90).val().BoundingBox()
    side = lambda w: w.rotate((0, 0, 0), (0, 1, 0), 90).translate((-ref.xmin, -ref.ymin, -ref.zmin))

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
        cq.exporters.export(screw, os.path.join(d, "screw.stl"), **stl)
        cq.exporters.export(pad, os.path.join(d, "pad.stl"), **stl)
        cq.exporters.export(nut, os.path.join(d, "nut.stl"), **stl)
    for n, w in [("clip", body), ("logo", logo), ("nut", nut), ("screw", screw), ("pad", pad)]:
        v = w.val()
        bb = v.BoundingBox()
        print(f"{n:6s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f}  {v.Volume() / 1000:6.1f} cm3  "
              f"valid {v.isValid()}  solids {len(w.solids().vals())}")
