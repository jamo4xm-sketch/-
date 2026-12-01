"""Phone stand: a Fusion script that builds the model step by step.

Run it in Fusion: Utilities > Add-Ins > Scripts and Add-Ins > the + button >
"Script or add-in from my computer", choose this file's folder, then Run.

The timeline gets one named sketch and one feature per part:
  1 Base > 2 Front lip > 3 Back rest > 4 Brace > 5 Brace cut-out > 6 Cable channel
Double-click any of them to see or edit that step.

Sizes are User Parameters (Modify > Change Parameters):
  depth, wallT, lipH, phoneGap, backLen, backAngle, standWidth, slotWidth
Base, lip and back rest sketches are dimensioned with those names, so
changing a value updates the model. The brace and its cut-out are drawn to
fit the starting values: after changing backAngle or backLen, open
"4 Brace" and "5 Brace cut-out" and drag their corners to the back rest
(or change PARAMS below and run the script again in a new design).

All sizes are millimetres.
"""
import math

PARAMS = {
    "depth": 95.0,           # front to back, along the base
    "thickness": 5.0,        # wall thickness everywhere
    "lip_height": 14.0,      # front lip height above the base
    "phone_gap": 13.0,       # room for the phone (with case) on the ledge
    "angle_deg": 68.0,       # back rest angle from the desk
    "back_length": 105.0,    # length of the back rest
    "width": 80.0,           # side to side
    "slot_width": 14.0,      # charging cable channel
    "brace_wall": 5.0,       # wall left around the cut-out in the brace
}


def points(p=PARAMS):
    """Key points of the side profile in mm (x front to back, y up)."""
    t, d = p["thickness"], p["depth"]
    a = math.radians(p["angle_deg"])
    u = (math.cos(a), math.sin(a))            # up the back rest
    n = (math.sin(a), -math.cos(a))           # out of its back face
    p1 = (t + p["phone_gap"], t)              # back rest, front bottom
    p2 = (p1[0] + p["back_length"] * u[0], p1[1] + p["back_length"] * u[1])
    p3 = (p2[0] + t * n[0], p2[1] + t * n[1]) # back rest, back top
    if p3[0] >= d:
        raise ValueError("depth is too small for this angle and back rest length")
    s = (p3[1] - t) / math.sin(a)
    p4 = (p3[0] - s * u[0], t)                # back face meets the base top
    return {"P1": p1, "P2": p2, "P3": p3, "P4": p4, "D": (d, t)}


def brace_hole(p=PARAMS):
    """The brace triangle shrunk evenly by brace_wall (empty if too small)."""
    k = points(p)
    tri = [k["P4"], k["D"], k["P3"]]
    la, lb, lc = math.dist(tri[1], tri[2]), math.dist(tri[0], tri[2]), math.dist(tri[0], tri[1])
    per = la + lb + lc
    inc = ((la * tri[0][0] + lb * tri[1][0] + lc * tri[2][0]) / per,
           (la * tri[0][1] + lb * tri[1][1] + lc * tri[2][1]) / per)
    area = abs((tri[1][0] - tri[0][0]) * (tri[2][1] - tri[0][1])
               - (tri[2][0] - tri[0][0]) * (tri[1][1] - tri[0][1])) / 2
    r = 2 * area / per
    f = (r - p["brace_wall"]) / r
    return [(inc[0] + (x - inc[0]) * f, inc[1] + (y - inc[1]) * f) for x, y in tri] if f > 0.2 else []


def profile(p=PARAMS):
    """Whole side profile (outer polygon, brace cut-out), used for STEP/STL."""
    k = points(p)
    t, d, lip = p["thickness"], p["depth"], p["lip_height"]
    outer = [(0.0, 0.0), (d, 0.0), (d, t), k["P3"], k["P2"], k["P1"],
             (t, t), (t, t + lip), (0.0, t + lip)]
    return outer, brace_hole(p)


