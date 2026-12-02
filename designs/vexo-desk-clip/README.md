# VEXO desk clip

A desk clip shaped after the client's product images, made of four printed
parts and no bought hardware:

- **Clip:** a rounded tray with a phone / iPad stand (front lip, ledge and sloped back rest), a curved divider fin, a
  pen cup with a divider, the clamp block and a round J-hook for a bag. The
  VEXO logo stands out on the front.
- **Clamp screw:** M20 × 2.5 printed thread with a knurled knob. It comes up
  from under the desk and tightens the clip.
- **Nut:** printed, it drops into a hex pocket on top of the clamp jaw.
- **Pressure pad:** sits on the screw tip and presses against the underside
  of the desk.

![preview](preview.png)

## Files

| File | Use |
|---|---|
| `VexoClip_Fusion.py` | Builds all four parts in Fusion in 21 timeline steps |
| `vexo_desk_clip.step` | Everything assembled; Fusion File > Open |
| `print/clip.stl` | Clip, lying on its left side, ready to slice |
| `print/clip_body.stl` + `print/clip_logo.stl` | Clip in two parts, for a two-colour logo |
| `print/screw.stl` | Screw, standing on its knob |
| `print/nut.stl` | Nut, flat |
| `print/pad.stl` | Pad, flat side down |
| `generate.py` | Rebuilds the STEP and STL files from the Fusion script's geometry |

## Build it in Fusion

1. File > New Design.
2. **UTILITIES** > Add-Ins > **Scripts and Add-Ins** > **+** > *Script or
   add-in from my computer*, and choose this folder.
3. Select **VexoClip_Fusion** and click **Run**.

Or, in a Claude desktop chat with the Autodesk Fusion extension turned on,
ask it to run `VexoClip_Fusion.py` in the open design.

| Steps | Part |
|---|---|
| 1 Tray, 2 Pen cup, 3 Pen pocket, 4 Divider fin, 5 Pen divider | Tray, cup and fin |
| 6 Phone stand, 7 Cable notch | Rounded front lip, 13 mm ledge, back rest leaning back at 72° with a rounded top, and a cable gap in the lip |
| 8 Desk clamp, 9 Bag hook | C-clamp block and round J-hook |
| 10 Nut pocket, 11 Screw hole | Hex pocket on top of the jaw, Ø21 mm hole through it |
| 12 VEXO logo | Logo on the front of the pen cup, 0.8 mm raised |
| 13 Nut, 14 Nut bore, 15 Nut thread | M20 × 2.5 nut, 30 mm across flats, 12 mm tall |
| 16 Knob, 17 Screw shaft, 18 Screw thread, 19 Pad pin | Ø44 mm knob, 55 mm threaded shaft |
| 20 Pad, 21 Pad socket | Ø30 mm pad |

Sizes are in **Modify > Change Parameters**: `trayH`, `cupH`, `floorT`,
`finT`, `penX0`, `dividerH`, `standX0`, `standW`, `clampX0`, `clampW`,
`hookW`, `nutH`, `knobH`, `shaftLen`, `padH`, `logoDepth`.

Fusion's threads follow the ISO size (6H / 6g), which can be tight for a
printer. Print from the STL files in `print/`, which have 0.25 mm extra room
on each thread. If you export from Fusion instead, scale the nut to 101%.

## Fitting

1. Drop the nut into the hex pocket on top of the jaw.
2. Slide the clip onto the desk edge. It fits desks up to about 44 mm thick.
3. Screw the knob up from below, put the pad on the screw tip, and tighten by
   hand.
4. A felt or rubber pad under the tray and on the pad protects the desk.

## Print settings

| Part | Orientation | Settings |
|---|---|---|
| Clip | As in the STL, on its left side | PETG, 0.2 mm, 6 walls, 40% gyroid, supports on build plate |
| Screw | Standing on the knob | PETG, 0.16 mm, 4 walls, 40% infill, no supports |
| Nut | Flat | PETG, 0.16 mm, 4 walls, 40% infill, no supports |
| Pad | Flat side down | PETG or TPU, no supports |

Use PETG (or ASA) rather than PLA. PLA slowly bends under a bag that hangs on
it all day. Printing the clip on its side runs the layers along the clamp and
the hook, which is their strong direction. The screw and nut print upright so
the threads come out clean.

Approximate material: clip 355 cm³, screw 32 cm³, nut 5 cm³, pad 4 cm³ of
solid volume (about 260 to 300 g with the settings above).

Size: 140 wide × 115 deep; the stand rises 65 mm above the desk, and the hook and knob hang
about 105 mm below the desk top.
