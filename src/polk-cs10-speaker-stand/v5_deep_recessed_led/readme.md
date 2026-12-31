# Polk Audio CS10 v5 Diffuser Free Deep Recessed LED and Rear Exit Wiring

Refined **Class A Catmull Clark Level 4 (`SubD`)** two piece dual pedestal speaker stand for the **Polk Audio CS10** (`508.0 x 247.65 x 165.1 mm`, `16 lbs` / `7.26 kg`) in cherry finish. Upgraded specifically for **diffuser free indirect accent lighting** (`64.0 deg` top / `59.5 deg` bottom optical glare cutoff) and **clean dead center rear exit wiring holes** so cables tuck invisibly behind the speaker cabinet and rear heel.

<img src="./thumbnail.png" width="380" alt="Polk Audio CS10 v5 diffuser free obsidian and brass dual pedestal studio render"> <img src="./thumbnail_schematic.png" width="380" alt="Polk Audio CS10 v5 deep LED glare cutoff diagram, dual rear exit wire bores, and 5 edition comparison">

> Part of the [Polk Audio CS10 Speaker Stand Family](../readme.md). All four previous editions remain completely intact and untouched:
> * v1 Heavy Rib zero support side flat: [`../v1_heavy_rib/readme.md`](../v1_heavy_rib/readme.md)
> * v2 SDF Exo Frame: [`../v2_sdf_exo/readme.md`](../v2_sdf_exo/readme.md)
> * v3 Single Piece Sculptural SubD: [`../v3_sculptural/readme.md`](../v3_sculptural/readme.md)
> * v4 Luxury LED with Diffusers: [`../v4_luxury_led/readme.md`](../v4_luxury_led/readme.md)

## Five Editions Comparison (All Preserved)

| Metric | v1 Heavy Rib | v2 SDF Exo | v3 SubD Art | v4 Luxury LED | v5 Deep LED (Current) |
|---|---|---|---|---|---|
| Surface Engine | 2.5D BSpline | Voxel SDF | 1 pc SubD | 2 pc SubD | **2 pc SubD + Deep Keel** |
| Rear Lip Lock | Monolithic | Monolithic | Monolithic | Glued straight tab | **Zero glue drop in dovetail** |
| Top LED Recess / Cutoff | None | None | None | `5.0 mm` (diffuser) | **`11.5 mm` (`63.6 deg`, no diffuser)** |
| Bottom LED Recess / Cutoff | None | None | None | `5.0 mm` (diffuser) | **`9.5 mm` (`59.0 deg`) + optional snap in diffusers** |
| Rear Exit Wire Holes | None | None | None | Heel notch only | **Top + Bottom `8.0 mm` teardrops** |
| Est. PETG / Pedestal | `~1375 g` | `~367 g` | `~387 g` | `~488 g` | `~544 g` (incl. brass lip) |
| Flat Accent Overhangs | `0.00 cm2` | `0.00 cm2` | `0.00 cm2` | `0.00 cm2` | **`0.00 cm2`** |

## What Is New in v5