def slot_box(p=PARAMS):
    """Cable channel cross-section (x0, y0, x1, y1): through the base, out the back."""
    t = p["thickness"]
    return (t + 1.0, -1.0, p["depth"] + 1.0, t)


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
        CM = 0.1                                   # the API works in centimetres
        H = adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation
        VERT = adsk.fusion.DimensionOrientations.VerticalDimensionOrientation
        ALIGN = adsk.fusion.DimensionOrientations.AlignedDimensionOrientation
        NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
        CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
        p = PARAMS
        k = points(p)
        t = p["thickness"]

        # 0. User parameters
        user = design.userParameters
        for name, expr, unit, note in [
            ("depth", f"{p['depth']} mm", "mm", "Base, front to back"),
            ("wallT", f"{t} mm", "mm", "Wall thickness"),
            ("lipH", f"{p['lip_height']} mm", "mm", "Front lip above the base"),
            ("phoneGap", f"{p['phone_gap']} mm", "mm", "Room for the phone on the ledge"),
            ("backLen", f"{p['back_length']} mm", "mm", "Back rest length"),
            ("backAngle", f"{p['angle_deg']} deg", "deg", "Back rest angle from the desk"),
            ("standWidth", f"{p['width']} mm", "mm", "Side to side"),
            ("slotWidth", f"{p['slot_width']} mm", "mm", "Charging cable channel"),
        ]:
            existing = user.itemByName(name)
            if existing:
                existing.expression = expr
            else:
                user.add(name, V.createByString(expr), unit, note)

        comp = design.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create()).component
        comp.name = "Phone Stand"
        ext = comp.features.extrudeFeatures
        state = {"body": None}

        def pt(xy):
            return adsk.core.Point3D.create(xy[0] * CM, xy[1] * CM, 0)

        def new_sketch(name):
            sk = comp.sketches.add(comp.xYConstructionPlane)
            sk.name = name
            return sk

        def corner(lines, xy):
            target = pt(xy)
            for i in range(lines.count):
                ln = lines.item(i)
                for sp in (ln.startSketchPoint, ln.endSketchPoint):
                    if sp.geometry.distanceTo(target) < 1e-6:
                        return sp
            raise RuntimeError(f"corner {xy} not found")

        def dim(sk, a, b, orient, expr, text_xy, label):
            try:
                d = sk.sketchDimensions.addDistanceDimension(a, b, orient, pt(text_xy))
                d.parameter.expression = expr
            except Exception:
                warnings.append(f"{sk.name}: could not link '{label}' to {expr}")

        def polygon(sk, pts):
            lines = sk.sketchCurves.sketchLines
            made = [lines.addByTwoPoints(pt(pts[0]), pt(pts[1]))]
            for xy in pts[2:]:
                made.append(lines.addByTwoPoints(made[-1].endSketchPoint, pt(xy)))
            made.append(lines.addByTwoPoints(made[-1].endSketchPoint, made[0].startSketchPoint))
            return made

        def extrude(sk, op, name, start=None, distance="standWidth"):
            inp = ext.createInput(sk.profiles.item(0), op)
            if start:
                inp.startExtent = adsk.fusion.OffsetStartDefinition.create(V.createByString(start))
            inp.setDistanceExtent(False, V.createByString(distance))
            if state["body"] and op != NEW:
                inp.participantBodies = [state["body"]]
            feat = ext.add(inp)
            feat.name = name
            if op == NEW:
                state["body"] = feat.bodies.item(0)
                state["body"].name = "Phone Stand"
            return feat

        # 1. Base: a plate, depth x wallT, corner on the origin
        sk = new_sketch("1 Base")
        lines = sk.sketchCurves.sketchLines.addTwoPointRectangle(pt((0, 0)), pt((p["depth"], t)))
        c0, c1 = corner(lines, (0, 0)), corner(lines, (p["depth"], t))
        sk.geometricConstraints.addCoincident(c0, sk.originPoint)
        dim(sk, c0, c1, H, "depth", (p["depth"] / 2, -10), "base depth")
        dim(sk, c0, c1, VERT, "wallT", (-10, t / 2), "base thickness")
        extrude(sk, NEW, "Base")

        # 2. Front lip: stops the phone sliding off
        sk = new_sketch("2 Front lip")
        top = t + p["lip_height"]
        lines = sk.sketchCurves.sketchLines.addTwoPointRectangle(pt((0, 0)), pt((t, top)))
        c0, c1 = corner(lines, (0, 0)), corner(lines, (t, top))
        sk.geometricConstraints.addCoincident(c0, sk.originPoint)
        dim(sk, c0, c1, H, "wallT", (t / 2, top + 8), "lip thickness")
        dim(sk, c0, c1, VERT, "wallT + lipH", (-10, top / 2), "lip height")
        extrude(sk, JOIN, "Front lip")

        # 3. Back rest: a slab at backAngle, phoneGap behind the lip
        sk = new_sketch("3 Back rest")
        a, b, c = k["P1"], k["P2"], k["P3"]
        lines = sk.sketchCurves.sketchLines.addThreePointRectangle(pt(a), pt(b), pt(c))
        pa, pb, pc = corner(lines, a), corner(lines, b), corner(lines, c)
        front = None
        for i in range(lines.count):
            ln = lines.item(i)
            s, e = ln.startSketchPoint, ln.endSketchPoint
            if (s == pa and e == pb) or (s == pb and e == pa):
                front = ln
        dim(sk, pa, pb, ALIGN, "backLen", ((a[0] + b[0]) / 2 - 12, (a[1] + b[1]) / 2), "back rest length")
        dim(sk, pb, pc, ALIGN, "wallT", (b[0] + 4, b[1] + 6), "back rest thickness")
        dim(sk, sk.originPoint, pa, H, "wallT + phoneGap", (a[0] / 2, -12), "phone gap")
        dim(sk, sk.originPoint, pa, VERT, "wallT", (-14, a[1] / 2), "ledge height")
        try:
            guide = sk.sketchCurves.sketchLines.addByTwoPoints(pa, pt((a[0] + 25, a[1])))
            guide.isConstruction = True
            sk.geometricConstraints.addHorizontal(guide)
            ang = sk.sketchDimensions.addAngularDimension(guide, front, pt((a[0] + 14, a[1] + 8)))
            ang.parameter.expression = "backAngle"
        except Exception:
            warnings.append("3 Back rest: could not link the angle to backAngle")
        extrude(sk, JOIN, "Back rest")

        # 4. Brace: fills the space behind the back rest down to the base
        sk = new_sketch("4 Brace")
        polygon(sk, [k["P4"], k["D"], k["P3"]])
        extrude(sk, JOIN, "Brace")

        # 5. Brace cut-out: saves plastic, keeps brace_wall around it
        hole = brace_hole(p)
        if hole:
            sk = new_sketch("5 Brace cut-out")
            polygon(sk, hole)
            extrude(sk, CUT, "Brace cut-out")

        # 6. Cable channel: under the phone, out through the back
        sk = new_sketch("6 Cable channel")
        x0, y0, x1, y1 = slot_box(p)
        sk.sketchCurves.sketchLines.addTwoPointRectangle(pt((x0, y0)), pt((x1, y1)))
        extrude(sk, CUT, "Cable channel", start="(standWidth - slotWidth) / 2", distance="slotWidth")

        msg = ("Phone stand built in 6 steps (see the timeline).\n"
               "Modify > Change Parameters to edit the sizes.")
        if warnings:
            msg += "\n\nNot linked (edit these by hand):\n- " + "\n- ".join(warnings)
        ui.messageBox(msg)
    except Exception:
        ui.messageBox("Phone stand script failed:\n" + traceback.format_exc())
