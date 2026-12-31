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
| [10in Rack 2U Dual LCD plus Dual JetKVM Plate](./src/10in-rack-2u-dual-lcd-kvm/readme.md) | 3D print | Verified |
| [10in Rack UM780XTX Tray](./src/10in-rack-um780xtx-tray/readme.md) | 3D print | Verified |
| [10in Rack ThinkPad Dock Tray](./src/10in-rack-thinkpad-dock-tray/readme.md) | 3D print | Verified |
| [10in Rack ThinkPad Dock Faceplate](./src/10in-rack-thinkpad-dock-face/readme.md) | 3D print | Verified |
| [10in Rack S25-0802TP Tray](./src/10in-rack-s25-0802tp-tray/readme.md) | 3D print | Verified |
| [10in Rack ThinkPad T14 Gen 4 Top Handle Laptop Mount](./src/10in-rack-laptop-mount/readme.md) | 3D print | Verified |
| [Spool Bracket Set](./src/spool-brackets/readme.md) | 3D print | Verified |
| [Elegoo Neptune 3 Pro Reinforced Spool Holder](./src/elegoo-neptune-3-spool/readme.md) | 3D print | Verified |
| [8ft Maker Station](./src/8ft-maker-station/readme.md) | Lumber | Verified |
| [BIC Lighter Case NOLA Remix](./src/bic-lighter-case/readme.md) | 3D print | Verified |
| [ThinkVision T24i Qi2 Mounts](./src/thinkvision-qi2-mount/readme.md) | 3D print | Verified |
| [Polk Audio CS10 Topology Optimized Speaker Stand](./src/polk-cs10-speaker-stand/readme.md) | 3D print | Verified |
| [Parametric Magnetic Pocket Case](./src/magnetic-pocket-case/readme.md) | 3D print | Verified |
| [Address Sign 503 (Castellar)](./src/address-sign-503/readme.md) | 3D print | Verified |

Supporting infra: [`src/live/`](./src/live/readme.md) holds one live FreeCAD script per model, named by path mirror, so switching projects never means hunting through folders.

### [GTA VI WLED Lightbox](./src/GTA%20VI%20lightbox/design1-wled-lightbox/readme.md)

<img src="./src/GTA%20VI%20lightbox/design1-wled-lightbox/thumbnail.png" width="380" alt="GTA VI lightbox 3D studio render in stained and natural basswood"> <img src="./src/GTA%20VI%20lightbox/design1-wled-lightbox/thumbnail_schematic.png" width="380" alt="GTA VI lightbox dark technical elevation and layer stack schematic">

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

<img src="./src/10in-rack-2u-lcd/thumbnail.png" width="380" alt="Dual LCD rack plate and curved Omega retainer clips studio render"> <img src="./src/10in-rack-2u-lcd/thumbnail_schematic.png" width="380" alt="Dual LCD rack plate front view and bay section schematic">

* **What**: Rev 2 caliper measured 2U plate holding 2x 3.5in AIDA64/SmartCool LCDs (`86.24 x 56.14 x 7.80 mm` landscape) in smooth `87.60 x 57.50 mm` pockets (`+0.68 mm/side`) with a stepped `1.80 mm` front lip, `6.00 mm` center wall, widened `Z >= 2.60 mm` USB C notches on all walls, and shared flat printed curved Omega spring rear retaining bars (`2.60 mm` deep tenons, `0.50 mm` preload).
* **Process**: 3D print face down (clips flat on `Z = 0`), PETG/ASA, zero supports.
* **Status**: Verified. Watertight single shells (`63.94 cm3` plate, `1.38 cm3` clip), `10/10` fit checks, `0.000 mm3` boolean collisions.
* **Build**: `freecadcmd "src/10in-rack-2u-lcd/rack_plate_freecad.py"`
* **Docs**: [`readme.md`](./src/10in-rack-2u-lcd/readme.md)
* **Exports**: [`exports/`](./src/10in-rack-2u-lcd/exports) (`Rack_2U_DualLCD_Plate.step/.stl` plus `RetainerClip.step/.stl`)
* **Live**: [`src/live/`](./src/live/readme.md) path mirror shim

### [10in Rack LCD plus JetKVM Plates](./src/10in-rack-lcd-kvm/readme.md)

<img src="./src/10in-rack-lcd-kvm/thumbnail.png" width="380" alt="LCD plus JetKVM Mini 3.5in and 5.0in plates with Omega retainer clip studio render"> <img src="./src/10in-rack-lcd-kvm/thumbnail_schematic.png" width="380" alt="LCD plus JetKVM Mini 3.5in and 5.0in dark technical schematics">

