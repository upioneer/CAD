# 10in Rack 2U Dual Vertical 3.5in LCD plus Dual JetKVM Mini Plate

<img src="./thumbnail.png" width="380" alt="10in Rack 2U Dual Vertical LCD and Dual JetKVM Mini Rev 4 studio render"> <img src="./thumbnail_schematic.png" width="380" alt="10in Rack 2U Dual Vertical LCD and Dual JetKVM Mini Rev 4 schematic">

* Parametric FDM printable 2U faceplate pairing 2x caliper measured vertical 3.5in AIDA64 / SmartCool USB LCDs (`56.14 x 86.24 x 7.80 mm` portrait) in the center with 2x JetKVM Mini units (`42 x 42 x 22.9 mm`) on the outer flanks.
* **Rev 4 Final (All 4 vent styles synced)**:
  * **Strengthened continuous `20.00 mm` deep bottom stiffening beam**: Bridges both LCD bays across all 3 walls (`X = -64.50..+64.50 mm`), stiffening the center against flex. Flanking solid walls grew from `8.0 mm` to **`17.75 mm` per side** with a **`45 deg` self supporting rear flange ramp** (`Z = 10.50..12.60 mm`) up to a `3.50 mm` tall rear beam (`Z = 12.60..20.00 mm`).
  * **Centered `22.0 mm` chamfered bottom USB C slots**: Open down to **`Z = 2.20 mm`** and up to **`Z = 14.50 mm`** (with `45 deg` top chamfers) to fit wide or shallow bottom USB C connectors while keeping an unbroken **`5.50 x 3.50 mm`** continuous rear stiffening beam (`Z = 14.50..20.00 mm`).
  * **Full width rigid sliding cross bar (replaces Omega clips)**: One single `147.75 x 8.50 x 7.80 mm` flat printed bar slides horizontally through all 3 wall slots (`Y = +/-31.0 mm`, `Z = 8.90..13.15 mm`, shifted **`1.25 mm` closer to the front face** to close uneven top bezel gaps). Ties center and divider walls into a rigid ladder frame without touching the JetKVM Minis (`2.80 mm` clear).
  * **Positive dual end retention plus integrated leaf spring pads**: `+X` **T head stop** (`X = +64.75..+73.75 mm`, `Z = 9.75..17.50 mm`) acts as hard stop and thumb grip; `-X` **split tip ramped detent barb** (`Z = 13.70 mm` catch, `1.17%` latch strain) clicks open behind the far `-64.50 mm` divider wall. Rigid spine (`Z = 9.75..12.95 mm`) clears `7.90 mm` LCDs while two integrated **leaf spring pressure pads** (`34.0 mm` span, `1.00 mm` thick, cresting at `Z = 9.00 mm`, `0.73%` strain) absorb bezel tilt across shallow (`7.40 mm`) and nominal (`7.80 mm`) displays.
  * **Lowered outer rear gusset ribs**: Dropped `GUSSET_Z_ROOT_MM` from `12.0 mm` to **`8.4 mm`** so the horizontal cross bar slides straight through all 3 walls completely unobstructed.
  * Standard `88.10 mm` 2U height, stepped `1.80 mm` LCD lips, `220.00 mm` tray width (`8.75 in` rails), `40.0 mm` side cable notches, smooth `57.50 mm` drop in LCD pockets, open top (`0.46 mm` clear under plate top), and preserved `43.00 x 43.00 mm` JetKVM Mini bays.

## Previews

<img src="./previews/rev4_inspection.png" width="640" alt="Rev 4 visual inspection sheet showing rear 20 mm bottom beam, flat printed sliding cross bar, and assembled rear view with both bars locked">
<img src="./previews/front_isometric.png" width="520" alt="Front isometric studio render showing dual vertical LCD bays, outer JetKVM Mini bays, and Warren truss vents">
<img src="./previews/decorative_variants_matrix.png" width="640" alt="2x2 studio comparison matrix of all 4 vent styles: Warren truss, Voronoi, Botanical, and Fluid Wave">
<img src="./previews/decorative_variants_closeups.png" width="640" alt="Macro closeups comparing left and right JetKVM Mini flanks across Voronoi, Botanical, and Fluid Wave variants showing non aligned bays">

## All Rev 4 Exports

