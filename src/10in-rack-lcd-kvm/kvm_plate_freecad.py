#!/usr/bin/env python3
"""
10in Rack 2U LCD + JetKVM Mini Console Plate (Rev 2 for 3.5in)
Parametric FDM-printable faceplate pairing 1x USB LCD (3.5in default,
5in via RACK_SCREEN=5.0) with 1x JetKVM Mini (42 x 42 x 22.9mm).

3.5in Rev 2 upgrades (matched to verified 10in-rack-2u-dual-lcd-kvm Rev 3):
* Caliper-measured AIDA64 display (86.24 x 56.14 x 7.80mm landscape) in a
  smooth hook-free 87.60 x 57.50mm pocket (+0.68mm/side loose drop-in).
* Stepped 1.80mm front LCD lip inside rigid 4.00mm plate (zero ear flex,
  100% support-free face down, displays brought 2.20mm forward).
* Option 1 rear retaining clip through-slots in top & bottom LCD walls at
  lcd_mcx +/-26.0mm (8.40 x 3.70mm, Z=10.15..13.85) taking the EXACT SAME
  curved Omega-spring retaining bar (62.70mm span, 2.60mm tenons, 0.50mm preload).
* Widened Z>=2.60mm USB-C cable notches: 34.0mm wide top/bottom, 40.0mm tall
  outer LCD wall, and 45-deg chamfered 40.0mm divider wall window preserving
  an 8.10mm solid rear beam on the Mini wall.
* JetKVM Mini pocket widened gently +0.10mm/side to 43.00 x 43.00mm (strictly
  >= prior size everywhere, same 34.0mm window, bilateral button slots,
  flip-mountable).
* 5.0in variant stays completely unchanged.

Execution:
  In FreeCAD GUI : src/live/live_10in_rack_lcd_kvm.py (live reload)
  Headless CLI   : freecadcmd kvm_plate_freecad.py
                   $env:RACK_SCREEN="5.0"; freecadcmd kvm_plate_freecad.py
"""

import math
import os
import sys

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
    import Draft
    HAVE_DRAFT = True
except ImportError:
    HAVE_DRAFT = False

try:
    _THIS_DIR = os.path.dirname(os.path.abspath(__file__))
except Exception:
    _THIS_DIR = r"C:\dev\Projects\CAD\src\10in-rack-lcd-kvm"
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

# ==============================================================================
# PARAMETRIC SPECIFICATIONS (Millimeters)
# ==============================================================================

SCREEN = os.environ.get("RACK_SCREEN", "3.5")
if SCREEN not in ("3.5", "5.0"):
    print(f"[!] Unknown RACK_SCREEN={SCREEN!r}; falling back to 3.5")
    SCREEN = "3.5"

IS_35 = (SCREEN == "3.5")

LCD_SPECS = {
    "3.5": {"mod_w": 86.24, "mod_h": 56.14, "mod_t": 7.80,
            "act_w": 74.0, "act_h": 49.0,
            "bez_l": 2.8, "bez_r": 8.7, "bez_t": 3.0, "bez_b": 3.0,
            "win_max_w": 81.90, "win_max_h": 52.00},
    "5.0": {"mod_w": 122.0, "mod_h": 78.0, "mod_t": 10.0,
            "act_w": 110.0, "act_h": 66.0,
            "bez_l": 6.0, "bez_r": 6.0, "bez_t": 6.0, "bez_b": 6.0,
            "win_max_w": 116.0, "win_max_h": 72.0},
}
LCD = LCD_SPECS[SCREEN]

PANEL_W_MM           = 253.0
PANEL_H_MM           = 88.1
FACE_T_MM            = 4.0
LCD_LIP_T_MM         = 1.80 if IS_35 else 4.0
RAIL_CLEAR_MM        = 222.25
HOLE_DX_MM           = 236.5
HOLE_DY_MM           = 76.20
RACK_HOLE_D_MM       = 8.0
RACK_SLOT_EXTRA_MM   = 4.0
CORNER_R_MM          = 3.0

# JetKVM Mini (gently widened +0.10mm/side on 3.5in to match verified plate)
MINI_W_MM            = 42.0
MINI_H_MM            = 42.0
MINI_D_MM            = 22.9
MINI_GLASS_MM        = 39.1
MINI_GLASS_R_MM      = 4.0
MINI_WIN_MM          = 34.0
MINI_WIN_R_MM        = 3.0
MINI_LIP_T_MM        = 1.0
MINI_BTN_PITCH_MM    = 16.5
MINI_BTN_D_MM        = 5.8
MINI_BTN_DEPTH_MM    = 12.8
MINI_LED_D_MM        = 3.0
BTN_SLOT_W_MM        = 12.0
BTN_SLOT_EXTRA_MM    = 3.75

