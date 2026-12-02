# VEXO desk clip v3 (premium)

A softer, more polished version of the clip, close to the client's product
images:

- **Layout like the image:** one rounded tub. The phone stands in a recess
  (an angled slot, 13 mm wide, leaning back 15°) at the front left, and leans
  on a curved wall behind it. The pen area is an L that wraps round the right
  side and behind the phone. Nothing sticks out above or beyond the tub.
- **Details:** the front-left zone drops to 18 mm with smooth curved
  transitions into the 40 mm walls. There is a fine groove all round the
  outside, rounded rims, rounded pocket floors, a U-shaped cable notch, and a
  short divider between the front pen pocket and the back area.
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

Size: 140 wide × 118 deep. The tub stands 40 mm above the desk; the hook
and knob hang about 107 mm below the desk top. It fits desks up to about
44 mm thick. Solid volume is 260 cm³ for the clip (about 200 to 240 g with
the settings above).
