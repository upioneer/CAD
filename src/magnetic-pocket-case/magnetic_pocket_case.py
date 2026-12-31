#!/usr/bin/env python3
"""
Parametric Magnetic Pocket Case (cad-tools v20 compliant)
=========================================================

Symmetric clamshell EDC organizer with mix-and-match lids, scalloped tactical
grip ribs, interlocking stepped perimeter tongue-and-groove (locks pocket
shear), and fully embedded permanent neodymium magnets inserted mid-print via
pause-at-layer.

Every lid variant shares the exact same rim, groove, internal cradles, and
embedded magnet layout so any lid snaps cleanly onto any base of the same
channel count and magnet layout:
  1. classic         : Solid scalloped shell (0% Alien, pocket-sealed)
  2. fleur_cutout    : Sharp symmetric Fleur-de-Lis negative-space cutout
  3. fleur_2color     : 0.60mm debossed double-bordered Fleur-de-Lis for easy
                        single-extruder 2-color layer swap (sealed)
  4. fleur_2color_nfc : Same double-bordered crest lid + internal pause-in-place
                        1" NFC tag sticker pocket (26.4 x 0.60mm, Z=1.40..2.00)
  5. lightning_topo   : 75% Alien forked-lightning Voronoi exo-skeleton

Each generated model variant is written into its own channel-tagged subfolder:
  <out-dir>/<N>ch-<style>/
    pocket_case_<N>ch_base.stl
    pocket_case_<N>ch_lid_<style>.stl
    pocket_case_<N>ch_fit_coupon.stl
    metrics.json

CLI Examples:
  python src/magnetic-pocket-case/magnetic_pocket_case.py
  python src/magnetic-pocket-case/magnetic_pocket_case.py --channels 4 --magnets 4 --styles fleur_2color
  python src/magnetic-pocket-case/magnetic_pocket_case.py --channels 5 --dia 14.0 --length 108 --taper 0.68
  python src/magnetic-pocket-case/magnetic_pocket_case.py --mag-dia 8.0 --mag-height 3.0 --layer-height 0.16 --styles classic,lightning_topo
"""

from __future__ import annotations

import argparse
import json
import math
import os
import struct
import time
from typing import Dict, List, Tuple

import manifold3d
import numpy as np

# ===========================================================================
# DEFAULT PARAMETRIC CONFIGURATION (overridable via CLI flags or env vars)
# ===========================================================================
CHANNEL_COUNT       = int(os.environ.get("POCKET_CASE_CHANNELS", "6"))
CHANNEL_DIA_MM      = float(os.environ.get("POCKET_CASE_DIA_MM", "15.875"))     # 5/8 in
CHANNEL_LEN_MM      = float(os.environ.get("POCKET_CASE_LEN_MM", "101.6"))      # 4.0 in
CHANNEL_TAPER_RATIO = float(os.environ.get("POCKET_CASE_TAPER", "1.0"))         # 1.0=straight; <1.0=alternating cones
DIVIDER_T_MM        = 1.80                                                      # internal cradle divider walls
PERIM_WALL_MM       = 5.60                                                      # houses 2.30mm groove + 1.65mm cheeks
Z_FLOOR_MM          = 2.60                                                      # solid back/front skin under channels

# Embedded permanent neodymium magnets (pause-at-layer print-in-place)
MAGNET_DIA_MM       = float(os.environ.get("POCKET_CASE_MAG_DIA_MM", "10.0"))
MAGNET_H_MM         = float(os.environ.get("POCKET_CASE_MAG_H_MM", "0.95"))
MAGNET_COUNT        = int(os.environ.get("POCKET_CASE_MAG_COUNT", "6"))         # 4 (corners) or 6 (corners + mid-ends)
MAGNET_XY_CLR_MM    = 0.45                                                      # diametral drop-in clr -> +0.45mm pocket
MAGNET_Z_HEADROOM   = 0.25                                                      # nozzle clearance above magnet
MAGNET_SKIN_MM      = float(os.environ.get("POCKET_CASE_MAG_SKIN_MM", "0.40"))  # sealing layers over magnet
LAYER_H_MM          = float(os.environ.get("POCKET_CASE_LAYER_H_MM", "0.20"))   # slicer layer height

# Interlocking stepped perimeter tongue-and-groove (v20 PETG calibrated)
LIP_T_MM            = 1.60                                                      # base tongue wall thickness
LIP_H_MM            = 1.60                                                      # base tongue height above Z=HALF_H_MM
LIP_CLR_MM          = 0.35                                                      # +0.35mm/side perp groove clr -> 2.30mm groove
LIP_Z_CLR_MM        = 0.40                                                      # groove depth 2.00mm -> rims seat dead flush
LIP_BEVEL_MM        = 0.40                                                      # 45 deg top lead-in bevel on tongue
BOT_BEVEL_MM        = 0.40                                                      # 45 deg bottom elephant-foot miter bevel

# 2-color deboss depth (layers 1..3 at 0.20mm)
OUTLINE_DEBOSS_MM   = 0.60

# Embedded NFC tag sticker pocket inside lid (optional fleur_2color_nfc style)
NFC_DIA_MM          = float(os.environ.get("POCKET_CASE_NFC_DIA_MM", "25.4"))   # 1.0 in nominal sticker
NFC_XY_CLR_MM       = 1.00                                                      # +1.00mm diametral drop-in clr -> 26.40mm
NFC_POCKET_H_MM     = float(os.environ.get("POCKET_CASE_NFC_H_MM", "0.60"))     # 3 layers @ 0.20mm (~0.40mm headroom)
NFC_FLOOR_MM        = 0.80                                                      # 4 solid Color B layers above deboss

GROOVE_CORNER_R     = 3.0
BODY_CORNER_R       = 5.0
DEFAULT_STYLES      = ("classic", "fleur_cutout", "fleur_2color", "lightning_topo")
VALID_STYLES        = ("classic", "fleur_cutout", "fleur_2color", "fleur_2color_nfc", "lightning_topo")

# Derived layout globals (populated by recompute_derived())
R_CH            = 0.0
BODY_W          = 0.0
BODY_L          = 0.0
GROOVE_W        = 0.0
GROOVE_L        = 0.0
HALF_H_MM       = 0.0
MAG_POCKET_D    = 0.0
MAG_POCKET_R    = 0.0
BOSS_R          = 0.0
MAG_POCKET_Z1   = 0.0
MAG_POCKET_Z0   = 0.0
PAUSE_LAYER     = 0
NFC_POCKET_D    = 0.0
NFC_POCKET_R    = 0.0
NFC_POCKET_Z0   = 0.0
NFC_POCKET_Z1   = 0.0
NFC_PAUSE_LAYER = 0

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_EXPORTS_DIR = os.path.join(HERE, "exports")
PREVIEWS_DIR = os.path.join(HERE, "previews")


