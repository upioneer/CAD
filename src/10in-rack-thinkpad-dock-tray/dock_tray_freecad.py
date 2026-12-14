#!/usr/bin/env python3
"""
10in Rack 1U ThinkPad USB-C Dock Gen 2 Tray
Parametric FDM-printable 1U carrier tray holding a ThinkPad USB-C Dock
Gen 2 / 40AS (171 x 80 x 30.8mm, spec-derived) without fasteners.

Design intent:
* Dock drops in from the top: front edge seats against a windowed
  bezel lip (forward stop), side walls guide it (lateral), a low rear
  lip blocks slide-out while all rear cables (DP/HDMI/USB/Ethernet/
  power) pass over it, gravity + floor hold it (vertical).
* Front window exposes the full 171 x 30.8 edge: power, USB-C,
  USB-A, audio. Side walls stay below the dock top for grab access.
* Floor vent slots under the dock footprint.
* 4x rack slots (2 per side, top+bottom holes of the U) for RackStuds
  in square-hole front rails (EIA spacing).
* Prints floor-down: all walls vertical. Supports needed ONLY under
  the window lintel; brim recommended.

Coordinate system: X = width, Y = height, Z = depth (bezel face at
z=0, tray extends +Z rearward). Origin centered on the 1U panel.

Execution:
  In FreeCAD GUI : src/live/live_10in_rack_thinkpad_dock_tray.py
  Headless CLI   : freecadcmd dock_tray_freecad.py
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
    _THIS_DIR = r"C:\dev\Projects\CAD\src\10in-rack-thinkpad-dock-tray"
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

# ==============================================================================
# PARAMETRIC SPECIFICATIONS (Millimeters)
# ==============================================================================
# 10in rack 1U plate (EIA widths; top+bottom hole rows per 1U convention)
PANEL_W_MM           = 253.0     # front flange width (254 nominal - clearance)
PANEL_H_MM           = 43.65     # 1U 44.45 - 0.8 vertical clearance
FACE_T_MM            = 4.0       # bezel plate thickness
RAIL_CLEAR_MM        = 222.0     # clear width between rails; tray must fit
HOLE_DX_MM           = 236.5     # horizontal hole-center spacing
HOLE_ROW_DY_MM       = 31.75     # vertical row spread: EIA 3-hole pattern has
                                 # holes at U-center +/-15.875 and 0; 1U gear
                                 # uses top+bottom (middle skipped)
RACK_HOLE_D_MM       = 8.0       # RackStud shaft clearance + FDM tolerance
RACK_SLOT_EXTRA_MM   = 4.0       # lateral slot length beyond round (wiggle)
CORNER_R_MM          = 3.0       # bezel corner radius (common 10in language)

# ThinkPad USB-C Dock Gen 2 / 40AS (spec-derived 171 x 80 x 30.8;
# verify with calipers before a production run)
DOCK_W_MM            = 171.0
DOCK_H_MM            = 30.8
DOCK_D_MM            = 80.0
DOCK_CX_MM           = 0.0       # lateral placement (centered)

# Tray fit
POCKET_CLR_MM        = 0.5       # per-side pocket clearance (FDM)
WALL_T_MM            = 2.5       # side wall thickness
FLOOR_T_MM           = 3.0       # floor pan thickness (3mm + gussets carry
                                 # the 325g cantilever; saves ~22cm3 vs 4mm)
FLOOR_W_MM           = 220.0     # floor width (fits between rails)
FLOOR_D_MM           = 95.0      # floor depth (dock + lip + 2.5 tail)
LIP_MM               = 3.0       # bezel lip overlap over the dock face
SIDE_WALL_H_MM       = 20.0      # side wall height above floor (below dock top)
REAR_LIP_H_MM        = 4.0       # rear lip height above floor: below the
                                 # lowest plug bodies, still catches the dock
REAR_LIP_W_MM        = 6.0       # rear lip thickness (Z)
REAR_LIP_Z0_MM       = 86.5      # rear lip front (2.5mm play, print-verified)
# Rear-lip notches for the video ports: gaps in the lip so low-sitting
# plug shells can never foul it. Measured facing the dock REAR, from
# YOUR left edge to each port center, in mm. DP2 stacks above HDMI
# (owner-confirmed), so it clears the 4mm lip by height: no notch.
NOTCH_D_MM           = (59.0, 83.0)  # DP1, HDMI
NOTCH_W_MM           = 20.0      # notch width (16 plug shell + 2x2 clear)
NOTCH_MERGE_MM       = 8.0       # adjacent notches merge when the web
                                 # between them is narrower than this
REAR_PORT_MIN_Y_MM   = 5.0       # ASSUMED lowest rear plug-body height above
                                 # the dock bottom (connector edge distance).
                                 # The lip must stay below this or low plugs
                                 # (USB-A, RJ45, barrel) foul it. If a real
                                 # plug proves lower, send the rear port map
                                 # and the lip gets notched instead.
WALL_Z1_MM           = 94.0      # side wall rear end (past the rear lip)

# Floor vent slots under the dock footprint
VENT_X_MM            = (-50.0, 0.0, 50.0)
VENT_W_MM            = 6.0
VENT_Z0_MM           = 12.0
VENT_Z1_MM           = 72.0

# Bezel-to-floor gussets (45-degree stiffeners, out of dock footprint)
GUS_X0_MM            = 95.0
GUS_W_MM             = 10.0
GUS_H_MM             = 20.0
GUS_D_MM             = 20.0

# Derived pocket geometry
DOCK_Y0_MM = -PANEL_H_MM / 2.0 + FLOOR_T_MM        # dock bottom = floor top
DOCK_CY_MM = DOCK_Y0_MM + DOCK_H_MM / 2.0          # dock vertical center
POCK_HALF_MM = DOCK_W_MM / 2.0 + POCKET_CLR_MM
WIN_W_MM = DOCK_W_MM - 2 * LIP_MM                  # window smaller (lip)
WIN_H_MM = DOCK_H_MM - 2 * LIP_MM                  # keeps full edge access
DOCK_Z0_MM = FACE_T_MM                             # dock face flush at bezel back
DOCK_Z1_MM = DOCK_Z0_MM + DOCK_D_MM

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


def notch_segments():
    """Rear-lip solid segments between the video-port notches.

    Measured-from-user-left depths convert to CAD X: facing the dock
    rear (looking from +Z), the user's left is CAD -X, so
    x = DOCK_CX - DOCK_W/2 + d. Returns [(x0, x1), ...] plus the lip
    half-span. Raises before any geometry when unmeasured.
    """
    half = POCK_HALF_MM + WALL_T_MM
    span = (DOCK_CX_MM - half, DOCK_CX_MM + half)
    if any(v is None for v in NOTCH_D_MM):
        if LIVE_ITERATION:
            print("[Live] NOTCH_D_MM unmeasured: showing SOLID lip; "
                  "production export stays blocked until measured.")
            return [span], span
        raise ValueError("measure the rear ports first: set NOTCH_D_MM "
                         "(port depths from your-left facing the rear)")
    raw = sorted((DOCK_CX_MM - DOCK_W_MM / 2.0 + d - NOTCH_W_MM / 2.0,
                    DOCK_CX_MM - DOCK_W_MM / 2.0 + d + NOTCH_W_MM / 2.0)
                   for d in NOTCH_D_MM)
    cuts = []
    for lo, hi in raw:
        if cuts and lo - cuts[-1][1] < NOTCH_MERGE_MM:
            cuts[-1][1] = max(cuts[-1][1], hi)
        else:
            cuts.append([lo, hi])
    segs, cursor = [], span[0]
    for lo, hi in cuts:
        if lo - cursor >= 0.5:
            segs.append((cursor, lo))
        cursor = max(cursor, hi)
    if span[1] - cursor >= 0.5:
        segs.append((cursor, span[1]))
    return segs, span


# ==============================================================================
# TRAY BUILDERS
# ==============================================================================

def build_bezel():
    """Front flange with rack slots and the dock face window."""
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
        WIN_W_MM, WIN_H_MM, FACE_T_MM + 2.0,
        Vector(DOCK_CX_MM - WIN_W_MM / 2.0, DOCK_CY_MM - WIN_H_MM / 2.0, -1.0),
    ))
    return bezel.cut(_fuse_all(tools))


def build_pan():
    """Floor pan with vent slots, side walls, rear lip, gussets."""
    y_bot = -PANEL_H_MM / 2.0
    y_flr = y_bot + FLOOR_T_MM
    parts = [
        Part.makeBox(FLOOR_W_MM, FLOOR_T_MM, FLOOR_D_MM,
                     Vector(-FLOOR_W_MM / 2.0, y_bot, 0.0)),
        Part.makeBox(WALL_T_MM, SIDE_WALL_H_MM + FLOOR_T_MM, WALL_Z1_MM,
                     Vector(DOCK_CX_MM + POCK_HALF_MM, y_bot, 0.0)),
        Part.makeBox(WALL_T_MM, SIDE_WALL_H_MM + FLOOR_T_MM, WALL_Z1_MM,
                     Vector(DOCK_CX_MM - POCK_HALF_MM - WALL_T_MM, y_bot, 0.0)),
    ]
    # rear lip as segments between the video-port notches (cables pass
    # over it, low plug shells pass through the notches)
    for sx0, sx1 in notch_segments()[0]:
        parts.append(Part.makeBox(
            sx1 - sx0, REAR_LIP_H_MM + FLOOR_T_MM, REAR_LIP_W_MM,
            Vector(sx0, y_bot, REAR_LIP_Z0_MM)))
    for sx in (-1.0, 1.0):
        gx0 = sx * GUS_X0_MM if sx > 0 else sx * GUS_X0_MM - GUS_W_MM
        tri = [Vector(gx0, y_flr, FACE_T_MM),
               Vector(gx0, y_flr, FACE_T_MM + GUS_D_MM),
               Vector(gx0, y_flr + GUS_H_MM, FACE_T_MM),
               Vector(gx0, y_flr, FACE_T_MM)]
        gusset = Part.Face(Part.makePolygon(tri)).extrude(
            Vector(GUS_W_MM, 0, 0))
        parts.append(gusset)
    pan = _fuse_all(parts)

    tools = []
    for vx in VENT_X_MM:
        tools.append(Part.makeBox(
            VENT_W_MM, FLOOR_T_MM + 2.0, VENT_Z1_MM - VENT_Z0_MM,
            Vector(DOCK_CX_MM + vx - VENT_W_MM / 2.0, y_bot - 1.0, VENT_Z0_MM),
        ))
    return pan.cut(_fuse_all(tools))


# ==============================================================================
# FIT CHECKS
# ==============================================================================

def check_fits():
    """Asserts the tray actually holds the dock and fits the rack."""
    y_bot = -PANEL_H_MM / 2.0
    y_flr = y_bot + FLOOR_T_MM
    dk_x0 = DOCK_CX_MM - DOCK_W_MM / 2.0
    dk_x1 = DOCK_CX_MM + DOCK_W_MM / 2.0
    win_x0 = DOCK_CX_MM - WIN_W_MM / 2.0
    win_x1 = DOCK_CX_MM + WIN_W_MM / 2.0
    win_y0 = DOCK_CY_MM - WIN_H_MM / 2.0
    win_y1 = DOCK_CY_MM + WIN_H_MM / 2.0
    lip_l = win_x0 - dk_x0
    lip_r = dk_x1 - win_x1
    lip_b = win_y0 - DOCK_Y0_MM
    lip_t = (DOCK_Y0_MM + DOCK_H_MM) - win_y1
    print(f"[Fit] dock {DOCK_W_MM:.0f}x{DOCK_H_MM:.1f}x{DOCK_D_MM:.0f} "
          f"window {WIN_W_MM:.0f}x{WIN_H_MM:.1f} at y={DOCK_CY_MM:.2f}, "
          f"lips L/R/B/T {lip_l:.1f}/{lip_r:.1f}/{lip_b:.1f}/{lip_t:.1f}")
    measured = all(v is not None for v in NOTCH_D_MM)
    if not measured and not LIVE_ITERATION:
        print("[FAIL] Fit: notch positions measured (set NOTCH_D_MM first)")
        raise ValueError("fit checks failed; review params")
    segs, span = notch_segments()
    notch_x = sorted(DOCK_CX_MM - DOCK_W_MM / 2.0 + d
                     for d in NOTCH_D_MM) if measured else []
    lip_kept = sum(b - a for a, b in segs)
    inner_webs = [b - a for a, b in segs[1:-1]] if len(segs) > 2 else []
    pock_r = DOCK_CX_MM + POCK_HALF_MM + WALL_T_MM
    pock_l = DOCK_CX_MM - POCK_HALF_MM - WALL_T_MM
    if measured:
        print(f"[Fit] notches d={NOTCH_D_MM} -> CAD x="
              f"{[round(x, 1) for x in notch_x]}, lip kept {lip_kept:.0f}mm")
    checks = [
        ("pocket clears dock", POCK_HALF_MM * 2 > DOCK_W_MM),
        ("clearance >= 0.25/side", POCKET_CLR_MM >= 0.25),
        ("window lip all around",
         min(lip_l, lip_r, lip_b, lip_t) >= LIP_MM - 1e-6),
        ("window inside panel",
         win_x0 > -PANEL_W_MM / 2.0 and win_x1 < PANEL_W_MM / 2.0
         and win_y0 > -PANEL_H_MM / 2.0 and win_y1 < PANEL_H_MM / 2.0),
        ("window clears rack holes",
         win_x1 < HOLE_DX_MM / 2.0 - RACK_HOLE_D_MM / 2.0
         - RACK_SLOT_EXTRA_MM / 2.0),
        ("floor fits between rails", FLOOR_W_MM < RAIL_CLEAR_MM),
        ("pan inside 1U height",
         y_flr + SIDE_WALL_H_MM < PANEL_H_MM / 2.0
         and DOCK_Y0_MM + DOCK_H_MM < PANEL_H_MM / 2.0),
        ("walls below dock top",
         y_flr + SIDE_WALL_H_MM < DOCK_Y0_MM + DOCK_H_MM),
        ("rack holes inside panel",
         HOLE_DX_MM / 2.0 + RACK_HOLE_D_MM / 2.0
         + RACK_SLOT_EXTRA_MM / 2.0 < PANEL_W_MM / 2.0
         and HOLE_ROW_DY_MM / 2.0 + RACK_HOLE_D_MM / 2.0 < PANEL_H_MM / 2.0),
        ("slot edge web >= 1.5mm",
         PANEL_W_MM / 2.0 - (HOLE_DX_MM / 2.0 + RACK_HOLE_D_MM / 2.0
                             + RACK_SLOT_EXTRA_MM / 2.0) >= 1.5),
        ("dock rear before rear lip", DOCK_Z1_MM < REAR_LIP_Z0_MM),
        ("rear play snug (<=3mm, print-verified)",
         REAR_LIP_Z0_MM - DOCK_Z1_MM <= 3.0),
        ("rear lip on floor",
         REAR_LIP_Z0_MM + REAR_LIP_W_MM < FLOOR_D_MM),
        ("rear lip clears plug bodies",
         REAR_LIP_H_MM < REAR_PORT_MIN_Y_MM),
        ("walls past rear lip",
         WALL_Z1_MM > REAR_LIP_Z0_MM + REAR_LIP_W_MM),
        ("vents inside floor",
         all(abs(DOCK_CX_MM + vx) + VENT_W_MM / 2.0 < FLOOR_W_MM / 2.0
             for vx in VENT_X_MM)
         and VENT_Z0_MM > FACE_T_MM and VENT_Z1_MM < FLOOR_D_MM),
        ("vents under dock",
         all(dk_x0 < DOCK_CX_MM + vx - VENT_W_MM / 2.0
             and DOCK_CX_MM + vx + VENT_W_MM / 2.0 < dk_x1
             for vx in VENT_X_MM)
         and VENT_Z0_MM > DOCK_Z0_MM and VENT_Z1_MM < DOCK_Z1_MM),
        ("gussets clear pocket",
         pock_r < GUS_X0_MM and pock_l > -GUS_X0_MM),
        ("gussets on floor",
         GUS_X0_MM + GUS_W_MM < FLOOR_W_MM / 2.0),
    ]
    if measured:
        checks.extend([
            ("notch positions measured", True),
            ("notches inside lip span",
             all(span[0] <= x - NOTCH_W_MM / 2.0
                 and x + NOTCH_W_MM / 2.0 <= span[1] for x in notch_x)),
            ("notches distinct (no overlap)",
             min(b - a for a, b in zip(notch_x, notch_x[1:])) > NOTCH_W_MM),
            ("lip retains dock", lip_kept >= 60.0),
            ("no fragile lip webs",
             all(w >= NOTCH_MERGE_MM for w in inner_webs)),
        ])
    elif LIVE_ITERATION:
        print("[Live] notch checks skipped (NOTCH_D_MM unmeasured).")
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
    print("10in Rack 1U ThinkPad USB-C Dock Gen 2 Tray")
    print("==================================================================")
    check_fits()

    doc_name = "Rack_1U_ThinkPadDock_Tray"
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
    fcstd_path = os.path.join(script_dir, "Rack_1U_ThinkPadDock_Tray.FCStd")
    doc.saveAs(fcstd_path)
    print(f"\n[Saved] Native FreeCAD Document: {fcstd_path}")

    tray.exportStep(os.path.join(export_dir, "Rack_1U_ThinkPadDock_Tray.step"))
    mesh = MeshPart.meshFromShape(
        tray, LinearDeflection=0.1, AngularDeflection=0.35)
    mesh.write(os.path.join(export_dir, "Rack_1U_ThinkPadDock_Tray.stl"))
    print(f"[Exported] Production assets updated in: {export_dir}")
    print("==================================================================")


main()