All four full plates share identical Rev 4 mechanical geometry (`253.00 x 88.10 x 35.80 mm`), `20.00 mm` continuous bottom stiffening beam, `22.0 mm` chamfered bottom USB C slots, stepped `1.80 mm` LCD lips, `40.0 mm` dual side notches, lowered `8.4 mm` gussets, `Z = 8.90..13.15 mm` cross bar slots, `220.00 mm` tray width, and `43.00 mm` JetKVM Mini bays. Only the four `34.0 x 12.0 mm` vent cutouts (`|X| = 69.00..103.00 mm`, `|Y| = 26.50..38.50 mm`) change across styles.

| Part / Variant | Aesthetic / Role | Exported STL | Volume | Est. PETG Weight | Bed Contact | Tris | Self Supporting | Watertight |
|---|---|---|---|---|---|---|---|---|
| **Baseline (`truss`)** | `50%` Aerospace Warren truss | `exports/Rack_2U_DualLCD_DualKVM_Plate.stl` | `55.06 cm3` | `~69.9 g` | `107.80 cm2` | `6,692` | `98.00%` | `Error.NoError` (`1` shell) |
| **Biomorphic Voronoi (`voronoi`)** | Raw cellular bone web (`5` top / `6` bottom cells) | `exports/Rack_2U_DualLCD_DualKVM_Voronoi_Plate.stl` | `54.39 cm3` | `~69.1 g` | `106.13 cm2` | `9,156` | `98.02%` | `Error.NoError` (`1` shell) |
| **Art Nouveau Leaf (`botanical`)** | Ornate curved leaves and vine buds (`min_web >= 2.37 mm`) | `exports/Rack_2U_DualLCD_DualKVM_Botanical_Plate.stl` | `57.35 cm3` | `~72.8 g` | `113.49 cm2` | `29,506` | `98.04%` | `Error.NoError` (`1` shell) |
| **Zen Fluid Wave (`fluid_wave`)** | Minimalist asymmetric S wave ripples (`min_web = 2.55 mm`) | `exports/Rack_2U_DualLCD_DualKVM_FluidWave_Plate.stl` | `56.45 cm3` | `~71.7 g` | `111.25 cm2` | `24,578` | `98.05%` | `Error.NoError` (`1` shell) |
| **Sliding Cross Bar (Rev 4)** | Flat printed full width bar (`147.75 x 8.50 x 7.80 mm`) | `exports/Rack_2U_DualLCD_DualKVM_RetainerBar.stl` | `3.83 cm3` | `~4.9 g` | `4.91 cm2` | `656` | `100.00%` | `Error.NoError` (`1` shell) |
| **LCD Fit Test Coupon (Rev 4)** | Single bay verification slice (`67.50 x 88.10 x 20.00 mm`) | `exports/Rack_2U_DualLCD_DualKVM_LCD_TestCoupon.stl` | `12.51 cm3` | `~15.9 g` | `19.91 cm2` | `440` | `97.07%` | `Error.NoError` (`1` shell) |

Matching CAD STEP solids are exported alongside every STL (`exports/*.step`).

## Print Settings

* **Orientation**:
  * **Full plates and LCD Test Coupon**: Face down with the flat front bezel resting on the build plate (`Z = 0`).
  * **Sliding Cross Bar (`RetainerBar`)**: Flat as exported (`Z = 0`, `7.80 mm` tall) so continuous XY perimeters wrap around the dual leaf spring pressure pads, spine, T head stop, and split tip detent arm. Print **2 bars per plate** (one top at `Y = +31.0 mm`, one bottom at `Y = -31.0 mm`).
* **Material**: PETG (recommended for snap hook, leaf pad, and detent barb flex plus rack warmth) or ASA.
* **Supports**: None required (`100%` support free). All four plates measure `98.00%` to `98.05%` self supporting, the test coupon measures `97.07%`, and the sliding cross bar is **`100.00%` self supporting (`0.0 mm2` overhang)**.
* **Nozzle and Layer Height**: `0.4 mm` nozzle at `0.20 mm` layer height.
* **Walls, Top/Bottom, and Infill**: `4` perimeter walls (`1.6 mm`), `5` top and `5` bottom layers, `25%` gyroid infill. Use `4` walls or `100%` rectilinear infill on the cross bar so the `1.00 mm` leaf spring pads and `1.15 mm` split tip detent arm print completely solid.
* **Bed Adhesion / Brim**: `4 to 5 mm` outer brim recommended on the `253.0 x 88.1 mm` full plates; optional on the coupon and cross bars.

## Verification and Audit