def recompute_derived() -> None:
    """Recompute all dependent dimensions and pause-layer height from top-level params."""
    global R_CH, BODY_W, BODY_L, GROOVE_W, GROOVE_L, HALF_H_MM
    global MAG_POCKET_D, MAG_POCKET_R, BOSS_R, MAG_POCKET_Z1, MAG_POCKET_Z0, PAUSE_LAYER
    global NFC_POCKET_D, NFC_POCKET_R, NFC_POCKET_Z0, NFC_POCKET_Z1, NFC_PAUSE_LAYER

    if CHANNEL_COUNT < 1:
        raise ValueError("--channels must be >= 1")
    if MAGNET_COUNT not in (4, 6):
        raise ValueError("--magnets must be 4 or 6")
    if not (0.50 <= CHANNEL_TAPER_RATIO <= 1.0):
        raise ValueError("--taper must be between 0.50 and 1.00")
    if LAYER_H_MM <= 0.0:
        raise ValueError("--layer-height must be > 0")

    R_CH = 0.5 * CHANNEL_DIA_MM
    BODY_W = CHANNEL_COUNT * CHANNEL_DIA_MM + (CHANNEL_COUNT - 1) * DIVIDER_T_MM + 2.0 * PERIM_WALL_MM
    BODY_L = CHANNEL_LEN_MM + 2.0 * PERIM_WALL_MM
    GROOVE_W = BODY_W - PERIM_WALL_MM
    GROOVE_L = BODY_L - PERIM_WALL_MM

    # Round half-height up to an exact multiple of slicer layer height (min space for magnet pocket + 1.2mm floor)
    min_h_for_mag = MAGNET_SKIN_MM + MAGNET_H_MM + MAGNET_Z_HEADROOM + 1.20
    raw_half_h = max(Z_FLOOR_MM + R_CH, min_h_for_mag)
    HALF_H_MM = round(math.ceil(raw_half_h / LAYER_H_MM - 1e-9) * LAYER_H_MM, 4)

    MAG_POCKET_D = MAGNET_DIA_MM + MAGNET_XY_CLR_MM
    MAG_POCKET_R = 0.5 * MAG_POCKET_D
    BOSS_R = MAG_POCKET_R + 2.40  # >= 2.40mm outer PETG rim wall (6 perims @ 0.4mm)

    MAG_POCKET_Z1 = round(HALF_H_MM - MAGNET_SKIN_MM, 4)
    MAG_POCKET_Z0 = round(MAG_POCKET_Z1 - (MAGNET_H_MM + MAGNET_Z_HEADROOM), 4)
    PAUSE_LAYER = int(round(MAG_POCKET_Z1 / LAYER_H_MM)) + 1

    NFC_POCKET_D = round(NFC_DIA_MM + NFC_XY_CLR_MM, 4)
    NFC_POCKET_R = 0.5 * NFC_POCKET_D
    NFC_POCKET_Z0 = round(OUTLINE_DEBOSS_MM + NFC_FLOOR_MM, 4)
    NFC_POCKET_Z1 = round(NFC_POCKET_Z0 + NFC_POCKET_H_MM, 4)
    NFC_PAUSE_LAYER = int(round(NFC_POCKET_Z1 / LAYER_H_MM)) + 1
    if NFC_POCKET_Z1 > HALF_H_MM - R_CH - 0.40:
        raise ValueError(
            f"NFC pocket roof Z={NFC_POCKET_Z1:.2f}mm encroaches on channel floor "
            f"Z={HALF_H_MM - R_CH:.2f}mm (needs >= 0.40mm solid wall)."
        )


def channel_centers_x() -> List[float]:
    start = -0.5 * BODY_W + PERIM_WALL_MM + R_CH
    pitch = CHANNEL_DIA_MM + DIVIDER_T_MM
    return [start + i * pitch for i in range(CHANNEL_COUNT)]


def magnet_centers_xy() -> List[Tuple[float, float]]:
    # Maintain >= 2.50mm solid PETG wall between magnet pocket and perimeter groove outer edge
    off_c = max(2.60, MAG_POCKET_R - 2.625)
    cx = 0.5 * BODY_W + off_c
    cy = 0.5 * BODY_L + off_c
    pts = [(-cx, -cy), (+cx, -cy), (+cx, +cy), (-cx, +cy)]
    if MAGNET_COUNT == 6:
        mid_off = max(6.20, MAG_POCKET_R + 0.975)
        pts.extend([(0.0, -(0.5 * BODY_L + mid_off)), (0.0, +(0.5 * BODY_L + mid_off))])
    return pts


# ===========================================================================
# 2D POLYGON & EXACT MITER-BEVEL HELPERS (ZERO CONVEX-HULL ON CONCAVE SHAPES)
# ===========================================================================
def _clean_ccw(pts: List[Tuple[float, float]], eps: float = 1e-4) -> List[List[float]]:
    out: List[List[float]] = []
    for px, py in pts:
        if not out or math.hypot(px - out[-1][0], py - out[-1][1]) > eps:
            out.append([float(px), float(py)])
    if len(out) > 2 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= eps:
        out.pop()
    a2 = sum(out[i][0] * out[(i + 1) % len(out)][1] - out[(i + 1) % len(out)][0] * out[i][1] for i in range(len(out)))
    if a2 < 0.0:
        out.reverse()
    return out


def _rounded_rect_pts(w: float, l: float, r: float, segs_corner: int = 10) -> List[List[float]]:
    hw, hl = 0.5 * w - r, 0.5 * l - r
    corners = [(+hw, +hl, 0.0), (-hw, +hl, 90.0), (-hw, -hl, 180.0), (+hw, -hl, 270.0)]
    pts = []
    for cx, cy, a0 in corners:
        for k in range(segs_corner + 1):
            a = math.radians(a0 + 90.0 * k / segs_corner)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return _clean_ccw(pts)


def _rounded_rect_cs(w: float, l: float, r: float, segs_corner: int = 10) -> manifold3d.CrossSection:
    return manifold3d.CrossSection([_rounded_rect_pts(w, l, r, segs_corner)])


def _offset_poly_inward_miter(pts_ccw: List[List[float]], dist: float) -> List[List[float]]:
    n = len(pts_ccw)
    out = []
    for i in range(n):
        pp, pc, pn = pts_ccw[(i - 1) % n], pts_ccw[i], pts_ccw[(i + 1) % n]
        dx1, dy1 = pc[0] - pp[0], pc[1] - pp[1]
        dx2, dy2 = pn[0] - pc[0], pn[1] - pc[1]
        l1 = max(math.hypot(dx1, dy1), 1e-9)
        l2 = max(math.hypot(dx2, dy2), 1e-9)
        n1x, n1y = -dy1 / l1, dx1 / l1
        n2x, n2y = -dy2 / l2, dx2 / l2
        bx, by = n1x + n2x, n1y + n2y
        denom = max(bx * n1x + by * n1y, 0.35)
        out.append([pc[0] + dist * bx / denom, pc[1] + dist * by / denom])
    return out


