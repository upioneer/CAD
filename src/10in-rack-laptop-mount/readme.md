# 10in Rack ThinkPad T14 Gen 4 Top Handle Laptop Mount

<img src="./thumbnail.png" width="380" alt="10in Rack ThinkPad T14 Gen 4 top handle biomimetic end cradles studio render"> <img src="./thumbnail_schematic.png" width="380" alt="10in Rack ThinkPad T14 Gen 4 top handle mount Option A vs Option B dark orthographic schematic">

Parametric, **80% Alien Meter** topology optimized biomimetic exo frame end cradles that bolt directly into the four existing `M4 x 14 mm` top handle mounting points of the **Tecmojo 10 in 12U Mini Server Rack** (`254.0 x 131.0 mm` center to center) to suspend a **Lenovo ThinkPad T14 Gen 4 (Intel, 21HE)** above upward blowing rack fans with **`15.0 mm` (`0.59 in`) vertical airflow clearance** and a **`226.0 mm` completely open central fan bay**.

Instead of printing a solid full deck tray, each side prints as a lean skeletal end cradle (`~60.7 cm3` solid volume per side) with **`162.0 mm` completely open side port and exhaust bays** and **below seam corner retention** so the lid opens freely past `120 deg`. Ships both **Option A** (primary compliant drop in cradles, zero latches) and **Option B** (adds quick flip M3 locking swing arms over the closed lid).

## Previews

<img src="./previews/option_a_vs_b_comparison.png" width="760" alt="Side by side Cycles comparison of Option A open lid clearance and Option B quick flip locking swing arms">
<img src="./previews/detail_angles.png" width="760" alt="Macro Cycles views of 80 percent Alien Meter cathedral arches, slotted M4 pocket, silicone pad recess, and compliant flex finger">
<img src="./previews/topo_fea_heatmap.png" width="760" alt="3D H8 multi load SIMP topology optimization density projection, Von Mises stress envelope, and telemetry card">

## Option A vs Option B Comparison

| Feature | Option A (Primary Recommended) | Option B (Locking Variant) |
|---|---|---|
| **Retention Style** | Below seam corner lips + vertical compliant PETG spring fingers (`0.25 mm/side` gentle preload) | Rear compliant finger + outer front corner double ear M3 clevis and quick flip top lid locking arm |
| **Lid Opening Effort** | Zero latches; reach up and flip the lid open anytime | Flip both C arms outward (`135 deg`), open lid freely |
| **Closed Lid Hold Down** | Friction + silicone pads + spring grip skirt hold | Physical `14.0 mm` overlap capture (`+0.50 mm` clear above closed lid top) |
| **Extra Hardware** | None beyond rack `M4 x 14 mm` handle bolts (printable M4 washers included) | Adds `2x` `M3 x 16 mm` socket cap screws + locknuts (or `3.0 mm` pins) |
| **Cradle Solid Volume** | `60.71 cm3` (`~77.1 g` solid) per side | `61.51 cm3` (`~78.1 g` solid) + `2.14 cm3` latch per side |
| **Neptune 3 Pro 45 deg Fit** | `203.6 mm` diagonal box (`<= 218 mm`) | `209.9 mm` diagonal box (`<= 218 mm`) |

## Key Engineering Dimensions & Clearances

* **Tecmojo 10 in 12U Top Handle Interface**: `HANDLE_DX_MM = 254.0 mm` (`10.0 in` side to side) by `HANDLE_DY_MM = 131.0 mm` (front to back center to center, derived from `133.94 mm` end to end). Dual axis slotted pads (`7.4 x 9.4 mm` through slots inside `13.2 x 15.2 mm` open top flat landing pockets) absorb `+-1.5 mm` per side lateral tolerance (`251..257 mm` total) and `+-2.5 mm` longitudinal tolerance (`126..136 mm`).
* **ThinkPad T14 Gen 4 (21HE, Lenovo PSREF)**: `317.7 x 226.9 x 17.9 mm` (`1.35..1.42 kg`), `180 deg` lay flat dual barrel hinge. Centered overhang is `18.9 mm` per side beyond the `280 mm` rack top so Thunderbolt 4, RJ45, HDMI, USB A, and side exhaust louvers hang cleanly outboard.
* **Airflow Plenum & Open Span**: `PLENUM_H_MM = 15.0 mm` (`0.59 in`) clear space above the top plate over under mounted upward blowing fans, plus `226.0 mm` completely open central span.
* **Port, Exhaust & Hinge Keep Outs**: Corner lips stop at `Z = 21.5 mm` (`6.5 mm` tall, `>= 5.0 mm` below the `~11.5 mm` lid parting seam). The `162.0 mm` middle flank (`Y = -76.0..+86.0 mm`) stays strictly `<= Z = 15.0 mm`. Rear wrap stops outboard of the dual barrel hinges for `0.000 mm3` interference across the full `120 deg` open lid sweep.
* **Anti Slip Silicone Pad Recesses**: Two `20.0 x 12.0 x 1.0 mm` flat deck recesses per cradle accept adhesive silicone or TPU strips under the palm rest and rear corners.

## Tecmojo `M4 x 14 mm` Hardware Mounting Guide

Official Tecmojo 10 in Mini Server Rack manuals specify **`4 x M4 x 14 mm`** screws for the top handles.

