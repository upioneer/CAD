# Address Sign 503 (Castellar)

<img src="./thumbnail.png" width="380" alt="Castellar 503 imperial relief brick address sign and brass plug caps studio render"> <img src="./thumbnail_schematic.png" width="380" alt="Castellar 503 dark technical orthographic elevation and mounting section schematic">

* Monolithic parametric brick address sign spelling **"503"** in authentic **Castellar** (`CASTELAR.TTF`) extracted directly from exact **analytic TrueType quadratic Bezier outlines** (`0.008 mm` chord sagitta tolerance, `128` segment circular offsets and screw bores, zero pixel staircase kinks) at **`5.0 in` (`127.0 mm`)** bold mid setback residential digit height, tied together by an architectural underline bar so the entire sign mounts as one aligned piece.
* Sized specifically for single piece printing on an **Elegoo Neptune 3 Max (`420 x 420 mm` bed)** in outdoor **PETG**, flat back down with **zero supports (`0.00 cm2` unintended overhangs)** across every single exported STL.
* Ships **6 distinct stylized variations** (`V1` through `V4`, **V3 Open Ribbon Dual Color**, and **V3 Open Ribbon Accent Outline** with a dual color digit face) without removing any prior variant, plus a canonical snap in flush screw plug cap (`Qty: 3`).
* Engineered for brick mounting with exterior polyurethane masonry adhesive via **`45 deg` self supporting diagonal V groove glue channels** (`2.50 x 1.50 mm` at `7.5 mm` pitch, `39.8 deg` wall angle) bounded by a `4.5 mm` solid flat perimeter border, backed up by **`3` reinforced counterbored screw bosses** spaced on the exact **`8.00 in` (`203.2 mm`)** US modular brick course module (`3/16 in` Tapcon / `#10` / `M5`).

## Previews

<img src="./previews/variations_matrix.png" width="760" alt="2x2 studio comparison matrix of all four Castellar 503 stylized variations">

<img src="./previews/v3_open_ribbon_2color.png" width="460" alt="V3 Open Ribbon Dual Color studio render showing matte black base and chevron ribbon bar with raised brass accent Castellar numbers">

<img src="./previews/v3_open_ribbon_outline.png" width="460" alt="V3 Open Ribbon Accent Outline studio render showing matte black digit interiors and chevron ribbon bar framed by a raised 1.20 mm brass perimeter outline">

<img src="./previews/rear_mounting_detail.png" width="460" alt="Rear view of V1 showing diagonal V groove masonry adhesive channels, solid perimeter border, screw bores, and brass plug cap">

## Variation Comparison

All four signs share the exact same `5.0 in` (`127.0 mm`) Castellar digits, rear V groove adhesive interface, and `3 x` reinforced screw bosses (`X = -101.6, 0.0, +101.6 mm`).

| Variation | File | Qty | Dims (mm) | Solid Vol | Est. PETG | Bed Contact | Overhang >42 deg | Styling & Color Swap |
|---|---|---|---|---|---|---|---|---|
| V1 Imperial Relief | `address_503_v1_imperial_relief.stl` | 1 | `336.0 x 147.5 x 10.0` | `136.48 cm3` | `~94 g` | `148.3 cm2` | **`0.00 cm2`** | Raised Castellar inline on solid backing, lance twin rule bar, flush `10.0 mm` bosses. 2 color swap at `Z = 6.0 mm` (Layer `31`) |
| V2 Chiseled Monolith | `address_503_v2_chiseled_monolith.stl` | 1 | `342.0 x 149.5 x 11.6` | `191.88 cm3` | `~132 g` | `155.5 cm2` | **`0.00 cm2`** | Sculpted Roman V bevel letters with `2.0 mm` recessed inline flutes and stepped cornice plinth |
| V3 Open Castellar Ribbon | `address_503_v3_open_ribbon.stl` | 1 | `348.0 x 148.8 x 10.0` | `149.34 cm3` | `~102 g` | `144.0 cm2` | **`0.00 cm2`** | Open cut through Castellar (`+0.30 mm` reinforced strokes) on slotted double rule chevron bar |
| V3 Open Ribbon Dual Color | `address_503_v3_open_ribbon_2color.stl` | 1 | `348.0 x 148.8 x 12.4` | `168.35 cm3` | `~115 g` | `144.0 cm2` | **`0.00 cm2`** | Same black base ribbon and flush bosses (`0.00..10.00 mm`) with raised accent only digits (`+2.4 mm` to `12.40 mm`). 2 color swap at `Z = 10.0 mm` (Layer `51`) |
| V3 Open Ribbon Accent Outline | `address_503_v3_open_ribbon_outline.stl` | 1 | `348.0 x 148.8 x 11.8` | `156.60 cm3` | `~107 g` | `144.0 cm2` | **`0.00 cm2`** | Dual color digit face: black interior strokes, ribbon bar, and flush bosses (`0.00..10.00 mm`) framed by a raised `1.20 mm` wide accent perimeter outline (`+1.80 mm` to `11.80 mm`). 2 color swap at `Z = 10.0 mm` (Layer `51`) |
| V4 Art Deco Crest | `address_503_v4_art_deco_crest.stl` | 1 | `352.0 x 155.0 x 11.0` | `160.77 cm3` | `~110 g` | `207.1 cm2` | **`0.00 cm2`** | Contoured `+5.5 mm` shadow halo backplate, proud raised digits, rosette medallions, diamond finials. 2 color swap at `Z = 4.5 mm` (Layer `23`) |
| Flush Screw Plug Cap | `address_503_screw_plug_cap.stl` | 3 | `9.90 x 10.12 x 4.40` | `0.339 cm3` | `~0.4 g` | `0.78 cm2` | **`0.000 cm2`** | Canonical snap in cap concealing `Ø10.4 mm` counterbores flush with `3x` radial crush ribs |