def _extrude_with_bevels(
    cs: manifold3d.CrossSection,
    z0: float,
    z1: float,
    bot_bev: float = 0.0,
    top_bev: float = 0.0,
) -> manifold3d.Manifold:
    """Extrudes a CrossSection with exact 45 deg miter bevels (no convex hull!)."""
    polys = cs.to_polygons()
    if len(polys) == 1 and (bot_bev > 0.0 or top_bev > 0.0):
        pts = _clean_ccw([(p[0], p[1]) for p in polys[0]])
        n = len(pts)
        rings: List[Tuple[List[List[float]], float]] = []
        if bot_bev > 0.0:
            rings.append((_offset_poly_inward_miter(pts, bot_bev), z0))
            rings.append((pts, z0 + bot_bev))
        else:
            rings.append((pts, z0))
        if top_bev > 0.0:
            rings.append((pts, z1 - top_bev))
            rings.append((_offset_poly_inward_miter(pts, top_bev), z1))
        else:
            rings.append((pts, z1))
        verts = np.vstack([np.array([[p[0], p[1], zr] for p in rp], dtype=np.float32) for rp, zr in rings])
        bot_t = np.asarray(manifold3d.triangulate([rings[0][0]]), dtype=np.uint32)[:, [0, 2, 1]]
        top_off = (len(rings) - 1) * n
        top_t = np.asarray(manifold3d.triangulate([rings[-1][0]]), dtype=np.uint32) + top_off
        side_t = []
        for ri in range(len(rings) - 1):
            a0 = ri * n
            b0 = (ri + 1) * n
            for i in range(n):
                j = (i + 1) % n
                side_t.append([a0 + i, a0 + j, b0 + j])
                side_t.append([a0 + i, b0 + j, b0 + i])
        tris = np.vstack([bot_t, top_t, np.asarray(side_t, dtype=np.uint32)])
        m = manifold3d.Manifold(manifold3d.Mesh(vert_properties=verts, tri_verts=tris))
        if m.status() != manifold3d.Error.NoError:
            raise RuntimeError(f"Miter bevel extrusion error: {m.status()}")
        return m
    return manifold3d.Manifold.extrude(cs, z1 - z0).translate([0.0, 0.0, z0])


def _extrude_ring_top_bevel(outer_cs: manifold3d.CrossSection, inner_cs: manifold3d.CrossSection, z0: float, z1: float, top_bev: float) -> manifold3d.Manifold:
    """Watertight ring (outer - inner) with smooth 45 deg top lead-in bevel on both edges."""
    ring = outer_cs - inner_cs
    body = manifold3d.Manifold.extrude(ring, (z1 - top_bev + 0.04) - z0).translate([0.0, 0.0, z0])
    out_p = _clean_ccw([(p[0], p[1]) for p in outer_cs.to_polygons()[0]])
    in_p = _clean_ccw([(p[0], p[1]) for p in inner_cs.to_polygons()[0]])
    out_top = _offset_poly_inward_miter(out_p, top_bev)
    in_top = _offset_poly_inward_miter(in_p, -top_bev)

    def _frustum(p_b: List[List[float]], p_t: List[List[float]], zb: float, zt: float) -> manifold3d.Manifold:
        n = len(p_b)
        vb = np.array([[p[0], p[1], zb] for p in p_b], dtype=np.float32)
        vt = np.array([[p[0], p[1], zt] for p in p_t], dtype=np.float32)
        bt = np.asarray(manifold3d.triangulate([p_b]), dtype=np.uint32)[:, [0, 2, 1]]
        tt = np.asarray(manifold3d.triangulate([p_t]), dtype=np.uint32) + n
        st = []
        for i in range(n):
            j = (i + 1) % n
            st.append([i, j, n + j])
            st.append([i, n + j, n + i])
        return manifold3d.Manifold(manifold3d.Mesh(vert_properties=np.vstack([vb, vt]), tri_verts=np.vstack([bt, tt, np.asarray(st, dtype=np.uint32)])))

    top_band = _frustum(out_p, out_top, z1 - top_bev, z1) - _frustum(in_p, in_top, z1 - top_bev - 0.05, z1 + 0.05)
    collar = manifold3d.Manifold.extrude(ring, 0.12).translate([0.0, 0.0, z1 - top_bev - 0.06])
    return body + collar + top_band


# ===========================================================================
# OUTER BODY SILHOUETTE (SCALLOPED GRIP + 4 OR 6 FLARED MAGNET LUGS)
# ===========================================================================
def build_outer_cs() -> manifold3d.CrossSection:
    cs = _rounded_rect_cs(BODY_W, BODY_L, BODY_CORNER_R, segs_corner=12)

    hw = 0.5 * BODY_W
    scallop_y = max(12.0, 0.5 * BODY_L - 16.0)
    n_sc = 64
    for sx in (-1.0, +1.0):
        pts = [(sx * (hw - 2.0), -scallop_y)]
        for k in range(n_sc + 1):
            u = k / float(n_sc)
            y = -scallop_y + 2.0 * scallop_y * u
            env = math.sin(math.pi * u) ** 0.7
            bump = 1.55 * env * (0.5 + 0.5 * math.sin(2.0 * math.pi * 3.0 * u - 0.5 * math.pi))
            pts.append((sx * (hw + bump), y))
        pts.append((sx * (hw - 2.0), +scallop_y))
        cs = cs + manifold3d.CrossSection([_clean_ccw(pts)])

    for mx, my in magnet_centers_xy():
        boss = manifold3d.CrossSection.circle(BOSS_R, 36).translate([mx, my])
        bx = mx * 0.89 if abs(mx) > 1.0 else 0.0
        by = my * 0.89 if abs(my) > 1.0 else 0.0
        neck = manifold3d.CrossSection.circle(BOSS_R * 1.05, 28).translate([bx, by])
        cs = cs + manifold3d.CrossSection.hull(boss + neck)

    cs = cs.offset(0.8, manifold3d.JoinType.Round).offset(-0.8, manifold3d.JoinType.Round)
    return cs.simplify(0.08)


