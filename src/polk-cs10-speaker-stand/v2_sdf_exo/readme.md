# Polk Audio CS10 3D Biomimetic Exo Frame Speaker Stand (v2)

Parametric, lightweight **3D implicit SDF biomimetic exo frame** (**Alien Meter 80%**) dual pedestal center channel speaker stand for the **Polk Audio CS10** (`508.0 x 247.65 x 165.1 mm`, `16 lbs` / `7.26 kg`) in cherry finish. Designed to slash filament usage by **`73.3%`** compared to the archived heavy rib build while creating a sculpted, open architectural sculpture where the **entire pair plus both tie bars prints on a single `1 kg` spool**.

<img src="./thumbnail.png" width="380" alt="Polk Audio CS10 v2 3D biomimetic exo frame dual pedestal studio render"> <img src="./thumbnail_schematic.png" width="380" alt="Polk Audio CS10 v2 dark technical orthographic schematic and v1 vs v2 mass chart">

> Part of the [Polk Audio CS10 Speaker Stand Family](../readme.md). All sibling editions remain completely intact and untouched:
> * v1 Heavy Rib zero support side flat: [`../v1_heavy_rib/readme.md`](../v1_heavy_rib/readme.md)
> * v3 Single Piece Sculptural SubD: [`../v3_sculptural/readme.md`](../v3_sculptural/readme.md)
> * v4 Luxury LED with Diffusers: [`../v4_luxury_led/readme.md`](../v4_luxury_led/readme.md)
> * v5 Diffuser Free Deep Recessed LED (Recommended): [`../v5_deep_recessed_led/readme.md`](../v5_deep_recessed_led/readme.md)

## v1 Heavy Rib vs v2 Biomimetic Exo Frame

| Metric | v1 Heavy Rib (Archived) | v2 3D Exo Frame (Current) |
|---|---|---|
| Architecture | 2.5D side flat solid truss | True 3D open hourglass bone lattice |
| Alien Meter | `75%` | `80%` |
| Solid Volume (per pedestal) | `3388.27 cm3` | `453.82 cm3` (`-86.6%`) |
| Est. Printed PETG (per pedestal) | `~1375 g` | `~367 g` (`-73.3%`) |
| Complete Pair + 2x Tie Bars | `~2834 g` (~`3` spools) | `~803 g` (**single `1 kg` spool**) |
| Peak Working Stress / FS | `0.039 MPa` / `FS 1162.4` | `0.76 MPa` / `FS 58.9` |
| Print Orientation | Side flat (`Z = 95.0 mm`) | Upright (`Z = 289.4 mm`) |
| Supports | None | Build plate only tree supports under cradle halo |

## Engineering Overview

* **Acoustic Aiming Geometry**: Sets the bottom front contact edge at `292.1 mm` (`11.5 in`) above the floor with a parametric `13.5 deg` upward tilt (`234.29 mm` rear contact elevation). At `41 in` (`1041.4 mm`) ear height and `8 to 10 ft` listening distance, this aims the CS10 tweeter axis across the `12.3 to 15.3 deg` listening cone.
* **Balanced Rearward Shifted Stability**: Centers the `290.0 mm` deep 4 claw footprint directly beneath the tilted CS10 center of gravity `(Y = 139.67 mm, Z = 343.46 mm)`, yielding symmetric forward (`22.91 deg`) and rearward (`22.86 deg`) anti tip margins.
* **Open Rear Bass Reflex Port Span**: Pedestals sit `88.9 mm` (`3.5 in`) inset to center (`330.2 mm` center to center), leaving a completely unobstructed **`235.2 mm` open center span** beneath the rear firing bass reflex port for unrestricted breathing and clean cable routing.
* **Sculpted 3D Hourglass and Helical Lattice**: `30` tapered cubic Bezier bone struts (`>= 8.0 mm` minimum diameter) pinch gracefully from a `95.0 mm` base and cradle stance down to a **`35.2 mm` centerline hourglass waist**, anchored by a gothic lancet cathedral arch, upper dendritic Y branch ribs, and four steep diagonal helical cross bracing tendons. Every rising structural strut remains strictly at **`<= 39.8 deg` from vertical** (`tendon_rear_L` max). Smooth polynomial `smin` metaball junctions (`k = 7.4 mm`) blend only distinct multi strut intersections (avoiding cumulative chain bloat), followed by a `10` pass zero shrinkage Taubin smoothing pass before exact `manifold3d` boolean flat trims.
* **Cherry Safe Rear Lip and Isolation Pad Pockets**: Two organically flared rear retention horns connected by a smooth rounded spine rise `7.0 mm` (`R3.5 mm` crown radius) behind the speaker rear edge with `1.0 mm` clearance so the cherry veneer never scratches. Four `25.5 x 25.5 x 1.5 mm` pockets sit on the four base claws and four on the tilted cradle corner pads for adhesive `25 x 25 mm` silicone or TPU isolation pads.
* **Anti Splay Dovetail Tie Bars**: Sculpted inner face bosses (`Y = 58.0 mm` and `Y = 220.0 mm`) carry vertical drop in blind dovetail sockets (`18.0 mm` mouth tapering to `26.0 mm` floor over `12.0 mm` depth, `2.0 mm` blind floor stop, `0 deg` overhang when printed upright). Two matching skeletal tie bars (`258.6 x 25.3 x 12.0 mm`, `~34.8 g` PETG each, parallel `0.25 mm` flank clearance) lock the pair together cleanly along the floor.

