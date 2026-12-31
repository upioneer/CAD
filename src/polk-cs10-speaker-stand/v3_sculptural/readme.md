# Polk Audio CS10 v3 Class A Sculptural Art Stand (Catmull Clark SubD)

A gallery grade, **Class A Catmull Clark Level 4 subdivision (`SubD`)** dual pedestal speaker stand for the **Polk Audio CS10** (`508.0 x 247.65 x 165.1 mm`, `16 lbs` / `7.26 kg`) in cherry finish. Built with **zero voxels and zero marching cubes** so every specular highlight glides seamlessly across a single continuous flowing **Hourglass Tulip / Wishbone Arch**.

<img src="./thumbnail.png" width="380" alt="Polk Audio CS10 v3 Class A Catmull Clark sculptural dual pedestal studio render"> <img src="./thumbnail_schematic.png" width="380" alt="Polk Audio CS10 v3 dark technical orthographic SubD wireframe schematic">

> Part of the [Polk Audio CS10 Speaker Stand Family](../readme.md). All sibling editions remain completely intact and untouched:
> * v1 Heavy Rib zero support edition: [`../v1_heavy_rib/readme.md`](../v1_heavy_rib/readme.md)
> * v2 Implicit SDF exo frame edition: [`../v2_sdf_exo/readme.md`](../v2_sdf_exo/readme.md)
> * v4 Luxury LED with Diffusers: [`../v4_luxury_led/readme.md`](../v4_luxury_led/readme.md)
> * v5 Diffuser Free Deep Recessed LED (Recommended): [`../v5_deep_recessed_led/readme.md`](../v5_deep_recessed_led/readme.md)

## Three Editions Comparison (All Preserved)

| Metric | v1 Heavy Rib | v2 SDF Exo Frame | v3 Sculptural SubD Art |
|---|---|---|---|
| Surface Engine | FreeCAD 2.5D BSpline | Voxel SDF `level_set` | **Exact Catmull Clark Level 4 SubD** |
| Aesthetic Character | Structural truss plate | 30 strut scaffold | **Fluid C2 carved sculpture** |
| Surface Finish | Flat + chamfers | Mild voxel stepping | **Zero ripples, Class A reflections** |
| Solid Volume (per pedestal) | `3388.27 cm3` | `453.82 cm3` | `842.75 cm3` (untapered SubD hollow core) |
| Est. Printed PETG (per pedestal) | `~1375 g` (4w, 20%) | `~367 g` (4w, 25%) | **`~387 g`** (3w, 15% gyroid) |
| Complete Pair + 2x Tie Bars | `~2834 g` | `~803 g` | **`~843 g` (single `1 kg` spool)** |
| Bed Contact | `319.9 cm2` | `60.0 cm2` | **`100.3 cm2`** |
| STEP `isValid()` (Pedestals) | `True` | `False` (tangent seams) | **`True`** (`solids = 1` Level 1 cage) |

## Design and Sculptural Architecture

* **Pure Manifold Quad Cage + Level 4 Catmull Clark**: Starts from a closed oriented `436` vertex, `458` quad, genus `12` manifold (`bad_deg = 0`) and subdivides four levels in `0.23 s` total to `117,226` vertices / `117,248` quads (`234,496` triangles) with uninterrupted C2 curvature across every junction.
* **Iconic Hourglass Tulip Silhouette**: A grounded `290.0 x 95.0 mm` wishbone base ring (symmetric `22.9 deg` forward and rearward anti tip margins around the tilted CS10 CG) sweeps up through concave S curved cathedral arches into a sculpted pinched hourglass waist, joined by an arched vault bridge, before blooming outward into a `13.5 deg` tilted wing cradle framed by twin teardrop portals.
* **Sculpted Ducktail Rear Lip**: Behind the speaker rear edge (`1.0 mm` clearance), a sweeping `7.0 mm` tall rounded ducktail retention crest prevents backward sliding without harsh corners that could mark the cherry veneer.
* **Inline Dovetail Runners and Isolation Pockets**: Both blind vertical drop in dovetail sockets (`18.0 -> 26.0 mm`, `12.0 mm` deep, `2.0 mm` floor stop, `0 deg` overhang) are sculpted straight into the flowing `+X` floor runner at `Y = 62.0 mm` and `Y = 216.0 mm` rather than stuck on as square blocks. Eight crisp `25.5 x 25.5 x 1.5 mm` pockets hold adhesive `25 x 25 mm` silicone or TPU isolation pads (four underfoot, four on cradle top).
* **Open Rear Bass Reflex Port Span**: Pedestals sit `330.2 mm` center to center, preserving an unobstructed **`235.2 mm` open center span** for cable routing and CS10 rear port breathing.

