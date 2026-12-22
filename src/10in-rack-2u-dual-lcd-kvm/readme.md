# 10in Rack 2U Dual Vertical 3.5in LCD plus Dual JetKVM Mini Plate

<img src="./thumbnail.png" width="380" alt="10in Rack 2U Dual Vertical LCD and Dual JetKVM Mini plates studio render"> <img src="./thumbnail_schematic.png" width="380" alt="10in Rack 2U Dual Vertical LCD and Dual JetKVM Mini Rev 3 schematic">

* Parametric FDM printable 2U faceplate pairing 2x caliper measured vertical 3.5in AIDA64 / SmartCool USB LCDs (`56.14 x 86.24 x 7.80 mm` portrait) in the center with 2x JetKVM Mini units (`42 x 42 x 22.9 mm`) on the outer flanks.
* **Rev 3 Final (All 4 vent styles synced)**:
  * Standard `88.10 mm` 2U plate height with a **stepped `1.80 mm` LCD front lip** inside the rigid `4.00 mm` plate (brings both AIDA64 screens `2.20 mm` forward, near flush beside the JetKVM Minis, zero ear flex, zero overhangs).
  * Pushed bays outward to **`220.00 mm`** rear tray width (`1.12 mm/side` clear inside confirmed `8.75 in` / `222.25 mm` rails), opening a **`7.36 mm` LCD to LCD center gap** (`6.00 mm` center wall) and **`5.18 mm` LCD to Mini divider gaps** (`4.00 mm` divider walls).
  * **Widened `40.0 mm` cable notches on both long walls** of every LCD bay (`Y = -20.0..+20.0 mm`, `Z >= 2.60 mm`) plus open `41.50 mm` bottom center USB C relief (`Z >= 2.60 mm`). Center wall notch is open rear; divider wall windows use `45°` upper chamfers preserving an `8.10 mm` solid rear Mini wall beam.
  * Smooth `57.50 mm` drop in LCD pockets (`+0.68 mm/side` clearance), `1.40 mm` bottom corner rest ledges, completely open top (`0.46 mm` clear under plate top).
* **Upgraded Curved Omega Retainer Clip (Rev 4 Fix, fits Rev 3 printed plate + both sibling 3.5in trays)**: Longer **`62.70 mm` span** (`2.60 mm` deep tenons per side, over `2x` prior depth), snugger `3.30 x 7.80 mm` fit inside the `3.70 x 8.40 mm` wall slots, and **curved forward leaf spring wings** (`0.50 mm` active preload cresting at `Z = 9.10 mm` against the `Z = 9.60 mm` rear of the `7.80 mm` LCD) to keep displays locked flush when standing vertically.
* **JetKVM Mini bays preserved**: Strictly equal to or larger than Rev 1 (`43.00 x 43.00 mm` pocket, `+0.10 mm/side` gentle outward relief, same `34.0 mm` stepped window, bilateral button slots, rear tie loops, and 4 corner snap hooks).

## Previews

<img src="./previews/front_isometric.png" width="520" alt="Front isometric studio render showing dual vertical LCD bays, outer JetKVM Mini bays, and Warren truss vents">
<img src="./previews/rear_truss_isometric.png" width="520" alt="Rear isometric studio render showing smooth LCD pockets, bottom corner rest ledges, widened 40 mm notches, clip slots, gussets, and ear hex pockets">
<img src="./previews/lcd_retainer_and_coupon.png" width="640" alt="Upgraded curved Omega spring retainer clip, Rev 3 single bay LCD test coupon, and assembled rear view with two curved clips seated">
<img src="./previews/decorative_variants_matrix.png" width="640" alt="2x2 studio comparison matrix of all 4 Rev 3 vent styles: Warren truss, Voronoi, Botanical, and Fluid Wave">
<img src="./previews/decorative_variants_closeups.png" width="640" alt="Macro closeups comparing left and right JetKVM Mini flanks across Voronoi, Botanical, and Fluid Wave variants showing non aligned bays">

## All Rev 3 Exports

