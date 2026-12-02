"""VEXO desk clip: phone / iPad stand, pen organizer and bag hook in ONE piece.

Run it in Fusion: Utilities > Add-Ins > Scripts and Add-Ins > the + button >
"Script or add-in from my computer", choose this file's folder, then Run.
Start from an empty design (File > New Design).

The timeline gets one named sketch and one feature per step:
   1 Base plate      2 Device stand     3 Brace           4 Cable notch
   5 Pen cup         6 Pen pockets      7 Desk clamp      8 Bag hook
   9 Screw hole     10 Nut trap        11 VEXO logo (front)
  12 VEXO logo (clamp)
Double-click any step to see or edit it.

Model axes: X = left to right, Y = toward the back of the desk, Z = up.
The desk top is Z = 0 and the desk's front edge is Y = 0.

User Parameters (Modify > Change Parameters) drive the extrusions:
  baseT, standW, braceW, cupH, clampX0, clampW, hookW, nutDepth, logoDepth
The sketch outlines (stand and brace profiles, clamp C-shape, hook, pockets, logo) are
drawn to fit the starting values in PARAMS below. To change those shapes,
edit the sketch, or change PARAMS and run the script again in a new design.

The VEXO logo is drawn as sketch geometry (not a font), so it looks the same
in Fusion, the STEP and the STL.

All sizes are millimetres.
"""
import math