## Customizing Parameters (CLI)

Regenerate any variation, resize the digits, change the house number, or adjust the masonry fastener bores directly from the command line. Every run revalidates watertightness, single component continuity, bed envelope, overhangs, bore clearances, and plug wiggle fit before writing `exports/metrics.json`.

```powershell
# Rebuild all 4 default 5 in "503" variations plus plug cap
python src/address-sign-503/address_sign_503.py

# Rebuild only V1 and V4 at 6 in (152.4 mm) height
python src/address-sign-503/address_sign_503.py --variants v1,v4 --digit-height 152.4

# Generate a custom house number with 1/4 in Tapcon bores (6.6 mm / 12.6 mm)
python src/address-sign-503/address_sign_503.py --text 1208 --screw-dia 6.6 --cbore-dia 12.6
```

## Print Settings

* **Orientation**: Import every STL directly as exported (`Z_min = 0.000`), flat brick mounting back resting directly on the textured PEI build plate (`142.3` to `206.9 cm2` bed contact). Print the canonical `address_503_screw_plug_cap.stl` `Qty: 3` flat top down so the visible cap faces match the bed texture.
* **Material**: Outdoor **PETG** (recommended for impact toughness, UV resistance, and heat tolerance above PLA on sunlit brick). Darker colors in direct western sun benefit from ASA if summer brick surface temperatures regularly exceed `75 C`.
* **Supports**: **None required (`0.00 cm2` unintended overhangs above `42 deg` on every STL)**. The rear diagonal V grooves slope at `39.8 deg` from vertical and self close cleanly with zero bridging.
* **Nozzle and Layer Height**: `0.4 mm` nozzle at **`0.20 mm` layer height**. Matches the stepped bevel increments and clean filament swap heights (`V1`: swap at `Z = 6.0 mm` / Layer `31`; `V3 Dual Color` and `V3 Accent Outline`: swap at `Z = 10.0 mm` / Layer `51`; `V4`: swap at `Z = 4.5 mm` / Layer `23`).
* **Dual Color Filament Swap Guide (`V3 Open Ribbon Dual Color` & `V3 Open Ribbon Accent Outline`, `0.20 mm` layers)**:
  * Layers `1 to 50` (`Z = 0.00..10.00 mm`): **Color A** (black PETG base, chevron ribbon underline bar, flush `10.0 mm` screw bosses, and digit interior faces on `V3 Accent Outline`).
  * **Full digit cap (`V3 Dual Color`)**: Layers `51 to 62` (`Z = 10.00..12.40 mm`) in **Color B** (accent PETG on the full raised `"503"` digit faces, `12` layers for solid opacity over black).
  * **Perimeter rim only (`V3 Accent Outline`)**: Layers `51 to 59` (`Z = 10.00..11.80 mm`) in **Color B** (accent PETG along the raised `1.20 mm` / `3` perimeter outline framing the matte black interior digit faces, `9` layers for full opacity).
  * In Cura `Pause at Layer` or `Filament Change`, pause after Layer `50` completes with **Redo Layer OFF**.
  * Print the `3` canonical `address_503_screw_plug_cap.stl` caps in **Color A** (black) so they blend flush into the chevron underline bar.