* **Bottom Up Installation (most common)**: Remove handles, pass original `M4 x 14 mm` screws upward through the top panel (`~2..4 mm` thick, leaving `~10..12 mm` protruding thread), seat one printed `rack_laptop_m4_washer.stl` (`2.2 mm` thick) across each `6.0 mm` flange slot, and tighten with a standard **`M4` hex nut** (leaving `~1.8..3.8 mm` extra thread margin).
* **Top Down Installation (if your unit has threaded roof bosses)**: Drop the printed `rack_laptop_m4_washer.stl` into the landing pocket above the `6.0 mm` flange (`8.2 mm` total clamp stack) and thread `M4 x 14 mm` downward directly for `~5.8 mm` thread engagement (or use `M4 x 16 mm` for deeper engagement).

## 3D H8 Multi Load SIMP FEA Telemetry

Solved with `scipy.sparse.linalg.cg` on a `10 x 32 x 4` 3D hexahedral domain anchored at both M4 bolt pads under three simultaneous load cases: `32 N` static plus palm downforce, `15 N` lateral bump or cable pull, and `10 N` upward front plus `15 N` rearward lid opening torque.

| Metric | Value | Verdict |
|---|---|---|
| **Alien Meter Setting** | `80%` (Biomimetic Exo Frame) | High drama skeletal lattice |
| **Compliance Reduction** | `11298.361 -> 974.188` (`2.39 s` solve) | Optimal load path convergence |
| **Peak Working Arch Stress** | `1.84 MPa` (PETG yield `45.0 MPa`) | Conservative multi load envelope |
| **Factor of Safety (FS)** | **`24.5`** | PASS (far above structural target) |
| **Peak Static Deflection** | `0.048 mm` | Rigid seating feel |
| **Automated Fit Checks** | **`18/18` PASS** | `0.000 mm3` hard/lid/port/latch collisions |

## Print Settings

* **Orientation**: Print Left and Right cradles **base down on `Z = 0`** (rotate **`45 deg` diagonally** in your slicer to fit an Elegoo Neptune 3 Pro `225 x 225 mm` bed: `203.6 mm` Option A, `209.9 mm` Option B). Print **`rack_laptop_optB_latch.stl` flat on its side** (`Z = 0..9.0 mm`) so continuous perimeter loops wrap the C arm hoop. Print **`rack_laptop_m4_washer.stl` flat** (`4x`).
* **Material**: **PETG** (strongly recommended for warm rack exhaust resistance, creep resistance, and durable compliant spring finger flex) or **ASA**. Avoid standard PLA above warm exhaust fans.
* **Supports**: **Tree supports touching buildplate only** under the sweeping outer undersides of the raised corner decks and `15.0 mm` side bridge ribs (`78.7%` self supporting). Place **support blockers inside the narrow `1.4 mm` compliant spring finger relief slots** and inside the `13.2 x 15.2 mm` M4 bolt pockets. Zero supports required for `rack_laptop_optB_latch.stl` (`100.0%` self supporting) and `rack_laptop_m4_washer.stl` (`100.0%` self supporting).
* **Nozzle and Layer Height**: `0.4 mm` nozzle at `0.20 mm` layer height.
* **Walls, Top/Bottom, and Infill**: `4` perimeter walls (`1.6 mm`), `5` top and `5` bottom layers, `25%` gyroid infill. Print the Option B latches and M4 washers at `100%` infill (`4` walls).
* **Bed Adhesion / Brim**: `5 mm` outer brim recommended on both cradles because each base anchors on sculpted bone pads (`17.6 cm2` bed contact) spanning `236.0 mm`. No brim needed for latches or washers.
* **Exported Files / Volumes**:

| STL File | Qty | Solid Volume | Est. Solid PETG | Bounding Box (mm) | Bed Contact | Self Supporting | Shells |
|---|---|---|---|---|---|---|---|
| [`exports/rack_laptop_optA_left.stl`](./exports/rack_laptop_optA_left.stl) | `1` | `60.71 cm3` | `~77.1 g` | `52.0 x 236.0 x 21.5` | `17.6 cm2` | `78.7%` | `1` (`NoError`) |
| [`exports/rack_laptop_optA_right.stl`](./exports/rack_laptop_optA_right.stl) | `1` | `60.71 cm3` | `~77.1 g` | `52.0 x 236.0 x 21.5` | `17.6 cm2` | `78.7%` | `1` (`NoError`) |
| [`exports/rack_laptop_optB_left.stl`](./exports/rack_laptop_optB_left.stl) | `1` | `61.51 cm3` | `~78.1 g` | `60.8 x 236.0 x 25.0` | `17.6 cm2` | `78.5%` | `1` (`NoError`) |
| [`exports/rack_laptop_optB_right.stl`](./exports/rack_laptop_optB_right.stl) | `1` | `61.51 cm3` | `~78.1 g` | `60.8 x 236.0 x 25.0` | `17.6 cm2` | `78.5%` | `1` (`NoError`) |
| [`exports/rack_laptop_optB_latch.stl`](./exports/rack_laptop_optB_latch.stl) | `2` (Opt B) | `2.14 cm3` | `~2.7 g` | `32.9 x 20.8 x 9.0` | `2.4 cm2` | `100.0%` | `1` (`NoError`) |
| [`exports/rack_laptop_m4_washer.stl`](./exports/rack_laptop_m4_washer.stl) | `4` | `0.33 cm3` | `~0.4 g` | `12.2 x 14.2 x 2.2` | `1.5 cm2` | `100.0%` | `1` (`NoError`) |

## Build & Verify Commands

```powershell
python src/10in-rack-laptop-mount/rack_laptop_mount.py
python src/10in-rack-laptop-mount/preview.py
python project_details/playbooks/svg_to_png.py src/10in-rack-laptop-mount/preview.svg src/10in-rack-laptop-mount/thumbnail_schematic.png --width 640
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" --background --python src/10in-rack-laptop-mount/render_previews.py
```
