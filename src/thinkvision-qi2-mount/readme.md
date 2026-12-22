# ThinkVision T24i Wireless Qi2 Monitor Mount Family

Parametric, SIMP Topology Optimized (Alien Meter 60%) 3D printable mount family for the **ESR Qi2 Magnetic Wireless Charger** (`B0CXDBBCQY`, 58.75 mm diameter by 8.50 mm thick with a rigid 6.0 x 6.0 x 29.0 mm side cable neck and 6.2 x 11.0 x 42.0 mm USB C plug) mounted to a 2x2 **Lenovo ThinkVision T24i** monitor array (16.5 mm bezel depth, 2.0 mm front frame, 539.8 mm monitor width).

<img src="./thumbnail.png" width="380" alt="ThinkVision T24i Qi2 mount family Cycles studio render"> <img src="./thumbnail_schematic.png" width="380" alt="ThinkVision T24i Qi2 cradle, USB-C channel section, and yaw plan schematic">

## Engineering Overview

* **Tolerance Proof Open C Cradle**: 195 degree wrap centered around the bottom (`165` degree open top entry chute) with a `59.25 mm` internal bore (`+0.50 mm` diametral clearance over `58.75 mm` puck) so minor FDM over extrusion never ruins a print.
* **Zero Gap MagSafe Face Retention**: `3.20 mm` backplate places the puck at `Z = 3.20 to 11.70 mm` (`7.45 mm` mid thickness). The cradle front rim stops at `11.55 mm` (`0.15 mm` recessed behind the `11.70 mm` magnetic face) so your phone seats flush with zero air gap. An inward 45 degree retaining bevel (`0.55 mm` radial overhang) paired with `1.40 mm` compliant spring flex relief slots (`11.5 deg` span) behind both upper cradle tips retains the puck perimeter, while a rear `32.0 x 32.0 x 0.50 mm` VHB pocket anchors the puck against MagSafe peel pull. A centered `18.0 mm` bore acts as both a passive thermal vent and a finger push out port.
* **Hybrid USB C Feed Window & Detented Cord Routing**: Combines effortless plug threading at the collar entry with sleek snap in cable retention down the arm and bezel wing:
  * **Contoured Flush Collar Notch & Wide USB C Feed In Opening (`14.40 x 10.55 mm`)**: Exits along `-158.0 deg` on Side mounts and `-90.0 deg` on Top mounts. The collar notch clears 100% of the curved outer collar (`33.625 mm` radius), inner retaining lip (`29.075 mm` radius), and bore wall across `14.40 mm` width with zero overhanging spikes, opening into a `14.40 x 20.4 mm` rear window (`r = 30.5 to 50.0 mm`, solid `1.00 mm` 5 layer front fascia at `Z = 10.55 to 11.55 mm`) with `8.25 mm` rigid diagonal clearance (`38 deg` feed angle) for the `11.0 x 6.2 x 42.0 mm` USB C plug.
  * **Snug Rigid Neck Tail & Vaulted Detented Braided Cord Channel (`7.40 mm` -> `5.40 x 6.40 mm`)**: Steps cleanly from the feed window into a `7.40 mm` rigid neck tail pocket (`r = 49.0 to 60.1 mm`, twin `0.45 mm` retention detents), then into a sleek `5.40 mm` wide by `6.40 mm` deep vaulted open back braided cord channel (self supporting 45 deg roof above `4.80 mm`) with staggered `0.75 mm` snap in retention detents (`3.90 mm` click in throat) along the arm and slim rear VHB wing exit rib. Verified against `collar_lip_gauge`, `plug_feed_gauge` (`12.5 x 7.5 x 42.0 mm`), and `wing_cord_gauge` (`0.000 mm3` collision across all 18 variants).
