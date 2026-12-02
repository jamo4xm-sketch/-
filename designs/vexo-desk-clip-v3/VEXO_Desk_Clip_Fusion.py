"""VEXO desk clip: Fusion script that builds the whole design step by step.

Run it once in Fusion and every step lands in the timeline, so you can go back
and edit any of them:

  1. File > New Design.
  2. Utilities > Add-Ins > Scripts and Add-Ins > the + button >
     "Script or add-in from my computer". Choose the folder this file is in.
     (Put this file in a folder of its own, named VEXO_Desk_Clip_Fusion.)
  3. Select VEXO_Desk_Clip_Fusion and click Run.
  4. File > Save. You now have a normal Fusion design with its history.

Timeline (each step is one named sketch plus one feature, a fillet or a combine):
   1 Tub                  2 Tub rim fillet        3 Phone zone
   4 Phone zone curve     5 Pen pocket            6 Pen pocket floor
   7 Pen divider          8 Pen divider top       9 Desk clamp
  10 Clamp edges         11 Join clamp           12 Bag hook
  13 Hook edges          14 Join hook            15 Pen well
  16 Pen well edges      17 Join pen well        18 Underside edge
  19 Underside blend     20 Hook blend           21 Pen well inside
  22 Pen well floor      23 Cut pen well         24 Phone support
  25 Phone groove        26 Cable notch          27 Side line
  28 Nut pocket          29 Screw hole           30 VEXO logo
  31 Nut  32 Nut bore  33 Nut thread  34 Knob  35 Screw shaft  36 Screw thread
  37 Pad pin  38 Pad  39 Pad socket

Bodies: VEXO Clip, VEXO Logo, Clamp Nut, Clamp Screw, Pressure Pad.

Modify > Change Parameters holds the main sizes (tubH, lowH, floorT, dividerH,
wellDrop, clampX0, clampW, hookW, nutH, knobH, shaftLen, padH, logoDepth, and
the fillet radii rimR, zoneR, floorR, hookEdgeR, blendR). They drive the extrude
distances, offsets and fillets. The outlines inside the sketches are drawn to
fit the starting values below; to change an outline, edit its sketch (double
click it in the timeline) and drag or dimension it.

Fusion's modeled threads are the ISO size (6H / 6g). The STL files from
build.py add 0.25 mm clearance per thread for printing; if you export the
screw and nut from Fusion and they are tight, scale the nut to 101%.

Axes: X left to right, Y toward the back of the desk, Z up.
The desk top is Z = 0 and its front edge is Y = 0. All sizes in mm.
"""
import math