* **What**: 2U flip mountable plates pairing one LCD (3.5in Rev 2 caliper measured `86.24 x 56.14 x 7.80 mm` with stepped `1.80 mm` lip, `40 mm` chamfered USB C notches, and shared curved Omega spring retaining bar; or 5.0in unchanged) with one JetKVM Mini (`43.00 mm` pocket on 3.5in).
* **Process**: 3D print face down (clips flat on `Z = 0`), PETG/ASA, zero supports.
* **Status**: Verified. Watertight single shells (`75.86 cm3` 3.5in, `65.69 cm3` 5.0in, `1.38 cm3` clip), `10/10` fit checks, `0.000 mm3` boolean collisions.
* **Build**: `freecadcmd "src/10in-rack-lcd-kvm/kvm_plate_freecad.py"` with `RACK_SCREEN=35|50` and optional `RACK_LABEL` text
* **Docs**: [`readme.md`](./src/10in-rack-lcd-kvm/readme.md)
* **Exports**: [`exports/`](./src/10in-rack-lcd-kvm/exports) (`Rack_2U_LCDKVM_35|50_Plate.step/.stl` plus `35_RetainerClip.step/.stl`)
* **Live**: [`src/live/`](./src/live/readme.md) path mirror shim

### [10in Rack 2U Dual LCD plus Dual JetKVM Plate](./src/10in-rack-2u-dual-lcd-kvm/readme.md)

<img src="./src/10in-rack-2u-dual-lcd-kvm/thumbnail.png" width="380" alt="Dual vertical LCD and dual JetKVM Mini plates with full width sliding cross bars studio render"> <img src="./src/10in-rack-2u-dual-lcd-kvm/thumbnail_schematic.png" width="380" alt="Dual vertical LCD and dual JetKVM Mini Rev 4 rack plate schematic">

* **What**: Rev 4 final `88.1 mm` 2U faceplate packing 2x caliper measured vertical 3.5in AIDA64/SmartCool LCDs (`56.14 x 86.24 x 7.80 mm`) with stepped `1.80 mm` front lips, strengthened continuous `20.00 mm` deep bottom stiffening beam (`17.75 mm` flanking walls, `45 deg` ramp, `22.0 mm` chamfered bottom USB C slots down to `Z = 2.20 mm`), `220.00 mm` rear tray width (`8.75 in` rails), `40.0 mm` dual side cable notches, lowered `8.4 mm` outer gussets, and full width rigid sliding cross bars (`147.75 x 8.50 x 7.80 mm`, `+X` T head stop, dual integrated leaf spring pressure pads shifted `1.25 mm` forward, `-X` split tip detent barb) flanked by 2x JetKVM Minis (`43.00 mm` pocket). Ships all 4 vent styles (`truss`, `Voronoi`, `Botanical`, `FluidWave`), cross bar STL, and test coupon STL.
* **Process**: 3D print face down (cross bars flat on `Z = 0`), PETG/ASA, zero supports.
* **Status**: Verified. All 6 watertight single shells (`3.83` to `57.35 cm3`), `31/31` fit checks, `0.0000 mm3` exact B Rep clearances across measured/oversize LCDs, Minis, slide in sweeps, and bottom USB C plugs, leaf pad preload confirmed at `0.73%` strain.
* **Build**: `freecadcmd "src/10in-rack-2u-dual-lcd-kvm/dual_lcd_kvm_plate_freecad.py"` (optional `RACK_VENT_STYLE=truss|voronoi|botanical|fluid_wave|all`)
* **Docs**: [`readme.md`](./src/10in-rack-2u-dual-lcd-kvm/readme.md)
* **Exports**: [`exports/`](./src/10in-rack-2u-dual-lcd-kvm/exports) (`Plate`, `Voronoi`, `Botanical`, `FluidWave`, `RetainerBar`, and `LCD_TestCoupon` STEP/STL pairs)
* **Live**: [`src/live/`](./src/live/readme.md) path mirror shim

### [10in Rack UM780XTX Tray](./src/10in-rack-um780xtx-tray/readme.md)

<img src="./src/10in-rack-um780xtx-tray/thumbnail.png" width="380" alt="UM780XTX 2U carrier tray studio render"> <img src="./src/10in-rack-um780xtx-tray/thumbnail_schematic.png" width="380" alt="UM780XTX tray front view and side section schematic">