# Tray fit
LCD_CLR_MM           = 0.68 if IS_35 else 0.40
MINI_CLR_MM          = 0.50 if IS_35 else 0.40
WALL_T_MM            = 4.00 if IS_35 else 2.50     # LCD outer, top, bottom, divider walls
MINI_OUTER_WALL_T_MM = 2.50
LIP_MIN_MM           = 1.0
ACTIVE_MARGIN_MIN_MM = 0.8
MINI_TAPER_MM        = 0.3

# Legacy snap hooks (used ONLY on 5.0in variant)
HOOK_W_MM            = 6.0
HOOK_T_MM            = 1.4
HOOK_CATCH_MM        = 1.0
HOOK_FLEX_MM         = 10.5
HOOK_ROOT_MM         = 2.5
HOOK_RELIEF_CLR_MM   = 0.2
TOOTH_RUN_MM         = 2.3

# Widened cable notches (3.5in Rev 2)
SIDE_NOTCH_H_MM      = 40.0
TB_NOTCH_W_MM        = 34.0
CABLE_NOTCH_Z0_MM    = 2.60

# Shared Option 1 curved Omega-spring retaining bar & wall slots (3.5in Rev 2)
CLIP_OFF_X_MM        = 26.0
CLIP_SLOT_W_MM       = 8.40
CLIP_SLOT_Z0_MM      = 10.15
CLIP_SLOT_Z1_MM      = 13.85
CLIP_BAR_H_MM        = 7.80
CLIP_TENON_ENGAGE_MM = 2.60
CLIP_TENON_T_MM      = 3.30
CLIP_BEAM_Z0_MM      = 10.35
CLIP_BOW_FORWARD_MM  = 1.25
CLIP_SPRING_T_MM     = 1.25
CLIP_SPRING_HALF_W   = 10.00
CLIP_SPRING_PEAK_Z   = 28.00

# Legacy 5.0in cable slots
SLOT_Z0_MM           = 6.5
NOTCH_W_MM           = 14.0

LABEL_TEXT           = os.environ.get("RACK_LABEL", "")
LABEL_H_MM           = 7.0
LABEL_PROUD_MM       = 0.5

LIVE_ITERATION = os.environ.get("FREECAD_LIVE_ITERATION") == "1"

FONT_CANDIDATES = [
    os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "arialbd.ttf"),
    os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "arial.ttf"),
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


# ==============================================================================
# HELPERS
# ==============================================================================

def _fuse_all(parts):
    solid = parts[0]
    for part in parts[1:]:
        solid = solid.fuse(part)
    return solid


def find_display_font():
    for cand in FONT_CANDIDATES:
        if os.path.isfile(cand):
            return cand
    return None


def filename_tag():
    tag = SCREEN.replace(".", "")
    label = "".join(c if (c.isalnum() or c in "-_") else "-"
                    for c in LABEL_TEXT.strip().replace(" ", "-"))
    if label:
        tag += "_" + label
    return tag


def rounded_rect_prism(w, h, r, z0, z1, cx, cy):
    straight_x = w - 2 * r
    straight_y = h - 2 * r
    parts = [
        Part.makeBox(w, straight_y, z1 - z0, Vector(cx - w / 2.0, cy - straight_y / 2.0, z0)),
        Part.makeBox(straight_x, h, z1 - z0, Vector(cx - straight_x / 2.0, cy - h / 2.0, z0)),
    ]
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            parts.append(Part.makeCylinder(
                r, z1 - z0,
                Vector(cx + sx * straight_x / 2.0, cy + sy * straight_y / 2.0, z0),
                Vector(0, 0, 1)))
    return _fuse_all(parts)


# ==============================================================================
# LAYOUT
# ==============================================================================

def _centered_window(mod_d, act_d, off):
    ideal = (mod_d + act_d) / 2.0
    floor = act_d + 2 * (ACTIVE_MARGIN_MIN_MM + abs(off))
    ceil = mod_d - 2 * LIP_MIN_MM
    if floor > ceil + 1e-9:
        raise ValueError(f"window infeasible (need {floor:.1f}, max {ceil:.1f})")
    return ceil if ideal < floor else min(ideal, ceil)