* **ThinkVision T24i Bezel Saddle**: Internal U channel width `17.50 mm` (`16.50 mm` bezel plus `1.00 mm` VHB tape allowance), `1.80 mm` front registration lip (strictly under the `2.00 mm` bezel frame so zero LCD pixels are obscured), and an `18.0 mm` deep rear VHB bonding wing (`82.0 mm` span on Side mounts, `74.0 mm` span on Top mounts).
* **Exact 3 Axis Zero Roll Optical Compensation**: Every compound angle variant satisfies `R_mount = R_x(-mon_pitch) @ R_y(yaw) @ R_x(target_pitch)` so `R_world = R_y(yaw) @ R_x(target_pitch)` yields exact zero horizon roll (`|Y_world(e_x)| < 1e-5`):
  * **Style 1 (`side_0deg`)**: Bottom row `0.0 deg` monitors; phone sits at `0.0 deg` pitch and `12.0 deg` inward yaw (Left and Right mirrored variants).
  * **Style 2 (`side_21p8deg`)**: Top row `21.8 deg` downward pitched monitors; phone compensates back to `11.0 deg` downward pitch plus `12.0 deg` inward yaw (Left and Right mirrored variants).
  * **Style 3 (`top_21p8deg`)**: Top row `21.8 deg` downward pitched monitors; centered top edge saddle compensating back to `11.0 deg` downward pitch with `0.0 deg` yaw.
  * **Style 4 (`side_0deg_yaw45`)**: Zoom landscape selfie camera side mount for bottom `0.0 deg` monitors (`0.0 deg` pitch, `45.0 deg` inward yaw). On a 2x2 ThinkVision T24i array (`539.8 mm` width per monitor plus `88.0 mm` outboard offset = `~628 mm` lateral offset at `32 in` / `813 mm` viewer distance centered between the two monitors), the optical angle to the viewer is `atan(628 / 758) = 39.6 deg` (`~43 to 45 deg` at `27 to 29 in`), keeping you centered in Zoom landscape selfie framing.
  * **Style 5 (`side_21p8deg_yaw45`)**: Zoom landscape selfie camera side mount for top `21.8 deg` downward pitched monitors (`11.0 deg` downward pitch, `45.0 deg` inward yaw, hub shifted vertically so the compound diagonal arm lands dead center on the `82.0 mm` bezel saddle).

## SIMP Topology Optimization & Visual Previews

Each arm geometry is solved directly using a 2D Q4 bilinear plane stress multi load SIMP FEA solver (`scipy.sparse`, `p = 3.0`, sensitivity filter `r_min = 2.6` elements, `V_f = 0.44`) under combined gravity/tap, MagSafe peel torque, and oblique cable loads, then extruded into dual depth 45 degree chamfered aerospace chords (`11.55 mm`) and recessed interior truss webs (`7.20 mm`) flanking the `21.2 mm` feed window, `14.4 mm` neck tail, and `13.0 mm` braided cord spines.

* **SIMP Density & Von Mises FEA Heatmaps**: [`previews/topo_fea_heatmap.png`](./previews/topo_fea_heatmap.png)
* **5 Style Multi Angle Studio Inspection**: [`previews/style_matrix.png`](./previews/style_matrix.png)
* **Hybrid USB C Feed Window & Detented Cord Channel**: [`previews/cradle_closeup.png`](./previews/cradle_closeup.png)

<img src="./previews/style_matrix.png" width="760" alt="5 Style Multi Angle Studio Inspection">
<img src="./previews/cradle_closeup.png" width="760" alt="Hybrid USB C Feed Window and Detented Cord Channel Closeup">
<img src="./previews/topo_fea_heatmap.png" width="760" alt="SIMP Density and Von Mises FEA Heatmaps">

### Solved SIMP Compliance Convergence (`scipy.sparse`, Alien Meter 60%)

* Side 12 deg Portrait (`96 x 76`, `53.2 mm` reach): `261360.07 -> 130754.93` (`6.24 s`)
* Side 12 deg Landscape (`132 x 76`, `90.0 mm` reach): `336800.31 -> 146579.36` (`9.86 s`)
* Top Landscape (`76 x 76`, `65.2 mm` reach): `13349.40 -> 3725.32` (`5.02 s`)
* Top Portrait (`76 x 104`, `89.6 mm` reach): `17869.71 -> 5327.39` (`7.20 s`)
* Side 45 deg Portrait 0 deg (`107 x 76`, `65.1 mm` reach): `275348.27 -> 135955.62` (`7.67 s`)
* Side 45 deg Landscape (`158 x 76`, `116.1 mm` reach): `425878.09 -> 170725.98` (`11.34 s`)
* Side 45 deg Portrait 21.8 deg (`121 x 76`, `79.3 mm` reach): `305280.89 -> 139527.24` (`8.13 s`)

## Print Settings

* **Orientation**: Import STLs directly as exported (`Z_min = 0.000`). Every variant sits directly on a large flat datum face (`27.1 to 47.4 cm2` verified bed contact) so layer lines run parallel to both C cradle hoop tension and cantilever bending:
  * **Styles 1, 2, 4, and 5 (Side mounts)**: Print **Cradle Back Down** (`29.9 to 47.4 cm2` flat bed contact). The `1.50 mm` arm snap in detents sit directly on the build plate, and the `5.40 mm` cord channel roof vaults at 45 deg so internal channels self support cleanly.
  * **Style 3 (Top mounts)**: Print **Face Down** (`27.1 to 37.8 cm2` flat bed contact on the flush front cradle rim, cable fascia, and SIMP truss). The rear open `14.40 mm` feed window and `5.40 mm` cord trench face straight upward, leaving internal cable channels completely clean.
