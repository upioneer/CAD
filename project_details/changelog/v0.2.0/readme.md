# Release v0.2.0

Minor (`+0.1.0`) feature release bundling the new 10in Rack 2U Dual LCD plus Dual JetKVM plate with four decorative vent styles, Rev 2 caliper measured Option 1 upgrades and interchangeable curved Omega spring retainer clips across all three 3.5in AIDA64 rack trays, the reinforced Elegoo Neptune 3 Pro spool holder remix in three Alien Meter variants, eight new 45 deg Zoom yaw variants and hybrid USB C routing for the ThinkVision T24i Qi2 mount family, EIA 310 outer mounting hole standardization, and initial intake notes for the future F1 wall relief project.

## New Models & Feature Additions

* **10in Rack 2U Dual LCD plus Dual JetKVM Plate (`src/10in-rack-2u-dual-lcd-kvm/`)**:
  * Rev 3 final `88.1 mm` 2U faceplate holding 2x caliper measured vertical 3.5in AIDA64/SmartCool LCDs (`56.14 x 86.24 x 7.80 mm`) and 2x JetKVM Minis (`43.00 mm` pocket) within `220.00 mm` rear tray width (`8.75 in` rails).
  * Incorporates stepped `1.80 mm` front LCD lips, `7.36 mm` center wall, `5.18 mm` divider walls, widened `40.0 mm` dual side USB C cable notches, a single bay test coupon, and an upgraded flat printed curved Omega spring retainer clip (`62.70 mm` span, `2.60 mm` deep tenons, `0.50 mm` active preload).
  * Ships all 4 decorative vent cutout styles (`truss`, `Voronoi`, `Botanical`, `FluidWave`) as watertight single shells with studio renders, schematic thumbnail, and live FreeCAD shim [`src/live/live_10in_rack_2u_dual_lcd_kvm.py`](../../../src/live/live_10in_rack_2u_dual_lcd_kvm.py).
* **Elegoo Neptune 3 Pro Reinforced Spool Holder Remix (`src/elegoo-neptune-3-spool/`)**:
  * Parametric `manifold3d` remix preserving exact stock external threads (`0.0000 mm` outer radius delta) while reinforcing both failure zones with a `5.00 mm` end flange, an `R5.0` concave root fillet, and dual `ID 19.0 mm` tapered internal reinforcement sleeves.
  * Ships three support free Alien Meter variants (`0%` Solid, `50%` Aerospace Topo, `80%` Biomimetic Exo) with variant comparison and cutaway renders.
* **ThinkVision T24i Qi2 Mount Family Expansion (`src/thinkvision-qi2-mount/`)**:
  * Expanded from 10 to 18 exported STLs with Styles 4 and 5 (`yaw45`, 8 new variants) engineered for centered Zoom landscape selfie framing on 2x2 monitor arrays.
  * Added hybrid `14.40 x 10.55 mm` USB C feed window and vaulted detented cord channel verified at `0.000 mm3` boolean gauge collision across all 18 variants.
* **F1 Slat Wall Relief Intake (`src/wall-art-f1-relief/`)**:
  * Added initial planned project intake notes ([`notes.md`](../../../src/wall-art-f1-relief/notes.md)) and reference media for future laser cut parametric slat relief modeling.

## Upgraded & Standardized Models

* **Sibling 3.5in AIDA64 Rack Trays (`src/10in-rack-2u-lcd/`, `src/10in-rack-lcd-kvm/`)**:
  * Upgraded both 3.5in trays to the verified Rev 2 caliper measured Option 1 bay architecture (`87.60 x 57.50 mm` smooth pockets, stepped `1.80 mm` front lip, widened `40.0 mm` USB C notches, `76.20 mm` outer EIA 310 mounting slots, and shared interchangeable curved Omega retainer clip STL).
  * Preserved the 5.0in LCD plus JetKVM plate unchanged and regenerated STEP, STL, `.FCStd`, SVG, and thumbnail assets.
* **10in Rack UM780XTX Tray (`src/10in-rack-um780xtx-tray/`)**:
  * Updated all four rack mounting slots to `76.20 mm` outer EIA 310 vertical spacing (`1.95 mm` vertical rim web) and regenerated STEP, STL, `.FCStd`, SVG, and thumbnail outputs.

## Repository & Documentation Updates

* **Rack Faceplate Mounting Hole Standard**: Added the outer EIA 310 slot spacing standard (`HOLE_DY_MM = N * 44.45 - 12.70`) to [`.agents/AGENTS.md`](../../../.agents/AGENTS.md).
* **Catalog & Live Shims**: Synchronized root [`readme.md`](../../../readme.md) and [`src/live/readme.md`](../../../src/live/readme.md) with all new and updated models.

## Visual Highlights

This is a parametric CAD repository without a TUI or web runtime, so static studio renders and schematics serve as visual release proof.

<img src="../../../src/10in-rack-2u-dual-lcd-kvm/thumbnail.png" width="480" alt="10in Rack 2U Dual LCD plus Dual JetKVM Plate Schematic">
<img src="../../../src/10in-rack-2u-dual-lcd-kvm/previews/decorative_variants_matrix.png" width="760" alt="Decorative Vent Cutout Variants Matrix">
<img src="../../../src/10in-rack-2u-dual-lcd-kvm/previews/lcd_retainer_and_coupon.png" width="760" alt="Curved Omega Retainer Clip and Single Bay Test Coupon">
<img src="../../../src/10in-rack-2u-lcd/thumbnail.png" width="420" alt="10in Rack 2U Dual LCD Tray Rev 2 Schematic">
<img src="../../../src/10in-rack-lcd-kvm/thumbnail_35.png" width="420" alt="10in Rack LCD plus JetKVM 3.5in Plate Rev 2 Schematic">
<img src="../../../src/elegoo-neptune-3-spool/thumbnail.png" width="480" alt="Elegoo Neptune 3 Pro Reinforced Spool Holder Trio">
<img src="../../../src/thinkvision-qi2-mount/previews/style_matrix.png" width="760" alt="ThinkVision T24i Qi2 5 Style Inspection Matrix">

## Verification

* **Python Syntax & Compile Check**: Executed `python -m compileall -q src tests` (exit code `0`).
* **Tree Bounds Test Suite**: Executed `python tests/test_tree_bounds.py` (`tree bounds OK`, exit code `0`).
* **FreeCAD Parametric Fit Checks**: Passed `28/28` checks on `src/10in-rack-2u-dual-lcd-kvm/`, `10/10` on `src/10in-rack-2u-lcd/`, and `10/10` on `src/10in-rack-lcd-kvm/` (`3.5`in).
* **Manifold3d Watertight & Boolean Audit**: Verified `11/11` LCD rack STLs watertight single shells (`Error.NoError`, `comps = 1`), `0.000 mm3` collisions across measured and oversize bays, and `40.12 mm3` active elastic preload engagement on the curved Omega retainer clip.