PARAMS = {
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


# ---------------------------------------------------------------- 2D helpers

def poly_path(pts):
    return {"start": pts[0], "segs": [("L", q) for q in pts[1:]] + [("L", pts[0])]}


def rrect_path(x0, y0, x1, y1, radii):
    """Rounded rectangle, radii = (bottom-left, bottom-right, top-right, top-left)."""
    bl, br, tr, tl = radii
    s = math.sqrt(0.5)
    segs = []
    start = (x0 + bl, y0)
    segs.append(("L", (x1 - br, y0)))
    if br:
        segs.append(("A", (x1 - br + br * s, y0 + br - br * s), (x1, y0 + br)))
    segs.append(("L", (x1, y1 - tr)))
    if tr:
        segs.append(("A", (x1 - tr + tr * s, y1 - tr + tr * s), (x1 - tr, y1)))
    segs.append(("L", (x0 + tl, y1)))
    if tl:
        segs.append(("A", (x0 + tl - tl * s, y1 - tl + tl * s), (x0, y1 - tl)))
    segs.append(("L", (x0, y0 + bl)))
    if bl:
        segs.append(("A", (x0 + bl - bl * s, y0 + bl - bl * s), start))
    # drop zero-length lines
    out, prev = [], start
    for sg in segs:
        if sg[0] == "L" and math.dist(prev, sg[1]) < 1e-9:
            continue
        out.append(sg)
        prev = sg[-1]
    return {"start": start, "segs": out}


def path_points(path, n=24):
    """Polyline approximation (for areas)."""
    pts, prev = [path["start"]], path["start"]
    for sg in path["segs"]:
        if sg[0] == "L":
            pts.append(sg[1])
        else:
            (ax, ay), (mx, my), (bx, by) = prev, sg[1], sg[2]
            d = 2 * (ax * (my - by) + mx * (by - ay) + bx * (ay - my))
            ux = ((ax**2 + ay**2) * (my - by) + (mx**2 + my**2) * (by - ay) + (bx**2 + by**2) * (ay - my)) / d
            uy = ((ax**2 + ay**2) * (bx - mx) + (mx**2 + my**2) * (ax - bx) + (bx**2 + by**2) * (mx - ax)) / d
            r = math.dist((ux, uy), (ax, ay))
            a0 = math.atan2(ay - uy, ax - ux)
            am = math.atan2(my - uy, mx - ux)
            a1 = math.atan2(by - uy, bx - ux)
            sweep = (a1 - a0) % (2 * math.pi)
            if (am - a0) % (2 * math.pi) > sweep:
                sweep -= 2 * math.pi
            for i in range(1, n + 1):
                a = a0 + sweep * i / n
                pts.append((ux + r * math.cos(a), uy + r * math.sin(a)))
        prev = sg[-1]
    return pts[:-1]


def area(path):
    p = path_points(path)
    return abs(sum(p[i][0] * p[i - 1][1] - p[i - 1][0] * p[i][1] for i in range(len(p)))) / 2


def shape(outer, holes=()):
    return {"outer": outer, "holes": list(holes)}


# ---------------------------------------------------------------- the logo

def _cross(p1, p2, p3, p4):
    """Intersection of line p1-p2 with line p3-p4."""
    x1, y1 = p1; x2, y2 = p2; x3, y3 = p3; x4, y4 = p4
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    a, b = x1 * y2 - y1 * x2, x3 * y4 - y3 * x4
    return ((a * (x3 - x4) - (x1 - x2) * b) / d, (a * (y3 - y4) - (y1 - y2) * b) / d)


def logo_shapes(h):
    """VEXO wordmark, letter height h, centred on (0, 0).

    V: sharp chevron. E: three bars (the middle one shorter, shifted right),
    the 'striped E' of the brand. X: two crossed strokes. O: rounded ring.
    """
    t = 0.2 * h                       # stroke
    gap = 0.22 * h
    letters, x = [], 0.0

    w = 1.0 * h                       # V
    letters.append([shape(poly_path([(x, h), (x + 0.25 * h, h), (x + w / 2, 0.32 * h),
                                     (x + w - 0.25 * h, h), (x + w, h), (x + w / 2, 0)]))])
    x += w + gap

    w = 0.78 * h                      # E (three bars)
    letters.append([shape(poly_path([(x, 0), (x + w, 0), (x + w, t), (x, t)])),
                    shape(poly_path([(x + 0.18 * h, 0.4 * h), (x + w, 0.4 * h),
                                     (x + w, 0.6 * h), (x + 0.18 * h, 0.6 * h)])),
                    shape(poly_path([(x, h - t), (x + w, h - t), (x + w, h), (x, h)]))])
    x += w + gap

    w, a = 1.0 * h, 0.26 * h          # X
    bl, br, tr, tl = (x, 0), (x + w, 0), (x + w, h), (x, h)
    s1l, s1r = ((x, 0), (x + w - a, h)), ((x + a, 0), (x + w, h))      # "/"
    s2l, s2r = ((x, h), (x + w - a, 0)), ((x + a, h), (x + w, 0))      # "\"
    letters.append([shape(poly_path([
        bl, (x + a, 0), _cross(*s1r, *s2l), (x + w - a, 0), br, _cross(*s2r, *s1r),
        tr, (x + w - a, h), _cross(*s1l, *s2r), (x + a, h), tl, _cross(*s2l, *s1l)]))])
    x += w + gap

    w = 0.95 * h                      # O
    ro = 0.42 * h
    ri = ro - t
    letters.append([shape(rrect_path(x, 0, x + w, h, (ro,) * 4),
                          [rrect_path(x + t, t, x + w - t, h - t, (ri,) * 4)])])
    x += w

    def move(path, dx, dy):
        mv = lambda q: (q[0] + dx, q[1] + dy)
        return {"start": mv(path["start"]),
                "segs": [(sg[0],) + tuple(mv(q) for q in sg[1:]) for sg in path["segs"]]}

    out = []
    for letter in letters:
        for sh in letter:
            out.append(shape(move(sh["outer"], -x / 2, -h / 2),
                             [move(hp, -x / 2, -h / 2) for hp in sh["holes"]]))
    return out


def _arc_corner(corner, a, b, r):
    """Round a polygon corner: returns (start, mid, end) of an arc of radius r
    tangent to the edges corner->a and corner->b."""
    def unit(v):
        L = math.hypot(*v)
        return (v[0] / L, v[1] / L)
    ua = unit((a[0] - corner[0], a[1] - corner[1]))
    ub = unit((b[0] - corner[0], b[1] - corner[1]))
    half = math.acos(max(-1.0, min(1.0, ua[0] * ub[0] + ua[1] * ub[1]))) / 2
    t = r / math.tan(half)
    p, q = (corner[0] + ua[0] * t, corner[1] + ua[1] * t), (corner[0] + ub[0] * t, corner[1] + ub[1] * t)
    bis = unit((ua[0] + ub[0], ua[1] + ub[1]))
    c = (corner[0] + bis[0] * r / math.sin(half), corner[1] + bis[1] * r / math.sin(half))
    m = (c[0] - bis[0] * r, c[1] - bis[1] * r)
    return p, m, q


def rounded_poly(pts, radii):
    """Closed polygon with corner i rounded by radii[i] (0 = sharp)."""
    n = len(pts)
    corners = []
    for i in range(n):
        if radii[i]:
            corners.append(_arc_corner(pts[i], pts[i - 1], pts[(i + 1) % n], radii[i]))
        else:
            corners.append((pts[i], None, pts[i]))
    start = corners[0][2]
    segs = []
    for i in range(1, n + 1):
        a, m, b = corners[i % n]
        segs.append(("L", a))
        if m:
            segs.append(("A", m, b))
    out, prev = [], start
    for sg in segs:
        if sg[0] == "L" and math.dist(prev, sg[1]) < 1e-9:
            continue
        out.append(sg)
        prev = sg[-1]
    return {"start": start, "segs": out}




def circle_shape(c, r):
    cx, cy = c
    return shape({"start": (cx + r, cy), "segs": [("A", (cx, cy + r), (cx - r, cy)),
                                                  ("A", (cx, cy - r), (cx + r, cy))]})


def hex_shape(c, af):
    """Hexagon with flats facing front and back."""
    cx, cy = c
    R = af / math.sqrt(3)
    return shape(poly_path([(cx + R * math.cos(math.radians(60 * i)),
                             cy + R * math.sin(math.radians(60 * i))) for i in range(6)]))


def knob_shape(c, d, lobes=12, notch_r=3.5):
    """Round knob with finger notches all round."""
    cx, cy = c
    R = d / 2
    dl = 2 * math.asin(notch_r / (2 * R))
    pt = lambda r, a: (cx + r * math.cos(a), cy + r * math.sin(a))
    step = 2 * math.pi / lobes
    start = pt(R, dl)
    segs = []
    for k in range(lobes):
        t = k * step
        segs.append(("A", pt(R, t + step / 2), pt(R, t + step - dl)))       # outer
        segs.append(("A", pt(R - notch_r, t + step), pt(R, t + step + dl)))  # notch
    segs[-1] = ("A", segs[-1][1], start)
    return shape({"start": start, "segs": segs})



# ---------------------------------------------------------------- the design steps

USER_PARAMS = [  # (Fusion name, PARAMS key, comment)
    ("tubH", "tub_h", "Tub height above the desk"),
    ("lowH", "low_h", "Height of the lowered phone zone"),
    ("floorT", "floor", "Floor thickness"),
    ("dividerH", "divider_h", "Pen divider height"),
    ("wellDrop", "well_drop", "How far the pen well hangs below the desk top"),
    ("clampX0", "clamp_x0", "Left side of the clamp"),
    ("clampW", "clamp_w", "Clamp width"),
    ("hookW", "hook_w", "Hook width"),
    ("supportX0", "support_x0", "Left end of the phone support"),
    ("supportW", "support_w", "Length of the phone support"),
    ("grooveX0", "groove_x0", "Left end of the phone groove"),
    ("grooveL", "groove_l", "Length of the phone groove"),
    ("rimR", "rim_r", "Fillet on the top rim"),
    ("zoneR", "zone_r", "Curve where the phone zone drops down"),
    ("floorR", "floor_r", "Fillet round the pocket floors"),
    ("hookEdgeR", "hook_edge_r", "Fillet on the hook edges"),
    ("blendR", "blend_r", "Blend under the tub, round the clamp and the pen well, and at the hook"),
    ("logoDepth", "logo_depth", "Logo inlay depth"),
    ("nutH", "nut_h", "Nut height"),
    ("knobH", "knob_h", "Knob height"),
    ("shaftLen", "shaft_len", "Screw shaft length"),
    ("padH", "pad_h", "Pad height"),
]

BODY_NAMES = {"clip": "VEXO Clip", "logo": "VEXO Logo", "nut": "Clamp Nut", "screw": "Clamp Screw",
              "pad": "Pressure Pad", "clamp": "Clamp", "hook": "Hook", "divider": "Divider",
              "well": "Pen well", "well_in": "Pen well inside"}


def derived(p):
    q = dict(p)
    q["well_drop"] = -p["cup_bottom"]
    q["support_w"] = p["support_x1"] - p["support_x0"]
    q["groove_l"] = p["groove_x1"] - p["groove_x0"]
    return q


def screw_center(p):
    return (p["clamp_x0"] + p["clamp_w"] / 2, p["screw_y"])


def screw_levels(p):
    jaw_top = -p["desk_max"]
    shaft_top = -p["demo_desk"] - p["pad_h"]
    return dict(jaw_top=jaw_top, jaw_bottom=jaw_top - p["jaw_t"], nut_bottom=jaw_top - p["nut_h"],
                shaft_top=shaft_top, shaft_bottom=shaft_top - p["shaft_len"],
                knob_bottom=shaft_top - p["shaft_len"] - p["knob_h"])


def plane_y(p, z):
    """Y of the sloped phone support at height z."""
    t = math.tan(math.radians(p["lean_deg"]))
    return p["zone_y1"] - p["support_top"] - (p["tub_h"] - z) * t


def tub_shape(p):
    return shape(rrect_path(p["x0"], p["front"], p["x1"], p["back"], (p["plan_r"],) * 4))


def zone_shape(p):
    zx, zy = p["zone_x1"], p["zone_y1"]
    x0, y0 = p["x0"] - 20, p["front"] - 50
    return shape(rounded_poly([(x0, y0), (zx, y0), (zx, zy), (x0, zy)], [0, 0, p["zone_r"], 0]))


def pocket_shape(p):
    w, f, b = p["wall"], p["front"], p["back"]
    px, py = p["zone_x1"] + w, p["zone_y1"] + w
    r = p["plan_r"] - w
    pts = [(p["x0"] + w, py), (px, py), (px, f + w), (p["x1"] - w, f + w), (p["x1"] - w, b - w), (p["x0"] + w, b - w)]
    return shape(rounded_poly(pts, [p["inner_r"], p["zone_r"] + w, p["inner_r"], r, r, r]))


def divider_shape(p):
    y = p["zone_y1"] + p["wall"]
    return shape(rrect_path(p["zone_x1"] + p["wall"] - 1, y, p["x1"] - 1, y + 3, (1.4,) * 4))


def clamp_profile(p):
    f, d, j = p["spine_front"], p["desk_max"], p["jaw_t"]
    pts = [(f, 4.0), (0.0, 4.0), (0.0, -d + 5), (5.0, -d), (p["jaw_len"], -d),
           (p["jaw_len"], -d - j), (f, -d - j)]
    return shape(rounded_poly(pts, [0, 0, 4, 4, 8, 8, 12]))


def hook_profile(p):
    f, t, ri = p["spine_front"], p["hook_t"], p["hook_inner_r"]
    ro = ri + t
    yc, zc = f - ri, p["hook_bend_z"]
    zt, ztip = p["hook_top"], p["hook_tip_z"]
    back = f + t
    s2 = math.sqrt(0.5)
    return shape({"start": (back, zt), "segs": [
        ("L", (back, zc)),
        ("A", (yc + ro * s2, zc - ro * s2), (yc - ro, zc)),
        ("L", (yc - ro, ztip)),
        ("A", (yc - ro + t / 2, ztip + t / 2), (yc - ri, ztip)),
        ("L", (yc - ri, zc)),
        ("A", (yc - ri * s2, zc - ri * s2), (f, zc)),
        ("L", (f, zt)),
        ("L", (back, zt))]})


def well_shape(p):
    x0, f, yb, x1 = p["cup_x0"], p["front"], p["cup_back"], p["x1"]
    return shape(rounded_poly([(x0, f), (x1, f), (x1, yb), (x0, yb)], [6, p["plan_r"], 0, 6]))


def well_inside_shape(p):
    w = p["wall"]
    x0, f, yb, x1 = p["cup_x0"] + w, p["front"] + w, p["cup_back"] - w, p["x1"] - w
    ir = p["inner_r"]
    return shape(rounded_poly([(x0, f), (x1, f), (x1, yb), (x0, yb)], [ir, p["plan_r"] - w, ir, ir]))


def support_profile(p):
    lo, hi = p["low_h"], p["tub_h"]
    y_wall = p["zone_y1"] + 0.5
    pts = [(plane_y(p, lo - 1), lo - 1), (y_wall, lo - 1), (y_wall, hi), (plane_y(p, hi), hi)]
    return shape(rounded_poly(pts, [0, 0, 0, 1.0]))


def groove_profile(p):
    zf, top = p["groove_floor"], p["low_h"]
    ys = plane_y(p, zf)
    yf = ys - p["groove_w"]
    lead = p["lead_in"]
    hi = top + 8
    pts = [(yf, zf), (ys, zf), (plane_y(p, hi), hi), (yf - lead, hi), (yf - lead, top), (yf, top - lead)]
    return shape(rounded_poly(pts, [2.0, 2.0, 0, 0, 0, 1.5]))


def notch_profile(p):
    x0, w = p["notch_x0"], p["notch_w"]
    z0, z1 = p["slot_floor"] + 2, p["low_h"] + 5
    r = w / 2 - 0.05
    return shape(rounded_poly([(x0, z1), (x0, z0), (x0 + w, z0), (x0 + w, z1)], [0, r, r, 0]))


def side_line_shape(p):
    gd = 0.6
    return shape(rrect_path(p["x0"] - 1, p["front"] - 1, p["x1"] + 1, p["back"] + 1, (p["plan_r"] + 1,) * 4),
                 [rrect_path(p["x0"] + gd, p["front"] + gd, p["x1"] - gd, p["back"] - gd, (p["plan_r"] - gd,) * 4)])


def underside_edge(p):
    """Points on the tub's outer bottom edge (Fusion follows the tangent chain round it)."""
    f, b, x1 = p["front"], p["back"], p["x1"]
    return [(p["x0"], (f + b) / 2, 0.0), ((p["x0"] + p["cup_x0"]) / 2, f, 0.0), (x1 / 2, b, 0.0),
            (x1, (b + p["cup_back"]) / 2, 0.0)]


def underside_blend(p):
    """Points on the edges where the clamp and the pen well meet the underside of the tub."""
    cx0, cx1 = p["clamp_x0"], p["cup_x0"]
    return [((cx0 + cx1) / 2, p["spine_front"], 0.0), (cx0, p["spine_front"] / 2, 0.0),
            ((cx0 + cx1) / 2, 0.0, 0.0), (cx1, (p["front"] + p["spine_front"]) / 2, 0.0)]


def hook_blend(p):
    """A point on the edge where the back of the hook leaves the bottom of the clamp."""
    hx0 = p["clamp_x0"] + (p["clamp_w"] - p["hook_w"]) / 2
    return [(hx0 + p["hook_w"] / 2, p["spine_front"] + p["hook_t"], -p["desk_max"] - p["jaw_t"])]


def STEPS(p=None):
    """Build order.
    sketch steps: plane XY (normal +Z), YZ (normal +X) or XZ (sketch u = X, v = Z,
      extruded toward +Y); start and dist are (Fusion expression, mm) along the normal.
      op new / join / cut on the named body.
    fillet: edges through the given points (on the edge) and/or every edge of the
      faces through the given points, radius (expression, mm).
    combine: join or cut the tool body into the target body.
    thread: modeled ISO thread on a cylinder; logo: the VEXO logo on the front face."""
    p = derived(PARAMS if p is None else p)
    steps = _steps(p)
    for i, st in enumerate(steps):          # number the steps in order
        st["name"] = f"{i + 1} " + st["name"].split(" ", 1)[1]
    return steps


def _steps(p):
    H, f, b, w = p["tub_h"], p["front"], p["back"], p["wall"]
    zx, zy, zr, lo = p["zone_x1"], p["zone_y1"], p["zone_r"], p["low_h"]
    z = screw_levels(p)
    sc = screw_center(p)
    bore_r = p["thread_d"] / 2 - 0.6134 * p["pitch"] + p["thread_clear"]
    hx0 = p["clamp_x0"] + (p["clamp_w"] - p["hook_w"]) / 2
    s2 = math.sqrt(0.5)
    mm = lambda v: (f"{v:g} mm", v)
    div_y = zy + w + 1.5
    well_mid = ((p["cup_x0"] + p["x1"]) / 2, (f + p["cup_back"]) / 2)
    return [
        dict(name="1 Tub", op="new", body="clip", plane="XY", shapes=[tub_shape(p)], dist=("tubH", H)),
        dict(name="2 Tub rim fillet", op="fillet", body="clip", faces=[((p["x1"] / 2, 0.0, H))], r=("rimR", p["rim_r"])),
        dict(name="4 Phone zone", op="cut", body="clip", plane="XY", shapes=[zone_shape(p)],
             start=("lowH", lo), dist=("tubH", H)),
        dict(name="5 Phone zone curve", op="fillet", body="clip", r=("zoneR", zr), edges=[
            (zx, (f + zy - zr) / 2, lo), (zx - zr + zr * s2, zy - zr + zr * s2, lo), ((p["x0"] + zx - zr) / 2, zy, lo)]),
        dict(name="6 Pen pocket", op="cut", body="clip", plane="XY", shapes=[pocket_shape(p)],
             start=("floorT", p["floor"]), dist=("tubH", H)),
        dict(name="7 Pen pocket floor", op="fillet", body="clip", faces=[(p["x1"] - 25, b - 20, p["floor"])],
             r=("floorR", p["floor_r"])),
        dict(name="8 Pen divider", op="new", body="divider", plane="XY", shapes=[divider_shape(p)],
             dist=("dividerH", p["divider_h"])),
        dict(name="9 Pen divider top", op="fillet", body="divider", faces=[(130.0, div_y, p["divider_h"])], r=mm(1.2),
             combine="clip"),
        dict(name="10 Desk clamp", op="new", body="clamp", plane="YZ", shapes=[clamp_profile(p)],
             start=("clampX0", p["clamp_x0"]), dist=("clampW", p["clamp_w"])),
        dict(name="11 Clamp edges", op="fillet", body="clamp", r=mm(p["clamp_edge_r"]),
             faces=[(p["clamp_x0"], -9.0, -20.0), (p["clamp_x0"] + p["clamp_w"], -9.0, -20.0)]),
        dict(name="12 Join clamp", op="combine", body="clip", tool="clamp", how="join"),
        dict(name="13 Bag hook", op="new", body="hook", plane="YZ", shapes=[hook_profile(p)],
             start=("clampX0 + (clampW - hookW) / 2", hx0), dist=("hookW", p["hook_w"])),
        dict(name="14 Hook edges", op="fillet", body="hook", r=("hookEdgeR", p["hook_edge_r"]),
             faces=[(hx0, p["spine_front"] + p["hook_t"] / 2, -60.0),
                    (hx0 + p["hook_w"], p["spine_front"] + p["hook_t"] / 2, -60.0)]),
        dict(name="15 Join hook", op="combine", body="clip", tool="hook", how="join"),
        dict(name="16 Pen well", op="new", body="well", plane="XY", shapes=[well_shape(p)],
             start=("-wellDrop", p["cup_bottom"]), dist=("wellDrop + 2 mm", 2.0 - p["cup_bottom"])),
        dict(name="17 Pen well edges", op="fillet", body="well", faces=[(well_mid[0], well_mid[1], p["cup_bottom"])],
             r=mm(4.0)),
        dict(name="18 Join pen well", op="combine", body="clip", tool="well", how="join"),
        dict(name="18 Underside edge", op="fillet", body="clip", edges=underside_edge(p), r=("blendR", p["blend_r"])),
        dict(name="18 Underside blend", op="fillet", body="clip", edges=underside_blend(p), r=("blendR", p["blend_r"])),
        dict(name="18 Hook blend", op="fillet", body="clip", edges=hook_blend(p), r=("blendR", p["blend_r"])),
        dict(name="19 Pen well inside", op="new", body="well_in", plane="XY", shapes=[well_inside_shape(p)],
             start=("-wellDrop + floorT", p["cup_bottom"] + p["floor"]),
             dist=("wellDrop + 6 mm", 6.0 - p["cup_bottom"])),
        dict(name="20 Pen well floor", op="fillet", body="well_in",
             faces=[(well_mid[0], well_mid[1], p["cup_bottom"] + p["floor"])], r=("floorR", p["floor_r"])),
        dict(name="21 Cut pen well", op="combine", body="clip", tool="well_in", how="cut"),
        dict(name="22 Phone support", op="join", body="clip", plane="YZ", shapes=[support_profile(p)],
             start=("supportX0", p["support_x0"]), dist=("supportW", p["support_w"])),
        dict(name="23 Phone groove", op="cut", body="clip", plane="YZ", shapes=[groove_profile(p)],
             start=("grooveX0", p["groove_x0"]), dist=("grooveL", p["groove_l"])),
        dict(name="24 Cable notch", op="cut", body="clip", plane="XZ", shapes=[notch_profile(p)],
             start=mm(f - 1), dist=mm(p["slot_y"] + 1 - (f - 1))),
        dict(name="25 Side line", op="cut", body="clip", plane="XY", shapes=[side_line_shape(p)],
             start=mm(p["groove_z"]), dist=mm(1.0)),
        dict(name="26 Nut pocket", op="cut", body="clip", plane="XY",
             shapes=[hex_shape(sc, p["nut_af"] + 2 * p["pocket_clear"])],
             start=mm(z["nut_bottom"]), dist=("nutH + 1 mm", p["nut_h"] + 1)),
        dict(name="27 Screw hole", op="cut", body="clip", plane="XY", shapes=[circle_shape(sc, p["hole_d"] / 2)],
             start=mm(z["jaw_bottom"] - 1), dist=mm(p["jaw_t"] + 2)),
        dict(name="28 VEXO logo", op="logo", body="clip"),
        # ---- printed clamp screw set (separate bodies)
        dict(name="29 Nut", op="new", body="nut", plane="XY", shapes=[hex_shape(sc, p["nut_af"])],
             start=mm(z["nut_bottom"]), dist=("nutH", p["nut_h"])),
        dict(name="30 Nut bore", op="cut", body="nut", plane="XY", shapes=[circle_shape(sc, bore_r)],
             start=mm(z["nut_bottom"]), dist=("nutH", p["nut_h"])),
        dict(name="31 Nut thread", op="thread", body="nut", internal=True, center=sc, radius=bore_r,
             z0=z["nut_bottom"], length=p["nut_h"]),
        dict(name="32 Knob", op="new", body="screw", plane="XY", shapes=[knob_shape(sc, p["knob_d"])],
             start=mm(z["knob_bottom"]), dist=("knobH", p["knob_h"])),
        dict(name="33 Screw shaft", op="join", body="screw", plane="XY", shapes=[circle_shape(sc, p["thread_d"] / 2)],
             start=mm(z["shaft_bottom"]), dist=("shaftLen", p["shaft_len"])),
        dict(name="34 Screw thread", op="thread", body="screw", internal=False, center=sc,
             radius=p["thread_d"] / 2, z0=z["shaft_bottom"], length=p["shaft_len"]),
        dict(name="35 Pad pin", op="join", body="screw", plane="XY", shapes=[circle_shape(sc, p["pin_d"] / 2)],
             start=mm(z["shaft_top"]), dist=mm(p["pin_h"])),
        dict(name="36 Pad", op="new", body="pad", plane="XY", shapes=[circle_shape(sc, p["pad_d"] / 2)],
             start=mm(z["shaft_top"]), dist=("padH", p["pad_h"])),
        dict(name="37 Pad socket", op="cut", body="pad", plane="XY", shapes=[circle_shape(sc, p["pin_d"] / 2 + 0.2)],
             start=mm(z["shaft_top"]), dist=mm(p["pin_h"] + 0.4)),
    ]


AXES = {"XY": (0, 0, 1), "YZ": (1, 0, 0), "XZ": (0, 1, 0)}
TO3D = {"XY": lambda uv: (uv[0], uv[1], 0.0),
        "YZ": lambda uv: (0.0, uv[0], uv[1]),
        "XZ": lambda uv: (uv[0], 0.0, uv[1])}


def logo_place(p=None):
    p = PARAMS if p is None else p
    return p["logo_cx"], p["front"], p["logo_z"], p["logo_h"]


# ---------------------------------------------------------------- Fusion

def run(context):
    import traceback
    import adsk.core
    import adsk.fusion

    app = adsk.core.Application.get()
    ui = app.userInterface
    warnings = []
    try:
        design = adsk.fusion.Design.cast(app.activeProduct)
        if not design:
            ui.messageBox("Open a design first (File > New Design).")
            return
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        V = adsk.core.ValueInput
        CM = 0.1
        FO = adsk.fusion.FeatureOperations
        OPS = {"new": FO.NewBodyFeatureOperation, "join": FO.JoinFeatureOperation, "cut": FO.CutFeatureOperation}
        BT = adsk.fusion.BRepEntityTypes
        p = derived(PARAMS)
        comp = design.rootComponent
        feats = comp.features
        bodies = {}

        user = design.userParameters
        for name, key, note in USER_PARAMS:
            expr = f"{p[key]:g} mm"
            existing = user.itemByName(name)
            if existing:
                existing.expression = expr
            else:
                user.add(name, V.createByString(expr), "mm", note)

        def P3(xyz):
            return adsk.core.Point3D.create(xyz[0] * CM, xyz[1] * CM, xyz[2] * CM)

        def nearest(curve, target):
            a, b = curve.startSketchPoint, curve.endSketchPoint
            return a if a.geometry.distanceTo(target) <= b.geometry.distanceTo(target) else b

        def draw_path(sk, path, to3d):
            sp = lambda uv: sk.modelToSketchSpace(P3(to3d(uv)))
            curves, prev = [], path["start"]
            for sg in path["segs"]:
                if sg[0] == "L":
                    c = sk.sketchCurves.sketchLines.addByTwoPoints(sp(prev), sp(sg[1]))
                else:
                    c = sk.sketchCurves.sketchArcs.addByThreePoints(sp(prev), sp(sg[1]), sp(sg[2]))
                curves.append((c, sp(sg[-1])))
                prev = sg[-1]
            for i in range(len(curves)):          # join the ends
                c1, end1 = curves[i]
                c2, _ = curves[(i + 1) % len(curves)]
                try:
                    a, b = nearest(c1, end1), nearest(c2, end1)
                    if a != b:
                        sk.geometricConstraints.addCoincident(a, b)
                except Exception:
                    pass

        def draw(sk, shapes, to3d):
            holes = []
            for sh in shapes:
                draw_path(sk, sh["outer"], to3d)
                for hp in sh["holes"]:
                    draw_path(sk, hp, to3d)
                    holes.append(area(hp) * CM * CM)
            return holes

        def name_body(key, b):
            bodies[key] = b
            b.name = BODY_NAMES.get(key, key)

        def extrude(sk, holes, op, name, distance, start, axis, body):
            coll = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                pr = sk.profiles.item(i)
                a = pr.areaProperties(adsk.fusion.CalculationAccuracy.LowCalculationAccuracy).area
                if any(abs(a - h) < 0.01 * h for h in holes):
                    continue                       # the inside of a hole
                coll.add(pr)
            n = sk.xDirection.crossProduct(sk.yDirection)
            sign = 1 if (n.x * axis[0] + n.y * axis[1] + n.z * axis[2]) > 0 else -1
            inp = feats.extrudeFeatures.createInput(coll, OPS[op])
            if start:
                inp.startExtent = adsk.fusion.OffsetStartDefinition.create(
                    V.createByString(start if sign > 0 else f"-({start})"))
            direction = (adsk.fusion.ExtentDirections.PositiveExtentDirection if sign > 0
                         else adsk.fusion.ExtentDirections.NegativeExtentDirection)
            inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(V.createByString(distance)), direction)
            if op != "new" and body in bodies:
                inp.participantBodies = [bodies[body]]
            feat = feats.extrudeFeatures.add(inp)
            feat.name = name
            if op == "new":
                name_body(body, feat.bodies.item(0))
            return feat

        def find(point, kind, body):
            hits = comp.findBRepUsingPoint(P3(point), kind, 0.01, False)
            return [hits.item(i) for i in range(hits.count) if hits.item(i).body == body]

        def fillet(st):
            body = bodies[st["body"]]
            edges = adsk.core.ObjectCollection.create()
            seen = set()

            def add(e):
                k = e.tempId
                if k not in seen:
                    seen.add(k)
                    edges.add(e)

            for q in st.get("edges", []):
                found = find(q, BT.BRepEdgeEntityType, body)
                if found:                  # an edge already rounded by an earlier tangent chain is gone
                    add(found[0])
            for q in st.get("faces", []):
                found = find(q, BT.BRepFaceEntityType, body)
                if not found:
                    raise RuntimeError(f"no face at {q}")
                for i in range(found[0].edges.count):
                    add(found[0].edges.item(i))
            if edges.count == 0:
                return                     # nothing left to round
            inp = feats.filletFeatures.createInput()
            radius = V.createByString(st["r"][0])
            try:
                inp.edgeSetInputs.addConstantRadiusEdgeSet(edges, radius, True)
            except Exception:
                inp.addConstantRadiusEdgeSet(edges, radius, True)
            feat = feats.filletFeatures.add(inp)
            feat.name = st["name"].split(" ", 1)[1]

        def combine(target, tool, how, name):
            tools = adsk.core.ObjectCollection.create()
            tools.add(bodies[tool])
            inp = feats.combineFeatures.createInput(bodies[target], tools)
            inp.operation = OPS[how]
            inp.isKeepToolBodies = False
            feat = feats.combineFeatures.add(inp)
            feat.name = name
            bodies.pop(tool, None)

        planes = {"XY": comp.xYConstructionPlane, "YZ": comp.yZConstructionPlane, "XZ": comp.xZConstructionPlane}

        def add_logo(st_name):
            cx, f, cz, h = logo_place(p)
            found = find((cx, f, cz), BT.BRepFaceEntityType, bodies["clip"])
            sk = comp.sketches.addWithoutEdges(found[0])
            sk.name = st_name
            holes = draw(sk, logo_shapes(h), lambda uv: (cx + uv[0], f, cz + uv[1]))
            extrude(sk, holes, "cut", "Logo inlay", "logoDepth", None, (0, 1, 0), "clip")
            extrude(sk, holes, "new", "VEXO logo", "logoDepth", None, (0, 1, 0), "logo")
            try:
                bodies["logo"].appearance = design.appearances.itemByName("Paint - Enamel Glossy (White)")
            except Exception:
                pass

        def add_thread(st):
            cx, cy = st["center"]
            hits = find((cx + st["radius"], cy, st["z0"] + st["length"] / 2), BT.BRepFaceEntityType,
                        bodies[st["body"]])
            if not hits:
                raise RuntimeError("cylinder face not found")
            tf = feats.threadFeatures
            designation = f"M{p['thread_d']:g}x{p['pitch']:g}"
            info = tf.createThreadInfo(st["internal"], "ISO Metric profile", designation,
                                       "6H" if st["internal"] else "6g")
            try:
                ti = tf.createInput(hits[0], info)
            except Exception:
                coll = adsk.core.ObjectCollection.create()
                coll.add(hits[0])
                ti = tf.createInput(coll, info)
            ti.isFullLength = True
            ti.isModeled = True
            feat = tf.add(ti)
            feat.name = st["name"].split(" ", 1)[1]

        for st in STEPS(p):
            try:
                op = st["op"]
                if op == "logo":
                    add_logo(st["name"])
                elif op == "thread":
                    add_thread(st)
                elif op == "fillet":
                    fillet(st)
                    if st.get("combine"):
                        combine(st["combine"], st["body"], "join", "Join " + BODY_NAMES[st["body"]].lower())
                elif op == "combine":
                    combine(st["body"], st["tool"], st["how"], st["name"].split(" ", 1)[1])
                else:
                    sk = comp.sketches.add(planes[st["plane"]])
                    sk.name = st["name"]
                    holes = draw(sk, st["shapes"], TO3D[st["plane"]])
                    start = st.get("start")
                    extrude(sk, holes, op, st["name"].split(" ", 1)[1], st["dist"][0],
                            start[0] if start else None, AXES[st["plane"]], st["body"])
            except Exception as e:
                warnings.append(f"{st['name']}: {e}")

        app.activeViewport.fit()
        msg = ("VEXO desk clip built step by step (see the timeline).\n"
               "Modify > Change Parameters to edit the sizes.\n"
               "File > Save to keep it as a Fusion design.")
        if warnings:
            msg += "\n\nThese steps had a problem (send me this message):\n- " + "\n- ".join(warnings)
        ui.messageBox(msg)
    except Exception:
        ui.messageBox("VEXO script failed:\n" + traceback.format_exc())
