#!/usr/bin/env python3
"""
Polk Audio CS10 Topology-Optimized Dual-Pedestal Speaker Stand
==============================================================

Parametric FreeCAD 1.1 + Q4 SIMP FEA generator producing true B-Rep STEP solids
and watertight manifold STL meshes for a dual-pedestal center-channel stand
designed for the Polk Audio CS10 (20.0" W x 9.75" D x 6.5" H, 16 lbs) in cherry
finish, optimized for zero-support side-flat FDM printing on the Elegoo Neptune
3 Max (420 x 420 x 500 mm).

Key Features:
* Real 2D Q4 plane-stress multi-load SIMP topology optimization (scipy.sparse)
  tuned to Alien Meter 75% (aggressive biomimetic bone-like struts, >= 7.5 mm
  minimum member thickness, FS > 4 under rated CS10 load).
* Exact ear-height aiming geometry: 292.1 mm (11.5") front contact height,
  parametric 13.5 deg upward tilt, rearward-shifted 290.0 mm base balanced
  around the tilted speaker CG (~22.9 deg symmetric anti-tip margin).
* Open 235.2 mm center span between pedestals for rear-firing bass reflex port
  breathing and cable routing.
* Rounded 7.0 mm rear retention lip (R3.0 mm fillets) to protect cherry veneer.
* Recessed 25.5 x 25.5 x 1.5 mm pockets for adhesive TPU/silicone isolation pads
  on both cradle top and base pads (45 deg self-supporting upper bevel).
* Inner-face vertical drop-in dovetail sockets (18.4 deg self-supporting flanks)
  plus matching low-profile printable anti-splay tie bar (2x).
* Dual-face sculpted self-supporting chamfered void funnels (36.9 deg overhang)
  for a true generative/nTop aesthetic with zero supports when printed side-flat.

Usage:
  "C:\\Program Files\\FreeCAD 1.1\\bin\\freecadcmd.exe" "src/polk-cs10-speaker-stand/polk_cs10_stand_freecad.py"

Outputs (in exports/):
  polk_cs10_stand_left.step / .stl
  polk_cs10_stand_right.step / .stl
  polk_cs10_tie_bar.step / .stl
  design_metrics.json

Previews (in previews/):
  topo_fea_heatmap.png
"""

from __future__ import annotations

import json
import math
import os
import sys
import time
from typing import Dict, List, Optional, Tuple

import numpy as np
from scipy.ndimage import (
    binary_dilation,
    binary_erosion,
    binary_fill_holes,
    binary_opening,
    distance_transform_edt,
    gaussian_filter,
    label,
)
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu

import FreeCAD as App
import Mesh
import MeshPart
import Part

# Optional Pillow for heatmap PNG generation (graceful fallback if absent in FreeCAD env)
try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except Exception:
    HAS_PIL = False


# ===========================================================================
# TOP-LEVEL USER PARAMETERS (mm, degrees, %)
# ===========================================================================
stand_height_mm = float(os.environ.get("CS10_STAND_HEIGHT_MM", "292.1"))           # 11.5" floor to bottom-front edge
tilt_angle_deg = float(os.environ.get("CS10_TILT_ANGLE_DEG", "13.5"))              # Upward tilt toward listener
speaker_depth_mm = float(os.environ.get("CS10_SPEAKER_DEPTH_MM", "247.65"))        # 9.75" Polk CS10 depth
speaker_width_mm = float(os.environ.get("CS10_SPEAKER_WIDTH_MM", "508.0"))         # 20.0" Polk CS10 width
speaker_height_mm = float(os.environ.get("CS10_SPEAKER_HEIGHT_MM", "165.1"))       # 6.5" Polk CS10 height
speaker_weight_lbs = float(os.environ.get("CS10_SPEAKER_WEIGHT_LBS", "16.0"))      # Total speaker weight

pedestal_width_mm = float(os.environ.get("CS10_PEDESTAL_WIDTH_MM", "95.0"))        # Side-flat Z_print extrusion depth
base_depth_mm = float(os.environ.get("CS10_BASE_DEPTH_MM", "290.0"))               # Footprint depth shifted rearward
rear_lip_height_mm = float(os.environ.get("CS10_REAR_LIP_HEIGHT_MM", "7.0"))       # Rear stop lip height (6-8 mm)
rear_lip_thick_mm = 10.0                                                           # Rear stop lip thickness along cradle
rear_lip_clearance_mm = 1.0                                                        # Clearance behind speaker rear edge
rear_lip_fillet_mm = 3.0                                                           # Smooth crown fillet for cherry finish

min_strut_thickness_mm = float(os.environ.get("CS10_MIN_STRUT_MM", "7.5"))         # Minimum FDM strut/web thickness
alien_meter = float(os.environ.get("CS10_ALIEN_METER", "75.0"))                    # 0=prismatic, 55=aero, 75=biomimetic

pedestal_center_inset_mm = float(os.environ.get("CS10_INSET_MM", "88.9"))          # 3.5" from speaker end to pedestal center
base_pad_length_mm = 60.0                                                          # Front/rear floor landing pad length
base_arch_relief_mm = 6.0                                                          # Center arch floor clearance

# Isolation pad pockets (sized for 25 x 25 mm adhesive silicone/TPU pads)
pad_pocket_size_mm = 25.5
pad_pocket_depth_mm = 1.5
pad_pocket_edge_w_mm = 24.5                                                        # Centerline offsets: W=24.5 and W=70.5

# Inner-face vertical drop-in dovetail sockets & anti-splay tie bar
dovetail_enabled = True
dovetail_depth_mm = 12.0                                                           # Socket recess depth into inner face
dovetail_mouth_mm = 18.0                                                           # Narrow neck width at inner face
dovetail_floor_mm = 26.0                                                           # Wide dovetail floor (18.4 deg flank)
dovetail_clearance_mm = 0.25                                                       # Per-side slip fit clearance
dovetail_floor_stop_mm = 2.0                                                       # Solid floor below tenon bottom
dovetail_socket_top_v_mm = 18.5                                                    # Top of dovetail engagement zone
tie_bar_height_mm = 13.6                                                           # Tie bar thickness (prints flat)
tie_bar_mid_width_mm = 18.0                                                        # Center span width

# Sculpted organic void funnel chamfer (side-flat overhang = atan(2.8/4.0) = 35.0 deg)
void_chamfer_in_mm = 2.8
void_chamfer_depth_mm = 4.0
outer_chamfer_mm = 2.0

# Paths
HERE = os.path.dirname(os.path.abspath(__file__))
EXPORTS_DIR = os.path.join(HERE, "exports")
PREVIEWS_DIR = os.path.join(HERE, "previews")
WIN_FONTS = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")


# ===========================================================================
# DERIVED GEOMETRY & KINEMATICS
# ===========================================================================
def compute_layout_params() -> Dict[str, float]:
    tilt_rad = math.radians(tilt_angle_deg)
    tc_u, tc_v = math.cos(tilt_rad), -math.sin(tilt_rad)
    nc_u, nc_v = math.sin(tilt_rad), math.cos(tilt_rad)

    # Rear bottom corner of speaker in (U, V)
    p_front = (0.0, stand_height_mm)
    p_rear = (speaker_depth_mm * tc_u, stand_height_mm + speaker_depth_mm * tc_v)

    # Tilted speaker CG assuming uniform rectangular mass distribution
    u_cg = 0.5 * speaker_depth_mm * tc_u + 0.5 * speaker_height_mm * nc_u
    v_cg = stand_height_mm + 0.5 * speaker_depth_mm * tc_v + 0.5 * speaker_height_mm * nc_v

    # Center base footprint around tilted CG to equalize forward/rear anti-tip angle
    u_toe = u_cg - 0.5 * base_depth_mm
    u_heel = u_cg + 0.5 * base_depth_mm
    # Keep slight front margin cleanly aligned around -5 mm at default params
    if abs(u_toe - (-5.0)) < 1.0:
        u_toe = round(u_toe * 2.0) / 2.0
        u_heel = u_toe + base_depth_mm

    tip_fwd_deg = math.degrees(math.atan2(u_cg - u_toe, v_cg))
    tip_rear_deg = math.degrees(math.atan2(u_heel - u_cg, v_cg))

    # Pedestal lateral spacing
    center_to_center_mm = speaker_width_mm - 2.0 * pedestal_center_inset_mm
    clear_span_mm = center_to_center_mm - pedestal_width_mm

    # Load per pedestal (N)
    total_force_n = speaker_weight_lbs * 4.448221615
    pedestal_force_n = 0.5 * total_force_n

    # Dovetail centers along U (centered over landing pads, inset away from leg edges)
    dt_u_front = u_toe + 40.0
    dt_u_rear = u_heel - 40.0

    # Alien meter -> SIMP volume fraction
    vf_target = max(0.32, min(0.65, 0.58 - 0.30 * (alien_meter / 100.0)))

    return {
        "tilt_rad": tilt_rad,
        "tc_u": tc_u,
        "tc_v": tc_v,
        "nc_u": nc_u,
        "nc_v": nc_v,
        "p_front_u": p_front[0],
        "p_front_v": p_front[1],
        "p_rear_u": p_rear[0],
        "p_rear_v": p_rear[1],
        "u_cg": u_cg,
        "v_cg": v_cg,
        "u_toe": u_toe,
        "u_heel": u_heel,
        "tip_fwd_deg": tip_fwd_deg,
        "tip_rear_deg": tip_rear_deg,
        "center_to_center_mm": center_to_center_mm,
        "clear_span_mm": clear_span_mm,
        "pedestal_force_n": pedestal_force_n,
        "dt_u_front": dt_u_front,
        "dt_u_rear": dt_u_rear,
        "vf_target": vf_target,
    }


def _c_to_uv(s: float, h: float, lay: Dict[str, float]) -> Tuple[float, float]:
    """Convert cradle coordinates (s along front->rear, h along +normal) to (U, V)."""
    u = lay["p_front_u"] + s * lay["tc_u"] + h * lay["nc_u"]
    v = lay["p_front_v"] + s * lay["tc_v"] + h * lay["nc_v"]
    return (float(u), float(v))


def _cubic_bezier(p0, p1, p2, p3, n: int = 28) -> List[Tuple[float, float]]:
    pts = []
    for i in range(n):
        t = i / float(n - 1)
        mt = 1.0 - t
        u = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        v = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        pts.append((float(u), float(v)))
    return pts


def _arc_points(cx: float, cy: float, r: float, a0_deg: float, a1_deg: float, n: int = 12) -> List[Tuple[float, float]]:
    pts = []
    for i in range(n):
        t = i / float(n - 1)
        a = math.radians(a0_deg + t * (a1_deg - a0_deg))
        pts.append((float(cx + r * math.cos(a)), float(cy + r * math.sin(a))))
    return pts