PARAMS = {
    # overall
    "width": 150.0,          # left to right
    "front_y": -12.0,        # front face (in front of the desk edge)
    "back_y": 70.0,          # back edge on the desk
    "base_t": 6.0,           # base plate on the desk
    "corner_r": 10.0,        # rounded corners on the right side
    # device stand (phone and iPad)
    "stand_w": 88.0,         # width of the stand, from the left side
    "lip_h": 12.0,           # front lip above the ledge
    "lip_t": 8.0,            # front lip thickness
    "device_gap": 14.0,      # room for the device in a case (iPad / phone)
    "rest_angle": 70.0,      # back rest angle from the desk
    "rest_len": 82.0,        # back rest length
    "rest_t": 6.0,           # back rest thickness
    "brace_foot_y": 62.0,    # where the brace meets the base
    "brace_w": 36.0,         # width of the centre brace behind the back rest
    "brace_wall": 7.0,       # wall left around the cut-out in the brace
    "notch_w": 22.0,         # charging cable notch in the lip
    # pen cup
    "cup_h": 68.0,
    "cup_wall": 4.0,
    "cup_divider_y": 26.0,   # front pocket / back pockets split
    "pocket_r": 4.0,
    # desk clamp
    "clamp_x0": 40.0,
    "clamp_w": 70.0,
    "desk_max": 45.0,        # thickest desk it fits
    "jaw_t": 16.0,           # lower jaw thickness
    "jaw_len": 48.0,         # lower jaw reach under the desk
    "gusset": 6.0,           # chamfer in the inside corner of the C
    "screw_y": 30.0,         # M10 clamp screw position
    "screw_d": 10.5,
    "nut_af": 17.2,          # M10 nut across flats + clearance
    "nut_depth": 8.0,
    # bag hook
    "hook_w": 34.0,
    "hook_reach": 40.0,      # from the clamp face to the inside of the tip
    "hook_t": 14.0,          # arm thickness (vertical)
    "hook_tip_t": 12.0,
    "hook_tip_h": 17.0,      # tip rises this much above the arm
    # logo
    "logo_cup_h": 10.0,
    "logo_cup_z": 42.0,
    "logo_clamp_h": 14.0,
    "logo_clamp_z": -20.0,
    "logo_depth": 1.2,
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


# ---------------------------------------------------------------- the parts

def _rest_points(p=PARAMS):
    f, bt = p["front_y"], p["base_t"]
    a = math.radians(p["rest_angle"])
    u, n = (math.cos(a), math.sin(a)), (math.sin(a), -math.cos(a))
    p1 = (f + p["lip_t"] + p["device_gap"], bt)
    p2 = (p1[0] + p["rest_len"] * u[0], p1[1] + p["rest_len"] * u[1])
    p3 = (p2[0] + p["rest_t"] * n[0], p2[1] + p["rest_t"] * n[1])
    s = (p3[1] - bt) / math.sin(a)
    q = (p3[0] - s * u[0], bt)                 # back face of the rest meets the base
    return p1, p2, p3, q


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


def stand_profile(p=PARAMS):
    """Side profile (Y, Z) of the front lip, ledge and back rest (rounded tops)."""
    f, bt = p["front_y"], p["base_t"]
    lip_back = f + p["lip_t"]
    top = bt + p["lip_h"]
    rl = p["lip_t"] / 2
    p1, p2, p3, q = _rest_points(p)
    a = math.radians(p["rest_angle"])
    u = (math.cos(a), math.sin(a))
    mid_rest = ((p2[0] + p3[0]) / 2 + u[0] * p["rest_t"] / 2, (p2[1] + p3[1]) / 2 + u[1] * p["rest_t"] / 2)
    return shape({"start": (f, 0.0), "segs": [
        ("L", (f, top - rl)), ("A", (f + rl, top), (lip_back, top - rl)),
        ("L", (lip_back, bt)), ("L", p1), ("L", p2), ("A", mid_rest, p3),
        ("L", q), ("L", (q[0], 0.0)), ("L", (f, 0.0))]})


def brace_profile(p=PARAMS):
    """Side profile (Y, Z) of the brace behind the back rest, with a cut-out."""
    bt = p["base_t"]
    _, _, p3, q = _rest_points(p)
    foot = (p["brace_foot_y"], bt)
    tri = [q, foot, p3]
    la, lb, lc = math.dist(tri[1], tri[2]), math.dist(tri[0], tri[2]), math.dist(tri[0], tri[1])
    per = la + lb + lc
    inc = ((la * tri[0][0] + lb * tri[1][0] + lc * tri[2][0]) / per,
           (la * tri[0][1] + lb * tri[1][1] + lc * tri[2][1]) / per)
    ar = abs((tri[1][0] - tri[0][0]) * (tri[2][1] - tri[0][1]) - (tri[2][0] - tri[0][0]) * (tri[1][1] - tri[0][1])) / 2
    r = 2 * ar / per
    k = (r - p["brace_wall"]) / r
    holes = []
    if k > 0.2:
        holes.append(poly_path([(inc[0] + (x - inc[0]) * k, inc[1] + (y - inc[1]) * k) for x, y in tri]))
    return shape(poly_path(tri), holes)


def base_shape(p=PARAMS):
    r = p["corner_r"]
    return shape(rrect_path(0, p["front_y"], p["width"], p["back_y"], (0, r, r, 0)))


def notch_shape(p=PARAMS):
    c, w = p["stand_w"] / 2, p["notch_w"]
    return shape(poly_path([(c - w / 2, p["front_y"] - 1), (c + w / 2, p["front_y"] - 1),
                            (c + w / 2, p["front_y"] + p["lip_t"] + 1), (c - w / 2, p["front_y"] + p["lip_t"] + 1)]))


def cup_shape(p=PARAMS):
    r = p["corner_r"]
    return shape(rrect_path(p["stand_w"], p["front_y"], p["width"], p["back_y"], (0, r, r, 0)))


def pocket_shapes(p=PARAMS):
    w, r = p["cup_wall"], p["pocket_r"]
    x0, x1 = p["stand_w"] + w, p["width"] - w
    y0, y1, yd = p["front_y"] + w, p["back_y"] - w, p["cup_divider_y"]
    xm = (x0 + x1) / 2
    return [shape(rrect_path(x0, y0, x1, yd - w / 2, (r,) * 4)),
            shape(rrect_path(x0, yd + w / 2, xm - w / 2, y1, (r,) * 4)),
            shape(rrect_path(xm + w / 2, yd + w / 2, x1, y1, (r,) * 4))]


def clamp_profile(p=PARAMS):
    """C-shape side profile (Y, Z): front wall in front of the desk edge, lower jaw under it."""
    f, d, j, g = p["front_y"], p["desk_max"], p["jaw_t"], p["gusset"]
    pts = [(f, 0.0), (0.0, 0.0), (0.0, -d + g), (g, -d), (p["jaw_len"], -d),
           (p["jaw_len"], -d - j), (f, -d - j)]
    return shape(rounded_poly(pts, [0, 0, 3, 3, 5, 5, 0]))


def hook_profile(p=PARAMS):
    """J-hook side profile (Y, Z) on the front of the clamp, level with the jaw,
    with a round tip and rounded corners so it does not cut into bag straps."""
    f = p["front_y"]
    zb = -p["desk_max"] - p["jaw_t"]
    zt = zb + p["hook_t"]
    yi = f - p["hook_reach"]
    yo = yi - p["hook_tip_t"]
    ztip = zt + p["hook_tip_h"]
    r = p["hook_tip_t"] / 2
    body = rounded_poly([(f, zb), (yo, zb), (yo, ztip - r), (yi, ztip - r), (yi, zt), (f, zt)],
                        [0, 12, 0, 0, 5, 0])
    # replace the flat top of the tip with a half circle
    segs, out = body["segs"], []
    for sg in segs:
        if sg[0] == "L" and abs(sg[1][0] - yi) < 1e-9 and abs(sg[1][1] - (ztip - r)) < 1e-9:
            out.append(("A", (yi - r, ztip), sg[1]))
        else:
            out.append(sg)
    return shape({"start": body["start"], "segs": out})


def screw_center(p=PARAMS):
    return (p["clamp_x0"] + p["clamp_w"] / 2, p["screw_y"])


def screw_shape(p=PARAMS):
    cx, cy = screw_center(p)
    r = p["screw_d"] / 2
    return shape({"start": (cx + r, cy), "segs": [("A", (cx, cy + r), (cx - r, cy)),
                                                  ("A", (cx, cy - r), (cx + r, cy))]})


def nut_shape(p=PARAMS):
    cx, cy = screw_center(p)
    R = p["nut_af"] / math.sqrt(3)
    return shape(poly_path([(cx + R * math.cos(math.radians(30 + 60 * i)),
                             cy + R * math.sin(math.radians(30 + 60 * i))) for i in range(6)]))


def logo_places(p=PARAMS):
    """(name, centre X, centre Z, letter height) for each logo on the front face."""
    return [("11 VEXO logo (front)", (p["stand_w"] + p["width"]) / 2, p["logo_cup_z"], p["logo_cup_h"]),
            ("12 VEXO logo (clamp)", p["clamp_x0"] + p["clamp_w"] / 2, p["logo_clamp_z"], p["logo_clamp_h"])]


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
        NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
        CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
        p = PARAMS
        comp = design.rootComponent
        ext = comp.features.extrudeFeatures
        state = {"body": None}

        # 0. User parameters
        user = design.userParameters
        for name, val, note in [
            ("baseT", p["base_t"], "Base plate thickness"),
            ("standW", p["stand_w"], "Device stand width"),
            ("braceW", p["brace_w"], "Brace width behind the back rest"),
            ("cupH", p["cup_h"], "Pen cup height"),
            ("clampX0", p["clamp_x0"], "Clamp distance from the left side"),
            ("clampW", p["clamp_w"], "Clamp width"),
            ("hookW", p["hook_w"], "Bag hook width"),
            ("nutDepth", p["nut_depth"], "M10 nut pocket depth"),
            ("logoDepth", p["logo_depth"], "How far the logo stands out"),
        ]:
            expr = f"{val} mm"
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

        def extrude(sk, holes, op, name, distance, start=None, axis=None):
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
            if state["body"] and op != NEW:
                inp.participantBodies = [state["body"]]
            feat = ext.add(inp)
            feat.name = name
            if op == NEW:
                state["body"] = feat.bodies.item(0)
                state["body"].name = "VEXO Desk Clip"
            return feat

        XY, YZ = comp.xYConstructionPlane, comp.yZConstructionPlane
        on_xy = lambda uv: (uv[0], uv[1], 0.0)
        on_yz = lambda uv: (0.0, uv[0], uv[1])
        X_AXIS = (1, 0, 0)

        def step(name, plane, shapes, to3d, op, distance, start=None, axis=None):
            try:
                sk, holes = sketch(name, plane, shapes, to3d)
                extrude(sk, holes, op, name[name.index(" ") + 1:], distance, start, axis)
            except Exception as e:
                warnings.append(f"{name}: {e}")

        step("1 Base plate", XY, [base_shape(p)], on_xy, NEW, "baseT")
        step("2 Device stand", YZ, [stand_profile(p)], on_yz, JOIN, "standW", axis=X_AXIS)
        step("3 Brace", YZ, [brace_profile(p)], on_yz, JOIN, "braceW",
             start="(standW - braceW) / 2", axis=X_AXIS)
        step("4 Cable notch", XY, [notch_shape(p)], on_xy, CUT, f"{p['lip_h'] + 1} mm", start="baseT")
        step("5 Pen cup", XY, [cup_shape(p)], on_xy, JOIN, "cupH")
        step("6 Pen pockets", XY, pocket_shapes(p), on_xy, CUT, "cupH", start="baseT")
        step("7 Desk clamp", YZ, [clamp_profile(p)], on_yz, JOIN, "clampW", start="clampX0", axis=X_AXIS)
        step("8 Bag hook", YZ, [hook_profile(p)], on_yz, JOIN, "hookW",
             start="clampX0 + (clampW - hookW) / 2", axis=X_AXIS)
        jaw_bottom = f"-({p['desk_max'] + p['jaw_t']} mm)"
        step("9 Screw hole", XY, [screw_shape(p)], on_xy, CUT, f"{p['jaw_t']} mm", start=jaw_bottom)
        step("10 Nut trap", XY, [nut_shape(p)], on_xy, CUT, "nutDepth", start=jaw_bottom)

        # 10-11. Logo: sketched on the front face, standing out by logoDepth
        f = p["front_y"]
        for name, cx, cz, h in logo_places(p):
            try:
                hits = comp.findBRepUsingPoint(P3((cx, f, cz)),
                                               adsk.fusion.BRepEntityTypes.BRepFaceEntityType, 0.01, True)
                face = hits.item(0)
                sk = comp.sketches.addWithoutEdges(face)
                sk.name = name
                to3d = lambda uv, cx=cx, cz=cz: (cx + uv[0], f, cz + uv[1])
                holes = []
                for sh in logo_shapes(h):
                    draw_path(sk, sh["outer"], to3d)
                    for hp in sh["holes"]:
                        draw_path(sk, hp, to3d)
                        holes.append(area(hp) * CM * CM)
                extrude(sk, holes, JOIN, name[name.index(" ") + 1:], "logoDepth", axis=(0, -1, 0))
            except Exception as e:
                warnings.append(f"{name}: {e}")

        app.activeViewport.fit()
        msg = ("VEXO desk clip built in 12 steps (see the timeline).\n"
               "Modify > Change Parameters to edit the sizes.")
        if warnings:
            msg += "\n\nThese steps had a problem (send me this message):\n- " + "\n- ".join(warnings)
        ui.messageBox(msg)
    except Exception:
        ui.messageBox("VEXO script failed:\n" + traceback.format_exc())
