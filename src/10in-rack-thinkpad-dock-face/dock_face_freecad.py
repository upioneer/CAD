#!/usr/bin/env python3
"""
10in Rack 1U ThinkPad USB-C Dock Gen 2 Faceplate
Parametric FDM-printable flat 1U faceplate with a window for the dock's
front edge (171 x 30.8mm face, spec-derived). The dock itself rests on
the user's existing shelf/tray behind the plate; the window lip stops
it sliding forward.

Design intent:
* Light/fast alternative to the full dock tray: one flat print, zero
  supports, ~10 minute job.
* DOCK_BASE_Y_MM sets the dock's bottom height (top of your shelf);
  default assumes a 4mm tray floor at the bottom of the U. Measure
  your shelf and adjust before printing.
* 4x rack slots (2 per side, top+bottom holes of the U) for RackStuds
  in square-hole front rails (EIA spacing).
* Prints flat, face-down, no supports.

Coordinate system: X = width, Y = height, Z = depth (plate face at
z=0). Origin centered on the 1U panel.

Execution:
  In FreeCAD GUI : src/live/live_10in_rack_thinkpad_dock_face.py
  Headless CLI   : freecadcmd dock_face_freecad.py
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
    _THIS_DIR = r"C:\dev\Projects\CAD\src\10in-rack-thinkpad-dock-face"
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

# ==============================================================================
# PARAMETRIC SPECIFICATIONS (Millimeters)
# ==============================================================================
PANEL_W_MM           = 253.0     # front flange width (254 nominal - clearance)
PANEL_H_MM           = 43.65     # 1U 44.45 - 0.8 vertical clearance
FACE_T_MM            = 4.0       # plate thickness
HOLE_DX_MM           = 236.5     # horizontal hole-center spacing
HOLE_ROW_DY_MM       = 31.75     # vertical row spread: EIA 3-hole pattern has
                                 # holes at U-center +/-15.875 and 0; 1U gear
                                 # uses top+bottom (middle skipped)
RACK_HOLE_D_MM       = 8.0       # RackStud shaft clearance + FDM tolerance
RACK_SLOT_EXTRA_MM   = 4.0       # lateral slot length beyond round (wiggle)
CORNER_R_MM          = 3.0       # corner radius (common 10in language)

# ThinkPad USB-C Dock Gen 2 / 40AS face (spec-derived; verify fit)
DOCK_W_MM            = 171.0
DOCK_H_MM            = 30.8
DOCK_CX_MM           = 0.0       # lateral placement (centered)
DOCK_BASE_Y_MM       = -17.825   # dock bottom = YOUR shelf top (measure!)
LIP_MM               = 3.0       # window lip overlap over the dock face

WIN_W_MM = DOCK_W_MM - 2 * LIP_MM
WIN_H_MM = DOCK_H_MM - 2 * LIP_MM
WIN_CY_MM = DOCK_BASE_Y_MM + DOCK_H_MM / 2.0

# True during live-watcher iterations; production IO is skipped for speed.
LIVE_ITERATION = os.environ.get("FREECAD_LIVE_ITERATION") == "1"


def _fuse_all(parts):
    solid = parts[0]
    for part in parts[1:]:
        solid = solid.fuse(part)
    return solid


def build_face():
    """Flat flange with rack slots and the dock face window."""
    face = Part.makeBox(
        PANEL_W_MM, PANEL_H_MM, FACE_T_MM,
        Vector(-PANEL_W_MM / 2.0, -PANEL_H_MM / 2.0, 0.0),
    )
    try:
        vert = [e for e in face.Edges
                if abs(e.BoundBox.XLength) < 1e-6
                and abs(e.BoundBox.YLength) < 1e-6]
        face = face.makeFillet(CORNER_R_MM, vert)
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
        WIN_W_MM, WIN_H_MM, FACE_T_MM + 2.0,
        Vector(DOCK_CX_MM - WIN_W_MM / 2.0, WIN_CY_MM - WIN_H_MM / 2.0, -1.0),
    ))
    return face.cut(_fuse_all(tools))


def check_fits():
    """Asserts the window frames the dock face and fits the rack."""
    win_x0 = DOCK_CX_MM - WIN_W_MM / 2.0
    win_x1 = DOCK_CX_MM + WIN_W_MM / 2.0
    win_y0 = WIN_CY_MM - WIN_H_MM / 2.0
    win_y1 = WIN_CY_MM + WIN_H_MM / 2.0
    print(f"[Fit] dock face {DOCK_W_MM:.0f}x{DOCK_H_MM:.1f} "
          f"window {WIN_W_MM:.0f}x{WIN_H_MM:.1f} at y={WIN_CY_MM:.2f}, "
          f"lip {LIP_MM:.1f} all around (dock base y={DOCK_BASE_Y_MM:.2f})")
    checks = [
        ("window lip all around", LIP_MM >= 1.0),
        ("window inside panel",
         win_x0 > -PANEL_W_MM / 2.0 and win_x1 < PANEL_W_MM / 2.0
         and win_y0 > -PANEL_H_MM / 2.0 and win_y1 < PANEL_H_MM / 2.0),
        ("window clears rack holes",
         win_x1 < HOLE_DX_MM / 2.0 - RACK_HOLE_D_MM / 2.0
         - RACK_SLOT_EXTRA_MM / 2.0),
        ("rack holes inside panel",
         HOLE_DX_MM / 2.0 + RACK_HOLE_D_MM / 2.0
         + RACK_SLOT_EXTRA_MM / 2.0 < PANEL_W_MM / 2.0
         and HOLE_ROW_DY_MM / 2.0 + RACK_HOLE_D_MM / 2.0 < PANEL_H_MM / 2.0),
        ("slot edge web >= 1.5mm",
         PANEL_W_MM / 2.0 - (HOLE_DX_MM / 2.0 + RACK_HOLE_D_MM / 2.0
                             + RACK_SLOT_EXTRA_MM / 2.0) >= 1.5),
    ]
    ok = True
    for label, passed in checks:
        print(f"[{'OK' if passed else 'FAIL'}] Fit: {label}")
        ok = ok and passed
    if not ok:
        raise ValueError("fit checks failed; review params")


def main():
    print("==================================================================")
    print("10in Rack 1U ThinkPad USB-C Dock Gen 2 Faceplate")
    print("==================================================================")
    check_fits()

    doc_name = "Rack_1U_ThinkPadDock_Face"
    try:
        doc = FreeCAD.getDocument(doc_name)
        for obj in list(doc.Objects):
            try:
                doc.removeObject(obj.Name)
            except Exception:
                pass
    except Exception:
        doc = FreeCAD.newDocument(doc_name)

    plate = build_face()

    try:
        n_solids = len(plate.Solids)
    except Exception:
        n_solids = 1
    is_manifold = n_solids == 1
    print(f"[{'OK' if is_manifold else 'FAIL'}] Face_Plate : "
          f"{'Solid Manifold' if is_manifold else f'{n_solids} solids'} | "
          f"Volume: {plate.Volume / 1000.0:7.2f} cm3")
    if not is_manifold:
        raise ValueError("plate is not one solid; inspect!")

    bb = plate.BoundBox
    print(f"[OK] BBox: {bb.XLength:.1f} x {bb.YLength:.1f} x {bb.ZLength:.1f}mm")
    feat = doc.addObject("Part::Feature", "Face_Plate")
    feat.Shape = plate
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
    fcstd_path = os.path.join(script_dir, "Rack_1U_ThinkPadDock_Face.FCStd")
    doc.saveAs(fcstd_path)
    print(f"\n[Saved] Native FreeCAD Document: {fcstd_path}")

    plate.exportStep(os.path.join(export_dir, "Rack_1U_ThinkPadDock_Face.step"))
    mesh = MeshPart.meshFromShape(
        plate, LinearDeflection=0.1, AngularDeflection=0.35)
    mesh.write(os.path.join(export_dir, "Rack_1U_ThinkPadDock_Face.stl"))
    print(f"[Exported] Production assets updated in: {export_dir}")
    print("==================================================================")


main()