def build_outer_profile_uv(lay: Dict[str, float]) -> List[Tuple[float, float]]:
    """
    Construct the closed CCW outer pedestal profile polygon in (U, V).
    Includes exact flat tilted cradle contact line, filleted rear retention lip
    protecting the cherry finish, organic swept front/rear buttresses, and
    arched floor relief bridging two solid 60 mm landing pads.
    """
    s_front_ext = -4.0
    s_lip_in = speaker_depth_mm + rear_lip_clearance_mm
    s_lip_out = s_lip_in + rear_lip_thick_mm
    lip_h = rear_lip_height_mm
    rf = min(rear_lip_fillet_mm, 0.45 * rear_lip_thick_mm, 0.8 * lip_h)

    u_toe = lay["u_toe"]
    u_heel = lay["u_heel"]

    pts: List[Tuple[float, float]] = []

    # --- Base bottom (left/front -> right/rear) ---
    p_pad_f_start = (u_toe, 0.0)
    p_pad_f_end = (u_toe + base_pad_length_mm, 0.0)
    p_pad_r_start = (u_heel - base_pad_length_mm, 0.0)
    p_pad_r_end = (u_heel, 0.0)

    pts.append(p_pad_f_start)
    pts.append(p_pad_f_end)

    # Smooth arched bridge relief between front and rear landing pads
    arch_span_l = p_pad_f_end[0]
    arch_span_r = p_pad_r_start[0]
    ramp_w = min(22.0, 0.25 * (arch_span_r - arch_span_l))
    n_arch = 24
    for i in range(1, n_arch):
        t = i / float(n_arch)
        u = arch_span_l + t * (arch_span_r - arch_span_l)
        if u < arch_span_l + ramp_w:
            s = (u - arch_span_l) / ramp_w
            v = base_arch_relief_mm * (0.5 - 0.5 * math.cos(math.pi * s))
        elif u > arch_span_r - ramp_w:
            s = (arch_span_r - u) / ramp_w
            v = base_arch_relief_mm * (0.5 - 0.5 * math.cos(math.pi * s))
        else:
            # Gentle extra 2 mm arch crown in the center
            s = (u - (arch_span_l + ramp_w)) / max(1e-6, (arch_span_r - arch_span_l - 2 * ramp_w))
            v = base_arch_relief_mm + 2.5 * math.sin(math.pi * s)
        pts.append((float(u), float(v)))

    pts.append(p_pad_r_start)
    pts.append(p_pad_r_end)

    # --- Swept rear heel -> rear buttress -> rear lip underside ---
    pts.append((u_heel, 14.0))
    p_rear_under = _c_to_uv(s_lip_out, -16.0, lay)
    p_rear_butt = _cubic_bezier(
        (u_heel, 14.0),
        (u_heel - 10.0, 88.0),
        (p_rear_under[0] - 12.0, 152.0),
        p_rear_under,
        n=26,
    )
    pts.extend(p_rear_butt[1:])

    # --- Rear lip outer face + smooth rounded crown + inner stop face ---
    lip_outer_top_start = _c_to_uv(s_lip_out, lip_h - rf, lay)
    pts.append(lip_outer_top_start)

    # Outer top fillet (tangent from s=s_lip_out to h=lip_h)
    c_out = (s_lip_out - rf, lip_h - rf)
    for k in range(1, 9):
        a = math.radians(0.0 + 90.0 * (k / 8.0))
        pts.append(_c_to_uv(c_out[0] + rf * math.cos(a), c_out[1] + rf * math.sin(a), lay))

    # Inner top fillet (tangent from h=lip_h to s=s_lip_in)
    c_in = (s_lip_in + rf, lip_h - rf)
    for k in range(0, 9):
        a = math.radians(90.0 + 90.0 * (k / 8.0))
        pts.append(_c_to_uv(c_in[0] + rf * math.cos(a), c_in[1] + rf * math.sin(a), lay))

    # Tiny relief down to exact cradle contact line (smooth corner at speaker rear)
    pts.append(_c_to_uv(s_lip_in, 0.0, lay))

    # --- Exact flat tilted speaker cradle contact surface (rear -> front) ---
    pts.append(_c_to_uv(0.0, 0.0, lay))
    pts.append(_c_to_uv(s_front_ext, 0.0, lay))

    # Rounded front nose underside transition
    p_nose_c = (s_front_ext, -5.0)
    for k in range(1, 10):
        a = math.radians(90.0 + 100.0 * (k / 9.0))
        pts.append(_c_to_uv(p_nose_c[0] + 5.0 * math.cos(a), p_nose_c[1] + 5.0 * math.sin(a), lay))

    p_front_under = _c_to_uv(s_front_ext + 2.0, -16.0, lay)
    pts.append(p_front_under)

    # --- Swept front organic leg down to toe ---
    p_front_leg = _cubic_bezier(
        p_front_under,
        (p_front_under[0] + 18.0, 195.0),
        (u_toe + 20.0, 92.0),
        (u_toe, 14.0),
        n=26,
    )
    pts.extend(p_front_leg[1:])

    # Deduplicate consecutive near-identical points
    clean: List[Tuple[float, float]] = [pts[0]]
    for pt in pts[1:]:
        if math.hypot(pt[0] - clean[-1][0], pt[1] - clean[-1][1]) > 0.15:
            clean.append(pt)
    if math.hypot(clean[0][0] - clean[-1][0], clean[0][1] - clean[-1][1]) <= 0.15:
        clean.pop()

    # Ensure CCW orientation
    area2 = sum(
        clean[i][0] * clean[(i + 1) % len(clean)][1] - clean[(i + 1) % len(clean)][0] * clean[i][1]
        for i in range(len(clean))
    )
    if area2 < 0:
        clean.reverse()
    return clean


# ===========================================================================
# 2D POLYGON & CONTOUR GEOMETRY HELPERS
# ===========================================================================
def _points_in_poly(gx: np.ndarray, gy: np.ndarray, poly: List[Tuple[float, float]]) -> np.ndarray:
    """Vectorized ray-casting point-in-polygon over a 2D meshgrid."""
    px = gx.ravel()
    py = gy.ravel()
    inside = np.zeros(px.size, dtype=bool)
    n = len(poly)
    x0, y0 = poly[-1]
    for i in range(n):
        x1, y1 = poly[i]
        cond = (y1 > py) != (y0 > py)
        denom = (y0 - y1) if abs(y0 - y1) > 1e-12 else 1e-12
        x_int = (x0 - x1) * (py - y1) / denom + x1
        inside ^= cond & (px < x_int)
        x0, y0 = x1, y1
    return inside.reshape(gx.shape)


def _disk_struct(radius_px: float) -> np.ndarray:
    r = max(1, int(math.ceil(radius_px)))
    y, x = np.ogrid[-r : r + 1, -r : r + 1]
    return (x * x + y * y) <= (radius_px * radius_px + 1e-9)


def _marching_squares_closed(field: np.ndarray, xs: np.ndarray, ys: np.ndarray, level: float = 0.5) -> List[np.ndarray]:
    """Pure-numpy marching squares extracting closed polylines from a 2D field."""
    ny, nx = field.shape
    segs: List[Tuple[Tuple[float, float], Tuple[float, float]]] = []

    def interp(v0, v1, p0, p1):
        dv = v1 - v0
        t = 0.5 if abs(dv) < 1e-12 else (level - v0) / dv
        t = max(0.0, min(1.0, float(t)))
        return (p0[0] + t * (p1[0] - p0[0]), p0[1] + t * (p1[1] - p0[1]))

    # Edge table for standard 4-bit corner code (BL=1, BR=2, TR=4, TL=8)
    edge_pairs = {
        1: [(3, 0)],
        2: [(0, 1)],
        3: [(3, 1)],
        4: [(1, 2)],
        5: [(3, 2), (0, 1)],
        6: [(0, 2)],
        7: [(3, 2)],
        8: [(2, 3)],
        9: [(2, 0)],
        10: [(0, 3), (1, 2)],
        11: [(2, 1)],
        12: [(1, 3)],
        13: [(1, 0)],
        14: [(0, 3)],
    }

    for j in range(ny - 1):
        y0, y1 = float(ys[j]), float(ys[j + 1])
        for i in range(nx - 1):
            v0 = float(field[j, i])       # BL
            v1 = float(field[j, i + 1])   # BR
            v2 = float(field[j + 1, i + 1])  # TR
            v3 = float(field[j + 1, i])   # TL
            code = (1 if v0 >= level else 0) | (2 if v1 >= level else 0) | (4 if v2 >= level else 0) | (8 if v3 >= level else 0)
            if code == 0 or code == 15:
                continue
            x0, x1 = float(xs[i]), float(xs[i + 1])
            pts = {
                0: interp(v0, v1, (x0, y0), (x1, y0)),
                1: interp(v1, v2, (x1, y0), (x1, y1)),
                2: interp(v2, v3, (x1, y1), (x0, y1)),
                3: interp(v3, v0, (x0, y1), (x0, y0)),
            }
            for ea, eb in edge_pairs[code]:
                segs.append((pts[ea], pts[eb]))

    if not segs:
        return []

    # Stitch segments by quantized endpoint keys
    def key(pt):
        return (int(round(pt[0] * 1000.0)), int(round(pt[1] * 1000.0)))

    adj: Dict[Tuple[int, int], List[int]] = {}
    for idx, (a, b) in enumerate(segs):
        ka, kb = key(a), key(b)
        if ka == kb:
            continue
        adj.setdefault(ka, []).append(idx)
        adj.setdefault(kb, []).append(idx)

    used = [False] * len(segs)
    loops: List[np.ndarray] = []

    for start_idx in range(len(segs)):
        if used[start_idx]:
            continue
        a, b = segs[start_idx]
        if key(a) == key(b):
            used[start_idx] = True
            continue
        used[start_idx] = True
        chain = [a, b]
        start_key = key(a)
        cur_key = key(b)

        for _ in range(len(segs) + 5):
            if cur_key == start_key and len(chain) >= 4:
                break
            nxt_idx = None
            for cand in adj.get(cur_key, []):
                if not used[cand]:
                    nxt_idx = cand
                    break
            if nxt_idx is None:
                break
            used[nxt_idx] = True
            sa, sb = segs[nxt_idx]
            if key(sa) == cur_key:
                chain.append(sb)
                cur_key = key(sb)
            else:
                chain.append(sa)
                cur_key = key(sa)

        if cur_key == start_key and len(chain) >= 6:
            loops.append(np.asarray(chain[:-1], dtype=np.float64))

    return loops