# ===========================================================================
# EXACT SYMMETRIC HERALDIC FLEUR-DE-LIS & 75% LIGHTNING-VORONOI ARTWORK
# ===========================================================================
# Normalized right-half chains (+Y up, height = 1.0, exact X = 0 centerline)
_FLEUR_CORE_R: Tuple[Tuple[float, float], ...] = (
    (0.0000, 0.3952), (0.0449, 0.2857), (0.0634, 0.2258), (0.0726, 0.1809), (0.0760, 0.1509), (0.0749, 0.0956),
    (0.0703, 0.0668), (0.0576, 0.0253), (0.1129, 0.0806), (0.1429, 0.1037), (0.1659, 0.1175), (0.1866, 0.1279),
    (0.2200, 0.1382), (0.2719, 0.1406), (0.2938, 0.1371), (0.3237, 0.1279), (0.3514, 0.1141), (0.3733, 0.0979),
    (0.3929, 0.0772), (0.4044, 0.0588), (0.4113, 0.0403), (0.4147, 0.0196), (0.4113, -0.0138), (0.3975, -0.0461),
    (0.3813, -0.0634), (0.3687, -0.0703), (0.3594, -0.0703), (0.3491, -0.0484), (0.3341, -0.0276), (0.3065, -0.0023),
    (0.2707, 0.0161), (0.2373, 0.0230), (0.1912, 0.0184), (0.1578, 0.0058), (0.1267, -0.0138), (0.0945, -0.0438),
    (0.0806, -0.0599), (0.0634, -0.0899), (0.0634, -0.0956), (0.0714, -0.1060), (0.0783, -0.1233), (0.0806, -0.1498),
    (0.0703, -0.1809), (0.0576, -0.1970), (0.0495, -0.2028), (0.0495, -0.2062), (0.0599, -0.2247), (0.0806, -0.2465),
    (0.1083, -0.2592), (0.1406, -0.2569), (0.1578, -0.2488), (0.1763, -0.2339), (0.1820, -0.2327), (0.1924, -0.2454),
    (0.2016, -0.2638), (0.2039, -0.2915), (0.1970, -0.3076), (0.1832, -0.3203), (0.1578, -0.3295), (0.1313, -0.3295),
    (0.0933, -0.3191), (0.0680, -0.3053), (0.0392, -0.2846), (0.0415, -0.3295), (0.0346, -0.3687), (0.0161, -0.4136),
    (0.0058, -0.4297), (0.0000, -0.4332),
)
_FLEUR_RING_IN_R: Tuple[Tuple[float, float], ...] = (
    (0.0000, 0.4482), (0.0576, 0.3111), (0.0818, 0.2385), (0.0956, 0.1636), (0.0968, 0.1094), (0.0945, 0.0910),
    (0.1475, 0.1302), (0.1947, 0.1521), (0.2385, 0.1613), (0.2915, 0.1590), (0.3422, 0.1429), (0.3675, 0.1290),
    (0.3859, 0.1152), (0.4159, 0.0806), (0.4251, 0.0634), (0.4343, 0.0288), (0.4332, -0.0104), (0.4217, -0.0449),
    (0.4101, -0.0634), (0.3963, -0.0772), (0.3721, -0.0899), (0.3502, -0.0945), (0.3272, -0.0518), (0.3041, -0.0265),
    (0.2753, -0.0081), (0.2362, 0.0023), (0.2039, 0.0012), (0.1717, -0.0092), (0.1371, -0.0300), (0.1037, -0.0622),
    (0.0864, -0.0876), (0.0991, -0.1187), (0.1014, -0.1348), (0.1002, -0.1567), (0.0945, -0.1763), (0.0841, -0.1947),
    (0.0749, -0.2039), (0.0760, -0.2085), (0.1002, -0.2327), (0.1152, -0.2385), (0.1325, -0.2385), (0.1532, -0.2281),
    (0.1786, -0.2028), (0.1832, -0.2028), (0.2062, -0.2270), (0.2200, -0.2512), (0.2247, -0.2684), (0.2235, -0.2972),
    (0.2166, -0.3134), (0.2016, -0.3318), (0.1832, -0.3422), (0.1636, -0.3479), (0.1210, -0.3491), (0.0876, -0.3399),
    (0.0668, -0.3283), (0.0622, -0.3283), (0.0576, -0.3583), (0.0438, -0.4021), (0.0242, -0.4378), (0.0046, -0.4654),
    (0.0000, -0.4677),
)
_FLEUR_RING_OUT_R: Tuple[Tuple[float, float], ...] = (
    (0.0000, 0.4988), (0.0495, 0.3825), (0.0945, 0.2627), (0.1094, 0.2016), (0.1164, 0.1336), (0.1613, 0.1601),
    (0.1947, 0.1728), (0.2189, 0.1786), (0.2684, 0.1809), (0.3191, 0.1717), (0.3652, 0.1521), (0.3894, 0.1359),
    (0.4101, 0.1175), (0.4263, 0.0979), (0.4412, 0.0726), (0.4505, 0.0472), (0.4539, 0.0288), (0.4528, -0.0115),
    (0.4470, -0.0346), (0.4366, -0.0588), (0.4263, -0.0749), (0.4113, -0.0910), (0.3790, -0.1094), (0.3364, -0.1164),
    (0.3168, -0.0726), (0.3018, -0.0518), (0.2753, -0.0300), (0.2442, -0.0184), (0.2200, -0.0173), (0.1866, -0.0253),
    (0.1521, -0.0449), (0.1221, -0.0726), (0.1094, -0.0887), (0.1210, -0.1313), (0.1198, -0.1624), (0.1118, -0.1878),
    (0.1002, -0.2085), (0.1152, -0.2189), (0.1325, -0.2166), (0.1463, -0.2074), (0.1786, -0.1740), (0.1832, -0.1740),
    (0.2235, -0.2189), (0.2385, -0.2454), (0.2454, -0.2730), (0.2419, -0.3065), (0.2316, -0.3283), (0.2120, -0.3502),
    (0.1797, -0.3664), (0.1636, -0.3698), (0.1256, -0.3698), (0.0783, -0.3583), (0.0680, -0.3963), (0.0484, -0.4389),
    (0.0127, -0.4896), (0.0000, -0.5012),
)


def _mirror_right_half_cs(right_pts: Tuple[Tuple[float, float], ...], scale_mm: float = 1.0) -> manifold3d.CrossSection:
    full = list(right_pts) + [(-x, y) for x, y in reversed(right_pts[1:-1])]
    cs = manifold3d.CrossSection([_clean_ccw(full)])
    return cs.scale([scale_mm, scale_mm])


def build_fleur_de_lis_cs(target_h: float = 82.0) -> manifold3d.CrossSection:
    """Sharp symmetric heraldic Fleur-de-Lis inner core (+Y up, centered)."""
    raw = _mirror_right_half_cs(_FLEUR_CORE_R, 1.0)
    b = raw.bounds()
    s = target_h / (b[3] - b[1])
    return raw.translate([0.0, -0.5 * (b[1] + b[3])]).scale([s, s])


def build_fleur_2color_cs(target_h: float = 72.8) -> manifold3d.CrossSection:
    """Double-bordered Fleur-de-Lis (solid core + raised halo gap + outer ring)."""
    core = _mirror_right_half_cs(_FLEUR_CORE_R, 1.0)
    ring_in = _mirror_right_half_cs(_FLEUR_RING_IN_R, 1.0)
    ring_out = _mirror_right_half_cs(_FLEUR_RING_OUT_R, 1.0)
    emblem = core + (ring_out - ring_in)
    b = emblem.bounds()
    s = target_h / (b[3] - b[1])
    return emblem.translate([0.0, -0.5 * (b[1] + b[3])]).scale([s, s])


def _clip_poly_halfplane(poly: List[Tuple[float, float]], nx: float, ny: float, c: float) -> List[Tuple[float, float]]:
    if not poly:
        return []
    out = []
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        da = nx * ax + ny * ay - c
        db = nx * bx + ny * by - c
        in_a, in_b = da >= -1e-9, db >= -1e-9
        if in_a and in_b:
            out.append((bx, by))
        elif in_a and not in_b:
            t = da / (da - db) if abs(da - db) > 1e-12 else 0.0
            out.append((ax + t * (bx - ax), ay + t * (by - ay)))
        elif not in_a and in_b:
            t = da / (da - db) if abs(da - db) > 1e-12 else 0.0
            out.append((ax + t * (bx - ax), ay + t * (by - ay)))
            out.append((bx, by))
    return out