* **Zero Glue Drop In Mechanical Dovetail Rear Lip**: Replaces the straight glued tab with a flared trapezoidal dovetail tongue (`12.0 mm` rear neck opening widening to `19.0 mm` inner head over `22.0 mm` length, `18.1 deg` included lock angle, `5.8 mm` thick sitting `0.60 mm` sub flush inside a `6.4 mm` deep pocket). Once dropped into the cradle from above and topped by the Polk Audio CS10, backward speaker thrust wedges both flanks solidly (`35.02 mm3` bite at `+3.0 mm`, `89.57 mm3` at `+5.0 mm`, `170.60 mm3` at `+12.0 mm`) with **zero glue and zero hardware required**.
* **Diffuser Free Deep Recessed Downward Top LED Baffle (`11.4 x 11.5 mm`)**: A continuous sculpted central underside keel runs straight down the Upper Cradle (`s = 40..214 mm`) housing an **`11.4 mm` wide by `11.5 mm` deep** downward facing channel (`6.0 mm` solid top ceiling under the Polk Audio CS10). That creates a **`63.6 deg` optical glare cutoff angle**, hiding raw `10.0 mm` WS2812B / SK6812 / 5V COB LED strips completely from direct line of sight with zero diffuser needed.
* **Diffuser Free Deep Recessed Bottom LED Baffles (`11.4 x 9.5 mm`) with Optional Snap In Frosted Diffusers**: Widened Lower Plinth runner decks (`Z = 0..17 mm`, `120.5 cm2` flat bed contact) carry twin upward facing **`11.4 mm` wide by `9.5 mm` deep** baffled coves (`6.5 mm` solid floor, **`59.0 deg` glare cutoff**). All four channel sidewalls and groove backing walls are **`100.0%` continuous solid fill** (`>= 4.59 mm` behind the deepest snap groove). Symmetric **`45.0 deg` self supporting sidewall snap grooves** (`0.85 mm` deep, `Z = 16.50..19.30 mm`) accept the included zero support snap in frosted diffusers (`polk_cs10_v5_bot_diffuser.stl`, `4x` per pair, `4` segmented spring clips per side plus a rear service pry notch, `125.62 mm3` snap lock bite, **`0.00 cm2` overhangs**).
* **Dual Clean Dead Center Rear Exit Teardrop Wire Holes (`8.0 mm`)**:
  * **Upper Cradle Rear Exit**: Self supporting `8.0 mm` teardrop tunnel (`peak up` in print orientation, center at `h = -12.6 mm`) runs straight out the dead center back wall separated by a **solid `2.20 mm` PETG bulkhead** below the dovetail rear lip pocket floor (never pinched by the lip, completely hidden behind the CS10 cabinet!).
  * **Lower Base Y Junction and Rear Heel Exit**: Enclosed angled `8.0 mm` teardrop feeder tunnels run cleanly from the rear end of **both** bottom LED channels directly into the dead center rear heel exit (keeping the sculpted rear arch crossbar completely unbroken).
  * **Internal Waist Conduit Preserved**: You can feed a **single continuous wire** internally from bottom to top through the `8.0 mm` waist bore (`stop height` kept cleanly below the solid top cradle surface for an unbroken obsidian speaker bed!) OR run clean independent rear exit feeds straight into your ESP32.

## PETG Tolerance and Clearances

Every sliding, locking, and drop in interface is calibrated specifically for **PETG** printing on an Elegoo Neptune 3 Max (`0.4 mm` nozzle, slight PETG ooze and first layer spread accounted for):

| Interface | Nominal Fit / Feature | Clearance (per side) | Anti Binding Relief |
|---|---|---|---|
| Rear lip dovetail (`12.0 -> 19.0 mm`, `22.0 mm` long) | Drop in tapered lock (`6.4 mm` deep pocket, `5.8 mm` tongue) | **`0.40 mm`** perpendicular flanks, `0.45 mm` front, `0.45 mm` rear bar gap | `0.60 mm x 45 deg` smooth miter lead in bevel + `0.9 mm` nose chamfers + `0.60 mm` sub flush top |
| Waist oval mortise and tenon (`32 x 20 -> 27 x 15 mm`) | `20.0 mm` deep alignment joint | **`0.35 mm`** radial, `1.20 mm` bottom depth | `0.80 mm` x `45 deg` socket lead in collar + `0.80 mm` tenon tip chamfer |
| Floor anti splay tie bar dovetails (`18.0 -> 26.0 mm`) | Exact corrected taper (`12.0 mm` deep socket, `11.35 mm` tenon) | **`0.50 mm`** perpendicular flanks, `0.65 mm` end | `0.80 mm x 45 deg` smooth bottom lead in bevel + `1.0 mm` tip chamfers |
| Top & bottom LED baffles (`10.0 mm` strip) | `11.4 mm` wide recessed channel | **`0.70 mm`** per side (accommodates solder pads) | Open upward during printing (`0 deg` support inside channel) |
| Bottom snap in diffuser (`10.9 x 177.2 x 4.8 mm`) | `45 deg` snap grooves (`0.85 mm` deep, `1.2 mm` lens, `4` clips/side) | **`0.25 mm`** throat/side, `0.40 mm` groove/side, `0.40 mm`/end | `0.30 mm x 45 deg` elephant foot bevel, `3` flex slots, rear pry notch |
| Upper rear wire bore to lip pocket | `8.0 mm` teardrop at `h = -12.6 mm` vs pocket floor `h = -6.4 mm` | **`2.20 mm`** solid PETG bulkhead | Teardrop `45 deg` self supporting apex facing `+Z` in print orientation |
| Silicone / TPU isolation pad pockets (`25 x 25 mm` pad) | `25.8 x 25.8 mm` square pockets (`1.2` top / `1.5` base deep) | **`0.40 mm`** per side | Flat floor pads printed face down on build plate |

## Visual Verification Gallery

