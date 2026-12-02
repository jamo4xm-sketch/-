# VEXO desk clip v3 (premium)

A softer, more polished version of the clip, close to the client's product
images:

- **Phone / iPad rest:** a curved back panel with a rounded top, side edges
  rounded off, and a foot that flares into the shelf.
- **Front lip:** a fully rounded top, flush with the tray front, with a
  U-shaped cable notch and a shallow recess on the ledge for an anti-slip pad.
- **Tray and pen cup:** 20 mm corner radius in plan, every top edge rounded, a
  bullnose rim on the cup, and rounded pocket floors.
- **Hook:** a strong flat J, 14 mm thick and 28 mm wide (thicker than v2), with a round tip and every edge rounded off. Printed on its side, the layers run along the hook, so it carries a bag.
- **Clamp block:** rounded edges.
- **Logo:** VEXO inlay sitting flush with the cup front, printed in a second
  colour (silver).
- **Clamp screw set:** an M20 × 2.5 screw with a knurled knob, a nut that drops
  into a hex pocket on top of the jaw, and a pressure pad. All of it is
  printed.

![preview](preview.png)

## The one file

`VEXO_Desk_Clip.step` holds every part, already coloured. In Fusion: File >
Open > Open from my computer, choose this file, then File > Save to keep it as
a Fusion design. To print a part, right-click its body > Save As Mesh (STL or
3MF).

The STEP has no timeline, because the fillets and sweeps are built with
CadQuery in `build.py`. The v2 Fusion script (`../vexo-desk-clip`) does still
build the earlier boxier version step by step.

## Print

Ready-made files are in `print/`, all checked watertight:

| File | Orientation | Notes |
|---|---|---|
| `clip.stl` + `clip_logo_inlay.stl` | On its left side | Load together as one object; logo in silver (AMS). PETG, 0.2 mm, 6 walls, 40% gyroid, supports |
| `screw.stl` | Standing on the knob | PETG, 0.16 mm, no supports |
| `nut.stl` | Flat | PETG, 0.16 mm, no supports |
| `pad.stl` | Flat side down | PETG or TPU |

Size: 140 wide × 118 deep. The back rest stands 69 mm above the desk; the hook
and knob hang about 107 mm below the desk top. It fits desks up to about
44 mm thick. Solid volume is 330 cm³ for the clip (about 240 to 280 g with
the settings above).
