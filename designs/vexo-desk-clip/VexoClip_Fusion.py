"""VEXO desk clip (v2, matches the client's product images): one printed piece.

  * a rounded tray that sits on the desk and overhangs its front edge
  * a phone / iPad stand on the left shelf: front lip, ledge and a sloped back
    rest with a rounded top (no slot)
  * a tall, curved divider fin and a pen cup on the right (with a divider)
  * a clamp block under the front; a printed M20 screw with a knob comes up
    from below through a printed nut (in a pocket on top of the jaw) and
    presses a pad against the underside of the desk
  * a round J-hook under the clamp for a bag
  * the VEXO logo standing out on the front of the pen cup

Run it in Fusion: File > New Design, then Utilities > Add-Ins > Scripts and
Add-Ins > the + button > "Script or add-in from my computer", choose this
file's folder, select VexoClip_Fusion and click Run.

The timeline gets one named sketch and one extrude per step (see STEPS):
   1 Tray            2 Pen cup          3 Pen pocket       4 Divider fin
   5 Pen divider     6 Phone stand      7 Cable notch      8 Desk clamp
   9 Bag hook       10 Nut pocket      11 Screw hole      12 VEXO logo
  13 Nut            14 Nut bore        15 Nut thread      16 Knob
  17 Screw shaft    18 Screw thread    19 Pad pin         20 Pad
  21 Pad socket
Bodies: VEXO Desk Clip, Clamp Nut, Clamp Screw, Pressure Pad.

Fusion's modeled threads are drawn to the ISO size (6H / 6g). The STL files
from generate.py add 0.25 mm extra clearance per thread for 3D printing; if you
export from Fusion instead and the screw is tight, scale the nut by 101%.

Axes: X left to right, Y toward the back of the desk, Z up.
The desk top is Z = 0 and its front edge is Y = 0.

User Parameters (Modify > Change Parameters) drive every extrude distance and
offset: trayH, cupH, floorT, finT, penX0, dividerH, standX0, standW, clampX0,
clampW, hookW, nutH, knobH, shaftLen, padH, logoDepth. The outlines inside the sketches are drawn
to fit the starting values in PARAMS; edit a sketch to change its shape, or
change PARAMS and run the script again in a new design.

The logo is drawn as lines and arcs (not a font), so Fusion, the STEP and
the STL all show the same logo.

All sizes are millimetres.
"""
import math

PARAMS = {
    # tray
    "width": 140.0,
    "front_y": -20.0,        # tray front, in front of the desk edge
    "back_y": 62.0,
    "corner_r": 14.0,
    "tray_h": 18.0,          # phone shelf height (top of the tray)
    "floor_t": 4.0,          # pen cup floor
    # pen cup and fin
    "pen_x0": 78.0,          # pen cup starts here (right of the fin)
    "fin_t": 8.0,            # divider fin thickness
    "fin_h": 54.0,           # fin height at the back
    "cup_h": 40.0,
    "cup_wall": 3.5,
    "divider_y": 22.0,       # pen divider position (front / back pockets)
    "divider_t": 3.0,
    "divider_h": 28.0,
    # phone / iPad stand on the shelf
    "stand_x0": 10.0,        # stand starts here from the left side
    "stand_w": 52.0,         # stand width
    "lip_h": 7.0,            # front lip above the shelf
    "lip_t": 6.0,
    "ledge": 13.0,           # room for the device (with a case) between lip and rest
    "rest_angle": 72.0,      # back rest angle from the shelf
    "rest_len": 48.0,        # length of the sloped front face
    "rest_t": 7.0,           # thickness at the top
    "rest_foot_y": 30.0,     # where the back of the rest meets the shelf
    "notch_x0": 31.0,        # charging cable notch in the lip
    "notch_w": 10.0,
    # clamp
    "clamp_x0": 34.0,
    "clamp_w": 56.0,
    "spine_front_y": -16.0,  # front of the clamp block (set back from the tray)
    "desk_max": 50.0,        # gap between the tray and the jaw
    "jaw_t": 18.0,
    "jaw_len": 50.0,
    "gusset": 5.0,
    "screw_y": 28.0,
    # printed clamp screw (M20 x 2.5, coarse enough to print well)
    "thread_d": 20.0,
    "pitch": 2.5,
    "thread_clear": 0.25,    # radial clearance on each printed thread
    "hole_d": 21.0,          # plain hole through the jaw floor
    "nut_af": 30.0,          # printed nut, across flats
    "nut_h": 12.0,
    "pocket_clear": 0.3,     # nut pocket clearance
    "knob_d": 44.0,
    "knob_h": 14.0,
    "shaft_len": 55.0,
    "pin_d": 8.0,            # pin on the screw tip that holds the pad
    "pin_h": 5.0,
    "pad_d": 30.0,
    "pad_h": 6.0,
    "demo_desk": 30.0,       # desk thickness the screw is shown at
    # hook
    "hook_w": 24.0,
    "hook_stroke": 13.0,
    "hook_inner_r": 12.0,
    "hook_top_z": -48.0,     # where the hook stem starts inside the clamp
    "hook_bend_z": -74.0,    # centre of the bend
    "hook_tip_z": -60.0,     # tip height (before its round cap)
    # logo
    "logo_h": 9.0,
    "logo_z": 21.0,
    "logo_depth": 0.8,
}