def combo_layout():
    pocket_w = LCD["mod_w"] + 2 * LCD_CLR_MM
    pocket_h = LCD["mod_h"] + 2 * LCD_CLR_MM
    mini_pw = MINI_W_MM + 2 * MINI_CLR_MM
    total = MINI_OUTER_WALL_T_MM + mini_pw + WALL_T_MM + pocket_w + WALL_T_MM
    tx0 = -total / 2.0
    tx1 = total / 2.0
    mini_p0 = tx0 + MINI_OUTER_WALL_T_MM
    mini_p1 = mini_p0 + mini_pw
    gap0 = mini_p1
    gap1 = gap0 + WALL_T_MM
    lcd_p0 = gap1
    lcd_p1 = lcd_p0 + pocket_w
    lcd_mcx = (lcd_p0 + lcd_p1) / 2.0
    mini_mcx = (mini_p0 + mini_p1) / 2.0
    oy = (LCD["bez_b"] - LCD["bez_t"]) / 2.0
    lcd_mcy = -oy
    ty0 = lcd_mcy - pocket_h / 2.0 - WALL_T_MM
    ty1 = lcd_mcy + pocket_h / 2.0 + WALL_T_MM
    ox = (LCD["bez_r"] - LCD["bez_l"]) / 2.0
    win_w = _centered_window(LCD["mod_w"], LCD["act_w"], ox)
    win_h = _centered_window(LCD["mod_h"], LCD["act_h"], oy)
    mini_mcy = 0.0
    mini_front_z = MINI_LIP_T_MM - 0.1
    mini_rear_z = mini_front_z + MINI_D_MM
    return {
        "tx0": tx0, "tx1": tx1, "ty0": ty0, "ty1": ty1,
        "pocket_w": pocket_w, "pocket_h": pocket_h,
        "mini_pw": mini_pw,
        "lcd_p0": lcd_p0, "lcd_p1": lcd_p1, "gap0": gap0, "gap1": gap1,
        "mini_p0": mini_p0, "mini_p1": mini_p1,
        "lcd_mcx": lcd_mcx, "lcd_mcy": lcd_mcy,
        "lcd_ax": lcd_mcx + ox, "lcd_ay": lcd_mcy + oy,
        "win_w": win_w, "win_h": win_h,
        "ox": ox, "oy": oy,
        "mini_mcx": mini_mcx, "mini_mcy": mini_mcy,
        "mini_front_z": mini_front_z, "mini_rear_z": mini_rear_z,
    }


def lcd_tub_rear():
    if IS_35:
        return 16.80
    return FACE_T_MM + LCD["mod_t"] + 0.5 + TOOTH_RUN_MM + 3.5


def mini_tub_rear():
    return combo_layout()["mini_rear_z"] + 4.0


# ==============================================================================
# TRAY & CLIP BUILDERS
# ==============================================================================

def build_bezel():
    bezel = Part.makeBox(
        PANEL_W_MM, PANEL_H_MM, FACE_T_MM,
        Vector(-PANEL_W_MM / 2.0, -PANEL_H_MM / 2.0, 0.0),
    )
    try:
        vert = [e for e in bezel.Edges
                if abs(e.BoundBox.XLength) < 1e-6 and abs(e.BoundBox.YLength) < 1e-6]
        bezel = bezel.makeFillet(CORNER_R_MM, vert)
    except Exception as err:
        print(f"[!] Warning: corner fillet failed ({err}); sharp kept")
    lay = combo_layout()
    tools = []
    r = RACK_HOLE_D_MM / 2.0
    a = RACK_SLOT_EXTRA_MM / 2.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cx = sx * HOLE_DX_MM / 2.0
            cy = sy * HOLE_DY_MM / 2.0
            bar = Part.makeBox(2 * a, 2 * r, FACE_T_MM + 2.0, Vector(cx - a, cy - r, -1.0))
            c1 = Part.makeCylinder(r, FACE_T_MM + 2.0, Vector(cx - a, cy, -1.0), Vector(0, 0, 1))
            c2 = Part.makeCylinder(r, FACE_T_MM + 2.0, Vector(cx + a, cy, -1.0), Vector(0, 0, 1))
            tools.append(bar.fuse(c1).fuse(c2))
    # LCD window (centered on pocket: flip-invariant)
    tools.append(Part.makeBox(
        lay["win_w"], lay["win_h"], FACE_T_MM + 2.0,
        Vector(lay["lcd_mcx"] - lay["win_w"] / 2.0,
               lay["lcd_mcy"] - lay["win_h"] / 2.0, -1.0)))
    # Stepped 1.80mm LCD pocket recess on 3.5in
    if IS_35:
        tools.append(Part.makeBox(
            lay["pocket_w"], lay["pocket_h"], FACE_T_MM - LCD_LIP_T_MM + 1.0,
            Vector(lay["lcd_p0"], lay["lcd_mcy"] - lay["pocket_h"] / 2.0, LCD_LIP_T_MM)))
    # Mini stepped window
    tools.append(rounded_rect_prism(
        MINI_WIN_MM, MINI_WIN_MM, MINI_WIN_R_MM,
        -1.0, MINI_LIP_T_MM, lay["mini_mcx"], lay["mini_mcy"]))
    clr = MINI_W_MM + 2 * MINI_CLR_MM
    tools.append(Part.makeBox(
        clr, clr, FACE_T_MM,
        Vector(lay["mini_mcx"] - clr / 2.0, lay["mini_mcy"] - clr / 2.0, MINI_LIP_T_MM - 0.1)))
    return bezel.cut(_fuse_all(tools))


