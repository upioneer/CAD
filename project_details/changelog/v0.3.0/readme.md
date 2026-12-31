# Release v0.3.0

Minor (`+0.1.0`) feature release bundling four new parametric CAD model families (Castellar "503" brick address sign with six variations, parametric magnetic pocket case with embedded magnets and NFC option, five edition Polk Audio CS10 topology optimized speaker stand family, and 10in rack ThinkPad T14 Gen 4 top handle laptop mount), the Rev 4 upgrade of the 10in Rack 2U Dual LCD plus Dual JetKVM plate, and the upstream sync of `.skills/cad-tools` to `v21`.

## New Models & Feature Additions

* **Address Sign 503 (Castellar) (`src/address-sign-503/`)**:
  * Monolithic `5.0 in` (`127.0 mm`) brick address sign spelling `"503"` in authentic Castellar (`CASTELAR.TTF`) sized for single piece printing on the Elegoo Neptune 3 Max (`420 x 420 mm`) in outdoor PETG.
  * Extracted directly from exact analytic TrueType quadratic Bezier outlines (`0.008 mm` chord sagitta tolerance, `128` segment circular offsets and screw bores, `median_turn = 3.39 deg`).
  * Ships six stylized variations (`V1` Imperial Relief, `V2` Chiseled Monolith, `V3` Open Castellar Ribbon, `V3` Open Ribbon Dual Color, `V3` Open Ribbon Accent Outline dual color face, `V4` Art Deco Crest) plus a canonical snap in flush screw plug cap (`Qty: 3`).
  * Features `4.5 mm` solid flat perimeter glue borders, `39.8 deg` self supporting diagonal rear V groove masonry adhesive channels, and `3x` reinforced Tapcon screw bosses on the `8.00 in` (`203.2 mm`) US modular brick course module (`Ø5.2` / `Ø10.4 mm`, `5.50 mm` floor).
* **Parametric Magnetic Pocket Case (`src/magnetic-pocket-case/`)**:
  * CLI parametric clamshell pocket organizer defaulting to `6x` `5/8 in` (`15.875 mm`) x `4 in` (`101.6 mm`) cylindrical channels with interlocking stepped shear lock rim (`+0.35 mm/side`) and embedded `10.0 x 0.95 mm` neodymium magnets inserted at Layer `52`.
  * Ships six self contained `<N>ch-<style>/` export subfolders (`classic`, `fleur-cutout`, `fleur-2color`, `lightning-topo`, `4ch-fleur-2color`, and `4ch-fleur-2color-nfc` with embedded `1 in` NFC tag pocket).
* **Polk Audio CS10 Topology Optimized Speaker Stand (`src/polk-cs10-speaker-stand/`)**:
  * Five edition speaker stand family (`v1` through `v5` preserved in subfolders) for the Polk Audio CS10 (`508.0 x 247.65 x 165.1 mm`, `16 lbs`).
  * Featured flagship `v5` delivers a two piece waist split Catmull Clark SubD sculpture in matte obsidian and satin champagne brass with diffuser free deep recessed LED baffles, dual dead center rear exit wire holes, and a zero glue drop in dovetail rear lip lock.
  * Added live FreeCAD shim [`src/live/live_polk_cs10_speaker_stand.py`](../../../src/live/live_polk_cs10_speaker_stand.py).
* **10in Rack ThinkPad T14 Gen 4 Top Handle Laptop Mount (`src/10in-rack-laptop-mount/`)**:
  * `80%` Alien Meter biomimetic exo frame end cradles reusing the `4 x M4 x 14 mm` top handle mounts of a Tecmojo 10 in 12U mini rack to suspend a ThinkPad T14 Gen 4 `15.0 mm` above upward blowing fans.
  * Ships both Option A (compliant drop in grip) and Option B (M3 quick flip top lid locking arms) plus printable M4 clamping washers.

## Upgraded & Standardized Models