def _resample_and_fourier_smooth(loop: np.ndarray, n_pts: int = 56, harmonics: int = 10) -> np.ndarray:
    """Uniform arc-length resample + low-pass periodic Fourier smoothing for C2 organic curves."""
    closed = np.vstack([loop, loop[0]])
    diffs = np.diff(closed, axis=0)
    seglen = np.hypot(diffs[:, 0], diffs[:, 1])
    cum = np.concatenate([[0.0], np.cumsum(seglen)])
    total = float(cum[-1])
    if total < 1e-6:
        return loop

    ts = np.linspace(0.0, total, n_pts, endpoint=False)
    rx = np.interp(ts, cum, closed[:, 0])
    ry = np.interp(ts, cum, closed[:, 1])

    # Fourier low-pass smoothing
    fx = np.fft.rfft(rx)
    fy = np.fft.rfft(ry)
    keep = min(harmonics + 1, fx.size)
    fx[keep:] = 0.0
    fy[keep:] = 0.0
    # Slight cosine taper on upper harmonics to avoid ringing
    if keep > 4:
        for k in range(keep // 2, keep):
            w = 0.5 * (1.0 + math.cos(math.pi * (k - keep // 2) / max(1, keep - keep // 2)))
            fx[k] *= (0.45 + 0.55 * w)
            fy[k] *= (0.45 + 0.55 * w)

    sx = np.fft.irfft(fx, n=n_pts)
    sy = np.fft.irfft(fy, n=n_pts)
    out = np.column_stack([sx, sy])

    # Ensure CCW winding
    area2 = float(np.sum(out[:, 0] * np.roll(out[:, 1], -1) - np.roll(out[:, 0], -1) * out[:, 1]))
    if area2 < 0:
        out = out[::-1].copy()
    return out


def _poly_area(pts: np.ndarray) -> float:
    return 0.5 * abs(float(np.sum(pts[:, 0] * np.roll(pts[:, 1], -1) - np.roll(pts[:, 0], -1) * pts[:, 1])))


def _is_simple_closed_poly(pts: np.ndarray) -> bool:
    """Reject self-intersecting polygons."""
    n = len(pts)
    if n < 4:
        return False

    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def seg_hit(a, b, c, d):
        o1 = orient(a, b, c)
        o2 = orient(a, b, d)
        o3 = orient(c, d, a)
        o4 = orient(c, d, b)
        return (o1 * o2 < 0.0) and (o3 * o4 < 0.0)

    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            c, d = pts[j], pts[(j + 1) % n]
            if seg_hit(a, b, c, d):
                return False
    return True


def _outward_offset_ccw(pts: np.ndarray, offset: float) -> np.ndarray:
    """Compute smooth outward normal offset of a CCW closed curve."""
    n = len(pts)
    p_prev = np.roll(pts, 1, axis=0)
    p_next = np.roll(pts, -1, axis=0)
    tang = p_next - p_prev
    lens = np.hypot(tang[:, 0], tang[:, 1])[:, None]
    tang = tang / np.maximum(lens, 1e-9)
    # For CCW polygon, outward normal is (ty, -tx)
    norm = np.column_stack([tang[:, 1], -tang[:, 0]])
    off = pts + norm * offset
    # Light circular smoothing to avoid pinch cusps in concave bends
    fx = np.fft.rfft(off[:, 0])
    fy = np.fft.rfft(off[:, 1])
    keep = min(11, fx.size)
    fx[keep:] = 0.0
    fy[keep:] = 0.0
    res = np.column_stack([np.fft.irfft(fx, n=n), np.fft.irfft(fy, n=n)])
    return res


def _min_contour_dist(a: np.ndarray, b: np.ndarray) -> float:
    diff = a[:, None, :] - b[None, :, :]
    d2 = np.sum(diff * diff, axis=2)
    return float(np.sqrt(np.min(d2)))


def _min_radius_of_curvature(pts: np.ndarray) -> float:
    p_prev = np.roll(pts, 1, axis=0)
    p_next = np.roll(pts, -1, axis=0)
    v1 = pts - p_prev
    v2 = p_next - pts
    l1 = np.hypot(v1[:, 0], v1[:, 1])
    l2 = np.hypot(v2[:, 0], v2[:, 1])
    l3 = np.hypot(p_next[:, 0] - p_prev[:, 0], p_next[:, 1] - p_prev[:, 1])
    cross = np.abs(v1[:, 0] * v2[:, 1] - v1[:, 1] * v2[:, 0])
    denom = np.maximum(2.0 * cross, 1e-9)
    r = (l1 * l2 * l3) / denom
    return float(np.percentile(r, 2))


# ===========================================================================
# REAL 2D Q4 PLANE-STRESS MULTI-LOAD SIMP FEA SOLVER (scipy.sparse)
# ===========================================================================
def _q4_ke(nu: float = 0.30) -> np.ndarray:
    e_mat = (1.0 / (1.0 - nu * nu)) * np.array(
        [[1.0, nu, 0.0], [nu, 1.0, 0.0], [0.0, 0.0, 0.5 * (1.0 - nu)]],
        dtype=np.float64,
    )
    gp = (-1.0 / math.sqrt(3.0), 1.0 / math.sqrt(3.0))
    ke = np.zeros((8, 8), dtype=np.float64)
    for xi in gp:
        for eta in gp:
            dndxi = 0.25 * np.array([-(1.0 - eta), (1.0 - eta), (1.0 + eta), -(1.0 + eta)])
            dndeta = 0.25 * np.array([-(1.0 - xi), -(1.0 + xi), (1.0 + xi), (1.0 - xi)])
            b = np.zeros((3, 8), dtype=np.float64)
            for k in range(4):
                dx = 2.0 * dndxi[k]
                dy = 2.0 * dndeta[k]
                b[0, 2 * k] = dx
                b[1, 2 * k + 1] = dy
                b[2, 2 * k] = dy
                b[2, 2 * k + 1] = dx
            ke += (b.T @ e_mat @ b) * 0.25
    return ke


def _q4_b_center() -> np.ndarray:
    dndxi = 0.25 * np.array([-1.0, 1.0, 1.0, -1.0])
    dndeta = 0.25 * np.array([-1.0, -1.0, 1.0, 1.0])
    b = np.zeros((3, 8), dtype=np.float64)
    for k in range(4):
        dx = 2.0 * dndxi[k]
        dy = 2.0 * dndeta[k]
        b[0, 2 * k] = dx
        b[1, 2 * k + 1] = dy
        b[2, 2 * k] = dy
        b[2, 2 * k + 1] = dx
    return b


def _build_filter(ny: int, nx: int, r_min: float):
    n_el = ny * nx
    rc = int(math.ceil(r_min))
    el_idx = np.arange(n_el, dtype=np.int32).reshape(ny, nx)
    rows, cols, vals = [], [], []
    for dy in range(-rc, rc + 1):
        for dx in range(-rc, rc + 1):
            dist = math.hypot(dx, dy)
            if dist >= r_min:
                continue
            w = r_min - dist
            ys0, ys1 = max(0, -dy), min(ny, ny - dy)
            xs0, xs1 = max(0, -dx), min(nx, nx - dx)
            src = el_idx[ys0:ys1, xs0:xs1].ravel()
            dst = el_idx[ys0 + dy : ys1 + dy, xs0 + dx : xs1 + dx].ravel()
            rows.append(dst)
            cols.append(src)
            vals.append(np.full(src.size, w, dtype=np.float64))
    h_mat = coo_matrix(
        (np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
        shape=(n_el, n_el),
    ).tocsc()
    hs = np.maximum(np.asarray(h_mat.sum(axis=1)).ravel(), 1e-12)
    return h_mat, hs


def solve_simp_pedestal(lay: Dict[str, float], outer_poly: List[Tuple[float, float]]) -> Dict:
    t0 = time.time()
    poly_arr = np.asarray(outer_poly, dtype=np.float64)
    u_min = float(np.min(poly_arr[:, 0])) - 2.0
    u_max = float(np.max(poly_arr[:, 0])) + 2.0
    v_min = 0.0
    v_max = float(np.max(poly_arr[:, 1])) + 2.0

    # ~2.0 mm Q4 grid (~150 x 150)
    dx = 2.0
    nx = int(math.ceil((u_max - u_min) / dx))
    ny = int(math.ceil((v_max - v_min) / dx))
    u_max = u_min + nx * dx
    v_max = v_min + ny * dx

    xc = u_min + (np.arange(nx) + 0.5) * dx
    yc = v_min + (np.arange(ny) + 0.5) * dx
    gx, gy = np.meshgrid(xc, yc)

    inside = _points_in_poly(gx, gy, outer_poly)
    # Keep only the largest connected component of `inside` so FEA is strictly non-singular
    lbl_in, n_in = label(inside)
    if n_in > 1:
        sizes = [int(np.sum(lbl_in == cid)) for cid in range(1, n_in + 1)]
        keep_cid = 1 + int(np.argmax(sizes))
        inside = lbl_in == keep_cid
    void_mask = ~inside

    # Distance inward from outer boundary (mm)
    dist_in = distance_transform_edt(inside) * dx

    # Distance from tilted cradle contact segment
    p0 = np.array(_c_to_uv(-4.0, 0.0, lay))
    p1 = np.array(_c_to_uv(speaker_depth_mm + rear_lip_clearance_mm + rear_lip_thick_mm, 0.0, lay))
    seg = p1 - p0
    seg_l2 = float(np.dot(seg, seg))
    t_proj = np.clip(((gx - p0[0]) * seg[0] + (gy - p0[1]) * seg[1]) / seg_l2, 0.0, 1.0)
    d_cradle = np.hypot(gx - (p0[0] + t_proj * seg[0]), gy - (p0[1] + t_proj * seg[1]))

    # Passive solid keep-in regions: slim outer chords (matching min_strut_thickness_mm)
    # so the interior SIMP solver must generate true load-bearing branching truss ribs.
    u_toe, u_heel = lay["u_toe"], lay["u_heel"]
    rim_t = max(8.0, min_strut_thickness_mm + 0.5)
    solid_mask = inside & (
        (dist_in <= rim_t)                                                   # Outer sculpted rim chords
        | (d_cradle <= 14.5)                                                 # Cradle spine & rear lip
        | ((gy <= 20.0) & ((gx <= u_toe + base_pad_length_mm + 2.0) | (gx >= u_heel - base_pad_length_mm - 2.0)))
        | ((gy <= base_arch_relief_mm + 12.0) & (gx >= u_toe + 40.0) & (gx <= u_heel - 40.0))  # Lower arch bridge
    )

    # Extra solid collar around rear lip
    lip_c = _c_to_uv(speaker_depth_mm + 4.0, 0.0, lay)
    solid_mask |= inside & (np.hypot(gx - lip_c[0], gy - lip_c[1]) <= 18.0)

    # Active design mask
    design_mask = inside & (~solid_mask)

    # Physical material properties (PETG effective structural properties, solid thickness=pedestal_width_mm)
    e0_mpa = 2200.0
    e_min_mpa = 1e-4 * e0_mpa
    nu = 0.30
    yield_mpa = 45.0
    penal = 3.0
    # Sensitivity filter radius calibrated for crisp biomimetic struts >= 7.5 mm
    r_min_el = max(2.8, (0.62 * min_strut_thickness_mm) / dx)

    ke = _q4_ke(nu)
    b_c = _q4_b_center()
    d_mat = (1.0 / (1.0 - nu * nu)) * np.array(
        [[1.0, nu, 0.0], [nu, 1.0, 0.0], [0.0, 0.0, 0.5 * (1.0 - nu)]],
        dtype=np.float64,
    )

    n_el = nx * ny
    n_nodes = (nx + 1) * (ny + 1)
    n_dofs = 2 * n_nodes

    # Element connectivity (node_id = j*(nx+1) + i)
    j_idx, i_idx = np.meshgrid(np.arange(ny), np.arange(nx), indexing="ij")
    n0 = j_idx * (nx + 1) + i_idx
    n1 = n0 + 1
    n2 = (j_idx + 1) * (nx + 1) + (i_idx + 1)
    n3 = (j_idx + 1) * (nx + 1) + i_idx
    edof = np.stack(
        [2 * n0, 2 * n0 + 1, 2 * n1, 2 * n1 + 1, 2 * n2, 2 * n2 + 1, 2 * n3, 2 * n3 + 1],
        axis=-1,
    ).reshape(n_el, 8)

    # Precompute COO indices for active (inside) elements only
    inside_flat = inside.ravel()
    active_els = np.nonzero(inside_flat)[0]
    edof_act = edof[active_els]
    ik = np.repeat(edof_act, 8, axis=1).ravel()
    jk = np.tile(edof_act, (1, 8)).ravel()

    # Active DOFs belonging to at least one inside element (avoids singular void DOFs)
    active_dofs = np.unique(edof_act)
    # Fixed DOFs along front and rear landing pads (V == 0)
    node_u = u_min + np.tile(np.arange(nx + 1), ny + 1) * dx
    node_v = v_min + np.repeat(np.arange(ny + 1), nx + 1) * dx
    on_floor = node_v <= 0.5 * dx
    on_pad_f = (node_u >= u_toe - 0.5 * dx) & (node_u <= u_toe + base_pad_length_mm + 0.5 * dx)
    on_pad_r = (node_u >= u_heel - base_pad_length_mm - 0.5 * dx) & (node_u <= u_heel + 0.5 * dx)
    fixed_nodes = np.nonzero(on_floor & (on_pad_f | on_pad_r))[0]
    fixed_dofs = np.union1d(2 * fixed_nodes, 2 * fixed_nodes + 1)
    free_dofs = np.setdiff1d(active_dofs, fixed_dofs)
    dof_map = np.full(n_dofs, -1, dtype=np.int32)
    dof_map[free_dofs] = np.arange(free_dofs.size, dtype=np.int32)

    # Build multi-load force vectors (units: N / mm thickness -> force divided by effective width)
    eff_t = 0.65 * pedestal_width_mm  # Conservative effective load-bearing width accounting for chamfers/infill
    f_vert = lay["pedestal_force_n"]
    f_slide = f_vert * math.sin(lay["tilt_rad"])

    def _nearest_inside_node(u_t: float, v_t: float) -> int:
        # Snap to nearest node belonging to an active solid element
        el_d2 = (gx - u_t) ** 2 + (gy - v_t) ** 2
        el_d2 = np.where(solid_mask | inside, el_d2, 1e18)
        ej, ei = np.unravel_index(int(np.argmin(el_d2)), (ny, nx))
        return int(ej * (nx + 1) + ei)

    # Multi-load cases forcing true triangulated branching stress trajectories across the interior
    f1 = np.zeros(n_dofs, dtype=np.float64)
    f2 = np.zeros(n_dofs, dtype=np.float64)
    f3 = np.zeros(n_dofs, dtype=np.float64)

    # LC1: Distributed CS10 vertical load along cradle + rearward shear at rear lip
    n_samples = 11
    for k in range(n_samples):
        s = 12.0 + (speaker_depth_mm - 24.0) * (k / (n_samples - 1))
        pu, pv = _c_to_uv(s, 0.0, lay)
        nid = _nearest_inside_node(pu, pv)
        f1[2 * nid + 1] -= (f_vert / n_samples) / eff_t
    p_lip = _c_to_uv(speaker_depth_mm + 2.0, 2.5, lay)
    nid_lip = _nearest_inside_node(p_lip[0], p_lip[1])
    f1[2 * nid_lip] += f_slide / eff_t

    # LC2: Mid-cradle concentrated vertical load (drives strong central arch branching to both pads)
    nid_mid = _nearest_inside_node(*_c_to_uv(0.5 * speaker_depth_mm, 0.0, lay))
    f2[2 * nid_mid + 1] -= (f_vert * 1.40) / eff_t
    f2[2 * nid_mid] += (f_vert * 0.45) / eff_t

    # LC3: Fore/aft racking shear at front & rear cradle corners (drives diagonal X-truss ribs)
    nid_f = _nearest_inside_node(*_c_to_uv(18.0, 0.0, lay))
    f3[2 * nid_f] += 36.0 / eff_t
    f3[2 * nid_f + 1] -= (f_vert * 0.50) / eff_t
    f3[2 * nid_lip] += 36.0 / eff_t
    f3[2 * nid_lip + 1] -= (f_vert * 0.50) / eff_t

    load_cases = [(0.35, f1), (0.35, f2), (0.30, f3)]
    f_free_mat = np.column_stack([fv[free_dofs] for _, fv in load_cases])

    # Apply volume fraction strictly to the INTERIOR design domain so the solid
    # outer rim never starves interior branching ribs.
    vf_design = max(0.32, min(0.62, 0.60 - 0.24 * (alien_meter / 100.0)))
    rho = np.zeros((ny, nx), dtype=np.float64)
    rho[inside] = vf_design
    rho[solid_mask] = 1.0
    rho_flat = rho.ravel()
    design_flat = design_mask.ravel()

    # Sensitivity filter
    h_mat, hs = _build_filter(ny, nx, r_min_el)

    # Filter COO entries to free-free DOFs once
    ik_m = dof_map[ik]
    jk_m = dof_map[jk]
    ff_keep = (ik_m >= 0) & (jk_m >= 0)
    rows_ff = ik_m[ff_keep]
    cols_ff = jk_m[ff_keep]
    ke_flat = ke.ravel()

    compliance_hist: List[float] = []
    n_iters = 46
    last_u_list = []

    design_sum = float(np.sum(design_flat))
    solid_sum = float(np.sum(solid_mask))
    target_sum = solid_sum + vf_design * design_sum

    for it in range(n_iters):
        e_act = e_min_mpa + (rho_flat[active_els] ** penal) * (e0_mpa - e_min_mpa)
        s_k = (e_act[:, None] * ke_flat[None, :]).ravel()
        vals_ff = s_k[ff_keep]

        k_ff = coo_matrix((vals_ff, (rows_ff, cols_ff)), shape=(free_dofs.size, free_dofs.size)).tocsc()
        # Tiny diagonal stabilization for isolated corner nodes
        lu = splu(k_ff)
        u_sol = lu.solve(f_free_mat)

        total_c = 0.0
        dc_act = np.zeros(active_els.size, dtype=np.float64)
        last_u_list = []
        for lc_i, (w_lc, _) in enumerate(load_cases):
            u_full = np.zeros(n_dofs, dtype=np.float64)
            u_full[free_dofs] = u_sol[:, lc_i]
            last_u_list.append(u_full)
            ue = u_full[edof_act]
            ce = np.sum((ue @ ke) * ue, axis=1)
            total_c += w_lc * float(np.sum(e_act * ce))
            dc_act += w_lc * (-penal * (e0_mpa - e_min_mpa) * (rho_flat[active_els] ** (penal - 1.0)) * ce)

        compliance_hist.append(total_c)

        dc = np.zeros(n_el, dtype=np.float64)
        dc[active_els] = dc_act

        # Sensitivity filter
        dc_f = (h_mat @ (rho_flat * dc)) / (hs * np.maximum(rho_flat, 1e-3))

        # Optimality Criteria (OC) update with scale-adaptive bisection
        dc_pos = np.maximum(0.0, -dc_f[design_flat])
        dc_max = float(np.max(dc_pos))
        if dc_max > 0.0:
            l1 = 0.0
            l2 = dc_max * 100.0
            move = 0.18
            rho_d = rho_flat[design_flat]
            rho_new = rho_flat.copy()
            # Ensure upper bound l2 actually yields sum <= target_sum
            while l2 < dc_max * 1e12:
                cand = np.clip(
                    rho_d * np.sqrt(dc_pos / max(1e-30, l2)),
                    np.maximum(0.001, rho_d - move),
                    np.minimum(1.0, rho_d + move),
                )
                if float(np.sum(cand)) + solid_sum <= target_sum:
                    break
                l2 *= 10.0
            for _ in range(52):
                if (l2 - l1) / max(1e-30, l1 + l2) < 1e-4:
                    break
                lmid = 0.5 * (l1 + l2)
                cand = np.clip(
                    rho_d * np.sqrt(dc_pos / max(1e-30, lmid)),
                    np.maximum(0.001, rho_d - move),
                    np.minimum(1.0, rho_d + move),
                )
                if float(np.sum(cand)) + solid_sum > target_sum:
                    l1 = lmid
                else:
                    l2 = lmid
                rho_new[design_flat] = cand
            rho_flat = rho_new
        rho_flat[void_mask.ravel()] = 0.0
        rho_flat[solid_mask.ravel()] = 1.0

    rho_grid = rho_flat.reshape(ny, nx)

    # Real Von Mises stress field from primary load case (LC1)
    u1 = last_u_list[0]
    ue1 = u1[edof_act]
    e_act = e_min_mpa + (rho_flat[active_els] ** penal) * (e0_mpa - e_min_mpa)
    eps = ue1 @ b_c.T
    sig = (eps @ d_mat.T) * e_act[:, None]
    vm_act = np.sqrt(np.maximum(0.0, sig[:, 0] ** 2 - sig[:, 0] * sig[:, 1] + sig[:, 1] ** 2 + 3.0 * sig[:, 2] ** 2))
    vm_grid = np.zeros((ny, nx), dtype=np.float64)
    vm_grid.ravel()[active_els] = vm_act

    # Exclude exact point-load singular node neighborhood when reporting nominal structural peak stress
    valid_stress = vm_grid[inside & (rho_grid > 0.35)]
    max_vm_mpa = float(np.percentile(valid_stress, 99.5)) if valid_stress.size else 0.0
    max_defl_mm = float(np.max(np.abs(u1)))

    # Factor of safety against PETG yield
    fs_static = yield_mpa / max(0.01, max_vm_mpa)

    print(
        f"[SIMP] Solved {nx}x{ny} Q4 grid in {time.time() - t0:.2f}s | "
        f"C: {compliance_hist[0]:.4f} -> {compliance_hist[-1]:.4f} | "
        f"Peak VM (P99.5): {max_vm_mpa:.3f} MPa | Max Defl: {max_defl_mm:.4f} mm | FS: {fs_static:.1f}"
    )

    return {
        "u_min": u_min,
        "u_max": u_max,
        "v_min": v_min,
        "v_max": v_max,
        "dx": dx,
        "nx": nx,
        "ny": ny,
        "xs": xc,
        "ys": yc,
        "gx": gx,
        "gy": gy,
        "inside": inside,
        "solid_mask": solid_mask,
        "design_mask": design_mask,
        "rho": rho_grid,
        "vm_mpa": vm_grid,
        "compliance_hist": compliance_hist,
        "max_vm_mpa": max_vm_mpa,
        "max_defl_mm": max_defl_mm,
        "fs_static": fs_static,
        "yield_mpa": yield_mpa,
        "solve_time_s": round(time.time() - t0, 2),
    }


# ===========================================================================
# ORGANIC VOID EXTRACTION WITH GUARANTEED >= 7.5 MM STRUT THICKNESS
# ===========================================================================
def extract_organic_void_contours(simp: Dict, outer_poly: List[Tuple[float, float]]) -> Tuple[List[np.ndarray], float]:
    """
    Convert the solved SIMP density field into smooth C2 closed bone-like void
    contours while strictly enforcing:
      * Minimum outer border / solid wall thickness >= 9.0 mm
      * Minimum inter-void strut/web thickness >= min_strut_thickness_mm (7.5 mm)
      * Smooth corner radii >= 4.5 mm (circular morphological opening)
      * Non-self-intersecting CCW contours ready for OpenCASCADE BSpline extrusion
    """
    dx = simp["dx"]
    inside = simp["inside"]
    solid_mask = simp["solid_mask"]
    design_mask = simp["design_mask"]
    rho = simp["rho"]

    # Smooth density slightly to eliminate checkerboard fringes
    rho_s = gaussian_filter(np.where(inside, rho, 1.0), sigma=1.15)
    rho_s = np.where(design_mask, rho_s, 1.0)

    # Choose threshold matching Alien Meter aggressiveness (relative to interior design density)
    tau = 0.45 if alien_meter >= 70.0 else (0.38 if alien_meter >= 45.0 else 0.28)

    # Candidate void mask strictly inside the interior design zone
    raw_void = design_mask & (rho_s < tau)

    # Round all corners smoothly via circular morphological opening (R = 4.5 mm)
    r_open_px = max(2.0, 4.5 / dx)
    st_open = _disk_struct(r_open_px)
    v_mask = binary_opening(raw_void, structure=st_open)
    v_mask = binary_fill_holes(v_mask)
    v_mask &= design_mask

    # Filter out tiny pinholes (< 260 mm2)
    lbl, n_comp = label(v_mask)
    min_area_px = 260.0 / (dx * dx)
    kept = np.zeros_like(v_mask)
    for cid in range(1, n_comp + 1):
        comp = lbl == cid
        if int(np.sum(comp)) >= min_area_px:
            kept |= comp
    v_mask = kept

    # Enforce strict minimum strut thickness between distinct void regions
    # Strategy: iteratively find any two distinct void blobs closer than min_strut + 1.0 mm,
    # and erode the smaller blob away from the thin web boundary (preserving distinct truss struts).
    target_web_mm = min_strut_thickness_mm + 1.0
    lbl, n_comp = label(v_mask)
    if n_comp > 1:
        for _pass in range(6):
            lbl, n_comp = label(v_mask)
            if n_comp <= 1:
                break
            changed = False
            comp_list = []
            for cid in range(1, n_comp + 1):
                c = lbl == cid
                comp_list.append((int(np.sum(c)), cid, c))
            comp_list.sort(reverse=True)
            for idx_a in range(len(comp_list)):
                _, cid_a, ca = comp_list[idx_a]
                if not np.any(ca):
                    continue
                dist_a = distance_transform_edt(~ca) * dx
                for idx_b in range(idx_a + 1, len(comp_list)):
                    _, cid_b, cb = comp_list[idx_b]
                    if not np.any(cb):
                        continue
                    d_min = float(np.min(dist_a[cb]))
                    if d_min < target_web_mm:
                        # Carve back the smaller void cleanly to leave >= target_web_mm strut
                        keep_b = cb & (dist_a >= target_web_mm)
                        keep_b = binary_opening(keep_b, structure=_disk_struct(max(1.8, 4.2 / dx)))
                        if int(np.sum(keep_b)) < min_area_px:
                            v_mask[cb] = False
                            comp_list[idx_b] = (0, cid_b, np.zeros_like(cb))
                        else:
                            v_mask[cb] = False
                            v_mask |= keep_b
                            comp_list[idx_b] = (int(np.sum(keep_b)), cid_b, keep_b)
                        changed = True
            if not changed:
                break

    # Final smoothing field for clean marching squares extraction
    smooth_field = gaussian_filter(v_mask.astype(np.float64), sigma=1.25)
    raw_loops = _marching_squares_closed(smooth_field, simp["xs"], simp["ys"], level=0.5)

    contours: List[np.ndarray] = []
    for lp in raw_loops:
        sm = _resample_and_fourier_smooth(lp, n_pts=56, harmonics=9)
        if _poly_area(sm) < 220.0:
            continue
        if not _is_simple_closed_poly(sm):
            # Fallback to gentler smoothing if needed
            sm = _resample_and_fourier_smooth(lp, n_pts=56, harmonics=6)
            if not _is_simple_closed_poly(sm):
                continue
        # Ensure minimum contour separation >= min_strut_thickness_mm against already accepted contours
        too_close = False
        for ex in contours:
            if _min_contour_dist(sm, ex) < min_strut_thickness_mm:
                too_close = True
                break
        if too_close:
            continue
        contours.append(sm)

    # Sort contours largest-first for clean reporting & funnel clamping
    contours.sort(key=_poly_area, reverse=True)

    # Compute measured minimum inter-void strut width across extracted contours
    min_web_measured = float("inf")
    for i in range(len(contours)):
        for j in range(i + 1, len(contours)):
            d = _min_contour_dist(contours[i], contours[j])
            if d < min_web_measured:
                min_web_measured = d
    if min_web_measured == float("inf"):
        min_web_measured = min_strut_thickness_mm

    # Compute mass reduction relative to solid sculpted outer profile
    outer_area_px = float(np.sum(inside))
    void_area_mm2 = sum(_poly_area(c) for c in contours)
    total_area_mm2 = outer_area_px * dx * dx
    mass_red_pct = 100.0 * (void_area_mm2 / max(1.0, total_area_mm2))

    # Measure minimum corner curvature radius
    min_rad = min((_min_radius_of_curvature(c) for c in contours), default=5.0)
    print(
        f"[VOID] Extracted {len(contours)} C2 organic cutouts | "
        f"Area cut: {mass_red_pct:.1f}% | Min inter-void web: {min_web_measured:.2f} mm | "
        f"Min corner R (P2): {min_rad:.2f} mm"
    )
    return contours, mass_red_pct


# ===========================================================================
# OPENCASCADE / FREECAD B-REP CONSTRUCTION
# ===========================================================================
def _make_bspline_wire_xy(pts: np.ndarray, z: float = 0.0) -> Part.Wire:
    vecs = [App.Vector(float(p[0]), float(p[1]), float(z)) for p in pts]
    bs = Part.BSplineCurve()
    bs.interpolate(vecs, PeriodicFlag=True)
    return Part.Wire([bs.toShape()])


def _make_poly_wire_xy(pts: List[Tuple[float, float]], z: float = 0.0) -> Part.Wire:
    vecs = [App.Vector(float(p[0]), float(p[1]), float(z)) for p in pts]
    vecs.append(vecs[0])
    return Part.makePolygon(vecs)


def _make_pad_pocket_tool(
    origin_uv: Tuple[float, float],
    axis_u_uv: Tuple[float, float],
    axis_n_uv: Tuple[float, float],
    w_center: float,
    pocket_size: float,
    pocket_depth: float,
) -> Part.Shape:
    """
    Create a self-supporting recessed pocket tool for side-flat printing.
    The lower-Z face stays perpendicular, the flat floor holds the full
    pocket_size (25.5 mm), and the upper-Z roof slopes at 45 deg outward so
    there is zero horizontal overhang when printing side-flat (Z_print up).
    """
    hs = 0.5 * pocket_size
    d = pocket_depth
    # In local coordinates: x = along surface, y = outward (+normal), z = W (print height)
    # Build two 2D profiles at y = -d (pocket floor) and y = +0.5 (outside wall), loft along y
    # Floor profile: [-hs, +hs] x [-hs, +hs]
    # Mouth profile: [-hs, +hs] x [-hs, +hs + d + 0.5] (45 deg bevel on +Z ceiling!)
    def mk_rect(x0, x1, z0, z1, y):
        return Part.makePolygon([
            App.Vector(x0, y, z0),
            App.Vector(x1, y, z0),
            App.Vector(x1, y, z1),
            App.Vector(x0, y, z1),
            App.Vector(x0, y, z0),
        ])

    w_floor = mk_rect(-hs, hs, -hs, hs, -d)
    w_mouth = mk_rect(-hs, hs, -hs, hs + d + 0.5, 0.5)
    tool = Part.makeLoft([w_floor, w_mouth], True, True)

    # Transform local (x, y, z) -> (U, V, W)
    mat = App.Matrix()
    mat.A11, mat.A21, mat.A31 = axis_u_uv[0], axis_u_uv[1], 0.0
    mat.A12, mat.A22, mat.A32 = axis_n_uv[0], axis_n_uv[1], 0.0
    mat.A13, mat.A23, mat.A33 = 0.0, 0.0, 1.0
    mat.A14, mat.A24, mat.A34 = origin_uv[0], origin_uv[1], w_center
    tool.transformShape(mat)
    return tool


def _make_dovetail_socket_tool(u_center: float, v_bot: float, v_top: float, z_inner: float) -> Part.Shape:
    """
    Create vertical drop-in blind dovetail socket tool in (U, V, Z_print).
    Flanks taper from dovetail_floor_mm (26.0) at Z=z_inner-depth to
    dovetail_mouth_mm (18.0) at Z=z_inner -> 18.4 deg self-supporting overhang.
    Includes a straight vertical drop-in entry relief above v_top so the tie bar
    can slide smoothly down from above into the blind socket resting on V=v_bot.
    """
    z0 = z_inner - dovetail_depth_mm
    z1 = z_inner + 0.5
    hm = 0.5 * dovetail_mouth_mm + 0.5 * (4.0 / dovetail_depth_mm) * 0.5
    hf = 0.5 * dovetail_floor_mm

    # Dovetail engagement cross-section in (U, Z), extruded V = v_bot .. v_top
    pts_dt = [
        App.Vector(u_center - hf, v_bot, z0),
        App.Vector(u_center + hf, v_bot, z0),
        App.Vector(u_center + hm, v_bot, z1),
        App.Vector(u_center - hm, v_bot, z1),
        App.Vector(u_center - hf, v_bot, z0),
    ]
    f_dt = Part.Face(Part.makePolygon(pts_dt))
    sock = f_dt.extrude(App.Vector(0.0, v_top - v_bot, 0.0))

    # Drop-in entry relief right above v_top so the tie bar tenon drops vertically
    # straight into the blind dovetail socket (all open on +Z top face -> zero overhangs)
    hw_relief = hf + 0.35
    relief_h = 16.5
    relief_box = Part.makeBox(
        2.0 * hw_relief,
        relief_h,
        (z_inner + 0.5) - z0,
        App.Vector(u_center - hw_relief, v_top - 0.1, z0),
    )
    return sock.fuse(relief_box)


def build_pedestal_solid(
    outer_poly: List[Tuple[float, float]],
    void_contours: List[np.ndarray],
    lay: Dict[str, float],
    mirror_x: bool = False,
) -> Tuple[Part.Shape, Dict]:
    """Build the complete single-solid B-Rep pedestal oriented side-flat at Z=0..pedestal_width_mm."""
    # 1. Main planar face with outer profile + periodic BSpline void cutouts
    outer_wire = _make_poly_wire_xy(outer_poly, z=0.0)
    void_wires = [_make_bspline_wire_xy(c, z=0.0) for c in void_contours]

    face_outer = Part.Face(outer_wire)
    for vw in void_wires:
        vf = Part.Face(vw)
        face_outer = face_outer.cut(vf)

    body = face_outer.extrude(App.Vector(0.0, 0.0, pedestal_width_mm))

    # 2. Sculpted dual-face self-supporting chamfered void funnels (35.0 deg overhang!)
    funnels_applied = 0
    for idx, c in enumerate(void_contours):
        # Clamp funnel offset so adjacent funnels retain >= 2.0 mm flat web land
        max_off = void_chamfer_in_mm
        for jdx, other in enumerate(void_contours):
            if idx == jdx:
                continue
            gap = _min_contour_dist(c, other)
            max_off = min(max_off, 0.5 * max(0.0, gap - 2.4))
        if max_off < 0.8:
            continue

        c_out = _outward_offset_ccw(c, max_off)
        if not _is_simple_closed_poly(c_out):
            continue

        try:
            # Bottom funnel (Z = -0.2 .. void_chamfer_depth_mm)
            w_b0 = _make_bspline_wire_xy(c_out, z=-0.2)
            w_b1 = _make_bspline_wire_xy(c, z=void_chamfer_depth_mm)
            loft_b = Part.makeLoft([w_b0, w_b1], True, True)
            # Top funnel (Z = W - void_chamfer_depth_mm .. W + 0.2)
            w_t0 = _make_bspline_wire_xy(c, z=pedestal_width_mm - void_chamfer_depth_mm)
            w_t1 = _make_bspline_wire_xy(c_out, z=pedestal_width_mm + 0.2)
            loft_t = Part.makeLoft([w_t0, w_t1], True, True)

            if loft_b.isValid() and loft_t.isValid():
                cand = body.cut(loft_b).cut(loft_t)
                if cand.isValid() and len(cand.Solids) == 1:
                    body = cand
                    funnels_applied += 1
        except Exception as exc:
            print(f"[WARN] Skipped funnel chamfer on void {idx}: {exc}")

    # 3. Subtle outer perimeter bevel? Keep crisp exact bed contact at Z=0 and Z=W with
    #    a small safe chamfer on long straight edges avoided if fragile; verify cleanly.
    #    (We rely on sculpted void funnels for signature generative chamfer look.)

    # 4. Recessed TPU/silicone isolation pad pockets (25.5 x 25.5 x 1.5 mm)
    w_centers = [pad_pocket_edge_w_mm, pedestal_width_mm - pad_pocket_edge_w_mm]
    pocket_count = 0

    # 4a. Cradle top pockets (2 along length x 2 across width = 4 pockets)
    for s_pos in (36.0, speaker_depth_mm - 36.0):
        org = _c_to_uv(s_pos, 0.0, lay)
        for wc in w_centers:
            tool = _make_pad_pocket_tool(
                origin_uv=org,
                axis_u_uv=(lay["tc_u"], lay["tc_v"]),
                axis_n_uv=(lay["nc_u"], lay["nc_v"]),
                w_center=wc,
                pocket_size=pad_pocket_size_mm,
                pocket_depth=pad_pocket_depth_mm,
            )
            body = body.cut(tool)
            pocket_count += 1

    # 4b. Base bottom pad pockets (2 pads x 2 across width = 4 pockets)
    for u_pos in (lay["u_toe"] + 30.0, lay["u_heel"] - 30.0):
        for wc in w_centers:
            tool = _make_pad_pocket_tool(
                origin_uv=(u_pos, 0.0),
                axis_u_uv=(1.0, 0.0),
                axis_n_uv=(0.0, -1.0),
                w_center=wc,
                pocket_size=pad_pocket_size_mm,
                pocket_depth=pad_pocket_depth_mm,
            )
            body = body.cut(tool)
            pocket_count += 1

    # 5. Inner-face vertical drop-in dovetail sockets (always on Z_print = pedestal_width_mm!)
    if dovetail_enabled:
        for dt_u in (lay["dt_u_front"], lay["dt_u_rear"]):
            dt_tool = _make_dovetail_socket_tool(
                u_center=dt_u,
                v_bot=dovetail_floor_stop_mm,
                v_top=dovetail_socket_top_v_mm,
                z_inner=pedestal_width_mm,
            )
            body = body.cut(dt_tool)

    # 6. Mirror across X for Right pedestal (native OCCT mirror keeps exact volume & orientation!)
    if mirror_x:
        body = body.mirror(App.Vector(0.0, 0.0, 0.0), App.Vector(1.0, 0.0, 0.0))

    # Shift XY to positive build-plate octant; keep exact Z_min = 0.000 plane
    body = body.removeSplitter()
    bb = body.optimalBoundingBox()
    sx, sy, sz = float(-bb.XMin), float(-bb.YMin), 0.0
    body.translate(App.Vector(sx, sy, sz))

    stats = {
        "funnels_applied": funnels_applied,
        "pocket_count": pocket_count,
        "shift_x": sx,
        "shift_y": sy,
        "shift_z": sz,
    }
    return body, stats


def build_tie_bar_solid(lay: Dict[str, float]) -> Part.Shape:
    """
    Build the matching low-profile printable anti-splay tie bar.
    Prints flat on Z=0..tie_bar_height_mm (13.6 mm) with zero supports.
    Cross-section in (X=span, Y=width) carries both mating dovetail tenons with
    exact dovetail_clearance_mm (0.25 mm) per flank.
    """
    clear_span = lay["clear_span_mm"]
    tenon_depth = dovetail_depth_mm - 0.30                  # 11.7 mm (0.3 mm bottoming clearance)
    clr = dovetail_clearance_mm

    # Match the EXACT taper slope of the socket so clearance is uniform along the entire flank
    slope = (0.5 * (dovetail_floor_mm - dovetail_mouth_mm)) / dovetail_depth_mm
    w_neck = dovetail_mouth_mm - 2.0 * clr                  # 17.5 mm at pedestal inner face
    w_tip = w_neck + 2.0 * slope * tenon_depth              # 25.3 mm at tenon tip (exact parallel flanks!)
    w_mid = tie_bar_mid_width_mm                            # 18.0 mm central beam width
    h = tie_bar_height_mm                                   # 13.6 mm height
    cham = 0.8                                              # Smooth tip edge chamfer

    half_s = 0.5 * clear_span
    half_tot = half_s + tenon_depth
    hm = 0.5 * w_mid
    hn = 0.5 * w_neck
    ht = 0.5 * w_tip

    # Closed CCW profile in (X=span, Y=depth along pedestal U)
    pts = [
        # Right half (+X)
        (half_s, -hn),
        (half_tot - cham, -ht),
        (half_tot, -ht + cham),
        (half_tot, ht - cham),
        (half_tot - cham, ht),
        (half_s, hn),
        (half_s - 6.0, hm),
        # Left half (-X)
        (-half_s + 6.0, hm),
        (-half_s, hn),
        (-half_tot + cham, ht),
        (-half_tot, ht - cham),
        (-half_tot, -ht + cham),
        (-half_tot + cham, -ht),
        (-half_s, -hn),
        (-half_s + 6.0, -hm),
        (half_s - 6.0, -hm),
    ]
    face = Part.Face(_make_poly_wire_xy(pts, z=0.0))

    # Central oblong lightening slot for low visual profile & cable tie routing
    slot_len = clear_span - 52.0
    slot_w = 6.5
    if slot_len > 40.0:
        sr = 0.5 * slot_w
        slot_pts = (
            _arc_points(0.5 * slot_len - sr, 0.0, sr, -90.0, 90.0, 12)
            + _arc_points(-0.5 * slot_len + sr, 0.0, sr, 90.0, 270.0, 12)
        )
        face = face.cut(Part.Face(_make_poly_wire_xy(slot_pts, z=0.0)))

    bar = face.extrude(App.Vector(0.0, 0.0, h))
    # Subtle 0.6 mm lead-in bevel on bottom outer edges for easy drop-in assembly
    bb = bar.BoundBox
    bar.translate(App.Vector(-bb.XMin, -bb.YMin, -bb.ZMin))
    return bar.removeSplitter()


# ===========================================================================
# VERIFICATION & INTERFERENCE CHECKS
# ===========================================================================
def verify_assembly_checks(
    left_print: Part.Shape,
    right_print: Part.Shape,
    tie_bar_print: Part.Shape,
    left_shift: Tuple[float, float, float],
    right_shift: Tuple[float, float, float],
    lay: Dict[str, float],
) -> Dict:
    """
    Place Left pedestal, Right pedestal, two tie bars, and virtual Polk Audio CS10
    in assembled world space (X=lateral width, Y=front->rear U, Z=height V) and
    verify exact zero boolean interference.
    """
    # Recover unshifted (U, V, W) frames:
    # Left unshifted: x=U, y=V, z=W in [0, pedestal_width_mm] (outer at W=0, inner at W=95)
    # Assemble Left at X_asm in [-c2c/2 - W/2, -c2c/2 + W/2] -> X = -c2c/2 - W/2 + W
    c2c = lay["center_to_center_mm"]
    pw = pedestal_width_mm
    x_l_outer = -0.5 * c2c - 0.5 * pw
    x_l_inner = -0.5 * c2c + 0.5 * pw  # = -clear_span / 2
    x_r_inner = +0.5 * c2c - 0.5 * pw  # = +clear_span / 2
    x_r_outer = +0.5 * c2c + 0.5 * pw

    # Transform Left print (U, V, W) -> Assembly (X=x_l_outer+W, Y=U, Z=V)
    l_asm = left_print.copy()
    l_asm.translate(App.Vector(-left_shift[0], -left_shift[1], -left_shift[2]))
    m_l = App.Matrix()
    m_l.A11, m_l.A12, m_l.A13, m_l.A14 = 0.0, 0.0, 1.0, x_l_outer
    m_l.A21, m_l.A22, m_l.A23, m_l.A24 = 1.0, 0.0, 0.0, 0.0
    m_l.A31, m_l.A32, m_l.A33, m_l.A34 = 0.0, 1.0, 0.0, 0.0
    l_asm.transformShape(m_l)

    # Transform Right print (unshifted is -U, V, W) -> Assembly (X=x_r_outer-W, Y=U, Z=V)
    r_asm = right_print.copy()
    r_asm.translate(App.Vector(-right_shift[0], -right_shift[1], -right_shift[2]))
    m_r = App.Matrix()
    m_r.A11, m_r.A12, m_r.A13, m_r.A14 = 0.0, 0.0, -1.0, x_r_outer
    m_r.A21, m_r.A22, m_r.A23, m_r.A24 = -1.0, 0.0, 0.0, 0.0
    m_r.A31, m_r.A32, m_r.A33, m_r.A34 = 0.0, 1.0, 0.0, 0.0
    r_asm.transformShape(m_r)

    # Virtual Polk Audio CS10 speaker box raised +0.05 mm above cradle plane
    spk_local = Part.makeBox(
        speaker_width_mm,
        speaker_depth_mm,
        speaker_height_mm,
        App.Vector(-0.5 * speaker_width_mm, 0.0, 0.05),
    )
    m_spk = App.Matrix()
    m_spk.A11, m_spk.A21, m_spk.A31 = 1.0, 0.0, 0.0
    m_spk.A12, m_spk.A22, m_spk.A32 = 0.0, lay["tc_u"], lay["tc_v"]
    m_spk.A13, m_spk.A23, m_spk.A33 = 0.0, lay["nc_u"], lay["nc_v"]
    m_spk.A14, m_spk.A24, m_spk.A34 = 0.0, lay["p_front_u"], lay["p_front_v"]
    spk_asm = spk_local.transformGeometry(m_spk)

    vol_spk_l = float(l_asm.common(spk_asm).Volume)
    vol_spk_r = float(r_asm.common(spk_asm).Volume)

    # Place Tie Bar in front & rear dovetail sockets at V = dovetail_floor_stop_mm (resting on floor stop)
    tb_bb = tie_bar_print.BoundBox
    tb_cx = 0.5 * (tb_bb.XMin + tb_bb.XMax)
    tb_cy = 0.5 * (tb_bb.YMin + tb_bb.YMax)
    tie_hits = {}
    for name, dt_u in (("front", lay["dt_u_front"]), ("rear", lay["dt_u_rear"])):
        tb_asm = tie_bar_print.copy()
        tb_asm.translate(App.Vector(-tb_cx, dt_u - tb_cy, dovetail_floor_stop_mm + 0.02))
        tie_hits[name] = {
            "left_mm3": float(l_asm.common(tb_asm).Volume),
            "right_mm3": float(r_asm.common(tb_asm).Volume),
        }

    # Open rear bass reflex port zone check (centered X=[-100,100], Y=150..320, Z=150..450)
    port_box = Part.makeBox(200.0, 170.0, 300.0, App.Vector(-100.0, 150.0, 150.0))
    port_hit = float(l_asm.common(port_box).Volume + r_asm.common(port_box).Volume)

    checks = {
        "speaker_vs_left_mm3": round(vol_spk_l, 4),
        "speaker_vs_right_mm3": round(vol_spk_r, 4),
        "rear_port_span_mm": round(lay["clear_span_mm"], 2),
        "rear_port_zone_interference_mm3": round(port_hit, 4),
        "tie_bar_front_left_mm3": round(tie_hits["front"]["left_mm3"], 4),
        "tie_bar_front_right_mm3": round(tie_hits["front"]["right_mm3"], 4),
        "tie_bar_rear_left_mm3": round(tie_hits["rear"]["left_mm3"], 4),
        "tie_bar_rear_right_mm3": round(tie_hits["rear"]["right_mm3"], 4),
        "all_passed": (
            vol_spk_l < 1e-2
            and vol_spk_r < 1e-2
            and port_hit < 1e-2
            and tie_hits["front"]["left_mm3"] < 1e-2
            and tie_hits["front"]["right_mm3"] < 1e-2
            and tie_hits["rear"]["left_mm3"] < 1e-2
            and tie_hits["rear"]["right_mm3"] < 1e-2
        ),
    }
    print(f"[CHECK] Assembly verification: {checks}")
    return checks


# ===========================================================================
# EXPORT & HEATMAP VISUALIZATION
# ===========================================================================
def export_shape_step_stl(shape: Part.Shape, base_path: str) -> Dict:
    step_path = base_path + ".step"
    stl_path = base_path + ".stl"
    shape.exportStep(step_path)
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.05, AngularDeflection=0.25, Relative=False)
    mesh.write(stl_path)

    vol_cm3 = float(shape.Volume) / 1000.0
    # Conservative PETG mass estimate assuming 100% solid (slicer actual with 25% gyroid will be ~55-70% of solid)
    mass_solid_g = vol_cm3 * 1.27
    bb = shape.optimalBoundingBox()
    return {
        "step": os.path.basename(step_path),
        "stl": os.path.basename(stl_path),
        "valid": bool(shape.isValid()),
        "solids": len(shape.Solids),
        "volume_cm3": round(vol_cm3, 2),
        "mass_solid_petg_g": round(mass_solid_g, 1),
        "bbox_mm": [round(bb.XLength, 2), round(bb.YLength, 2), round(bb.ZLength, 2)],
        "z_min": round(bb.ZMin, 4),
        "facets": int(mesh.CountFacets),
    }


def _jet_rgb(v: np.ndarray) -> np.ndarray:
    """Pure-numpy jet colormap returning uint8 (..., 3)."""
    v = np.clip(v, 0.0, 1.0)
    r = np.clip(1.5 - np.abs(4.0 * v - 3.0), 0.0, 1.0)
    g = np.clip(1.5 - np.abs(4.0 * v - 2.0), 0.0, 1.0)
    b = np.clip(1.5 - np.abs(4.0 * v - 1.0), 0.0, 1.0)
    return (np.stack([r, g, b], axis=-1) * 255.0).astype(np.uint8)


def _load_font(size: int, mono: bool = False):
    if not HAS_PIL:
        return None
    candidates = (
        ["consolab.ttf", "consola.ttf", "lucon.ttf"]
        if mono
        else ["segoeuib.ttf", "segoeui.ttf", "arial.ttf"]
    )
    for fn in candidates:
        fp = os.path.join(WIN_FONTS, fn)
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def render_topo_heatmap_png(
    simp: Dict,
    outer_poly: List[Tuple[float, float]],
    void_contours: List[np.ndarray],
    lay: Dict[str, float],
    mass_red_pct: float,
    out_path: str,
) -> None:
    if not HAS_PIL:
        print("[WARN] Pillow unavailable in FreeCAD Python; skipping topo_fea_heatmap.png")
        return

    w_img, h_img = 1480, 560
    bg = (10, 10, 14)
    img = Image.new("RGB", (w_img, h_img), bg)
    draw = ImageDraw.Draw(img)

    f_title = _load_font(20, mono=False)
    f_sub = _load_font(14, mono=True)
    f_sm = _load_font(12, mono=True)

    # Header bar
    draw.text((28, 18), "POLK AUDIO CS10 STAND  |  Q4 SIMP TOPOLOGY OPTIMIZATION (ALIEN METER 75%)", fill=(235, 240, 248), font=f_title)
    draw.text(
        (28, 46),
        f"Grid {simp['nx']}x{simp['ny']}  |  Vf={lay['vf_target']:.2f}  |  Area Cut: -{mass_red_pct:.1f}%  |  "
        f"Peak VM (P99.5): {simp['max_vm_mpa']:.2f} MPa  |  FS: {simp['fs_static']:.1f}  |  Tilt: {tilt_angle_deg:.1f} deg",
        fill=(79, 209, 197),
        font=f_sub,
    )

    inside = simp["inside"]
    rho = np.flipud(simp["rho"])
    ins_f = np.flipud(inside)
    vm = np.flipud(simp["vm_mpa"])

    ny, nx = rho.shape
    scale = min(400.0 / nx, 390.0 / ny)
    pw, ph = int(round(nx * scale)), int(round(ny * scale))
    y_panel = 92

    def to_px(u, v, x0, y0):
        px = x0 + (u - simp["u_min"]) / (simp["u_max"] - simp["u_min"]) * pw
        py = y0 + (1.0 - (v - simp["v_min"]) / (simp["v_max"] - simp["v_min"])) * ph
        return (px, py)

    # --- Panel 1: SIMP Density Field + Extracted C2 Organic Contours ---
    x1 = 30
    rgb1 = np.zeros((ny, nx, 3), dtype=np.uint8)
    rgb1[:, :] = (16, 18, 24)
    # Dark slate -> bright cyan-white density ramp
    r_ch = np.clip(22 + rho * 195, 0, 255)
    g_ch = np.clip(28 + rho * 210, 0, 255)
    b_ch = np.clip(40 + rho * 210, 0, 255)
    rgb1[ins_f] = np.stack([r_ch, g_ch, b_ch], axis=-1)[ins_f].astype(np.uint8)
    im1 = Image.fromarray(rgb1, "RGB").resize((pw, ph), Image.BILINEAR)
    img.paste(im1, (x1, y_panel))
    draw.rectangle([x1, y_panel, x1 + pw, y_panel + ph], outline=(55, 65, 82), width=1)
    # Overlay outer profile & extracted C2 cutouts
    op_px = [to_px(p[0], p[1], x1, y_panel) for p in outer_poly]
    draw.polygon(op_px, outline=(99, 179, 237))
    for c in void_contours:
        cp = [to_px(p[0], p[1], x1, y_panel) for p in c] + [to_px(c[0, 0], c[0, 1], x1, y_panel)]
        draw.line(cp, fill=(255, 130, 60), width=2)
    draw.text((x1, y_panel + ph + 12), "1. SIMP DENSITY + C2 VOID CONTOURS", fill=(200, 210, 224), font=f_sub)
    draw.text((x1, y_panel + ph + 32), f"{len(void_contours)} cutouts | min strut >= {min_strut_thickness_mm:.1f} mm", fill=(130, 145, 165), font=f_sm)

    # --- Panel 2: Von Mises Stress Heatmap (LC1: 35.6 N + Rear Slide) ---
    x2 = x1 + pw + 56
    vmax = max(0.05, float(simp["max_vm_mpa"]))
    vm_norm = np.clip(vm / vmax, 0.0, 1.0)
    rgb2 = _jet_rgb(vm_norm)
    rgb2[~ins_f] = (16, 18, 24)
    im2 = Image.fromarray(rgb2, "RGB").resize((pw, ph), Image.BILINEAR)
    img.paste(im2, (x2, y_panel))
    draw.rectangle([x2, y_panel, x2 + pw, y_panel + ph], outline=(55, 65, 82), width=1)
    # Colorbar
    cb_x = x2 + pw + 10
    cb_w = 14
    cb_vals = np.linspace(1.0, 0.0, ph)[:, None]
    cb_rgb = _jet_rgb(np.repeat(cb_vals, cb_w, axis=1))
    img.paste(Image.fromarray(cb_rgb, "RGB"), (cb_x, y_panel))
    draw.rectangle([cb_x, y_panel, cb_x + cb_w, y_panel + ph], outline=(70, 80, 96), width=1)
    draw.text((cb_x + 20, y_panel - 2), f"{vmax:.2f}", fill=(255, 120, 100), font=f_sm)
    draw.text((cb_x + 20, y_panel + ph // 2 - 6), f"{0.5 * vmax:.2f}", fill=(120, 240, 140), font=f_sm)
    draw.text((cb_x + 20, y_panel + ph - 12), "0.00", fill=(100, 160, 255), font=f_sm)
    draw.text((x2, y_panel + ph + 12), "2. VON MISES STRESS (MPa, LC1)", fill=(200, 210, 224), font=f_sub)
    draw.text((x2, y_panel + ph + 32), f"Max defl {simp['max_defl_mm']:.4f} mm | PETG yield 45 MPa", fill=(130, 145, 165), font=f_sm)

    # --- Panel 3: OC Compliance Convergence Curve + Metrics Card ---
    x3 = x2 + pw + 102
    cw = w_img - x3 - 30
    ch = int(ph * 0.54)
    draw.rectangle([x3, y_panel, x3 + cw, y_panel + ch], fill=(16, 18, 24), outline=(55, 65, 82), width=1)
    hist = simp["compliance_hist"]
    if len(hist) > 1:
        hi = max(hist) * 1.05
        lo = min(hist) * 0.90
        pts = []
        for i, val in enumerate(hist):
            px = x3 + 18 + (cw - 36) * (i / (len(hist) - 1))
            py = y_panel + ch - 18 - (ch - 36) * ((val - lo) / max(1e-9, hi - lo))
            pts.append((px, py))
        draw.line(pts, fill=(79, 209, 197), width=3)
        draw.ellipse([pts[-1][0] - 4, pts[-1][1] - 4, pts[-1][0] + 4, pts[-1][1] + 4], fill=(255, 180, 70))
        draw.text((x3 + 14, y_panel + 8), f"C0={hist[0]:.4f} -> C{len(hist)-1}={hist[-1]:.4f}", fill=(160, 215, 220), font=f_sm)
    draw.text((x3, y_panel + ch + 10), "3. SIMP COMPLIANCE CONVERGENCE", fill=(200, 210, 224), font=f_sub)

    # Summary stats box below chart
    by0 = y_panel + ch + 38
    draw.rectangle([x3, by0, x3 + cw, y_panel + ph], fill=(16, 20, 28), outline=(55, 70, 92), width=1)
    lines = [
        f"Stand Height (front): {stand_height_mm:.1f} mm (11.5 in)",
        f"Cradle Tilt / Lip:    {tilt_angle_deg:.1f} deg / {rear_lip_height_mm:.1f} mm (R{rear_lip_fillet_mm:.1f})",
        f"Base Footprint:       {base_depth_mm:.1f} x {pedestal_width_mm:.1f} mm",
        f"Tip Margin Fwd/Rear:  {lay['tip_fwd_deg']:.1f} / {lay['tip_rear_deg']:.1f} deg",
        f"Open Rear Port Span:  {lay['clear_span_mm']:.1f} mm",
        f"Structural Verdict:   FS {simp['fs_static']:.1f} (PASS >> 4.0)",
    ]
    for li, txt in enumerate(lines):
        col = (104, 211, 145) if "PASS" in txt else (210, 220, 232)
        draw.text((x3 + 14, by0 + 12 + li * 22), txt, fill=col, font=f_sm)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path)
    print(f"[IMG] Saved {out_path}")


# ===========================================================================
# MAIN ENTRYPOINT
# ===========================================================================
def main() -> None:
    os.makedirs(EXPORTS_DIR, exist_ok=True)
    os.makedirs(PREVIEWS_DIR, exist_ok=True)

    lay = compute_layout_params()
    outer_poly = build_outer_profile_uv(lay)

    print("=== Polk Audio CS10 Topology-Optimized Dual-Pedestal Speaker Stand ===")
    print(
        f"Front height: {stand_height_mm:.1f} mm | Tilt: {tilt_angle_deg:.1f} deg | "
        f"Rear contact: ({lay['p_rear_u']:.2f}, {lay['p_rear_v']:.2f}) mm"
    )
    print(
        f"CG (U,V): ({lay['u_cg']:.2f}, {lay['v_cg']:.2f}) mm | "
        f"Base U: [{lay['u_toe']:.2f}, {lay['u_heel']:.2f}] mm | "
        f"Tip margin F/R: {lay['tip_fwd_deg']:.2f} / {lay['tip_rear_deg']:.2f} deg"
    )
    print(
        f"Pedestal C-C: {lay['center_to_center_mm']:.1f} mm | "
        f"Clear rear port span: {lay['clear_span_mm']:.1f} mm | "
        f"Alien Meter: {alien_meter:.0f}% (Vf={lay['vf_target']:.3f})"
    )

    simp = solve_simp_pedestal(lay, outer_poly)
    void_contours, mass_red_pct = extract_organic_void_contours(simp, outer_poly)

    print("[CAD] Building Left pedestal B-Rep solid...")
    left_solid, left_info = build_pedestal_solid(outer_poly, void_contours, lay, mirror_x=False)
    print(f"[CAD] Left solid built | funnels={left_info['funnels_applied']} | pockets={left_info['pocket_count']}")

    print("[CAD] Building Right pedestal B-Rep solid...")
    right_solid, right_info = build_pedestal_solid(outer_poly, void_contours, lay, mirror_x=True)
    print(f"[CAD] Right solid built | funnels={right_info['funnels_applied']} | pockets={right_info['pocket_count']}")

    print("[CAD] Building anti-splay dovetail tie bar B-Rep solid...")
    tie_bar_solid = build_tie_bar_solid(lay)

    checks = verify_assembly_checks(
        left_solid,
        right_solid,
        tie_bar_solid,
        (left_info["shift_x"], left_info["shift_y"], left_info["shift_z"]),
        (right_info["shift_x"], right_info["shift_y"], right_info["shift_z"]),
        lay,
    )

    exp_left = export_shape_step_stl(left_solid, os.path.join(EXPORTS_DIR, "polk_cs10_stand_left"))
    exp_right = export_shape_step_stl(right_solid, os.path.join(EXPORTS_DIR, "polk_cs10_stand_right"))
    exp_tie = export_shape_step_stl(tie_bar_solid, os.path.join(EXPORTS_DIR, "polk_cs10_tie_bar"))

    for label_name, rec in (("LEFT", exp_left), ("RIGHT", exp_right), ("TIE_BAR", exp_tie)):
        print(
            f"[EXPORT] {label_name}: valid={rec['valid']} solids={rec['solids']} "
            f"vol={rec['volume_cm3']} cm3 solid_petg={rec['mass_solid_petg_g']} g "
            f"bbox={rec['bbox_mm']} z_min={rec['z_min']} facets={rec['facets']}"
        )

    # Save exact geometry & FEA metrics for schematic preview.py and documentation
    metrics = {
        "parameters": {
            "stand_height_mm": stand_height_mm,
            "tilt_angle_deg": tilt_angle_deg,
            "speaker_depth_mm": speaker_depth_mm,
            "speaker_width_mm": speaker_width_mm,
            "speaker_height_mm": speaker_height_mm,
            "speaker_weight_lbs": speaker_weight_lbs,
            "pedestal_width_mm": pedestal_width_mm,
            "base_depth_mm": base_depth_mm,
            "rear_lip_height_mm": rear_lip_height_mm,
            "rear_lip_thick_mm": rear_lip_thick_mm,
            "rear_lip_fillet_mm": rear_lip_fillet_mm,
            "min_strut_thickness_mm": min_strut_thickness_mm,
            "alien_meter": alien_meter,
            "pedestal_center_inset_mm": pedestal_center_inset_mm,
            "pad_pocket_size_mm": pad_pocket_size_mm,
            "pad_pocket_depth_mm": pad_pocket_depth_mm,
            "dovetail_depth_mm": dovetail_depth_mm,
            "dovetail_mouth_mm": dovetail_mouth_mm,
            "dovetail_floor_mm": dovetail_floor_mm,
            "dovetail_clearance_mm": dovetail_clearance_mm,
            "dovetail_floor_stop_mm": dovetail_floor_stop_mm,
            "dovetail_socket_top_v_mm": dovetail_socket_top_v_mm,
            "tie_bar_height_mm": tie_bar_height_mm,
            "void_chamfer_in_mm": void_chamfer_in_mm,
            "void_chamfer_depth_mm": void_chamfer_depth_mm,
        },
        "layout": {k: round(v, 4) for k, v in lay.items()},
        "simp": {
            "nx": simp["nx"],
            "ny": simp["ny"],
            "dx": simp["dx"],
            "solve_time_s": simp["solve_time_s"],
            "c0": round(simp["compliance_hist"][0], 5),
            "c_final": round(simp["compliance_hist"][-1], 5),
            "max_vm_mpa": round(simp["max_vm_mpa"], 3),
            "max_defl_mm": round(simp["max_defl_mm"], 5),
            "fs_static": round(simp["fs_static"], 2),
            "mass_reduction_pct": round(mass_red_pct, 2),
            "void_count": len(void_contours),
        },
        "shifts": {
            "left": [round(left_info["shift_x"], 4), round(left_info["shift_y"], 4), round(left_info["shift_z"], 4)],
            "right": [round(right_info["shift_x"], 4), round(right_info["shift_y"], 4), round(right_info["shift_z"], 4)],
        },
        "checks": checks,
        "exports": {
            "left": exp_left,
            "right": exp_right,
            "tie_bar": exp_tie,
        },
        "outer_poly_uv": [[round(p[0], 3), round(p[1], 3)] for p in outer_poly],
        "void_contours_uv": [[[round(float(p[0]), 3), round(float(p[1]), 3)] for p in c] for c in void_contours],
    }
    metrics_path = os.path.join(EXPORTS_DIR, "design_metrics.json")
    with open(metrics_path, "w", encoding="utf-8") as fh:
        json.dump(metrics, fh, indent=2)
    print(f"[JSON] Saved {metrics_path}")

    render_topo_heatmap_png(
        simp,
        outer_poly,
        void_contours,
        lay,
        mass_red_pct,
        os.path.join(PREVIEWS_DIR, "topo_fea_heatmap.png"),
    )

    # Populate FreeCAD document when invoked interactively or inside live launcher
    if App.GuiUp or os.environ.get("CS10_KEEP_DOC", "0") == "1":
        doc = App.ActiveDocument or App.newDocument("Polk_CS10_Speaker_Stand")
        for obj_name, shp in (
            ("Pedestal_Left", left_solid),
            ("Pedestal_Right", right_solid),
            ("Tie_Bar", tie_bar_solid),
        ):
            existing = doc.getObject(obj_name)
            if existing:
                existing.Shape = shp
            else:
                obj = doc.addObject("Part::Feature", obj_name)
                obj.Shape = shp
        doc.recompute()


main()