* **Walls, Top/Bottom, and Infill**: **`4` perimeter walls (`1.6 mm`)**, **`5` top and `5` bottom layers (`1.0 mm`)**, **`25%` gyroid infill**. Increase to `5` walls if relying primarily on Tapcon masonry screws without adhesive.
* **Bed Adhesion / Brim**: None required on any full sign (`142` to `207 cm2` bed footprint on the Neptune 3 Max). Optional `3 mm` brim on the three small `address_503_screw_plug_cap.stl` caps.
* **Brick Mounting Guide**:
  * **Adhesive primary**: Brush loose dust off the brick, apply a continuous snake bead of exterior polyurethane construction adhesive (for example Loctite PL Premium or exterior masonry silicone) inside the rear V groove zone staying inside the `4.5 mm` perimeter flat border, press firmly against the brick, and support briefly with painter tape while curing. Snap the `3` printed plug caps flush into the unused counterbores.
  * **Optional mechanical backup**: Drill `3` pilot holes at `X = -101.6, 0.0, +101.6 mm` (`8.00 in` brick course pitch) using a `5/32 in` masonry bit, drive `3/16 in` (`#10` or `M5`) stainless or blue coated Tapcon screws gently snug without over torquing onto the `5.50 mm` solid PETG boss floor, and snap the `3` plug caps over the heads.
* **Exported Files / Volumes (`exports/`)**:
  * `exports/address_503_v1_imperial_relief.stl` (`136.48 cm3`, `~94 g` PETG print estimate, `173.3 g` solid)
  * `exports/address_503_v2_chiseled_monolith.stl` (`191.88 cm3`, `~132 g` PETG print estimate, `243.7 g` solid)
  * `exports/address_503_v3_open_ribbon.stl` (`149.34 cm3`, `~102 g` PETG print estimate, `189.7 g` solid)
  * `exports/address_503_v3_open_ribbon_2color.stl` (`168.35 cm3`, `~115 g` PETG print estimate, `213.8 g` solid)
  * `exports/address_503_v3_open_ribbon_outline.stl` (`156.60 cm3`, `~107 g` PETG print estimate, `198.9 g` solid)
  * `exports/address_503_v4_art_deco_crest.stl` (`160.77 cm3`, `~110 g` PETG print estimate, `204.2 g` solid)
  * `exports/address_503_screw_plug_cap.stl` (`0.339 cm3`, `~0.4 g` PETG each, print `Qty: 3`)

## Verification and Audit

Automated verification recorded in [`exports/metrics.json`](./exports/metrics.json) and canonical deduplication confirmed via `cut_sheet.py audit-stl`:

* Curve smoothness (analytic TrueType quadratic Bezier, `0.008 mm` chord sagitta tolerance, `128` segment circles and offsets): `median_turn = 3.39 deg` across longest contour (only `8` intentional serif corners, down from `567` raster staircase kinks)
* Watertightness and manifold integrity: `Error.NoError`, **`components = 1`** on all `7` STLs (zero detached serif islands or floating fragments)
* Neptune 3 Max bed envelope (`420 x 420 mm`): `PASS` on every part (largest footprint `V4` at `352.0 x 155.0 mm`)
* Unintended overhangs `> 42 deg` from vertical: **`0.00 cm2`** on all `6` signs and **`0.000 cm2`** on the plug cap
* Screw bore and counterbore boolean clearance: **`0.0000 mm3`** interference on all `6` signs
* Solid PETG floor under screw head: **`5.50 mm`** verified on all `6` signs
* Plug cap core radial wiggle (`+/-0.20 mm`): **`0.0000 mm3`** collision on all `6` signs
* Canonical STL duplicate audit (`cut_sheet.py`): `7` unique canonical files, `0` redundant duplicates

## Build and Files

* Parametric generator: [`address_sign_503.py`](./address_sign_503.py)
* Schematic generator: [`preview.py`](./preview.py) generating `preview.svg` and `thumbnail_schematic.png`
* `thumbnail.png`: `640 x 640` Blender 4.5 Cycles hero render of `V1` alongside `3` brass plug caps
* `previews/variations_matrix.png`: labeled `2x2` studio sheet comparing `V1` through `V4`
* `previews/v3_open_ribbon_2color.png`: `640 x 640` dual color Cycles render showing matte black base/bar with raised brass accent Castellar numbers
* `previews/v3_open_ribbon_outline.png`: `640 x 640` dual color face Cycles render showing matte black digit interiors and bar framed by a raised `1.20 mm` brass perimeter outline
* `previews/rear_mounting_detail.png`: rear mounting view showing the `45 deg` V groove adhesive interface
* `exports/`: `7` binary STLs plus `metrics.json` audit record
