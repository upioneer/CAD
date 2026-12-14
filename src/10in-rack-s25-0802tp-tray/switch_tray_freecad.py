#!/usr/bin/env python3
"""
10in Rack NICGIGA S25-0802TP Switch Tray
Parametric FDM-printable carrier tray for the NICGIGA S25-0802TP switch
(217.5 x 174.6 x 44.45mm, owner tape-measured: verify with calipers).

Design intent:
* 1U front flange (41.65 tall, 2mm under nominal: earlier prints fit
  tight); the 44.45 tall device protrudes ~6mm into the empty U above.
  THE U ABOVE MUST STAY EMPTY.
* No side walls: 217.5 wide in a 222 opening leaves no room. Lateral
  hold comes from the window lips up front; rear play is +/-1.25mm.
* Front window shows nearly the whole face (3mm lips on sides and
  bottom). A top lip is geometrically impossible (face exceeds flange),
  so the top ~8mm of face stays visible above the flange; sides plus
  bottom lips still fully capture forward motion.
* 5mm floor carries the ~1.2kg PoE switch without walls or ribs (no
  room for either); solid (no vents) for cantilever stiffness.
* Low full-width rear lip (plug bodies pass over); snug 2.5mm rear
  play per print feedback on the dock tray.
* 4x rack slots (top+bottom of the U) for RackStuds (memory: never
  1 per side).
* Prints floor-down. Supports ONLY under the 211mm window lintel;
  brim recommended (220 x 190 footprint).

Coordinate system: X = width, Y = height, Z = depth (bezel face at
z=0, tray extends +Z rearward). Origin centered on the 1U panel.

Execution:
  In FreeCAD GUI : src/live/live_10in_rack_s25_0802tp_tray.py
  Headless CLI   : freecadcmd switch_tray_freecad.py
"""

import sys
import os

try:
    import FreeCAD
    import Part
    import MeshPart
    from FreeCAD import Vector
except ImportError:
    print("FreeCAD Python modules not found in current environment.")
    print("Run within FreeCAD GUI or via FreeCADCmd.")
    sys.exit(0)

try:
    _THIS_DIR = os.path.dirname(os.path.abspath(__file__))
except Exception:
    _THIS_DIR = r"C:\dev\Projects\CAD\src\10in-rack-s25-0802tp-tray"
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

# ==============================================================================
# PARAMETRIC SPECIFICATIONS (Millimeters)
# ==============================================================================
# 10in rack 1U plate (EIA widths; top+bottom hole rows per 1U convention)
PANEL_W_MM           = 253.0     # front flange width (254 nominal - clearance)
PANEL_H_MM           = 41.65     # 1U flange, reduced 2.0 for print fit
                                 # (was 43.65; earlier prints squeezed).
                                 # NOTE: hole-edge webs are now ~0.95mm; do
                                 # not reduce further without moving holes.
FACE_T_MM            = 4.0       # bezel plate thickness
RAIL_CLEAR_MM        = 222.0     # clear width between rails; tray must fit
HOLE_DX_MM           = 236.5     # horizontal hole-center spacing
HOLE_ROW_DY_MM       = 31.75     # top+bottom rows (EIA +/-15.875, mid skipped)
RACK_HOLE_D_MM       = 8.0       # RackStud shaft clearance + FDM tolerance
RACK_SLOT_EXTRA_MM   = 4.0       # lateral slot length beyond round (wiggle)
CORNER_R_MM          = 3.0       # bezel corner radius (common 10in language)

# NICGIGA S25-0802TP switch (owner tape: 8 9/16 x 6 7/8 x 1 3/4in;
# verify with calipers, especially height: lips absorb +/-2.5)
SW_W_MM              = 217.5
SW_H_MM              = 44.45
SW_D_MM              = 174.6
SW_CX_MM             = 0.0       # lateral placement (centered)

# Tray fit (NO side walls: 4.5mm total side clearance forbids them)
FLOOR_T_MM           = 5.0       # floor pan thickness (stiff for ~1.2kg with
                                 # no walls/ribs; 4mm would droop ~1.5mm)
FLOOR_W_MM           = 220.0     # floor width (fits between rails)
FLOOR_D_MM           = 190.0     # floor depth (device + lip + tail)
LIP_SIDE_MM          = 3.0       # window side lips (lateral retention)
LIP_BOT_MM           = 3.0       # window bottom lip
# NOTE: no top lip is possible (face exceeds flange); the top of the
# face stays visible above the flange and the window runs to a 2mm web.
REAR_LIP_H_MM        = 4.0       # rear lip height (cables pass over)
REAR_LIP_W_MM        = 6.0       # rear lip thickness (Z)
REAR_PLAY_MM         = 2.5       # device rear to lip gap (print-verified fit)
REAR_LIP_X_MM        = 108.0     # rear lip half-width (2mm floor margins)

