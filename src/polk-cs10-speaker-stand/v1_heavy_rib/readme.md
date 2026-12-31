# Polk Audio CS10 Topology Optimized Speaker Stand

Parametric, Q4 SIMP topology optimized (Alien Meter 75%) dual pedestal center channel speaker stand for the **Polk Audio CS10** (`508.0 x 247.65 x 165.1 mm`, `16 lbs` / `7.26 kg`) in cherry finish, designed for zero support side flat FDM printing on the **Elegoo Neptune 3 Max** (`420 x 420 x 500 mm`).

<img src="./thumbnail.png" width="380" alt="Polk Audio CS10 dual pedestal speaker stand Cycles studio render"> <img src="./thumbnail_schematic.png" width="380" alt="Polk Audio CS10 dual pedestal dark technical orthographic schematic">

> Part of the [Polk Audio CS10 Speaker Stand Family](../readme.md). Newer editions remain intact alongside this build:
> * v2 SDF Exo Frame: [`../v2_sdf_exo/readme.md`](../v2_sdf_exo/readme.md)
> * v3 Single Piece Sculptural SubD: [`../v3_sculptural/readme.md`](../v3_sculptural/readme.md)
> * v4 Luxury LED with Diffusers: [`../v4_luxury_led/readme.md`](../v4_luxury_led/readme.md)
> * v5 Diffuser Free Deep Recessed LED (Recommended): [`../v5_deep_recessed_led/readme.md`](../v5_deep_recessed_led/readme.md)

## Engineering Overview

* **Acoustic Aiming Geometry**: Sets the bottom front contact edge at `292.1 mm` (`11.5 in`) above the floor with a parametric `13.5 deg` upward tilt (`234.29 mm` rear edge elevation). At a `41 in` (`1041.4 mm`) listener ear height and `8 to 10 ft` listening distance, this aims the CS10 tweeter axis (`~14.75 in` / `374.7 mm` off the floor, `26.25 in` vertical rise) directly across the `12.3 to 15.3 deg` listening cone.
* **Balanced Rearward Shifted Stability**: Because tilting a `165.1 mm` tall cabinet upward by `13.5 deg` shifts the center of gravity rearward to `(U = 139.67 mm, V = 343.46 mm)`, the `290.0 mm` deep footprint sits centered on the tilted CG (`U = -5.50 to 284.50 mm`), delivering symmetric forward (`22.91 deg`) and rearward (`22.86 deg`) anti tip margins across two `60.0 mm` landing pads bridged by an arched floor relief.
* **Rear Bass Reflex Port Clearance**: Pedestals sit `88.9 mm` (`3.5 in`) inset to center (`330.2 mm` center to center), leaving a completely unobstructed **`235.2 mm` open center span** behind and between the stands for CS10 rear port breathing and clean speaker cable routing.
* **Finish Protection and Retention**: A `7.0 mm` tall, `10.0 mm` thick rear stop lip (`1.0 mm` clearance behind the speaker rear edge) prevents backward sliding under `13.5 deg` tilt. Smooth `R3.0 mm` fillets round both top lip edges so the cherry wood veneer never scratches. Four recessed `25.5 x 25.5 x 1.5 mm` pockets on the cradle top and four on the base bottom pads accept standard `25 x 25 mm` adhesive silicone or TPU isolation pads with a `45 deg` self supporting ceiling bevel on the upper print wall.
* **Anti Splay Dovetail Tie Bars**: Optional vertical drop in blind dovetail sockets sit on both inner base faces (`18.0 mm` mouth tapering to `26.0 mm` floor over `12.0 mm` depth, `18.4 deg` self supporting flanks, `2.0 mm` solid bottom stop floor). A matching printable low profile tie bar (`258.6 x 25.3 x 13.6 mm`, parallel `0.25 mm` flank clearance per side) locks the pedestals together against splay while staying tucked cleanly along the floor.

## Topology Optimization and Previews

A real 2D Q4 bilinear plane stress multi load SIMP FEA solver (`scipy.sparse`, `150 x 148` grid, `dx = 2.0 mm`, `p = 3.0`) runs inside FreeCAD 1.1 under three combined load cases: distributed `35.59 N` CS10 gravity plus rearward tilt shear (`LC1`, `35%`), mid cradle vertical and lateral load (`LC2`, `35%`), and fore/aft racking shear (`LC3`, `30%`). Compliance converges monotonically downward from `0.01228` to `0.00451` over `46` Optimality Criteria iterations (`19.33 s`).

* **Extracted Organic Morphology**: `6` C2 smooth periodic BSpline cutouts (`45.5%` area cut, `10.59 mm` minimum inter void web, `>= 7.5 mm` enforced member thickness, `4.51 mm` P2 minimum corner radius) plus dual face sculpted `35.0 deg` chamfered void funnels (`2.8 mm` inset over `4.0 mm` depth).
* **Structural Telemetry (PETG, Yield `45.0 MPa`)**: Peak Von Mises stress (P99.5) `0.039 MPa`, max deflection `0.00333 mm`, static Factor of Safety **`1162.4`** (well above the `4.0` target).

<img src="./previews/topo_fea_heatmap.png" width="760" alt="Q4 SIMP density contours, Von Mises stress heatmap, and compliance convergence curve">

## Top Level Parameters

Edit these constants directly at the top of [`polk_cs10_stand_freecad.py`](./polk_cs10_stand_freecad.py) (or override via environment variables):

