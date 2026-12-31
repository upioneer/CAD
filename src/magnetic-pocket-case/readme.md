# Parametric Magnetic Pocket Case

<img src="./thumbnail.png" width="380" alt="Parametric 6 channel magnetic pocket case studio render"> <img src="./thumbnail_schematic.png" width="380" alt="Parametric 6 channel magnetic pocket case dark orthographic schematic">

* Fully parametric FDM printable clamshell pocket organizer sized by default for **6x `5/8 in` (`15.875 mm`) x `4 in` (`101.6 mm`)** straight cylindrical channels (ideal for glass sample vials, travel atomizers, markers, or everyday carry gear) with scalloped tactical grip edges, an interlocking stepped perimeter tongue and groove rim (`+0.35 mm/side` shear lock), and **fully embedded `10.0 x 0.95 mm` neodymium magnets** sealed inside the print via a single mid print pause.
* Every lid variant shares the exact same perimeter rim, internal cradles, and magnet layout so any lid snaps cleanly onto any base of the same channel count and magnet configuration.
* Each generated model variant exports into its own self contained, channel tagged subfolder (`exports/<N>ch-<style>/`) with matching `base`, `lid`, `fit_coupon`, and `metrics.json` files so it is always obvious which STL belongs to which build.
* Built to `cad-tools v20` verification standards: dynamic 4 part joint audit, exact inward miter `45 deg` bevels (zero convex hull neck bulging), and a fast single corner fit and magnet test coupon.

## Previews

<img src="./previews/design_options_matrix.png" width="640" alt="2x2 studio comparison matrix of 6 channel magnetic pocket case variants">

<img src="./previews/4ch_fleur_2color.png" width="420" alt="4 channel dual color Fleur de Lis magnetic pocket case studio render">

<img src="./previews/4ch_fleur_2color_nfc_cutaway.png" width="420" alt="4 channel Fleur de Lis lid cutaway showing embedded 1 inch NFC tag pocket">

## Customizing Parameters (CLI & Script)

Anyone cloning this repository can resize the case, switch between **4 corner magnets** and **6 magnets**, adjust magnet dimensions, switch to **alternating tapered channels**, or export a custom subset of lid styles directly from the command line. Every run automatically creates `exports/<N>ch-<style>/`, recalculates the exact **pause layer number and Z height**, and runs the full `v20` dynamic joint audit before writing STLs.

Requires Python 3.11+ with `manifold3d` and `numpy`.

| CLI Flag | Env Var | Default | Description |
|---|---|---|---|
| `--channels` | `POCKET_CASE_CHANNELS` | `6` | Number of internal cylindrical channels |
| `--dia` | `POCKET_CASE_DIA_MM` | `15.875` | Channel diameter in mm (`5/8 in`) |
| `--length` | `POCKET_CASE_LEN_MM` | `101.6` | Clear internal channel length in mm (`4.0 in`) |
| `--taper` | `POCKET_CASE_TAPER` | `1.0` | Channel taper ratio `0.50..1.00` (`1.0` straight, `<1.0` alternating) |
| `--magnets` | `POCKET_CASE_MAG_COUNT` | `6` | Embedded magnets per half: `4` (corners only) or `6` (corners plus mid ends) |
| `--mag-dia` | `POCKET_CASE_MAG_DIA_MM` | `10.0` | Neodymium magnet diameter in mm |
| `--mag-height` | `POCKET_CASE_MAG_H_MM` | `0.95` | Neodymium magnet thickness in mm |
| `--mag-skin` | `POCKET_CASE_MAG_SKIN_MM` | `0.40` | Solid PETG sealing skin over each magnet in mm |
| `--nfc-dia` | `POCKET_CASE_NFC_DIA_MM` | `25.4` | Embedded NFC tag sticker diameter in mm (`1.0 in`) |
| `--nfc-height` | `POCKET_CASE_NFC_H_MM` | `0.60` | Embedded NFC tag pocket height in mm (`fleur_2color_nfc`) |
| `--layer-height` | `POCKET_CASE_LAYER_H_MM` | `0.20` | Target slicer layer height (snaps half height and pause layer) |
| `--styles` | none | `all` | Comma separated subset (`classic,fleur_cutout,fleur_2color,fleur_2color_nfc,lightning_topo`) |
| `--out-dir` | none | `exports/` | Root output folder (`<N>ch-<style>/` created inside per model) |

### Customization Recipes

```powershell
# Default 6 channel, 6 magnet family (4 model subfolders under exports/)
python src/magnetic-pocket-case/magnetic_pocket_case.py

# Compact 4 channel, 4 corner magnet dual color crest edition (exports/4ch-fleur-2color/)
python src/magnetic-pocket-case/magnetic_pocket_case.py --channels 4 --magnets 4 --styles fleur_2color

# Same 4 channel edition plus embedded 1 in NFC tag pocket (exports/4ch-fleur-2color-nfc/)
python src/magnetic-pocket-case/magnetic_pocket_case.py --channels 4 --magnets 4 --styles fleur_2color_nfc

# 5 channel alternating tapered organizer
python src/magnetic-pocket-case/magnetic_pocket_case.py --channels 5 --dia 14.0 --length 108 --taper 0.68

# Custom 8 x 3 mm magnets at 0.16 mm layer height (classic and lightning lids)
python src/magnetic-pocket-case/magnetic_pocket_case.py --mag-dia 8.0 --mag-height 3.0 --layer-height 0.16 --styles classic,lightning_topo
```