def build_lightning_topo_cs() -> manifold3d.CrossSection:
    """75% Alien forked-lightning Voronoi exo-skeleton scaled proportionally to body size."""
    hw = 0.5 * BODY_W - 11.5
    hl = 0.5 * BODY_L - 10.5
    sx = hw / 46.225
    sy = hl / 45.90

    raw_seeds = [
        (-36.0, 34.0), (-19.0, 38.0), (-1.0, 34.0),
        (-39.0, 14.0), (-21.0, 17.0),
        (-36.0, -7.0), (-24.0, -17.0),
        (-38.0, -31.0), (-19.0, -36.0),
        (19.0, 36.0), (38.0, 31.0),
        (24.0, 17.0), (36.0, 7.0),
        (21.0, -17.0), (39.0, -14.0),
        (1.0, -34.0), (19.0, -38.0), (36.0, -34.0),
    ]
    seeds = [(x * sx, y * sy) for x, y in raw_seeds]
    half_strut = 1.40
    fillet_r = 1.60
    inset_off = half_strut + fillet_r

    cs_all = manifold3d.CrossSection()
    for i, (six, siy) in enumerate(seeds):
        poly = [(-hw, -hl), (+hw, -hl), (+hw, +hl), (-hw, +hl)]
        for j, (sjx, sjy) in enumerate(seeds):
            if i == j:
                continue
            dx, dy = six - sjx, siy - sjy
            dist = math.hypot(dx, dy)
            nx, ny = dx / dist, dy / dist
            mx, my = 0.5 * (six + sjx), 0.5 * (siy + sjy)
            c = nx * mx + ny * my + inset_off
            poly = _clip_poly_halfplane(poly, nx, ny, c)
        if len(poly) >= 3:
            cp = _clean_ccw(poly)
            if len(cp) >= 3:
                cs_all = cs_all + manifold3d.CrossSection([cp]).offset(fillet_r, manifold3d.JoinType.Round)

    raw_bolt = [
        (18.0, 44.0), (26.0, 44.0),
        (7.5, 11.5), (16.5, 11.5),
        (-5.5, -13.0), (3.5, -13.0),
        (-25.0, -44.0), (-16.0, -44.0),
        (-3.0, -7.0), (-12.0, -7.0),
        (9.5, 17.5), (0.5, 17.5),
    ]
    bolt_pts = _clean_ccw([(x * sx, y * sy) for x, y in raw_bolt])
    cs_all = cs_all + manifold3d.CrossSection([bolt_pts]).offset(0.9, manifold3d.JoinType.Round)
    clip_cs = _rounded_rect_cs(2.0 * hw, 2.0 * hl, 4.5, 10)
    return (cs_all ^ clip_cs).simplify(0.08)


# ===========================================================================
# INTERNAL CHANNELS, DIVIDER KEEP-OUT & MAGNET POCKETS
# ===========================================================================
def build_channel_cutters() -> manifold3d.Manifold:
    """Horizontal semicircular troughs facing +Z (0.00 cm2 overhangs when printed flat)."""
    cutters = []
    half_len = 0.5 * CHANNEL_LEN_MM
    r_big = R_CH
    r_small = R_CH * CHANNEL_TAPER_RATIO

    for idx, cx in enumerate(channel_centers_x()):
        if CHANNEL_TAPER_RATIO >= 0.999:
            cyl = manifold3d.Manifold.cylinder(CHANNEL_LEN_MM, r_big, r_big, 40)
        else:
            r_a, r_b = (r_big, r_small) if (idx % 2 == 0) else (r_small, r_big)
            cyl = manifold3d.Manifold.cylinder(CHANNEL_LEN_MM, r_a, r_b, 40)
        cutters.append(cyl.rotate([-90.0, 0.0, 0.0]).translate([cx, -half_len, HALF_H_MM]))
    res = cutters[0]
    for c in cutters[1:]:
        res = res + c
    for cx in channel_centers_x():
        top_box = manifold3d.Manifold.cube([2.0 * r_big, CHANNEL_LEN_MM, 2.0], center=True).translate([cx, 0.0, HALF_H_MM + 1.0])
        res = res + top_box
    return res


def _divider_keep_cs() -> manifold3d.CrossSection:
    """Preserves all internal divider walls from Z=0..HALF_H_MM (0.00 cm2 overhangs!)."""
    cs = manifold3d.CrossSection()
    cxs = channel_centers_x()
    for i in range(len(cxs) - 1):
        xm = 0.5 * (cxs[i] + cxs[i + 1])
        cs = cs + manifold3d.CrossSection.square([DIVIDER_T_MM, BODY_L + 4.0], center=True).translate([xm, 0.0])
    outer_frame = _rounded_rect_cs(BODY_W, BODY_L, BODY_CORNER_R, 10) - _rounded_rect_cs(
        BODY_W - 2.0 * PERIM_WALL_MM - 0.8, BODY_L - 2.0 * PERIM_WALL_MM - 0.8, 2.0, 8
    )
    return cs + outer_frame


def build_magnet_pockets() -> manifold3d.Manifold:
    pockets = [
        manifold3d.Manifold.cylinder(MAG_POCKET_Z1 - MAG_POCKET_Z0, MAG_POCKET_R, MAG_POCKET_R, 36).translate([mx, my, MAG_POCKET_Z0])
        for mx, my in magnet_centers_xy()
    ]
    res = pockets[0]
    for p in pockets[1:]:
        res = res + p
    return res


# ===========================================================================
# BASE, MIX-AND-MATCH LIDS & FIT/MAGNET TEST COUPON
# ===========================================================================
def build_base_half() -> manifold3d.Manifold:
    outer_cs = build_outer_cs()
    body = _extrude_with_bevels(outer_cs, 0.0, HALF_H_MM, bot_bev=BOT_BEVEL_MM, top_bev=0.0)
    t_out = _rounded_rect_cs(GROOVE_W + LIP_T_MM, GROOVE_L + LIP_T_MM, GROOVE_CORNER_R + 0.5 * LIP_T_MM, 12)
    t_in = _rounded_rect_cs(GROOVE_W - LIP_T_MM, GROOVE_L - LIP_T_MM, max(0.5, GROOVE_CORNER_R - 0.5 * LIP_T_MM), 12)
    tongue = _extrude_ring_top_bevel(t_out, t_in, HALF_H_MM - 0.5, HALF_H_MM + LIP_H_MM, LIP_BEVEL_MM)
    return (body + tongue) - build_channel_cutters() - build_magnet_pockets()