* **Fit checks**: `31/31` automated assertions passed in `dual_lcd_kvm_plate_freecad.py`, including `22.0 mm` bottom USB C slot, `17.75 mm` flanking bottom walls, `5.50 mm` continuous rear beam depth, `45 deg` ramp clearing oversize `8.30 mm` LCD, `3.65 mm` slot rear wall bridge, gusset clearance (`Z = 8.03 mm` at `Y = 25.0 mm`), leaf pad crest clearing `Z = 8.90 mm` slot, `0.73%` leaf pad strain, `1.17%` exit barb strain, and `33.65 mm` seated gusset clearance.
* **Exact FreeCAD B Rep Collision Audit**:
  * Nominal (`56.14 x 86.24 x 7.80 mm`) and oversize (`56.74 x 86.84 x 8.30 mm`) LCDs vs Plate Left and Right: **`0.0000 mm3`**.
  * Nominal (`42.0 x 42.0 x 22.9 mm`) and oversize (`42.4 x 42.4 x 23.1 mm`) JetKVM Minis vs both bays: **`0.0000 mm3`**.
  * Seated top (`Y = +31 mm`) and bottom (`Y = -31 mm`) cross bars vs Plate walls, bottom beam, and gussets: **`0.0000 mm3`**.
  * Full horizontal slide in sweep (`dx = +20, +40, +60, +80, +100, +120 mm` with exit barb compressed) confirming unobstructed clearance past lowered gussets: **`0.0000 mm3`**.
  * Rigid spine (`Z >= 9.75 mm`) vs oversize `7.90 mm` LCD (`Z_rear = 9.70 mm`): **`0.0000 mm3`**.
  * Active forward leaf pad preload contact volume: **`11.85 mm3`** against shallow `7.40 mm` LCD (`Z_rear = 9.20 mm`) and **`67.28 mm3`** against nominal `7.80 mm` LCD (`Z_rear = 9.60 mm`).
  * Bulky (`14.0 x 20.0 x 10.0 mm`, `Z = 2.25..12.25 mm`) and shallow (`18.0 x 20.0 x 8.0 mm`, `Z = 2.25..10.25 mm`) bottom USB C plug envelopes in both bays: **`0.0000 mm3`**.
* **Watertightness**: All 6 Rev 4 STLs report `solid=True`, `non_manifold=False`, and `1` connected component.

## Rack Mounting

* **Holes**: 4x `12 x 8 mm` lateral slots (`+/-2 mm` horizontal wiggle) on `236.5 x 76.20 mm` centers at the top most and bottom most EIA 310 holes of the 2U span (`Y = +/-38.10 mm`, `1.95 mm` solid top and bottom rim web, `2.25 mm` outer horizontal web) for RackStuds in square hole front rails.
* **Install**: Load both JetKVM Minis from the rear until their four corner hooks click. Drop both AIDA64 LCDs straight into the smooth `57.50 mm` pockets resting on the `1.40 mm` bottom edge behind the `2.10 mm` tall bottom flange lip. Slide one full width `RetainerBar` straight through all 3 wall slots at `Y = +31.0 mm` and one at `Y = -31.0 mm` from the `+X` entry side until the T head seats at the divider wall and the split tip detent barb clicks open past the far `-64.50 mm` divider wall. Route USB C cables through the `40.0 mm` side notches or centered `22.0 mm` bottom slots, and mount on 4 RackStuds.

## Build and Files

* Live FreeCAD reload launcher: [`live_10in_rack_2u_dual_lcd_kvm.py`](../live/live_10in_rack_2u_dual_lcd_kvm.py).
* Build all four variants plus cross bar and coupon: `$env:RACK_VENT_STYLE="all"; & "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" src\10in-rack-2u-dual-lcd-kvm\dual_lcd_kvm_plate_freecad.py`.
* `preview.py` -> `preview.svg` -> `thumbnail_schematic.png` (`640 px` wide dark schematic).
* `thumbnail.png` (`640 x 640` Blender 4.5 Cycles studio hero render).
* `previews/`: `rev4_inspection.png`, `front_isometric.png`, `rear_truss_isometric.png`, `lcd_retainer_and_coupon.png`, `decorative_variants_matrix.png`, and `decorative_variants_closeups.png`.
* `exports/`: STEP and STL pairs for `Plate`, `Voronoi_Plate`, `Botanical_Plate`, `FluidWave_Plate`, `RetainerBar`, and `LCD_TestCoupon`.
* Native CAD source: `Rack_2U_DualLCD_DualKVM.FCStd`.
