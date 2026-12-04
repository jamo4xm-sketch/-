# VEXO desk clip v3 (premium)

A softer, more polished version of the clip, close to the client's product
images:

- **Layout like the image:** one rounded tub, 165 mm wide. The phone stands
  in a recess at the front left, 95 mm wide inside, so even the largest
  phones in a case (about 82 mm) fit with room to spare. Its bottom edge sits
  in a 15 mm groove, 10 mm deep, open through the left side, with a rounded
  lead-in on the front edge so the phone drops in and lifts out easily.
  Behind it, a flat sloped support face sets the lean at 20° from vertical
  (70° from the desk), whatever the phone's thickness. The phone's weight
  sits behind the groove's front edge, so it cannot tip forward, and the
  10 mm deep groove stops the bottom sliding out. The pen area is an L that
  wraps round the right side and behind the phone.
- **Soft everywhere:** the pen well and the clamp are one block under the desk
  with no gap between them. The underside edge, and the joins where the clamp,
  the pen well and the hook meet, are blended with 2 mm fillets. Every inside
  corner of the pockets is rounded (4 mm).
- **Deep pen well:** the front of the tub overhangs the desk edge by 49 mm.
  On the right, beside the clamp, the front pen pocket carries on down
  60 mm below the desk top, into a well 96 mm deep and 53 × 40 mm inside.
  It is sized from real pens: a ballpoint is about 8 mm across, a gel pen
  about 11 mm, and with its clip a pen needs about 14 mm; a highlighter is
  about 17 mm. Five pens with clips sit in it loosely with room for fingers
  (it takes about 9 packed tight, or 6 highlighters). A 145 mm pen stands
  about 50 mm proud of the rim, so it is easy to grab.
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

The STEP has no timeline. For a design with its full history, use the Fusion
script below.

## Fusion design with history

`VEXO_Desk_Clip_Fusion.py` builds this same design inside Fusion in 39 named
timeline steps (sketches, extrudes, fillets and combines), so every step can be
opened and edited later.

1. Put the file in a folder of its own named `VEXO_Desk_Clip_Fusion`.
2. In Fusion: File > New Design.
3. Utilities > Add-Ins > Scripts and Add-Ins > **+** > *Script or add-in from
   my computer*, and choose that folder.
4. Select **VEXO_Desk_Clip_Fusion** and click **Run**.
5. File > Save. It is now a normal Fusion design with its history.

Modify > Change Parameters holds the main sizes: `tubH`, `lowH`, `floorT`,
`dividerH`, `wellDrop`, `clampX0`, `clampW`, `hookW`, `supportX0`, `supportW`,
`grooveX0`, `grooveL`, `nutH`, `knobH`, `shaftLen`, `padH`, `logoDepth`, and the
fillet radii `rimR`, `zoneR`, `floorR`, `hookEdgeR`, `blendR`. They drive the extrude
distances, offsets and fillets. The outlines inside each sketch are drawn to
fit; to change an outline, double-click its sketch in the timeline and edit it.

If a step fails, the script carries on and lists the failed steps in its
closing message.

The script's steps were run through CadQuery with the same operations, and they
give the same shape as `VEXO_Desk_Clip.step`. It leaves out the 0.9 mm
softening on the wall tops, and Fusion's threads are the ISO size, not the
printing clearance in `print/`. The script itself has not been run in Fusion
here.

## Print

Ready-made files are in `print/`, all checked watertight. The full illustrated
guide (Arabic) is `print/VEXO_Print_Guide.pdf`: orientation, where the supports
go, slicer settings and assembly.

| File | Orientation | Notes |
|---|---|---|
| `VEXO_plate1_clip.3mf` / `clip.stl` | Standing on its right end (pen well side down), 146 × 106 × 172 mm | PLA, 0.2 mm, 5 walls, 35% gyroid, tree supports (30°), 5 mm brim |
| `clip_logo_inlay.stl` | Same frame as `clip.stl` | Optional: add as a part of the clip for a two-colour logo (AMS) |
| `VEXO_plate2_screw_nut_pad.3mf` | Screw on its knob, nut and pad flat | PLA, 0.16 mm, 6 walls, 50% gyroid, no supports |
| `screw.stl`, `nut.stl`, `pad.stl` | As above | Print separately, never in place: 0.25 mm thread clearance would fuse |

Why this orientation: of the six flat orientations it has the most bed contact
(37.5 cm²) and the least overhang (99.5 cm², of which about 40 cm² needs
supports from the bed: under the hook and the lower jaw). The hook's J and the
clamp's C lie within each layer, so the bag load runs along the filament, not
across layers.

Size: 172 wide × 89 deep (49 mm of it in front of the desk edge). The tub stands 40 mm above the desk; the hook
and knob hang about 107 mm below the desk top. It fits desks up to about
44 mm thick. Solid volume is 260 cm³ for the clip (about 200 to 240 g with
the settings above).
