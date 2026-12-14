# ThinkVision T24i Wireless Qi2 Monitor Mount Family

Parametric, SIMP Topology Optimized (Alien Meter 60%) 3D printable mount family for the **ESR Qi2 Magnetic Wireless Charger** (`B0CXDBBCQY`, 58.75 mm diameter by 8.50 mm thick with a rigid 6.0 x 6.0 x 29.0 mm side cable neck and 6.2 x 11.0 x 42.0 mm USB C plug) mounted to a 2x2 **Lenovo ThinkVision T24i** monitor array (16.5 mm bezel depth, 2.0 mm front frame).

<img src="./thumbnail.png" width="480" alt="ThinkVision T24i Qi2 mount family hero studio render">

## Engineering Overview

* **Tolerance Proof Open C Cradle**: 195 degree wrap centered around the bottom (`165` degree open top entry chute) with a `59.25 mm` internal bore (`+0.50 mm` diametral clearance over `58.75 mm` puck) so minor FDM over extrusion never ruins a print.
* **Zero Gap MagSafe Face Retention**: `3.20 mm` backplate places the puck at `Z = 3.20 to 11.70 mm` (`7.45 mm` mid thickness). The cradle front rim stops at `11.55 mm` (`0.15 mm` recessed behind the `11.70 mm` magnetic face) so your phone seats flush with zero air gap. An inward 45 degree retaining bevel (`0.55 mm` radial overhang) paired with `1.40 mm` compliant spring flex relief slots (`11.5 deg` span) behind both upper cradle tips retains the puck perimeter, while a rear `32.0 x 32.0 x 0.50 mm` VHB pocket anchors the puck against MagSafe peel pull. A centered `18.0 mm` bore acts as both a passive thermal vent and a finger push out port.
* **Oversized Front Concealed, Rear Open USB C Pass Through Routing (`>= +3.0 mm` Clearance)**: Every channel, retaining lip cutout, and exit slot clears the full `6.2 x 11.0 x 42.0 mm` USB C connector flat with zero snap nibs or pinch points:
  * **Contoured Flush Collar Notch & Radial Neck Tunnel (`14.40 x 10.55 mm`)**: Exits along `-158.0 deg` on Side mounts and `-90.0 deg` on Top mounts. The collar notch intersects the circular outer collar perimeter (`33.625 mm` radius) cleanly across the full `14.40 mm` width, clearing 100% of both the inner retaining lip (`29.075 mm` radius) and bore wall (`29.625 mm` radius) with zero overhanging spikes, then feeds into a rear open `14.40 x 30.50 x 10.55 mm` pocket (`Z = 0.0 to 10.55 mm`, leaving a solid `1.00 mm` 5 layer front fascia at `Z = 10.55 to 11.55 mm`). Clear envelope exceeds the `11.0 mm` plug width by `+3.40 mm` and the `6.2 mm` plug thickness by `+4.35 mm`.
  * **Unobstructed Rear Arm & Bezel Exit Trench (`14.00 x 9.40 mm`)**: Flows directly from the neck pocket along a rectangular `14.00 mm` wide by `9.40 mm` deep open back trench (`2.15 mm` solid front wall, `+3.00 mm` wider and `+3.20 mm` deeper than the `11.0 x 6.2 mm` USB C plug) straight through the root gusset and rear VHB wing exit behind the monitor (`14.0 x 20.2 mm` top bezel pass through on Top mounts). Verified against `collar_lip_gauge` (`0` floating retaining lip vertices) and a `12.5 x 7.5 mm` virtual connector boolean gauge (`0.000 mm3` collision across all 10 variants).
* **ThinkVision T24i Bezel Saddle**: Internal U channel width `17.50 mm` (`16.50 mm` bezel plus `1.00 mm` VHB tape allowance), `1.80 mm` front registration lip (strictly under the `2.00 mm` bezel frame so zero LCD pixels are obscured), and an `18.0 mm` deep rear VHB bonding wing (`82.0 mm` span on Side mounts, `74.0 mm` span on Top mounts).
* **Exact 3 Axis Zero Roll Optical Compensation**: Every compound angle variant satisfies `R_mount = R_x(-mon_pitch) @ R_y(yaw) @ R_x(target_pitch)` so `R_world = R_y(yaw) @ R_x(target_pitch)` yields exact zero horizon roll (`|Y_world(e_x)| < 1e-5`) while aiming the phone cleanly at the centered viewer (`32` inches / `813 mm` eye distance):
  * **Style 1 (`side_0deg`)**: Bottom row `0.0 deg` monitors; phone sits at `0.0 deg` pitch and `12.0 deg` inward yaw (Left and Right mirrored variants).
  * **Style 2 (`side_21p8deg`)**: Top row `21.8 deg` downward pitched monitors; phone compensates back to `11.0 deg` downward pitch (matching `atan(163 / 813) = 11.3 deg` to eye line) plus `12.0 deg` inward yaw (Left and Right mirrored variants).
  * **Style 3 (`top_21p8deg`)**: Top row `21.8 deg` downward pitched monitors; centered top edge saddle compensating back to `11.0 deg` downward pitch with `0.0 deg` yaw.