# ---------------------------------------------------------------- 2D paths
# A path is {"start": (x, y), "segs": [("L", end) | ("A", mid, end), ...]},
# closed (the last segment ends at start). A shape is {"outer": path,
# "holes": [path, ...]}.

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


# ---------------------------------------------------------------- the parts

def tray_shape(p=PARAMS):
    r = p["corner_r"]
    return shape(rrect_path(0, p["front_y"], p["width"], p["back_y"], (r,) * 4))


def cup_shape(p=PARAMS):
    r = p["corner_r"]
    return shape(rrect_path(p["pen_x0"], p["front_y"], p["width"], p["back_y"], (0, r, r, 0)))


def pocket_shape(p=PARAMS):
    w, r = p["cup_wall"], p["corner_r"] - p["cup_wall"]
    return shape(rrect_path(p["pen_x0"], p["front_y"] + w, p["width"] - w, p["back_y"] - w, (2, r, r, 2)))


def fin_profile(p=PARAMS):
    """Side profile (Y, Z) of the divider fin: tall at the back, sweeping down to the front."""
    f, b = p["front_y"], p["back_y"]
    pts = [(f, 0.0), (b, 0.0), (b, p["fin_h"]), (f + 30.0, p["fin_h"]), (f, p["cup_h"])]
    return shape(rounded_poly(pts, [0, 0, 10, 25, 6]))


def divider_shape(p=PARAMS):
    y, t = p["divider_y"], p["divider_t"]
    return shape(poly_path([(p["pen_x0"], y), (p["width"] - 1, y), (p["width"] - 1, y + t), (p["pen_x0"], y + t)]))


def stand_profile(p=PARAMS):
    """Side profile (Y, Z) of the phone stand on the shelf: rounded front lip,
    ledge, and a sloped back rest with a rounded top and a sloping back."""
    f, top = p["front_y"], p["tray_h"]
    lip_back = f + p["lip_t"]
    rl = p["lip_t"] / 2
    a = math.radians(p["rest_angle"])
    u, n = (math.cos(a), math.sin(a)), (math.sin(a), -math.cos(a))
    p1 = (lip_back + p["ledge"], top)
    p2 = (p1[0] + p["rest_len"] * u[0], p1[1] + p["rest_len"] * u[1])
    p3 = (p2[0] + p["rest_t"] * n[0], p2[1] + p["rest_t"] * n[1])
    cap = ((p2[0] + p3[0]) / 2 + u[0] * p["rest_t"] / 2, (p2[1] + p3[1]) / 2 + u[1] * p["rest_t"] / 2)
    foot = (p["rest_foot_y"], top)
    return shape({"start": (f, top - 1.0), "segs": [
        ("L", (f, top + p["lip_h"] - rl)), ("A", (f + rl, top + p["lip_h"]), (lip_back, top + p["lip_h"] - rl)),
        ("L", (lip_back, top)), ("L", p1), ("L", p2), ("A", cap, p3),
        ("L", foot), ("L", (foot[0], top - 1.0)), ("L", (f, top - 1.0))]})


