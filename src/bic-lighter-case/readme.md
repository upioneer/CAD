# BIC Lighter Case NOLA Embossed Remix

Parametric STL remix of the fleur de lis BIC lighter sleeve keeping the original sculpted fleur de lis intact on the back face and replacing the front emblem with matching sculpted chiseled ridge "NOLA" lettering wrapped cleanly onto the curved oval wall. Reinforced with +1.0 mm thicker walls and floor, chamfered rims, and a larger smoothly beveled bottom finger ejection hole.

<img src="./thumbnail.png" width="380" alt="BIC Lighter Case NOLA remix studio render in matte charcoal and brass"> <img src="./thumbnail_schematic.png" width="380" alt="BIC Lighter Case NOLA elevations, cutaway, and oval plan schematic">

## Model Overview

* **Source mesh**: [`bic-cover_lilie_03.stl`](./bic-cover_lilie_03.stl) (exact internal BIC cavity geometry extracted plus the 4 `+Y` fleur de lis shells while discarding the 4 `-Y` fleur de lis shells).
* **Generator script**: [`bic_nola_remix.py`](./bic_nola_remix.py) (`numpy`, `scipy`, `Pillow`, `manifold3d`).
* **Reinforced envelope**: 29.35 mm wide by 22.79 mm deep (including reliefs) by 70.70 mm tall, centered at `(0, 0)` with flat bottom sitting on `Z = 0.000 mm`.
* **Wall and floor thickness**: Side walls expanded outward by +1.00 mm (from `0.72 to 1.00 mm` up to `1.72 to 2.00 mm`) and bottom floor increased by +1.00 mm (from `0.70 mm` to `1.70 mm`) while keeping the internal lighter pocket untouched at `69.00 mm` deep.
* **Edge breaks**: Smooth 128 segment lofted perimeter with 0.45 mm bottom outer chamfer, 0.35 mm top outer chamfer, and 0.35 mm internal lead in bevel.
* **Enlarged beveled bottom punch hole**: Centered `10.0 mm` diameter bore (up from `5.0 mm`) with a curved 1.15 mm tall bottom entry bevel flaring to `12.2 mm` diameter (`<= 45` degree slope for support free printing) plus a 0.30 mm inner floor edge break for effortless fingertip lighter ejection.
* **Embossing style**: Sculpted chiseled ridge relief matching the opposite fleur de lis (`2.00` to `2.10 mm` peak depth on stacked/vertical presets, `1.55 mm` on the compact horizontal band), embedded `0.65 mm` into the outer wall and strictly clear of the inner lighter cavity (`0` cavity violations across all variants).

## Preview Sheets

Inspect every layout and font combination before slicing:

* **Full 4x4 Layout and Font Matrix**: [`previews/font_layout_matrix.png`](./previews/font_layout_matrix.png)
* **1:1 Close Up Font Samples (Front and Raking Lighting)**: [`previews/font_samples_closeup.png`](./previews/font_samples_closeup.png)
* **5 View Hero Sheet (Front NOLA, Back Fleur, Side Profile, Top Rim, Beveled Bottom Punch)**: [`previews/hero_comparison.png`](./previews/hero_comparison.png)

<img src="./previews/font_samples_closeup.png" width="760" alt="NOLA Font Samples Close Up Comparison">
<img src="./previews/font_layout_matrix.png" width="760" alt="Full 4x4 NOLA Layout and Font Matrix">

## Layout Variations

All 4 layouts are exported in the flagship **Heraldic Serif (Palatino Bold)** style in [`exports/`](./exports):

1. **Stacked 2x2 (`NO` over `LA`)**: [`bic_nola_stacked_2x2_heraldic_serif.stl`](./exports/bic_nola_stacked_2x2_heraldic_serif.stl)
   * Placed in the same upper badge zone as the fleur de lis (`Z_center = 49.8 mm`).
   * Watertight single solid: 124,620 triangles, 9.804 cm3.