* **10in Rack 2U Dual LCD plus Dual JetKVM Plate Rev 4 (`src/10in-rack-2u-dual-lcd-kvm/`)**:
  * Upgraded to continuous `20.00 mm` deep bottom stiffening beam (`17.75 mm` flanking walls, `45 deg` ramp, `22.0 mm` chamfered bottom USB C slots down to `Z = 2.20 mm`).
  * Replaced `RetainerClip` with full width rigid sliding cross bars (`RetainerBar`, `147.75 x 8.50 x 7.80 mm`, `+X` T head stop, dual integrated leaf spring pressure pads, `-X` split tip detent barb).
  * Regenerated all STEP, STL, `.FCStd`, SVG, and dual tandem preview assets plus `previews/rev4_inspection.png`.

## Repository & Documentation Updates

* **CAD Tools Skill Upstream Sync (`v21`)**: Synced `.skills/cad-tools` to upstream `v21` (canonical cut sheet deduplication script `cut_sheet.py`, dynamic 4 part joint audit script `joint_audit.py`, `cad_intake.py`, `workbench_server.py`, joint retention reference, and updated workbench templates).
* **Sync Playbook**: Added `project_details/playbooks/sync_cad_tools_skill.py` and updated `.env.example` with upstream sync configuration keys.
* **Rules & Catalog**: Updated `.agents/AGENTS.md`, `src/live/readme.md`, and root [`readme.md`](../../../readme.md) catalog with all new and upgraded models.

## Visual Highlights

This is a parametric CAD repository without a TUI or web runtime, so static studio renders and schematics serve as visual release proof.

<img src="../../../src/address-sign-503/thumbnail.png" width="420" alt="Address Sign 503 Castellar Imperial Relief studio render">
<img src="../../../src/address-sign-503/previews/variations_matrix.png" width="760" alt="Address Sign 503 2x2 variations comparison matrix">
<img src="../../../src/address-sign-503/previews/v3_open_ribbon_outline.png" width="420" alt="Address Sign 503 V3 Open Ribbon Accent Outline studio render">
<img src="../../../src/magnetic-pocket-case/thumbnail.png" width="420" alt="Parametric Magnetic Pocket Case studio render">
<img src="../../../src/polk-cs10-speaker-stand/v5_deep_recessed_led/thumbnail.png" width="420" alt="Polk Audio CS10 v5 speaker stand studio render">
<img src="../../../src/10in-rack-laptop-mount/thumbnail.png" width="420" alt="10in Rack ThinkPad T14 Gen 4 top handle laptop mount studio render">
<img src="../../../src/10in-rack-2u-dual-lcd-kvm/thumbnail.png" width="420" alt="10in Rack 2U Dual LCD plus Dual JetKVM Plate Rev 4 studio render">

## Verification

* **Python Syntax & Compile Check**: Executed `python -m compileall -q src tests` (exit code `0`; one non fatal `SyntaxWarning` in `src/10in-rack-laptop-mount/render_previews.py` docstring).
* **Tree Bounds Test Suite**: Executed `python tests/test_tree_bounds.py` (`tree bounds OK: v1(4 trees), v2(4 trees), v3(5 trees), v4(4 trees) inside 292.65x292.65 panel`, exit code `0`).
* **Address Sign 503 Audit**: All `7` watertight single shell STLs (`Error.NoError`, `components = 1`), `0.00 cm2` overhangs `> 42 deg`, `0.0000 mm3` bore, counterbore, and plug cap wiggle interference, `5.50 mm` floor under screw head, and `0` duplicate canonical exports via `cut_sheet.py audit-stl`.
* **Existing Model Audits**: Magnetic pocket case (`6` style subfolders), Polk CS10 `v5` (`23/23` checks), ThinkPad laptop mount (`18/18` checks), and Dual LCD KVM Rev 4 (`31/31` checks) all verified in their respective subdirectory readmes.