* **What**: 2U carrier tray for the Minisforum UM780XTX mini PC (130 x 61 x 127). Full face window with 3mm lip, louvered guide walls, rear end stops with open exhaust middle, floor vents, 4 keystone housings flanking the PC. Drop in, zero adhesive.
* **Process**: 3D print floor-down, PETG/ASA. Supports only under the window lintel.
* **Status**: Verified. Manifold solid, 194.2 cm3, 28/28 fit checks. PC dims are spec-derived, confirm with calipers.
* **Build**: `freecadcmd "src/10in-rack-um780xtx-tray/um780xtx_tray_freecad.py"`
* **Docs**: [`readme.md`](./src/10in-rack-um780xtx-tray/readme.md)
* **Exports**: [`exports/`](./src/10in-rack-um780xtx-tray/exports) (`Rack_2U_UM780XTX_Tray.step/.stl`)
* **Live**: [`src/live/`](./src/live/readme.md) path mirror shim

### [10in Rack 1U ThinkPad USB-C Dock Gen 2 Tray](./src/10in-rack-thinkpad-dock-tray/readme.md)

<img src="./src/10in-rack-thinkpad-dock-tray/thumbnail.png" width="380" alt="ThinkPad dock 1U carrier tray studio render"> <img src="./src/10in-rack-thinkpad-dock-tray/thumbnail_schematic.png" width="380" alt="ThinkPad dock tray front view and side section schematic">

* **What**: 1U carrier tray for the ThinkPad USB-C Dock Gen 2 / 40AS (171 x 80 x 30.8). Full edge window with 3mm lip, walls below dock top for grab access, low rear lip that cables pass over, floor vents. Drop in, zero adhesive.
* **Process**: 3D print floor-down, PETG/ASA. Supports only under the window lintel.
* **Status**: Verified. Manifold solid, 99.4 cm3, 20/20 fit checks. Dock dims are spec-derived, confirm with calipers.
* **Build**: `freecadcmd "src/10in-rack-thinkpad-dock-tray/dock_tray_freecad.py"`
* **Docs**: [`readme.md`](./src/10in-rack-thinkpad-dock-tray/readme.md)
* **Exports**: [`exports/`](./src/10in-rack-thinkpad-dock-tray/exports) (`Rack_1U_ThinkPadDock_Tray.step/.stl`)
* **Live**: [`src/live/`](./src/live/readme.md) path mirror shim

### [10in Rack 1U ThinkPad USB-C Dock Gen 2 Faceplate](./src/10in-rack-thinkpad-dock-face/readme.md)

<img src="./src/10in-rack-thinkpad-dock-face/thumbnail.png" width="380" alt="ThinkPad dock 1U faceplate studio render"> <img src="./src/10in-rack-thinkpad-dock-face/thumbnail_schematic.png" width="380" alt="ThinkPad dock faceplate front view and mounting section schematic">

* **What**: Flat 1U faceplate alternative for the same dock. Window with 3mm lip frames the dock edge while the dock rests on your existing shelf behind. Set `DOCK_BASE_Y_MM` to your shelf top before printing.
* **Process**: 3D print flat, any rigid filament. Zero supports, fast job.
* **Status**: Verified. Manifold solid, 26.5 cm3, 5/5 fit checks.
* **Build**: `freecadcmd "src/10in-rack-thinkpad-dock-face/dock_face_freecad.py"`
* **Docs**: [`readme.md`](./src/10in-rack-thinkpad-dock-face/readme.md)
* **Exports**: [`exports/`](./src/10in-rack-thinkpad-dock-face/exports) (`Rack_1U_ThinkPadDock_Face.step/.stl`)
* **Live**: [`src/live/`](./src/live/readme.md) path mirror shim

### [10in Rack NICGIGA S25-0802TP Switch Tray](./src/10in-rack-s25-0802tp-tray/readme.md)

<img src="./src/10in-rack-s25-0802tp-tray/thumbnail.png" width="380" alt="NICGIGA S25-0802TP 1U switch tray studio render"> <img src="./src/10in-rack-s25-0802tp-tray/thumbnail_schematic.png" width="380" alt="Switch tray front, section, and plan views schematic">