def build_tub():
    lay = combo_layout()
    pocket_h = lay["pocket_h"]
    x0, x1 = lay["tx0"], lay["tx1"]
    y0 = lay["ty0"]
    z0 = FACE_T_MM - 0.5
    lcd_z1 = lcd_tub_rear()
    mini_z1 = mini_tub_rear()
    cy = lay["lcd_mcy"]
    pocket_top = cy + pocket_h / 2.0
    mini_cy = lay["mini_mcy"]
    mini_plo = mini_cy - lay["mini_pw"] / 2.0
    mini_phi = mini_cy + lay["mini_pw"] / 2.0

    def _tapered_wall(x_lo_front, x_hi_front, x_lo_rear, x_hi_rear):
        pts = [(x_lo_front, z0), (x_hi_front, z0),
               (x_hi_rear, mini_z1), (x_lo_rear, mini_z1)]
        vs = [Vector(x, y0, z) for x, z in pts]
        vs.append(vs[0])
        return Part.Face(Part.makePolygon(vs)).extrude(Vector(0, lay["ty1"] - y0, 0))

    walls = [
        _tapered_wall(x0, x0 + MINI_OUTER_WALL_T_MM,
                      x0, x0 + MINI_OUTER_WALL_T_MM - MINI_TAPER_MM),
        _tapered_wall(lay["gap0"], lay["gap1"],
                      lay["gap0"] + MINI_TAPER_MM, lay["gap1"]),
        Part.makeBox(WALL_T_MM, lay["ty1"] - y0, lcd_z1 - z0, Vector(x1 - WALL_T_MM, y0, z0)),
        Part.makeBox(x1 - lay["gap0"], WALL_T_MM, lcd_z1 - z0,
                     Vector(lay["gap0"], lay["ty1"] - WALL_T_MM, z0)),
        Part.makeBox(x1 - lay["gap0"], WALL_T_MM, lcd_z1 - z0, Vector(lay["gap0"], y0, z0)),
        Part.makeBox(5.5, 2.5, mini_z1 - z0, Vector(lay["mini_p0"] - 0.5, mini_plo - 2.5, z0)),
        Part.makeBox(5.5, 2.5, mini_z1 - z0, Vector(lay["mini_p1"] - 5.0, mini_plo - 2.5, z0)),
        Part.makeBox(5.5, 2.5, mini_z1 - z0, Vector(lay["mini_p0"] - 0.5, mini_phi, z0)),
        Part.makeBox(5.5, 2.5, mini_z1 - z0, Vector(lay["mini_p1"] - 5.0, mini_phi, z0)),
    ]
    for lx, wt, lz1, ly in ((x1 - WALL_T_MM, 2.5, lcd_z1, cy), (x0, MINI_OUTER_WALL_T_MM, mini_z1, mini_cy)):
        walls.append(Part.makeBox(wt, 10.0, 8.5, Vector(lx, ly - 5.0, lz1 - 0.5)))
    tub = _fuse_all(walls)

    tools = []
    # Mini button pill slots + LED dots in BOTH walls
    btn_z = lay["mini_front_z"] + MINI_BTN_DEPTH_MM
    slot_half = MINI_BTN_PITCH_MM / 2.0 + MINI_BTN_D_MM / 2.0 + BTN_SLOT_EXTRA_MM
    for wx0, wt in ((x0, MINI_OUTER_WALL_T_MM), (lay["gap0"], WALL_T_MM)):
        tools.append(Part.makeBox(
            wt + 2.0, 2 * slot_half - BTN_SLOT_W_MM, BTN_SLOT_W_MM,
            Vector(wx0 - 1.0, mini_cy - (slot_half - BTN_SLOT_W_MM / 2.0), btn_z - BTN_SLOT_W_MM / 2.0)))
        for s in (-1.0, 1.0):
            tools.append(Part.makeCylinder(
                BTN_SLOT_W_MM / 2.0, wt + 2.0,
                Vector(wx0 - 1.0, mini_cy + s * (slot_half - BTN_SLOT_W_MM / 2.0), btn_z), Vector(1, 0, 0)))
        tools.append(Part.makeCylinder(
            MINI_LED_D_MM / 2.0, wt + 2.0, Vector(wx0 - 1.0, mini_cy, btn_z), Vector(1, 0, 0)))
    # Tie-loop eyes
    for lx, wt, lz1, ly in ((x1 - WALL_T_MM, 2.5, lcd_z1, cy), (x0, MINI_OUTER_WALL_T_MM, mini_z1, mini_cy)):
        tools.append(Part.makeCylinder(2.0, wt + 2.0, Vector(lx - 1.0, ly, lz1 + 4.0), Vector(1, 0, 0)))

    if IS_35:
        # Option 1 retainer clip through-slots in top & bottom LCD walls
        slot_dz = CLIP_SLOT_Z1_MM - CLIP_SLOT_Z0_MM
        for s in (-1.0, 1.0):
            hx = lay["lcd_mcx"] + s * CLIP_OFF_X_MM
            for wy0 in (y0 - 1.0, lay["ty1"] - WALL_T_MM - 1.0):
                tools.append(Part.makeBox(
                    CLIP_SLOT_W_MM, WALL_T_MM + 2.0, slot_dz,
                    Vector(hx - CLIP_SLOT_W_MM / 2.0, wy0, CLIP_SLOT_Z0_MM)))
    else:
        # Legacy 5.0in cable slots + hook reliefs
        slot_h = LCD["mod_h"] + 2 * LCD_CLR_MM - 8.0
        for wx0, wt in ((x0, MINI_OUTER_WALL_T_MM), (x1 - WALL_T_MM, WALL_T_MM)):
            tools.append(Part.makeBox(
                wt + 2.0, slot_h, (lcd_z1 - 2.5) - (SLOT_Z0_MM - 1.0),
                Vector(wx0 - 1.0, cy - slot_h / 2.0, SLOT_Z0_MM - 1.0)))
        mcx = lay["lcd_mcx"]
        tools.append(Part.makeBox(
            NOTCH_W_MM, WALL_T_MM + 2.0, lcd_z1 - SLOT_Z0_MM + 1.0,
            Vector(mcx - NOTCH_W_MM / 2.0, lay["ty1"] - WALL_T_MM - 1.0, SLOT_Z0_MM)))
        tools.append(Part.makeBox(
            NOTCH_W_MM, WALL_T_MM + 2.0, lcd_z1 - SLOT_Z0_MM + 1.0,
            Vector(mcx - NOTCH_W_MM / 2.0, y0 - 1.0, SLOT_Z0_MM)))
        hoff = lay["pocket_w"] / 4.0
        for s in (-1.0, 1.0):
            hx = mcx + s * hoff
            tools.append(Part.makeBox(
                HOOK_W_MM + 2 * HOOK_RELIEF_CLR_MM, WALL_T_MM + 2.0, HOOK_FLEX_MM + 1.0,
                Vector(hx - HOOK_W_MM / 2.0 - HOOK_RELIEF_CLR_MM, pocket_top - 1.0, FACE_T_MM + HOOK_ROOT_MM)))

    return tub.cut(_fuse_all(tools))


