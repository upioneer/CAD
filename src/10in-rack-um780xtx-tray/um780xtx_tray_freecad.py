#!/usr/bin/env python3
"""
10in Rack 2U Minisforum UM780XTX Tray
Parametric FDM-printable 2U carrier tray holding a UM780XTX mini PC
(130 x 61 x 127mm, spec-derived) without fasteners or adhesive.

Design intent:
* Full tray (floor pan + front fascia + low side walls + rear end
  stops) replaces the deferred fascia-only plate; the tray owns all
  retention.
* PC drops in from the top/rear: front face seats against a windowed
  bezel lip (forward stop), side walls guide it (lateral), low corner
  end stops block slide-out (rearward), gravity + floor hold it
  (vertical).
* Front window exposes the full 130 x 61 face: power switch, USB4-C,
  2x USB-A, audio, reset hole.
* Rear middle fully open (115mm) for exhaust + DP/HDMI/USB4/Oculink/
  dual-LAN/power cabling; side walls extend past the rear to bond with
  the end stops (rigid L-brackets) and channel exhaust rearward.
* Side-wall louvers (7 vertical slots per wall) preserve the XTX's
  side-vent airflow; floor slots feed bottom intake.
* 4x keystone ports (2 per side) cloned from the reference keystone
  frame: 18.3 pitch, 14.7 x 16.3 front openings, funneled cavities,
  open backs. Modules retain on their own spring tabs (any brand,
  any depth, any rear cable); nothing stands behind them.
* 4x rack slots for RackStuds in square-hole front rails (EIA spacing).
* Prints floor-down: all walls vertical, vents are short bridges.
  Supports needed ONLY under the PC window lintel; brim recommended
  for the tall front bezel wall.

Coordinate system: X = width, Y = height, Z = depth (bezel face at
z=0, tray extends +Z rearward). Origin centered on the 2U panel.

Execution:
  In FreeCAD GUI : src/live/live_10in_rack_um780xtx_tray.py (live reload)
  Headless CLI   : freecadcmd um780xtx_tray_freecad.py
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
    _THIS_DIR = r"C:\dev\Projects\CAD\src\10in-rack-um780xtx-tray"
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

# ==============================================================================
# PARAMETRIC SPECIFICATIONS (Millimeters)
# ==============================================================================
# 10in rack 2U plate (EIA widths; hole centers per NavePoint/Project Mini Rack)
PANEL_W_MM           = 253.0     # front flange width (254 nominal - clearance)
PANEL_H_MM           = 88.1      # 2U 88.9 - 0.8 vertical clearance
FACE_T_MM            = 4.0       # bezel plate thickness
RAIL_CLEAR_MM        = 222.0     # clear width between rails; tray must fit
HOLE_DX_MM           = 236.5     # horizontal hole-center spacing
HOLE_DY_MM           = 76.20     # top-most and bottom-most EIA-310 holes of 2U (3.00 in)
RACK_HOLE_D_MM       = 8.0       # RackStud shaft clearance + FDM tolerance
RACK_SLOT_EXTRA_MM   = 4.0       # lateral slot length beyond round (wiggle)
CORNER_R_MM          = 3.0       # bezel corner radius (common 10in language)

# UM780XTX mini PC (spec-derived 130 x 61 x 127; verify with calipers
# before a production run, especially the window fit)
PC_W_MM              = 130.0
PC_H_MM              = 61.0
PC_D_MM              = 127.0
PC_CX_MM             = 0.0       # lateral placement (centered)

# Tray fit
POCKET_CLR_MM        = 0.5       # per-side pocket clearance (FDM)
WALL_T_MM            = 2.5       # side wall thickness
FLOOR_T_MM           = 4.0       # floor pan thickness
FLOOR_W_MM           = 220.0     # floor width (fits between rails)
FLOOR_D_MM           = 150.0     # floor depth (PC + stop rib + tail)
LIP_MM               = 3.0       # bezel lip overlap over the PC face
SIDE_WALL_H_MM       = 25.0      # side wall height above floor (low vents)
STOP_H_MM            = 6.0       # rear end-stop height above floor (low:
                                 # clears rear ports, catches PC bottom edge)
STOP_W_MM            = 8.0       # end-stop thickness (Z; deep bearing)
STOP_END_W_MM        = 8.0       # end-stop width (X) at each pocket end;
                                 # middle stays fully open for exhaust
STOP_GAP_MM          = 1.0       # PC rear to stop gap
WALL_Z1_MM           = 140.0     # side wall rear end (overlaps the stops for
                                 # a fused L-bracket; channels exhaust rearward)

# Floor vent slots under the PC footprint (bottom intake airflow)
VENT_N               = 4
VENT_W_MM            = 8.0
VENT_Z0_MM           = 14.0
VENT_Z1_MM           = 122.0
VENT_X_MM            = (-48.0, -16.0, 16.0, 48.0)

# Side-wall ventilation louvers (XTX vents through its sides; vertical
# slots keep every bridge under 8mm for support-free floor-down printing)
WALL_VENT_N          = 7
WALL_VENT_W_MM       = 7.0       # slot width along Z
WALL_VENT_H_MM       = 15.0      # slot height
WALL_VENT_Y_OFF_MM   = 5.0       # slot bottom above floor top
WALL_VENT_Z0_MM      = 20.0      # first slot front edge
WALL_VENT_Z1_MM      = 112.0     # last slot rear edge

# Keystone frames: 2 ports per side, cloned from the reference keystone
# frame (project_details/assets/frame_12pos_16x145.stl): 18.3 pitch, 14.7
# openings, funneled cavities, open backs. Modules retain on their own
# spring tabs; nothing stands behind them (any depth, any cable).
# ONE documented deviation: the front bore runs 1.5mm deep (vs 0.5
# molded) so FDM holds the tab lip; ramp slopes are unchanged.
KEY_WIN_W_MM         = 14.7      # blueprint front opening width
KEY_WIN_H_MM         = 16.3      # blueprint front opening height
KEY_WIN_OFF_MM       = 1.6       # blueprint opening center above pocket ctr
KEY_CAV_W_MM         = 14.7      # blueprint cavity width (constant)
KEY_CAV_Y0_MM        = -11.75    # blueprint cavity bottom (rel pocket ctr)
KEY_CAV_Y1_MM        = 11.75     # blueprint cavity top (rel pocket ctr)
KEY_BACK_Y0_MM       = -9.75     # blueprint back opening (rel pocket ctr)
KEY_BACK_Y1_MM       = 9.75
KEY_FACE_D_MM        = 1.5       # straight front bore depth (see deviation)
KEY_CAV_Z1_MM        = 9.4       # funnel/cavity end
KEY_PITCH_MM         = 18.3      # blueprint port pitch
KEY_WEB_MM           = 3.6       # blueprint interior web
KEY_FRM_Z1_MM        = 12.0      # cheek depth (open behind it)
KEY_SIDE_X0_MM       = 68.0      # cheek inner edge (= PC wall outer)
KEY_MOD_W_MM         = 14.5      # standard module face (VCE couplers)
KEY_MOD_H_MM         = 16.0
# Funnel stations (z, yBottom, yTop) rel pocket center: blueprint ramp
# slopes (bottom 5.2/4.9, top 2.0/2.0) shifted +1.0 with the deeper face.
KEY_FUNNEL = ((1.5, -6.55, 9.75),
              (2.4, -7.51, 9.75),
              (4.4, -9.63, 11.75),
              (6.4, -11.75, 11.75),
              (9.4, -11.75, 11.75))

# Derived pocket geometry
PC_Y0_MM = -PANEL_H_MM / 2.0 + FLOOR_T_MM          # PC bottom = floor top
PC_CY_MM = PC_Y0_MM + PC_H_MM / 2.0                # PC vertical center
POCK_HALF_MM = PC_W_MM / 2.0 + POCKET_CLR_MM
WIN_W_MM = PC_W_MM - 2 * LIP_MM                    # window smaller (lip)
WIN_H_MM = PC_H_MM - 2 * LIP_MM                    # keeps full face access
PC_Z0_MM = FACE_T_MM                               # PC face flush at bezel back
PC_Z1_MM = PC_Z0_MM + PC_D_MM
STOP_Z0_MM = PC_Z1_MM + STOP_GAP_MM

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


def keystone_layout():
    """Pocket centers + cheek bounds per side (mirrored).

    Per side: solid cheek block with two funneled pocket voids at the
    blueprint 18.3 pitch. Returns [{x0, x1, y0, y1, pockets: [cA, cB],
    cy}], all in CAD coords. Single source of truth for builders,
    voids, and fit checks (preview.py mirrors this math).
    """
    cy = PC_CY_MM
    y0 = cy - (KEY_CAV_Y1_MM + WALL_T_MM)
    y1 = cy + (KEY_CAV_Y1_MM + WALL_T_MM)
    x1w = KEY_SIDE_X0_MM + 2 * WALL_T_MM + 2 * KEY_WIN_W_MM + KEY_WEB_MM
    sides = []
    for sx in (-1.0, 1.0):
        lo, hi = (-x1w, -KEY_SIDE_X0_MM) if sx < 0 \
            else (KEY_SIDE_X0_MM, x1w)
        cA = lo + WALL_T_MM + KEY_WIN_W_MM / 2.0
        sides.append({"x0": lo, "x1": hi, "y0": y0, "y1": y1,
                      "pockets": [cA, cA + KEY_PITCH_MM], "cy": cy})
    return sides


# ==============================================================================
# TRAY BUILDERS
# ==============================================================================

def build_bezel():
    """Front flange with rack slots and the PC face window."""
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
            cy = sy * HOLE_DY_MM / 2.0
            bar = Part.makeBox(
                2 * a, 2 * r, FACE_T_MM + 2.0, Vector(cx - a, cy - r, -1.0))
            c1 = Part.makeCylinder(
                r, FACE_T_MM + 2.0, Vector(cx - a, cy, -1.0), Vector(0, 0, 1))
            c2 = Part.makeCylinder(
                r, FACE_T_MM + 2.0, Vector(cx + a, cy, -1.0), Vector(0, 0, 1))
            tools.append(bar.fuse(c1).fuse(c2))
    tools.append(Part.makeBox(
        WIN_W_MM, WIN_H_MM, FACE_T_MM + 2.0,
        Vector(PC_CX_MM - WIN_W_MM / 2.0, PC_CY_MM - WIN_H_MM / 2.0, -1.0),
    ))
    return bezel.cut(_fuse_all(tools))


def build_pan():
    """Floor pan with vent slots, side walls, rear stop rib, gussets."""
    y_bot = -PANEL_H_MM / 2.0
    y_flr = y_bot + FLOOR_T_MM
    parts = [
        # floor (embedded 4mm into the bezel for a solid fuse bond)
        Part.makeBox(FLOOR_W_MM, FLOOR_T_MM, FLOOR_D_MM,
                     Vector(-FLOOR_W_MM / 2.0, y_bot, 0.0)),
        # side walls (embedded into bezel + floor)
        Part.makeBox(WALL_T_MM, SIDE_WALL_H_MM + FLOOR_T_MM, WALL_Z1_MM,
                     Vector(PC_CX_MM + POCK_HALF_MM, y_bot, 0.0)),
        Part.makeBox(WALL_T_MM, SIDE_WALL_H_MM + FLOOR_T_MM, WALL_Z1_MM,
                     Vector(PC_CX_MM - POCK_HALF_MM - WALL_T_MM, y_bot, 0.0)),
        # rear end stops (low corner blocks; middle open for exhaust)
        Part.makeBox(STOP_END_W_MM, STOP_H_MM + FLOOR_T_MM, STOP_W_MM,
                     Vector(PC_CX_MM + POCK_HALF_MM - STOP_END_W_MM,
                            y_bot, STOP_Z0_MM)),
        Part.makeBox(STOP_END_W_MM, STOP_H_MM + FLOOR_T_MM, STOP_W_MM,
                     Vector(PC_CX_MM - POCK_HALF_MM, y_bot, STOP_Z0_MM)),
    ]
    pan = _fuse_all(parts)

    tools = []
    for vx in VENT_X_MM:
        tools.append(Part.makeBox(
            VENT_W_MM, FLOOR_T_MM + 2.0, VENT_Z1_MM - VENT_Z0_MM,
            Vector(PC_CX_MM + vx - VENT_W_MM / 2.0, y_bot - 1.0, VENT_Z0_MM),
        ))
    # side-wall louver slots (both walls, support-free short bridges)
    pitch = (WALL_VENT_Z1_MM - WALL_VENT_Z0_MM - WALL_VENT_W_MM) \
        / (WALL_VENT_N - 1)
    for wx0 in (PC_CX_MM + POCK_HALF_MM,
                PC_CX_MM - POCK_HALF_MM - WALL_T_MM):
        for i in range(WALL_VENT_N):
            zc = WALL_VENT_Z0_MM + WALL_VENT_W_MM / 2.0 + i * pitch
            tools.append(Part.makeBox(
                WALL_T_MM + 2.0, WALL_VENT_H_MM, WALL_VENT_W_MM,
                Vector(wx0 - 1.0, y_flr + WALL_VENT_Y_OFF_MM,
                       zc - WALL_VENT_W_MM / 2.0),
            ))
    return pan.cut(_fuse_all(tools))


def build_keystones():
    """Side cheek blocks + support fins; pocket voids cut at assembly."""
    y_bot = -PANEL_H_MM / 2.0
    parts = []
    for s in keystone_layout():
        parts.append(Part.makeBox(
            s["x1"] - s["x0"], s["y1"] - s["y0"], KEY_FRM_Z1_MM,
            Vector(s["x0"], s["y0"], 0.0)))
        cA, cB = s["pockets"]
        for fx0, fx1 in ((s["x0"], s["x0"] + WALL_T_MM),
                         ((cA + cB) / 2.0 - WALL_T_MM / 2.0,
                          (cA + cB) / 2.0 + WALL_T_MM / 2.0),
                         (s["x1"] - WALL_T_MM, s["x1"])):
            parts.append(Part.makeBox(
                fx1 - fx0, s["y0"] + 1.0 - y_bot, KEY_FRM_Z1_MM,
                Vector(fx0, y_bot, 0.0)))
    return _fuse_all(parts)


def _funnel_loft(cx, cy):
    """Ruled loft through the blueprint funnel stations (or stepped
    fallback boxes if the loft fails). Returns solid(s) to fuse."""
    hw = KEY_CAV_W_MM / 2.0
    wires = []
    for z, ya, yb in KEY_FUNNEL:
        pts = [Vector(cx - hw, cy + ya, z), Vector(cx + hw, cy + ya, z),
               Vector(cx + hw, cy + yb, z), Vector(cx - hw, cy + yb, z),
               Vector(cx - hw, cy + ya, z)]
        wires.append(Part.makePolygon(pts))
    try:
        loft = Part.makeLoft(wires, True, True)
        if loft.Volume < 1.0:
            raise ValueError("degenerate loft")
        return [loft]
    except Exception as err:
        print(f"[!] Warning: funnel loft failed ({err}); stepped fallback")
        boxes, prev = [], None
        for z, ya, yb in KEY_FUNNEL:
            cur = (z, cy + ya, cy + yb)
            if prev is not None:
                z0 = prev[0]
                boxes.append(Part.makeBox(
                    2 * hw, max(cur[2], prev[2]) - min(cur[1], prev[1]),
                    z - z0 + 0.1,
                    Vector(cx - hw, min(cur[1], prev[1]), z0)))
            prev = cur
        return boxes


def build_keystone_voids():
    """Front bore + funnel loft + back bore per pocket (open rear)."""
    tools = []
    for s in keystone_layout():
        for cx in s["pockets"]:
            wy0 = s["cy"] - KEY_WIN_H_MM / 2.0 + KEY_WIN_OFF_MM
            tools.append(Part.makeBox(  # front bore (tab lip depth)
                KEY_WIN_W_MM, KEY_WIN_H_MM, KEY_FACE_D_MM + 1.0 + 0.1,
                Vector(cx - KEY_WIN_W_MM / 2.0, wy0, -1.0)))
            tools.extend(_funnel_loft(cx, s["cy"]))
            tools.append(Part.makeBox(  # back bore (open at rear)
                KEY_CAV_W_MM, KEY_BACK_Y1_MM - KEY_BACK_Y0_MM,
                KEY_FRM_Z1_MM - KEY_CAV_Z1_MM + 1.2,
                Vector(cx - KEY_CAV_W_MM / 2.0, s["cy"] + KEY_BACK_Y0_MM,
                       KEY_CAV_Z1_MM - 0.1)))
    return _fuse_all(tools)


# ==============================================================================
# FIT CHECKS
# ==============================================================================

def check_fits():
    """Asserts the tray actually holds the PC and fits the rack."""
    y_bot = -PANEL_H_MM / 2.0
    y_flr = y_bot + FLOOR_T_MM
    pc_x0, pc_x1 = PC_CX_MM - PC_W_MM / 2.0, PC_CX_MM + PC_W_MM / 2.0
    win_x0 = PC_CX_MM - WIN_W_MM / 2.0
    win_x1 = PC_CX_MM + WIN_W_MM / 2.0
    win_y0 = PC_CY_MM - WIN_H_MM / 2.0
    win_y1 = PC_CY_MM + WIN_H_MM / 2.0
    lip_l = win_x0 - pc_x0
    lip_r = pc_x1 - win_x1
    lip_b = win_y0 - PC_Y0_MM
    lip_t = (PC_Y0_MM + PC_H_MM) - win_y1
    # Exhaust opening between rear end stops (full rear face minus stops).
    exhaust_open = 2 * (POCK_HALF_MM - STOP_END_W_MM)
    klay = keystone_layout()
    key_wins = [(cx, s["cy"]) for s in klay for cx in s["pockets"]]
    print(f"[Fit] PC {PC_W_MM:.0f}x{PC_H_MM:.0f}x{PC_D_MM:.0f} "
          f"window {WIN_W_MM:.0f}x{WIN_H_MM:.0f} at y={PC_CY_MM:.2f}, "
          f"lips L/R/B/T {lip_l:.1f}/{lip_r:.1f}/{lip_b:.1f}/{lip_t:.1f}")
    print(f"[Fit] keystones {[round(cx, 1) for cx, cy in key_wins]} "
          f"win {KEY_WIN_W_MM:.1f}x{KEY_WIN_H_MM:.1f}, "
          f"exhaust open {exhaust_open:.0f}mm")
    checks = [
        ("pocket clears PC",
         POCK_HALF_MM * 2 > PC_W_MM),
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
        ("pan inside 2U height",
         y_flr + SIDE_WALL_H_MM < PANEL_H_MM / 2.0
         and PC_Y0_MM + PC_H_MM < PANEL_H_MM / 2.0),
        ("rack holes inside panel",
         HOLE_DX_MM / 2.0 + RACK_HOLE_D_MM / 2.0
         + RACK_SLOT_EXTRA_MM / 2.0 < PANEL_W_MM / 2.0
         and HOLE_DY_MM / 2.0 + RACK_HOLE_D_MM / 2.0 < PANEL_H_MM / 2.0),
        ("slot edge web >= 1.5mm horiz & >= 1.2mm vert",
         PANEL_W_MM / 2.0 - (HOLE_DX_MM / 2.0 + RACK_HOLE_D_MM / 2.0
                             + RACK_SLOT_EXTRA_MM / 2.0) >= 1.5
         and PANEL_H_MM / 2.0 - (HOLE_DY_MM / 2.0 + RACK_HOLE_D_MM / 2.0) >= 1.2),
        ("PC rear before stops", PC_Z1_MM < STOP_Z0_MM),
        ("stops on floor", STOP_Z0_MM + STOP_W_MM < FLOOR_D_MM),
        ("walls bonded to stops", WALL_Z1_MM >= STOP_Z0_MM + STOP_W_MM - 4.0),
        ("exhaust path open >= 100mm", exhaust_open >= 100.0),
        ("vents inside floor",
         all(abs(PC_CX_MM + vx) + VENT_W_MM / 2.0 < FLOOR_W_MM / 2.0
             for vx in VENT_X_MM)
         and VENT_Z0_MM > FACE_T_MM and VENT_Z1_MM < FLOOR_D_MM),
        ("vents under PC",
         all(pc_x0 < PC_CX_MM + vx - VENT_W_MM / 2.0
             and PC_CX_MM + vx + VENT_W_MM / 2.0 < pc_x1
             for vx in VENT_X_MM)
         and VENT_Z0_MM > PC_Z0_MM and VENT_Z1_MM < PC_Z1_MM),
        ("wall louvers inside walls",
         WALL_VENT_Z0_MM > FACE_T_MM
         and WALL_VENT_Z1_MM < WALL_Z1_MM
         and WALL_VENT_Y_OFF_MM > 0.0
         and WALL_VENT_Y_OFF_MM + WALL_VENT_H_MM < SIDE_WALL_H_MM),
        ("louver webs printable",
         (WALL_VENT_Z1_MM - WALL_VENT_Z0_MM - WALL_VENT_W_MM)
         / (WALL_VENT_N - 1) - WALL_VENT_W_MM >= 2.0),
        ("keystone windows inside panel",
         all(abs(cx) + KEY_WIN_W_MM / 2.0 < PANEL_W_MM / 2.0
             and cy - KEY_WIN_H_MM / 2.0 + KEY_WIN_OFF_MM
             > -PANEL_H_MM / 2.0
             and cy + KEY_WIN_H_MM / 2.0 + KEY_WIN_OFF_MM
             < PANEL_H_MM / 2.0 for cx, cy in key_wins)),
        ("keystone windows clear rack holes",
         all(abs(cx) + KEY_WIN_W_MM / 2.0
             < HOLE_DX_MM / 2.0 - RACK_HOLE_D_MM / 2.0
             - RACK_SLOT_EXTRA_MM / 2.0 for cx, cy in key_wins)),
        ("keystone windows clear PC window",
         all(abs(cx) - KEY_WIN_W_MM / 2.0 > win_x1
             for cx, cy in key_wins)),
        ("keystone pitch matches blueprint",
         all(abs((s["pockets"][1] - s["pockets"][0])
                 - KEY_PITCH_MM) < 1e-6 for s in klay)),
        ("keystone divider web",
         all(s["pockets"][1] - s["pockets"][0] - KEY_CAV_W_MM >= 3.0
             for s in klay)),
        ("PC pocket clears keystones",
         abs(PC_CX_MM) + POCK_HALF_MM < KEY_SIDE_X0_MM),
        ("keystone cheeks on floor",
         all(-FLOOR_W_MM / 2.0 <= s["x0"] and s["x1"] <= FLOOR_W_MM / 2.0
             for s in klay)
         and KEY_FRM_Z1_MM < FLOOR_D_MM),
        ("keystone funnel inside cheeks",
         all(s["x0"] + 1.5 <= min(s["pockets"]) - KEY_CAV_W_MM / 2.0
             and max(s["pockets"]) + KEY_CAV_W_MM / 2.0 <= s["x1"] - 1.5
             for s in klay)),
        ("keystone funnel stations ordered",
         all(b[0] > a[0] for a, b in
             zip(KEY_FUNNEL, KEY_FUNNEL[1:]))),
        ("VCE face fits window",
         KEY_WIN_W_MM - KEY_MOD_W_MM >= 0.1
         and KEY_WIN_H_MM - KEY_MOD_H_MM >= 0.1),
        ("keystone frames stay shallow",
         KEY_FRM_Z1_MM <= 16.0),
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
    print("10in Rack 2U Minisforum UM780XTX Tray")
    print("==================================================================")
    check_fits()

    doc_name = "Rack_2U_UM780XTX_Tray"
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
    housings = build_keystones()
    tray = bezel.fuse(pan).fuse(housings)
    tray = tray.cut(build_keystone_voids())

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
    fcstd_path = os.path.join(script_dir, "Rack_2U_UM780XTX_Tray.FCStd")
    doc.saveAs(fcstd_path)
    print(f"\n[Saved] Native FreeCAD Document: {fcstd_path}")

    tray.exportStep(os.path.join(export_dir, "Rack_2U_UM780XTX_Tray.step"))
    mesh = MeshPart.meshFromShape(
        tray, LinearDeflection=0.1, AngularDeflection=0.35)
    mesh.write(os.path.join(export_dir, "Rack_2U_UM780XTX_Tray.stl"))
    print(f"[Exported] Production assets updated in: {export_dir}")
    print("==================================================================")


main()