## Print Settings

* **Orientation**: Import every STL directly as exported (`Z_min = 0.000`), outer face flat on the build plate (`77.4` to `140.9 cm2` contact on 6 channel builds; `83.1` to `97.8 cm2` on 4 channel builds). Base and Lid can print side by side in one job so both halves share the exact same magnet insertion pause.
* **Material**: **PETG** (recommended for impact toughness, smooth interlocking rim flex, and pocket durability) or PLA+ / ASA.
  * **Nozzle Tip**: With a **brass nozzle**, neodymium magnets sit safely inside the `0.25 mm` headroom cavity. If using a **hardened steel nozzle**, place one tiny drop of CA glue beneath each magnet before resuming so the magnetic nozzle cannot pull a disc out mid pass.
* **Nozzle, Layer Height, and Magnet Roof Density**:
  * Use a `0.4 mm` nozzle at **`0.20 mm` layer height** (gives **2 solid crossed layers** over every magnet with the default `0.40 mm` sealing skin, vs only 1 layer at `0.28 mm`).
  * In Cura, enable **Experimental / Bridge Settings** and set **Bridge Skin Flow `100%`**, **Bridge Skin Density `100%`**, **Bridge Skin Speed `20 to 25 mm/s`**, and **Skin Overlap `15% to 20%`** so the sealing roof above each magnet is completely opaque and dense while keeping maximum magnetic snap strength.
  * For an even thicker `3` layer roof (`0.60 mm` skin), regenerate with `--mag-skin 0.60`.
