"""Name keychain: a Fusion script that builds the model step by step.

Run it in Fusion: Utilities > Add-Ins > Scripts and Add-Ins > the + button >
"Script or add-in from my computer", choose this file's folder, then Run.

The timeline gets one named sketch and one feature per step:
  1 Base > 2 Rounded corners > 3 Ring hole > 4 Name
Double-click any of them to see or edit that step.

Sizes are User Parameters (Modify > Change Parameters):
  keyLength, keyHeight, baseT, cornerR, holeD, holeX, letterT
The name itself: double-click the "4 Name" sketch, then double-click the text
to change the words, font or letter size. The text box is drawn to fit the
starting sizes; after a big change to keyLength or holeX, drag its corners.

All sizes are millimetres.
"""

PARAMS = {
    "text": "JASSIM",
    "font": "Arial Black",    # Fusion font (Windows); preview uses Inter Black
    "length": 60.0,           # left to right
    "height": 20.0,           # top to bottom
    "base_t": 3.0,            # base plate thickness
    "corner_r": 4.0,          # rounded corners
    "hole_d": 5.0,            # key ring hole
    "hole_x": 6.5,            # hole centre from the left edge
    "letter_size": 9.0,       # cap height of the name
    "letter_t": 1.5,          # how far the letters stand up
    "margin": 3.0,            # space around the name
}


def hole_center(p=PARAMS):
    return (p["hole_x"], p["height"] / 2)


def text_box(p=PARAMS):
    """(x0, y0, x1, y1) area the name is centred in, right of the hole."""
    x0 = p["hole_x"] + p["hole_d"] / 2 + p["margin"]
    return (x0, p["margin"], p["length"] - p["margin"], p["height"] - p["margin"])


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
        NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
        CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
        p = PARAMS

        # 0. User parameters
        user = design.userParameters
        for name, val, note in [
            ("keyLength", p["length"], "Left to right"),
            ("keyHeight", p["height"], "Top to bottom"),
            ("baseT", p["base_t"], "Base plate thickness"),
            ("cornerR", p["corner_r"], "Corner radius"),
            ("holeD", p["hole_d"], "Key ring hole diameter"),
            ("holeX", p["hole_x"], "Hole centre from the left edge"),
            ("letterT", p["letter_t"], "How far the letters stand up"),
        ]:
            expr = f"{val} mm"
            existing = user.itemByName(name)
            if existing:
                existing.expression = expr
            else:
                user.add(name, V.createByString(expr), "mm", note)

        comp = design.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create()).component
        comp.name = "Name Keychain"
        ext = comp.features.extrudeFeatures

        def pt(x, y):
            return adsk.core.Point3D.create(x * CM, y * CM, 0)

        def new_sketch(name):
            sk = comp.sketches.add(comp.xYConstructionPlane)
            sk.name = name
            return sk

        def dim(sk, a, b, orient, expr, text_xy, label):
            try:
                d = sk.sketchDimensions.addDistanceDimension(a, b, orient, pt(*text_xy))
                d.parameter.expression = expr
            except Exception:
                warnings.append(f"{sk.name}: could not link '{label}' to {expr}")

        # 1. Base: a plate keyLength x keyHeight, corner on the origin
        sk = new_sketch("1 Base")
        L, Hh = p["length"], p["height"]
        lines = sk.sketchCurves.sketchLines.addTwoPointRectangle(pt(0, 0), pt(L, Hh))
        c0 = c1 = None
        for i in range(lines.count):
            for sp in (lines.item(i).startSketchPoint, lines.item(i).endSketchPoint):
                if sp.geometry.distanceTo(pt(0, 0)) < 1e-6:
                    c0 = sp
                if sp.geometry.distanceTo(pt(L, Hh)) < 1e-6:
                    c1 = sp
        sk.geometricConstraints.addCoincident(c0, sk.originPoint)
        dim(sk, c0, c1, H, "keyLength", (L / 2, -6), "length")
        dim(sk, c0, c1, VERT, "keyHeight", (-6, Hh / 2), "height")
        inp = ext.createInput(sk.profiles.item(0), NEW)
        inp.setDistanceExtent(False, V.createByString("baseT"))
        feat = ext.add(inp)
        feat.name = "Base"
        body = feat.bodies.item(0)
        body.name = "Name Keychain"

        # 2. Rounded corners: fillet the four vertical edges
        try:
            edges = adsk.core.ObjectCollection.create()
            for i in range(body.edges.count):
                e = body.edges.item(i)
                a, b = e.startVertex.geometry, e.endVertex.geometry
                if abs(a.x - b.x) < 1e-6 and abs(a.y - b.y) < 1e-6:
                    edges.add(e)
            fil = comp.features.filletFeatures
            finp = fil.createInput()
            try:
                finp.edgeSetInputs.addConstantRadiusEdgeSet(edges, V.createByString("cornerR"), True)
            except Exception:
                finp.addConstantRadiusEdgeSet(edges, V.createByString("cornerR"), True)
            f = fil.add(finp)
            f.name = "Rounded corners"
        except Exception:
            warnings.append("2 Rounded corners: fillet failed, add a fillet on the 4 corner edges by hand")

        # 3. Ring hole: a circle through the plate
        sk = new_sketch("3 Ring hole")
        cx, cy = hole_center(p)
        circ = sk.sketchCurves.sketchCircles.addByCenterRadius(pt(cx, cy), p["hole_d"] / 2 * CM)
        try:
            d = sk.sketchDimensions.addDiameterDimension(circ, pt(cx + 5, cy + 5))
            d.parameter.expression = "holeD"
        except Exception:
            warnings.append("3 Ring hole: could not link the diameter to holeD")
        dim(sk, sk.originPoint, circ.centerSketchPoint, H, "holeX", (cx / 2, -5), "hole position")
        dim(sk, sk.originPoint, circ.centerSketchPoint, VERT, "keyHeight / 2", (-5, cy / 2), "hole height")
        inp = ext.createInput(sk.profiles.item(0), CUT)
        inp.setDistanceExtent(False, V.createByString("baseT"))
        inp.participantBodies = [body]
        f = ext.add(inp)
        f.name = "Ring hole"

        # 4. Name: sketch text on top of the plate, raised by letterT
        sk = new_sketch("4 Name")
        x0, y0, x1, y1 = text_box(p)
        tinp = sk.sketchTexts.createInput2(p["text"], p["letter_size"] * CM)
        tinp.setAsMultiLine(pt(x0, y0), pt(x1, y1),
                            adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
                            adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
        try:
            tinp.fontName = p["font"]
        except Exception:
            warnings.append(f"4 Name: font '{p['font']}' not found, using the default")
        txt = sk.sketchTexts.add(tinp)
        inp = ext.createInput(txt, JOIN)
        inp.startExtent = adsk.fusion.OffsetStartDefinition.create(V.createByString("baseT"))
        inp.setDistanceExtent(False, V.createByString("letterT"))
        inp.participantBodies = [body]
        f = ext.add(inp)
        f.name = "Name"

        msg = ("Keychain built in 4 steps (see the timeline).\n"
               "Modify > Change Parameters to edit the sizes.\n"
               "To change the name: double-click the '4 Name' sketch, then the text.")
        if warnings:
            msg += "\n\nNot linked (edit these by hand):\n- " + "\n- ".join(warnings)
        ui.messageBox(msg)
    except Exception:
        ui.messageBox("Keychain script failed:\n" + traceback.format_exc())