# Derived pocket geometry
SW_Y0_MM = -PANEL_H_MM / 2.0 + FLOOR_T_MM          # device bottom = floor top
SW_CY_MM = SW_Y0_MM + SW_H_MM / 2.0                # device vertical center
WIN_W_MM = SW_W_MM - 2 * LIP_SIDE_MM
WIN_Y0_MM = SW_Y0_MM + LIP_BOT_MM
WIN_Y1_MM = PANEL_H_MM / 2.0 - 2.0                 # max opening (2mm top web)
SW_Z0_MM = FACE_T_MM                               # device face flush at bezel
SW_Z1_MM = SW_Z0_MM + SW_D_MM
REAR_LIP_Z0_MM = SW_Z1_MM + REAR_PLAY_MM

# True during live-watcher iterations; production IO is skipped for speed.
LIVE_ITERATION = os.environ.get("FREECAD_LIVE_ITERATION") == "1"


# ==============================================================================
# HELPERS
# ==============================================================================

def _fuse_all(parts):
    solid = parts[0]
    for part in parts[1:]:
        solid = solid.fuse(part)
    return solid


# ==============================================================================
# TRAY BUILDERS
# ==============================================================================

def build_bezel():
    """Front flange with rack slots and the switch face window."""
    bezel = Part.makeBox(
        PANEL_W_MM, PANEL_H_MM, FACE_T_MM,
        Vector(-PANEL_W_MM / 2.0, -PANEL_H_MM / 2.0, 0.0),
    )
    try:
        vert = [e for e in bezel.Edges
                if abs(e.BoundBox.XLength) < 1e-6
                and abs(e.BoundBox.YLength) < 1e-6]
        bezel = bezel.makeFillet(CORNER_R_MM, vert)
    except Exception as err:
        print(f"[!] Warning: corner fillet failed ({err}); sharp corners kept")
    tools = []
    r = RACK_HOLE_D_MM / 2.0
    a = RACK_SLOT_EXTRA_MM / 2.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cx = sx * HOLE_DX_MM / 2.0
            cy = sy * HOLE_ROW_DY_MM / 2.0
            bar = Part.makeBox(
                2 * a, 2 * r, FACE_T_MM + 2.0, Vector(cx - a, cy - r, -1.0))
            c1 = Part.makeCylinder(
                r, FACE_T_MM + 2.0, Vector(cx - a, cy, -1.0), Vector(0, 0, 1))
            c2 = Part.makeCylinder(
                r, FACE_T_MM + 2.0, Vector(cx + a, cy, -1.0), Vector(0, 0, 1))
            tools.append(bar.fuse(c1).fuse(c2))
    tools.append(Part.makeBox(
        WIN_W_MM, WIN_Y1_MM - WIN_Y0_MM, FACE_T_MM + 2.0,
        Vector(SW_CX_MM - WIN_W_MM / 2.0, WIN_Y0_MM, -1.0),
    ))
    return bezel.cut(_fuse_all(tools))


def build_pan():
    """Floor pan + full-width rear lip (no side walls fit)."""
    y_bot = -PANEL_H_MM / 2.0
    parts = [
        Part.makeBox(FLOOR_W_MM, FLOOR_T_MM, FLOOR_D_MM,
                     Vector(-FLOOR_W_MM / 2.0, y_bot, 0.0)),
        Part.makeBox(2 * REAR_LIP_X_MM, REAR_LIP_H_MM + FLOOR_T_MM,
                     REAR_LIP_W_MM,
                     Vector(-REAR_LIP_X_MM, y_bot, REAR_LIP_Z0_MM)),
    ]
    return _fuse_all(parts)


# ==============================================================================
# FIT CHECKS
# ==============================================================================