* **Material**: PETG or ASA strongly recommended to handle sustained Qi2 charging warmth, compliant flex tip actuation, and snap in cord detent elasticity without creep. PLA+ is acceptable only in cool rooms with light phones.
* **Supports**: **Tree supports touching buildplate only** under the angled bezel saddle/rear wing, plus manual support blockers inside the `14.40 mm` feed pocket, `7.40 mm` neck pocket, and `5.40 mm` detented cord channel on Side mounts so detents and channel walls stay completely smooth. Do NOT enable "Everywhere" supports.
* **Nozzle and Layer Height**: `0.4 mm` nozzle at `0.20 mm` layer height (resolves the `0.55 mm` retaining bevel, `0.75 mm` cord detents, and `1.00 mm` 5 layer front fascia cleanly).
* **Walls, Top/Bottom, and Infill**: `4` perimeter walls (`1.6 mm`), `5` top and `5` bottom layers, `25%` gyroid infill.
* **Bed Adhesion / Brim**: Optional `4 mm` outer brim on textured PEI sheets (all 18 parts already carry `27.1 to 47.4 cm2` flat bed contact).
* **Exported Files / Volumes**: 18 manifold single shell binary STLs in [`exports/`](./exports) (`31.14 to 60.55 cm3`, `~39.6 to 76.9 g` PETG).

## Variant Matrix (18 Exported STLs)

All 18 binary STLs in [`exports/`](./exports) pass `manifold3d` verification (`Error.NoError`, `1` connected shell, `Z_min = 0.000`, `>= 27.1 cm2` flat bed contact, `0` puck bore violations, `0` floating retaining lip vertices, `0.000 mm3` collision against `plug_feed_gauge` (`12.5 x 7.5 x 42.0 mm` at `38 deg`) and `wing_cord_gauge`, `0` rigid neck or detented cord channel intrusions, and verified `165 x 80 x 10 mm` phone bezel clearance on all 45 deg Zoom mounts).

