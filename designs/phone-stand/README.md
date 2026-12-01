# Phone stand

A desk phone stand: a front lip, a back rest at 68°, an A-frame brace behind
it with a cut-out to save plastic, and a channel for the charging cable.
95 × 80 × 102 mm.

![preview](preview.png)

## Files

| File | Use |
|---|---|
| `PhoneStand_Fusion.py` | Builds the model in Fusion, step by step, with editable parameters |
| `phone_stand.step` | Solid model; opens in Fusion as a real body |
| `phone_stand.stl` | Ready to print |
| `generate.py` | Rebuilds the STEP and STL from the same geometry |

## Open it in Fusion, step by step

1. Utilities > Add-Ins > **Scripts and Add-Ins** > the **+** button >
   *Script or add-in from my computer*, and choose this folder.
2. Select **PhoneStand_Fusion** and click **Run**.
3. The timeline shows each step; double-click one to see or edit it:
   **1 Base** > **2 Front lip** > **3 Back rest** > **4 Brace** >
   **5 Brace cut-out** > **6 Cable channel**.

Change sizes in **Modify > Change Parameters**:

| Parameter | Start | What it does |
|---|---|---|
| `depth` | 95 mm | Base, front to back |
| `wallT` | 5 mm | Wall thickness |
| `lipH` | 14 mm | Front lip height |
| `phoneGap` | 13 mm | Room for the phone with its case |
| `backLen` | 105 mm | Back rest length |
| `backAngle` | 68° | Back rest angle |
| `standWidth` | 80 mm | Side to side |
| `slotWidth` | 14 mm | Charging cable channel |

The brace (steps 4 and 5) is drawn to fit the starting sizes. After changing
`backAngle` or `backLen`, open those two sketches and drag their corners to the
back rest.

In a Z-up design the script builds the stand lying on its side; the STL is
already upright for printing.

## Print

PLA or PETG, 0.2 mm layers, 3 walls, 15% infill, no supports (the cable
channel bridges 14 mm). Print standing up, as the STL is oriented.