2. **Vertical Stack (`N / O / L / A`)**: [`bic_nola_vertical_stack_heraldic_serif.stl`](./exports/bic_nola_vertical_stack_heraldic_serif.stl)
   * Upright stacked letters spanning `47.0 mm` along the face height (`Z_center = 38.5 mm`).
   * Watertight single solid: 128,538 triangles, 9.850 cm3.
3. **Vertical Rotated 90 (`NOLA` reading bottom to top)**: [`bic_nola_vertical_rot90_heraldic_serif.stl`](./exports/bic_nola_vertical_rot90_heraldic_serif.stl)
   * Full height rotated 90 degrees CCW along the sleeve length (`Z_center = 38.5 mm`).
   * Watertight single solid: 125,302 triangles, 9.826 cm3.
4. **Horizontal Upper Band (`NOLA` single line)**: [`bic_nola_horizontal_heraldic_serif.stl`](./exports/bic_nola_horizontal_heraldic_serif.stl)
   * Single horizontal line wrapped across the `20.8 mm` curved arc at upper center (`1.55 mm` peak relief).
   * Watertight single solid: 109,422 triangles, 9.746 cm3.

## Font Samples (`stacked_2x2`)

Additional font style samples exported on the Stacked 2x2 layout:

* **Carved Roman (Felix Titling)**: [`bic_nola_stacked_2x2_roman_carved.stl`](./exports/bic_nola_stacked_2x2_roman_carved.stl) (119,778 triangles, 9.775 cm3)
* **Slab Serif (Rockwell Bold)**: [`bic_nola_stacked_2x2_slab_serif.stl`](./exports/bic_nola_stacked_2x2_slab_serif.stl) (134,664 triangles, 9.866 cm3)
* **Bold Sans (Arial Bold)**: [`bic_nola_stacked_2x2_bold_sans.stl`](./exports/bic_nola_stacked_2x2_bold_sans.stl) (137,884 triangles, 9.892 cm3)

## Regenerating Custom Combinations

Generate any specific layout and font pairing, or export all 16 combinations:

```powershell
python src/bic-lighter-case/bic_nola_remix.py --layout vertical_rot90 --font slab_serif
python src/bic-lighter-case/bic_nola_remix.py --all-combos --preview-sheet
```

Available `--layout` values: `stacked_2x2`, `vertical_stack`, `vertical_rot90`, `horizontal`.
Available `--font` values: `heraldic_serif`, `roman_carved`, `slab_serif`, `bold_sans`.

## Verification and Printability

* **Manifold audit**: Every exported STL passes `manifold3d` boolean verification with `Error.NoError`, `1` connected shell, `Z = [0.000, 70.701] mm`, and `0` inner cavity boundary violations.
* **DfAM audit (`manufacturing_auditor.py`)**: 96.2% self supporting surface area on the flagship solid; FDM, SLS Nylon, and Metal DMLS status all report `READY`.

## Print Settings

* **Orientation**: Upright on the flat bottom rim (`Z = 0.000`). The `<= 45` degree bottom finger punch bevel, side walls, and chiseled letter reliefs all print cleanly upright.
* **Material**: PLA+, PETG, or ASA (PLA+ gives the crispest relief edges; PETG or ASA resists pocket/car heat).
* **Supports**: None required (100% support free).
* **Nozzle and Layer Height**: `0.4 mm` standard brass or hardened nozzle at `0.12 mm` to `0.16 mm` layer height to resolve the chiseled letter ridges and bottom entry bevel smoothly.
* **Walls, Top/Bottom, and Infill**: `3` perimeter walls (`1.2 mm` outer + inner shells), `5` top and `5` bottom layers, `15%` to `20%` gyroid infill inside the `1.72 to 2.00 mm` walls.
* **Bed Adhesion / Brim**: Optional `4 mm` outer brim on smooth PEI sheets for tall stability.
* **Exported Files / Volumes**: Flagship Heraldic Serif layouts in [`exports/`](./exports) range from `9.746 cm3` (`bic_nola_horizontal_heraldic_serif.stl`) to `9.850 cm3` (`bic_nola_vertical_stack_heraldic_serif.stl`), roughly `12 g` per sleeve.