def build_lid_half(style: str = "classic") -> manifold3d.Manifold:
    outer_cs = build_outer_cs()
    body = _extrude_with_bevels(outer_cs, 0.0, HALF_H_MM, bot_bev=BOT_BEVEL_MM, top_bev=0.0)
    gw = LIP_T_MM + 2.0 * LIP_CLR_MM
    g_out = _rounded_rect_cs(GROOVE_W + gw, GROOVE_L + gw, GROOVE_CORNER_R + 0.5 * gw, 12)
    g_in = _rounded_rect_cs(GROOVE_W - gw, GROOVE_L - gw, max(0.5, GROOVE_CORNER_R - 0.5 * gw), 12)
    groove = manifold3d.Manifold.extrude(g_out - g_in, LIP_H_MM + LIP_Z_CLR_MM + 1.0).translate([0.0, 0.0, HALF_H_MM - (LIP_H_MM + LIP_Z_CLR_MM)])
    lid = body - build_channel_cutters() - groove - build_magnet_pockets()

    if style == "classic":
        return lid
    if style == "fleur_cutout":
        # Mirror Y because lid prints outer-face-down and flips 180 deg around X when closed!
        th_cut = min(BODY_L - 22.0, (BODY_W - 16.0) / 0.83)
        fleur_cs = build_fleur_de_lis_cs(target_h=th_cut).mirror([0.0, 1.0]) - _divider_keep_cs()
        return lid - manifold3d.Manifold.extrude(fleur_cs, HALF_H_MM + 1.0).translate([0.0, 0.0, -0.50])
    if style == "fleur_2color":
        # Full bold double-bordered crest with clean lid margins
        th_2c = min(BODY_L - 22.0, (BODY_W - 14.0) / 0.908)
        deboss_cs = build_fleur_2color_cs(target_h=th_2c).mirror([0.0, 1.0])
        return lid - manifold3d.Manifold.extrude(deboss_cs, OUTLINE_DEBOSS_MM + 0.20).translate([0.0, 0.0, -0.20])
    if style == "fleur_2color_nfc":
        # Exact same double-bordered crest lid + centered internal NFC tag sticker pocket
        th_2c = min(BODY_L - 22.0, (BODY_W - 14.0) / 0.908)
        deboss_cs = build_fleur_2color_cs(target_h=th_2c).mirror([0.0, 1.0])
        lid_2c = lid - manifold3d.Manifold.extrude(deboss_cs, OUTLINE_DEBOSS_MM + 0.20).translate([0.0, 0.0, -0.20])
        nfc_pocket = manifold3d.Manifold.cylinder(
            NFC_POCKET_Z1 - NFC_POCKET_Z0, NFC_POCKET_R, NFC_POCKET_R, 64
        ).translate([0.0, 0.0, NFC_POCKET_Z0])
        return lid_2c - nfc_pocket
    if style == "lightning_topo":
        topo_cs = build_lightning_topo_cs() - _divider_keep_cs()
        return lid - manifold3d.Manifold.extrude(topo_cs, HALF_H_MM + 1.0).translate([0.0, 0.0, -0.50])
    raise ValueError(f"Unknown lid style: {style}")


def build_fit_coupon() -> manifold3d.Manifold:
    """Fast single-corner mating coupon pairing 1 magnet boss + rim corner from Base & Lid."""
    x0, y0 = 0.5 * BODY_W - 22.0, 0.5 * BODY_L - 22.0
    crop = manifold3d.Manifold.cube([36.0, 36.0, HALF_H_MM + 12.0], center=False).translate([x0, y0, -1.0])
    base_c = (build_base_half() ^ crop).translate([-(x0 + 18.0), -(y0 + 18.0), 0.0])
    lid_c = (build_lid_half("classic") ^ crop).translate([-(x0 + 18.0) + 40.0, -(y0 + 18.0), 0.0])
    return base_c + lid_c


# ===========================================================================
# STL EXPORT & MANDATORY v20 4-PART DYNAMIC JOINT AUDIT
# ===========================================================================
def write_stl(m: manifold3d.Manifold, path: str) -> Dict:
    mesh = m.to_mesh()
    verts = mesh.vert_properties[:, :3].astype(np.float32)
    tris = mesh.tri_verts.astype(np.int32)
    v0, v1, v2 = verts[tris[:, 0]], verts[tris[:, 1]], verts[tris[:, 2]]
    cr = np.cross(v1 - v0, v2 - v0)
    norms = cr / np.maximum(np.linalg.norm(cr, axis=1, keepdims=True), 1e-12)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"Parametric Magnetic Pocket Case (cad-tools v20)".ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        rec = np.zeros(len(tris), dtype=np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("a", "<u2")]))
        rec["n"], rec["v"][:, 0], rec["v"][:, 1], rec["v"][:, 2] = norms, v0, v1, v2
        f.write(rec.tobytes())

    areas = 0.5 * np.linalg.norm(cr, axis=1)
    zc = (v0[:, 2] + v1[:, 2] + v2[:, 2]) / 3.0
    bed_cm2 = float(np.sum(areas[(zc < 0.08) & (norms[:, 2] < -0.92)])) / 100.0
    elev = (zc >= 0.35) & (norms[:, 2] < -1e-4)
    ang_v = np.degrees(np.arcsin(np.clip(-norms[elev, 2], 0.0, 1.0)))
    ov_mask = ang_v > 50.0
    ov_zc = zc[elev][ov_mask]
    ov_areas = areas[elev][ov_mask]
    is_mag_roof = np.abs(ov_zc - MAG_POCKET_Z1) < 0.12
    is_deboss_roof = np.abs(ov_zc - OUTLINE_DEBOSS_MM) < 0.12
    is_nfc_roof = np.abs(ov_zc - NFC_POCKET_Z1) < 0.12
    intentional = is_mag_roof | is_deboss_roof | is_nfc_roof
    bridge_cm2 = float(np.sum(ov_areas[intentional])) / 100.0
    unintended_ov_cm2 = float(np.sum(ov_areas[~intentional])) / 100.0

    vol_cm3 = float(m.volume()) / 1000.0
    est_g = vol_cm3 * 1.27 * 0.42
    bb = m.bounding_box()
    return {
        "stl": os.path.basename(path),
        "status": str(m.status()),
        "shells": len(m.decompose()),
        "tris": int(len(tris)),
        "volume_cm3": round(vol_cm3, 2),
        "est_petg_g": round(est_g, 1),
        "bed_contact_cm2": round(bed_cm2, 1),
        "bridge_cm2": round(bridge_cm2, 2),
        "unintended_ov_gt50_cm2": round(unintended_ov_cm2, 2),
        "bbox_mm": [round(bb[3] - bb[0], 2), round(bb[4] - bb[1], 2), round(bb[5] - bb[2], 2)],
        "z_min": round(float(bb[2]), 4),
    }


