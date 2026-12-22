# 10in Rack 2U Minisforum UM780XTX Tray

<img src="./thumbnail.png" width="380" alt="10in Rack 2U Minisforum UM780XTX Tray studio render"> <img src="./thumbnail_schematic.png" width="380" alt="10in Rack 2U Minisforum UM780XTX Tray schematic">

* Parametric FDM-printable 2U carrier tray for 10in mini racks. Holds a Minisforum UM780XTX mini PC (130 x 61 x 127mm, spec-derived) with no fasteners, no adhesion, no assembly.
* Full tray (floor pan + front fascia + low louvered side walls + rear end stops + 4 keystone housings) replaces the earlier fascia-only concept; the tray owns retention on all six sides.
* 4x rack slots on EIA spacing for RackStuds in square-hole front rails.

## How It Holds

* **Front**: face window (124 x 55) is smaller than the PC face (130 x 61), leaving a 3mm retaining lip all around, and exposes the full front panel: power switch, USB4-C, 2x USB-A, audio, reset hole.
* **Sides**: pocket 131 wide (0.5mm/side FDM clearance), guided by 25mm low walls. 7 louver slots per wall (7 x 15) preserve the XTX's side-vent airflow.
* **Rear**: 6mm end-stop blocks (8 wide x 8 deep) at the pocket corners, 1mm behind the PC rear face, fused to the side walls as rigid L-brackets; the middle 115mm stays fully open for exhaust + DP/HDMI/USB4/Oculink/dual-LAN/power cabling. The wall extensions channel exhaust straight out the back. Verify the outer 8mm bottom 6mm of your rear face are port-free before printing (power jack location varies by revision).
* **Bottom/top**: PC rests on a 4mm floor pan with 4x floor vent slots (8 wide, z 14..122) under the footprint for bottom intake; top stays open for the RGB top panel and exhaust.
* **Stiffness**: keystone support fins tie the bezel to the floor outside the pocket (gussets removed as redundant).
* **Keystones**: 2 ports per side, cloned from the reference 12-port keystone frame (18.3 pitch): 14.7 x 16.3 front openings, funneled cavities, open backs. Modules retain on their own spring tabs against the front frame; nothing stands behind them, so any module depth (including the 32.5mm VCE CAT6 couplers) and any rear cable fits. One documented deviation: the front bore runs 1.5mm deep (vs 0.5 molded) so FDM holds the tab lip; ramp slopes are unchanged. Remove by squeezing the tabs from the front with a pick.

## Print Settings

* **Orientation**: Floor down (`Z = 0`). All walls print vertically; floor vents, wall louvers, and keystone funnel ramps are short hidden bridges.
* **Material**: PETG or ASA recommended (handles mini PC exhaust warmth without softening). PLA works for a static rack but creeps under sustained load.
* **Supports**: **Tree or normal supports touching buildplate ONLY under the `124 mm` window lintel** (one thin support wall, trivial cleanup).
* **Nozzle and Layer Height**: `0.4 mm` nozzle at `0.20 mm` layer height.
* **Walls, Top/Bottom, and Infill**: `4` perimeter walls (`1.6 mm`), `5` top and `5` bottom layers, `25%` gyroid infill.
* **Bed Adhesion / Brim**: `5 mm` outer brim strongly recommended (`88 mm` tall bezel wall plus `220 x 150 mm` footprint can warp and wobble).
* **Exported Files / Volumes**: `exports/Rack_2U_UM780XTX_Tray.stl` (single part, `194.2 cm3`, roughly `235 g` plus lintel supports).
* **Dims warning**: PC dimensions are spec-derived (130 x 61 x 127). Verify with calipers before a production run, especially the window fit.

## Rack Mounting

* **Holes**: 4x 12 x 8 lateral slots (D8 + 4 extra, so +/-2mm wiggle) on 236.5 x 76.20 centers (top most and bottom most EIA 310 holes of the 2U span, `1.95 mm` vertical rim web). Vertical stays hole tight for U alignment.
* **Corners**: R3 bezel radius, matching common 10in plate language.
* **Fit**: 253.0 x 88.1 flange; 220 wide floor and pan pass between rails (222 clear).
* **Install**: drop the PC in from the top/rear on the bench, slide its face against the bezel lip, route rear cables, then hang the tray on 4 RackStuds.

## Build & Files

* Run the live watcher [live_10in_rack_um780xtx_tray.py](file:///C:/dev/Projects/CAD/src/live/live_10in_rack_um780xtx_tray.py) inside FreeCAD, or headless via `freecadcmd um780xtx_tray_freecad.py`. Live saves skip STEP/STL/FCStd writes; a Macro or `freecadcmd` run performs the full export.
* `um780xtx_tray_freecad.py`: parametric model. 28 fit checks assert pocket clearance, window lip, tray vs rails, end stops, exhaust opening, louvers, keystone placement, funnel profile, vent placement, and hole placement on every build; the build fails loudly if a param edit breaks retention.
* `preview.py` → `preview.svg`: front elevation (PC + 4 keystone windows), a 3:1 side section through the seated PC, end stops, and wall louvers, plus a 3:1 keystone detail (funnel profile, seated module passing into open air).
* `exports/`: `Rack_2U_UM780XTX_Tray.step` + `.stl`.

## Tweaking

* Different mini PC: `PC_W_MM` / `PC_H_MM` / `PC_D_MM` (window, pocket, walls, ribs, and vents re-derive automatically; re-check the fit output).
* Off-center placement: `PC_CX_MM` (constrained to +/-4.5 by the keystone cheeks; the fit check enforces it).
* Tighter/looser drop-in: `POCKET_CLR_MM` (0.5 default; keep >= 0.25 for FDM).
* Stop gap: `STOP_GAP_MM` (1.0 default between PC rear and stops). Stop size via `STOP_END_W_MM` / `STOP_H_MM`.
* Louvers: `WALL_VENT_N` / `WALL_VENT_W_MM` / `WALL_VENT_H_MM` (keep bridges under ~8mm for support-free printing).
* Keystone funnel: `KEY_FUNNEL` stations (edit only with calipers on the reference frame); `KEY_FRM_Z1_MM` (frames stay shallow; the `stay shallow` check enforces it).
* Different rails: `RACK_HOLE_D_MM`, `HOLE_DX_MM`, `HOLE_DY_MM`. Slot length via `RACK_SLOT_EXTRA_MM` (0 restores round holes); corners via `CORNER_R_MM`.

## Variants (Planned)

* Portrait 3.5in AIDA screen and JetKVM Mini companions need an offset PC, which collides with the keystone cheeks: variants are alternative front layouts (keystones XOR screen), not add-ons. Not built yet.
