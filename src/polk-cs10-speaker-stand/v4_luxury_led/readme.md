# Polk Audio CS10 v4 Luxury Home Edition (2 Piece + Lay In LEDs)

A high end, gallery grade **Class A Catmull Clark Level 4 subdivision (`SubD`)** dual pedestal speaker stand for the **Polk Audio CS10** (`508.0 x 247.65 x 165.1 mm`, `16 lbs` / `7.26 kg`) in cherry finish. Engineered with a **2 piece waist split print architecture** so both structural halves sit flat on the build plate (**dramatically reducing support waste**), a **two tone satin accent rear lip and tie bars**, and **post print lay in LED coves** on both top and bottom with an invisible continuous internal wire conduit.

<img src="./thumbnail.png" width="380" alt="Polk Audio CS10 v4 luxury obsidian and brass dual pedestal studio render"> <img src="./thumbnail_schematic.png" width="380" alt="Polk Audio CS10 v4 2 piece section, internal LED wire conduit, and print orientation schematic">

> Part of the [Polk Audio CS10 Speaker Stand Family](../readme.md). All sibling editions remain completely intact and untouched:
> * v1 Heavy Rib zero support side flat: [`../v1_heavy_rib/readme.md`](../v1_heavy_rib/readme.md)
> * v2 SDF Exo Frame: [`../v2_sdf_exo/readme.md`](../v2_sdf_exo/readme.md)
> * v3 Single Piece Sculptural SubD: [`../v3_sculptural/readme.md`](../v3_sculptural/readme.md)
> * v5 Diffuser Free Deep Recessed LED (Recommended): [`../v5_deep_recessed_led/readme.md`](../v5_deep_recessed_led/readme.md)

## Four Editions Comparison (All Preserved)

| Metric | v1 Heavy Rib | v2 SDF Exo Frame | v3 SubD Art | v4 Luxury LED |
|---|---|---|---|---|
| Architecture | 2.5D side flat | 3D voxel scaffold | 1 piece C2 SubD | **2 piece waist split C2 SubD** |
| Surface Finish | Flat + chamfers | Mild voxel steps | Class A C2 | **Class A C2 + two tone brass** |
| Built In LED Coves | None | None | None | **Top & bottom 11.2 x 5.0 mm + diffusers** |
| Est. Printed PETG (per pedestal) | `~1375 g` | `~367 g` | `~387 g` | `~488 g` (incl. brass lip) |
| Accent / Companion Overhangs | `0.00 cm2` | `0.00 cm2` | `0.00 cm2` | **`0.00 cm2` (all flat parts)** |
| Full Pair + 2x Tie Bars + 4x Diff. | `~2834 g` | `~803 g` | `~843 g` | `~1041 g` |
| Bed Contact (Lower / Upper) | `319.9 cm2` | `60.0 cm2` | `100.3 cm2` | **`108.0 cm2` / `70.2 cm2`** |

## Luxury Design, Two Piece Split and Lay In LEDs

* **Waist Split Architectural Architecture (`Z = 144.0 mm`)**: Splitting the continuous Class A hourglass chalice right at its focal waist lets the **Lower Plinth** print base down (`108.0 cm2` bed contact) and the **Upper Cradle** print **flipped cradle face down** (`70.2 cm2` bed contact). A precision tapered oval **mortise and tenon** (`32.0 x 20.0 mm` tapering to `27.0 x 15.0 mm` over `20.0 mm` depth, `0.25 mm` per side slip clearance, `0.000 mm3` collision) locks both halves solidly together.
* **Post Print Lay In LED Chambers (Top and Bottom)**: Sized for standard **`10.0 mm` wide WS2812B / SK6812 / 5V COB strips**, recessed **`11.2 mm` wide x `5.0 mm` deep** coves sit face UP during printing on both pieces so you simply peel and stick LEDs after printing:
  * **Bottom LED Coves**: Twin linear coves recessed into the left and right sculpted base runner decks behind outer glare lips, washing warm indirect light up the cathedral arches.
  * **Top LED Cove**: Recessed linear cove running down the underside spine of the Upper Cradle (`166.0 mm` long), washing soft indirect light down through the twin teardrop portals onto the sculpted waist.
  * **Invisible Wire Conduit (`8.0 mm` bore)**: Runs continuously from the rear heel **`ESP32` exit notch** (`6.5 x 6.5 mm`), up through the inside of the rear right cathedral leg, straight through the center of the waist mortise and tenon, and directly into the Top LED Cove.
  * **Optional Snap In Diffusers**: Flat printed `1.0 mm` thick frosted PETG strips (`10.8 x 156.0 mm`, `0.00 cm2` overhangs) hide individual LED diodes for seamless architectural glow.
* **Two Tone Separate Ducktail Rear Lip**: Printing the `7.0 mm` rounded (`R3.4 mm`) cherry safe rear stop lip as a separate flat part (`16.3 cm2` bed contact, **`0.00 cm2` overhangs**) keeps the Upper Cradle face completely flat on the build plate while enabling rich matte obsidian + satin champagne brass contrast echoing the Polk Audio CS10 cherry finish.
* **Acoustic Geometry and Isolation**: Maintains `292.1 mm` (`11.5 in`) front height, `13.5 deg` upward aiming tilt, `290.0 mm` CG balanced base (`22.9 deg` symmetric anti tip margin), `8x` `25.5 x 25.5 x 1.2 to 1.5 mm` silicone pad pockets, inline blind vertical dovetail sockets (`Y = 62` and `216 mm`, `0 deg` overhang), and an unobstructed `235.2 mm` open center span under the rear bass reflex port.

## Visual Inspection Gallery