def run_v20_joint_audit(base: manifold3d.Manifold, lids: Dict[str, manifold3d.Manifold]) -> Dict:
    """Mandatory cad-tools v20 4-part dynamic joint audit + magnet/payload gauges."""
    def close_lid(lid: manifold3d.Manifold) -> manifold3d.Manifold:
        return lid.rotate([180.0, 0.0, 0.0]).translate([0.0, 0.0, 2.0 * HALF_H_MM])

    ref_lid_key = "classic" if "classic" in lids else next(iter(lids))
    lid_c = close_lid(lids[ref_lid_key])
    checks: Dict = {}

    sx_off = min(30.0, max(0.0, 0.5 * GROOVE_L - 12.0))
    sy_off = min(30.0, max(0.0, 0.5 * GROOVE_W - 12.0))
    stations = [
        ("E_pos_0", 0.5 * GROOVE_W, 0.0, "x"),
        ("E_pos_p", 0.5 * GROOVE_W, +sx_off, "x"),
        ("E_neg_0", -0.5 * GROOVE_W, 0.0, "x"),
        ("E_neg_m", -0.5 * GROOVE_W, -sx_off, "x"),
        ("N_pos_0", 0.0, 0.5 * GROOVE_L, "y"),
        ("N_pos_p", +sy_off, 0.5 * GROOVE_L, "y"),
        ("S_neg_0", 0.0, -0.5 * GROOVE_L, "y"),
        ("S_neg_m", -sy_off, -0.5 * GROOVE_L, "y"),
    ]
    min_mid_clr, max_mid_clr, min_top_clr = 999.0, -999.0, 999.0
    for _, sx, sy, axis in stations:
        for z_tag, zs in (("mid", HALF_H_MM + 0.8), ("top", HALF_H_MM + LIP_H_MM - 0.1)):
            size = [5.0, 0.2, 0.2] if axis == "x" else [0.2, 5.0, 0.2]
            probe = manifold3d.Manifold.cube(size, center=True).translate([sx, sy, zs])
            t_w = (base ^ probe).volume() / (0.2 * 0.2)
            g_w = (probe - lid_c).volume() / (0.2 * 0.2)
            clr_side = 0.5 * (g_w - t_w)
            if z_tag == "mid":
                min_mid_clr = min(min_mid_clr, clr_side)
                max_mid_clr = max(max_mid_clr, clr_side)
            else:
                min_top_clr = min(min_top_clr, clr_side)
    checks["lip_mid_clr_mm_range"] = [round(min_mid_clr, 4), round(max_mid_clr, 4)]
    checks["lip_top_bevel_min_clr_mm"] = round(min_top_clr, 4)

    wig_v = sum(
        float((base ^ lid_c.translate([dx, dy, 0.0])).volume())
        for dx, dy in ((+0.30, 0.0), (-0.30, 0.0), (0.0, +0.30), (0.0, -0.30))
    )
    checks["lid_wiggle_030_mm3"] = round(wig_v, 4)

    sweep_v = sum(
        float((base ^ lid_c.translate([0.0, 0.0, dz])).volume())
        for dz in (0.02, 0.5, 1.0, 1.5, 2.0, 5.0, 10.0)
    )
    checks["lid_close_sweep_mm3"] = round(sweep_v, 4)

    checks["shear_lock_x15_mm3"] = round(float((base ^ lid_c.translate([+1.5, 0.0, 0.0])).volume()), 2)
    checks["shear_lock_y15_mm3"] = round(float((base ^ lid_c.translate([0.0, +1.5, 0.0])).volume()), 2)

    variant_coll = sum(float((base ^ close_lid(lm)).volume()) for lm in lids.values())
    checks["all_lids_seated_mm3"] = round(variant_coll, 4)

    pay_v = 0.0
    for idx, cx in enumerate(channel_centers_x()):
        r_a = R_CH - 0.14
        r_b = (R_CH * CHANNEL_TAPER_RATIO) - 0.14
        if CHANNEL_TAPER_RATIO >= 0.999:
            pr = manifold3d.Manifold.cylinder(CHANNEL_LEN_MM - 0.6, r_a, r_a, 32)
        else:
            ra, rb = (r_a, r_b) if (idx % 2 == 0) else (r_b, r_a)
            pr = manifold3d.Manifold.cylinder(CHANNEL_LEN_MM - 0.6, ra, rb, 32)
        pr = pr.rotate([-90.0, 0.0, 0.0]).translate([cx, -0.5 * (CHANNEL_LEN_MM - 0.6), HALF_H_MM])
        pay_v += float((base ^ pr).volume() + (lid_c ^ pr).volume())
    checks["payload_cylinders_mm3"] = round(pay_v, 4)

    mag_v = 0.0
    skin_fills = []
    for mx, my in magnet_centers_xy():
        mb = manifold3d.Manifold.cylinder(MAGNET_H_MM, 0.5 * MAGNET_DIA_MM, 0.5 * MAGNET_DIA_MM, 32).translate([mx, my, MAG_POCKET_Z0 + 0.05])
        ml = manifold3d.Manifold.cylinder(MAGNET_H_MM, 0.5 * MAGNET_DIA_MM, 0.5 * MAGNET_DIA_MM, 32).translate([mx, my, 2.0 * HALF_H_MM - MAG_POCKET_Z1 + 0.05])
        mag_v += float((base ^ mb).volume() + (lid_c ^ ml).volume())
        roof_probe = manifold3d.Manifold.cylinder(max(0.10, MAGNET_SKIN_MM - 0.04), 0.5 * MAGNET_DIA_MM, 0.5 * MAGNET_DIA_MM, 32).translate([mx, my, MAG_POCKET_Z1 + 0.02])
        skin_fills.append(100.0 * float((base ^ roof_probe).volume()) / float(roof_probe.volume()))
    checks["magnets_seated_mm3"] = round(mag_v, 4)
    checks["magnet_count_total"] = 2 * MAGNET_COUNT
    checks["magnet_skin_min_fill_pct"] = round(min(skin_fills), 2)

    nfc_ok = True
    if "fleur_2color_nfc" in lids:
        nfc_lid = lids["fleur_2color_nfc"]
        tag_probe = manifold3d.Manifold.cylinder(0.25, 0.5 * NFC_DIA_MM, 0.5 * NFC_DIA_MM, 64).translate(
            [0.0, 0.0, NFC_POCKET_Z0 + 0.05]
        )
        nfc_floor_probe = manifold3d.Manifold.cylinder(0.50, NFC_POCKET_R, NFC_POCKET_R, 64).translate(
            [0.0, 0.0, OUTLINE_DEBOSS_MM + 0.15]
        )
        nfc_roof_probe = manifold3d.Manifold.cylinder(0.45, NFC_POCKET_R, NFC_POCKET_R, 64).translate(
            [0.0, 0.0, NFC_POCKET_Z1 + 0.08]
        )
        nfc_tag_coll = float((nfc_lid ^ tag_probe).volume())
        nfc_floor_pct = 100.0 * float((nfc_lid ^ nfc_floor_probe).volume()) / float(nfc_floor_probe.volume())
        nfc_roof_pct = 100.0 * float((nfc_lid ^ nfc_roof_probe).volume()) / float(nfc_roof_probe.volume())
        checks["nfc_tag_seated_mm3"] = round(nfc_tag_coll, 4)
        checks["nfc_floor_min_fill_pct"] = round(nfc_floor_pct, 2)
        checks["nfc_roof_min_fill_pct"] = round(nfc_roof_pct, 2)
        nfc_ok = (nfc_tag_coll < 1e-2) and (nfc_floor_pct >= 99.5) and (nfc_roof_pct >= 99.5)

    checks["all_passed"] = (
        0.33 <= min_mid_clr <= 0.37
        and max_mid_clr <= 0.37
        and min_top_clr >= min_mid_clr - 0.005
        and wig_v < 1e-2
        and sweep_v < 1e-2
        and checks["shear_lock_x15_mm3"] > 60.0
        and checks["shear_lock_y15_mm3"] > 60.0
        and variant_coll < 1e-2
        and pay_v < 1e-2
        and mag_v < 1e-2
        and min(skin_fills) >= 99.5
        and nfc_ok
    )
    return checks


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Parametric Magnetic Pocket Case Generator (cad-tools v20)")
    p.add_argument("--channels", type=int, default=CHANNEL_COUNT, help="Number of channels (default: 6)")
    p.add_argument("--dia", type=float, default=CHANNEL_DIA_MM, help="Channel diameter in mm (default: 15.875 = 5/8 in)")
    p.add_argument("--length", type=float, default=CHANNEL_LEN_MM, help="Channel length in mm (default: 101.6 = 4 in)")
    p.add_argument("--taper", type=float, default=CHANNEL_TAPER_RATIO, help="Cone taper ratio 0.5..1.0 (1.0=straight)")
    p.add_argument("--magnets", type=int, choices=[4, 6], default=MAGNET_COUNT, help="Magnets per half: 4 or 6")
    p.add_argument("--mag-dia", type=float, default=MAGNET_DIA_MM, help="Magnet diameter in mm (default: 10.0)")
    p.add_argument("--mag-height", type=float, default=MAGNET_H_MM, help="Magnet thickness in mm (default: 0.95)")
    p.add_argument("--mag-skin", type=float, default=MAGNET_SKIN_MM, help="Top sealing skin in mm (default: 0.40)")
    p.add_argument("--nfc-dia", type=float, default=NFC_DIA_MM, help="NFC tag sticker diameter in mm (default: 25.4 = 1.0 in)")
    p.add_argument("--nfc-height", type=float, default=NFC_POCKET_H_MM, help="NFC tag pocket height in mm (default: 0.60)")
    p.add_argument("--layer-height", type=float, default=LAYER_H_MM, help="Slicer layer height in mm (default: 0.20)")
    p.add_argument("--styles", type=str, default="all", help="Comma-separated styles or 'all'")
    p.add_argument("--out-dir", type=str, default=DEFAULT_EXPORTS_DIR, help="Root exports directory (subfolders <N>ch-<style>/ created per model)")
    return p.parse_args()


