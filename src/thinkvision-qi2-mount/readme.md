# ThinkVision T24i Wireless Qi2 Monitor Mount Family

Parametric, SIMP Topology Optimized (Alien Meter 60%) 3D printable mount family for the **ESR Qi2 Magnetic Wireless Charger** (`B0CXDBBCQY`, 58.75 mm diameter by 8.50 mm thick with a rigid 6.0 x 6.0 x 29.0 mm side cable neck and 6.2 x 11.0 x 42.0 mm USB C plug) mounted to a 2x2 **Lenovo ThinkVision T24i** monitor array (16.5 mm bezel depth, 2.0 mm front frame).

<img src="./thumbnail.png" width="480" alt="ThinkVision T24i Qi2 mount family hero studio render">

## Engineering Overview

* **Tolerance Proof Open C Cradle**: 195 degree wrap centered around the bottom (`165` degree open top entry chute) with a `59.25 mm` internal bore (`+0.50 mm` diametral clearance over `58.75 mm` puck) so minor FDM over extrusion never ruins a print.
* **Zero Gap MagSafe Face Retention**: `3.20 mm` backplate places the puck at `Z = 3.20 to 11.70 mm` (`7.45 mm` mid thickness). The cradle front rim stops at `11.55 mm` (`0.15 mm` recessed behind the `11.70 mm` magnetic face) so your phone seats flush with zero air gap. An inward 45 degree retaining bevel (`0.55 mm` radial overhang) paired with `1.40 mm` compliant spring flex relief slots (`16.0 deg` span) behind both upper cradle tips retains the puck perimeter, while a rear `32.0 x 32.0 x 0.50 mm` VHB pocket anchors the puck against MagSafe peel pull. A centered `18.0 mm` bore acts as both a passive thermal vent and a finger push out port.
* **Front Concealed, Rear Drop In Cable Routing (Zero Plug Threading)**: Designed so the bulky `6.2 x 11.0 x 42.0 mm` USB C plug never passes through any enclosed channel or elbow:
  * **Radial 6x6x29 mm Rigid Neck Pocket**: Exits along `-153.5 deg` on Side mounts and `-90.0 deg` on Top mounts with a full depth `7.40 mm` collar notch (`r = 28.8 to 35.0 mm`) into a rear open `7.40 x 30.50 mm` pocket (`Z = 0.0 to 10.65 mm`) capped by a sleek `0.90 mm` solid front fascia (`Z = 10.65 to 11.55 mm`) and `0.45 mm` rear snap nibs. Top Landscape offset is `64.0 mm` (`65.15 mm` reach) so the rigid `29.0 mm` neck clears the top monitor bezel cleanly before bending.
  * **Rear Snap In Braided Cord Channel**: From the end of the rigid neck pocket, a `5.40 mm` wide by `6.40 mm` deep open back trench (`Z = 0.0 to 6.40 mm`, 45 degree vaulted roof above `4.80 mm`, leaving a `5.15 mm` solid front wall) guides the flexible braided cord cleanly across the arm and onto a `+2.2 mm` thickened rear VHB wing exit rib behind the monitor (`Z_m < -20.8 mm`) with staggered `0.75 mm` snap in retention clips (`3.90 mm` click in throat). Zero cable is visible from the front and removal takes 5 seconds.
* **ThinkVision T24i Bezel Saddle**: Internal U channel width `17.50 mm` (`16.50 mm` bezel plus `1.00 mm` VHB tape allowance), `1.80 mm` front registration lip (strictly under the `2.00 mm` bezel frame so zero LCD pixels are obscured), and an `18.0 mm` deep by `68.0 mm` span rear VHB bonding wing.
* **Exact 3 Axis Zero Roll Optical Compensation**: Every compound angle variant satisfies `R_mount = R_x(-mon_pitch) @ R_y(yaw) @ R_x(target_pitch)` so `R_world = R_y(yaw) @ R_x(target_pitch)` yields exact zero horizon roll (`|Y_world(e_x)| < 1e-5`) while aiming the phone cleanly at the centered viewer (`32` inches / `813 mm` eye distance):
  * **Style 1 (`side_0deg`)**: Bottom row `0.0 deg` monitors; phone sits at `0.0 deg` pitch and `12.0 deg` inward yaw (Left and Right mirrored variants).
  * **Style 2 (`side_21p8deg`)**: Top row `21.8 deg` downward pitched monitors; phone compensates back to `11.0 deg` downward pitch (matching `atan(163 / 813) = 11.3 deg` to eye line) plus `12.0 deg` inward yaw (Left and Right mirrored variants).
  * **Style 3 (`top_21p8deg`)**: Top row `21.8 deg` downward pitched monitors; centered top edge saddle compensating back to `11.0 deg` downward pitch with `0.0 deg` yaw.

