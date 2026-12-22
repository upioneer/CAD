# 10in Rack 2U LCD + JetKVM Mini Console Plate

<img src="./thumbnail.png" width="380" alt="10in Rack 2U LCD and JetKVM Mini plates studio render"> <img src="./thumbnail_schematic.png" width="380" alt="10in Rack 2U 3.5in and 5.0in LCD plus JetKVM Mini schematics">

Individual full height schematics preserved: [`thumbnail_35.png`](./thumbnail_35.png) and [`thumbnail_50.png`](./thumbnail_50.png).

* Parametric FDM printable 2U faceplate pairing 1x USB LCD with 1x JetKVM Mini (`42 x 42 x 22.9 mm`).
* Two variants from one script: `RACK_SCREEN=3.5` (default, Rev 2 caliper measured `86.24 x 56.14 x 7.80 mm` LCD) or `RACK_SCREEN=5.0` (`122 x 78 x 10 mm` LCD, unchanged).
* **3.5in Rev 2 Upgrade (Matched to verified `10in-rack-2u-dual-lcd-kvm` Rev 3)**:
  * **Stepped `1.80 mm` front LCD lip** inside the rigid `4.00 mm` plate (brings the 3.5in display `2.20 mm` forward, near flush beside the JetKVM Mini, zero overhangs).
  * **Smooth hook free LCD pocket (`87.60 x 57.50 mm`, `+0.68 mm/side`)** with `4.00 mm` divider, outer, top, and bottom walls.
  * **Shared Option 1 curved Omega spring retaining bar**: Slots at `lcd_mcx +/-26.0 mm` (`8.40 x 3.70 mm`, `Z = 10.15..13.85 mm`) accept the exact same interchangeable `62.70 mm` curved retaining clip (`2.60 mm` deep tenons, `0.50 mm` active forward preload, `1.38 cm3` / `~1.8 g` PETG) used on all three AIDA64 3.5in plates.
  * **Widened `Z >= 2.60 mm` USB C cable notches**: `34.0 mm` wide top/bottom, `40.0 mm` tall outer wall, and `45°` chamfered `40.0 mm` divider wall window preserving an `8.10 mm` solid rear Mini wall beam.
  * **JetKVM Mini pocket**: Gently widened `+0.10 mm/side` on 3.5in to `43.00 x 43.00 mm` (strictly `>=` prior size everywhere, same `34.0 mm` stepped window, bilateral button slots, flip mountable `180°`).

## Print Settings

* **Orientation**: Face down with the bezel front flat on the build plate (`Z = 0`; `163.76 cm2` bed contact on 3.5in). Print **Omega retainer clips flat** (`Z = 0`, `7.80 mm` tall) with `4` walls or `100%` infill.
* **Material**: PETG (recommended for Omega clip flex and rack warmth) or ASA.
* **Supports**: None required (`100%` support free; 3.5in plate `98.48%`, 5.0in plate `98.63%`, clip `100.00%` self supporting).
* **Nozzle and Layer Height**: `0.4 mm` nozzle at `0.20 mm` layer height.
* **Walls, Top/Bottom, and Infill**: `4` perimeter walls (`1.6 mm`), `5` top and `5` bottom layers, `25%` gyroid infill.
* **Bed Adhesion / Brim**: `4 to 5 mm` outer brim recommended on the `253.0 x 88.1 mm` plate.
* **Exported Files / Volumes**:
  * `exports/Rack_2U_LCDKVM_35_Plate.stl` (`2,384` tris, `75.86 cm3`, `~96.3 g` PETG, `Error.NoError` single shell)
  * `exports/Rack_2U_LCDKVM_35_RetainerClip.stl` (`524` tris, `1.38 cm3`, `~1.8 g` PETG, `Error.NoError` single shell)
  * `exports/Rack_2U_LCDKVM_50_Plate.stl` (`2,484` tris, `65.69 cm3`, `~83.4 g` PETG, `Error.NoError` single shell)

## Verification

* `10/10` automated FreeCAD fit checks passed on both `3.5` and `5.0` builds.
* `manifold3d` 3D boolean audit on 3.5in: **`0.000 mm3`** collision for measured (`86.24 x 56.14 x 7.80 mm`) and oversize (`86.84 x 56.74 x 8.30 mm`) LCDs, nominal and oversize JetKVM Minis, and both seated curved Omega clips.

## Rack Mounting

* **Holes**: 4x `12 x 8 mm` lateral slots (`+/-2 mm` horizontal wiggle) on `236.5 x 76.20 mm` centers at the top most and bottom most EIA 310 holes of the 2U span (`1.95 mm` vertical rim web).
* **Fit**: `253.00 x 88.10 x 35.80 mm`; tray clears `222.25 mm` (`8.75 in`) rails cleanly.

## Build and Files

* Live watcher: [`live_10in_rack_lcd_kvm.py`](../live/live_10in_rack_lcd_kvm.py).
* Headless build: `freecadcmd kvm_plate_freecad.py` (`$env:RACK_SCREEN="5.0"` for 5in, optional `RACK_LABEL`).
* `preview.py` -> `preview_35.svg` / `preview_50.svg` -> `thumbnail_35.png` / `thumbnail_50.png`.
* `exports/`: STEP and STL pairs for `35_Plate`, `35_RetainerClip`, and `50_Plate`.