<img src="./previews/v4_exploded.png" width="360" alt="v4 exploded pedestal exposing oval waist mortise and tenon, brass lip, and bottom LED diffuser"> <img src="./previews/v4_print_bed.png" width="360" alt="v4 print bed layout with lower base down, flipped upper cradle down, brass lip, tie bar, and diffuser">

<img src="./previews/v4_closeup.png" width="520" alt="v4 85 mm macro closeup showing matte obsidian Class A C2 curvature and flush brass rear lip">

## Print Settings

* **Orientation**: Import every STL directly as exported (`Z_min = 0.000`):
  * **`lower_left` / `lower_right`**: Base down (`108.0 cm2` bed contact; bottom LED coves face straight UP).
  * **`upper`** (x2, left and right symmetric): Exported pre flipped cradle face down (`70.2 cm2` bed contact; top LED cove and waist tenon face straight UP).
  * **`rear_lip` (x2), `tie_bar` (x2), `led_diffuser` (x4)**: All completely flat on `Z = 0` (`0.00 cm2` overhangs!).
* **Material**: **Matte Charcoal / Obsidian PETG or PLA+** for the pedestals, **Silk / Satin Champagne Brass or Bronze PETG/PLA** for the rear lips and tie bars, and **Translucent White / Natural PETG** for the diffuser strips.
* **Supports**: Zero supports on `rear_lip`, `tie_bar`, and `led_diffuser` (`0.00 cm2` > `50 deg`). On `lower` and `upper`, the internal vertical dovetails, mortise, wire bore, and LED coves all print **completely support free**; check your slicer preview for minimal build plate only tree supports touching only the gentle underside curves of the inner arches (`ov>55` is `49.0 cm2` on `lower` and `69.0 cm2` on `upper` from horizontal rounded cove lips/arches). Never enable everywhere supports.
* **Nozzle and Layer Height**: `0.4 mm` nozzle at `0.16 mm` to `0.20 mm` layer height for smooth sculptural reflections.
* **Walls, Top/Bottom, and Infill**: `3` perimeter walls, `5` top and `5` bottom layers, `15%` gyroid infill.
* **Bed Adhesion / Brim**: Optional `4 mm` outer brim on `lower` and `upper`; no brim needed on flat companion parts.

| STL File (+ companion STEP where noted) | Solid Volume | Est. Printed PETG (3w, 15% gyroid) | Bed Contact | `ov > 50 deg` | Bounding Box (mm) |
|---|---|---|---|---|---|
| [`polk_cs10_v4_lower_left.stl`](./exports/polk_cs10_v4_lower_left.stl) | `585.81 cm3` | `~251.4 g` | `108.0 cm2` | `61.30 cm2` | `95.0 x 279.8 x 144.0` |
| [`polk_cs10_v4_lower_right.stl`](./exports/polk_cs10_v4_lower_right.stl) | `585.81 cm3` | `~251.4 g` | `108.0 cm2` | `61.30 cm2` | `95.0 x 279.8 x 144.0` |
| [`polk_cs10_v4_upper.stl`](./exports/polk_cs10_v4_upper.stl) (x2, symmetric) | `526.49 cm3` | `~225.8 g` ea | `70.2 cm2` | `83.70 cm2` | `95.0 x 247.7 x 154.9` |
| [`polk_cs10_v4_rear_lip.stl`](./exports/polk_cs10_v4_rear_lip.stl) (+ `.step`, x2) | `16.46 cm3` | `~10.8 g` ea | `16.3 cm2` | **`0.00 cm2`** | `90.0 x 19.0 x 14.0` |
| [`polk_cs10_v4_tie_bar.stl`](./exports/polk_cs10_v4_tie_bar.stl) (+ `.step`, x2) | `39.02 cm3` | `~28.2 g` ea | `32.5 cm2` | **`0.00 cm2`** | `258.6 x 25.3 x 12.0` |
| [`polk_cs10_v4_led_diffuser.stl`](./exports/polk_cs10_v4_led_diffuser.stl) (+ `.step`, x4) | `1.68 cm3` | `~2.1 g` ea | `16.8 cm2` | **`0.00 cm2`** | `10.8 x 156.0 x 1.0` |

## Wiring and Assembly Guide

1. Feed a thin 3 wire lead (`22 AWG` JST or silicone wire for `5V` addressable LEDs) from the rear inner heel `ESP32` exit notch up through the `7.4 mm` internal tunnel in the rear cathedral leg until it emerges inside the waist mortise.
2. Thread the wire straight up through the `8.0 mm` vertical bore in the Upper Cradle waist tenon into the Top LED Cove.
3. Peel and stick `10.0 mm` LED strips into the Bottom LED Coves (left and right runners) and Top LED Cove, solder or snap JST connectors, and press the `1.0 mm` frosted diffusers cleanly into the recessed coves.
4. Dry fit and optionally bond the Upper Cradle tenon into the Lower Base mortise with a drop of medium CA or two part epoxy, slide in the satin brass rear lip, apply `25 x 25 mm` silicone isolation pads, and drop the brass tie bars into the inner dovetail sockets.

## Build Commands

```powershell
python src/polk-cs10-speaker-stand/v4_luxury_led/polk_cs10_v4_luxury_stand.py
& "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" "src/polk-cs10-speaker-stand/v4_luxury_led/polk_cs10_v4_step_freecad.py"
python src/polk-cs10-speaker-stand/v4_luxury_led/preview.py
python project_details/playbooks/svg_to_png.py src/polk-cs10-speaker-stand/v4_luxury_led/preview.svg src/polk-cs10-speaker-stand/v4_luxury_led/thumbnail_schematic.png --width 640
```