## SIMP Topology Optimization & Visual Previews

Each arm geometry is solved directly using a 2D Q4 bilinear plane stress multi load SIMP FEA solver (`scipy.sparse`, `p = 3.0`, sensitivity filter `r_min = 2.6` elements, `V_f = 0.44`) under combined gravity/tap, MagSafe peel torque, and oblique cable loads, then extruded into dual depth 45 degree chamfered aerospace chords (`11.55 mm`) and recessed interior truss webs (`7.20 mm`) flanking the `21.2 mm` neck and `20.4 mm` cord spines.

* **SIMP Density & Von Mises FEA Heatmaps**: [`previews/topo_fea_heatmap.png`](./previews/topo_fea_heatmap.png)
* **3 Style Multi Angle Studio Inspection**: [`previews/style_matrix.png`](./previews/style_matrix.png)
* **Front Concealed Fascia & Oversized Rear USB C Channel**: [`previews/cradle_closeup.png`](./previews/cradle_closeup.png)

<img src="./previews/style_matrix.png" width="760" alt="3 Style Multi Angle Studio Inspection">
<img src="./previews/cradle_closeup.png" width="760" alt="Front Concealed Fascia and Oversized Rear USB C Channel Closeup">
<img src="./previews/topo_fea_heatmap.png" width="760" alt="SIMP Density and Von Mises FEA Heatmaps">

### Solved SIMP Compliance Convergence (`scipy.sparse`, Alien Meter 60%)

* Side Portrait (`96 x 76`): `261262.49 -> 130778.86` (`6.23 s`)
* Side Landscape (`132 x 76`): `315007.88 -> 148525.44` (`9.35 s`)
* Top Landscape (`76 x 76`): `13323.98 -> 3692.52` (`4.82 s`)
* Top Portrait (`76 x 104`): `17691.71 -> 5159.53` (`7.12 s`)

## Print Settings

* **Orientation**: Import STLs directly as exported (`Z_min = 0.000`). Every variant sits directly on a large flat datum face (`26.8 to 38.7 cm2` verified bed contact) so layer lines run parallel to both C cradle hoop tension and cantilever bending:
  * **Styles 1 and 2 (Side mounts)**: Print **Cradle Back Down** (`28.7 to 37.2 cm2` flat bed contact). Only the angled outer bezel saddle rises upward.
  * **Style 3 (Top mounts)**: Print **Face Down** (`26.8 to 38.7 cm2` flat bed contact on the flush front cradle rim, cable fascia, and SIMP truss). The rear open `14.40 mm` neck pocket and `14.00 mm` USB C cord trench face straight upward, leaving internal cable channels completely clean.
* **Material**: PETG or ASA strongly recommended to handle sustained Qi2 charging warmth and compliant flex tip actuation without creep. PLA+ is acceptable only in cool rooms with light phones.
* **Supports**: **Tree supports touching buildplate only**, plus manual support blockers inside the rear `14.00 mm` cord channel and `14.40 mm` neck pocket on Side mounts so the channel walls stay completely smooth. Do NOT enable "Everywhere" supports.
* **Nozzle and Layer Height**: `0.4 mm` nozzle at `0.20 mm` layer height (resolves the `0.55 mm` retaining bevel and `1.00 mm` 5 layer front fascia cleanly).
* **Walls, Top/Bottom, and Infill**: `4` perimeter walls (`1.6 mm`), `5` top and `5` bottom layers, `25%` gyroid infill.
* **Bed Adhesion / Brim**: Optional `4 mm` outer brim on textured PEI sheets (all 10 parts already carry `26.8 to 38.7 cm2` flat bed contact).
* **Exported Files / Volumes**: 10 manifold single shell binary STLs in [`exports/`](./exports) (`29.54 to 46.67 cm3`, `~37.5 to 59.3 g` PETG).

## Variant Matrix (10 Exported STLs)

All 10 binary STLs in [`exports/`](./exports) pass `manifold3d` verification (`Error.NoError`, `1` connected shell, `Z_min = 0.000`, `>= 26.8 cm2` flat bed contact, `0` puck bore violations, `0` floating retaining lip vertices, `0.000 mm3` 3D boolean interference against the `14.32 mm` floating lip gauge and `12.5 x 7.5 mm` virtual USB C connector clearance gauge across neck, cord, and rear wing exit).