def check_fits():
    """Asserts the tray actually holds the switch and fits the rack."""
    y_bot = -PANEL_H_MM / 2.0
    sw_x0 = SW_CX_MM - SW_W_MM / 2.0
    sw_x1 = SW_CX_MM + SW_W_MM / 2.0
    win_x0 = SW_CX_MM - WIN_W_MM / 2.0
    win_x1 = SW_CX_MM + WIN_W_MM / 2.0
    lip_l = win_x0 - sw_x0
    lip_r = sw_x1 - win_x1
    lip_b = WIN_Y0_MM - SW_Y0_MM
    protrude = SW_Y0_MM + SW_H_MM - 44.45 / 2.0
    print(f"[Fit] switch {SW_W_MM:.1f}x{SW_H_MM:.2f}x{SW_D_MM:.1f} "
          f"window {WIN_W_MM:.1f}x{WIN_Y1_MM - WIN_Y0_MM:.1f}, "
          f"lips L/R/B {lip_l:.1f}/{lip_r:.1f}/{lip_b:.1f} (top open), "
          f"protrudes {protrude:.1f}mm into upper U (keep it empty!)")
    checks = [
        ("window side lips all around",
         min(lip_l, lip_r) >= LIP_SIDE_MM - 1e-6),
        ("window bottom lip",
         lip_b >= LIP_BOT_MM - 1e-6),
        ("window inside panel",
         win_x0 > -PANEL_W_MM / 2.0 and win_x1 < PANEL_W_MM / 2.0
         and WIN_Y0_MM > -PANEL_H_MM / 2.0
         and WIN_Y1_MM < PANEL_H_MM / 2.0),
        ("window clears rack holes",
         win_x1 < HOLE_DX_MM / 2.0 - RACK_HOLE_D_MM / 2.0
         - RACK_SLOT_EXTRA_MM / 2.0),
        ("floor fits between rails", FLOOR_W_MM < RAIL_CLEAR_MM),
        ("floor covers device + lip",
         SW_Z1_MM < REAR_LIP_Z0_MM
         and REAR_LIP_Z0_MM + REAR_LIP_W_MM < FLOOR_D_MM),
        ("rear play snug (<=3mm, print-verified)",
         REAR_LIP_Z0_MM - SW_Z1_MM <= 3.0),
        ("rear lip clears plug bodies",
         REAR_LIP_H_MM < 5.0),
        ("rack holes inside panel",
         HOLE_DX_MM / 2.0 + RACK_HOLE_D_MM / 2.0
         + RACK_SLOT_EXTRA_MM / 2.0 < PANEL_W_MM / 2.0
         and HOLE_ROW_DY_MM / 2.0 + RACK_HOLE_D_MM / 2.0
         < PANEL_H_MM / 2.0),
        ("slot edge web >= 1.5mm",
         PANEL_W_MM / 2.0 - (HOLE_DX_MM / 2.0 + RACK_HOLE_D_MM / 2.0
                             + RACK_SLOT_EXTRA_MM / 2.0) >= 1.5),
        ("device fits rack depth", FLOOR_D_MM < 250.0),
    ]
    ok = True
    for label, passed in checks:
        print(f"[{'OK' if passed else 'FAIL'}] Fit: {label}")
        ok = ok and passed
    if not ok:
        raise ValueError("fit checks failed; review params")


# ==============================================================================
# MAIN
# ==============================================================================

def main():
    print("==================================================================")
    print("10in Rack NICGIGA S25-0802TP Switch Tray")
    print("==================================================================")
    check_fits()

    doc_name = "Rack_S25_0802TP_Tray"
    try:
        doc = FreeCAD.getDocument(doc_name)
        for obj in list(doc.Objects):
            try:
                doc.removeObject(obj.Name)
            except Exception:
                pass
    except Exception:
        doc = FreeCAD.newDocument(doc_name)

    bezel = build_bezel()
    pan = build_pan()
    tray = bezel.fuse(pan)

    try:
        n_solids = len(tray.Solids)
    except Exception:
        n_solids = 1
    is_manifold = n_solids == 1
    print(f"[{'OK' if is_manifold else 'FAIL'}] Tray_Plate : "
          f"{'Solid Manifold' if is_manifold else f'{n_solids} solids'} | "
          f"Volume: {tray.Volume / 1000.0:7.2f} cm3")
    if not is_manifold:
        raise ValueError("tray is not one solid; inspect!")

    bb = tray.BoundBox
    print(f"[OK] BBox: {bb.XLength:.1f} x {bb.YLength:.1f} x {bb.ZLength:.1f}mm")
    feat = doc.addObject("Part::Feature", "Tray_Plate")
    feat.Shape = tray
    try:
        if feat.ViewObject is not None:
            feat.ViewObject.ShapeColor = (0.16, 0.16, 0.18)
    except Exception:
        pass  # headless freecadcmd has no ViewObject
    doc.recompute()

    if LIVE_ITERATION:
        print("[Live] Skipping STEP/STL/FCStd writes for fast iteration.")
        print("==================================================================")
        return

    script_dir = _THIS_DIR
    export_dir = os.path.join(script_dir, "exports")
    os.makedirs(export_dir, exist_ok=True)
    fcstd_path = os.path.join(script_dir, "Rack_S25_0802TP_Tray.FCStd")
    doc.saveAs(fcstd_path)
    print(f"\n[Saved] Native FreeCAD Document: {fcstd_path}")

    tray.exportStep(os.path.join(export_dir, "Rack_S25_0802TP_Tray.step"))
    mesh = MeshPart.meshFromShape(
        tray, LinearDeflection=0.1, AngularDeflection=0.35)
    mesh.write(os.path.join(export_dir, "Rack_S25_0802TP_Tray.stl"))
    print(f"[Exported] Production assets updated in: {export_dir}")
    print("==================================================================")


main()