def main() -> None:
    global CHANNEL_COUNT, CHANNEL_DIA_MM, CHANNEL_LEN_MM, CHANNEL_TAPER_RATIO
    global MAGNET_COUNT, MAGNET_DIA_MM, MAGNET_H_MM, MAGNET_SKIN_MM, LAYER_H_MM
    global NFC_DIA_MM, NFC_POCKET_H_MM

    args = parse_args()
    CHANNEL_COUNT = args.channels
    CHANNEL_DIA_MM = args.dia
    CHANNEL_LEN_MM = args.length
    CHANNEL_TAPER_RATIO = args.taper
    MAGNET_COUNT = args.magnets
    MAGNET_DIA_MM = args.mag_dia
    MAGNET_H_MM = args.mag_height
    MAGNET_SKIN_MM = args.mag_skin
    NFC_DIA_MM = args.nfc_dia
    NFC_POCKET_H_MM = args.nfc_height
    LAYER_H_MM = args.layer_height
    recompute_derived()

    if args.styles.strip().lower() == "all":
        styles = list(DEFAULT_STYLES)
    else:
        styles = [s.strip() for s in args.styles.split(",") if s.strip()]
        for s in styles:
            if s not in VALID_STYLES:
                raise ValueError(f"Unknown style '{s}'. Choose from: all, {', '.join(VALID_STYLES)}")

    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(PREVIEWS_DIR, exist_ok=True)

    t0 = time.time()
    print("=== Parametric Magnetic Pocket Case (v20) ===")
    print(f"Channels : {CHANNEL_COUNT} x {CHANNEL_DIA_MM:.3f}mm dia x {CHANNEL_LEN_MM:.1f}mm (taper={CHANNEL_TAPER_RATIO:.2f})")
    print(f"Body     : {BODY_W:.2f} x {BODY_L:.2f} x {2.0*HALF_H_MM:.2f}mm closed | Half height={HALF_H_MM:.2f}mm")
    print(f"Magnets  : {MAGNET_COUNT}/half x {MAGNET_DIA_MM:.1f}x{MAGNET_H_MM:.2f}mm | Pocket Z={MAG_POCKET_Z0:.2f}..{MAG_POCKET_Z1:.2f}mm | Skin={MAGNET_SKIN_MM:.2f}mm")
    print(f"PAUSE    : Start of Layer {PAUSE_LAYER} (Z = {MAG_POCKET_Z1:.2f} mm @ {LAYER_H_MM:.2f} mm layers)")
    if "fleur_2color_nfc" in styles:
        print(f"NFC Tag  : {NFC_DIA_MM:.1f}mm sticker | Pocket {NFC_POCKET_D:.2f}x{NFC_POCKET_H_MM:.2f}mm @ Z={NFC_POCKET_Z0:.2f}..{NFC_POCKET_Z1:.2f}mm | Pause Layer {NFC_PAUSE_LAYER} (Cura {NFC_PAUSE_LAYER - 1})")

    base = build_base_half()
    lids = {s: build_lid_half(s) for s in styles}
    coupon = build_fit_coupon()

    checks = run_v20_joint_audit(base, lids)
    print(f"[AUDIT]  {checks}")

    params_dict = {
        "channel_count": CHANNEL_COUNT, "channel_dia_mm": CHANNEL_DIA_MM,
        "channel_len_mm": CHANNEL_LEN_MM, "channel_taper_ratio": CHANNEL_TAPER_RATIO,
        "body_w_mm": round(BODY_W, 2), "body_l_mm": round(BODY_L, 2),
        "half_h_mm": HALF_H_MM, "closed_h_mm": round(2.0 * HALF_H_MM, 2),
        "magnet_dia_mm": MAGNET_DIA_MM, "magnet_h_mm": MAGNET_H_MM,
        "magnet_count_per_half": MAGNET_COUNT,
        "magnet_pocket_z0_mm": MAG_POCKET_Z0,
        "magnet_pocket_z1_mm": MAG_POCKET_Z1,
        "magnet_skin_mm": MAGNET_SKIN_MM,
        "layer_h_mm": LAYER_H_MM,
        "pause_layer": PAUSE_LAYER,
        "outline_deboss_mm": OUTLINE_DEBOSS_MM,
        "lip_clr_mm": LIP_CLR_MM,
    }
    if "fleur_2color_nfc" in styles:
        params_dict.update({
            "nfc_dia_mm": NFC_DIA_MM,
            "nfc_pocket_d_mm": NFC_POCKET_D,
            "nfc_pocket_z0_mm": NFC_POCKET_Z0,
            "nfc_pocket_z1_mm": NFC_POCKET_Z1,
            "nfc_pause_layer": NFC_PAUSE_LAYER,
        })

    ch_tag = f"{CHANNEL_COUNT}ch"
    for s in styles:
        folder_name = f"{ch_tag}-{s.replace('_', '-')}"
        model_dir = os.path.join(out_dir, folder_name)
        os.makedirs(model_dir, exist_ok=True)
        model_exports = {
            "base": write_stl(base, os.path.join(model_dir, f"pocket_case_{ch_tag}_base.stl")),
            f"lid_{s}": write_stl(lids[s], os.path.join(model_dir, f"pocket_case_{ch_tag}_lid_{s}.stl")),
            "fit_coupon": write_stl(coupon, os.path.join(model_dir, f"pocket_case_{ch_tag}_fit_coupon.stl")),
        }
        for k, rec in model_exports.items():
            print(f"[EXPORT] {folder_name}/{rec['stl']:36s}: {rec['status']} shells={rec['shells']} "
                  f"vol={rec['volume_cm3']:6.2f}cm3 ~{rec['est_petg_g']:4.1f}g "
                  f"bed={rec['bed_contact_cm2']:5.1f}cm2 bridge={rec['bridge_cm2']:4.2f}cm2 "
                  f"unint_ov={rec['unintended_ov_gt50_cm2']:4.2f}cm2 bbox={rec['bbox_mm']}")
        metrics_path = os.path.join(model_dir, "metrics.json")
        with open(metrics_path, "w", encoding="utf-8") as f:
            json.dump({"model": folder_name, "params": params_dict, "exports": model_exports, "checks": checks}, f, indent=2)

    print(f"[DONE] Built {len(styles)} model folder(s) in {time.time() - t0:.2f}s -> {out_dir}")
    if not checks["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