def build_35_cable_notches():
    """Widened Z>=2.60mm cable notches on all LCD walls (cut post-fuse)."""
    lay = combo_layout()
    x1, y0, y1 = lay["tx1"], lay["ty0"], lay["ty1"]
    cy = lay["lcd_mcy"]
    z1 = lcd_tub_rear() + 1.0
    dz = z1 - CABLE_NOTCH_Z0_MM
    hy = SIDE_NOTCH_H_MM / 2.0
    tools = [
        # Outer LCD wall (blind rear for tie-loop root at Y=-5..+5, Z>=16.3!)
        # Cut Y in [-20, +20] Z in [2.60..14.0] so tie loop root stays rock solid!
        Part.makeBox(
            WALL_T_MM + 2.0, SIDE_NOTCH_H_MM, 14.0 - CABLE_NOTCH_Z0_MM,
            Vector(x1 - WALL_T_MM - 1.0, cy - hy, CABLE_NOTCH_Z0_MM)),
        # Top & bottom LCD walls (34.0mm wide, open rear)
        Part.makeBox(
            TB_NOTCH_W_MM, WALL_T_MM + 2.0, dz,
            Vector(lay["lcd_mcx"] - TB_NOTCH_W_MM / 2.0, y1 - WALL_T_MM - 1.0, CABLE_NOTCH_Z0_MM)),
        Part.makeBox(
            TB_NOTCH_W_MM, WALL_T_MM + 2.0, dz,
            Vector(lay["lcd_mcx"] - TB_NOTCH_W_MM / 2.0, y0 - 1.0, CABLE_NOTCH_Z0_MM)),
    ]
    # Divider wall chamfered cable window (Z=2.60..19.70, preserves 8.10mm rear Mini beam)
    yz_pts = [
        (-hy, CABLE_NOTCH_Z0_MM),
        (+hy, CABLE_NOTCH_Z0_MM),
        (+hy, 14.70),
        (+15.0, 19.70),
        (-15.0, 19.70),
        (-hy, 14.70),
    ]
    vs = [Vector(lay["gap0"] - 1.0, y, z) for y, z in yz_pts]
    vs.append(vs[0])
    tools.append(Part.Face(Part.makePolygon(vs)).extrude(Vector(WALL_T_MM + 2.0, 0, 0)))
    return _fuse_all(tools)