| Parameter | Default | Description |
|---|---|---|
| `stand_height_mm` | `292.1` | Floor to bottom front speaker cradle contact edge (`11.5 in`) |
| `tilt_angle_deg` | `13.5` | Upward cradle aiming angle toward listener |
| `speaker_depth_mm` | `247.65` | Polk Audio CS10 cabinet depth (`9.75 in`) |
| `speaker_width_mm` | `508.0` | Polk Audio CS10 cabinet width (`20.0 in`) |
| `speaker_height_mm` | `165.1` | Polk Audio CS10 cabinet height (`6.5 in`) |
| `pedestal_width_mm` | `95.0` | Lateral pedestal width (side flat print height `Z_print`) |
| `base_depth_mm` | `290.0` | Footprint depth automatically balanced around tilted CG |
| `rear_lip_height_mm` | `7.0` | Rear retention lip height above cradle plane |
| `min_strut_thickness_mm` | `7.5` | Minimum enforced FDM strut and web width |
| `alien_meter` | `75.0` | Topology intensity (`0` prismatic, `55` aero, `75` biomimetic) |
| `pedestal_center_inset_mm` | `88.9` | Distance from speaker end to pedestal center (`3.5 in`) |

## Print Settings

* **Orientation**: Import STLs directly as exported (`Z_min = 0.000`). Both pedestals print **side flat** with their outer face down on the build plate (`319.9 cm2` flat bed contact, `294.55 x 293.17 x 95.0 mm` footprint, easily fitting the `420 x 420 x 500 mm` Elegoo Neptune 3 Max bed). Continuous extruded filaments follow the primary diagonal load paths straight from cradle to landing pads. The optional tie bar prints **flat** (`35.6 cm2` bed contact, `258.6 x 25.3 x 13.6 mm`).
* **Material**: **PETG** or **PETG CF** recommended for long term creep resistance, warm matte finish matching the cherry cabinet, and damping rigidity under sustained bass energy. Matte PLA+ is also acceptable in climate controlled rooms since peak working stress is below `0.05 MPa`.
* **Supports**: **None required.** Every organic void funnel slopes at `35.0 deg`, inner dovetail flanks slope at `18.4 deg`, and every silicone pad pocket upper roof slopes at `45.0 deg` (`0.0 mm2` overhangs exceeding `50 deg` on either pedestal and `0.000%` overhangs exceeding `45 deg` on the tie bar).
* **Nozzle and Layer Height**: `0.4 mm` or `0.6 mm` nozzle at `0.20 mm` to `0.28 mm` layer height (a `0.6 mm` nozzle cuts print time substantially while retaining crisp `R3.0` lip fillets and `18.4 deg` dovetail flanks).
* **Walls, Top/Bottom, and Infill**: `4` perimeter walls (`1.6 mm` with `0.4 mm` nozzle, or `3` walls with `0.6 mm` nozzle), `5` top and `5` bottom layers, `20%` gyroid infill for strong isotropic acoustic damping and mass.
* **Bed Adhesion / Brim**: Optional `4 mm` outer brim only if printing PETG without an enclosure on a cold bed; otherwise skirt is sufficient thanks to `319.9 cm2` flat bed contact per pedestal.
* **Exported Files / Volumes**: All 3 STEP solids and 3 binary STLs in [`exports/`](./exports) pass OpenCASCADE `isValid()`, single solid, `manifold3d` watertightness (`Error.NoError`), `0.000 mm3` virtual CS10 interference, `0.000 mm3` rear port zone interference, and `0.000 mm3` seated tie bar interference checks.

| File (STEP + STL) | Solid Volume | Est. Printed PETG (4w, 20% gyroid) | Bed Contact | Bounding Box (mm) | Elevated > 50 deg |
|---|---|---|---|---|---|
| [`polk_cs10_stand_left`](./exports/polk_cs10_stand_left.stl) | `3388.27 cm3` | `~1375 g` | `319.9 cm2` | `294.55 x 293.17 x 95.0` | `0.0 mm2` |
| [`polk_cs10_stand_right`](./exports/polk_cs10_stand_right.stl) | `3388.28 cm3` | `~1375 g` | `319.9 cm2` | `294.55 x 293.17 x 95.0` | `0.0 mm2` |
| [`polk_cs10_tie_bar`](./exports/polk_cs10_tie_bar.stl) (print 2x) | `48.35 cm3` | `~42 g` each | `35.6 cm2` | `258.6 x 25.3 x 13.6` | `0.0 mm2` |

*(Printed mass figures are geometry derived estimates from surface shell plus `20%` internal gyroid infill; exact mass varies slightly by nozzle width and slicer top/bottom thickness. Full `100%` solid equivalent is `4243.5 g` per pedestal and `61.4 g` per tie bar.)*

## Assembly Notes

1. Press `4x` `25 x 25 mm` adhesive silicone or TPU pads into the lower base pockets and `4x` into the angled cradle top pockets on each pedestal.
2. Stand the Left and Right pedestals upright facing the same direction (`292.1 mm` tall edge forward, inner dovetail sockets facing each other across the `235.2 mm` center span).
3. Drop the two optional `polk_cs10_tie_bar` braces vertically down into the front and rear inner dovetail sockets until seated on the `2.0 mm` blind floor stops.
4. Set the Polk Audio CS10 squarely onto the silicone pads with its rear cabinet bottom resting gently against the filleted `7.0 mm` stop lip, and route speaker wire cleanly through the open center span below the rear bass reflex port.

## Build Command

```powershell
& "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" "src/polk-cs10-speaker-stand/v1_heavy_rib/polk_cs10_stand_freecad.py"
python src/polk-cs10-speaker-stand/v1_heavy_rib/preview.py
python project_details/playbooks/svg_to_png.py src/polk-cs10-speaker-stand/v1_heavy_rib/preview.svg src/polk-cs10-speaker-stand/v1_heavy_rib/thumbnail_schematic.png --width 640
```
