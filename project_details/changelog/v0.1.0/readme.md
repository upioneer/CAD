# Release v0.1.0

Minor (`+0.1.0`) feature release advancing the repository from its initial untagged commit `b257536`. This release adds six new parametric CAD model families, live FreeCAD scripts, standardized print settings, embedded documentation visuals across all built model directories, and permanent CAD engineering guidelines.

## What Changed

* **ThinkVision T24i Qi2 Wireless Charger Mounts (`src/thinkvision-qi2-mount/`)**: Added `qi2_monitor_mount.py` and 10 SIMP topology optimized STL variants (`Alien Meter 60%`) covering `0 deg` flat vertical sides, `21.8 deg` tilted side wings, and `21.8 deg` top mounts with front concealed and rear drop in USB C cable routing, SIMP FEA heatmaps, studio renders, and closeup inspection sheets.
* **BIC Lighter Case NOLA Embossed Remix (`src/bic-lighter-case/`)**: Added `bic_nola_remix.py` and 7 reinforced STL variants spanning 4 layouts and 4 carved font styles with hero, closeup, and layout matrix preview sheets.
* **Four 10in Rack Models (`src/10in-rack-*`) and Live FreeCAD Scripts (`src/live/`)**:
  * **NICGIGA S25-0802TP Switch Tray**: `src/10in-rack-s25-0802tp-tray/` and `src/live/live_10in_rack_s25_0802tp_tray.py`
  * **ThinkPad USB C Dock Gen 2 Tray**: `src/10in-rack-thinkpad-dock-tray/` and `src/live/live_10in_rack_thinkpad_dock_tray.py`
  * **ThinkPad USB C Dock Gen 2 Faceplate**: `src/10in-rack-thinkpad-dock-face/` and `src/live/live_10in_rack_thinkpad_dock_face.py`
  * **Minisforum UM780XTX Tray**: `src/10in-rack-um780xtx-tray/` and `src/live/live_10in_rack_um780xtx_tray.py`
* **Standardized Print Settings & Subdirectory Screenshots**: Added structured `Print Settings` sections across all 9 3D printable model READMEs and embedded primary thumbnails plus preview sheets across all 11 built model subdirectories under `src/`.
* **Root Catalog Synchronization & Permanent Protocols**: Updated root `readme.md` with clickable links to every model README and added permanent Print Settings, Subdirectory Screenshot, Root Catalog Synchronization, and Topology Optimization Pre Build Intake standards to `.agents/AGENTS.md`.
* **Reference Assets (`project_details/assets/`)**: Bundled `frame_12pos_16x145.stl` and `frame_16x145.stl`.

## Visual Highlights

This is a parametric CAD repository without a TUI or web runtime, so static studio renders and schematic previews serve as visual release proof.

<img src="../../../src/thinkvision-qi2-mount/thumbnail.png" width="480" alt="ThinkVision T24i Qi2 Wireless Charger Mounts">
<img src="../../../src/thinkvision-qi2-mount/previews/style_matrix.png" width="760" alt="ThinkVision T24i Qi2 3 Style Studio Matrix">
<img src="../../../src/bic-lighter-case/previews/hero_comparison.png" width="760" alt="BIC Lighter Case NOLA 5 View Hero Comparison">
<img src="../../../src/10in-rack-s25-0802tp-tray/thumbnail.png" width="520" alt="10in Rack NICGIGA S25-0802TP Switch Tray">
<img src="../../../src/10in-rack-thinkpad-dock-tray/thumbnail.png" width="520" alt="10in Rack ThinkPad Dock Tray">
<img src="../../../src/10in-rack-thinkpad-dock-face/thumbnail.png" width="520" alt="10in Rack ThinkPad Dock Faceplate">
<img src="../../../src/10in-rack-um780xtx-tray/thumbnail.png" width="520" alt="10in Rack Minisforum UM780XTX Tray">

## Verification

* **Python Syntax & Compile Check**: Executed `python -m compileall -q src tests` (exit code `0`).
* **Tree Bounds Test Suite**: Executed `python tests/test_tree_bounds.py` (passed with `0` failures and `0` skips).
* **Changelog Asset Resolution**: Verified every embedded image path in this document resolves to an existing asset on disk.
