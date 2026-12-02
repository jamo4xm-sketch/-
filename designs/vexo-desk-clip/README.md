# VEXO desk clip: phone / iPad stand, pen organizer and bag hook

A single printed piece that clamps onto the front edge of a desk. On top is
a device stand wide enough for a phone or an iPad, with a three-pocket pen cup
beside it. Under the desk edge there is a C-clamp with an M10 screw, and a
J-hook on the front of the clamp holds a bag. The VEXO logo stands out on the
front of the pen cup and on the clamp.

![preview](preview.png)

## Files

| File | Use |
|---|---|
| `VexoClip_Fusion.py` | Builds the model in Fusion step by step, with editable parameters |
| `vexo_desk_clip.step` | Solid model; open it in Fusion (File > Open) and it comes in as one body |
| `vexo_desk_clip.stl` | Print-ready, lying on its left side |
| `vexo_body.stl` + `vexo_logo.stl` | Same model in two parts, so the logo can print in a second colour |
| `generate.py` | Rebuilds the STEP and STL from the Fusion script's geometry (CadQuery) |
| `vexo_render.*` | Renders the preview (three.js in Playwright) |

## Open it in Fusion, step by step

1. File > New Design.
2. Utilities > Add-Ins > **Scripts and Add-Ins** > **+** > *Script or add-in
   from my computer*, then choose this folder.
3. Select **VexoClip_Fusion** and click **Run**.

The timeline gets one sketch and one feature per step:

| Step | What it makes |
|---|---|
| 1 Base plate | 150 × 82 × 6 mm plate on the desk, right corners rounded |
| 2 Device stand | Front lip, 14 mm ledge and a 70° back rest, all with rounded tops |
| 3 Brace | Centre brace behind the back rest, with a cut-out |
| 4 Cable notch | Gap in the lip for a charging cable |
| 5 Pen cup | 62 × 82 × 68 mm cup |
| 6 Pen pockets | One large pocket at the front, two at the back |
| 7 Desk clamp | C-clamp, for desks up to 45 mm thick |
| 8 Bag hook | J-hook with a round tip, 40 mm deep for the bag handle |
| 9 Screw hole | Ø10.5 mm hole for the M10 clamp screw |
| 10 Nut trap | Hex pocket for an M10 nut from below |
| 11 VEXO logo (front) | Logo on the pen cup, 1.2 mm raised |
| 12 VEXO logo (clamp) | Larger logo on the clamp |

The logo is drawn as sketch lines and arcs rather than a font, so it looks
the same in Fusion, the STEP and the print. To give it a colour in Fusion,
right-click the logo faces > Appearance.

**Modify > Change Parameters:**

| Parameter | Start | What it does |
|---|---|---|
| `baseT` | 6 mm | Base plate thickness (and pocket floor) |
| `standW` | 88 mm | Width of the device stand |
| `braceW` | 36 mm | Width of the brace |
| `cupH` | 68 mm | Pen cup height |
| `clampX0` | 40 mm | Clamp position from the left side |
| `clampW` | 70 mm | Clamp width |
| `hookW` | 34 mm | Bag hook width |
| `nutDepth` | 8 mm | Nut pocket depth |
| `logoDepth` | 1.2 mm | How far the logo stands out |

The outlines (stand profile, clamp, hook, pockets, logo) are drawn to fit
those starting sizes. To change their shape, edit the sketch, or change
`PARAMS` at the top of the script and run it again in a new design.

## Phone and iPad

The ledge is 14 mm deep, enough for an iPad or a phone in a case. The stand
is open on the left, so an iPad in landscape sits with its right edge near
the pen cup and the rest of it overhanging to the left. The clamp carries the
weight, so it will not tip over.

## Hardware

- M10 × 60 bolt or a clamp screw with a knob, plus an M10 nut (press it into
  the nut trap from below).
- A rubber or felt pad on the tip of the screw, and a felt strip under the
  base plate, so the desk does not get marked.

## Print (for strength)

- **PETG** (or ABS/ASA). PLA works but creeps under a constant bag load.
- Print `vexo_desk_clip.stl` as it is, lying on its left side. In that
  position the layers run along the clamp and the hook, which is the strong
  direction for hanging a bag.
- 0.2 mm layers, **6 walls**, 40% gyroid infill, supports on build plate +
  under the clamp and hook.
- About 390 cm³ of solid volume; with these settings roughly 250 to 300 g of
  filament.
- For a two-colour logo: load `vexo_body.stl` and `vexo_logo.stl` together
  as one object with two parts, and give the logo silver or white filament.

Overall size: 150 wide × 134 deep (including the hook) × 146 mm tall.
