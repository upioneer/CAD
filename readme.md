# CAD

[![Python](https://img.shields.io/badge/Python-3.11+-blue)](https://www.python.org)
[![FreeCAD](https://img.shields.io/badge/FreeCAD-1.1-red)](https://www.freecad.org)
[![Blender](https://img.shields.io/badge/Blender-4.5-orange)](https://www.blender.org)

> Parametric CAD for laser cutting, 3D printing, and workshop carpentry. Every model is generated from a script, and every script ships its STEP/STL exports plus a preview.

## Models

| Model | Process | Status |
|-------|---------|--------|
| [GTA VI WLED Lightbox](./src/GTA%20VI%20lightbox/design1-wled-lightbox/readme.md) | Laser | Verified |
| [GTA VI Desk Statue](./src/GTA%20VI%20lightbox/design2-freestanding-statue/readme.md) | Laser | Planned |
| [10in Rack 2U Dual LCD Tray](./src/10in-rack-2u-lcd/readme.md) | 3D print | Verified |
| [10in Rack LCD plus JetKVM Plates](./src/10in-rack-lcd-kvm/readme.md) | 3D print | Verified |
| [10in Rack UM780XTX Tray](./src/10in-rack-um780xtx-tray/readme.md) | 3D print | Verified |
| [10in Rack ThinkPad Dock Tray](./src/10in-rack-thinkpad-dock-tray/readme.md) | 3D print | Verified |
| [10in Rack ThinkPad Dock Faceplate](./src/10in-rack-thinkpad-dock-face/readme.md) | 3D print | Verified |
| [10in Rack S25-0802TP Tray](./src/10in-rack-s25-0802tp-tray/readme.md) | 3D print | Verified |
| [Spool Bracket Set](./src/spool-brackets/readme.md) | 3D print | Verified |
| [8ft Maker Station](./src/8ft-maker-station/readme.md) | Lumber | Verified |
| [BIC Lighter Case NOLA Remix](./src/bic-lighter-case/readme.md) | 3D print | Verified |
| [ThinkVision T24i Qi2 Mounts](./src/thinkvision-qi2-mount/readme.md) | 3D print | Verified |

Supporting infra: [`src/live/`](./src/live/readme.md) holds one live FreeCAD script per model, named by path mirror, so switching projects never means hunting through folders.

### [GTA VI WLED Lightbox](./src/GTA%20VI%20lightbox/design1-wled-lightbox/readme.md)

<img src="./src/GTA%20VI%20lightbox/design1-wled-lightbox/thumbnail.png" width="480" alt="GTA VI lightbox 3D hero render">

* **What**: 300 x 300 mm square backlit shadow box. Clean faceplate with negative VI windows, relief palm tree layer, full neon adhesion plate, and a two layer foreground lockup traced from the official wordmark art.
* **Process**: Laser cut, single 1/8 in stock (basswood) plus frosted acrylic diffuser and white/black acrylic faces.
* **Status**: Verified. Gapless adhesion stack, one piece text backer with scored placement guides, 4 tree styles in one file.
* **Build**: `freecadcmd "src/GTA VI lightbox/design1-wled-lightbox/lightbox_freecad.py"`
* **Docs**: [`readme.md`](./src/GTA%20VI%20lightbox/design1-wled-lightbox/readme.md)
* **Exports**: [`exports/`](./src/GTA%20VI%20lightbox/design1-wled-lightbox/exports) (13 STEP/STL pairs plus `06_Text_Backer_Plate_laser.svg` with CUT and SCORE layers)
* **Live**: [`src/live/`](./src/live/readme.md) path mirror shim

### [GTA VI Desk Statue](./src/GTA%20VI%20lightbox/design2-freestanding-statue/readme.md)

* **What**: Non illuminated freestanding layered desk statue, 280 x 220 mm on a slotted pedestal foot. 5 layer relief stack: pedestal, sunset backplate, palm silhouettes, VI contour frame, raised lettering badge.
* **Process**: Laser cut, 3 mm MDF/plywood plus acrylic faces.
* **Status**: Planned. Spec is written, CAD not started, so no screenshot yet.
* **Docs**: [`readme.md`](./src/GTA%20VI%20lightbox/design2-freestanding-statue/readme.md)

### [10in Rack 2U Dual LCD Tray](./src/10in-rack-2u-lcd/readme.md)

<img src="./src/10in-rack-2u-lcd/thumbnail.png" width="480" alt="Dual LCD rack plate front view and bay section">

* **What**: 2U plate for 10 in racks holding 2x 3.5 in SmartCool/AIDA64 LCDs side by side in drop in trays. Bezel offset compensated so both screens sit symmetric about center. Rounded corners, lateral wiggle slots for RackStuds.
* **Process**: 3D print, PETG/ASA.
* **Status**: Verified. Manifold solid, 68.09 cm3.
* **Build**: `freecadcmd "src/10in-rack-2u-lcd/rack_plate_freecad.py"`
* **Docs**: [`readme.md`](./src/10in-rack-2u-lcd/readme.md)
* **Exports**: [`exports/`](./src/10in-rack-2u-lcd/exports) (`Rack_2U_DualLCD_Plate.step/.stl`)
* **Live**: [`src/live/`](./src/live/readme.md) path mirror shim

### [10in Rack LCD plus JetKVM Plates](./src/10in-rack-lcd-kvm/readme.md)

<img src="./src/10in-rack-lcd-kvm/thumbnail_35.png" width="380" alt="LCD plus KVM plate for 3.5 inch screen"> <img src="./src/10in-rack-lcd-kvm/thumbnail_50.png" width="380" alt="LCD plus KVM plate for 5 inch screen">

* **What**: 2U plates pairing one LCD (3.5 or 5.0 in) with one JetKVM Mini per endpoint. Mini sits screen forward flush with the plate, body recessed, side button slots usable after a 180 deg plate rotation for left or right hand builds. Blank engravable label field by default.
* **Process**: 3D print, PETG/ASA.
* **Status**: Verified. Both variants manifold. Mini glass/buttons/ports are photo derived, confirm with calipers before a production run.
* **Build**: `freecadcmd "src/10in-rack-lcd-kvm/kvm_plate_freecad.py"` with `RACK_SCREEN=35|50` and optional `RACK_LABEL` text
* **Docs**: [`readme.md`](./src/10in-rack-lcd-kvm/readme.md)
* **Exports**: [`exports/`](./src/10in-rack-lcd-kvm/exports) (`Rack_2U_LCDKVM_35|50_Plate.step/.stl`)
* **Live**: [`src/live/`](./src/live/readme.md) path mirror shim

### [10in Rack UM780XTX Tray](./src/10in-rack-um780xtx-tray/readme.md)

<img src="./src/10in-rack-um780xtx-tray/thumbnail.png" width="480" alt="UM780XTX tray front view and side section">

* **What**: 2U carrier tray for the Minisforum UM780XTX mini PC (130 x 61 x 127). Full face window with 3mm lip, louvered guide walls, rear end stops with open exhaust middle, floor vents, 4 keystone housings flanking the PC. Drop in, zero adhesive.
* **Process**: 3D print floor-down, PETG/ASA. Supports only under the window lintel.
* **Status**: Verified. Manifold solid, 194.2 cm3, 28/28 fit checks. PC dims are spec-derived, confirm with calipers.
* **Build**: `freecadcmd "src/10in-rack-um780xtx-tray/um780xtx_tray_freecad.py"`
* **Docs**: [`readme.md`](./src/10in-rack-um780xtx-tray/readme.md)
* **Exports**: [`exports/`](./src/10in-rack-um780xtx-tray/exports) (`Rack_2U_UM780XTX_Tray.step/.stl`)
* **Live**: [`src/live/`](./src/live/readme.md) path mirror shim

### [10in Rack 1U ThinkPad USB-C Dock Gen 2 Tray](./src/10in-rack-thinkpad-dock-tray/readme.md)

<img src="./src/10in-rack-thinkpad-dock-tray/thumbnail.png" width="480" alt="ThinkPad dock tray front view and side section">

* **What**: 1U carrier tray for the ThinkPad USB-C Dock Gen 2 / 40AS (171 x 80 x 30.8). Full edge window with 3mm lip, walls below dock top for grab access, low rear lip that cables pass over, floor vents. Drop in, zero adhesive.
* **Process**: 3D print floor-down, PETG/ASA. Supports only under the window lintel.
* **Status**: Verified. Manifold solid, 99.4 cm3, 20/20 fit checks. Dock dims are spec-derived, confirm with calipers.
* **Build**: `freecadcmd "src/10in-rack-thinkpad-dock-tray/dock_tray_freecad.py"`
* **Docs**: [`readme.md`](./src/10in-rack-thinkpad-dock-tray/readme.md)
* **Exports**: [`exports/`](./src/10in-rack-thinkpad-dock-tray/exports) (`Rack_1U_ThinkPadDock_Tray.step/.stl`)
* **Live**: [`src/live/`](./src/live/readme.md) path mirror shim

### [10in Rack 1U ThinkPad USB-C Dock Gen 2 Faceplate](./src/10in-rack-thinkpad-dock-face/readme.md)

<img src="./src/10in-rack-thinkpad-dock-face/thumbnail.png" width="480" alt="ThinkPad dock faceplate front view and mounting section">

* **What**: Flat 1U faceplate alternative for the same dock. Window with 3mm lip frames the dock edge while the dock rests on your existing shelf behind. Set `DOCK_BASE_Y_MM` to your shelf top before printing.
* **Process**: 3D print flat, any rigid filament. Zero supports, fast job.
* **Status**: Verified. Manifold solid, 26.5 cm3, 5/5 fit checks.
* **Build**: `freecadcmd "src/10in-rack-thinkpad-dock-face/dock_face_freecad.py"`
* **Docs**: [`readme.md`](./src/10in-rack-thinkpad-dock-face/readme.md)
* **Exports**: [`exports/`](./src/10in-rack-thinkpad-dock-face/exports) (`Rack_1U_ThinkPadDock_Face.step/.stl`)
* **Live**: [`src/live/`](./src/live/readme.md) path mirror shim

### [10in Rack NICGIGA S25-0802TP Switch Tray](./src/10in-rack-s25-0802tp-tray/readme.md)

<img src="./src/10in-rack-s25-0802tp-tray/thumbnail.png" width="480" alt="Switch tray front, section, and plan views">

* **What**: 1U-flange carrier tray for the NICGIGA S25-0802TP switch (217.5 x 174.6 x 44.45). The full-height device protrudes ~6.4 into the empty U above; no side walls fit, so lateral hold comes from the window lips. Full-width rear lip, snug 2.5 rear play.
* **Process**: 3D print floor-down, PETG/ASA. Supports only under the window lintel.
* **Status**: Verified. Manifold solid, 223.8 cm3, 11/11 fit checks. Dims are owner tape-measured, confirm height with calipers.
* **Build**: `freecadcmd "src/10in-rack-s25-0802tp-tray/switch_tray_freecad.py"`
* **Docs**: [`readme.md`](./src/10in-rack-s25-0802tp-tray/readme.md)
* **Exports**: [`exports/`](./src/10in-rack-s25-0802tp-tray/exports) (`Rack_S25_0802TP_Tray.step/.stl`)
* **Live**: [`src/live/`](./src/live/readme.md) path mirror shim

### [Spool Bracket Set](./src/spool-brackets/readme.md)

<img src="./src/spool-brackets/thumbnail.png" width="480" alt="Spool bracket variants and stopper collar render">

* **What**: Support free cantilever brackets holding 3/4 in EMT conduit spool rods on the maker station. 4 pieces: center (through channel), left end, right end (4 mm stop walls), and an M4 clamped stopper collar.
* **Process**: 3D print on side, zero supports, PETG/PLA+/ASA, 4 to 5 walls, 30 to 40 percent gyroid.
* **Status**: Verified. All 4 solids manifold, rebuilt this session.
* **Build**: `freecadcmd "src/spool-brackets/spool_bracket.py"` (OpenSCAD twin: `spool_bracket.scad`)
* **Docs**: [`readme.md`](./src/spool-brackets/readme.md)
* **Exports**: [`exports/`](./src/spool-brackets/exports) (4 STEP/STL pairs)

### [8ft Maker Station](./src/8ft-maker-station/readme.md)

<img src="./src/8ft-maker-station/thumbnail.png" width="480" alt="8ft maker station workbench render">

* **What**: 96 x 30 x 78.75 in multi tier workstation for bed slinger printers plus a soldering bay. Short ways 2x4 bents, zero collision framing, flush capped upper tier, dual tier spool rod cradles above gantry height, bottom slat deck.
* **Process**: Carpentry. 17 boards of 2x4, one sheet of 3/4 in plywood (zero waste rip), construction screws.
* **Status**: Verified. Solid assembly builds plus STEP and per material STLs.
* **Build**: `freecadcmd "src/8ft-maker-station/cad/workbench_freecad.py"` (OpenSCAD twin: `workbench.scad`)
* **Docs**: [`readme.md`](./src/8ft-maker-station/readme.md), [`cut_list.md`](./src/8ft-maker-station/cut_list.md)
* **Exports**: [`cad/exports/`](./src/8ft-maker-station/cad/exports) (`MakerStation.step`, lumber/plywood/rods STLs)

### [BIC Lighter Case NOLA Remix](./src/bic-lighter-case/readme.md)

* **What**: Thickened (+1.00 mm walls and floor) BIC lighter sleeve preserving the sculpted `+Y` fleur de lis while wrapping chiseled ridge "NOLA" lettering onto the curved `-Y` wall, complete with a 10.0 mm / 12.2 mm beveled bottom finger ejection hole.
* **Process**: 3D print upright on bottom rim, zero supports, PLA+/PETG/ASA, 0.12 to 0.16 mm layers, 3 walls, 15% to 20% gyroid.
* **Status**: Verified. 7 exported STLs (`9.746` to `9.892 cm3`), `manifold3d` watertight (`0` cavity violations), DfAM audited (`96.2%` self supporting).
* **Build**: `python src/bic-lighter-case/bic_nola_remix.py --export-stls --preview-sheet`
* **Docs**: [`readme.md`](./src/bic-lighter-case/readme.md)
* **Previews**: [`previews/`](./src/bic-lighter-case/previews) (`hero_comparison.png`, `font_layout_matrix.png`, `font_samples_closeup.png`)
* **Exports**: [`exports/`](./src/bic-lighter-case/exports) (4 Heraldic Serif layout STLs plus 3 font sample STLs)

### [ThinkVision T24i Qi2 Mounts](./src/thinkvision-qi2-mount/readme.md)

<img src="./src/thinkvision-qi2-mount/thumbnail.png" width="480" alt="ThinkVision T24i Qi2 mount family hero studio render">

* **What**: 10 variant SIMP topology optimized (Alien Meter 60%) wireless charger mount family for the ESR Qi2 puck (`58.75 x 8.50 mm` with `6 x 6 x 29 mm` rigid neck and `6.2 x 11.0 x 42.0 mm` USB C plug) on a 2x2 ThinkVision T24i array (`16.5 mm` bezel, `2.0 mm` frame). Open `195 deg` C cradle (`59.25 mm` bore), `0.15 mm` recessed zero gap retention bevel, compliant flex tips, flush contoured `14.40 x 10.55 mm` collar/neck tunnel (`1.00 mm` solid front fascia, zero overhanging lip points), `14.00 x 9.40 mm` open back arm and rear VHB wing USB C pass through channel (`>= +3.0 mm` clearance over the connector), and 3 axis zero roll optical compensation (`0 deg` and `21.8 deg` pitched monitors aimed `11.0 deg` down at `12.0 deg` inward yaw).
* **Process**: 3D print flat as exported (Side mounts Cradle Back Down, Top mounts Face Down, `26.8 to 38.7 cm2` bed contact), PETG/ASA, 4 walls, 25% gyroid, tree supports touching buildplate only (block supports inside rear cord channel).
* **Status**: Verified. All 10 STLs manifold single shell (`29.54` to `46.67 cm3`), Q4 SIMP compliance verified, `0.000 mm3` 3D boolean connector and floating lip interference, and flat bed contact checks passed.
* **Build**: `python src/thinkvision-qi2-mount/qi2_monitor_mount.py --all --previews`
* **Docs**: [`readme.md`](./src/thinkvision-qi2-mount/readme.md)
* **Exports**: [`exports/`](./src/thinkvision-qi2-mount/exports) (10 binary STLs across Styles 1, 2, and 3)

## Repository layout

```
.
├── src/                    # One folder per model, each with readme, build script, exports
│   ├── GTA VI lightbox/    # design1 WLED lightbox (built) + design2 statue (planned)
│   ├── 10in-rack-2u-lcd/   # Dual 3.5 in LCD tray
│   ├── 10in-rack-lcd-kvm/  # LCD plus JetKVM Mini plates, 3.5 and 5.0 variants
│   ├── 10in-rack-um780xtx-tray/  # 2U Minisforum UM780XTX carrier tray
│   ├── 10in-rack-thinkpad-dock-tray/  # 1U ThinkPad dock carrier tray
│   ├── 10in-rack-thinkpad-dock-face/  # 1U ThinkPad dock faceplate
│   ├── 10in-rack-s25-0802tp-tray/  # NICGIGA switch tray (1U flange, protrudes up)
│   ├── spool-brackets/     # EMT conduit spool brackets + collar
│   ├── 8ft-maker-station/  # Lumber workbench + cut list
│   ├── bic-lighter-case/   # NOLA embossed BIC lighter sleeve remix
│   ├── thinkvision-qi2-mount/  # SIMP topology optimized ESR Qi2 monitor mounts
│   └── live/               # Consolidated live FreeCAD scripts (path mirror naming)
├── tests/                  # Bounds and fit checks (python tests/test_tree_bounds.py)
├── project_details/        # Changelog, playbooks, proof assets (mostly local only)
├── docs/                   # Notes and references
└── .skills/                # Agent skills (github workflow, etc.)
```

## Tooling

* FreeCAD 1.1 (`freecadcmd.exe`) builds every `.py` model and regenerates `exports/`.
* Blender 4.5 headless renders catalog thumbnails from STL sets.
* OpenSCAD twins exist for spool brackets and the workbench where noted.
* Python 3.11+ with Pillow/numpy for previews and tests.

## Tests

```powershell
python tests/test_tree_bounds.py
```

Checks all 4 tree styles stay inside the lightbox panel after finger joints. Fit checks for the rack plates run inside their build scripts.

## Contributing

See [AGENTS.md](./.agents/AGENTS.md) for the agent working rules (versioning, changelog, push approval). Issues use the structured forms in `.github/ISSUE_TEMPLATE/`.

## License

See [LICENSE.md](./LICENSE.md) for full license terms.