* **What**: 1U-flange carrier tray for the NICGIGA S25-0802TP switch (217.5 x 174.6 x 44.45). The full-height device protrudes ~6.4 into the empty U above; no side walls fit, so lateral hold comes from the window lips. Full-width rear lip, snug 2.5 rear play.
* **Process**: 3D print floor-down, PETG/ASA. Supports only under the window lintel.
* **Status**: Verified. Manifold solid, 223.8 cm3, 11/11 fit checks. Dims are owner tape-measured, confirm height with calipers.
* **Build**: `freecadcmd "src/10in-rack-s25-0802tp-tray/switch_tray_freecad.py"`
* **Docs**: [`readme.md`](./src/10in-rack-s25-0802tp-tray/readme.md)
* **Exports**: [`exports/`](./src/10in-rack-s25-0802tp-tray/exports) (`Rack_S25_0802TP_Tray.step/.stl`)
* **Live**: [`src/live/`](./src/live/readme.md) path mirror shim

### [10in Rack ThinkPad T14 Gen 4 Top Handle Laptop Mount](./src/10in-rack-laptop-mount/readme.md)

<img src="./src/10in-rack-laptop-mount/thumbnail.png" width="380" alt="10in Rack ThinkPad T14 Gen 4 top handle biomimetic end cradles studio render"> <img src="./src/10in-rack-laptop-mount/thumbnail_schematic.png" width="380" alt="10in Rack ThinkPad T14 Gen 4 top handle mount Option A vs Option B schematic">

* **What**: `80%` Alien Meter biomimetic exo frame end cradles reusing the `4 x M4 x 14 mm` top handle mounts (`254.0 x 131.0 mm` slotted) of a Tecmojo 10 in 12U mini rack to suspend a ThinkPad T14 Gen 4 (`21HE`, `317.7 x 226.9 x 17.9 mm`) `15.0 mm` (`0.59 in`) above under mounted upward blowing fans across a `226.0 mm` open central bay and `162.0 mm` open side port bays. Ships both Option A (below seam compliant drop in grip, free `180 deg` lid) and Option B (adds M3 quick flip top lid locking arms) plus printable M4 clamping washers.
* **Process**: 3D print base down (`45 deg` diagonal fits Neptune 3 Pro `225 x 225 mm` bed), PETG/ASA, build plate only tree supports (block inside flex slots). Latches and washers `100%` support free.
* **Status**: Verified. All `6` watertight single shells (`0.33` to `61.51 cm3`), `18/18` automated fit checks, `0.000 mm3` laptop/lid/port/latch collisions, 3D H8 SIMP FEA `FS = 24.5` (`1.84 MPa` peak arch stress).
* **Build**: `python src/10in-rack-laptop-mount/rack_laptop_mount.py`
* **Docs**: [`readme.md`](./src/10in-rack-laptop-mount/readme.md)
* **Exports**: [`exports/`](./src/10in-rack-laptop-mount/exports) (`optA_left/right`, `optB_left/right`, `optB_latch`, `m4_washer` STLs plus `metrics.json`)

### [Spool Bracket Set](./src/spool-brackets/readme.md)

<img src="./src/spool-brackets/thumbnail.png" width="380" alt="Spool bracket variants and stopper collar studio render"> <img src="./src/spool-brackets/thumbnail_schematic.png" width="380" alt="Spool bracket side elevation, face views, and collar schematic">

* **What**: Support free cantilever brackets holding 3/4 in EMT conduit spool rods on the maker station. 4 pieces: center (through channel), left end, right end (4 mm stop walls), and an M4 clamped stopper collar.
* **Process**: 3D print on side, zero supports, PETG/PLA+/ASA, 4 to 5 walls, 30 to 40 percent gyroid.
* **Status**: Verified. All 4 solids manifold, rebuilt this session.
* **Build**: `freecadcmd "src/spool-brackets/spool_bracket.py"` (OpenSCAD twin: `spool_bracket.scad`)
* **Docs**: [`readme.md`](./src/spool-brackets/readme.md)
* **Exports**: [`exports/`](./src/spool-brackets/exports) (4 STEP/STL pairs)

### [Elegoo Neptune 3 Pro Reinforced Spool Holder](./src/elegoo-neptune-3-spool/readme.md)

<img src="./src/elegoo-neptune-3-spool/thumbnail.png" width="380" alt="Elegoo Neptune 3 Pro reinforced spool holder trio studio render"> <img src="./src/elegoo-neptune-3-spool/thumbnail_schematic.png" width="380" alt="Elegoo Neptune 3 Pro reinforced spool holder axial cutaway and variant schematic">