def build_lcd_hooks():
    """Legacy 5.0in top cantilever pair + ramped teeth."""
    lay = combo_layout()
    cy = lay["lcd_mcy"]
    mod_top = cy + LCD["mod_h"] / 2.0
    finger_y0 = mod_top + 0.1
    finger_y1 = finger_y0 + HOOK_T_MM
    tooth_ylo = mod_top - HOOK_CATCH_MM
    tooth_z0 = FACE_T_MM + LCD["mod_t"] + 0.5
    tip_z = tooth_z0 + TOOTH_RUN_MM
    tooth_top = finger_y1 - 0.5
    hoff = lay["pocket_w"] / 4.0
    parts = []
    for s in (-1.0, 1.0):
        hx = lay["lcd_mcx"] + s * hoff
        parts.append(Part.makeBox(
            HOOK_W_MM, finger_y1 - finger_y0, tip_z - FACE_T_MM,
            Vector(hx - HOOK_W_MM / 2.0, finger_y0, FACE_T_MM)))
        ty = [(tooth_top, tooth_z0), (tooth_ylo, tooth_z0), (tooth_top, tooth_z0 + TOOTH_RUN_MM)]
        tri = [Vector(hx - HOOK_W_MM / 2.0, y, z) for y, z in ty]
        tri.append(tri[0])
        parts.append(Part.Face(Part.makePolygon(tri)).extrude(Vector(HOOK_W_MM, 0, 0)))
    return _fuse_all(parts)


def build_retainer_clip(for_print=True):
    """Shared curved forward-tension Omega-spring retaining bar (identical to dual-LCD-KVM)."""
    pocket_half = (LCD["mod_h"] + 2.0 * LCD_CLR_MM) / 2.0   # 28.75mm on 3.5in
    half_span = pocket_half + CLIP_TENON_ENGAGE_MM          # 31.35mm (62.70mm total)
    z_ten0 = CLIP_BEAM_Z0_MM
    z_ten1 = z_ten0 + CLIP_TENON_T_MM
    t_arm = 2.40
    h_bar = CLIP_BAR_H_MM
    r_out = CLIP_SPRING_HALF_W
    r_in = r_out - CLIP_SPRING_T_MM
    arch_cz = CLIP_SPRING_PEAK_Z - r_out
    ear_x = r_out + 3.20
    ear_z0, ear_z1 = 15.80, 18.00
    n_wing, n_arc = 14, 28

    def wing_front_z(u):
        return z_ten0 - CLIP_BOW_FORWARD_MM * 0.5 * (1.0 - math.cos(2.0 * math.pi * u))

    pts = [(+half_span, z_ten0), (+half_span, z_ten1), (+pocket_half, z_ten1)]
    for i in range(n_wing + 1):
        u = 1.0 - i / n_wing
        pts.append((r_out + u * (pocket_half - r_out), wing_front_z(u) + t_arm))
    pts.extend([(+r_out, ear_z0), (+ear_x, ear_z0), (+ear_x, ear_z1), (+r_out, ear_z1)])
    for i in range(1, n_arc):
        ang = math.pi * i / n_arc
        pts.append((r_out * math.cos(ang), arch_cz + r_out * math.sin(ang)))
    pts.extend([(-r_out, ear_z1), (-ear_x, ear_z1), (-ear_x, ear_z0), (-r_out, ear_z0)])
    for i in range(n_wing + 1):
        u = i / n_wing
        pts.append((-(r_out + u * (pocket_half - r_out)), wing_front_z(u) + t_arm))
    pts.extend([(-pocket_half, z_ten1), (-half_span, z_ten1), (-half_span, z_ten0)])
    for i in range(n_wing + 1):
        u = 1.0 - i / n_wing
        pts.append((-(r_out + u * (pocket_half - r_out)), wing_front_z(u)))
    pts.append((-r_in, z_ten0))
    for i in range(n_arc + 1):
        ang = math.pi * (1.0 - i / n_arc)
        pts.append((r_in * math.cos(ang), arch_cz + r_in * math.sin(ang)))
    pts.append((+r_in, z_ten0))
    for i in range(n_wing + 1):
        u = i / n_wing
        pts.append((r_out + u * (pocket_half - r_out), wing_front_z(u)))

    vs = [Vector(x, -h_bar / 2.0, z) for x, z in pts]
    vs.append(vs[0])
    clip = Part.Face(Part.makePolygon(vs)).extrude(Vector(0, h_bar, 0))
    try:
        clip = clip.removeSplitter()
    except Exception:
        pass
    if for_print:
        clip.rotate(Vector(0, 0, 0), Vector(1, 0, 0), 90.0)
        bb = clip.BoundBox
        clip.translate(Vector(-(bb.XMin + bb.XMax) / 2.0, -(bb.YMin + bb.YMax) / 2.0, -bb.ZMin))
    return clip