| STL File | Style | Edge & Yaw | Phone Orientation | Arm Offset | Volume | Est. PETG Mass | Bed Contact | Bed Bounding Box |
|---|---|---|---|---|---|---|---|---|
| [`qi2_side_0deg_right_portrait.stl`](./exports/qi2_side_0deg_right_portrait.stl) | Style 1 | Right (`-12 deg`) | Portrait | 52.0 mm | 29.54 cm3 | 37.5 g | 28.7 cm2 | 104.4 x 85.0 x 26.9 mm |
| [`qi2_side_0deg_left_portrait.stl`](./exports/qi2_side_0deg_left_portrait.stl) | Style 1 | Left (`+12 deg`) | Portrait | 52.0 mm | 29.54 cm3 | 37.5 g | 28.7 cm2 | 104.4 x 85.0 x 26.9 mm |
| [`qi2_side_0deg_right_landscape.stl`](./exports/qi2_side_0deg_right_landscape.stl) | Style 1 | Right (`-12 deg`) | Landscape | 88.0 mm | 39.77 cm3 | 50.5 g | 37.2 cm2 | 141.1 x 85.0 x 27.2 mm |
| [`qi2_side_0deg_left_landscape.stl`](./exports/qi2_side_0deg_left_landscape.stl) | Style 1 | Left (`+12 deg`) | Landscape | 88.0 mm | 39.77 cm3 | 50.5 g | 37.2 cm2 | 141.1 x 85.0 x 27.2 mm |
| [`qi2_side_21p8deg_right_portrait.stl`](./exports/qi2_side_21p8deg_right_portrait.stl) | Style 2 | Right (`-12 deg`) | Portrait | 52.0 mm | 34.30 cm3 | 43.6 g | 28.7 cm2 | 106.1 x 87.2 x 40.2 mm |
| [`qi2_side_21p8deg_left_portrait.stl`](./exports/qi2_side_21p8deg_left_portrait.stl) | Style 2 | Left (`+12 deg`) | Portrait | 52.0 mm | 34.30 cm3 | 43.6 g | 28.7 cm2 | 106.1 x 87.2 x 40.2 mm |
| [`qi2_side_21p8deg_right_landscape.stl`](./exports/qi2_side_21p8deg_right_landscape.stl) | Style 2 | Right (`-12 deg`) | Landscape | 88.0 mm | 44.75 cm3 | 56.8 g | 37.1 cm2 | 142.8 x 90.0 x 40.5 mm |
| [`qi2_side_21p8deg_left_landscape.stl`](./exports/qi2_side_21p8deg_left_landscape.stl) | Style 2 | Left (`+12 deg`) | Landscape | 88.0 mm | 44.75 cm3 | 56.8 g | 37.1 cm2 | 142.8 x 90.0 x 40.5 mm |
| [`qi2_top_21p8deg_landscape.stl`](./exports/qi2_top_21p8deg_landscape.stl) | Style 3 | Top (`0 deg`) | Landscape | 64.0 mm | 37.40 cm3 | 47.5 g | 26.8 cm2 | 76.2 x 84.6 x 40.0 mm |
| [`qi2_top_21p8deg_portrait.stl`](./exports/qi2_top_21p8deg_portrait.stl) | Style 3 | Top (`0 deg`) | Portrait | 88.0 mm | 46.67 cm3 | 59.3 g | 38.7 cm2 | 76.2 x 108.9 x 40.6 mm |

## Installation Notes

1. Thread or lay the `6.2 x 11.0 x 42.0 mm` USB C connector flat through the contoured `14.40 x 10.55 mm` collar notch and neck pocket, `14.00 x 9.40 mm` rear arm trench, and rear bezel wing exit behind the monitor.
2. Dry test the ESR Qi2 puck by sliding it into the open `195 deg` cradle from the top opening while guiding the `6 x 6 x 29 mm` rigid neck behind the `1.00 mm` front fascia into the `14.40 mm` rear neck pocket. Verify the magnet ring sits `0.15 mm` proud of the retaining bevel.
3. Clean the puck back and the `32 x 32 mm` recessed cradle pocket with isopropyl alcohol, apply a `30 x 30 mm` 3M VHB square (`0.5 mm` thick), and press the puck home.
4. Clean the ThinkVision T24i bezel outer edge and rear plastic shell with isopropyl alcohol, apply 3M VHB strips (`0.5 to 0.8 mm` thick) on the rear wing faces above and below the exit channel, slide the `1.8 mm` front lip flush against the outer frame, and clamp firmly for `30` seconds.

## Build Command

```powershell
python src/thinkvision-qi2-mount/qi2_monitor_mount.py --all --previews
```