* **What**: Strengthened parametric remix of `Spool_holder_EN3P.stl` preserving exact bit for bit stock threads (`0.0000 mm` delta) while fixing both weak points: `5.00 mm` end plate (up from `2.10 mm`) with an `R5.0` concave root fillet, plus dual tapered `ID 19.0 mm` internal sleeves reinforcing both the flange root (`5.50 mm` wall) and threaded mounting stub (`4.44 mm` root wall, over `3x` stock). Ships in `0%` Classical Solid, `50%` Aerospace Topo, and `80%` Biomimetic Exo Frame variants.
* **Process**: 3D print upright on `Z = 0`, PETG/ASA, zero supports (`0.01%` custom overhangs), `0.16 mm` layers for crisp threads, `5` walls, `30%` gyroid.
* **Status**: Verified. All 3 STLs watertight single manifolds (`30.03` to `36.37 cm3`, `~38.1` to `46.2 g` PETG), `109.002 mm` height.
* **Build**: `python src/elegoo-neptune-3-spool/neptune3_spool_remix.py`
* **Docs**: [`readme.md`](./src/elegoo-neptune-3-spool/readme.md)
* **Exports**: [`exports/`](./src/elegoo-neptune-3-spool/exports) (3 binary STLs: `solid_0pct`, `aero_50pct`, `alien_80pct`)

### [8ft Maker Station](./src/8ft-maker-station/readme.md)

<img src="./src/8ft-maker-station/thumbnail.png" width="380" alt="8ft maker station workbench studio render in pine and birch plywood"> <img src="./src/8ft-maker-station/thumbnail_schematic.png" width="380" alt="8ft maker station elevation, side section, and plywood rip plan schematic">

* **What**: 96 x 30 x 78.75 in multi tier workstation for bed slinger printers plus a soldering bay. Short ways 2x4 bents, zero collision framing, flush capped upper tier, dual tier spool rod cradles above gantry height, bottom slat deck.
* **Process**: Carpentry. 17 boards of 2x4, one sheet of 3/4 in plywood (zero waste rip), construction screws.
* **Status**: Verified. Solid assembly builds plus STEP and per material STLs.
* **Build**: `freecadcmd "src/8ft-maker-station/cad/workbench_freecad.py"` (OpenSCAD twin: `workbench.scad`)
* **Docs**: [`readme.md`](./src/8ft-maker-station/readme.md), [`cut_list.md`](./src/8ft-maker-station/cut_list.md)
* **Exports**: [`cad/exports/`](./src/8ft-maker-station/cad/exports) (`MakerStation.step`, lumber/plywood/rods STLs)

### [BIC Lighter Case NOLA Remix](./src/bic-lighter-case/readme.md)

<img src="./src/bic-lighter-case/thumbnail.png" width="380" alt="BIC Lighter Case NOLA remix studio render in matte charcoal and brass"> <img src="./src/bic-lighter-case/thumbnail_schematic.png" width="380" alt="BIC Lighter Case NOLA elevations, cutaway, and oval plan schematic">

* **What**: Thickened (+1.00 mm walls and floor) BIC lighter sleeve preserving the sculpted `+Y` fleur de lis while wrapping chiseled ridge "NOLA" lettering onto the curved `-Y` wall, complete with a 10.0 mm / 12.2 mm beveled bottom finger ejection hole.
* **Process**: 3D print upright on bottom rim, zero supports, PLA+/PETG/ASA, 0.12 to 0.16 mm layers, 3 walls, 15% to 20% gyroid.
* **Status**: Verified. 7 exported STLs (`9.746` to `9.892 cm3`), `manifold3d` watertight (`0` cavity violations), DfAM audited (`96.2%` self supporting).
* **Build**: `python src/bic-lighter-case/bic_nola_remix.py --export-stls --preview-sheet`
* **Docs**: [`readme.md`](./src/bic-lighter-case/readme.md)
* **Previews**: [`previews/`](./src/bic-lighter-case/previews) (`hero_comparison.png`, `font_layout_matrix.png`, `font_samples_closeup.png`)
* **Exports**: [`exports/`](./src/bic-lighter-case/exports) (4 Heraldic Serif layout STLs plus 3 font sample STLs)

### [ThinkVision T24i Qi2 Mounts](./src/thinkvision-qi2-mount/readme.md)

<img src="./src/thinkvision-qi2-mount/thumbnail.png" width="380" alt="ThinkVision T24i Qi2 mount family Cycles studio render"> <img src="./src/thinkvision-qi2-mount/thumbnail_schematic.png" width="380" alt="ThinkVision T24i Qi2 cradle, USB-C channel section, and yaw plan schematic">