def build_label(doc):
    if not LABEL_TEXT or not HAVE_DRAFT:
        return None
    font_file = find_display_font()
    if font_file is None:
        return None
    lay = combo_layout()
    try:
        tmp = Draft.makeShapeString(String=LABEL_TEXT, FontFile=font_file, Size=10.0, Tracking=0)
        doc.recompute()
        bb = tmp.Shape.BoundBox
        if SCREEN == "3.5":
            top_lim = min(lay["lcd_ay"] - lay["win_h"] / 2.0, lay["mini_mcy"] - MINI_WIN_MM / 2.0) - 2.0
            box_w, box_h = 150.0, 10.0
            box_cx, box_cy, rot = 0.0, top_lim - box_h / 2.0, 0.0
        else:
            box_w, box_h = 80.0, 12.0
            box_cx, box_cy, rot = lay["tx1"] + (112.0 - lay["tx1"]) / 2.0, 0.0, 90.0
        s = min(box_w / bb.XLength, box_h / bb.YLength, 3.0)
        tmp.Size = 10.0 * s
        doc.recompute()
        shape = tmp.Shape.copy()
        doc.removeObject(tmp.Name)
        bb = shape.BoundBox
        shape.translate(Vector(box_cx - (bb.XMin + bb.XMax) / 2.0, box_cy - (bb.YMin + bb.YMax) / 2.0, -LABEL_PROUD_MM))
        if rot:
            shape.rotate(Vector(box_cx, box_cy, 0.0), Vector(0, 0, 1), rot)
        return shape.extrude(Vector(0, 0, LABEL_PROUD_MM + 0.1))
    except Exception as err:
        print(f"[!] Warning: label failed ({err}); skipped")
        return None


# ==============================================================================
# FIT CHECKS
# ==============================================================================

