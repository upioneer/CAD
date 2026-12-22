# 10in Rack 1U ThinkPad USB-C Dock Gen 2 Tray

<img src="./thumbnail.png" width="380" alt="10in Rack 1U ThinkPad USB-C Dock Gen 2 Tray studio render"> <img src="./thumbnail_schematic.png" width="380" alt="10in Rack 1U ThinkPad USB-C Dock Gen 2 Tray schematic">

* Parametric FDM-printable 1U carrier tray for 10in mini racks. Holds a ThinkPad USB-C Dock Gen 2 / 40AS (171 x 80 x 30.8mm, spec-derived) with no fasteners, no adhesion, no assembly.
* Full tray (floor pan + front fascia + low side walls + rear cable lip) captures the dock on all sides. See also the [faceplate alternative](../10in-rack-thinkpad-dock-face/readme.md): flat 1U plate for docks already sitting on a shelf.
* 2x rack slots on EIA spacing for RackStuds in square-hole front rails.

## How It Holds

* **Front**: face window (165 x 24.8) is smaller than the dock edge (171 x 30.8), leaving a 3mm retaining lip all around, and exposes the full front edge: power, USB-C, USB-A, audio.
* **Sides**: pocket 172 wide (0.5mm/side FDM clearance), guided by 20mm walls that stay below the dock top (30.8) for grab access and top button reach.
* **Rear**: 4mm lip across the pocket, 2.5mm behind the dock face (tightened per print feedback; enforced by a fit check). Stays below the lowest rear plug bodies (assumed >= 5mm above the dock bottom, enforced by a fit check), so USB-A, RJ45, and barrel plugs clear it while the dock's bottom edge still catches.
* **Video notches**: one 44mm slot in the lip covering owner-measured DP1 (d=59) and HDMI (d=83), facing the dock rear from your left. The two 20mm notches sit 24mm apart, so they merge into a single opening (no fragile nub between them, friendlier blind insertion). DP2 stacks above HDMI (owner-confirmed), so it clears by height with no notch. If your dock revision differs, re-measure and set `NOTCH_D_MM`; the build refuses to export until all positions land.
* **Bottom**: dock rests on a 3mm floor pan with 3x floor vent slots (6 wide, z 12..72). Gussets carry the cantilever moment, so the thinner floor keeps full stiffness for the 325g dock.
* **Stiffness**: 45-degree gussets tie the bezel back to the floor outside the pocket.

## Print Settings

* **Orientation**: Floor down (`Z = 0`). All walls print vertically and the `6 mm` floor vents are short bridges. Do NOT print face down: the `100 mm` tall `2.5 to 3 mm` walls wobble at height, and the rear lip overhangs air at the top of the print, requiring tall supports inside the pocket.
* **Material**: PETG or ASA recommended. PLA works for a static rack but creeps under sustained load and dock warmth.
* **Supports**: **Tree or normal supports touching buildplate ONLY under the `165 mm` window lintel** (one thin support wall, trivial cleanup).
* **Nozzle and Layer Height**: `0.4 mm` nozzle at `0.20 mm` layer height (`0.28 mm` draft layers also keep the window lip crisp).
* **Walls, Top/Bottom, and Infill**: `3 to 4` perimeter walls (`1.2 to 1.6 mm`), `5` top and `5` bottom layers, `15%` gyroid infill for a fast job (`25%` gyroid for maximum stiffness).
* **Bed Adhesion / Brim**: `5 mm` outer brim recommended (`220 x 100 mm` footprint).
* **Exported Files / Volumes**: `exports/Rack_1U_ThinkPadDock_Tray.stl` (single part, `99.4 cm3`, `~126 g` PETG).
* **Dims warning**: dock dimensions are spec-derived (171 x 80 x 30.8). Verify with calipers before a production run, especially the window fit.

## Rack Mounting

* **Holes**: 4x 12 x 8 lateral slots (D8 + 4 extra, so +/-2mm wiggle) on 236.5 centers, top+bottom rows at U-center +/-15.875 (EIA 3-hole pattern, middle skipped). Vertical stays hole-tight for U alignment.
* **Corners**: R3 bezel radius, matching common 10in plate language.
* **Fit**: 253.0 x 43.65 flange; 220 wide floor and pan pass between rails (222 clear).
* **Install**: drop the dock in from the top on the bench, slide its face against the bezel lip, route rear cables over the lip, then hang the tray on 4 RackStuds.

## Build & Files

* Run the live watcher [live_10in_rack_thinkpad_dock_tray.py](file:///C:/dev/Projects/CAD/src/live/live_10in_rack_thinkpad_dock_tray.py) inside FreeCAD, or headless via `freecadcmd dock_tray_freecad.py`. Live saves skip STEP/STL/FCStd writes; a Macro or `freecadcmd` run performs the full export.
* `dock_tray_freecad.py`: parametric model. 20 fit checks assert pocket clearance, window lip, tray vs rails, rear lip placement vs plug bodies, rear play, notch webs, vent placement, and hole placement on every build; the build fails loudly if a param edit breaks retention.
* `preview.py` → `preview.svg`: front elevation plus a 4.5:1 side section through the seated dock and rear lip.
* `exports/`: `Rack_1U_ThinkPadDock_Tray.step` + `.stl`.

## Tweaking

* Different dock: `DOCK_W_MM` / `DOCK_H_MM` / `DOCK_D_MM` (window, pocket, walls, lip, and vents re-derive automatically; re-check the fit output).
* Off-center placement: `DOCK_CX_MM`.
* Tighter/looser drop-in: `POCKET_CLR_MM` (0.5 default; keep >= 0.25 for FDM).
* Different rails: `RACK_HOLE_D_MM`, `HOLE_DX_MM`. Slot length via `RACK_SLOT_EXTRA_MM` (0 restores round holes); corners via `CORNER_R_MM`.