* **What**: 18 variant SIMP topology optimized (Alien Meter 60%) wireless charger mount family for the ESR Qi2 puck (`58.75 x 8.50 mm` with `6 x 6 x 29 mm` rigid neck and `6.2 x 11.0 x 42.0 mm` USB C plug) on a 2x2 ThinkVision T24i array (`16.5 mm` bezel, `2.0 mm` frame). Open `195 deg` C cradle (`59.25 mm` bore), `0.15 mm` recessed zero gap retention bevel, compliant flex tips, flush contoured `14.40 x 10.55 mm` USB C plug feed window (`r = 30.5 to 50.0 mm`, `1.00 mm` solid front fascia, zero overhanging lip spikes) stepping down to a `7.40 mm` rigid neck tail pocket and sleek `5.40 x 6.40 mm` vaulted braided cord channel with staggered `0.75 mm` snap in retention detents along the arm and rear VHB wing, and 3 axis zero roll optical compensation across 5 styles (`0 deg` and `21.8 deg` pitched monitors at `12.0 deg` yaw, centered top saddle, plus `45.0 deg` inward yaw side mounts targeting centered Zoom landscape selfie framing at `32 in` / `813 mm` viewer distance).
* **Process**: 3D print flat as exported (Side mounts Cradle Back Down, Top mounts Face Down, `27.1 to 47.4 cm2` bed contact), PETG/ASA, 4 walls, 25% gyroid, tree supports touching buildplate only (block supports inside rear cord channel).
* **Status**: Verified. All 18 STLs manifold single shell (`31.14` to `60.55 cm3`), Q4 SIMP compliance verified, `0.000 mm3` 3D boolean plug feed window, wing cord, and floating lip interference, phone bezel clearance verified, and flat bed contact checks passed.
* **Build**: `python src/thinkvision-qi2-mount/qi2_monitor_mount.py --all --previews`
* **Docs**: [`readme.md`](./src/thinkvision-qi2-mount/readme.md)
* **Exports**: [`exports/`](./src/thinkvision-qi2-mount/exports) (18 binary STLs across Styles 1 through 5)

### [Polk Audio CS10 Topology Optimized Speaker Stand](./src/polk-cs10-speaker-stand/readme.md)

<img src="./src/polk-cs10-speaker-stand/v5_deep_recessed_led/thumbnail.png" width="380" alt="Polk Audio CS10 v5 diffuser free obsidian and brass dual pedestal studio render"> <img src="./src/polk-cs10-speaker-stand/v5_deep_recessed_led/thumbnail_schematic.png" width="380" alt="Polk Audio CS10 v5 deep LED glare cutoff diagram, dual rear exit wire bores, and 5 edition comparison">

* **What**: Five edition speaker stand family (`v1` through `v5`, all preserved in subfolders) for the Polk Audio CS10 (`508.0 x 247.65 x 165.1 mm`, `16 lbs`). Featured flagship **`v5`** is a two piece waist split Class A Catmull Clark Level 4 SubD sculpture in matte obsidian and satin champagne brass featuring diffuser free deep recessed LED baffles (`11.5 mm` top / `63.6 deg` cutoff; `9.5 mm` bottom / `59.0 deg` cutoff), dual dead center `8.0 mm` teardrop rear exit wire holes, an internal waist wire conduit, a zero glue drop in dovetail rear lip lock (`2.20 mm` solid bulkhead above bore), PETG calibrated tolerances, `292.1 mm` (`11.5 in`) front height, `13.5 deg` upward tilt, `290.0 mm` CG balanced footprint (`22.9 deg` symmetric anti tip margins), rounded `7.0 mm` cherry safe rear lip, `8x` `25.8 x 25.8 mm` silicone pad pockets, unobstructed `235.2 mm` open rear port span, and blind vertical dovetail tie bars.
* **Process**: `v5` prints Lower base down (`120.5 cm2` contact), Upper pre flipped cradle face down (`47.9 cm2` contact, `4 mm` brim recommended), and flat satin brass rear lip, tie bars, plus optional frosted bottom LED diffusers (`0.00 cm2` overhangs), PETG or PLA+, build plate only tree supports under outer wing arches.
* **Status**: Verified. All `v5` STLs watertight single shells passing `23/23` automated clearance, pullout lock (`35.02 mm3` at `+3.0 mm`, `89.57 mm3` at `+5.0 mm`), diffuser snap lock (`125.62 mm3`), lower LED wall and groove fill (`100.0%` all four walls), and bulkhead (`2.20 mm`) checks; companion `rear_lip`, `tie_bar`, and `bot_diffuser` STEPs pass `isValid() = True`.
* **Build**: `python src/polk-cs10-speaker-stand/v5_deep_recessed_led/polk_cs10_v5_stand.py` (STEP companion: `freecadcmd "src/polk-cs10-speaker-stand/v5_deep_recessed_led/polk_cs10_v5_step_freecad.py"`)
* **Docs**: Family Hub [`readme.md`](./src/polk-cs10-speaker-stand/readme.md) | Editions: [`v1_heavy_rib`](./src/polk-cs10-speaker-stand/v1_heavy_rib/readme.md) | [`v2_sdf_exo`](./src/polk-cs10-speaker-stand/v2_sdf_exo/readme.md) | [`v3_sculptural`](./src/polk-cs10-speaker-stand/v3_sculptural/readme.md) | [`v4_luxury_led`](./src/polk-cs10-speaker-stand/v4_luxury_led/readme.md) | [`v5_deep_recessed_led`](./src/polk-cs10-speaker-stand/v5_deep_recessed_led/readme.md)
* **Exports**: [`v5_deep_recessed_led/exports/`](./src/polk-cs10-speaker-stand/v5_deep_recessed_led/exports) (`6` STLs: `lower_left`, `lower_right`, `upper` x2, `rear_lip`, `tie_bar`, `bot_diffuser`, plus `rear_lip`, `tie_bar`, and `bot_diffuser` STEPs, `v5_metrics.json`, and `v5_transforms.json`)
* **Live**: [`src/live/`](./src/live/readme.md) path mirror shim (targets `v5`)