def check_fits():
    lay = combo_layout()
    hw, hh = lay["win_w"] / 2.0, lay["win_h"] / 2.0
    lip_x = LCD["mod_w"] / 2.0 - hw
    lip_y = LCD["mod_h"] / 2.0 - hh
    margin_x = hw - LCD["act_w"] / 2.0 - abs(lay["ox"])
    margin_y = hh - LCD["act_h"] / 2.0 - abs(lay["oy"])
    glass_lip = (MINI_GLASS_MM - MINI_WIN_MM) / 2.0
    btn_z = lay["mini_front_z"] + MINI_BTN_DEPTH_MM
    slot_half = MINI_BTN_PITCH_MM / 2.0 + MINI_BTN_D_MM / 2.0 + BTN_SLOT_EXTRA_MM
    print(f"[Fit] screen {SCREEN}in, LCD pocket {lay['pocket_w']:.2f}x{lay['pocket_h']:.2f}, "
          f"win {lay['win_w']:.1f}x{lay['win_h']:.1f}, lip=({lip_x:.2f},{lip_y:.2f}), "
          f"margin=({margin_x:.2f},{margin_y:.2f}), Mini pocket={lay['mini_pw']:.2f}")
    checks = [
        ("LCD pocket clears module", lay["pocket_w"] > LCD["mod_w"] and lay["pocket_h"] > LCD["mod_h"]),
        ("LCD window lip all around", min(lip_x, lip_y) >= LIP_MIN_MM - 1e-6),
        ("LCD window clears active area", min(margin_x, margin_y) >= ACTIVE_MARGIN_MIN_MM - 1e-6),
        ("Mini glass lip all around", glass_lip >= LIP_MIN_MM - 1e-6),
        ("Mini pocket >= 42.80mm", lay["mini_pw"] >= 42.80),
        ("button slot inside wall",
         btn_z - BTN_SLOT_W_MM / 2.0 > FACE_T_MM and btn_z + BTN_SLOT_W_MM / 2.0 < mini_tub_rear()),
        ("button slot covers buttons", slot_half > MINI_BTN_PITCH_MM / 2.0 + MINI_BTN_D_MM / 2.0),
        ("tray fits between rails", lay["tx0"] > -RAIL_CLEAR_MM / 2.0 and lay["tx1"] < RAIL_CLEAR_MM / 2.0),
        ("tray fits 2U height", lay["ty0"] > -PANEL_H_MM / 2.0 and lay["ty1"] < PANEL_H_MM / 2.0),
        ("rack slots web >= 1.5mm horiz & >= 1.2mm vert",
         PANEL_W_MM / 2.0 - (HOLE_DX_MM / 2.0 + RACK_HOLE_D_MM / 2.0 + RACK_SLOT_EXTRA_MM / 2.0) >= 1.5
         and PANEL_H_MM / 2.0 - (HOLE_DY_MM / 2.0 + RACK_HOLE_D_MM / 2.0) >= 1.2),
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
    print(f"10in Rack 2U LCD + JetKVM Mini Console Plate (screen {SCREEN}in)")
    print("==================================================================")
    check_fits()

    doc_name = f"Rack_2U_LCDKVM_{filename_tag()}"
    try:
        doc = FreeCAD.getDocument(doc_name)
        for obj in list(doc.Objects):
            try:
                doc.removeObject(obj.Name)
            except Exception:
                pass
    except Exception:
        doc = FreeCAD.newDocument(doc_name)

    if IS_35:
        tray = build_bezel().fuse(build_tub()).cut(build_35_cable_notches())
    else:
        tray = build_bezel().fuse(build_tub()).fuse(build_lcd_hooks())
    label = build_label(doc)
    if label is not None:
        tray = tray.fuse(label)
    try:
        tray = tray.removeSplitter()
    except Exception:
        pass

    n_solids = len(tray.Solids)
    print(f"[{'OK' if n_solids == 1 else 'FAIL'}] Tray_Plate : "
          f"{'Solid Manifold' if n_solids == 1 else f'{n_solids} solids'} | "
          f"Volume: {tray.Volume / 1000.0:7.2f} cm3")
    if n_solids != 1:
        raise ValueError("tray is not one solid; inspect!")
    bb = tray.BoundBox
    print(f"[OK] BBox: {bb.XLength:.2f} x {bb.YLength:.2f} x {bb.ZLength:.2f}mm")

    feat = doc.addObject("Part::Feature", "Tray_Plate")
    feat.Shape = tray
    try:
        if feat.ViewObject is not None:
            feat.ViewObject.ShapeColor = (0.16, 0.16, 0.18)
    except Exception:
        pass
    doc.recompute()

    if LIVE_ITERATION:
        print("[Live] Skipping STEP/STL/FCStd writes.")
        return

    export_dir = os.path.join(_THIS_DIR, "exports")
    os.makedirs(export_dir, exist_ok=True)
    doc.saveAs(os.path.join(_THIS_DIR, f"{doc_name}.FCStd"))
    tray.exportStep(os.path.join(export_dir, f"{doc_name}_Plate.step"))
    MeshPart.meshFromShape(tray, LinearDeflection=0.08, AngularDeflection=0.25).write(
        os.path.join(export_dir, f"{doc_name}_Plate.stl"))

    if IS_35:
        clip = build_retainer_clip(for_print=True)
        if len(clip.Solids) != 1:
            raise ValueError("retainer clip is not one solid!")
        print(f"[OK] RetainerClip : Solid Manifold | Volume: {clip.Volume / 1000.0:5.2f} cm3")
        clip.exportStep(os.path.join(export_dir, f"{doc_name}_RetainerClip.step"))
        MeshPart.meshFromShape(clip, LinearDeflection=0.05, AngularDeflection=0.20).write(
            os.path.join(export_dir, f"{doc_name}_RetainerClip.stl"))
    print(f"[Exported] Production assets updated in: {export_dir}")
    print("==================================================================")


main()