All four full plates share identical Rev 3 mechanical geometry (`253.00 x 88.10 x 35.80 mm`), stepped `1.80 mm` LCD lips, `40.0 mm` dual notches, `220.00 mm` tray width, and `43.00 mm` JetKVM Mini bays. Only the four `34.0 x 12.0 mm` vent cutouts (`|X| = 69.00..103.00 mm`, `|Y| = 26.50..38.50 mm`) change across styles, with intentionally non aligned bays on every decorative variant.

| Part / Variant | Aesthetic / Role | Exported STL | Volume | Est. PETG Weight | Bed Contact | Genus | Self Supporting | Watertight |
|---|---|---|---|---|---|---|---|---|
| **Baseline (`truss`)** | `50%` Aerospace Warren truss | `exports/Rack_2U_DualLCD_DualKVM_Plate.stl` | `51.83 cm3` | `~65.8 g` | `107.80 cm2` | `32` | `98.06%` | `Error.NoError` (`1` shell) |
| **Biomorphic Voronoi (`voronoi`)** | Raw cellular bone web (`5` top / `6` bottom cells) | `exports/Rack_2U_DualLCD_DualKVM_Voronoi_Plate.stl` | `51.16 cm3` | `~65.0 g` | `106.13 cm2` | `42` | `98.09%` | `Error.NoError` (`1` shell) |
| **Art Nouveau Leaf (`botanical`)** | Ornate curved leaves and vine buds (`min_web >= 2.37 mm`) | `exports/Rack_2U_DualLCD_DualKVM_Botanical_Plate.stl` | `54.13 cm3` | `~68.7 g` | `113.49 cm2` | `40` | `98.07%` | `Error.NoError` (`1` shell) |
| **Zen Fluid Wave (`fluid_wave`)** | Minimalist asymmetric S wave ripples (`min_web = 2.55 mm`) | `exports/Rack_2U_DualLCD_DualKVM_FluidWave_Plate.stl` | `53.23 cm3` | `~67.6 g` | `111.25 cm2` | `36` | `98.10%` | `Error.NoError` (`1` shell) |
| **Curved Omega Clip (Rev 4)** | Flat printed rear retaining bar (`62.70 x 18.90 x 7.80 mm`) | `exports/Rack_2U_DualLCD_DualKVM_RetainerClip.stl` | `1.38 cm3` | `~1.8 g` | `1.77 cm2` | `0` | `100.00%` | `Error.NoError` (`1` shell) |
| **LCD Fit Test Coupon (Rev 3)** | Single bay verification slice (`67.50 x 88.10 x 16.80 mm`) | `exports/Rack_2U_DualLCD_DualKVM_LCD_TestCoupon.stl` | `10.76 cm3` | `~13.7 g` | `19.91 cm2` | `5` | `97.63%` | `Error.NoError` (`1` shell) |

Matching CAD STEP solids are exported alongside every STL (`exports/*.step`).

## Shared Clip Compatibility

The upgraded curved Omega retaining clip (`Rack_2U_DualLCD_DualKVM_RetainerClip.stl`) is **100% interchangeable** across all three AIDA64 3.5in rack plates:

* `src/10in-rack-2u-dual-lcd-kvm` (already printed Rev 3 plate + all 4 vent variants)
* `src/10in-rack-2u-lcd` (Rev 2 dual landscape 3.5in LCD plate)
* `src/10in-rack-lcd-kvm` (Rev 2 single 3.5in LCD + JetKVM Mini plate)

## Print Settings

* **Orientation**:
  * **Full plates & LCD Test Coupon**: Face down with the flat front bezel resting on the build plate (`Z = 0`).
  * **Curved Omega Retainer Clip**: Flat as exported (`Z = 0`, `7.80 mm` tall) so continuous XY perimeters wrap around the curved leaf spring wings and `R10` Omega arch. Print 2 to 4 clips (1 or 2 per LCD bay).