## SIMP Topology Optimization & Visual Previews

Each arm geometry is solved directly using a 2D Q4 bilinear plane stress multi load SIMP FEA solver (`scipy.sparse`, `p = 3.0`, sensitivity filter `r_min = 2.6` elements, `V_f = 0.44`) under combined gravity/tap, MagSafe peel torque, and oblique cable loads, then extruded into dual depth 45 degree chamfered aerospace chords (`11.55 mm`) and recessed interior truss webs (`7.20 mm`).

* **SIMP Density & Von Mises FEA Heatmaps**: [`previews/topo_fea_heatmap.png`](./previews/topo_fea_heatmap.png)
* **3 Style Multi Angle Studio Inspection**: [`previews/style_matrix.png`](./previews/style_matrix.png)
* **Front Concealed Fascia & Rear Drop In Cord Channel**: [`previews/cradle_closeup.png`](./previews/cradle_closeup.png)

<img src="./previews/style_matrix.png" width="760" alt="3 Style Multi Angle Studio Inspection">
<img src="./previews/cradle_closeup.png" width="760" alt="Front Concealed Fascia and Rear Drop In Cord Channel Closeup">
<img src="./previews/topo_fea_heatmap.png" width="760" alt="SIMP Density and Von Mises FEA Heatmaps">

### Generative Telemetry (`topo_engine.py`, Alien Meter 60%, PA12 Reference)

* **Regime**: Aerospace Topo Optimization (`-44.7%` envelope mass reduction, `353.5g -> 195.5g`)
* **Factor of Safety**: `1.40` (`16.8 MPa` max Von Mises stress vs `48.0 MPa` yield under `25 N` reference load)
* **Solved SIMP Compliance Convergence**:
  * Side Portrait (`96 x 76`): `255362.85 -> 126384.66`
  * Side Landscape (`132 x 76`): `314738.48 -> 133796.52`
  * Top Landscape (`76 x 76`): `13341.00 -> 3673.97`
  * Top Portrait (`76 x 104`): `17409.83 -> 5192.15`

## Print Settings

* **Orientation**: Import STLs directly as exported (`Z_min = 0.000`). Every variant sits directly on a large flat datum face (`26.0 to 39.3 cm2` verified bed contact) so layer lines run parallel to both C cradle hoop tension and cantilever bending:
  * **Styles 1 and 2 (Side mounts)**: Print **Cradle Back Down** (`29.6 to 39.3 cm2` flat bed contact). Only the angled outer bezel saddle rises upward.
  * **Style 3 (Top mounts)**: Print **Face Down** (`26.0 to 35.6 cm2` flat bed contact on the flush front cradle rim, cable fascia, and SIMP truss). The rear open neck pocket and cord trench face straight upward, leaving internal cable channels completely clean.
* **Material**: PETG or ASA strongly recommended to handle sustained Qi2 charging warmth and compliant flex tip actuation without creep. PLA+ is acceptable only in cool rooms with light phones.
* **Supports**: **Tree supports touching buildplate only**, plus manual support blockers inside the rear drop in cord channel and neck pocket on Side mounts so the `0.45 mm` and `0.75 mm` snap nibs print crisp. Do NOT enable "Everywhere" supports.
* **Nozzle and Layer Height**: `0.4 mm` nozzle at `0.20 mm` layer height (resolves the `0.55 mm` retaining bevel and `0.90 mm` front fascia cleanly).
* **Walls, Top/Bottom, and Infill**: `4` perimeter walls (`1.6 mm`), `5` top and `5` bottom layers, `25%` gyroid infill.
* **Bed Adhesion / Brim**: Optional `4 mm` outer brim on textured PEI sheets (all 10 parts already carry `26.0 to 39.3 cm2` flat bed contact).
* **Exported Files / Volumes**: 10 manifold single shell binary STLs in [`exports/`](./exports) (`29.07 to 47.81 cm3`, `~36.9 to 60.7 g` PETG).

### DfAM Audit (`manufacturing_auditor.py`, 45 deg threshold)

* `qi2_side_0deg_right_portrait.stl`: `76.0%` self supporting surface area (`4259.7 mm2` overhang on outer saddle wing).
* `qi2_side_21p8deg_right_portrait.stl`: `77.4%` self supporting surface area (`4252.5 mm2` overhang).
* `qi2_side_21p8deg_right_landscape.stl`: `77.4%` self supporting surface area (`5454.4 mm2` overhang).
* `qi2_top_21p8deg_landscape.stl`: `75.4%` self supporting surface area (`5231.6 mm2` overhang on raised bezel saddle).

## Variant Matrix (10 Exported STLs)

