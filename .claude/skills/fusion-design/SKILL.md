---
name: fusion-design
description: How to deliver any 3D / CAD design for this user (parts, enclosures, stands, keychains, 3D prints). Use whenever designing something physical or making STL, STEP or Fusion 360 files. The user edits everything in Autodesk Fusion and must see every modelling step in the timeline.
---

# Designs that open step by step in Fusion

The user's rule: anything designed must be editable in Fusion, with every
step in the timeline so they can go back and see and change each one.

## Deliver, per design, in `designs/<name>/`

1. `<Name>_Fusion.py`: a Fusion script that builds the model **step by
   step**: one named sketch and one named feature per part ("1 Base",
   "2 Front lip", ...), in build order. It creates User Parameters for the
   main sizes and dimensions the sketches with those parameter names, so
   Modify > Change Parameters updates the model. Where a sketch cannot be
   linked reliably, draw it to fit and say so in the docstring and in the
   final message box. Import `adsk` inside `run()` only, so the geometry
   functions can be imported elsewhere.
2. `<name>.step`: solid B-rep from CadQuery (Fusion opens it as real
   bodies).
3. `<name>.stl`: print-ready, Z up, flat on the bed.
4. `generate.py`: imports the geometry from the Fusion script (one source
   of truth) and writes the STEP and STL with CadQuery.
5. `preview.png`: two views rendered with three.js in Playwright
   (matplotlib draws faces in the wrong order; do not use it).
6. `README.md`: how to run the script in Fusion, the parameters, the
   timeline steps, print settings.

Send the user a zip of the folder and the preview, commit and push.

## Fusion API notes

- The API works in centimetres: multiply mm by 0.1.
- Sketch on `comp.xYConstructionPlane` with model coordinates; extrude
  along Z by a parameter expression such as `"standWidth"`.
- Rectangles: `addTwoPointRectangle` / `addThreePointRectangle`, then
  `addCoincident(corner, sk.originPoint)` and
  `sketchDimensions.addDistanceDimension(a, b, orientation, textPoint)`;
  set `dimension.parameter.expression = "paramName"`.
- Angles: horizontal construction line plus `addAngularDimension`.
- Offset starts: `adsk.fusion.OffsetStartDefinition.create(ValueInput)`.
- Wrap each link in try/except and list what did not link, so one failure
  never stops the build. The script cannot be run here: say so, and ask
  the user to send any error message.

## Forma (fast 3D engine, `forma` skill)

Use Forma (`forma eval --strict ...`, or the `forma` MCP server) for shapes
the Fusion route handles badly: organic or decorative objects, GLB/3MF for
web or games, and quick watertight previews. Its STEP opens in Fusion as a
dumb solid with no timeline, so it never replaces the step-by-step Fusion
script for parts the user will edit. Install: `npm install -g forma-3d`.

Tools: `/home/user/tools/cad` (uv venv with cadquery, trimesh, matplotlib).
If missing: `uv venv /home/user/tools/cad && uv pip install --python
/home/user/tools/cad/bin/python cadquery trimesh`.