## 3D Topology Optimization and Multi Angle Previews

A real 3D hexahedral (H8) multi load SIMP FEA solver (`scipy.sparse.linalg.cg`, `8 x 22 x 22` domain, `p = 3.0`, `18` Optimality Criteria iterations) runs under combined CS10 vertical gravity (`35.59 N`), rearward tilt shear, and lateral sway load cases supported on the 4 corner foot pads (`C: 3.5761 -> 0.1628`, `15.02 s`). At `0.76 MPa` peak estimated strut stress against `45.0 MPa` PETG yield, the lightweight skeleton still achieves **`FS 58.9`** (more than enough for a `16 lb` center channel speaker).

<img src="./previews/topo_fea_heatmap.png" width="760" alt="3D H8 SIMP side density projection, front hourglass FEA heatmap, and v1 vs v2 telemetry">

<img src="./previews/v2_side.png" width="360" alt="v2 exo frame side profile showing open cathedral arch and 3D diagonal cross ribs"> <img src="./previews/v2_front.png" width="360" alt="v2 exo frame front view showing dramatic hourglass waist and skeletal tie bars">

## Top Level Parameters

Edit these constants at the top of [`polk_cs10_exo_stand.py`](./polk_cs10_exo_stand.py) (or override via environment variables):

| Parameter | Default | Description |
|---|---|---|
| `stand_height_mm` | `292.1` | Floor to bottom front speaker cradle contact edge (`11.5 in`) |
| `tilt_angle_deg` | `13.5` | Upward cradle aiming angle toward listener |
| `speaker_depth_mm` | `247.65` | Polk Audio CS10 cabinet depth (`9.75 in`) |
| `speaker_width_mm` | `508.0` | Polk Audio CS10 cabinet width (`20.0 in`) |
| `speaker_height_mm` | `165.1` | Polk Audio CS10 cabinet height (`6.5 in`) |
| `pedestal_width_mm` | `95.0` | Flared corner stance width (pinches to `~35 mm` centerline waist) |
| `base_depth_mm` | `290.0` | Footprint depth balanced around tilted CG |
| `rear_lip_height_mm` | `7.0` | Cherry safe rear retention lip height |
| `min_strut_thickness_mm` | `8.0` | Minimum 3D bone strut diameter |
| `alien_meter` | `80.0` | Hourglass waist pinch and organic junction blend intensity |
| `pedestal_center_inset_mm` | `88.9` | Distance from speaker end to pedestal center (`3.5 in`) |

## Print Settings