| STL File | Style | Edge & Yaw | Phone Orientation | Arm Offset | Volume | Est. PETG Mass | Bed Contact | Bed Bounding Box |
|---|---|---|---|---|---|---|---|---|
| [`qi2_side_0deg_right_portrait.stl`](./exports/qi2_side_0deg_right_portrait.stl) | Style 1 | Right (`-12 deg`) | Portrait | 52.0 mm | 31.14 cm3 | 39.6 g | 29.9 cm2 | 104.9 x 85.1 x 26.9 mm |
| [`qi2_side_0deg_left_portrait.stl`](./exports/qi2_side_0deg_left_portrait.stl) | Style 1 | Left (`+12 deg`) | Portrait | 52.0 mm | 31.14 cm3 | 39.6 g | 29.9 cm2 | 104.9 x 85.1 x 26.9 mm |
| [`qi2_side_0deg_right_landscape.stl`](./exports/qi2_side_0deg_right_landscape.stl) | Style 1 | Right (`-12 deg`) | Landscape | 88.0 mm | 42.94 cm3 | 54.5 g | 40.0 cm2 | 141.6 x 85.0 x 27.2 mm |
| [`qi2_side_0deg_left_landscape.stl`](./exports/qi2_side_0deg_left_landscape.stl) | Style 1 | Left (`+12 deg`) | Landscape | 88.0 mm | 42.94 cm3 | 54.5 g | 40.0 cm2 | 141.6 x 85.0 x 27.2 mm |
| [`qi2_side_21p8deg_right_portrait.stl`](./exports/qi2_side_21p8deg_right_portrait.stl) | Style 2 | Right (`-12 deg`) | Portrait | 52.0 mm | 35.96 cm3 | 45.7 g | 29.9 cm2 | 106.1 x 87.3 x 40.2 mm |
| [`qi2_side_21p8deg_left_portrait.stl`](./exports/qi2_side_21p8deg_left_portrait.stl) | Style 2 | Left (`+12 deg`) | Portrait | 52.0 mm | 35.96 cm3 | 45.7 g | 29.9 cm2 | 106.1 x 87.3 x 40.2 mm |
| [`qi2_side_21p8deg_right_landscape.stl`](./exports/qi2_side_21p8deg_right_landscape.stl) | Style 2 | Right (`-12 deg`) | Landscape | 88.0 mm | 47.99 cm3 | 60.9 g | 40.0 cm2 | 142.8 x 90.0 x 40.5 mm |
| [`qi2_side_21p8deg_left_landscape.stl`](./exports/qi2_side_21p8deg_left_landscape.stl) | Style 2 | Left (`+12 deg`) | Landscape | 88.0 mm | 47.99 cm3 | 60.9 g | 40.0 cm2 | 142.8 x 90.0 x 40.5 mm |
| [`qi2_top_21p8deg_landscape.stl`](./exports/qi2_top_21p8deg_landscape.stl) | Style 3 | Top (`0 deg`) | Landscape | 64.0 mm | 38.84 cm3 | 49.3 g | 27.1 cm2 | 76.2 x 84.6 x 35.4 mm |
| [`qi2_top_21p8deg_portrait.stl`](./exports/qi2_top_21p8deg_portrait.stl) | Style 3 | Top (`0 deg`) | Portrait | 88.0 mm | 49.29 cm3 | 62.6 g | 37.8 cm2 | 76.2 x 108.9 x 36.0 mm |
| [`qi2_side_0deg_yaw45_right_portrait.stl`](./exports/qi2_side_0deg_yaw45_right_portrait.stl) | Style 4 | Right (`-45 deg`) | Portrait | 52.0 mm | 37.80 cm3 | 48.0 g | 33.2 cm2 | 117.6 x 85.0 x 22.7 mm |
| [`qi2_side_0deg_yaw45_left_portrait.stl`](./exports/qi2_side_0deg_yaw45_left_portrait.stl) | Style 4 | Left (`+45 deg`) | Portrait | 52.0 mm | 37.80 cm3 | 48.0 g | 33.2 cm2 | 117.6 x 85.0 x 22.7 mm |
| [`qi2_side_0deg_yaw45_right_landscape.stl`](./exports/qi2_side_0deg_yaw45_right_landscape.stl) | Style 4 | Right (`-45 deg`) | Landscape | 88.0 mm | 53.99 cm3 | 68.6 g | 47.4 cm2 | 168.5 x 85.0 x 22.7 mm |
| [`qi2_side_0deg_yaw45_left_landscape.stl`](./exports/qi2_side_0deg_yaw45_left_landscape.stl) | Style 4 | Left (`+45 deg`) | Landscape | 88.0 mm | 53.99 cm3 | 68.6 g | 47.4 cm2 | 168.5 x 85.0 x 22.7 mm |
| [`qi2_side_21p8deg_yaw45_right_portrait.stl`](./exports/qi2_side_21p8deg_yaw45_right_portrait.stl) | Style 5 | Right (`-45 deg`) | Portrait | 62.0 mm | 48.72 cm3 | 61.9 g | 37.1 cm2 | 137.7 x 87.5 x 29.4 mm |
| [`qi2_side_21p8deg_yaw45_left_portrait.stl`](./exports/qi2_side_21p8deg_yaw45_left_portrait.stl) | Style 5 | Left (`+45 deg`) | Portrait | 62.0 mm | 48.72 cm3 | 61.9 g | 37.1 cm2 | 137.7 x 87.5 x 29.4 mm |
| [`qi2_side_21p8deg_yaw45_right_landscape.stl`](./exports/qi2_side_21p8deg_yaw45_right_landscape.stl) | Style 5 | Right (`-45 deg`) | Landscape | 88.0 mm | 60.55 cm3 | 76.9 g | 47.4 cm2 | 174.5 x 87.5 x 29.5 mm |
| [`qi2_side_21p8deg_yaw45_left_landscape.stl`](./exports/qi2_side_21p8deg_yaw45_left_landscape.stl) | Style 5 | Left (`+45 deg`) | Landscape | 88.0 mm | 60.55 cm3 | 76.9 g | 47.4 cm2 | 174.5 x 87.5 x 29.5 mm |

## Installation Notes

1. Feed the `6.2 x 11.0 x 42.0 mm` USB C plug cleanly from the front cradle cavity through the `14.40 x 10.55 mm` collar feed window (`r = 30.5 to 50.0 mm`) out the open rear.
2. Slide the ESR Qi2 puck into the open `195 deg` cradle from the top opening while clicking the `6 x 6 x 29 mm` rigid neck into the `7.40 mm` tail pocket (`0.45 mm` detents) behind the `1.00 mm` front fascia. Snap the braided cord firmly past the staggered `0.75 mm` detents along the `5.40 mm` arm trench and rear VHB wing clips.
3. Clean the puck back and the `32 x 32 mm` recessed cradle pocket with isopropyl alcohol, apply a `30 x 30 mm` 3M VHB square (`0.5 mm` thick), and press the puck home.
4. Clean the ThinkVision T24i bezel outer edge and rear plastic shell with isopropyl alcohol, apply 3M VHB strips (`0.5 to 0.8 mm` thick) on the rear wing faces above and below the exit channel, slide the `1.8 mm` front lip flush against the outer frame, and clamp firmly for `30` seconds.

## Build Command

```powershell
python src/thinkvision-qi2-mount/qi2_monitor_mount.py --all --previews
```