## Multi Angle Visual Inspection

<img src="./previews/v3_side.png" width="360" alt="v3 side elevation showing S curved cathedral arch, twin teardrop crown portals, and ducktail lip"> <img src="./previews/v3_front.png" width="360" alt="v3 front elevation showing fluid hourglass pinch and warm amber tie bars">

<img src="./previews/v3_closeup.png" width="520" alt="v3 85 mm macro closeup verifying silky Class A C2 curvature with zero voxel roughness">

## Print Settings

* **Orientation**: Import STLs directly as exported (`Z_min = 0.000`). Print each pedestal **upright** resting flat on its wide sculpted wishbone base (`100.3 cm2` flat bed contact, `95.0 x 280.28 x 288.81 mm`). Print the two optional sculpted tie bars **flat** (`32.5 cm2` bed contact, `258.6 x 25.3 x 12.0 mm`).
* **Material**: **Matte PETG**, **PETG CF**, or **matte PLA+** (matte filament hides layer lines and emphasizes the fluid sculptural highlights).
* **Supports**: **Tree supports touching build plate only** under the underside of the cantilevered cradle wings (`151.69 cm2` total downward area > `50 deg`). The lower arches, hourglass waist, and vertical blind dovetail sockets print cleanly. Tie bars require **zero supports** (`0.0 cm2` overhangs).
* **Nozzle and Layer Height**: `0.4 mm` nozzle at `0.16 mm` to `0.20 mm` layer height (finer layers showcase the smooth C2 sculptural curves best; enable variable layer height near the upper cradle crest).
* **Walls, Top/Bottom, and Infill**: `3` perimeter walls (`1.2 mm` for lightweight `~387 g` per pedestal, or `4` walls for `~490 g` heavier feel), `5` top and `5` bottom layers, `15%` gyroid infill.
* **Bed Adhesion / Brim**: Optional `4 mm` outer brim (`100.3 cm2` flat base contact already provides strong stability).
* **Exported Files / Volumes**: All 3 STLs pass `manifold3d` watertightness (`Error.NoError`, single shell `shells = 1`, `Z_min = 0.000`), `0.000 mm3` virtual CS10 interference, `0.000 mm3` rear port zone interference, and `0.000 mm3` seated tie bar interference across all 4 joints.

| File (STL + STEP) | Solid Volume | Est. Printed PETG (3w, 15% gyroid) | Bed Contact | Bounding Box (mm) |
|---|---|---|---|---|
| [`polk_cs10_v3_left.stl`](./exports/polk_cs10_v3_left.stl) | `842.75 cm3` | `~387 g` | `100.3 cm2` | `95.0 x 280.28 x 288.81` |
| [`polk_cs10_v3_right.stl`](./exports/polk_cs10_v3_right.stl) | `842.75 cm3` | `~387 g` | `100.3 cm2` | `95.0 x 280.28 x 288.81` |
| [`polk_cs10_v3_tie_bar.stl`](./exports/polk_cs10_v3_tie_bar.stl) (print 2x) | `39.02 cm3` | `~34.6 g` each | `32.5 cm2` | `258.6 x 25.3 x 12.0` |

*(Printed mass shown above for `3` walls + `15%` gyroid infill; at `4` walls + `25%` gyroid estimate is `~490.5 g` per pedestal. Note that `polk_cs10_v3_left.step` and `polk_cs10_v3_right.step` are `isValid() = True, solids = 1` untrimmed Level 1 closed SubD exchange cages for CAD downstream import, whereas the Level 4 STLs carry all final flat trims, pad pockets, and dovetail sockets ready for slicing. `polk_cs10_v3_tie_bar.step` is the exact final solid.)*

## Build Commands

```powershell
python src/polk-cs10-speaker-stand/v3_sculptural/polk_cs10_v3_art_stand.py
& "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" "src/polk-cs10-speaker-stand/v3_sculptural/polk_cs10_v3_step_freecad.py"
python src/polk-cs10-speaker-stand/v3_sculptural/preview.py
python project_details/playbooks/svg_to_png.py src/polk-cs10-speaker-stand/v3_sculptural/preview.svg src/polk-cs10-speaker-stand/v3_sculptural/thumbnail_schematic.png --width 640
```