* **Material**: PETG (recommended for snap hook and leaf spring flex plus rack warmth) or ASA.
* **Supports**: None required (`100%` support free). All four plates measure `98.06%` to `98.10%` self supporting, and the curved Omega clip is **`100.00%` self supporting (`0.0 mm2` overhang)**.
* **Nozzle and Layer Height**: `0.4 mm` nozzle at `0.20 mm` layer height.
* **Walls, Top/Bottom, and Infill**: `4` perimeter walls (`1.6 mm`), `5` top and `5` bottom layers, `25%` gyroid infill. (Use `4` walls or `100%` rectilinear on the small clip so the `1.25 mm` spring arch and curved wings print completely solid.)
* **Bed Adhesion / Brim**: `4 to 5 mm` outer brim recommended on the `253.0 x 88.1 mm` full plates; optional on the coupon and clips.

## Verification and Audit

* **Fit checks**: `28/28` automated assertions passed in `dual_lcd_kvm_plate_freecad.py`, including stepped `1.80 mm` lip, `7.36 mm` LCD to LCD gap, `5.18 mm` LCD to Mini gap, `220.00 mm` tray inside `222.25 mm` (`8.75 in`) rails, `2.60 mm` deep clip tenons, `0.50 mm` active forward preload, `1.93%` Omega clip squeeze strain, and `1.73%` Mini hook strain.
* **3D Boolean Collision Audit (`manifold3d`)**:
  * Measured (`56.14 x 86.24 x 7.80 mm`) and oversize (`56.74 x 86.84 x 8.30 mm`) LCDs vs Plate Left, Plate Right, and Test Coupon: **`0.000 mm3`**.
  * Nominal (`42.0 x 42.0 x 22.9 mm`) and oversize (`42.4 x 42.4 x 23.1 mm`) JetKVM Minis vs both bays: **`0.000 mm3`**.
  * Curved Omega clips vs plate walls AND neighbor clip across the `6.00 mm` center wall: **`0.000 mm3`**.
  * Active forward bow preload engagement against the `Z = 9.60 mm` rear of the `7.80 mm` LCD: **`40.12 mm3`** elastic contact zone (`0.50 mm` preload keeping the display locked flush vertically).
  * Virtual `6.6 mm` thick USB C cable clearance envelopes exiting center notch, both divider notches, and both bottom center reliefs: **`0.000 mm3`**.
* **Watertightness**: All 6 STLs report `Error.NoError` and `1` connected component.

## Rack Mounting

* **Holes**: 4x `12 x 8 mm` lateral slots (`+/-2 mm` horizontal wiggle) on `236.5 x 76.20 mm` centers at the top most and bottom most EIA 310 holes of the 2U span (`Y = +/-38.10 mm`, `1.95 mm` solid top and bottom rim web, `2.25 mm` outer horizontal web) for RackStuds in square hole front rails.
* **Install**: Load both JetKVM Minis from the rear until their four corner hooks click. Drop both AIDA64 LCDs straight into the smooth `57.50 mm` pockets resting on the `1.40 mm` bottom corner ledges, squeeze the rear thumb ears of 1 or 2 curved Omega clips per bay to slip both `2.60 mm` tenons into the wall slots, route cables through the widened `40.0 mm` notches or open bottom center, and mount on 4 RackStuds.

## Build and Files

* Live FreeCAD reload launcher: [`live_10in_rack_2u_dual_lcd_kvm.py`](../live/live_10in_rack_2u_dual_lcd_kvm.py).
* Build all four variants plus clip and coupon: `$env:RACK_VENT_STYLE="all"; & "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" src\10in-rack-2u-dual-lcd-kvm\dual_lcd_kvm_plate_freecad.py`.
* `preview.py` -> `preview.svg` -> `thumbnail.png` (`640 px` wide dark schematic).
* `previews/`: `front_isometric.png`, `rear_truss_isometric.png`, `lcd_retainer_and_coupon.png`, `decorative_variants_matrix.png`, and `decorative_variants_closeups.png`.
* `exports/`: STEP and STL pairs for `Plate`, `Voronoi_Plate`, `Botanical_Plate`, `FluidWave_Plate`, `RetainerClip`, and `LCD_TestCoupon`.
* Native CAD source: `Rack_2U_DualLCD_DualKVM.FCStd`.