* **Orientation**: Import STLs directly as exported (`Z_min = 0.000`). Print each pedestal **upright** resting flat on all 4 corner foot pads and both inner dovetail bosses (`60.0 cm2` flat bed contact, `94.75 x 281.67 x 289.37 mm`, easily fitting the `420 x 420 x 500 mm` Elegoo Neptune 3 Max bed). Print the two optional tie bars **flat** (`31.5 cm2` bed contact, `258.6 x 25.3 x 12.0 mm`).
* **Material**: **PETG** or **PETG CF** recommended for long term creep resistance, subtle matte finish complementing cherry veneer, and damped rigidity. Matte PLA+ works comfortably as well (`FS 58.9` in PETG).
* **Supports**: **Tree supports touching build plate only** targeting the underside of the top cradle halo rails and rear stop spine (`108.16 cm2` horizontal halo underside). All `30` rising organic bone struts (`<= 39.8 deg` from vertical) and both vertical blind dovetail sockets (`0 deg` overhang) print completely free of supports. Do **not** enable everywhere supports. The tie bars need **zero supports** (`0.0 cm2` overhangs).
* **Nozzle and Layer Height**: `0.4 mm` or `0.6 mm` nozzle at `0.20 mm` to `0.24 mm` layer height.
* **Walls, Top/Bottom, and Infill**: `4` perimeter walls (`1.6 mm` with `0.4 mm` nozzle, or `3` walls with `0.6 mm` nozzle), `5` top and `5` bottom layers, `25%` gyroid infill.
* **Bed Adhesion / Brim**: `5 mm` outer brim recommended around the 4 slender corner foot pads (`60.0 cm2` total contact) because the pedestal prints `289.4 mm` tall. No brim needed on tie bars.
* **Exported Files / Volumes**: All 3 STL meshes pass `manifold3d` watertightness (`Error.NoError`, single shell `shells = 1`, `Z_min = 0.000`), `0.000 mm3` virtual CS10 interference, `0.000 mm3` rear port zone interference, and `0.000 mm3` seated tie bar interference. Matching native B-Rep STEP files are exported via [`polk_cs10_exo_step_freecad.py`](./polk_cs10_exo_step_freecad.py) (note: FreeCAD's raw lofted sphere fusion STEP reports `isValid() = False` on tangent multi strut seam checks even though the SDF STL meshes are `100%` watertight single shells ready for slicing).

| File (STL + STEP) | Solid Volume | Est. Printed PETG (4w, 25% gyroid) | Bed Contact | Bounding Box (mm) | Max Rising Strut |
|---|---|---|---|---|---|
| [`polk_cs10_stand_left`](./exports/polk_cs10_stand_left.stl) | `453.82 cm3` | `~366.9 g` | `60.0 cm2` | `94.75 x 281.67 x 289.37` | `39.8 deg` |
| [`polk_cs10_stand_right`](./exports/polk_cs10_stand_right.stl) | `453.82 cm3` | `~366.9 g` | `60.0 cm2` | `94.75 x 281.67 x 289.37` | `39.8 deg` |
| [`polk_cs10_tie_bar`](./exports/polk_cs10_tie_bar.stl) (print 2x) | `37.85 cm3` | `~34.8 g` each | `31.5 cm2` | `258.6 x 25.3 x 12.0` | `0.0 deg` |

## Assembly Notes

1. Remove the build plate tree supports cleanly from beneath the cradle halo underside.
2. Press `4x` `25 x 25 mm` adhesive silicone or TPU isolation pads into the underside foot pockets and `4x` into the tilted cradle top pockets on each pedestal.
3. Place the Left and Right pedestals upright facing forward (`292.1 mm` tall edge forward, inner dovetail bosses facing each other across the `235.2 mm` open span).
4. Drop the two optional skeletal `polk_cs10_tie_bar` braces vertically down into the front and rear inner dovetail sockets until seated on the `2.0 mm` blind floor stops.
5. Seat the Polk Audio CS10 gently against the rounded `7.0 mm` rear horns and route speaker cable freely underneath the open rear bass reflex port span.

## Build Commands

```powershell
python src/polk-cs10-speaker-stand/v2_sdf_exo/polk_cs10_exo_stand.py
& "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" "src/polk-cs10-speaker-stand/v2_sdf_exo/polk_cs10_exo_step_freecad.py"
python src/polk-cs10-speaker-stand/v2_sdf_exo/preview.py
python project_details/playbooks/svg_to_png.py src/polk-cs10-speaker-stand/v2_sdf_exo/preview.svg src/polk-cs10-speaker-stand/v2_sdf_exo/thumbnail_schematic.png --width 640
```