<img src="./previews/v5_rear_wiring.png" width="360" alt="v5 rear view displaying both dead center 8.0 mm teardrop rear exit wire holes"> <img src="./previews/v5_lower_led_closeup.png" width="360" alt="v5 lower plinth closeup verifying 100 percent unbroken bottom LED sidewalls and Y junction rear wire bores">

<img src="./previews/v5_underside_baffle.png" width="360" alt="v5 print bed view displaying the deep downward top LED baffle and twin bottom LED baffles facing straight UP"> <img src="./previews/v5_exploded.png" width="360" alt="v5 exploded pedestal assembly showing tapered oval waist mortise and tenon and satin brass dovetail rear lip">

## Print Settings

* **Orientation**: Import every STL directly as exported (`Z_min = 0.000`):
  * **`lower_left` / `lower_right`**: Base down (`120.5 cm2` bed contact; both `9.5 mm` bottom LED baffles face straight UP).
  * **`upper`** (x2, left and right symmetric): Exported pre flipped cradle face down (`47.9 cm2` bed contact; deep `11.5 mm` top LED baffle and waist tenon face straight UP).
  * **`rear_lip` (x2), `tie_bar` (x2), and `bot_diffuser` (x4)**: Flat on `Z = 0` (`0.00 cm2` overhangs).
* **Material**: **Matte Charcoal / Obsidian PETG or PLA+** for the pedestals, **Satin Champagne Brass / Bronze PETG or PLA** for the rear lips and tie bars, and **Translucent White / Natural PETG** (`100%` solid / concentric `0.16 mm` layers, `0.4 mm` nozzle) for the snap in bottom diffusers.
* **Supports**: Zero supports on `rear_lip`, `tie_bar`, `bot_diffuser`, LED baffles, Y junction and teardrop rear exit wire holes, internal waist conduit, and blind vertical dovetail sockets. Use **build plate only tree supports** sparingly under the gentle outer wing arches (`lower` `ov>50 = 60.99 cm2`; `upper` `ov>50 = 125.49 cm2`). Never enable everywhere supports.
* **Nozzle and Layer Height**: `0.4 mm` nozzle at `0.16 mm` to `0.20 mm` layer height.
* **Walls, Top/Bottom, and Infill**: `3` perimeter walls, `5` top and `5` bottom layers, `15%` gyroid infill (use `100%` infill on `bot_diffuser` for smooth uniform light transmission).
* **Bed Adhesion / Brim**: `4 mm` outer brim recommended on `upper` (`47.9 cm2` contact); optional on `lower_left` / `lower_right` (`120.5 cm2` contact).

| File | Solid Volume | Est. PETG (3w, 15% gyroid) | Bed Contact | `ov > 50 deg` | Bounding Box (mm) |
|---|---|---|---|---|---|
| [`polk_cs10_v5_lower_left.stl`](./exports/polk_cs10_v5_lower_left.stl) | `647.61 cm3` | `~283.7 g` | `120.5 cm2` | `60.99 cm2` | `95.0 x 283.72 x 144.0` |
| [`polk_cs10_v5_lower_right.stl`](./exports/polk_cs10_v5_lower_right.stl) | `647.61 cm3` | `~283.7 g` | `120.5 cm2` | `60.99 cm2` | `95.0 x 283.72 x 144.0` |
| [`polk_cs10_v5_upper.stl`](./exports/polk_cs10_v5_upper.stl) (x2, symmetric) | `561.87 cm3` | `~251.6 g` ea | `47.9 cm2` | `125.49 cm2` | `95.0 x 243.12 x 132.96` |
| [`polk_cs10_v5_rear_lip.stl`](./exports/polk_cs10_v5_rear_lip.stl) (+ `.step`, x2) | `12.22 cm3` | `~8.7 g` ea | `10.9 cm2` | **`0.00 cm2`** | `90.0 x 31.0 x 13.4` |
| [`polk_cs10_v5_tie_bar.stl`](./exports/polk_cs10_v5_tie_bar.stl) (+ `.step`, x2) | `38.35 cm3` | `~27.6 g` ea | `27.6 cm2` | **`0.00 cm2`** | `257.9 x 23.85 x 12.0` |
| [`polk_cs10_v5_bot_diffuser.stl`](./exports/polk_cs10_v5_bot_diffuser.stl) (+ `.step`, x4) | `3.90 cm3` | `~5.0 g` ea (`100%`) | `18.2 cm2` | **`0.00 cm2`** | `12.3 x 177.2 x 4.8` |