### [Parametric Magnetic Pocket Case](./src/magnetic-pocket-case/readme.md)

<img src="./src/magnetic-pocket-case/thumbnail.png" width="380" alt="Parametric 6 channel magnetic pocket case studio render"> <img src="./src/magnetic-pocket-case/thumbnail_schematic.png" width="380" alt="Parametric 6 channel magnetic pocket case dark orthographic schematic">

* **What**: Fully parametric CLI customizable clamshell pocket organizer (`--channels`, `--dia`, `--length`, `--taper`, `--magnets 4|6`, `--mag-dia`, `--mag-height`, `--layer-height`). Defaults to 6x `5/8 in` (`15.875 mm`) x `4 in` (`101.6 mm`) straight cylindrical channels, scalloped grip edges, interlocking stepped shear lock rim (`+0.35 mm/side`), and embedded `10.0 x 0.95 mm` neodymium magnets inserted at Layer 52 (`Z = 10.20 mm`). Ships self contained channel tagged subfolders (`exports/<N>ch-<style>/`) across 4 lid styles (`classic`, `fleur_cutout`, `fleur_2color` for single extruder 2 color layer swaps, and `75%` Alien `lightning_topo`) plus a compact `4ch-fleur-2color` edition and fast single corner fit coupon.
* **Process**: 3D print outer face down, PETG, zero supports (`0.00 cm2` unintended overhangs), `0.20 mm` layers with `100%` Cura bridge density, single pause at Layer 52 (`Z = 10.20 mm`) for magnets.
* **Status**: Verified. All 6 exported model subfolders (`6ch` and `4ch`, including `4ch-fleur-2color-nfc`) pass `cad-tools v20` 4 part dynamic joint audits (`[0.35, 0.35] mm/side` rim clearance, `0.000 mm3` payload, magnet, and NFC collisions, `100.0%` sealing skin fill, `Error.NoError`).
* **Build**: `python src/magnetic-pocket-case/magnetic_pocket_case.py` (CLI flags documented in subdirectory readme)
* **Docs**: [`readme.md`](./src/magnetic-pocket-case/readme.md)
* **Exports**: [`exports/`](./src/magnetic-pocket-case/exports) (`6ch-classic/`, `6ch-fleur-cutout/`, `6ch-fleur-2color/`, `6ch-lightning-topo/`, `4ch-fleur-2color/`, `4ch-fleur-2color-nfc/`, each containing `base`, `lid`, `fit_coupon` STLs plus `metrics.json`)

### [Address Sign 503 (Castellar)](./src/address-sign-503/readme.md)

<img src="./src/address-sign-503/thumbnail.png" width="380" alt="Castellar 503 brick address sign studio render with brass screw plug caps"> <img src="./src/address-sign-503/thumbnail_schematic.png" width="380" alt="Castellar 503 dark technical elevation and mounting section schematic">