All 10 binary STLs in [`exports/`](./exports) pass `manifold3d` verification (`Error.NoError`, `1` connected shell, `Z_min = 0.000`, `>= 26.0 cm2` flat bed contact, `0` puck bore violations, `0` rigid `6x6x29 mm` neck violations, `0` rear cord channel intrusions).

| STL File | Style | Edge & Yaw | Phone Orientation | Arm Offset | Volume | Est. PETG Mass | Bed Contact | Bed Bounding Box |
|---|---|---|---|---|---|---|---|---|
| [`qi2_side_0deg_right_portrait.stl`](./exports/qi2_side_0deg_right_portrait.stl) | Style 1 | Right (`-12 deg`) | Portrait | 52.0 mm | 29.07 cm3 | 36.9 g | 29.6 cm2 | 104.9 x 76.0 x 26.9 mm |
| [`qi2_side_0deg_left_portrait.stl`](./exports/qi2_side_0deg_left_portrait.stl) | Style 1 | Left (`+12 deg`) | Portrait | 52.0 mm | 29.07 cm3 | 36.9 g | 29.6 cm2 | 104.9 x 76.0 x 26.9 mm |
| [`qi2_side_0deg_right_landscape.stl`](./exports/qi2_side_0deg_right_landscape.stl) | Style 1 | Right (`-12 deg`) | Landscape | 88.0 mm | 39.92 cm3 | 50.7 g | 39.3 cm2 | 141.6 x 76.0 x 27.2 mm |
| [`qi2_side_0deg_left_landscape.stl`](./exports/qi2_side_0deg_left_landscape.stl) | Style 1 | Left (`+12 deg`) | Landscape | 88.0 mm | 39.92 cm3 | 50.7 g | 39.3 cm2 | 141.6 x 76.0 x 27.2 mm |
| [`qi2_side_21p8deg_right_portrait.stl`](./exports/qi2_side_21p8deg_right_portrait.stl) | Style 2 | Right (`-12 deg`) | Portrait | 52.0 mm | 33.14 cm3 | 42.1 g | 29.7 cm2 | 106.2 x 78.3 x 38.9 mm |
| [`qi2_side_21p8deg_left_portrait.stl`](./exports/qi2_side_21p8deg_left_portrait.stl) | Style 2 | Left (`+12 deg`) | Portrait | 52.0 mm | 33.14 cm3 | 42.1 g | 29.7 cm2 | 106.2 x 78.3 x 38.9 mm |
| [`qi2_side_21p8deg_right_landscape.stl`](./exports/qi2_side_21p8deg_right_landscape.stl) | Style 2 | Right (`-12 deg`) | Landscape | 88.0 mm | 44.29 cm3 | 56.3 g | 39.3 cm2 | 143.0 x 81.1 x 39.2 mm |
| [`qi2_side_21p8deg_left_landscape.stl`](./exports/qi2_side_21p8deg_left_landscape.stl) | Style 2 | Left (`+12 deg`) | Landscape | 88.0 mm | 44.29 cm3 | 56.3 g | 39.3 cm2 | 143.0 x 81.1 x 39.2 mm |
| [`qi2_top_21p8deg_landscape.stl`](./exports/qi2_top_21p8deg_landscape.stl) | Style 3 | Top (`0 deg`) | Landscape | 64.0 mm | 37.74 cm3 | 47.9 g | 26.0 cm2 | 76.8 x 84.6 x 35.4 mm |
| [`qi2_top_21p8deg_portrait.stl`](./exports/qi2_top_21p8deg_portrait.stl) | Style 3 | Top (`0 deg`) | Portrait | 88.0 mm | 47.81 cm3 | 60.7 g | 35.6 cm2 | 76.8 x 108.9 x 36.0 mm |

## Installation Notes

1. Dry test the ESR Qi2 puck by sliding it into the open `195 deg` cradle from the top opening while guiding the `6 x 6 x 29 mm` rigid neck behind the `0.90 mm` front fascia into the `7.4 mm` rear neck pocket. Verify the magnet ring sits `0.15 mm` proud of the retaining bevel.
2. Clean the puck back and the `32 x 32 mm` recessed cradle pocket with isopropyl alcohol, apply a `30 x 30 mm` 3M VHB square (`0.5 mm` thick), press the puck home, and snap the rigid neck past its rear `0.45 mm` nibs.
3. Press the flexible braided cord straight into the `5.4 mm` rear channel from behind, clicking it past the staggered retention nibs and through the rear VHB wing exit rib.
4. Clean the ThinkVision T24i bezel outer edge and rear plastic shell with isopropyl alcohol, apply 3M VHB strips (`0.5 to 0.8 mm` thick) inside the saddle alignment recesses, slide the `1.8 mm` front lip flush against the outer frame, and clamp firmly for `30` seconds.

## Build Command

```powershell
python src/thinkvision-qi2-mount/qi2_monitor_mount.py --all --previews
```
