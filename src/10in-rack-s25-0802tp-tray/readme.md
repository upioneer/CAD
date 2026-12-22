# 10in Rack NICGIGA S25-0802TP Switch Tray

<img src="./thumbnail.png" width="380" alt="10in Rack NICGIGA S25-0802TP Switch Tray studio render"> <img src="./thumbnail_schematic.png" width="380" alt="10in Rack NICGIGA S25-0802TP Switch Tray schematic">

* Parametric FDM-printable carrier tray for 10in mini racks. Holds a NICGIGA S25-0802TP switch (217.5 x 174.6 x 44.45mm, owner tape-measured) with no fasteners, no adhesion, no assembly.
* 1U front flange (41.65 tall, 2mm under nominal: earlier prints fit tight); the 44.45 tall device protrudes ~6.4mm into the empty U above. THE U ABOVE MUST STAY EMPTY.
* No side walls: 217.5 wide in a 222 opening leaves no room. Device too wide for the OEM metal tray, hence this full printed tray.
* 4x rack slots (top+bottom of the U) for RackStuds in square-hole front rails.

## How It Holds

* **Front**: face window (211.5 x 31.6) with 3mm lips on the sides and bottom. No top lip is possible (the face exceeds the flange), so the top ~8mm of face stays visible above the flange; sides plus bottom lips still fully capture forward motion.
* **Sides**: none (see above). Lateral play is +/-1.25mm at the rear, guided by the window lips up front.
* **Rear**: 4mm full-width lip, 2.5mm behind the device (snug per print feedback). Rear AC inlet and cables pass over it.
* **Bottom/top**: switch rests on a solid 5mm floor pan (no vents: the 5mm section carries the ~1.2kg PoE switch as a cantilever with no walls or ribs to help). Top and rear stay fully open for convection.
* **Stiffness**: the 5mm floor plus the 4mm bezel root carry the cantilever moment; no gussets fit beside the device.

## Print Settings

* **Orientation**: Floor down (`Z = 0`), placing the `5 mm` solid pan flat on the bed so the cantilever load runs along continuous floor perimeters.
* **Material**: PETG or ASA required. PLA is not recommended due to creep under the sustained `~1.2 kg` PoE switch cantilever load.
* **Supports**: **Tree or normal supports touching buildplate ONLY under the `211 mm` window lintel** (one thin support wall).
* **Nozzle and Layer Height**: `0.4 mm` or `0.6 mm` nozzle; `0.28 mm` layer height for a fast structural job (`0.20 mm` for finer finish).
* **Walls, Top/Bottom, and Infill**: `3 to 4` perimeter walls (`1.2 to 1.6 mm`), `5` top and `5` bottom layers, `15%` gyroid infill for fast print (`25%` gyroid for maximum stiffness).
* **Bed Adhesion / Brim**: `5 mm` outer brim strongly recommended (`220 x 190 mm` wide footprint).
* **Exported Files / Volumes**: `exports/Rack_S25_0802TP_Tray.stl` (single part, `223.8 cm3`, roughly `270 g` plus lintel supports).
* **Dims warning**: switch dimensions are owner tape-measured (8 9/16 x 6 7/8 x 1 3/4in), assumed with feet as measured. Verify height with calipers when convenient; lips absorb +/-2.5mm.

## Rack Mounting

* **Holes**: 4x 12 x 8 lateral slots (D8 + 4 extra, so +/-2mm wiggle) on 236.5 x 31.75 centers (EIA top+bottom of the U). Vertical stays hole-tight for U alignment.
* **Corners**: R3 bezel radius, matching common 10in plate language.
* **Fit**: 253.0 x 41.65 flange; 220 wide floor passes between rails (222 clear). Hole-edge webs are ~0.95mm after the 2mm height reduction: do not reduce further.
* **Install**: drop the switch in from the top on the bench, slide its face against the bezel lip, route the rear power cable, then hang the tray on 4 RackStuds with the U above empty.

## Build & Files

* Run the live watcher [live_10in_rack_s25_0802tp_tray.py](file:///C:/dev/Projects/CAD/src/live/live_10in_rack_s25_0802tp_tray.py) inside FreeCAD, or headless via `freecadcmd switch_tray_freecad.py`. Live saves skip STEP/STL/FCStd writes; a Macro or `freecadcmd` run performs the full export.
* `switch_tray_freecad.py`: parametric model. 11 fit checks assert window lips, tray vs rails, rear lip placement vs plug bodies, and hole placement on every build; the build fails loudly if a param edit breaks retention.
* `preview.py` → `preview.svg`: front elevation (window + protruding switch ghost), side section with the 1U line and protrusion callout, plus a top-down plan (floor in rails, switch footprint, rear lip).
* `exports/`: `Rack_S25_0802TP_Tray.step` + `.stl`.

## Tweaking

* Different switch: `SW_W_MM` / `SW_H_MM` / `SW_D_MM` (window, floor, and lip re-derive automatically; re-check the fit output).
* Tighter/looser rear: `REAR_PLAY_MM` (2.5 default, print-verified).
* Different rails: `RACK_HOLE_D_MM`, `HOLE_DX_MM`. Slot length via `RACK_SLOT_EXTRA_MM` (0 restores round holes); corners via `CORNER_R_MM`.