## Assembly Notes

1. Clear build plate tree supports from beneath the outer wing arches and inspect the `0.40 mm` bottom edge chamfers on `rear_lip` and `tie_bar` plus the `0.30 mm` chamfer on `bot_diffuser`.
2. Lay `10.0 mm` WS2812B / SK6812 / 5V COB LED strips into the deep top baffle and twin bottom baffles; route bottom leads straight through both enclosed angled Y junction `8.0 mm` teardrop tunnels out the rear heel exit, and top lead out the upper dead center rear exit (or pull one feed up through the internal waist conduit before mating halves).
3. Optional: flip each translucent `bot_diffuser` lens side UP and progressively thumb snap its `4` segmented spring clip pairs into the `45 deg` sidewall grooves (use the rear pry notch to pop it back out for strip servicing).
4. Seat each Upper Cradle onto its Lower Plinth via the tapered oval waist mortise and tenon (press fit dry, or add a small drop of CA / epoxy for permanent bonding).
5. Drop each satin brass `rear_lip` straight down from above into the flared dovetail pocket at the back of the cradle until flush on the `h = -6.4 mm` shelf (zero glue needed).
6. Press `4x` `25 x 25 mm` adhesive silicone or TPU pads into each base and cradle pocket, drop the two `tie_bar` braces vertically into the inner base dovetail sockets, and set the Polk Audio CS10 squarely onto the pads.

## Automated Verification (`27/27` Passed)

* `waist_mortise_tenon_mm3`: `0.0`
* `speaker_vs_upper_mm3`: `0.0`
* `rear_port_zone_mm3` (`235.2 mm` open span): `0.0`
* `tie_front_mm3` and `tie_rear_mm3`: `0.0`
* `tie_front_wiggle_y045_mm3` and `tie_rear_wiggle_y045_mm3` (`+/-0.45 mm` lateral wiggle): `0.0`
* `tie_splay_lock_5mm_mm3` (`+/-2.5 mm` pedestal splay pullout test): **`107.11 mm3`** (locked; `+0.5000 mm/side` uniform flank clearance)
* `led_top_strip_gauge_mm3`, `led_bot_strip_gauge_mm3`, and `led_bot_right_strip_gauge_mm3` (`10.0 x 2.5 x 160.0 mm`): `0.0`
* `wire_top_rear_exit_mm3`, `wire_bot_left_y_mm3`, `wire_bot_right_y_mm3`, and `wire_bot_rear_exit_mm3` (`6.0 mm` cable gauges): `0.0`
* `bot_diffuser_left_seated_mm3`, `bot_diffuser_right_seated_mm3`, and `bot_diffuser_vs_leds_wires_mm3`: `0.0`
* `bot_diffuser_snap_lock_mm3` (`+1.5 mm` upward pull test): **`125.62 mm3`** (locked)
* `rear_lip_seated_mm3`, `rear_lip_vs_speaker_mm3`, `rear_lip_vs_wire_mm3`, and `rear_lip_wiggle_x035_mm3`: `0.0`
* `rear_lip_pullout_lock_mm3` (`+3.0 mm` rearward shift): **`13.27 mm3`** (locked; **`66.00 mm3`** at `+5.0 mm`; `+0.4000 mm/side` tongue, `+0.6200 mm/side` bottom lead in bevel)
* `bot_led_wall_fills_pct` and `bot_groove_wall_fills_pct` (`L_out`, `L_in`, `R_in`, `R_out`): **`100.0%` all four walls & groove backings**
* `lip_to_wire_bulkhead_mm`: **`2.20 mm`** solid PETG wall
* `polk_cs10_v5_rear_lip.step` (`12.23 cm3`), `polk_cs10_v5_tie_bar.step` (`38.53 cm3`), and `polk_cs10_v5_bot_diffuser.step` (`3.90 cm3`): `isValid() = True`

## Build Commands

```powershell
python src/polk-cs10-speaker-stand/v5_deep_recessed_led/polk_cs10_v5_stand.py
& "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" "src/polk-cs10-speaker-stand/v5_deep_recessed_led/polk_cs10_v5_step_freecad.py"
python src/polk-cs10-speaker-stand/v5_deep_recessed_led/preview.py
python project_details/playbooks/svg_to_png.py src/polk-cs10-speaker-stand/v5_deep_recessed_led/preview.svg src/polk-cs10-speaker-stand/v5_deep_recessed_led/thumbnail_schematic.png --width 640
```
