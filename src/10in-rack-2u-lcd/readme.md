# 10in Rack 2U Dual 3.5in LCD Tray Plate

<img src="./thumbnail.png" width="380" alt="10in Rack 2U Dual 3.5in LCD Tray Plate and Omega clips studio render"> <img src="./thumbnail_schematic.png" width="380" alt="10in Rack 2U Dual 3.5in LCD Tray Plate Rev 2 schematic">

* Parametric FDM printable 2U faceplate for 10in mini racks. Holds 2x caliper measured cased 3.5in AIDA64 / SmartCool USB LCDs (`86.24 x 56.14 x 7.80 mm` landscape) side by side.
* **Rev 2 Upgrade (Matched to verified `10in-rack-2u-dual-lcd-kvm` Rev 3)**:
  * **Stepped `1.80 mm` front LCD lip** inside the rigid `4.00 mm` plate (brings both displays `2.20 mm` forward, near flush, zero ear flex, zero overhangs).
  * **Smooth hook free pockets (`87.60 x 57.50 mm`, `+0.68 mm/side`)** with a **`6.00 mm` center wall** (`7.36 mm` LCD to LCD USB C gap) and `4.00 mm` outer/top/bottom walls.
  * **Shared Option 1 curved Omega spring retaining bar**: Slots at `bay center +/-26.0 mm` (`8.40 x 3.70 mm`, `Z = 10.15..13.85 mm`) accept the exact same interchangeable `62.70 mm` curved retaining clip (`2.60 mm` deep tenons, `0.50 mm` active forward preload, `1.38 cm3` / `~1.8 g` PETG) used on all three AIDA64 3.5in plates.
  * **Widened `Z >= 2.60 mm` open rear USB C notches on every wall**: `40.0 mm` tall on all 3 vertical walls and `34.0 mm` wide centered on top and bottom walls.

## How It Holds

* **Front**: Bezel windows (`77.0 x 52.0 mm`, centered on the `(+2.95, 0.00)` offset active area) keep `1.67 mm` thin side lip (`0.99 mm` worst case shifted), `7.57 mm` thick side lip, `2.07 mm` top/bottom lip (`1.39 mm` shifted), and `1.50 mm` active margin (`0.82 mm` worst case shifted).
* **Rear**: Drop both displays straight into the smooth `87.60 x 57.50 mm` pockets from the rear, then squeeze and snap 1 or 2 curved Omega clips vertically across each bay.

## Print Settings

* **Orientation**: Face down with the bezel front flat on the build plate (`Z = 0`, `139.45 cm2` bed contact). Print **Omega retainer clips flat** (`Z = 0`, `7.80 mm` tall) with `4` walls or `100%` infill so the curved spring bow prints solid.
* **Material**: PETG (recommended for Omega clip flex and rack warmth) or ASA.
* **Supports**: None required (`100%` support free; plate `99.03%` self supporting, clip `100.00%` self supporting).
* **Nozzle and Layer Height**: `0.4 mm` nozzle at `0.20 mm` layer height.
* **Walls, Top/Bottom, and Infill**: `4` perimeter walls (`1.6 mm`), `5` top and `5` bottom layers, `25%` gyroid infill.
* **Bed Adhesion / Brim**: `4 to 5 mm` outer brim recommended on the `253.0 x 88.1 mm` plate.
* **Exported Files / Volumes**:
  * `exports/Rack_2U_DualLCD_Plate.stl` (`1,508` tris, `63.94 cm3`, `~81.2 g` PETG, `Error.NoError` single shell)
  * `exports/Rack_2U_DualLCD_RetainerClip.stl` (`524` tris, `1.38 cm3`, `~1.8 g` PETG, `Error.NoError` single shell)

## Verification

* `10/10` automated FreeCAD fit checks passed.
* `manifold3d` 3D boolean audit: **`0.000 mm3`** collision for measured (`86.24 x 56.14 x 7.80 mm`) and oversize (`86.84 x 56.74 x 8.30 mm`) LCDs and seated curved Omega clips against top/bottom walls.

## Rack Mounting

* **Holes**: 4x `12 x 8 mm` lateral slots (`+/-2 mm` horizontal wiggle) on `236.5 x 76.20 mm` centers at the top most and bottom most EIA 310 holes of the 2U span (`1.95 mm` vertical rim web).
* **Fit**: `253.00 x 88.10 x 16.80 mm`; tray body `189.20 mm` wide clears `222.25 mm` (`8.75 in`) rails with generous margin.

## Build and Files

* Live watcher: [`live_10in_rack_2u_lcd.py`](../live/live_10in_rack_2u_lcd.py).
* Headless build: `"C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" src\10in-rack-2u-lcd\rack_plate_freecad.py`.
* `preview.py` -> `preview.svg` -> `thumbnail.png`.
* `exports/`: `Rack_2U_DualLCD_Plate.step/.stl` and `Rack_2U_DualLCD_RetainerClip.step/.stl`.