* **What**: Monolithic `5.0 in` (`127.0 mm`) brick address sign spelling `"503"` in authentic Castellar (`CASTELAR.TTF`) tied together with stylized underline bars in `6` selectable variations (`V1` Imperial Relief, `V2` Chiseled Monolith, `V3` Open Castellar Ribbon, `V3` Dual Color Open Ribbon, `V3` Accent Outline dual color face, `V4` Art Deco Crest). Features `4.5 mm` solid perimeter glue borders, `39.8 deg` self supporting diagonal rear V groove masonry adhesive channels, `3x` reinforced Tapcon screw bosses (`8.00 in` / `203.2 mm` brick module pitch, `Ø5.2` / `Ø10.4 mm`, `5.50 mm` floor), and a canonical snap in flush screw plug cap (`Qty: 3`).
* **Process**: 3D print flat back down on Elegoo Neptune 3 Max (`420 x 420 mm`), outdoor PETG, zero supports (`0.00 cm2` unintended overhangs), `0.20 mm` layers, `4` walls, `25%` gyroid.
* **Status**: Verified. All `7` watertight single shell STLs generated from analytic TrueType quadratic Bezier outlines and `128` segment circular arcs (`136.48` to `191.88 cm3` signs, `0.339 cm3` plug cap), `0.00 cm2` overhangs `> 42 deg`, `0.0000 mm3` bore/counterbore/plug wiggle interference, `0` duplicate canonical exports.
* **Build**: `python src/address-sign-503/address_sign_503.py`
* **Docs**: [`readme.md`](./src/address-sign-503/readme.md)
* **Previews**: [`previews/`](./src/address-sign-503/previews) (`variations_matrix.png`, `v3_open_ribbon_2color.png`, `v3_open_ribbon_outline.png`, `rear_mounting_detail.png`)
* **Exports**: [`exports/`](./src/address-sign-503/exports) (`6` variation STLs, `address_503_screw_plug_cap.stl`, plus `metrics.json`)

## Repository layout

```
.
├── src/                    # One folder per model, each with readme, build script, exports
│   ├── GTA VI lightbox/    # design1 WLED lightbox (built) + design2 statue (planned)
│   ├── 10in-rack-2u-lcd/   # Dual 3.5 in LCD tray
│   ├── 10in-rack-lcd-kvm/  # LCD plus JetKVM Mini plates, 3.5 and 5.0 variants
│   ├── 10in-rack-2u-dual-lcd-kvm/  # Dual vertical 3.5 in LCD + dual JetKVM Mini (88.1 mm, 4 vent styles + Omega clip)
│   ├── 10in-rack-um780xtx-tray/  # 2U Minisforum UM780XTX carrier tray
│   ├── 10in-rack-thinkpad-dock-tray/  # 1U ThinkPad dock carrier tray
│   ├── 10in-rack-thinkpad-dock-face/  # 1U ThinkPad dock faceplate
│   ├── 10in-rack-s25-0802tp-tray/  # NICGIGA switch tray (1U flange, protrudes up)
│   ├── 10in-rack-laptop-mount/  # Tecmojo 12U top handle ThinkPad T14 Gen 4 biomimetic cradles (Opt A & B)
│   ├── spool-brackets/     # EMT conduit spool brackets + collar
│   ├── elegoo-neptune-3-spool/  # Reinforced Neptune 3 Pro spool holder (0/50/80% variants)
│   ├── 8ft-maker-station/  # Lumber workbench + cut list
│   ├── bic-lighter-case/   # NOLA embossed BIC lighter sleeve remix
│   ├── thinkvision-qi2-mount/  # SIMP topology optimized ESR Qi2 monitor mounts
│   ├── polk-cs10-speaker-stand/  # Polk CS10 stand family (v1 through v5 preserved in subfolders)
│   ├── magnetic-pocket-case/  # Parametric magnetic pocket organizer (per model <N>ch-<style>/ subfolders)
│   ├── address-sign-503/   # Castellar 5 in brick address sign (6 variations + screw plug caps)
│   ├── wall-art-f1-relief/ # Parametric slat wall relief intake notes (planned)
│   └── live/               # Consolidated live FreeCAD scripts (path mirror naming)
├── tests/                  # Bounds and fit checks (python tests/test_tree_bounds.py)
├── project_details/        # Changelog, playbooks, proof assets (mostly local only)
├── docs/                   # Notes and references
└── .skills/                # Agent skills (github workflow, etc.)
```

## Tooling

* FreeCAD 1.1 (`freecadcmd.exe`) builds every `.py` model and regenerates `exports/`.
* Blender 4.5 headless (`project_details/playbooks/render_studio_hero.py`) renders photorealistic Cycles studio hero thumbnails from STL sets.
* Edge headless (`project_details/playbooks/svg_to_png.py`) rasterizes dark orthographic `preview.svg` schematics into `thumbnail_schematic.png`.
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
