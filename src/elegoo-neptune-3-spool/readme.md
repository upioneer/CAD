# Elegoo Neptune 3 Pro Reinforced Spool Holder Remix

<img src="./thumbnail.png" width="380" alt="Elegoo Neptune 3 Pro reinforced spool holder trio studio render"> <img src="./thumbnail_schematic.png" width="380" alt="Elegoo Neptune 3 Pro reinforced spool holder cutaway and variant schematic">

* Reinforced parametric remix of the stock `Spool_holder_EN3P.stl` built with Python and `manifold3d`, preserving the exact bit for bit stock Elegoo Neptune 3 Pro external threads while strengthening both failure points.
* **End plate failure fix**: Thickened the snapped flange from `2.10 mm` to **`5.00 mm`** (`OD 45.0 mm`, `0.80 mm` outer chamfers), added a smooth **`R = 5.00 mm` concave root fillet** eliminating the sharp `90°` stress riser, and added a tapered internal sleeve (`ID 19.0 mm`, `5.50 mm` root wall through `Z = 0..12.0 mm` tapering back to stock `ID 25.0 mm` at `Z = 22.0 mm`).
* **Threaded end failure fix**: Added a matching self supporting tapered internal sleeve (`Z = 84.0..109.002 mm`) reducing the mounting core to `ID 19.0 mm`, increasing thread root wall thickness from `1.435 mm` to **`4.435 mm`** (over `3x` thicker) plus a smooth spool side collar ramp blend (`Z = 94.5..98.0 mm`, strictly below the `Z = 99.0 mm` seating shoulder).
* Ships in three Alien Meter variants (`0%` Classical Solid, `50%` Aerospace Topo, and `80%` Biomimetic Exo Frame), all `100%` support free upright prints.

## Previews

<img src="./previews/variant_comparison.png" width="640" alt="Side by side comparison of Stock, 0 percent Solid, 50 percent Aerospace, and 80 percent Biomimetic spool holders">
<img src="./previews/cross_section_cutaway.png" width="640" alt="Half section cutaway exposing the 5.0 mm flange, R5 root fillet, and dual ID 19 mm internal reinforcement sleeves">

## Variant Comparison and Topology Telemetry

Reference telemetry computed via `.skills/cad-tools/scripts/topo_engine.py` (`PA12` baseline, `25 N` spool reference load) alongside measured `manifold3d` STL metrics:

| Variant | Alien Meter | Exported STL | Volume | Est. PETG Weight | Bed Contact | Genus | Engine FS | Structural Verdict |
|---|---|---|---|---|---|---|---|---|
| Stock baseline | Reference | `Spool_holder_EN3P.stl` | `24.40 cm3` | `~31.0 g` | `10.99 cm2` | `1` | Reference | Snapped at `2.1 mm` sharp flange |
| **Classical Solid** | `0%` | `exports/spool_holder_en3p_solid_0pct.stl` | `36.37 cm3` | `~46.2 g` | `11.95 cm2` | `1` | `3.60` | High rigidity, recommended daily driver |
| **Aerospace Topo** | `50%` | `exports/spool_holder_en3p_aero_50pct.stl` | `32.92 cm3` | `~41.8 g` | `10.40 cm2` | `19` | `1.63` | Aerospace compliant (`FS >= 1.5`) |
| **Biomimetic Exo** | `80%` | `exports/spool_holder_en3p_alien_80pct.stl` | `30.03 cm3` | `~38.1 g` | `9.49 cm2` | `31` | `1.02` | Experimental skeletal styling (`FS < 1.5`) |

## Key Reinforced Dimensions

* **Total Height**: `109.002 mm` (stock `106.102 mm` shifted `+2.90 mm` in `+Z` to absorb the thicker end plate without changing thread pitch or bracket seating).
* **End Plate**: `45.00 mm` OD, **`5.00 mm`** thick (`Z = 0.0..5.0 mm`), `0.80 mm` top and bottom outer rim chamfers, **`R = 5.00 mm`** concave root fillet (`Z = 5.0..10.0 mm`).
* **Usable Barrel**: `30.00 mm` OD, flat span `Z = 10.0..94.5 mm` (`~84.5 mm` clear for standard `1 kg` spools).
* **Internal Bore**: Reinforced `ID = 19.0 mm` at both ends (`Z = 0..12 mm` and `Z = 92..109 mm`) tapering smoothly (`69° to 73°` from horizontal) to stock `ID = 25.0 mm` through the mid barrel.
* **Thread Preservation**: Stock external threads shifted intact to `Z = 99.0..109.002 mm`; outer radius delta measured **`0.0000 mm`** across all three exported variants.
* **Mid Barrel Apertures (`50%` and `80%`)**: Strictly confined to `Z = 22.0..81.0 mm` so neither internal reinforcement sleeve is punctured. Every diamond and arch peak stays steeper than `45°` from horizontal.

## Print Settings

* **Orientation**: Upright on the flat chamfered end plate (`Z = 0`, threads facing up). Concentric ring perimeters wrap continuously around the flange, fillet, barrel, and threads.
* **Material**: **PETG** (recommended for impact toughness, layer adhesion, and creep resistance under loaded `1 kg` spools) or **ASA**. Avoid standard PLA for this part due to brittle layer fracture at the end plate.
* **Supports**: None required (`100%` support free for all three variants). Measured custom zone overhangs (`< 45°`, `Z = 0.05..98.5 mm`) are **`1.0 mm2` (`0.01%`)** across all three exports.
* **Nozzle and Layer Height**: `0.4 mm` nozzle at **`0.16 mm`** layer height (crisp external thread engagement on the Neptune 3 Pro nut).
* **Walls, Top/Bottom, and Infill**: **`5` perimeter walls (`2.0 mm`)** so the entire `2.5 mm` mid barrel and reinforced root zones print nearly solid, `6` top and `6` bottom shell layers, `30%` gyroid infill.
* **Bed Adhesion / Brim**: Optional for `0%` Solid (`11.95 cm2` bed contact); **`4 to 5 mm` outer brim recommended** for `50%` Aerospace (`10.40 cm2`) and `80%` Biomimetic (`9.49 cm2`) due to the tall `109 mm` aspect ratio.
* **Exported Files / Volumes**:
  * `exports/spool_holder_en3p_solid_0pct.stl` (`35,176` tris, `36.37 cm3`, `~46.2 g` PETG)
  * `exports/spool_holder_en3p_aero_50pct.stl` (`36,968` tris, `32.92 cm3`, `~41.8 g` PETG)
  * `exports/spool_holder_en3p_alien_80pct.stl` (`37,532` tris, `30.03 cm3`, `~38.1 g` PETG)

## Build and Verification

* **Rebuild command**: `python src/elegoo-neptune-3-spool/neptune3_spool_remix.py`
* **Watertightness**: All three exports verified single component watertight manifolds (`manifold3d` `status = Error.NoError`, `comps = 1`), exact `Z = 0.000..109.002 mm`, and **`0.0000 mm`** thread outer radius delta against the stock mesh.
* **Original source**: `Spool_holder_EN3P.stl` preserved untouched in this folder.
