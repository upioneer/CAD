#!/usr/bin/env python3
"""
10in Rack 2U Dual 3.5in LCD Tray Plate (Rev 2 - Caliper + Option 1 Clip)
Parametric FDM-printable faceplate holding 2x caliper-measured cased 3.5in
AIDA64 / SmartCool USB LCDs (86.24 x 56.14 x 7.80mm landscape) side by side.

Rev 2 upgrades (matched to verified 10in-rack-2u-dual-lcd-kvm Rev 3):
* Stepped 1.80mm front LCD lip inside rigid 4.00mm faceplate (brings both
  displays 2.20mm forward, zero ear flex, 100% support-free face down).
* Smooth hook-free loose drop-in pockets (87.60 x 57.50mm, +0.68mm/side).
* 6.00mm center wall (7.36mm LCD-to-LCD USB-C gap) and 4.00mm outer walls.
* Option 1 rear retaining slots in top & bottom walls at bay center +/-26.0mm
  (8.40 x 3.70mm, Z=10.15..13.85) taking the EXACT SAME curved Omega-spring
  retaining bar (62.70mm span, 2.60mm tenons, 0.50mm preload) as the dual
  LCD + JetKVM Mini plate.
* Widened Z>=2.60mm open-rear USB-C cable notches on all walls (40.0mm tall
  on all 3 vertical walls, 34.0mm wide centered on top & bottom walls).

Coordinate system: X = width, Y = height, Z = depth (front bezel face
at Z=0, tray extends +Z rearward). Print face-down with zero supports.

Execution:
  In FreeCAD GUI : src/live/live_10in_rack_2u_lcd.py (live reload)
  Headless CLI   : freecadcmd rack_plate_freecad.py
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
    _THIS_DIR = os.path.dirname(os.path.abspath(__file__))
except Exception:
    _THIS_DIR = r"C:\dev\Projects\CAD\src\10in-rack-2u-lcd"
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

# ==============================================================================
# PARAMETRIC SPECIFICATIONS (Millimeters)
# ==============================================================================

PANEL_W_MM           = 253.0
PANEL_H_MM           = 88.1      # 2U 88.9 - 0.8 vertical clearance
FACE_T_MM            = 4.0
LCD_LIP_T_MM         = 1.80      # stepped front LCD lip (brings LCD 2.20mm forward)
RAIL_CLEAR_MM        = 222.25    # confirmed 8.75in rail-to-rail clear opening
HOLE_DX_MM           = 236.5
HOLE_DY_MM           = 76.20     # top-most and bottom-most EIA-310 holes of 2U
RACK_HOLE_D_MM       = 8.0
RACK_SLOT_EXTRA_MM   = 4.0
CORNER_R_MM          = 3.0

# Caliper-measured cased 3.5in AIDA64 / SmartCool USB LCD (landscape)
MOD_W_MM             = 86.24
MOD_H_MM             = 56.14
MOD_T_MM             = 7.80
MOD_ACTIVE_W_MM      = 74.0
MOD_ACTIVE_H_MM      = 49.0

BEZEL_L_MM           = 2.8       # thin side (viewer-left)
BEZEL_R_MM           = 8.7       # thick side (viewer-right)
BEZEL_T_MM           = 3.0
BEZEL_B_MM           = 3.0
BAY_MODE             = "offset"
LIP_MIN_MM           = 1.0
ACTIVE_MARGIN_MIN_MM = 0.8

# Smooth loose drop-in tray fit
POCKET_CLR_MM        = 0.68      # -> 87.60 x 57.50mm pocket
WALL_T_MM            = 4.00      # outer, top, bottom walls (deep tenon engagement)
CENTER_WALL_T_MM     = 6.00      # 7.36mm LCD-to-LCD center cable gap
LCD_TUB_Z1_MM        = 16.80     # shifted forward with 1.80mm stepped lip
WINDOW_W_MM          = 77.00     # balanced lip (1.67mm ctr / 0.99 shifted) & margin (1.50 / 0.82)
WINDOW_H_MM          = 52.00     # balanced lip (2.07mm ctr / 1.39 shifted) & margin (1.50 / 0.82)

# Widened USB-C cable notches (Z>=2.60mm clears flush/angled cables forward of rear port)
SIDE_NOTCH_H_MM      = 40.0
TB_NOTCH_W_MM        = 34.0
CABLE_NOTCH_Z0_MM    = 2.60

# Shared Option 1 curved Omega-spring retaining bar & wall slots (fits all 3 trays!)
CLIP_OFF_X_MM        = 26.0      # slots at bay center +/-26.0mm (4.80mm clear of TB notch)
CLIP_SLOT_W_MM       = 8.40      # X span
CLIP_SLOT_Z0_MM      = 10.15     # clear of oversize 8.30mm LCD (Z=10.10)
CLIP_SLOT_Z1_MM      = 13.85     # 3.70mm deep slot, 2.95mm rear bridge to Z=16.80
CLIP_BAR_H_MM        = 7.80
CLIP_TENON_ENGAGE_MM = 2.60      # 62.70mm total span (1.40mm inside 4.00mm walls)
CLIP_TENON_T_MM      = 3.30
CLIP_BEAM_Z0_MM      = 10.35
CLIP_BOW_FORWARD_MM  = 1.25      # crest Z=9.10 (0.50mm active preload on 7.80mm LCD)
CLIP_SPRING_T_MM     = 1.25
CLIP_SPRING_HALF_W   = 10.00
CLIP_SPRING_PEAK_Z   = 28.00

LIVE_ITERATION = os.environ.get("FREECAD_LIVE_ITERATION") == "1"


# ==============================================================================
# HELPERS
# ==============================================================================

def _fuse_all(parts):
    solid = parts[0]
    for part in parts[1:]:
        solid = solid.fuse(part)
    return solid


def bay_layout():
    """Solves symmetric active-area bay placement for caliper-measured 3.5in LCDs."""
    ox = (BEZEL_R_MM - BEZEL_L_MM) / 2.0  # +2.95 (viewer-left thin -> CAD +X)
    oy = (BEZEL_B_MM - BEZEL_T_MM) / 2.0  # 0.00
    pocket_w = MOD_W_MM + 2.0 * POCKET_CLR_MM  # 87.60
    pocket_h = MOD_H_MM + 2.0 * POCKET_CLR_MM  # 57.50
    base = (pocket_w + CENTER_WALL_T_MM) / 2.0
    if BAY_MODE == "rotated":
        mods = [(-base, 0.0, +1), (+base, 0.0, -1)]
    else:
        mods = [(-base - ox, -oy, +1), (+base - ox, -oy, +1)]
    bays = []
    for mx, my, s in mods:
        bays.append({
            "mcx": mx, "mcy": my, "sign": s,
            "ax": mx + s * ox, "ay": my + s * oy,
        })
    p0l = bays[0]["mcx"] - pocket_w / 2.0
    p0r = bays[0]["mcx"] + pocket_w / 2.0
    p1l = bays[1]["mcx"] - pocket_w / 2.0
    p1r = bays[1]["mcx"] + pocket_w / 2.0
    cy = bays[0]["mcy"]
    return {
        "bays": bays, "win_w": WINDOW_W_MM, "win_h": WINDOW_H_MM,
        "pocket_w": pocket_w, "pocket_h": pocket_h,
        "tx0": p0l - WALL_T_MM, "tx1": p1r + WALL_T_MM,
        "ty0": cy - pocket_h / 2.0 - WALL_T_MM,
        "ty1": cy + pocket_h / 2.0 + WALL_T_MM,
        "gap0": p0r, "gap1": p1l, "ox": ox, "oy": oy,
    }


# ==============================================================================
# TRAY & CLIP BUILDERS
# ==============================================================================

def build_bezel():
    """Front flange with RackStud slots, windows, and stepped 1.80mm LCD recesses."""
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
    lay = bay_layout()
    for b in lay["bays"]:
        # Through-window centered on active area
        tools.append(Part.makeBox(
            lay["win_w"], lay["win_h"], FACE_T_MM + 2.0,
            Vector(b["ax"] - lay["win_w"] / 2.0,
                   b["ay"] - lay["win_h"] / 2.0, -1.0),
        ))
        # Stepped 1.80mm front pocket recess (brings LCD 2.20mm forward)
        tools.append(Part.makeBox(
            lay["pocket_w"], lay["pocket_h"], FACE_T_MM - LCD_LIP_T_MM + 1.0,
            Vector(b["mcx"] - lay["pocket_w"] / 2.0,
                   b["mcy"] - lay["pocket_h"] / 2.0, LCD_LIP_T_MM),
        ))
    return bezel.cut(_fuse_all(tools))


def build_tub():
    """Smooth hook-free pocket walls (open rear) with Option 1 retainer clip slots."""
    lay = bay_layout()
    x0, x1, y0, y1 = lay["tx0"], lay["tx1"], lay["ty0"], lay["ty1"]
    tray_w, tray_h = x1 - x0, y1 - y0
    z0, z1 = FACE_T_MM - 0.5, LCD_TUB_Z1_MM
    dz = z1 - z0

    walls = [
        Part.makeBox(WALL_T_MM, tray_h, dz, Vector(x0, y0, z0)),
        Part.makeBox(lay["gap1"] - lay["gap0"], tray_h, dz, Vector(lay["gap0"], y0, z0)),
        Part.makeBox(WALL_T_MM, tray_h, dz, Vector(x1 - WALL_T_MM, y0, z0)),
        Part.makeBox(tray_w, WALL_T_MM, dz, Vector(x0, y1 - WALL_T_MM, z0)),
        Part.makeBox(tray_w, WALL_T_MM, dz, Vector(x0, y0, z0)),
    ]
    tub = _fuse_all(walls)

    # Cut Option 1 retainer clip through-slots in top & bottom walls
    tools = []
    slot_dz = CLIP_SLOT_Z1_MM - CLIP_SLOT_Z0_MM
    for b in lay["bays"]:
        for s in (-1.0, 1.0):
            hx = b["mcx"] + s * CLIP_OFF_X_MM
            for wy0 in (y0 - 1.0, y1 - WALL_T_MM - 1.0):
                tools.append(Part.makeBox(
                    CLIP_SLOT_W_MM, WALL_T_MM + 2.0, slot_dz,
                    Vector(hx - CLIP_SLOT_W_MM / 2.0, wy0, CLIP_SLOT_Z0_MM),
                ))
    return tub.cut(_fuse_all(tools))


def build_cable_notches():
    """Widened Z>=2.60mm open-rear USB-C notches on ALL 3 vertical + top/bottom walls."""
    lay = bay_layout()
    x0, x1, y0, y1 = lay["tx0"], lay["tx1"], lay["ty0"], lay["ty1"]
    cy = lay["bays"][0]["mcy"]
    z1 = LCD_TUB_Z1_MM + 1.0
    dz = z1 - CABLE_NOTCH_Z0_MM
    tools = []
    # Vertical side & center walls (40.0mm tall)
    for wx0, wt in ((x0, WALL_T_MM), (lay["gap0"], CENTER_WALL_T_MM), (x1 - WALL_T_MM, WALL_T_MM)):
        tools.append(Part.makeBox(
            wt + 2.0, SIDE_NOTCH_H_MM, dz,
            Vector(wx0 - 1.0, cy - SIDE_NOTCH_H_MM / 2.0, CABLE_NOTCH_Z0_MM),
        ))
    # Top & bottom walls (34.0mm wide centered on each bay)
    for b in lay["bays"]:
        for wy0 in (y0 - 1.0, y1 - WALL_T_MM - 1.0):
            tools.append(Part.makeBox(
                TB_NOTCH_W_MM, WALL_T_MM + 2.0, dz,
                Vector(b["mcx"] - TB_NOTCH_W_MM / 2.0, wy0, CABLE_NOTCH_Z0_MM),
            ))
    return _fuse_all(tools)


def build_retainer_clip(for_print=True):
    """Shared curved forward-tension Omega-spring retaining bar (identical to dual-LCD-KVM)."""
    pocket_half = (MOD_H_MM + 2.0 * POCKET_CLR_MM) / 2.0    # 28.75mm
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


# ==============================================================================
# FIT CHECKS
# ==============================================================================

def check_fits():
    lay = bay_layout()
    tray_w, tray_h = lay["tx1"] - lay["tx0"], lay["ty1"] - lay["ty0"]
    print(f"[Fit] LCD caliper {MOD_W_MM:.2f}x{MOD_H_MM:.2f}x{MOD_T_MM:.2f}mm -> "
          f"pocket {lay['pocket_w']:.2f}x{lay['pocket_h']:.2f}mm (+{POCKET_CLR_MM:.2f}/side), "
          f"lip={LCD_LIP_T_MM:.2f}mm")
    print(f"[Fit] tray outer {tray_w:.1f} x {tray_h:.1f}mm (rails clear {RAIL_CLEAR_MM:.2f}mm)")
    lips_ok = margins_ok = True
    for b in lay["bays"]:
        for c, a, half_mod, half_act, half_win in (
                (b["mcx"], b["ax"], MOD_W_MM / 2.0, MOD_ACTIVE_W_MM / 2.0, lay["win_w"] / 2.0),
                (b["mcy"], b["ay"], MOD_H_MM / 2.0, MOD_ACTIVE_H_MM / 2.0, lay["win_h"] / 2.0)):
            lip_lo = (a - half_win) - (c - half_mod)
            lip_hi = (c + half_mod) - (a + half_win)
            lips_ok = lips_ok and min(lip_lo, lip_hi) >= LIP_MIN_MM - 1e-6
            margins_ok = margins_ok and half_win - half_act - POCKET_CLR_MM >= ACTIVE_MARGIN_MIN_MM - 1e-6
    clip_bridge = (CLIP_OFF_X_MM - CLIP_SLOT_W_MM / 2.0) - (TB_NOTCH_W_MM / 2.0)
    clip_preload = (LCD_LIP_T_MM + MOD_T_MM) - (CLIP_BEAM_Z0_MM - CLIP_BOW_FORWARD_MM)
    checks = [
        ("loose pocket clearance >= 0.60/side", POCKET_CLR_MM >= 0.60),
        ("window lip >= 1.0mm centered all around", lips_ok),
        ("window clears active area >= 0.8mm shifted", margins_ok),
        ("tray fits between 8.75in rails",
         lay["tx0"] > -RAIL_CLEAR_MM / 2.0 and lay["tx1"] < RAIL_CLEAR_MM / 2.0),
        ("tray fits 88.1mm 2U height",
         lay["ty0"] > -PANEL_H_MM / 2.0 and lay["ty1"] < PANEL_H_MM / 2.0),
        ("slot edge web >= 1.5mm horiz & >= 1.2mm vert",
         PANEL_W_MM / 2.0 - (HOLE_DX_MM / 2.0 + RACK_HOLE_D_MM / 2.0 + RACK_SLOT_EXTRA_MM / 2.0) >= 1.5
         and PANEL_H_MM / 2.0 - (HOLE_DY_MM / 2.0 + RACK_HOLE_D_MM / 2.0) >= 1.2),
        ("clip slots clear TB cable notch >= 4.0mm", clip_bridge >= 4.0),
        ("clip rear wall bridge >= 2.2mm", LCD_TUB_Z1_MM - CLIP_SLOT_Z1_MM >= 2.2),
        ("clip preload 0.3..0.8mm & deep tenon inside 4mm wall",
         0.30 <= clip_preload <= 0.80 and CLIP_TENON_ENGAGE_MM < WALL_T_MM - 0.8),
        ("clip slot clears oversize 8.30mm LCD",
         CLIP_SLOT_Z0_MM > LCD_LIP_T_MM + MOD_T_MM + 0.50),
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
    print("10in Rack 2U Dual 3.5in LCD Tray Plate (Rev 2 Option 1)")
    print("==================================================================")
    check_fits()

    doc_name = "Rack_2U_DualLCD"
    try:
        doc = FreeCAD.getDocument(doc_name)
        for obj in list(doc.Objects):
            try:
                doc.removeObject(obj.Name)
            except Exception:
                pass
    except Exception:
        doc = FreeCAD.newDocument(doc_name)

    tray = build_bezel().fuse(build_tub()).cut(build_cable_notches())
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