* **Embedded Magnet Pause Guide (Default `10.0 x 0.95 mm` @ `0.20 mm` Layers)**:
  * Cavity spans `Z = 9.00..10.20 mm` (`10.45 mm` diameter, `1.20 mm` tall for `0.25 mm` nozzle clearance).
  * Set a slicer **Pause at Layer** at the **start of Layer 52 (`Z = 10.20 mm`)** (in Cura's `Pause at Layer`, enter `51` to pause after 1 indexed Layer 51 completes; always verify in the slicer preview and keep **Redo Layer OFF**).
  * **Sharpie Dot Polarity Rule**: Both halves print mating face up on the build plate, so exposed magnet faces must have **opposite poles pointing up** before resuming. Keep magnets in one stacked tower, mark the top face of every magnet with a Sharpie dot as you slide it off the top, then place **Base = DOT UP** and **Lid = DOT DOWN** into every pocket.
  * When stacking multiple pauses in Cura (dual color swap plus magnets), always order scripts **lowest layer on top, highest layer beneath** and use **`Layer Number`** (not `Height`).
* **2 Color Layer Swap Guide (`fleur_2color`, `0.60 mm` deboss @ `0.20 mm` Layers)**:
  * Layers `1 to 3` (`Z = 0.00..0.60 mm`): **Color A** (primary outer shell, plus the raised halo gap between core and outer border ring).
  * Layers `4 to 7` (`Z = 0.60..1.40 mm`): **Color B** (accent color filling behind the solid core and outer ring; in Cura enter Layer `3` to swap after Layer 3 completes).
  * Layer `8+` (`Z = 1.40..10.60 mm`): swap back to **Color A** (or leave Color B for an accent rim), then pause at **Layer 52** for magnets.
* **Embedded 1 in NFC Tag Pause Guide (`fleur_2color_nfc`, `26.4 x 0.60 mm` pocket @ `0.20 mm` Layers)**:
  * Cavity sits centered inside the lid at `Z = 1.40..2.00 mm` (`0.80 mm` solid Color B floor above the `0.60 mm` crest deboss, `0.66 mm` solid roof below the channels).
  * Set a slicer **Pause at Layer** right before Layer `11` seals the pocket (in Cura enter **`10`** with **Redo Layer OFF**; keep scripts ordered top to bottom as Layer `3` crest swap, Layer `10` NFC tag drop, Layer `51` magnet drop).
  * Press the `1 in` adhesive NFC tag sticker flat against the `Z = 1.40 mm` floor; you can optionally swap Color B back to Color A during this same pause.
* **Supports**: **None required (`0.00 cm2` unintended overhangs on every part)**. Intentional flat horizontal bridges exist only over the `10.45 mm` circular magnet pockets (`Z = 10.20 mm`), the `26.40 mm` NFC tag pocket (`Z = 2.00 mm` on `fleur_2color_nfc`), and the `0.60 mm` debossed crest ceiling (`Z = 0.60 mm`).
* **Walls, Top/Bottom, and Infill**: `3 to 4` perimeter walls (`1.2 to 1.6 mm`), `4 to 5` top and bottom layers, `15% to 20%` gyroid infill.
* **Bed Adhesion / Brim**: None required on full halves; optional `3 mm` brim on the small `fit_coupon`.

### Exported Model Subfolders (`exports/`)

Each subfolder is completely self contained with its matching base, lid, fit coupon, and `metrics.json` audit record:

| Model Subfolder | Channels & Magnets | Closed Size (mm) | Lid Volume | Est. PETG (Lid) | Bed Contact | Unintended Overhang |
|---|---|---|---|---|---|---|
| [`exports/6ch-classic/`](./exports/6ch-classic/) | `6 ch`, `12` magnets (`6`/half) | `115.45 x 112.80 x 21.20` | `89.13 cm3` | `~47.5 g` | `140.9 cm2` | **`0.00 cm2`** |
| [`exports/6ch-fleur-cutout/`](./exports/6ch-fleur-cutout/) | `6 ch`, `12` magnets (`6`/half) | `115.45 x 112.80 x 21.20` | `79.50 cm3` | `~42.4 g` | `120.2 cm2` | **`0.00 cm2`** |
| [`exports/6ch-fleur-2color/`](./exports/6ch-fleur-2color/) | `6 ch`, `12` magnets (`6`/half) | `115.45 x 112.80 x 21.20` | `87.76 cm3` | `~46.8 g` | `118.0 cm2` | **`0.00 cm2`** |
| [`exports/6ch-lightning-topo/`](./exports/6ch-lightning-topo/) | `6 ch`, `12` magnets (`6`/half) | `115.45 x 112.80 x 21.20` | `61.09 cm3` | `~32.6 g` | `77.4 cm2` | **`0.00 cm2`** |
| [`exports/4ch-fleur-2color/`](./exports/4ch-fleur-2color/) | `4 ch`, `8` magnets (`4`/half) | `80.10 x 112.80 x 21.20` | `62.70 cm3` | `~33.4 g` | `83.1 cm2` | **`0.00 cm2`** |
| [`exports/4ch-fleur-2color-nfc/`](./exports/4ch-fleur-2color-nfc/) | `4 ch`, `8` magnets, `1 in` NFC tag | `80.10 x 112.80 x 21.20` | `62.37 cm3` | `~33.3 g` | `83.1 cm2` | **`0.00 cm2`** |

*(Companion base and coupon stats: `6 ch` base is `92.13 cm3` / `~49.1 g` / `140.9 cm2` bed contact, coupon `11.18 cm3` / `~6.0 g`; `4 ch` base is `66.09 cm3` / `~35.3 g` / `97.8 cm2` bed contact, coupon `11.24 cm3` / `~6.0 g`. Every STL reports `0.00 cm2` unintended overhangs.)*

## Verification and Audit

All 5 exported model subfolders pass automated `cad-tools v20` 4 part dynamic joint audits:

* `lip_mid_clr_mm_range`: **`[0.35, 0.35] mm/side`** across all `8` perimeter stations
* `lip_top_bevel_min_clr_mm`: **`0.64 mm/side`** (smooth `0.40 mm x 45 deg` self centering lead in bevel, zero convex hull bulge)
* `lid_wiggle_030_mm3` (`+/-0.30 mm` lateral and longitudinal): **`<= 0.0011 mm3`**
* `lid_close_sweep_mm3` (`dz = 0.02..10.0 mm`): **`0.000 mm3`**
* `shear_lock_x15_mm3` / `shear_lock_y15_mm3` (`+1.5 mm` pocket shear test): **`374.36 mm3`** / **`383.71 mm3`** (`6 ch`), **`374.36 mm3`** / **`259.07 mm3`** (`4 ch`)
* `payload_cylinders_mm3`: **`0.000 mm3`**
* `magnets_seated_mm3`: **`0.000 mm3`**
* `magnet_skin_min_fill_pct`: **`100.0%`** solid `0.40 mm` sealing roof over every pocket
* All STLs report `Error.NoError` and `0.00 cm2` unintended overhangs (`> 50 deg`)

## Build and Files

* Parametric generator: [`magnetic_pocket_case.py`](./magnetic_pocket_case.py)
* Schematic generator: [`preview.py`](./preview.py) -> `preview.svg` -> `thumbnail_schematic.png`
* `thumbnail.png`: `640 x 640` Blender 4.5 Cycles trio studio hero render
* `previews/design_options_matrix.png`: `2x2` visual matrix across all four 6 channel lid styles
* `previews/4ch_fleur_2color.png`: `640 x 640` studio render of the compact 4 channel dual color crest edition
* `previews/4ch_fleur_2color_nfc_cutaway.png`: `640 x 640` cutaway render verifying the embedded `1 in` NFC tag pocket
* `exports/<N>ch-<style>/`: self contained model subfolders with `pocket_case_<N>ch_base.stl`, `pocket_case_<N>ch_lid_<style>.stl`, `pocket_case_<N>ch_fit_coupon.stl`, and `metrics.json`
