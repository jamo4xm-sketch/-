# Name keychain: JASSIM

A 60 × 20 mm keychain: a 3 mm plate with rounded corners, a 5 mm hole for
the key ring, and the name standing up 1.5 mm. Made for printing in two
colours.

![preview](preview.png)

## Files

| File | Use |
|---|---|
| `Keychain_Fusion.py` | Builds the model in Fusion, step by step, with editable parameters |
| `name_keychain.step` | Solid model; opens in Fusion as a real body |
| `name_keychain.stl` | Ready to print, one colour |
| `name_keychain_base.stl` + `name_keychain_letters.stl` | The same keychain in two parts, for two colours |
| `generate.py` | Rebuilds the STEP and STL; `generate.py "NAME"` makes one with another name |

## Open it in Fusion, step by step

1. Utilities > Add-Ins > **Scripts and Add-Ins** > the **+** button >
   *Script or add-in from my computer*, and choose this folder.
2. Select **Keychain_Fusion** and click **Run**.
3. The timeline shows each step: **1 Base** > **2 Rounded corners** >
   **3 Ring hole** > **4 Name**. Double-click one to see or edit it.

Change sizes in **Modify > Change Parameters**:

| Parameter | Start | What it does |
|---|---|---|
| `keyLength` | 60 mm | Left to right |
| `keyHeight` | 20 mm | Top to bottom |
| `baseT` | 3 mm | Plate thickness |
| `cornerR` | 4 mm | Corner radius |
| `holeD` | 5 mm | Key ring hole |
| `holeX` | 6.5 mm | Hole centre from the left edge |
| `letterT` | 1.5 mm | How far the letters stand up |

To change the name, font or letter size: double-click the **4 Name** sketch,
then double-click the text. The script uses Arial Black; the preview and STL
use Inter Black, which looks almost the same.

## Print (Bambu, two colours)

Import `name_keychain_base.stl` and `name_keychain_letters.stl` together and
answer **Yes** to "load as a single object with multiple parts", then give
each part its own filament. Or print `name_keychain.stl` in one colour and
add a filament change at 3.0 mm (layer preview > right-click the layer).

PLA, 0.2 mm layers, 15% infill, no supports.
