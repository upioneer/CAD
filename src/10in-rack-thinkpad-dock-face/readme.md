# 10in Rack 1U ThinkPad USB-C Dock Gen 2 Faceplate

<img src="./thumbnail.png" width="380" alt="10in Rack 1U ThinkPad USB-C Dock Gen 2 Faceplate studio render"> <img src="./thumbnail_schematic.png" width="380" alt="10in Rack 1U ThinkPad USB-C Dock Gen 2 Faceplate schematic">

* Parametric FDM-printable flat 1U faceplate for 10in mini racks. Frames the ThinkPad USB-C Dock Gen 2 / 40AS front edge (171 x 30.8mm face, spec-derived) while the dock itself rests on your existing shelf/tray behind the plate.
* Light/fast alternative to the [full tray](../10in-rack-thinkpad-dock-tray/readme.md): one flat print, zero supports. Pick the tray when you want full capture, the faceplate when you already have a shelf and want the quick job.
* 2x rack slots on EIA spacing for RackStuds in square-hole front rails.

## How It Holds

* **Front**: face window (165 x 24.8) is smaller than the dock edge (171 x 30.8), leaving a 3mm retaining lip all around that stops the dock sliding forward. Full edge access: power, USB-C, USB-A, audio.
* **Rest**: gravity and your shelf hold everything else. The plate carries no floor, walls, or lips.
* **Critical**: `DOCK_BASE_Y_MM` must equal YOUR shelf top height. Default -17.82 assumes a 4mm shelf floor at the bottom of the U. Measure your shelf and adjust before printing, or the window will frame air.

## Print Settings

* **Orientation**: Flat, face down (`Z = 0`).
* **Material**: PETG or ASA recommended; PLA is acceptable for a non load bearing trim plate.
* **Supports**: None required (100% support free).
* **Nozzle and Layer Height**: `0.4 mm` nozzle at `0.20 mm` layer height.
* **Walls, Top/Bottom, and Infill**: `4` perimeter walls (`1.6 mm`), `5` top and `5` bottom layers, `20%` gyroid infill.
* **Bed Adhesion / Brim**: None required (low `4 mm` profile with flat bed contact).
* **Exported Files / Volumes**: `exports/Rack_1U_ThinkPadDock_Face.stl` (single part, `26.5 cm3`, `~33.7 g` PETG).
* **Dims warning**: dock dimensions are spec-derived (171 x 80 x 30.8). Verify with calipers before a production run, especially the window fit.

## Rack Mounting

* **Holes**: 4x 12 x 8 lateral slots (D8 + 4 extra, so +/-2mm wiggle) on 236.5 centers, top+bottom rows at U-center +/-15.875 (EIA 3-hole pattern, middle skipped).
* **Corners**: R3 bezel radius, matching common 10in plate language.
* **Fit**: 253.0 x 43.65 flange.
* **Install**: seat the dock on your shelf with its face at the rail plane, then hang the plate on 4 RackStuds so the lip overlaps the dock face.

## Build & Files

* Run the live watcher [live_10in_rack_thinkpad_dock_face.py](file:///C:/dev/Projects/CAD/src/live/live_10in_rack_thinkpad_dock_face.py) inside FreeCAD, or headless via `freecadcmd dock_face_freecad.py`. Live saves skip STEP/STL/FCStd writes; a Macro or `freecadcmd` run performs the full export.
* `dock_face_freecad.py`: parametric model. 5 fit checks assert window lip, window vs panel, and hole placement on every build.
* `preview.py` → `preview.svg`: front elevation plus a 4.5:1 mounting section (plate + your shelf + dock ghost) and the shelf measurement note.
* `exports/`: `Rack_1U_ThinkPadDock_Face.step` + `.stl`.

## Tweaking

* Shelf height: `DOCK_BASE_Y_MM` (measure your shelf top relative to the U center).
* Different dock: `DOCK_W_MM` / `DOCK_H_MM` (window re-derives; re-check the fit output).
* Off-center placement: `DOCK_CX_MM`.
* Different rails: `RACK_HOLE_D_MM`, `HOLE_DX_MM`. Slot length via `RACK_SLOT_EXTRA_MM` (0 restores round holes); corners via `CORNER_R_MM`.