def notch_shape(p=PARAMS):
    """Cable notch through the front lip (XY)."""
    x0, w, f = p["notch_x0"], p["notch_w"], p["front_y"]
    return shape(poly_path([(x0, f - 1), (x0 + w, f - 1), (x0 + w, f + p["lip_t"] + 1), (x0, f + p["lip_t"] + 1)]))


def clamp_profile(p=PARAMS):
    """C-shaped clamp block (Y, Z): front spine in front of the desk edge, jaw under the desk."""
    f, d, j, g = p["spine_front_y"], p["desk_max"], p["jaw_t"], p["gusset"]
    pts = [(f, 0.0), (0.0, 0.0), (0.0, -d + g), (g, -d), (p["jaw_len"], -d),
           (p["jaw_len"], -d - j), (f, -d - j)]
    return shape(rounded_poly(pts, [0, 0, 3, 3, 6, 6, 10]))


def hook_profile(p=PARAMS):
    """Round J-hook (Y, Z) hanging from the front of the clamp."""
    f, s, ri = p["spine_front_y"], p["hook_stroke"], p["hook_inner_r"]
    ro = ri + s
    yc, zc = f - ri, p["hook_bend_z"]
    zt, ztip = p["hook_top_z"], p["hook_tip_z"]
    back = f + s
    return shape({"start": (back, zt), "segs": [
        ("L", (back, zc)),
        ("A", (yc, zc - ro), (yc - ro, zc)),          # outside of the bend
        ("L", (yc - ro, ztip)),
        ("A", (yc - ro + s / 2, ztip + s / 2), (yc - ri, ztip)),   # round tip
        ("L", (yc - ri, zc)),
        ("A", (yc, zc - ri), (f, zc)),                 # inside of the bend
        ("L", (f, zt)),
        ("L", (back, zt))]})


def screw_center(p=PARAMS):
    return (p["clamp_x0"] + p["clamp_w"] / 2, p["screw_y"])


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


def screw_levels(p=PARAMS):
    """Z positions of the clamp parts, shown on a demo_desk thick desk."""
    jaw_top = -p["desk_max"]
    jaw_bottom = jaw_top - p["jaw_t"]
    shaft_top = -p["demo_desk"] - p["pad_h"]
    shaft_bottom = shaft_top - p["shaft_len"]
    return dict(jaw_top=jaw_top, jaw_bottom=jaw_bottom, nut_bottom=jaw_top - p["nut_h"],
                shaft_top=shaft_top, shaft_bottom=shaft_bottom, knob_bottom=shaft_bottom - p["knob_h"])


def logo_place(p=PARAMS):
    """Centre X, Z and letter height of the logo on the front of the pen cup."""
    return (p["pen_x0"] + p["width"]) / 2, p["logo_z"], p["logo_h"]


USER_PARAMS = [  # (Fusion name, PARAMS key, note)
    ("trayH", "tray_h", "Phone shelf / tray height"),
    ("cupH", "cup_h", "Pen cup height"),
    ("floorT", "floor_t", "Pen cup floor thickness"),
    ("finT", "fin_t", "Divider fin thickness"),
    ("penX0", "pen_x0", "Pen cup start from the left side"),
    ("dividerH", "divider_h", "Pen divider height"),
    ("standX0", "stand_x0", "Phone stand start from the left side"),
    ("standW", "stand_w", "Phone stand width"),
    ("clampX0", "clamp_x0", "Clamp distance from the left side"),
    ("clampW", "clamp_w", "Clamp width"),
    ("hookW", "hook_w", "Bag hook width"),
    ("nutH", "nut_h", "Printed nut height (and its pocket depth)"),
    ("knobH", "knob_h", "Screw knob height"),
    ("shaftLen", "shaft_len", "Clamp screw length"),
    ("padH", "pad_h", "Pressure pad thickness"),
    ("logoDepth", "logo_depth", "How far the logo stands out"),
]


