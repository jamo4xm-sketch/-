# VEXO desk clip (v2)

One printed piece, shaped after the client's product images. It has a rounded
tray that clamps to the front edge of a desk, a flat phone / iPad shelf with an
angled slot, a tall curved divider fin, and a pen cup with a divider. Under
the front is a clamp block with an M10 screw and a round J-hook for a bag. The
VEXO logo stands out on the front of the pen cup.

![preview](preview.png)

## Files

| File | Use |
|---|---|
| `VexoClip_Fusion.py` | Builds the model in Fusion, step by step, with editable parameters |
| `vexo_desk_clip.step` | Solid model; Fusion File > Open brings it in as one body |
| `vexo_desk_clip.stl` | Print-ready, lying on its left side |
| `vexo_body.stl` + `vexo_logo.stl` | The same model in two parts, for a two-colour logo |
| `generate.py` | Rebuilds the STEP and STL from the same steps as the Fusion script |
| `vexo_render.*` | Renders the preview (three.js in Playwright) |

## Build it in Fusion

1. File > New Design.
2. Utilities > Add-Ins > **Scripts and Add-Ins** > **+** > *Script or add-in
   from my computer*, then choose this folder.
3. Select **VexoClip_Fusion** and click **Run**.
4. To print it: File > Export > STL or 3MF.

| Step | What it makes |
|---|---|
| 1 Tray | 140 × 82 mm tray, 14 mm corner radius, 18 mm tall (the phone shelf) |
| 2 Pen cup | Right side, 40 mm tall |
| 3 Pen pocket | Hollows the cup, leaving a 4 mm floor and 3.5 mm walls |
| 4 Divider fin | 8 mm fin between the shelf and the cup: 54 mm at the back, sweeping down at the front |
| 5 Pen divider | Splits the cup into front and back pockets |
| 6 Phone slot | 13 mm slot, 14 mm deep, leaning back 12°, for a phone or an iPad |
| 7 Cable notch | Charging cable gap from the slot through the front |
| 8 Desk clamp | C-block under the front, for desks up to 45 mm thick |
| 9 Bag hook | Round J-hook: 13 mm thick, 24 mm wide, 24 mm gap for the strap |
| 10 Screw hole | Ø10.5 mm for an M10 screw |
| 11 Nut trap | Hex pocket for an M10 nut, from below |
| 12 VEXO logo | 0.8 mm raised on the front of the pen cup |

**Modify > Change Parameters**: `trayH`, `cupH`, `floorT`, `finT`, `penX0`,
`dividerH`, `slotX0`, `slotLen`, `clampX0`, `clampW`, `hookW`, `nutDepth` and
`logoDepth` drive the extrusions. The outlines inside the sketches are drawn
to fit the starting sizes; edit a sketch to reshape it.

## Hardware

- M10 × 60 clamp screw with a knob, and an M10 nut pressed into the nut trap.
- A rubber pad on the screw tip, and felt under the tray.
- An optional anti-slip pad in the phone slot.

## Print

- **PETG** (or ASA). Avoid PLA: it creeps under a bag hanging on it all day.
- Print `vexo_desk_clip.stl` as it is, lying on its left side. That way the
  layers run along the clamp and the hook, which is the strong direction.
- 0.2 mm layers, 6 walls, 40% gyroid infill, supports from the build plate.
- About 290 cm³ of solid volume; roughly 200 to 250 g of filament.
- Two-colour logo: load `vexo_body.stl` and `vexo_logo.stl` together as one
  object with two parts, and give the logo silver filament.

Size: 140 wide × 115 deep × 153 mm tall (58 above the desk, 95 below).
