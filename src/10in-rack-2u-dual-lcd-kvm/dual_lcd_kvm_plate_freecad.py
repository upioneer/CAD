#!/usr/bin/env python3
"""
10in Rack 2U Dual Vertical 3.5in LCD + Dual JetKVM Mini Plate (Rev 2)
Parametric FDM-printable faceplate pairing 2x caliper-measured vertical cased
3.5in AIDA64 USB LCDs (56.14 x 86.24 x 7.80mm) in the center with 2x JetKVM
Mini units (42 x 42 x 22.9mm) on the outer flanks.

Rev 2 Redesign (Option 1: Loose Drop-In Bay + Omega-Spring Retaining Bar):
* Standard 88.1mm 2U faceplate height (matches 10in-rack-2u-lcd and
  10in-rack-lcd-kvm), preserving exact 236.5 x 76.20mm EIA-310 RackStud slots.
* Wide loose-fit LCD bays: 57.50mm pocket width (+0.68mm/side clearance over
  56.14mm measured display) with ZERO hooks or ribs inside the pocket walls.
* Vertical seating: 1.40mm bottom corner rest ledges (open 41.50mm center for
  USB-C cables) and COMPLETELY OPEN TOP behind the bezel (zero vertical pinch;
  86.24mm LCD stays 0.46mm inside the 88.10mm top plate edge).
* Rear Option 1 Omega-spring retaining bar (flat-printed separate clip STL):
  slides into rectangular through-slots in the center and divider walls at
  Y = +/-31.0mm (use 1 clip to dodge rear USB-C ports, or 2 clips per bay).
  Squeezing the rear ears compresses the bar >2.6mm at ~1.6% PETG strain.
* Outer JetKVM Mini bays preserved strictly >= Rev 1 (+0.10mm/side gentle
  outward relief to 43.00 x 43.00mm pocket; same 34.0mm window and hooks).
* Supports 4 vent styles inside exact 34.0 x 12.0mm bays: baseline 50% Warren
  truss plus non-aligned Voronoi, Botanical, and FluidWave organic variants.
* Exports a standalone single-bay LCD fit-test coupon STL and flat-printed
  retaining clip STL alongside the full plates.

Coordinate system: X = width, Y = height, Z = depth (front bezel face
at Z=0, tray extends +Z rearward, viewer/aisle at -Z).

Execution:
  In FreeCAD GUI : src/live/live_10in_rack_2u_dual_lcd_kvm.py (live reload)
  Headless CLI   : freecadcmd dual_lcd_kvm_plate_freecad.py
  All variants   : RACK_VENT_STYLE=all freecadcmd dual_lcd_kvm_plate_freecad.py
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
    _THIS_DIR = r"C:\dev\Projects\CAD\src\10in-rack-2u-dual-lcd-kvm"
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

# ==============================================================================
# PARAMETRIC SPECIFICATIONS (Millimeters)
# ==============================================================================

# 10in rack 2U plate (standard 2U - 0.8mm clearance, matches other 2U plates)
PANEL_W_MM           = 253.0
PANEL_H_MM           = 88.1      # 2U 88.9 - 0.8 vertical clearance
FACE_T_MM            = 4.0
LCD_LIP_T_MM         = 1.80      # stepped front LCD lip (brings LCD 2.20mm forward)
RAIL_CLEAR_MM        = 222.25    # confirmed 8.75in rail-to-rail clear opening
HOLE_DX_MM           = 236.5
HOLE_DY_MM           = 76.20     # top-most and bottom-most EIA-310 holes of 2U (3.00 in)
RACK_HOLE_D_MM       = 8.0
RACK_SLOT_EXTRA_MM   = 4.0
CORNER_R_MM          = 3.0

# 3.5in AIDA64 / SmartCool LCD rotated portrait (CALIPER MEASURED)
LCD_W_MM             = 56.14     # caliper measured width (portrait)
LCD_H_MM             = 86.24     # caliper measured height (portrait)
LCD_T_MM             = 7.80      # caliper measured thickness
LCD_ACT_W_MM         = 49.0
LCD_ACT_H_MM         = 74.0
LCD_BEZ_L_MM         = 3.0       # assumed symmetric L/R in portrait
LCD_BEZ_R_MM         = 3.0
LCD_BEZ_T_MM         = 2.8       # thin side oriented up
LCD_BEZ_B_MM         = 8.7       # thick side oriented down
LIP_MIN_MM           = 1.0
ACTIVE_MARGIN_MIN_MM = 0.8

# JetKVM Mini (standing display-forward, photo-derived features +/-0.5mm)
MINI_W_MM            = 42.0
MINI_H_MM            = 42.0
MINI_D_MM            = 22.9
MINI_GLASS_MM        = 39.1
MINI_WIN_MM          = 34.0
MINI_WIN_R_MM        = 3.0
MINI_LIP_T_MM        = 1.0
MINI_BTN_PITCH_MM    = 16.5
MINI_BTN_D_MM        = 5.8
MINI_BTN_DEPTH_MM    = 12.8
MINI_LED_D_MM        = 3.0
BTN_SLOT_W_MM        = 12.0
BTN_SLOT_EXTRA_MM    = 3.75

# Wall thicknesses & tray fit (220.00mm rear tray inside 8.75in = 222.25mm rails)
LCD_X_CLR_MM         = 0.68      # generous loose drop-in clearance -> 57.50mm pocket
MINI_POCKET_CLR_MM   = 0.50      # +0.10mm/side gentle outward relief -> 43.00mm pocket
CENTER_WALL_T_MM     = 6.00      # 7.36mm LCD-to-LCD center cable gap
DIV_WALL_T_MM        = 4.00      # 5.18mm LCD-to-Mini cable gap
WALL_T_MM            = 2.50      # outer Mini walls & ledges
MINI_TAPER_MM        = 0.20      # gentle Mini side taper for rattle-free seating
LCD_TUB_Z1_MM        = 16.80     # shifted -2.20mm forward with 1.80mm stepped lip

# Strengthened continuous bottom retainer wall + rear stiffening beam + 22mm USB-C slots
LCD_BOT_STOP_H_MM            = 1.40   # LCD sits at Y=-42.65..+43.59 (0.46mm under plate top)
BOT_CABLE_SLOT_W_MM          = 22.0   # centered bottom USB-C slot (accommodates wide/bulky plugs)
CORNER_STOP_W_MM             = 17.75  # (57.50 - 22.0)/2 solid flanking wall per side (>2.2x Rev 3)
BOT_CABLE_SLOT_Z0_MM         = 2.20   # shallower Z clearance for flush/shallow USB-C plugs
BOT_CABLE_SLOT_CHAMFER_Z0_MM = 11.50  # full 22mm width up to Z=11.50 (9.3mm Z height)
BOT_CABLE_SLOT_Z1_MM         = 14.50  # 45-deg chamfered arch to 16mm span at Z=14.50 (12.3mm total Z)
BOT_WALL_Z1_MM               = 20.00  # deep continuous bottom wall/beam (up from 11.80mm)
BOT_BEAM_H_MM                = 3.50   # Y=-44.05..-40.55 rear flange (45-deg ramp Z=10.50..12.60)
BOT_BEAM_RAMP_Z0_MM          = 10.50  # clears oversize 8.30mm LCD (Z=10.10) by 0.40mm
BOT_BEAM_RAMP_Z1_MM          = 12.60  # 45-deg self-supporting transition (2.10mm Y over 2.10mm Z)
CABLE_NOTCH_H_MM             = 40.0   # unchanged side notches
CABLE_NOTCH_Z0_MM            = 2.60

# Full-width rigid sliding cross-bar & refactored wall through-slots (Y = +/-31.0mm)
# Shifted 1.25mm closer to front face than Rev 3 (8.90 vs 10.15mm) to eliminate top bezel gap
BAR_SLOT_Y_MM                = 31.0
BAR_SLOT_H_MM                = 8.40   # Y span: +/-31.0 +/- 4.20
BAR_SLOT_Z0_MM               = 8.90   # 1.25mm closer to face; 4.90mm solid front wall
BAR_SLOT_Z1_MM               = 13.15  # 4.25mm deep slot; 3.65mm solid rear bridge to Z=16.80
BAR_H_MM                     = 7.80   # 0.30mm/side glide clearance in 8.40mm slot
BAR_SPINE_Z0_MM              = 9.75   # clears nominal 7.80mm (9.60) & oversize 7.90mm LCD
BAR_SPINE_Z1_MM              = 12.95  # 3.20mm rigid spine; 0.20mm glide clearance to 13.15 wall
BAR_PAD_SPAN_MM              = 34.0   # integrated forward leaf-spring pressure pad per LCD bay
BAR_PAD_THICK_MM             = 1.00   # thin compliant leaf arch (~0.73% PETG strain)
BAR_PAD_CREST_Z_MM           = 9.00   # passes 8.90 slot cleanly; 0.60mm preload on 7.80mm LCD
BAR_PAD_POCKET_Z_MM          = 10.85  # 0.85mm free elastic compression travel behind leaf
BAR_HEAD_W_MM                = 9.00   # +X T-head stop shoulder at X=+64.75..+73.75
BAR_HEAD_Z1_MM               = 17.50  # flares rearward as thumb grip + positive stop
BAR_EXIT_LEN_MM              = 9.50   # -X split-tip detent arm protruding past -64.50 divider
BAR_BARB_Z1_MM               = 13.70  # +0.55mm catch past 13.15 slot wall (clicks behind -64.50)

# JetKVM Mini 4-corner cantilever snap hooks (positive rear retention)
MINI_HOOK_W_MM        = 5.0
MINI_HOOK_T_MM        = 1.5
MINI_HOOK_CATCH_MM    = 1.0
MINI_HOOK_Y_CLR_MM    = 0.2
MINI_HOOK_WALL_GAP_MM = 0.8
MINI_HOOK_ROOT_Z1_MM  = 12.8
MINI_HOOK_Z_CLR_MM    = 0.4
MINI_HOOK_RAMP_RUN_MM = 2.6

# 50% Alien Meter aerospace topology optimization parameters (exact 34 x 12 bays)
TRUSS_X0_MM          = 69.00     # 4.50mm clear of div_out (64.50)
TRUSS_X1_MM          = 103.00    # exact 34.00mm bay width
TRUSS_Y0_MM          = 26.50     # 2.50mm clear of mini_band_y1 (24.00)
TRUSS_Y1_MM          = 38.50     # exact 12.00mm bay height
TRUSS_CORNER_R_MM    = 1.2
TRUSS_STRUT_MIN_MM   = 2.2

GUSSET_THICK_MM      = 2.2
GUSSET_Z_ROOT_MM     = 8.4
GUSSET_Y_TIP_MM      = 41.5

CHORD_RIB_Y0_MM      = 39.8
CHORD_RIB_Y1_MM      = 41.8
CHORD_RIB_Z1_MM      = 7.5
CHORD_RIB_X0_MM      = 64.90     # clear of divider wall (64.50)

EAR_POCKET_X0_MM     = 114.50
EAR_POCKET_X1_MM     = 122.50
EAR_POCKET_HY_MM     = 20.0
EAR_POCKET_SHOULDER_Y = 11.0
EAR_POCKET_DEPTH_MM  = 2.0

# Optional vent style: "truss" (default), "voronoi", "botanical", "fluid_wave", or "all"
VENT_STYLE           = os.environ.get("RACK_VENT_STYLE", "truss").strip().lower()
VENT_STYLE_TAGS = {
    "truss": "",
    "voronoi": "Voronoi",
    "botanical": "Botanical",
    "fluid_wave": "FluidWave",
}
VENT_STYLE_ORDER = ("truss", "voronoi", "botanical", "fluid_wave")

# Optional embossed endpoint label (off by default)
LABEL_TEXT           = os.environ.get("RACK_LABEL", "")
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


def _find_display_font():
    for cand in FONT_CANDIDATES:
        if os.path.isfile(cand):
            return cand
    return None


def rounded_rect_prism(w, h, r, z0, z1, cx, cy):
    """Rounded-rectangle prism aligned to Z axis."""
    straight_x = w - 2.0 * r
    straight_y = h - 2.0 * r
    dz = z1 - z0
    parts = [
        Part.makeBox(w, straight_y, dz,
                     Vector(cx - w / 2.0, cy - straight_y / 2.0, z0)),
        Part.makeBox(straight_x, h, dz,
                     Vector(cx - straight_x / 2.0, cy - h / 2.0, z0)),
    ]
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            parts.append(Part.makeCylinder(
                r, dz,
                Vector(cx + sx * straight_x / 2.0,
                       cy + sy * straight_y / 2.0, z0),
                Vector(0, 0, 1),
            ))
    return _fuse_all(parts)


def _rounded_convex_poly_prism(verts_xy, r, z0, z1):
    """Exact rounded convex polygon prism built from inset cylinders + edge quads."""
    n = len(verts_xy)
    area2 = sum(
        verts_xy[i][0] * verts_xy[(i + 1) % n][1]
        - verts_xy[(i + 1) % n][0] * verts_xy[i][1]
        for i in range(n)
    )
    pts = list(verts_xy) if area2 > 0 else list(reversed(verts_xy))

    lines = []
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        nx, ny = -dy / length, dx / length
        d = nx * x0 + ny * y0 + r
        lines.append((nx, ny, d))

    inset = []
    for i in range(n):
        n1x, n1y, d1 = lines[(i - 1) % n]
        n2x, n2y, d2 = lines[i]
        det = n1x * n2y - n2x * n1y
        if abs(det) < 1e-9:
            raise ValueError("degenerate polygon edges in rounded prism")
        ix = (d1 * n2y - d2 * n1y) / det
        iy = (n1x * d2 - n2x * d1) / det
        inset.append((ix, iy))

    dz = z1 - z0
    core_vs = [Vector(x, y, z0) for x, y in inset]
    core_vs.append(core_vs[0])
    pieces = [Part.Face(Part.makePolygon(core_vs)).extrude(Vector(0, 0, dz))]

    for ix, iy in inset:
        pieces.append(Part.makeCylinder(r, dz, Vector(ix, iy, z0), Vector(0, 0, 1)))

    for i in range(n):
        x0, y0 = inset[i]
        x1, y1 = inset[(i + 1) % n]
        nx, ny, _ = lines[i]
        ox, oy = -nx * r, -ny * r
        quad = [
            Vector(x0, y0, z0),
            Vector(x1, y1, z0),
            Vector(x1 + ox, y1 + oy, z0),
            Vector(x0 + ox, y0 + oy, z0),
        ]
        quad.append(quad[0])
        pieces.append(Part.Face(Part.makePolygon(quad)).extrude(Vector(0, 0, dz)))

    return _fuse_all(pieces)


def _bspline_loop_prism(pts_xy, z0, z1):
    """Smooth closed periodic cubic B-spline loop extruded along Z."""
    vecs = [Vector(x, y, z0) for x, y in pts_xy]
    curve = Part.BSplineCurve()
    curve.interpolate(vecs, PeriodicFlag=True)
    wire = Part.Wire([curve.toShape()])
    return Part.Face(wire).extrude(Vector(0, 0, z1 - z0))


def _clip_poly_halfplane(poly, nx, ny, c):
    """Sutherland-Hodgman clip keeping points with nx*x + ny*y >= c."""
    if not poly:
        return []
    out = []
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        da = nx * ax + ny * ay - c
        db = nx * bx + ny * by - c
        in_a = da >= -1e-9
        in_b = db >= -1e-9
        if in_a and in_b:
            out.append((bx, by))
        elif in_a and not in_b:
            denom = da - db
            if abs(denom) > 1e-12:
                t = da / denom
                out.append((ax + t * (bx - ax), ay + t * (by - ay)))
        elif not in_a and in_b:
            denom = da - db
            if abs(denom) > 1e-12:
                t = da / denom
                out.append((ax + t * (bx - ax), ay + t * (by - ay)))
            out.append((bx, by))
    clean = []
    for p in out:
        if not clean or math.hypot(p[0] - clean[-1][0], p[1] - clean[-1][1]) > 0.05:
            clean.append(p)
    if len(clean) >= 2 and math.hypot(
        clean[0][0] - clean[-1][0], clean[0][1] - clean[-1][1]
    ) <= 0.05:
        clean.pop()
    return clean


def _minkowski_rounded_prism(core_pts, r, z0, z1):
    """Exact rounded convex polygon prism for 1-pt, 2-pt, or 3+-pt inset cores."""
    dz = z1 - z0
    if len(core_pts) == 0:
        return None
    if len(core_pts) == 1:
        cx, cy = core_pts[0]
        return Part.makeCylinder(r, dz, Vector(cx, cy, z0), Vector(0, 0, 1))
    if len(core_pts) == 2:
        (x0, y0), (x1, y1) = core_pts
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        c0 = Part.makeCylinder(r, dz, Vector(x0, y0, z0), Vector(0, 0, 1))
        if length < 0.05:
            return c0
        nx, ny = -dy / length * r, dx / length * r
        quad = [
            Vector(x0 + nx, y0 + ny, z0),
            Vector(x1 + nx, y1 + ny, z0),
            Vector(x1 - nx, y1 - ny, z0),
            Vector(x0 - nx, y0 - ny, z0),
        ]
        quad.append(quad[0])
        c1 = Part.makeCylinder(r, dz, Vector(x1, y1, z0), Vector(0, 0, 1))
        return c0.fuse(c1).fuse(Part.Face(Part.makePolygon(quad)).extrude(Vector(0, 0, dz)))

    n = len(core_pts)
    area2 = sum(
        core_pts[i][0] * core_pts[(i + 1) % n][1]
        - core_pts[(i + 1) % n][0] * core_pts[i][1]
        for i in range(n)
    )
    pts = list(core_pts) if area2 > 0 else list(reversed(core_pts))

    core_vs = [Vector(x, y, z0) for x, y in pts]
    core_vs.append(core_vs[0])
    pieces = [Part.Face(Part.makePolygon(core_vs)).extrude(Vector(0, 0, dz))]

    for ix, iy in pts:
        pieces.append(Part.makeCylinder(r, dz, Vector(ix, iy, z0), Vector(0, 0, 1)))

    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        if length < 1e-6:
            continue
        ox, oy = (dy / length) * r, (-dx / length) * r
        quad = [
            Vector(x0, y0, z0),
            Vector(x1, y1, z0),
            Vector(x1 + ox, y1 + oy, z0),
            Vector(x0 + ox, y0 + oy, z0),
        ]
        quad.append(quad[0])
        pieces.append(Part.Face(Part.makePolygon(quad)).extrude(Vector(0, 0, dz)))

    return _fuse_all(pieces)


def _poly_min_dist(p1, p2):
    """Minimum Euclidean distance between two closed sampled 2D polylines."""
    def seg_pt_dist(ax, ay, bx, by, px, py):
        dx, dy = bx - ax, by - ay
        l2 = dx * dx + dy * dy
        if l2 < 1e-12:
            return math.hypot(px - ax, py - ay)
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
        return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

    dmin = 1e9
    n1, n2 = len(p1), len(p2)
    for i in range(n1):
        ax, ay = p1[i]
        bx, by = p1[(i + 1) % n1]
        for px, py in p2:
            d = seg_pt_dist(ax, ay, bx, by, px, py)
            if d < dmin:
                dmin = d
    for j in range(n2):
        ax, ay = p2[j]
        bx, by = p2[(j + 1) % n2]
        for px, py in p1:
            d = seg_pt_dist(ax, ay, bx, by, px, py)
            if d < dmin:
                dmin = d
    return dmin


def _verify_bay_loops_clearance(loops_local, bay_label, w=34.0, h=12.0, min_web_mm=1.80):
    """Asserts every cutout loop stays inside [0,w]x[0,h] with >= min_web_mm solid web."""
    for idx, lp in enumerate(loops_local):
        for px, py in lp:
            if not (0.0 <= px <= w and 0.0 <= py <= h):
                raise ValueError(
                    f"{bay_label} loop {idx} out of bounds at ({px:.2f}, {py:.2f})"
                )
    dmin = 1e9
    for i in range(len(loops_local)):
        for j in range(i + 1, len(loops_local)):
            d = _poly_min_dist(loops_local[i], loops_local[j])
            if d < dmin:
                dmin = d
    if dmin < min_web_mm:
        raise ValueError(
            f"{bay_label} min web {dmin:.2f}mm < required {min_web_mm:.2f}mm"
        )
    return dmin


def _voronoi_bay_cutters(x0, y0, bay_key, z0, z1):
    """Biomorphic Voronoi cellular bone web with guaranteed >= 2.10mm solid ribs."""
    w = TRUSS_X1_MM - TRUSS_X0_MM
    h = TRUSS_Y1_MM - TRUSS_Y0_MM
    seeds_map = {
        "TL": [(4.2, 7.6), (11.2, 3.3), (16.8, 8.8), (24.5, 4.2), (30.2, 8.2)],
        "BL": [(3.8, 4.0), (9.8, 8.8), (15.5, 3.2), (21.5, 8.5), (27.8, 3.4), (31.0, 9.2)],
        "TR": [(3.6, 4.5), (10.5, 8.9), (18.4, 4.6), (25.2, 8.4), (30.5, 3.6)],
        "BR": [(3.5, 8.6), (8.6, 3.2), (14.8, 8.4), (20.4, 3.5), (26.4, 8.8), (30.8, 3.8)],
    }
    seeds = seeds_map[bay_key]
    half_strut = 1.05
    r = 1.25
    off = half_strut + r
    cutters = []
    for i, (six, siy) in enumerate(seeds):
        poly = [(r, r), (w - r, r), (w - r, h - r), (r, h - r)]
        for j, (sjx, sjy) in enumerate(seeds):
            if i == j:
                continue
            dx, dy = six - sjx, siy - sjy
            dist = math.hypot(dx, dy)
            nx, ny = dx / dist, dy / dist
            mx, my = 0.5 * (six + sjx), 0.5 * (siy + sjy)
            c = nx * mx + ny * my + off
            poly = _clip_poly_halfplane(poly, nx, ny, c)
        if not poly:
            continue
        world_core = [(x0 + px, y0 + py) for px, py in poly]
        prism = _minkowski_rounded_prism(world_core, r, z0, z1)
        if prism is not None:
            cutters.append(prism)
    return cutters


def _leaf_loop(cu, cv, length, width, angle_deg, bend=0.0, n=28):
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for k in range(n):
        t = 2.0 * math.pi * k / n
        ct, st = math.cos(t), math.sin(t)
        xl = 0.5 * length * ct
        yl = 0.5 * width * st * (1.0 - 0.24 * ct) + bend * (1.0 - ct * ct)
        pts.append((cu + xl * ca - yl * sa, cv + xl * sa + yl * ca))
    return pts


def _drop_loop(cu, cv, rx, ry, angle_deg=0.0, n=20):
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for k in range(n):
        t = 2.0 * math.pi * k / n
        xl, yl = rx * math.cos(t), ry * math.sin(t)
        pts.append((cu + xl * ca - yl * sa, cv + xl * sa + yl * ca))
    return pts


def _botanical_bay_cutters(x0, y0, bay_key, z0, z1):
    """Art Nouveau flowing crescent leaves and dewdrop buds (non-aligned per bay)."""
    compositions = {
        "TL": [
            _leaf_loop(4.6, 7.6, 7.8, 3.8, 28.0, 0.55),
            _leaf_loop(11.4, 3.4, 8.2, 3.7, -20.0, -0.45),
            _leaf_loop(18.6, 8.3, 8.4, 3.7, 16.0, 0.45),
            _leaf_loop(26.2, 3.6, 8.2, 3.7, -18.0, -0.45),
            _drop_loop(31.2, 8.6, 1.85, 1.60, 20.0),
        ],
        "BL": [
            _drop_loop(2.7, 8.8, 1.65, 1.45, -15.0),
            _leaf_loop(7.8, 3.3, 7.8, 3.6, -15.0, -0.40),
            _leaf_loop(14.8, 8.5, 8.2, 3.7, 18.0, 0.48),
            _leaf_loop(22.0, 3.4, 8.0, 3.6, -16.0, -0.42),
            _leaf_loop(29.2, 8.2, 7.8, 3.7, 24.0, 0.48),
        ],
        "TR": [
            _leaf_loop(4.8, 3.8, 8.0, 3.7, -24.0, -0.48),
            _leaf_loop(11.8, 8.5, 8.0, 3.6, 16.0, 0.45),
            _leaf_loop(18.8, 3.4, 8.4, 3.7, -12.0, -0.45),
            _leaf_loop(26.4, 8.3, 8.4, 3.7, 20.0, 0.50),
            _drop_loop(31.2, 3.3, 1.85, 1.55, -20.0),
        ],
        "BR": [
            _drop_loop(2.7, 3.3, 1.65, 1.45, 18.0),
            _leaf_loop(8.0, 8.5, 8.0, 3.6, 17.0, 0.44),
            _leaf_loop(15.4, 3.4, 8.2, 3.6, -13.0, -0.42),
            _leaf_loop(22.4, 8.5, 7.8, 3.6, -19.0, 0.44),
            _leaf_loop(29.4, 3.9, 7.8, 3.7, 25.0, -0.48),
        ],
    }
    loops = compositions[bay_key]
    dmin = _verify_bay_loops_clearance(loops, f"botanical_{bay_key}", min_web_mm=1.85)
    print(f"[Vent] botanical_{bay_key}: {len(loops)} organic shapes, min_web={dmin:.2f}mm")
    return [
        _bspline_loop_prism([(x0 + px, y0 + py) for px, py in lp], z0, z1)
        for lp in loops
    ]


def _wave_slot_loop(u0, u1, v_center, amp, freq, phase, half_w, w=34.0, n_seg=22, n_cap=7):
    def cl(u):
        return v_center + amp * math.sin(2.0 * math.pi * freq * (u / w) + phase)

    def dcl(u):
        return (
            amp * (2.0 * math.pi * freq / w)
            * math.cos(2.0 * math.pi * freq * (u / w) + phase)
        )

    us = [u0 + (u1 - u0) * i / (n_seg - 1) for i in range(n_seg)]
    top, bot = [], []
    for u in us:
        v = cl(u)
        dv = dcl(u)
        ln = math.hypot(1.0, dv)
        nx, ny = -dv / ln, 1.0 / ln
        top.append((u + nx * half_w, v + ny * half_w))
        bot.append((u - nx * half_w, v - ny * half_w))

    def cap(u_end, sign):
        v = cl(u_end)
        dv = dcl(u_end)
        ang0 = math.atan2(dv, 1.0)
        if sign > 0:
            angs = [
                ang0 + math.pi / 2.0 - math.pi * k / (n_cap + 1)
                for k in range(1, n_cap + 1)
            ]
        else:
            angs = [
                ang0 - math.pi / 2.0 - math.pi * k / (n_cap + 1)
                for k in range(1, n_cap + 1)
            ]
        return [(u_end + half_w * math.cos(a), v + half_w * math.sin(a)) for a in angs]

    return top + cap(u1, +1) + list(reversed(bot)) + cap(u0, -1)


def _fluid_wave_bay_cutters(x0, y0, bay_key, z0, z1):
    """Minimalist sculpted Zen ripple streamlines with asymmetric breaks per bay."""
    w = TRUSS_X1_MM - TRUSS_X0_MM
    configs = {
        "TL": (0.3, [(1.8, 18.8, 8.70), (24.4, 32.0, 8.70), (2.2, 10.6, 3.30), (16.2, 32.2, 3.30)]),
        "BL": (2.1, [(2.0, 12.2, 8.70), (17.8, 32.0, 8.70), (2.2, 22.8, 3.30), (28.4, 32.0, 3.30)]),
        "TR": (4.0, [(2.0, 22.4, 8.70), (28.0, 32.0, 8.70), (2.0, 14.4, 3.30), (20.0, 32.2, 3.30)]),
        "BR": (5.3, [(2.2,  9.2, 8.70), (14.8, 32.0, 8.70), (1.8, 19.6, 3.30), (25.2, 32.2, 3.30)]),
    }
    phase, segs = configs[bay_key]
    loops = [
        _wave_slot_loop(u0, u1, vc, 1.55, 0.85, phase, 1.35, w=w)
        for u0, u1, vc in segs
    ]
    dmin = _verify_bay_loops_clearance(loops, f"fluid_wave_{bay_key}", min_web_mm=1.85)
    print(f"[Vent] fluid_wave_{bay_key}: {len(loops)} wave slots, min_web={dmin:.2f}mm")
    return [
        _bspline_loop_prism([(x0 + px, y0 + py) for px, py in lp], z0, z1)
        for lp in loops
    ]


def _ear_hex_xy(cx, hy, x0, x1, shoulder_y):
    return [
        (cx, -hy),
        (x1, -shoulder_y),
        (x1, +shoulder_y),
        (cx, +hy),
        (x0, +shoulder_y),
        (x0, -shoulder_y),
    ]


# ==============================================================================
# LAYOUT SOLVER
# ==============================================================================

def layout():
    """Computes symmetric horizontal and vertical bay coordinates.

    Viewer looks from -Z so CAD +X is viewer-LEFT and CAD -X is viewer-RIGHT.
    Both vertical LCDs rest on 1.40mm bottom corner ledges with open top edge.
    """
    lcd_pw = LCD_W_MM + 2.0 * LCD_X_CLR_MM          # 57.50
    mini_pw = MINI_W_MM + 2.0 * MINI_POCKET_CLR_MM  # 43.00

    c_half = CENTER_WALL_T_MM / 2.0                 # 3.00
    lcd_in = c_half                                 # 3.00
    lcd_out = lcd_in + lcd_pw                       # 60.50
    div_out = lcd_out + DIV_WALL_T_MM               # 64.50
    mini_in = div_out                               # 64.50
    mini_out = mini_in + mini_pw                    # 107.50
    outer_out = mini_out + WALL_T_MM                # 110.00

    lcd_mcx = (lcd_in + lcd_out) / 2.0              # 31.75
    mini_mcx = (mini_in + mini_out) / 2.0           # 86.00

    panel_y0 = -PANEL_H_MM / 2.0                    # -44.05
    panel_y1 = +PANEL_H_MM / 2.0                    # +44.05

    # LCD rests on bottom corner ledges (top completely open -> zero vertical pinch)
    lcd_py0 = panel_y0 + LCD_BOT_STOP_H_MM          # -42.65
    lcd_py1 = lcd_py0 + LCD_H_MM                    # +43.59 (0.46mm inside top edge)
    lcd_mcy = (lcd_py0 + lcd_py1) / 2.0             # +0.47

    # Portrait active-area offsets (thick bezel 8.7mm down -> active +Y)
    ox = (LCD_BEZ_R_MM - LCD_BEZ_L_MM) / 2.0        # 0.00
    oy = (LCD_BEZ_B_MM - LCD_BEZ_T_MM) / 2.0        # +2.95
    lcd_ay = lcd_mcy + oy                           # +3.42

    # Window 52.0 x 76.0mm centered on active area:
    # Worst-case shifted (+0.68mm X): side lip = 1.39mm >= 1.0, active margin = 0.82mm >= 0.8
    # Y: top lip 2.17mm, bot lip 8.07mm, top/bot active margins 1.00mm, top border 2.63mm
    win_w = 52.0
    win_h = 76.0

    mini_front_z = MINI_LIP_T_MM - 0.1              # 0.90
    mini_rear_z = mini_front_z + MINI_D_MM          # 23.80
    mini_z1 = mini_rear_z + 4.0                     # 27.80

    mini_plo = -mini_pw / 2.0                       # -21.50
    mini_phi = +mini_pw / 2.0                       # +21.50
    mini_band_y0 = mini_plo - WALL_T_MM             # -24.00
    mini_band_y1 = mini_phi + WALL_T_MM             # +24.00

    return {
        "lcd_pw": lcd_pw, "mini_pw": mini_pw,
        "c_half": c_half, "lcd_in": lcd_in, "lcd_out": lcd_out,
        "div_out": div_out, "mini_in": mini_in, "mini_out": mini_out,
        "outer_out": outer_out,
        "lcd_mcx": lcd_mcx, "lcd_mcy": lcd_mcy,
        "lcd_ax_off": ox, "lcd_ay": lcd_ay,
        "win_w": win_w, "win_h": win_h,
        "ox": ox, "oy": oy,
        "mini_mcx": mini_mcx, "mini_mcy": 0.0,
        "mini_front_z": mini_front_z, "mini_rear_z": mini_rear_z,
        "mini_z1": mini_z1,
        "mini_plo": mini_plo, "mini_phi": mini_phi,
        "mini_band_y0": mini_band_y0, "mini_band_y1": mini_band_y1,
        "lcd_py0": lcd_py0, "lcd_py1": lcd_py1,
        "panel_y0": panel_y0, "panel_y1": panel_y1,
        "tx0": -outer_out, "tx1": +outer_out,
    }


def _warren_triangles_xy(x0, x1, y0, y1):
    """Returns 3 alternating Warren-truss triangle vertex lists inside [x0,x1]x[y0,y1]."""
    w = x1 - x0
    tri_specs = [
        [(0.0, 0.0), (14.0 / 34.0, 0.0), (7.0 / 34.0, 1.0)],
        [(10.0 / 34.0, 1.0), (24.0 / 34.0, 1.0), (17.0 / 34.0, 0.0)],
        [(20.0 / 34.0, 0.0), (1.0, 0.0), (27.0 / 34.0, 1.0)],
    ]
    h = y1 - y0
    return [[(x0 + u * w, y0 + v * h) for u, v in spec] for spec in tri_specs]


# ==============================================================================
# TRAY BUILDERS
# ==============================================================================

def build_bezel():
    """Front flange with rounded corners, RackStud slots, 2 LCD + 2 Mini windows."""
    bezel = Part.makeBox(
        PANEL_W_MM, PANEL_H_MM, FACE_T_MM,
        Vector(-PANEL_W_MM / 2.0, -PANEL_H_MM / 2.0, 0.0),
    )
    try:
        vert = [
            e for e in bezel.Edges
            if abs(e.BoundBox.XLength) < 1e-6 and abs(e.BoundBox.YLength) < 1e-6
        ]
        bezel = bezel.makeFillet(CORNER_R_MM, vert)
    except Exception as err:
        print(f"[!] Warning: corner fillet failed ({err}); sharp corners kept")

    lay = layout()
    tools = []

    # 4x lateral RackStud slots (EIA-310 2U outer holes)
    r = RACK_HOLE_D_MM / 2.0
    a = RACK_SLOT_EXTRA_MM / 2.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cx = sx * HOLE_DX_MM / 2.0
            cy = sy * HOLE_DY_MM / 2.0
            if a < 0.05:
                tools.append(Part.makeCylinder(
                    r, FACE_T_MM + 2.0, Vector(cx, cy, -1.0), Vector(0, 0, 1)))
            else:
                bar = Part.makeBox(
                    2.0 * a, 2.0 * r, FACE_T_MM + 2.0,
                    Vector(cx - a, cy - r, -1.0),
                )
                c1 = Part.makeCylinder(
                    r, FACE_T_MM + 2.0, Vector(cx - a, cy, -1.0), Vector(0, 0, 1))
                c2 = Part.makeCylinder(
                    r, FACE_T_MM + 2.0, Vector(cx + a, cy, -1.0), Vector(0, 0, 1))
                tools.append(bar.fuse(c1).fuse(c2))

    # 2x vertical LCD windows + stepped 1.80mm front recess + bottom center USB-C relief
    for sx in (+1.0, -1.0):
        ax = sx * lay["lcd_mcx"] + lay["lcd_ax_off"]
        ay = lay["lcd_ay"]
        tools.append(Part.makeBox(
            lay["win_w"], lay["win_h"], FACE_T_MM + 2.0,
            Vector(ax - lay["win_w"] / 2.0, ay - lay["win_h"] / 2.0, -1.0),
        ))
        px0 = lay["lcd_in"] if sx > 0 else -lay["lcd_out"]
        tools.append(Part.makeBox(
            lay["lcd_pw"], lay["panel_y1"] - lay["lcd_py0"] + 1.0,
            FACE_T_MM - LCD_LIP_T_MM + 1.0,
            Vector(px0, lay["lcd_py0"], LCD_LIP_T_MM),
        ))

    # 2x JetKVM Mini stepped windows (recess widened +0.10mm/side gently outward)
    clr = MINI_W_MM + 2.0 * MINI_POCKET_CLR_MM
    for sx in (+1.0, -1.0):
        mcx = sx * lay["mini_mcx"]
        tools.append(rounded_rect_prism(
            MINI_WIN_MM, MINI_WIN_MM, MINI_WIN_R_MM,
            -1.0, MINI_LIP_T_MM, mcx, lay["mini_mcy"],
        ))
        tools.append(Part.makeBox(
            clr, clr, FACE_T_MM,
            Vector(mcx - clr / 2.0, lay["mini_mcy"] - clr / 2.0,
                   MINI_LIP_T_MM - 0.1),
        ))

    return bezel.cut(_fuse_all(tools))


def build_vents_and_pockets(solid, vent_style="truss"):
    """Cuts front vent pattern (truss or organic variant) and rear ear hex pockets."""
    if vent_style not in VENT_STYLE_TAGS:
        raise ValueError(
            f"unknown vent_style '{vent_style}'; choose from {sorted(VENT_STYLE_TAGS)}"
        )

    cutters = []
    z0, z1 = -1.0, FACE_T_MM + 1.0

    bays = [
        ("TL", +TRUSS_X0_MM, +TRUSS_Y0_MM),
        ("BL", +TRUSS_X0_MM, -TRUSS_Y1_MM),
        ("TR", -TRUSS_X1_MM, +TRUSS_Y0_MM),
        ("BR", -TRUSS_X1_MM, -TRUSS_Y1_MM),
    ]
    for bay_key, bx0, by0 in bays:
        bx1 = bx0 + (TRUSS_X1_MM - TRUSS_X0_MM)
        by1 = by0 + (TRUSS_Y1_MM - TRUSS_Y0_MM)
        if vent_style == "truss":
            for tri in _warren_triangles_xy(bx0, bx1, by0, by1):
                cutters.append(_rounded_convex_poly_prism(
                    tri, TRUSS_CORNER_R_MM, z0, z1,
                ))
        elif vent_style == "voronoi":
            cutters.extend(_voronoi_bay_cutters(bx0, by0, bay_key, z0, z1))
        elif vent_style == "botanical":
            cutters.extend(_botanical_bay_cutters(bx0, by0, bay_key, z0, z1))
        elif vent_style == "fluid_wave":
            cutters.extend(_fluid_wave_bay_cutters(bx0, by0, bay_key, z0, z1))

    # 2 rear ear-zone lightening hex pockets (keep 2.0mm solid front skin)
    z_pocket_0 = FACE_T_MM - EAR_POCKET_DEPTH_MM
    cx_abs = (EAR_POCKET_X0_MM + EAR_POCKET_X1_MM) / 2.0
    for sx in (+1.0, -1.0):
        if sx > 0:
            hx0, hx1, cx = EAR_POCKET_X0_MM, EAR_POCKET_X1_MM, cx_abs
        else:
            hx0, hx1, cx = -EAR_POCKET_X1_MM, -EAR_POCKET_X0_MM, -cx_abs
        pts = _ear_hex_xy(cx, EAR_POCKET_HY_MM, hx0, hx1, EAR_POCKET_SHOULDER_Y)
        cutters.append(_rounded_convex_poly_prism(
            pts, TRUSS_CORNER_R_MM, z_pocket_0, FACE_T_MM + 1.0,
        ))

    return solid.cut(Part.makeCompound(cutters))


def _tapered_x_wall(x_lo_f, x_hi_f, x_lo_r, x_hi_r, y0, y1, z0, z1):
    """X-normal wall with optional taper along Z, extruded across [y0, y1]."""
    pts = [(x_lo_f, z0), (x_hi_f, z0), (x_hi_r, z1), (x_lo_r, z1)]
    vs = [Vector(x, y0, z) for x, z in pts]
    vs.append(vs[0])
    return Part.Face(Part.makePolygon(vs)).extrude(Vector(0, y1 - y0, 0))


def build_tub():
    """Smooth LCD walls, bottom corner ledges (open top), retainer clip slots, Mini walls."""
    lay = layout()
    z0 = FACE_T_MM - 0.5          # 0.5mm embed into bezel
    lcd_z1 = LCD_TUB_Z1_MM
    mini_z1 = lay["mini_z1"]
    py0, py1 = lay["panel_y0"], lay["panel_y1"]
    mb0, mb1 = lay["mini_band_y0"], lay["mini_band_y1"]
    c_half = lay["c_half"]
    div_in, div_out = lay["lcd_out"], lay["div_out"]
    mini_out, outer_out = lay["mini_out"], lay["outer_out"]

    # Continuous full-span bottom structural beam (X = -div_out..+div_out)
    # 45-deg self-supporting ramp from Y=py0+1.40 (Z=10.50) up to Y=py0+3.50 (Z=12.60..20.00)
    bot_yz = [
        (py0, z0),
        (py0 + LCD_BOT_STOP_H_MM, z0),
        (py0 + LCD_BOT_STOP_H_MM, BOT_BEAM_RAMP_Z0_MM),
        (py0 + BOT_BEAM_H_MM, BOT_BEAM_RAMP_Z1_MM),
        (py0 + BOT_BEAM_H_MM, BOT_WALL_Z1_MM),
        (py0, BOT_WALL_Z1_MM),
    ]
    bot_vs = [Vector(-div_out, y, z) for y, z in bot_yz]
    bot_vs.append(bot_vs[0])
    bot_beam = Part.Face(Part.makePolygon(bot_vs)).extrude(Vector(2.0 * div_out, 0, 0))

    walls = [
        # Smooth center wall (full 88.1mm height, zero hooks protruding)
        Part.makeBox(CENTER_WALL_T_MM, PANEL_H_MM, lcd_z1 - z0,
                     Vector(-c_half, py0, z0)),
        bot_beam,
    ]

    for sx in (+1.0, -1.0):
        if sx > 0:
            # Divider wall in Mini band (tapered on Mini face, extends to mini_z1)
            walls.append(_tapered_x_wall(
                div_in, div_out,
                div_in, div_out - MINI_TAPER_MM,
                mb0, mb1, z0, mini_z1,
            ))
            # Upper/lower divider wall wings for LCD bay (4.00mm wide, smooth inner face)
            walls.append(Part.makeBox(
                DIV_WALL_T_MM, py1 - (mb1 - 0.5), lcd_z1 - z0,
                Vector(div_in, mb1 - 0.5, z0)))
            walls.append(Part.makeBox(
                DIV_WALL_T_MM, (mb0 + 0.5) - py0, lcd_z1 - z0,
                Vector(div_in, py0, z0)))
            # Outer Mini wall (tapered on Mini face)
            walls.append(_tapered_x_wall(
                mini_out, outer_out,
                mini_out + MINI_TAPER_MM, outer_out,
                mb0, mb1, z0, mini_z1,
            ))
            # Rigid front Mini support ledges (rear replaced by corner snap hooks)
            for ly0 in (lay["mini_plo"] - WALL_T_MM, lay["mini_phi"]):
                walls.append(Part.makeBox(
                    6.7, WALL_T_MM, MINI_HOOK_ROOT_Z1_MM - z0,
                    Vector(div_out - 0.5, ly0, z0)))
                walls.append(Part.makeBox(
                    6.7, WALL_T_MM, MINI_HOOK_ROOT_Z1_MM - z0,
                    Vector(mini_out - 6.2, ly0, z0)))
            # Rear cable tie loop on outer Mini wall
            walls.append(Part.makeBox(
                WALL_T_MM, 10.0, 8.5,
                Vector(mini_out, -5.0, mini_z1 - 0.5)))
        else:
            walls.append(_tapered_x_wall(
                -div_out, -div_in,
                -div_out + MINI_TAPER_MM, -div_in,
                mb0, mb1, z0, mini_z1,
            ))
            walls.append(Part.makeBox(
                DIV_WALL_T_MM, py1 - (mb1 - 0.5), lcd_z1 - z0,
                Vector(-div_out, mb1 - 0.5, z0)))
            walls.append(Part.makeBox(
                DIV_WALL_T_MM, (mb0 + 0.5) - py0, lcd_z1 - z0,
                Vector(-div_out, py0, z0)))
            walls.append(_tapered_x_wall(
                -outer_out, -mini_out,
                -outer_out, -mini_out - MINI_TAPER_MM,
                mb0, mb1, z0, mini_z1,
            ))
            for ly0 in (lay["mini_plo"] - WALL_T_MM, lay["mini_phi"]):
                walls.append(Part.makeBox(
                    6.7, WALL_T_MM, MINI_HOOK_ROOT_Z1_MM - z0,
                    Vector(-div_out - 6.2, ly0, z0)))
                walls.append(Part.makeBox(
                    6.7, WALL_T_MM, MINI_HOOK_ROOT_Z1_MM - z0,
                    Vector(-mini_out - 0.5, ly0, z0)))
            walls.append(Part.makeBox(
                WALL_T_MM, 10.0, 8.5,
                Vector(-outer_out, -5.0, mini_z1 - 0.5)))

    tub = _fuse_all(walls)

    tools = []

    # Full-width sliding cross-bar through-slots at Y = +/-31.0mm (shifted 1.25mm forward)
    slot_dz = BAR_SLOT_Z1_MM - BAR_SLOT_Z0_MM
    for sy in (+1.0, -1.0):
        sy0 = sy * BAR_SLOT_Y_MM - BAR_SLOT_H_MM / 2.0
        tools.append(Part.makeBox(
            CENTER_WALL_T_MM + 2.0, BAR_SLOT_H_MM, slot_dz,
            Vector(-c_half - 1.0, sy0, BAR_SLOT_Z0_MM),
        ))
        for wx0 in (div_in, -div_out):
            tools.append(Part.makeBox(
                DIV_WALL_T_MM + 2.0, BAR_SLOT_H_MM, slot_dz,
                Vector(wx0 - 1.0, sy0, BAR_SLOT_Z0_MM),
            ))

    # Bilateral Mini button pill slots + status LED dots in BOTH walls per Mini
    btn_z = lay["mini_front_z"] + MINI_BTN_DEPTH_MM
    slot_half = MINI_BTN_PITCH_MM / 2.0 + MINI_BTN_D_MM / 2.0 + BTN_SLOT_EXTRA_MM
    mini_wall_specs = (
        (div_in, DIV_WALL_T_MM),
        (mini_out, WALL_T_MM),
        (-div_out, DIV_WALL_T_MM),
        (-outer_out, WALL_T_MM),
    )
    for wx0, wt in mini_wall_specs:
        tools.append(Part.makeBox(
            wt + 2.0, 2.0 * slot_half - BTN_SLOT_W_MM, BTN_SLOT_W_MM,
            Vector(wx0 - 1.0,
                   -(slot_half - BTN_SLOT_W_MM / 2.0),
                   btn_z - BTN_SLOT_W_MM / 2.0),
        ))
        for sy in (-1.0, 1.0):
            tools.append(Part.makeCylinder(
                BTN_SLOT_W_MM / 2.0, wt + 2.0,
                Vector(wx0 - 1.0, sy * (slot_half - BTN_SLOT_W_MM / 2.0), btn_z),
                Vector(1, 0, 0),
            ))
        tools.append(Part.makeCylinder(
            MINI_LED_D_MM / 2.0, wt + 2.0,
            Vector(wx0 - 1.0, 0.0, btn_z), Vector(1, 0, 0),
        ))

    # Rear tie-loop eyes (axis X)
    for lx in (mini_out, -outer_out):
        tools.append(Part.makeCylinder(
            2.0, WALL_T_MM + 2.0,
            Vector(lx - 1.0, 0.0, mini_z1 + 4.0), Vector(1, 0, 0),
        ))

    return tub.cut(_fuse_all(tools))


def build_side_cable_notches():
    """Widened 40.0mm cable notches on BOTH long walls of every LCD bay (cut post-fuse).

    Center wall: open-rear notch Y in [-20, +20], Z in [2.60, 17.80].
    Divider walls: blind-rear window Y in [-20, +20] for Z in [2.60, 14.70] with
    45-deg chamfers up to Y in [-15, +15] at Z=19.70, preserving an 8.10mm solid
    rear beam on the JetKVM Mini wall (Z=19.70..27.80).
    """
    lay = layout()
    hy = CABLE_NOTCH_H_MM / 2.0  # 20.0mm
    cutters = [
        Part.makeBox(
            CENTER_WALL_T_MM + 2.0, CABLE_NOTCH_H_MM,
            LCD_TUB_Z1_MM - CABLE_NOTCH_Z0_MM + 1.0,
            Vector(-lay["c_half"] - 1.0, -hy, CABLE_NOTCH_Z0_MM),
        )
    ]
    # Divider wall chamfered cable window (Z=2.60..19.70)
    yz_pts = [
        (-hy, CABLE_NOTCH_Z0_MM),
        (+hy, CABLE_NOTCH_Z0_MM),
        (+hy, 14.70),
        (+15.0, 19.70),
        (-15.0, 19.70),
        (-hy, 14.70),
    ]
    for wx0 in (lay["lcd_out"] - 1.0, -lay["div_out"] - 1.0):
        vs = [Vector(wx0, y, z) for y, z in yz_pts]
        vs.append(vs[0])
        cutters.append(Part.Face(Part.makePolygon(vs)).extrude(
            Vector(DIV_WALL_T_MM + 2.0, 0, 0)
        ))

    # 2x centered chamfered bottom USB-C slots (22.0mm wide, Z=2.20..14.50mm)
    # Preserves unbroken continuous rear stiffening beam at Z=14.50..20.00mm
    py0 = lay["panel_y0"]
    hw = BOT_CABLE_SLOT_W_MM / 2.0
    ch = BOT_CABLE_SLOT_Z1_MM - BOT_CABLE_SLOT_CHAMFER_Z0_MM
    for sx in (+1.0, -1.0):
        cx = sx * lay["lcd_mcx"]
        xz_pts = [
            (cx - hw, BOT_CABLE_SLOT_Z0_MM),
            (cx + hw, BOT_CABLE_SLOT_Z0_MM),
            (cx + hw, BOT_CABLE_SLOT_CHAMFER_Z0_MM),
            (cx + hw - ch, BOT_CABLE_SLOT_Z1_MM),
            (cx - hw + ch, BOT_CABLE_SLOT_Z1_MM),
            (cx - hw, BOT_CABLE_SLOT_CHAMFER_Z0_MM),
        ]
        vs = [Vector(x, py0 - 1.0, z) for x, z in xz_pts]
        vs.append(vs[0])
        cutters.append(Part.Face(Part.makePolygon(vs)).extrude(
            Vector(0, BOT_BEAM_H_MM + 2.0, 0)
        ))
    return _fuse_all(cutters)


def build_mini_hooks():
    """4 corner cantilever snap hooks per JetKVM Mini (8 total, positive rear lock)."""
    lay = layout()
    z_root = MINI_HOOK_ROOT_Z1_MM - 0.8
    tooth_z0 = lay["mini_rear_z"] + MINI_HOOK_Z_CLR_MM   # 24.20mm
    tip_z = tooth_z0 + MINI_HOOK_RAMP_RUN_MM             # 26.80mm
    y_mod = MINI_H_MM / 2.0                              # 21.00mm
    parts = []

    for sx in (+1.0, -1.0):
        x_in0 = lay["div_out"] + MINI_HOOK_WALL_GAP_MM
        x_out1 = lay["mini_out"] - MINI_HOOK_WALL_GAP_MM
        x_ranges = [
            (x_in0, x_in0 + MINI_HOOK_W_MM),
            (x_out1 - MINI_HOOK_W_MM, x_out1),
        ]
        if sx < 0:
            x_ranges = [(-x1, -x0) for x0, x1 in x_ranges]

        for x0, x1 in x_ranges:
            for sy in (+1.0, -1.0):
                y_inner = sy * (y_mod + MINI_HOOK_Y_CLR_MM)
                y_outer = sy * (y_mod + MINI_HOOK_Y_CLR_MM + MINI_HOOK_T_MM)
                fy0, fy1 = min(y_inner, y_outer), max(y_inner, y_outer)
                finger = Part.makeBox(
                    x1 - x0, fy1 - fy0, tip_z - z_root,
                    Vector(x0, fy0, z_root),
                )
                y_tooth_base = y_inner + sy * 0.5
                y_tooth_tip = sy * (y_mod - MINI_HOOK_CATCH_MM)
                pts = [
                    (y_tooth_base, tooth_z0),
                    (y_tooth_tip, tooth_z0),
                    (y_tooth_base, tip_z),
                ]
                vs = [Vector(x0, y, z) for y, z in pts]
                vs.append(vs[0])
                tooth = Part.Face(Part.makePolygon(vs)).extrude(
                    Vector(x1 - x0, 0, 0))
                parts.append(finger.fuse(tooth))

    return _fuse_all(parts)


def build_aero_ribs():
    """Rear 50% Alien Meter aerospace gusset ribs + chord stiffening ribs."""
    lay = layout()
    z0 = FACE_T_MM - 0.5
    parts = []
    outer_mid_x = (lay["mini_out"] + lay["outer_out"]) / 2.0  # 106.05
    mb1 = lay["mini_band_y1"]                                 # 24.00

    for sx in (+1.0, -1.0):
        cx = sx * outer_mid_x
        gx0 = cx - GUSSET_THICK_MM / 2.0
        for sy in (+1.0, -1.0):
            y_root = sy * (mb1 - 0.5)
            y_tip = sy * GUSSET_Y_TIP_MM
            pts = [
                (y_root, z0),
                (y_tip, z0),
                (y_tip, FACE_T_MM),
                (y_root, GUSSET_Z_ROOT_MM),
            ]
            vs = [Vector(gx0, y, z) for y, z in pts]
            vs.append(vs[0])
            parts.append(Part.Face(Part.makePolygon(vs)).extrude(
                Vector(GUSSET_THICK_MM, 0, 0)))

            x0, x1 = (CHORD_RIB_X0_MM, lay["outer_out"]) if sx > 0 else (
                -lay["outer_out"], -CHORD_RIB_X0_MM)
            y0, y1 = (CHORD_RIB_Y0_MM, CHORD_RIB_Y1_MM) if sy > 0 else (
                -CHORD_RIB_Y1_MM, -CHORD_RIB_Y0_MM)
            parts.append(Part.makeBox(
                x1 - x0, y1 - y0, CHORD_RIB_Z1_MM - z0,
                Vector(x0, y0, z0),
            ))

    return _fuse_all(parts)


def build_retainer_bar(for_print=True):
    """Full-width rigid sliding cross-bar with T-head stop, dual leaf-spring pads, and detent barb.

    Slides horizontally through all 3 wall slots (Y = +/-31.0mm, Z = 8.90..13.15mm) from +X to -X,
    tying center and both divider walls into a rigid ladder frame without touching JetKVM Minis.

    * +X T-head stop shoulder (X=+64.75..+73.75, Z=9.75..17.50) acts as hard stop + thumb grip.
    * Rigid spine (Z=9.75..12.95) clears nominal 7.80mm (Z=9.60) and oversize 7.90mm LCDs.
    * Dual integrated forward leaf-spring pads (one per LCD bay, crest Z=9.00mm) clear the 8.90mm
      wall slots cleanly during slide-in and apply active preload across uneven bezel tilt.
    * -X split-tip ramped detent barb (catch Z=13.70mm) clicks open past the -64.50 divider wall.
    """
    lay = layout()
    y0 = -BAR_H_MM / 2.0
    dy = BAR_H_MM

    # Main rigid spine (X=-72.50..+64.75, Z=9.75..12.95) + tapered entry nose to X=-74.00
    spine_dz = BAR_SPINE_Z1_MM - BAR_SPINE_Z0_MM
    spine = Part.makeBox(
        64.75 - (-72.50), dy, spine_dz,
        Vector(-72.50, y0, BAR_SPINE_Z0_MM),
    )
    nose_pts = [
        (-72.40, BAR_SPINE_Z0_MM),
        (-72.40, BAR_SPINE_Z1_MM),
        (-74.00, 12.50),
        (-74.00, 10.20),
    ]
    nose_vs = [Vector(x, y0, z) for x, z in nose_pts]
    nose_vs.append(nose_vs[0])
    nose = Part.Face(Part.makePolygon(nose_vs)).extrude(Vector(0, dy, 0))

    # +X T-head stop / thumb pull-tab with 1.5mm chamfers on outer +X corners (0.20mm overlap)
    head_x0 = 64.75
    head_x1 = head_x0 + BAR_HEAD_W_MM
    head_pts = [
        (head_x0 - 0.20, BAR_SPINE_Z0_MM),
        (head_x1 - 1.50, BAR_SPINE_Z0_MM),
        (head_x1, BAR_SPINE_Z0_MM + 1.50),
        (head_x1, BAR_HEAD_Z1_MM - 1.50),
        (head_x1 - 1.50, BAR_HEAD_Z1_MM),
        (head_x0, BAR_HEAD_Z1_MM),
        (head_x0, BAR_SPINE_Z1_MM - 0.20),
        (head_x0 - 0.20, BAR_SPINE_Z1_MM - 0.20),
    ]
    head_vs = [Vector(x, y0, z) for x, z in head_pts]
    head_vs.append(head_vs[0])
    t_head = Part.Face(Part.makePolygon(head_vs)).extrude(Vector(0, dy, 0))

    bar = spine.fuse(nose).fuse(t_head)

    # Cut chamfered relief pockets + fuse smooth cosine leaf-spring pads (one per LCD bay)
    half_span = BAR_PAD_SPAN_MM / 2.0  # 17.0mm
    pocket_cutters = []
    leaf_pads = []
    n_seg = 28
    for sx in (+1.0, -1.0):
        cx = sx * lay["lcd_mcx"]
        pkt_pts = [
            (cx - half_span, 9.50),
            (cx + half_span, 9.50),
            (cx + half_span - 1.10, BAR_PAD_POCKET_Z_MM),
            (cx - half_span + 1.10, BAR_PAD_POCKET_Z_MM),
        ]
        pkt_vs = [Vector(x, y0 - 1.0, z) for x, z in pkt_pts]
        pkt_vs.append(pkt_vs[0])
        pocket_cutters.append(
            Part.Face(Part.makePolygon(pkt_vs)).extrude(Vector(0, dy + 2.0, 0))
        )

        # Leaf arch extends +/-17.5mm (0.5mm solid overlap into spine at each root)
        front_pts = [(cx - half_span - 0.50, BAR_SPINE_Z0_MM)]
        back_pts = [(cx - half_span - 0.50, BAR_SPINE_Z0_MM + BAR_PAD_THICK_MM)]
        bow = BAR_SPINE_Z0_MM - BAR_PAD_CREST_Z_MM
        for i in range(n_seg + 1):
            u = i / n_seg
            x = cx - half_span + BAR_PAD_SPAN_MM * u
            z_f = BAR_SPINE_Z0_MM - bow * 0.5 * (1.0 - math.cos(2.0 * math.pi * u))
            front_pts.append((x, z_f))
            back_pts.append((x, z_f + BAR_PAD_THICK_MM))
        front_pts.append((cx + half_span + 0.50, BAR_SPINE_Z0_MM))
        back_pts.append((cx + half_span + 0.50, BAR_SPINE_Z0_MM + BAR_PAD_THICK_MM))
        pad_pts = front_pts + list(reversed(back_pts))
        pad_vs = [Vector(x, y0, z) for x, z in pad_pts]
        pad_vs.append(pad_vs[0])
        leaf_pads.append(
            Part.Face(Part.makePolygon(pad_vs)).extrude(Vector(0, dy, 0))
        )

    bar = bar.cut(_fuse_all(pocket_cutters)).fuse(_fuse_all(leaf_pads))

    # -X split-tip flex slit + stress-relief hole + ramped rear detent barb
    slit_box = Part.makeBox(
        -57.00 - (-74.50), dy + 2.0, 0.90,
        Vector(-74.50, y0 - 1.0, 10.90),
    )
    slit_cyl = Part.makeCylinder(
        0.45, dy + 2.0,
        Vector(-57.00, y0 - 1.0, 11.35),
        Vector(0, 1, 0),
    )
    barb_pts = [
        (-64.80, 12.80),
        (-66.00, BAR_BARB_Z1_MM),
        (-67.20, BAR_BARB_Z1_MM),
        (-71.20, 12.80),
    ]
    barb_vs = [Vector(x, y0, z) for x, z in barb_pts]
    barb_vs.append(barb_vs[0])
    barb = Part.Face(Part.makePolygon(barb_vs)).extrude(Vector(0, dy, 0))

    bar = bar.cut(slit_box.fuse(slit_cyl)).fuse(barb)
    try:
        bar = bar.removeSplitter()
    except Exception:
        pass

    if for_print:
        # Rotate +90 deg about X so rack Y (bar height 7.80mm) becomes print +Z (flat on Z=0)
        bar.rotate(Vector(0, 0, 0), Vector(1, 0, 0), 90.0)
        bb = bar.BoundBox
        bar.translate(Vector(
            -(bb.XMin + bb.XMax) / 2.0,
            -(bb.YMin + bb.YMax) / 2.0,
            -bb.ZMin,
        ))
    return bar


def build_lcd_test_coupon():
    """Standalone single-bay LCD fit-test coupon (Rev 4 exact geometry).

    Includes 6.00mm center wall, smooth 57.50mm pocket, 4.00mm divider wall,
    1.80mm stepped front recess + 52.0 x 76.0mm window, continuous 20.0mm deep
    bottom beam with 22.0mm chamfered USB-C slot, open top, BOTH long walls
    notched (40.0mm tall, Z>=2.60mm), and Y = +/-31.0mm bar slots (Z=8.90..13.15).
    """
    lay = layout()
    x_min = -lay["c_half"]     # -3.00
    x_max = lay["div_out"]     # +64.50
    w = x_max - x_min          # 67.50mm
    py0, py1 = lay["panel_y0"], lay["panel_y1"]
    z0 = FACE_T_MM - 0.5
    lcd_z1 = LCD_TUB_Z1_MM

    bezel = Part.makeBox(w, PANEL_H_MM, FACE_T_MM, Vector(x_min, py0, 0.0))
    try:
        vert = [
            e for e in bezel.Edges
            if abs(e.BoundBox.XLength) < 1e-6 and abs(e.BoundBox.YLength) < 1e-6
        ]
        bezel = bezel.makeFillet(2.0, vert)
    except Exception:
        pass
    ax = lay["lcd_mcx"] + lay["lcd_ax_off"]
    ay = lay["lcd_ay"]
    bez_cuts = [
        Part.makeBox(
            lay["win_w"], lay["win_h"], FACE_T_MM + 2.0,
            Vector(ax - lay["win_w"] / 2.0, ay - lay["win_h"] / 2.0, -1.0),
        ),
        Part.makeBox(
            lay["lcd_pw"], py1 - lay["lcd_py0"] + 1.0,
            FACE_T_MM - LCD_LIP_T_MM + 1.0,
            Vector(lay["lcd_in"], lay["lcd_py0"], LCD_LIP_T_MM),
        ),
    ]
    bezel = bezel.cut(_fuse_all(bez_cuts))

    bot_yz = [
        (py0, z0),
        (py0 + LCD_BOT_STOP_H_MM, z0),
        (py0 + LCD_BOT_STOP_H_MM, BOT_BEAM_RAMP_Z0_MM),
        (py0 + BOT_BEAM_H_MM, BOT_BEAM_RAMP_Z1_MM),
        (py0 + BOT_BEAM_H_MM, BOT_WALL_Z1_MM),
        (py0, BOT_WALL_Z1_MM),
    ]
    bot_vs = [Vector(x_min, y, z) for y, z in bot_yz]
    bot_vs.append(bot_vs[0])
    bot_beam = Part.Face(Part.makePolygon(bot_vs)).extrude(Vector(w, 0, 0))

    walls = [
        Part.makeBox(CENTER_WALL_T_MM, PANEL_H_MM, lcd_z1 - z0, Vector(x_min, py0, z0)),
        Part.makeBox(DIV_WALL_T_MM, PANEL_H_MM, lcd_z1 - z0, Vector(lay["lcd_out"], py0, z0)),
        bot_beam,
    ]
    coupon = bezel.fuse(_fuse_all(walls))

    # Cut identical 40.0mm open-rear notches, 22mm bottom USB-C slot, and Y=+/-31 bar slots
    hy = CABLE_NOTCH_H_MM / 2.0
    hw = BOT_CABLE_SLOT_W_MM / 2.0
    ch = BOT_CABLE_SLOT_Z1_MM - BOT_CABLE_SLOT_CHAMFER_Z0_MM
    cx = lay["lcd_mcx"]
    bot_xz = [
        (cx - hw, BOT_CABLE_SLOT_Z0_MM),
        (cx + hw, BOT_CABLE_SLOT_Z0_MM),
        (cx + hw, BOT_CABLE_SLOT_CHAMFER_Z0_MM),
        (cx + hw - ch, BOT_CABLE_SLOT_Z1_MM),
        (cx - hw + ch, BOT_CABLE_SLOT_Z1_MM),
        (cx - hw, BOT_CABLE_SLOT_CHAMFER_Z0_MM),
    ]
    bot_c_vs = [Vector(x, py0 - 1.0, z) for x, z in bot_xz]
    bot_c_vs.append(bot_c_vs[0])
    tools = [
        Part.makeBox(
            CENTER_WALL_T_MM + 2.0, CABLE_NOTCH_H_MM,
            lcd_z1 - CABLE_NOTCH_Z0_MM + 1.0,
            Vector(x_min - 1.0, -hy, CABLE_NOTCH_Z0_MM),
        ),
        Part.makeBox(
            DIV_WALL_T_MM + 2.0, CABLE_NOTCH_H_MM,
            lcd_z1 - CABLE_NOTCH_Z0_MM + 1.0,
            Vector(lay["lcd_out"] - 1.0, -hy, CABLE_NOTCH_Z0_MM),
        ),
        Part.Face(Part.makePolygon(bot_c_vs)).extrude(Vector(0, BOT_BEAM_H_MM + 2.0, 0)),
    ]
    slot_dz = BAR_SLOT_Z1_MM - BAR_SLOT_Z0_MM
    for sy in (+1.0, -1.0):
        sy0 = sy * BAR_SLOT_Y_MM - BAR_SLOT_H_MM / 2.0
        tools.append(Part.makeBox(
            CENTER_WALL_T_MM + 2.0, BAR_SLOT_H_MM, slot_dz,
            Vector(x_min - 1.0, sy0, BAR_SLOT_Z0_MM),
        ))
        tools.append(Part.makeBox(
            DIV_WALL_T_MM + 2.0, BAR_SLOT_H_MM, slot_dz,
            Vector(lay["lcd_out"] - 1.0, sy0, BAR_SLOT_Z0_MM),
        ))
    coupon = coupon.cut(_fuse_all(tools))
    try:
        coupon = coupon.removeSplitter()
    except Exception:
        pass
    bb = coupon.BoundBox
    coupon.translate(Vector(-(bb.XMin + bb.XMax) / 2.0, -(bb.YMin + bb.YMax) / 2.0, -bb.ZMin))
    return coupon


def build_label(doc):
    """Optional embossed endpoint text (blank by default)."""
    if not LABEL_TEXT or not HAVE_DRAFT:
        return None
    font_file = _find_display_font()
    if font_file is None:
        print("[!] Warning: no font for label; skipped")
        return None
    try:
        tmp = Draft.makeShapeString(
            String=LABEL_TEXT, FontFile=font_file, Size=10.0, Tracking=0)
        doc.recompute()
        bb = tmp.Shape.BoundBox
        if bb.XLength < 1e-6 or bb.YLength < 1e-6:
            raise ValueError("empty label geometry")
        box_w, box_h = 90.0, 5.2
        s = min(box_w / bb.XLength, box_h / bb.YLength, 2.0)
        tmp.Size = 10.0 * s
        doc.recompute()
        shape = tmp.Shape.copy()
        doc.removeObject(tmp.Name)
        bb = shape.BoundBox
        shape.translate(Vector(
            -(bb.XMin + bb.XMax) / 2.0,
            -39.4 - (bb.YMin + bb.YMax) / 2.0,
            -LABEL_PROUD_MM,
        ))
        return shape.extrude(Vector(0, 0, LABEL_PROUD_MM + 0.1))
    except Exception as err:
        print(f"[!] Warning: label failed ({err}); skipped")
        return None


# ==============================================================================
# FIT CHECKS
# ==============================================================================

def check_fits():
    """Asserts clearances, shifted lips/margins, Omega-clip strain, Mini & truss checks."""
    lay = layout()

    win_top = lay["lcd_ay"] + lay["win_h"] / 2.0
    win_bot = lay["lcd_ay"] - lay["win_h"] / 2.0
    mod_top, mod_bot = lay["lcd_py1"], lay["lcd_py0"]
    act_top = lay["lcd_ay"] + LCD_ACT_H_MM / 2.0
    act_bot = lay["lcd_ay"] - LCD_ACT_H_MM / 2.0

    top_lip = mod_top - win_top
    bot_lip = win_bot - mod_bot
    side_lip_ctr = (LCD_W_MM - lay["win_w"]) / 2.0
    side_lip_worst = side_lip_ctr - LCD_X_CLR_MM
    top_margin = win_top - act_top
    bot_margin = act_bot - win_bot
    side_margin_ctr = (lay["win_w"] - LCD_ACT_W_MM) / 2.0
    side_margin_worst = side_margin_ctr - LCD_X_CLR_MM
    top_border = lay["panel_y1"] - win_top
    bot_border = win_bot - lay["panel_y0"]

    glass_lip = (MINI_GLASS_MM - MINI_WIN_MM) / 2.0
    btn_z = lay["mini_front_z"] + MINI_BTN_DEPTH_MM
    slot_half = MINI_BTN_PITCH_MM / 2.0 + MINI_BTN_D_MM / 2.0 + BTN_SLOT_EXTRA_MM
    open_bottom_span = lay["lcd_pw"] - 2.0 * CORNER_STOP_W_MM

    # Full-width sliding cross-bar & continuous bottom stiffening beam checks
    slot_y_lo = BAR_SLOT_Y_MM - BAR_SLOT_H_MM / 2.0
    slot_y_hi = BAR_SLOT_Y_MM + BAR_SLOT_H_MM / 2.0
    bar_mini_gap = slot_y_lo - lay["mini_band_y1"]
    bar_rear_bridge = LCD_TUB_Z1_MM - BAR_SLOT_Z1_MM
    bar_head_x1 = 64.75 + BAR_HEAD_W_MM
    bar_exit_x0 = -74.00
    bar_gusset_z_at_25 = (
        GUSSET_Z_ROOT_MM
        - (GUSSET_Z_ROOT_MM - FACE_T_MM)
        * (25.0 - (lay["mini_band_y1"] - 0.5))
        / (GUSSET_Y_TIP_MM - (lay["mini_band_y1"] - 0.5))
    )
    bar_gusset_x_abs = (lay["mini_out"] + lay["outer_out"]) / 2.0 - GUSSET_THICK_MM / 2.0
    bar_gusset_clearance = bar_gusset_x_abs - max(abs(bar_head_x1), abs(bar_exit_x0))
    bar_pad_preload = (LCD_LIP_T_MM + LCD_T_MM) - BAR_PAD_CREST_Z_MM
    bar_pad_travel = BAR_PAD_POCKET_Z_MM - (BAR_PAD_CREST_Z_MM + BAR_PAD_THICK_MM)
    bar_pad_strain_pct = (3.0 * BAR_PAD_THICK_MM * 0.70 / ((BAR_PAD_SPAN_MM / 2.0) ** 2)) * 100.0
    bar_barb_deflect = BAR_BARB_Z1_MM - BAR_SLOT_Z1_MM
    bar_barb_strain_pct = (1.5 * 1.15 * bar_barb_deflect / (9.0 ** 2)) * 100.0
    bot_rear_beam_depth = BOT_WALL_Z1_MM - BOT_CABLE_SLOT_Z1_MM
    bot_flank_wall_w = (lay["lcd_pw"] - BOT_CABLE_SLOT_W_MM) / 2.0

    # Mini corner snap-hook checks
    mini_tooth_z0 = lay["mini_rear_z"] + MINI_HOOK_Z_CLR_MM
    mini_tip_z = mini_tooth_z0 + MINI_HOOK_RAMP_RUN_MM
    mini_free_len = mini_tooth_z0 - MINI_HOOK_ROOT_Z1_MM
    mini_strain_pct = (1.5 * MINI_HOOK_T_MM * MINI_HOOK_CATCH_MM / (mini_free_len ** 2)) * 100.0
    mini_deflected_y = MINI_H_MM / 2.0 + MINI_HOOK_Y_CLR_MM + MINI_HOOK_T_MM + MINI_HOOK_CATCH_MM
    mini_truss_gap = TRUSS_Y0_MM - mini_deflected_y
    mini_center_cable_span = lay["mini_pw"] - 2.0 * (MINI_HOOK_WALL_GAP_MM + MINI_HOOK_W_MM)

    print(f"[Fit] Panel {PANEL_W_MM:.1f} x {PANEL_H_MM:.1f}mm | Tray outer "
          f"{lay['tx1'] - lay['tx0']:.1f}mm (rails {RAIL_CLEAR_MM:.0f}mm, "
          f"spare {(RAIL_CLEAR_MM - (lay['tx1'] - lay['tx0'])) / 2.0:.2f}mm/side)")
    print(f"[Fit] LCD caliper {LCD_W_MM:.2f} x {LCD_H_MM:.2f} x {LCD_T_MM:.2f}mm -> "
          f"pocket {lay['lcd_pw']:.2f}mm wide (+{LCD_X_CLR_MM:.2f}/side), "
          f"Y={lay['lcd_py0']:.2f}..{lay['lcd_py1']:.2f} (open top, 0.46mm under plate)")
    print(f"[Fit] LCD window {lay['win_w']:.1f} x {lay['win_h']:.1f}mm at ay={lay['lcd_ay']:+.2f}mm "
          f"| lips T:{top_lip:.2f} B:{bot_lip:.2f} LR_ctr:{side_lip_ctr:.2f} LR_worst:{side_lip_worst:.2f} | "
          f"margins T:{top_margin:.2f} B:{bot_margin:.2f} LR_worst:{side_margin_worst:.2f}")
    print(f"[Fit] Bottom beam: slot={BOT_CABLE_SLOT_W_MM:.1f}mm (Z={BOT_CABLE_SLOT_Z0_MM:.2f}.."
          f"{BOT_CABLE_SLOT_Z1_MM:.2f}), flank_wall={bot_flank_wall_w:.2f}mm/side, "
          f"rear_beam={bot_rear_beam_depth:.2f}mm x {BOT_BEAM_H_MM:.2f}mm")
    print(f"[Fit] Cross-bar: slot Z={BAR_SLOT_Z0_MM:.2f}..{BAR_SLOT_Z1_MM:.2f}mm, "
          f"mini_gap={bar_mini_gap:.2f}mm, rear_bridge={bar_rear_bridge:.2f}mm, "
          f"pad_preload={bar_pad_preload:.2f}mm (travel={bar_pad_travel:.2f}mm), "
          f"pad_strain={bar_pad_strain_pct:.2f}%, barb_strain={bar_barb_strain_pct:.2f}%, "
          f"gusset_Z25={bar_gusset_z_at_25:.2f}mm, seated_gusset_clr={bar_gusset_clearance:.2f}mm")
    print(f"[Fit] Mini pocket {lay['mini_pw']:.2f}mm (+{MINI_POCKET_CLR_MM:.2f}/side) | "
          f"hooks tooth_z0={mini_tooth_z0:.1f} strain={mini_strain_pct:.2f}% "
          f"truss_gap={mini_truss_gap:.2f}mm cable_span={mini_center_cable_span:.1f}mm")

    checks = [
        ("standard 88.1mm 2U panel height", abs(PANEL_H_MM - 88.1) < 1e-6),
        ("tray fits between 222mm rails",
         lay["tx0"] > -RAIL_CLEAR_MM / 2.0 and lay["tx1"] < RAIL_CLEAR_MM / 2.0),
        ("LCD loose horizontal clearance >= 0.60/side", LCD_X_CLR_MM >= 0.60),
        ("LCD 86.24mm sits completely inside 88.1mm panel (open top)",
         lay["lcd_py0"] > lay["panel_y0"] and lay["lcd_py1"] < lay["panel_y1"] - 0.30),
        ("bottom USB-C slot >= 20.0mm & flank walls >= 16.0mm",
         BOT_CABLE_SLOT_W_MM >= 20.0 and bot_flank_wall_w >= 16.0),
        ("continuous bottom rear stiffening beam >= 5.0mm deep",
         bot_rear_beam_depth >= 5.0),
        ("bottom beam 45-deg ramp clears oversize 8.30mm LCD",
         BOT_BEAM_RAMP_Z0_MM >= LCD_LIP_T_MM + 8.30 + 0.30),
        ("LCD window lips >= 1.0mm worst-case shifted",
         min(top_lip, bot_lip, side_lip_worst) >= LIP_MIN_MM - 1e-6),
        ("LCD active margins >= 0.8mm worst-case shifted",
         min(top_margin, bot_margin, side_margin_worst) >= ACTIVE_MARGIN_MIN_MM - 1e-6),
        ("LCD window borders inside panel >= 1.5mm",
         min(top_border, bot_border) >= 1.5),
        ("cross-bar slot clears Mini band >= 2.0mm", bar_mini_gap >= 2.0),
        ("cross-bar slot clears cable notch >= 6.0mm",
         slot_y_lo - (CABLE_NOTCH_H_MM / 2.0) >= 6.0),
        ("LCD stepped lip >= 1.6mm & clears rear port",
         LCD_LIP_T_MM >= 1.60 and CABLE_NOTCH_Z0_MM >= 2.40),
        ("LCD-to-LCD center gap >= 7.0mm & LCD-to-Mini >= 5.0mm",
         CENTER_WALL_T_MM + 2.0 * LCD_X_CLR_MM >= 7.0
         and DIV_WALL_T_MM + LCD_X_CLR_MM + MINI_POCKET_CLR_MM >= 5.0),
        ("cross-bar slot rear wall bridge >= 3.0mm", bar_rear_bridge >= 3.0),
        ("gusset rib clears bar slide-in corridor (Z_gusset@25 < slot_z0 - 0.5)",
         bar_gusset_z_at_25 < BAR_SLOT_Z0_MM - 0.50),
        ("cross-bar pad crest clears slot Z0 >= 0.08mm & travel covers 8.00mm LCD",
         BAR_PAD_CREST_Z_MM >= BAR_SLOT_Z0_MM + 0.08
         and bar_pad_travel >= (LCD_LIP_T_MM + 8.00) - BAR_PAD_CREST_Z_MM),
        ("cross-bar leaf-pad bending strain < 1.5%", bar_pad_strain_pct < 1.5),
        ("cross-bar exit barb latch strain < 1.5%", bar_barb_strain_pct < 1.5),
        ("seated cross-bar clears outer gussets >= 25.0mm", bar_gusset_clearance >= 25.0),
        ("Mini pocket strictly >= Rev 1 (42.80mm)", lay["mini_pw"] >= 42.80),
        ("Mini glass lip >= 1.0mm all around", glass_lip >= LIP_MIN_MM - 1e-6),
        ("Mini button slot inside wall",
         btn_z - BTN_SLOT_W_MM / 2.0 > FACE_T_MM
         and btn_z + BTN_SLOT_W_MM / 2.0 < lay["mini_z1"]
         and slot_half < lay["mini_phi"]),
        ("Mini button slot covers buttons",
         slot_half > MINI_BTN_PITCH_MM / 2.0 + MINI_BTN_D_MM / 2.0),
        ("rack slots inside panel with >= 1.5mm horiz & >= 1.2mm vert web",
         PANEL_W_MM / 2.0 - (HOLE_DX_MM / 2.0 + RACK_HOLE_D_MM / 2.0
                             + RACK_SLOT_EXTRA_MM / 2.0) >= 1.5
         and PANEL_H_MM / 2.0 - (HOLE_DY_MM / 2.0 + RACK_HOLE_D_MM / 2.0) >= 1.2),
        ("vent bay clear of Mini ledges & panel edge",
         TRUSS_Y0_MM > lay["mini_band_y1"] + 2.0
         and TRUSS_Y1_MM < CHORD_RIB_Y0_MM - 0.5
         and TRUSS_X0_MM > lay["div_out"] + 3.0
         and TRUSS_X1_MM < lay["mini_out"] - 3.0),
        ("chord rib clear of divider wall",
         CHORD_RIB_X0_MM > lay["div_out"]),
        ("rear ear pocket clear of RackStud slots & edge",
         EAR_POCKET_HY_MM < HOLE_DY_MM / 2.0 - RACK_HOLE_D_MM / 2.0 - 3.0
         and EAR_POCKET_X1_MM < PANEL_W_MM / 2.0 - 3.0
         and EAR_POCKET_X0_MM > lay["outer_out"] + 4.0),
        ("Mini hook flex gap >= 0.6mm & strain < 2.5%",
         MINI_HOOK_WALL_GAP_MM >= 0.6 and mini_strain_pct < 2.5),
        ("Mini hook catch behind rear & clear of truss >= 2.0mm",
         mini_tooth_z0 > lay["mini_rear_z"] and mini_tip_z < lay["mini_z1"]
         and mini_truss_gap >= 2.0),
        ("Mini open center cable span >= 30.0mm",
         mini_center_cable_span >= 30.0),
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

def _export_shape(shape, doc, obj_name, export_stem, export_dir, lin_def=0.08, ang_def=0.25):
    n_solids = len(shape.Solids)
    is_manifold = n_solids == 1
    print(f"[{'OK' if is_manifold else 'FAIL'}] {obj_name} : "
          f"{'Solid Manifold' if is_manifold else f'{n_solids} solids'} | "
          f"Volume: {shape.Volume / 1000.0:7.2f} cm3")
    if not is_manifold:
        raise ValueError(f"{obj_name} is not one solid; inspect!")
    bb = shape.BoundBox
    print(f"[OK] BBox: {bb.XLength:.2f} x {bb.YLength:.2f} x {bb.ZLength:.2f}mm "
          f"(Y: {bb.YMin:.2f} .. {bb.YMax:.2f}, Z: {bb.ZMin:.2f} .. {bb.ZMax:.2f})")

    if LIVE_ITERATION:
        return
    step_path = os.path.join(export_dir, f"{export_stem}.step")
    stl_path = os.path.join(export_dir, f"{export_stem}.stl")
    shape.exportStep(step_path)
    mesh = MeshPart.meshFromShape(
        shape, LinearDeflection=lin_def, AngularDeflection=ang_def)
    mesh.write(stl_path)
    print(f"[Exported] STEP: {step_path}")
    print(f"[Exported] STL : {stl_path}")


def _build_and_export_style(doc, base_bezel, shared_rear, label_shape, vent_style, script_dir):
    doc_name = "Rack_2U_DualLCD_DualKVM"
    tag = VENT_STYLE_TAGS[vent_style]
    suffix = f"_{tag}" if tag else ""
    export_stem = f"{doc_name}{suffix}_Plate"
    obj_name = f"Tray_Plate{suffix}"

    print(f"\n--- Building vent style: {vent_style} ({export_stem}) ---")
    bezel = build_vents_and_pockets(base_bezel, vent_style=vent_style)
    tray = bezel.fuse(shared_rear).cut(build_side_cable_notches())
    if label_shape is not None:
        tray = tray.fuse(label_shape)
    try:
        tray = tray.removeSplitter()
    except Exception:
        pass

    bb = tray.BoundBox
    if not (abs(bb.YLength - PANEL_H_MM) < 0.05
            and abs(bb.YMin + PANEL_H_MM / 2.0) < 0.05
            and abs(bb.YMax - PANEL_H_MM / 2.0) < 0.05):
        raise ValueError(
            f"height check failed for {obj_name}: Y={bb.YMin:.2f}..{bb.YMax:.2f} "
            f"(expected +/-{PANEL_H_MM / 2.0:.2f})"
        )

    feat = doc.addObject("Part::Feature", obj_name)
    feat.Shape = tray
    try:
        if feat.ViewObject is not None:
            feat.ViewObject.ShapeColor = (0.16, 0.16, 0.18)
    except Exception:
        pass
    doc.recompute()

    export_dir = os.path.join(script_dir, "exports")
    os.makedirs(export_dir, exist_ok=True)
    if vent_style == "truss" and not LIVE_ITERATION:
        fcstd_path = os.path.join(script_dir, f"{doc_name}.FCStd")
        doc.saveAs(fcstd_path)
        print(f"[Saved] Native FreeCAD Document: {fcstd_path}")

    _export_shape(tray, doc, obj_name, export_stem, export_dir)


def main():
    print("==================================================================")
    print("10in Rack 2U Dual Vertical 3.5in LCD + Dual JetKVM Mini (Rev 4)")
    print(f"Vent Style Request: {VENT_STYLE}")
    print("==================================================================")
    check_fits()

    if VENT_STYLE == "all":
        styles = list(VENT_STYLE_ORDER)
    elif VENT_STYLE in VENT_STYLE_TAGS:
        styles = [VENT_STYLE]
    else:
        raise ValueError(
            f"Invalid RACK_VENT_STYLE='{VENT_STYLE}'. "
            f"Choose from: all, {', '.join(VENT_STYLE_ORDER)}"
        )

    doc_name = "Rack_2U_DualLCD_DualKVM"
    try:
        doc = FreeCAD.getDocument(doc_name)
        for obj in list(doc.Objects):
            try:
                doc.removeObject(obj.Name)
            except Exception:
                pass
    except Exception:
        doc = FreeCAD.newDocument(doc_name)

    base_bezel = build_bezel()
    tub = build_tub()
    mini_hooks = build_mini_hooks()
    ribs = build_aero_ribs()
    shared_rear = tub.fuse(mini_hooks).fuse(ribs)
    label_shape = build_label(doc)

    for style in styles:
        for obj in list(doc.Objects):
            try:
                doc.removeObject(obj.Name)
            except Exception:
                pass
        _build_and_export_style(doc, base_bezel, shared_rear, label_shape, style, _THIS_DIR)

    # Always export full-width sliding cross-bar + single-bay LCD test coupon
    export_dir = os.path.join(_THIS_DIR, "exports")
    os.makedirs(export_dir, exist_ok=True)
    print("\n--- Building Full-Width Sliding Retainer Bar (flat print) ---")
    bar_shape = build_retainer_bar(for_print=True)
    _export_shape(
        bar_shape, doc, "LCD_Retainer_Bar",
        "Rack_2U_DualLCD_DualKVM_RetainerBar", export_dir,
        lin_def=0.05, ang_def=0.20,
    )

    print("\n--- Building Single-Bay LCD Fit-Test Coupon ---")
    coupon_shape = build_lcd_test_coupon()
    _export_shape(
        coupon_shape, doc, "LCD_Test_Coupon",
        "Rack_2U_DualLCD_DualKVM_LCD_TestCoupon", export_dir,
        lin_def=0.08, ang_def=0.25,
    )

    print("==================================================================")


main()