BODY_NAMES = {"clip": "VEXO Desk Clip", "nut": "Clamp Nut", "screw": "Clamp Screw", "pad": "Pressure Pad"}


def STEPS(p=PARAMS):
    """Build order. plane: XY (extrude up Z) or YZ (extrude along +X).
    op: new / join / cut on the named body, "thread" (modeled ISO thread on a
    cylinder) or "logo" (the VEXO logo on the front face).
    dist / start: (Fusion expression, value in mm)."""
    z = screw_levels(p)
    sc = screw_center(p)
    bore_r = p["thread_d"] / 2 - 0.6134 * p["pitch"] + p["thread_clear"]   # tap-drill size
    hook_x0 = p["clamp_x0"] + (p["clamp_w"] - p["hook_w"]) / 2
    return [
        dict(name="1 Tray", body="clip", plane="XY", shapes=[tray_shape(p)], op="new", dist=("trayH", p["tray_h"])),
        dict(name="2 Pen cup", body="clip", plane="XY", shapes=[cup_shape(p)], op="join", dist=("cupH", p["cup_h"])),
        dict(name="3 Pen pocket", body="clip", plane="XY", shapes=[pocket_shape(p)], op="cut",
             dist=("cupH", p["cup_h"]), start=("floorT", p["floor_t"])),
        dict(name="4 Divider fin", body="clip", plane="YZ", shapes=[fin_profile(p)], op="join",
             dist=("finT", p["fin_t"]), start=("penX0 - finT", p["pen_x0"] - p["fin_t"])),
        dict(name="5 Pen divider", body="clip", plane="XY", shapes=[divider_shape(p)], op="join",
             dist=("dividerH", p["divider_h"])),
        dict(name="6 Phone stand", body="clip", plane="YZ", shapes=[stand_profile(p)], op="join",
             dist=("standW", p["stand_w"]), start=("standX0", p["stand_x0"])),
        dict(name="7 Cable notch", body="clip", plane="XY", shapes=[notch_shape(p)], op="cut",
             dist=(f"{p['lip_h'] + 1} mm", p["lip_h"] + 1), start=("trayH", p["tray_h"])),
        dict(name="8 Desk clamp", body="clip", plane="YZ", shapes=[clamp_profile(p)], op="join",
             dist=("clampW", p["clamp_w"]), start=("clampX0", p["clamp_x0"])),
        dict(name="9 Bag hook", body="clip", plane="YZ", shapes=[hook_profile(p)], op="join",
             dist=("hookW", p["hook_w"]), start=("clampX0 + (clampW - hookW) / 2", hook_x0)),
        dict(name="10 Nut pocket", plane="XY", op="cut", body="clip",
             shapes=[hex_shape(sc, p["nut_af"] + 2 * p["pocket_clear"])],
             dist=("nutH + 1 mm", p["nut_h"] + 1), start=(f"{z['nut_bottom']} mm", z["nut_bottom"])),
        dict(name="11 Screw hole", plane="XY", op="cut", body="clip", shapes=[circle_shape(sc, p["hole_d"] / 2)],
             dist=(f"{p['jaw_t']} mm", p["jaw_t"]), start=(f"{z['jaw_bottom']} mm", z["jaw_bottom"])),
        dict(name="12 VEXO logo", op="logo", body="clip"),
        # ---- printed clamp screw set (separate bodies)
        dict(name="13 Nut", plane="XY", op="new", body="nut", shapes=[hex_shape(sc, p["nut_af"])],
             dist=("nutH", p["nut_h"]), start=(f"{z['nut_bottom']} mm", z["nut_bottom"])),
        dict(name="14 Nut bore", plane="XY", op="cut", body="nut", shapes=[circle_shape(sc, bore_r)],
             dist=("nutH", p["nut_h"]), start=(f"{z['nut_bottom']} mm", z["nut_bottom"])),
        dict(name="15 Nut thread", op="thread", body="nut", internal=True, center=sc, radius=bore_r,
             z0=z["nut_bottom"], length=p["nut_h"]),
        dict(name="16 Knob", plane="XY", op="new", body="screw", shapes=[knob_shape(sc, p["knob_d"])],
             dist=("knobH", p["knob_h"]), start=(f"{z['knob_bottom']} mm", z["knob_bottom"])),
        dict(name="17 Screw shaft", plane="XY", op="join", body="screw",
             shapes=[circle_shape(sc, p["thread_d"] / 2)],
             dist=("shaftLen", p["shaft_len"]), start=(f"{z['shaft_bottom']} mm", z["shaft_bottom"])),
        dict(name="18 Screw thread", op="thread", body="screw", internal=False, center=sc,
             radius=p["thread_d"] / 2, z0=z["shaft_bottom"], length=p["shaft_len"]),
        dict(name="19 Pad pin", plane="XY", op="join", body="screw", shapes=[circle_shape(sc, p["pin_d"] / 2)],
             dist=(f"{p['pin_h']} mm", p["pin_h"]), start=(f"{z['shaft_top']} mm", z["shaft_top"])),
        dict(name="20 Pad", plane="XY", op="new", body="pad", shapes=[circle_shape(sc, p["pad_d"] / 2)],
             dist=("padH", p["pad_h"]), start=(f"{z['shaft_top']} mm", z["shaft_top"])),
        dict(name="21 Pad socket", plane="XY", op="cut", body="pad",
             shapes=[circle_shape(sc, p["pin_d"] / 2 + 0.2)],
             dist=(f"{p['pin_h'] + 0.4} mm", p["pin_h"] + 0.4), start=(f"{z['shaft_top']} mm", z["shaft_top"])),
    ]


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
        OPS = {"new": adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
               "join": adsk.fusion.FeatureOperations.JoinFeatureOperation,
               "cut": adsk.fusion.FeatureOperations.CutFeatureOperation}
        NEW, JOIN = OPS["new"], OPS["join"]
        p = PARAMS
        comp = design.rootComponent
        ext = comp.features.extrudeFeatures
        bodies = {}

        user = design.userParameters
        for name, key, note in USER_PARAMS:
            expr = f"{p[key]} mm"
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
            """Draw a closed path; to3d maps (u, v) mm to model (X, Y, Z) mm."""
            sp = lambda uv: sk.modelToSketchSpace(P3(to3d(uv)))
            curves, prev = [], path["start"]
            for sg in path["segs"]:
                if sg[0] == "L":
                    c = sk.sketchCurves.sketchLines.addByTwoPoints(sp(prev), sp(sg[1]))
                else:
                    c = sk.sketchCurves.sketchArcs.addByThreePoints(sp(prev), sp(sg[1]), sp(sg[2]))
                curves.append((c, sp(prev), sp(sg[-1])))
                prev = sg[-1]
            for i in range(len(curves)):          # join the ends
                c1, _, end1 = curves[i]
                c2, start2, _ = curves[(i + 1) % len(curves)]
                try:
                    a, b = nearest(c1, end1), nearest(c2, start2)
                    if a != b:
                        sk.geometricConstraints.addCoincident(a, b)
                except Exception:
                    pass

        def sketch(name, plane, shapes, to3d):
            sk = comp.sketches.add(plane)
            sk.name = name
            holes = []
            for sh in shapes:
                draw_path(sk, sh["outer"], to3d)
                for hp in sh["holes"]:
                    draw_path(sk, hp, to3d)
                    holes.append(area(hp) * CM * CM)
            return sk, holes
        def extrude(sk, holes, op, name, distance, start=None, axis=None, body="clip"):
            coll = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                pr = sk.profiles.item(i)
                a = pr.areaProperties(adsk.fusion.CalculationAccuracy.LowCalculationAccuracy).area
                if any(abs(a - h) < 0.01 * h for h in holes):
                    continue                       # the inside of a hole
                coll.add(pr)
            sign = 1
            if axis:
                n = sk.xDirection.crossProduct(sk.yDirection)
                sign = 1 if (n.x * axis[0] + n.y * axis[1] + n.z * axis[2]) > 0 else -1
            inp = ext.createInput(coll, op)
            if start:
                inp.startExtent = adsk.fusion.OffsetStartDefinition.create(
                    V.createByString(start if sign > 0 else f"-({start})"))
            direction = (adsk.fusion.ExtentDirections.PositiveExtentDirection if sign > 0
                         else adsk.fusion.ExtentDirections.NegativeExtentDirection)
            inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(V.createByString(distance)), direction)
            if op != NEW and body in bodies:
                inp.participantBodies = [bodies[body]]
            feat = ext.add(inp)
            feat.name = name
            if op == NEW:
                bodies[body] = feat.bodies.item(0)
                bodies[body].name = BODY_NAMES[body]
            return feat

        planes = {"XY": (comp.xYConstructionPlane, lambda uv: (uv[0], uv[1], 0.0), None),
                  "YZ": (comp.yZConstructionPlane, lambda uv: (0.0, uv[0], uv[1]), (1, 0, 0))}

        def add_logo():
            cx, cz, h = logo_place(p)
            f = p["front_y"]
            hits = comp.findBRepUsingPoint(P3((cx, f, cz)),
                                           adsk.fusion.BRepEntityTypes.BRepFaceEntityType, 0.01, True)
            sk = comp.sketches.addWithoutEdges(hits.item(0))
            sk.name = "12 VEXO logo"
            to3d = lambda uv: (cx + uv[0], f, cz + uv[1])
            holes = []
            for sh in logo_shapes(h):
                draw_path(sk, sh["outer"], to3d)
                for hp in sh["holes"]:
                    draw_path(sk, hp, to3d)
                    holes.append(area(hp) * CM * CM)
            extrude(sk, holes, JOIN, "VEXO logo", "logoDepth", axis=(0, -1, 0), body="clip")

        def add_thread(st):
            """Modeled ISO metric thread on the cylinder face of the bore / shaft."""
            cx, cy = st["center"]
            hits = comp.findBRepUsingPoint(P3((cx + st["radius"], cy, st["z0"] + st["length"] / 2)),
                                           adsk.fusion.BRepEntityTypes.BRepFaceEntityType, 0.02, True)
            face = None
            for i in range(hits.count):
                if hits.item(i).body == bodies[st["body"]]:
                    face = hits.item(i)
            if face is None:
                raise RuntimeError("cylinder face not found")
            tf = comp.features.threadFeatures
            designation = f"M{p['thread_d']:g}x{p['pitch']:g}"
            info = tf.createThreadInfo(st["internal"], "ISO Metric profile", designation,
                                       "6H" if st["internal"] else "6g")
            try:
                ti = tf.createInput(face, info)
            except Exception:
                coll = adsk.core.ObjectCollection.create()
                coll.add(face)
                ti = tf.createInput(coll, info)
            ti.isFullLength = True
            ti.isModeled = True
            feat = tf.add(ti)
            feat.name = st["name"].split(" ", 1)[1]

        for st in STEPS(p):
            try:
                if st["op"] == "logo":
                    add_logo()
                elif st["op"] == "thread":
                    add_thread(st)
                else:
                    plane, to3d, axis = planes[st["plane"]]
                    sk, holes = sketch(st["name"], plane, st["shapes"], to3d)
                    start = st.get("start")
                    extrude(sk, holes, OPS[st["op"]], st["name"].split(" ", 1)[1], st["dist"][0],
                            start[0] if start else None, axis, st["body"])
            except Exception as e:
                warnings.append(f"{st['name']}: {e}")

        app.activeViewport.fit()
        msg = ("VEXO desk clip built in 21 steps (clip + printed nut, screw and pad) (see the timeline).\n"
               "Modify > Change Parameters to edit the sizes.\n"
               "File > Export > STL (or 3MF) to print.")
        if warnings:
            msg += "\n\nThese steps had a problem (send me this message):\n- " + "\n- ".join(warnings)
        ui.messageBox(msg)
    except Exception:
        ui.messageBox("VEXO script failed:\n" + traceback.format_exc())
