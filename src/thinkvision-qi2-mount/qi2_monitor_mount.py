#!/usr/bin/env python3
"""
ThinkVision T24i Wireless Qi2 Monitor Mount Family (SIMP Topology Optimized)
=============================================================================

Parametric, real SIMP FEA topology-optimized (Alien Meter 60%) 3D-printable
mount family for the ESR Qi2 Magnetic Wireless Charger (ASIN B0CXDBBCQY:
58.75 mm diameter x 8.50 mm thick) mounted to a 2x2 Lenovo ThinkVision T24i
monitor array (16.5 mm bezel thickness, 2.0 mm visible front frame).

Engineering Highlights:
* Open 195-degree C-cradle (+0.50 mm diametral clearance -> 59.25 mm bore)
  immune to FDM over-extrusion tolerances, with top 165-deg insertion chute.
* Zero-gap MagSafe retention: cradle rim stops 0.25 mm below puck face
  (11.85 mm vs 12.10 mm), using an inward 45-deg retaining bevel (0.55 mm
  overhang) + compliant spring-flex tip slots + rear 32x32x0.5 mm VHB pocket
  with centered 18 mm thermal/push-out vent.
* Hybrid USB-C pass-through + detented cord routing: wide 14.40 x 10.55 mm
  collar feed-in window (r = 29.6..50.0 mm) passes the 11.0 x 6.2 x 42.0 mm
  USB-C plug cleanly from front to back, stepping down to a 7.40 mm rigid
  neck tail pocket and a sleek 5.40 x 6.40 mm vaulted braided-cord channel
  with staggered snap-in retention detents (0.75 mm overhang) along the arm
  and rear VHB wing.
* Exact 3-axis zero-roll optical compensation:
    R_mount = R_x(-mon_pitch) @ R_y(yaw) @ R_x(target_pitch)
  - Style 1 (side_0deg): mon 0 deg -> phone 0 deg pitch, +-12 deg inward yaw
  - Style 2 (side_21p8deg): mon 21.8 deg -> phone 11.0 deg down, +-12 deg yaw
  - Style 3 (top_21p8deg): mon 21.8 deg -> phone 11.0 deg down, 0 deg yaw
  - Style 4 (side_0deg_yaw45): mon 0 deg -> phone 0 deg pitch, +-45 deg inward yaw (Zoom cam)
  - Style 5 (side_21p8deg_yaw45): mon 21.8 deg -> phone 11.0 deg down, +-45 deg yaw (Zoom cam)
* Real 2D Q4 plane-stress multi-load SIMP FEA solver (scipy.sparse) generating
  dual-depth chamfered organic truss ribs (10.5 mm chords, 7.2 mm webs).

Execution:
  python src/thinkvision-qi2-mount/qi2_monitor_mount.py --all --previews
"""

from __future__ import annotations

import argparse
import math
import os
import struct
import time
from dataclasses import dataclass
from typing import Dict, List, Tuple

import manifold3d
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, zoom
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu

# ---------------------------------------------------------------------------
# Paths & Typography
# ---------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
EXPORTS_DIR = os.path.join(HERE, "exports")
PREVIEWS_DIR = os.path.join(HERE, "previews")
WIN_FONTS = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")

# ---------------------------------------------------------------------------
# Parametric Mechanical Specifications (mm & degrees)
# ---------------------------------------------------------------------------
# ESR Qi2 Puck (B0CXDBBCQY)
PUCK_DIA_MM = 58.75
PUCK_THICK_MM = 8.50
PUCK_CLR_DIA_MM = 0.50                     # +0.50 mm diametral clearance
BORE_DIA_MM = PUCK_DIA_MM + PUCK_CLR_DIA_MM  # 59.25 mm
BORE_R_MM = BORE_DIA_MM / 2.0              # 29.625 mm

CRADLE_WRAP_DEG = 195.0                    # Centered at -90 deg (open 165 deg top)
CRADLE_HALF_SPAN_DEG = CRADLE_WRAP_DEG / 2.0  # 97.5 deg -> [-187.5, +7.5]
CRADLE_WALL_MM = 4.00
CRADLE_OUTER_R_MM = BORE_R_MM + CRADLE_WALL_MM  # 33.625 mm (OD = 67.25 mm)
BACKPLATE_T_MM = 3.20                      # Puck seats Z_c = 3.20..11.70 mm
Z_PUCK_MID_MM = BACKPLATE_T_MM + PUCK_THICK_MM / 2.0  # 7.45 mm exact mid-thickness

# Zero-gap front retention rim & compliant tips
CRADLE_HEIGHT_MM = BACKPLATE_T_MM + 8.35   # 11.55 mm (0.15 mm recessed below 11.70 mm face)
RET_LIP_RADIAL_MM = 0.55                   # Inward 45-deg bevel across Z = 11.00..11.55 mm
OUTER_RIM_CHAMFER_MM = 1.40                # Outer front bevel for crisp 1.4 mm rim profile
FLEX_SLOT_W_MM = 1.40                      # Relief cutout behind upper 195-deg tips
FLEX_SLOT_SPAN_DEG = 11.5                  # Compact arc span -> >= 4 mm collar wall beside 14.4 mm notch
FLEX_ARM_THICK_MM = 1.65                   # Compliant inner spring finger thickness
FLEX_GUARD_THICK_MM = 1.60                 # Outer protective guard around flex ear

# Rear VHB puck pocket & thermal/finger-push vent
PUCK_VHB_SIZE_MM = 32.0
PUCK_VHB_DEPTH_MM = 0.50
THERMAL_VENT_DIA_MM = 18.0

# Front-Concealed USB-C Feed-In Window + Snug Detented Braided-Cord Channel
SIDE_BOOT_DEG = -158.0                     # Radial exit angle toward lower side monitor root
TOP_BOOT_DEG = -90.0                       # Straight downward exit toward top monitor root
NECK_FEED_W_MM = 14.40                     # Wide USB-C plug feed-in entry (11.0 mm plug + 3.4 mm margin)
NECK_FEED_END_R_MM = 50.00                 # 20.4 mm radial feed window -> 8.34 mm rigid diagonal clearance
NECK_TAIL_W_MM = 7.40                      # Snug pocket for 6.0x6.0x29.0 mm rigid neck tail (r=49..60.1 mm)
NECK_LEN_MM = 30.50                        # Clears 29.0 mm rigid neck + 1.5 mm bend relief
NECK_FASCIA_Z_MM = 10.55                   # Solid 1.00 mm (5-layer) front fascia -> +4.35 mm over 6.2 mm plug
NECK_COLLAR_CUT_R_MM = CRADLE_OUTER_R_MM   # Matches 33.625 mm outer collar radius (zero fascia slit)

CORD_CH_W_MM = 5.40                        # Sleek drop-in braided cord channel (~4.0 mm cable)
CORD_CH_DEPTH_MM = 6.40                    # Z_c = 0.0..4.80 mm + 45-deg vaulted roof (4.80..6.40 mm)
CORD_NIB_OVERHANG_MM = 0.75                # Staggered snap-in detents -> 3.90 mm click-in throat
NECK_FEED_SPINE_HALF_W = 10.6              # 21.2 mm spine around 14.40 mm feed-in opening
NECK_TAIL_SPINE_HALF_W = 7.2               # 14.4 mm spine around 7.40 mm neck tail
CORD_SPINE_HALF_W = 6.5                    # 13.0 mm sleek spine around 5.40 mm cord channel

# SIMP Topology Optimization & Dual-Depth Ribbing
ALIEN_METER_PCT = 60.0
SIMP_VOL_FRAC = 0.44
SIMP_PENAL = 3.0
SIMP_R_MIN_ELEM = 2.6
SIMP_ITERS = 42
CHORD_THICK_MM = CRADLE_HEIGHT_MM          # 11.55 mm uniform front plane
WEB_THICK_MM = 7.20                        # Recessed interior SIMP branching truss webs
RIB_CHAMFER_MM = 0.60                      # 45-deg edge break on chords and webs

# Lenovo ThinkVision T24i Bezel Saddle (16.5 mm thick, 2.0 mm front frame)
MON_BEZEL_T_MM = 16.50
MON_VHB_ALLOW_MM = 1.00                    # Double-sided 3M VHB tape allowance
SADDLE_GAP_MM = MON_BEZEL_T_MM + MON_VHB_ALLOW_MM  # 17.50 mm
SADDLE_FRONT_LIP_MM = 1.80                 # Strictly < 2.0 mm front frame (0 pixel block)
SADDLE_FRONT_WALL_MM = 2.40
SADDLE_REAR_WING_MM = 18.00                # Rear VHB bonding wing depth
SADDLE_WALL_T_MM = 3.80
SADDLE_SPAN_SIDE_MM = 82.00
SADDLE_SPAN_TOP_MM = 74.00

# Optical Geometry & Phone Offsets
VIEWER_DIST_IN = 32.0                      # ~812.8 mm from eye to phone
TOP_MON_PITCH_DEG = 21.8
TOP_TARGET_PITCH_DEG = 11.0                # Matches atan(163/813) = 11.3 deg to eyes
SIDE_YAW_MAG_DEG = 12.0                    # Shallow inward yaw for adjacent viewing
SIDE_YAW_ZOOM_DEG = 45.0                   # Deep inward yaw aiming at centered 32" viewer between monitors

OFFSETS_MM = {
    ("side", "portrait"): 52.0,
    ("side", "landscape"): 88.0,
    ("top", "landscape"): 64.0,            # 65.15 mm reach > 29 mm rigid neck + bend clearance
    ("top", "portrait"): 88.0,
}


@dataclass(frozen=True)
class MountVariant:
    key: str
    style: str            # "side_0deg" | "side_21p8deg" | "top_21p8deg" | "side_0deg_yaw45" | "side_21p8deg_yaw45"
    mount_edge: str       # "side" | "top"
    side: str             # "right" | "left" | "center"
    orientation: str      # "portrait" | "landscape"
    mon_pitch_deg: float
    target_pitch_deg: float
    yaw_deg: float
    offset_mm: float
    y_hub_mm: float
    z_hub_mm: float
    reach_mm: float
    simp_key: str
    label: str


def build_variant_catalog() -> List[MountVariant]:
    """Return the exact 18-variant specification list (Styles 1-5)."""
    variants: List[MountVariant] = []

    # Style 1: Side Mount on Bottom 0.0 deg Monitors, 12 deg yaw (4 STLs)
    side_reach_12 = {
        ori: OFFSETS_MM[("side", ori)] / math.cos(math.radians(SIDE_YAW_MAG_DEG))
        for ori in ("portrait", "landscape")
    }
    for ori in ("portrait", "landscape"):
        off = OFFSETS_MM[("side", ori)]
        z_hub = -13.2 if ori == "portrait" else -5.8
        for side, yaw_sign in (("right", -1.0), ("left", +1.0)):
            variants.append(
                MountVariant(
                    key=f"qi2_side_0deg_{side}_{ori}",
                    style="side_0deg",
                    mount_edge="side",
                    side=side,
                    orientation=ori,
                    mon_pitch_deg=0.0,
                    target_pitch_deg=0.0,
                    yaw_deg=yaw_sign * SIDE_YAW_MAG_DEG,
                    offset_mm=off,
                    y_hub_mm=0.0,
                    z_hub_mm=z_hub,
                    reach_mm=side_reach_12[ori],
                    simp_key=f"side_{ori}",
                    label=f"Style 1 Side 0deg {side.title()} {ori.title()}",
                )
            )

    # Style 2: Side Mount on Top 21.8 deg Pitched Monitors -> 11.0 deg Target, 12 deg yaw (4 STLs)
    for ori in ("portrait", "landscape"):
        off = OFFSETS_MM[("side", ori)]
        z_hub = -19.8 if ori == "portrait" else -12.5
        for side, yaw_sign in (("right", -1.0), ("left", +1.0)):
            variants.append(
                MountVariant(
                    key=f"qi2_side_21p8deg_{side}_{ori}",
                    style="side_21p8deg",
                    mount_edge="side",
                    side=side,
                    orientation=ori,
                    mon_pitch_deg=TOP_MON_PITCH_DEG,
                    target_pitch_deg=TOP_TARGET_PITCH_DEG,
                    yaw_deg=yaw_sign * SIDE_YAW_MAG_DEG,
                    offset_mm=off,
                    y_hub_mm=0.0,
                    z_hub_mm=z_hub,
                    reach_mm=side_reach_12[ori],
                    simp_key=f"side_{ori}",
                    label=f"Style 2 Side 21.8deg {side.title()} {ori.title()}",
                )
            )

    # Style 3: Top Mount on Top 21.8 deg Pitched Monitors -> 11.0 deg Target (2 STLs)
    for ori in ("landscape", "portrait"):
        off = OFFSETS_MM[("top", ori)]
        z_hub = -14.5 if ori == "landscape" else -18.5
        reach = off / math.cos(math.radians(TOP_MON_PITCH_DEG - TOP_TARGET_PITCH_DEG))
        variants.append(
            MountVariant(
                key=f"qi2_top_21p8deg_{ori}",
                style="top_21p8deg",
                mount_edge="top",
                side="center",
                orientation=ori,
                mon_pitch_deg=TOP_MON_PITCH_DEG,
                target_pitch_deg=TOP_TARGET_PITCH_DEG,
                yaw_deg=0.0,
                offset_mm=off,
                y_hub_mm=0.0,
                z_hub_mm=z_hub,
                reach_mm=reach,
                simp_key=f"top_{ori}",
                label=f"Style 3 Top 21.8deg {ori.title()}",
            )
        )

    # Style 4: Side Mount on Bottom 0.0 deg Monitors, 45.0 deg Inward Yaw for Zoom Cam (4 STLs)
    style4_specs = {
        "portrait": (52.0, 0.0, 24.6, 65.1, "side_portrait_yaw45_0"),
        "landscape": (88.0, 0.0, 60.6, 116.1, "side_landscape_yaw45"),
    }
    for ori in ("portrait", "landscape"):
        off, y_hub, z_hub, reach, skey = style4_specs[ori]
        for side, yaw_sign in (("right", -1.0), ("left", +1.0)):
            variants.append(
                MountVariant(
                    key=f"qi2_side_0deg_yaw45_{side}_{ori}",
                    style="side_0deg_yaw45",
                    mount_edge="side",
                    side=side,
                    orientation=ori,
                    mon_pitch_deg=0.0,
                    target_pitch_deg=0.0,
                    yaw_deg=yaw_sign * SIDE_YAW_ZOOM_DEG,
                    offset_mm=off,
                    y_hub_mm=y_hub,
                    z_hub_mm=z_hub,
                    reach_mm=reach,
                    simp_key=skey,
                    label=f"Style 4 Side 0deg 45yaw {side.title()} {ori.title()}",
                )
            )

    # Style 5: Side Mount on Top 21.8 deg Pitched Monitors -> 11.0 deg Target, 45.0 deg Inward Yaw (4 STLs)
    style5_specs = {
        "portrait": (62.0, 20.4, 26.0, 79.3, "side_portrait_yaw45_21p8"),
        "landscape": (88.0, 30.0, 50.1, 116.1, "side_landscape_yaw45"),
    }
    for ori in ("portrait", "landscape"):
        off, y_hub, z_hub, reach, skey = style5_specs[ori]
        for side, yaw_sign in (("right", -1.0), ("left", +1.0)):
            variants.append(
                MountVariant(
                    key=f"qi2_side_21p8deg_yaw45_{side}_{ori}",
                    style="side_21p8deg_yaw45",
                    mount_edge="side",
                    side=side,
                    orientation=ori,
                    mon_pitch_deg=TOP_MON_PITCH_DEG,
                    target_pitch_deg=TOP_TARGET_PITCH_DEG,
                    yaw_deg=yaw_sign * SIDE_YAW_ZOOM_DEG,
                    offset_mm=off,
                    y_hub_mm=y_hub,
                    z_hub_mm=z_hub,
                    reach_mm=reach,
                    simp_key=skey,
                    label=f"Style 5 Side 21.8deg 45yaw {side.title()} {ori.title()}",
                )
            )

    return variants


# ---------------------------------------------------------------------------
# 3-Axis Zero-Roll Optical Compensation Math
# ---------------------------------------------------------------------------
def rot_x(deg: float) -> np.ndarray:
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return np.array([[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]], dtype=np.float64)


def rot_y(deg: float) -> np.ndarray:
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]], dtype=np.float64)


def rot_z(deg: float) -> np.ndarray:
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]], dtype=np.float64)


def compute_mount_rotation(mon_pitch_deg: float, target_pitch_deg: float, yaw_deg: float) -> np.ndarray:
    """
    Compute R_mount (Monitor frame <- Cradle frame) such that:
        R_world = R_x(mon_pitch) @ R_mount = R_y(yaw) @ R_x(target_pitch)
    Guarantees exact zero horizon roll in world space.
    """
    r_mount = rot_x(-mon_pitch_deg) @ rot_y(yaw_deg) @ rot_x(target_pitch_deg)
    r_world = rot_x(mon_pitch_deg) @ r_mount

    # World-space verification assertions
    horizon_roll_y = abs(float(r_world[1, 0]))
    world_elev_deg = math.degrees(math.asin(max(-1.0, min(1.0, float(-r_world[1, 2])))))
    world_az_deg = math.degrees(math.atan2(float(r_world[0, 2]), float(r_world[2, 2])))

    if horizon_roll_y >= 1e-5:
        raise AssertionError(f"Zero-roll check failed: |Y_world(e_x)| = {horizon_roll_y}")
    if abs(world_elev_deg - target_pitch_deg) > 0.05:
        raise AssertionError(f"Target pitch mismatch: got {world_elev_deg:.3f}, expected {target_pitch_deg:.3f}")
    if abs(world_az_deg - yaw_deg) > 0.05:
        raise AssertionError(f"Yaw mismatch: got {world_az_deg:.3f}, expected {yaw_deg:.3f}")

    return r_mount


def mat4_from_rt(r: np.ndarray, t: np.ndarray) -> np.ndarray:
    m = np.eye(4, dtype=np.float64)
    m[:3, :3] = r
    m[:3, 3] = t
    return m


# ---------------------------------------------------------------------------
# Real 2D Multi-Load Q4 SIMP FEA Topology Optimization Solver
# ---------------------------------------------------------------------------
@dataclass
class SimpResult:
    mode: str                     # "side_portrait", "side_landscape", "top_landscape", "top_portrait"
    x0: float
    x1: float
    y0: float
    y1: float
    nx: int
    ny: int
    rho: np.ndarray               # (ny, nx) physical element density [0, 1]
    stress_vm: np.ndarray         # (ny, nx) normalized Von Mises stress field
    compliance_hist: List[float]
    neck_pts: List[Tuple[float, float]]
    cord_pts: List[Tuple[float, float]]
    boot_deg: float
    x_root: float
    y_root: float


def _q4_element_stiffness(nu: float = 0.30) -> np.ndarray:
    """Exact 8x8 plane-stress Q4 bilinear stiffness matrix (E = 1.0)."""
    e_mat = (1.0 / (1.0 - nu * nu)) * np.array(
        [[1.0, nu, 0.0], [nu, 1.0, 0.0], [0.0, 0.0, (1.0 - nu) / 2.0]],
        dtype=np.float64,
    )
    gp = [-1.0 / math.sqrt(3.0), 1.0 / math.sqrt(3.0)]
    ke = np.zeros((8, 8), dtype=np.float64)
    for xi in gp:
        for eta in gp:
            dndxi = 0.25 * np.array([-(1.0 - eta), (1.0 - eta), (1.0 + eta), -(1.0 + eta)])
            dndeta = 0.25 * np.array([-(1.0 - xi), -(1.0 + xi), (1.0 + xi), (1.0 - xi)])
            # Unit square element [-1, 1]^2 -> J = 0.5*I -> inv(J)*dN = 2*dN?
            # Wait: for unit element size 1x1 ([0,1]^2), dx/dxi = 0.5, dy/deta = 0.5, detJ = 0.25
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


def _build_sensitivity_filter(ny: int, nx: int, r_min: float):
    """Build sparse normalized cone filter matrix H (N x N) over (ny, nx) grid."""
    n_el = ny * nx
    r_ceil = int(math.ceil(r_min))
    rows, cols, vals = [], [], []
    # Vectorized offset accumulation
    el_idx = np.arange(n_el, dtype=np.int32).reshape(ny, nx)
    for dy in range(-r_ceil, r_ceil + 1):
        for dx in range(-r_ceil, r_ceil + 1):
            dist = math.hypot(dx, dy)
            if dist >= r_min:
                continue
            w = r_min - dist
            y_src_0 = max(0, -dy)
            y_src_1 = min(ny, ny - dy)
            x_src_0 = max(0, -dx)
            x_src_1 = min(nx, nx - dx)
            src = el_idx[y_src_0:y_src_1, x_src_0:x_src_1].ravel()
            dst = el_idx[y_src_0 + dy : y_src_1 + dy, x_src_0 + dx : x_src_1 + dx].ravel()
            rows.append(dst)
            cols.append(src)
            vals.append(np.full(src.size, w, dtype=np.float64))
    h_mat = coo_matrix(
        (np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
        shape=(n_el, n_el),
    ).tocsc()
    row_sums = np.asarray(h_mat.sum(axis=1)).ravel()
    row_sums = np.maximum(row_sums, 1e-12)
    return h_mat, row_sums


def _sample_bezier_cable_spine(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    p3: Tuple[float, float],
    n_pts: int = 48,
) -> List[Tuple[float, float]]:
    ts = np.linspace(0.0, 1.0, n_pts)
    pts = []
    for t in ts:
        u = 1.0 - t
        x = (u**3) * p0[0] + 3 * (u**2) * t * p1[0] + 3 * u * (t**2) * p2[0] + (t**3) * p3[0]
        y = (u**3) * p0[1] + 3 * (u**2) * t * p1[1] + 3 * u * (t**2) * p2[1] + (t**3) * p3[1]
        pts.append((float(x), float(y)))
    return pts


def _dist_to_polyline(gx: np.ndarray, gy: np.ndarray, pts: List[Tuple[float, float]]) -> np.ndarray:
    min_d2 = np.full_like(gx, 1e12, dtype=np.float64)
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        vx, vy = bx - ax, by - ay
        l2 = vx * vx + vy * vy + 1e-12
        t = np.clip(((gx - ax) * vx + (gy - ay) * vy) / l2, 0.0, 1.0)
        px = ax + t * vx
        py = ay + t * vy
        d2 = (gx - px) ** 2 + (gy - py) ** 2
        min_d2 = np.minimum(min_d2, d2)
    return np.sqrt(min_d2)


def solve_simp_domain(mode: str, mount_edge: str, orientation: str, reach_mm: float) -> SimpResult:
    """
    Solve real 2D multi-load Q4 SIMP Topology Optimization in Cradle X-Y plane.
    Builds Right-side domain for 'side' (mirrored cleanly for Left) or symmetric
    center domain for 'top'.
    """
    if mount_edge == "side":
        reach = reach_mm
        x_root = -reach
        y_root = 0.0
        x0 = x_root - 5.0
        x1 = CRADLE_OUTER_R_MM + 1.2
        y0 = -44.0
        y1 = 42.0
        nx = max(96, int(round((x1 - x0) / 0.985)))
        ny = 76
        boot_deg = SIDE_BOOT_DEG
        ux = math.cos(math.radians(boot_deg))
        uy = math.sin(math.radians(boot_deg))
        p_rim = (BORE_R_MM * ux, BORE_R_MM * uy)
        p_neck_end = ((BORE_R_MM + NECK_LEN_MM) * ux, (BORE_R_MM + NECK_LEN_MM) * uy)
        neck_pts = [p_rim, p_neck_end]
        if x_root > p_neck_end[0] - 4.0:
            cord_pts = [(p_neck_end[0] + 2.0, p_neck_end[1]), (x_root - 1.5, p_neck_end[1])]
        else:
            cord_pts = [p_neck_end, (x_root - 1.5, p_neck_end[1])]
    else:
        reach = reach_mm
        x_root = 0.0
        y_root = -reach
        x0 = -42.0
        x1 = 42.0
        y0 = y_root - 5.0
        y1 = 14.0
        nx = 76
        ny = 76 if orientation == "landscape" else 104
        boot_deg = TOP_BOOT_DEG
        p_rim = (0.0, -BORE_R_MM)
        p_neck_end = (0.0, -(BORE_R_MM + NECK_LEN_MM))
        neck_pts = [p_rim, p_neck_end]
        if orientation == "landscape":
            cord_pts = [(0.0, p_neck_end[1] + 2.0), (0.0, y_root - 4.0)]
        else:
            cord_pts = [p_neck_end, (0.0, y_root - 4.0)]

    dx = (x1 - x0) / nx
    dy = (y1 - y0) / ny
    xc = x0 + (np.arange(nx) + 0.5) * dx
    yc = y0 + (np.arange(ny) + 0.5) * dy
    gx, gy = np.meshgrid(xc, yc)

    r = np.hypot(gx, gy)
    ang = np.degrees(np.arctan2(gy, gx))  # [-180, 180]

    # Void mask: puck bore + top 165-deg insertion chute + corner trim
    in_open_wedge = (ang > 7.5) & (ang < 172.5)
    void_mask = (r < BORE_R_MM - 0.3) | (in_open_wedge & (gy > -2.0))
    if mount_edge == "side":
        void_mask |= (gx > -27.5) & (gx < 27.5) & (gy > 3.5)
        void_mask |= (gx > 12.0) & (r > CRADLE_OUTER_R_MM + 0.6)
        t_x = np.clip((gx - x_root) / (34.0 - x_root), 0.0, 1.0)
        upper_env = 32.5 - 24.0 * (t_x ** 1.45)
        void_mask |= (gx > x_root + 5.0) & (gy > upper_env) & (r > CRADLE_OUTER_R_MM + 0.5)
    else:
        void_mask |= (gx > -27.5) & (gx < 27.5) & (gy > 3.5)
        t_y = np.clip((gy - y_root) / (0.0 - y_root), 0.0, 1.0)
        half_w_env = 34.0 + 3.5 * np.sin(math.pi * t_y)
        void_mask |= (gy > y_root + 5.0) & (np.abs(gx) > half_w_env) & (r > CRADLE_OUTER_R_MM + 0.5)

    # Non-design solid mask: root anchor, 195-deg cradle collar, stepped neck spine & sleek cord spine
    in_cradle_arc = ~((ang > 7.5) & (ang < 172.5))
    collar_mask = in_cradle_arc & (r >= BORE_R_MM - 0.2) & (r <= CRADLE_OUTER_R_MM + 0.6)
    ux_b = math.cos(math.radians(boot_deg))
    uy_b = math.sin(math.radians(boot_deg))
    p_feed_end = (NECK_FEED_END_R_MM * ux_b, NECK_FEED_END_R_MM * uy_b)
    d_neck_feed = _dist_to_polyline(gx, gy, [p_rim, p_feed_end])
    d_neck_tail = _dist_to_polyline(gx, gy, [p_feed_end, p_neck_end])
    d_cord = _dist_to_polyline(gx, gy, cord_pts)
    neck_spine_mask = ((d_neck_feed <= NECK_FEED_SPINE_HALF_W) | (d_neck_tail <= NECK_TAIL_SPINE_HALF_W)) & (~void_mask)
    cord_spine_mask = (d_cord <= CORD_SPINE_HALF_W) & (~void_mask)

    if mount_edge == "side":
        root_mask = (gx <= x_root + 5.2) & (gy >= -40.5) & (gy <= 40.5) & (~void_mask)
        top_bridge = (
            (gx <= -33.8) & (gx >= x_root)
            & (np.abs(gy - (27.0 - 21.0 * np.clip((gx - x_root) / (-33.8 - x_root), 0.0, 1.0))) <= 3.0)
            & (~void_mask)
        )
        solid_mask = collar_mask | neck_spine_mask | cord_spine_mask | root_mask | top_bridge
    else:
        root_mask = (gy <= y_root + 5.2) & (np.abs(gx) <= 36.0) & (~void_mask)
        solid_mask = collar_mask | neck_spine_mask | cord_spine_mask | root_mask

    solid_mask &= ~void_mask

    # Node indexing: node(iy, ix) = iy * (nx + 1) + ix; DOF 2*node, 2*node+1
    n_el = ny * nx
    n_nodes = (ny + 1) * (nx + 1)
    n_dof = 2 * n_nodes

    iy_grid, ix_grid = np.mgrid[0:ny, 0:nx]
    n0 = iy_grid * (nx + 1) + ix_grid
    n1 = n0 + 1
    n2 = n1 + (nx + 1)
    n3 = n0 + (nx + 1)
    edof = np.stack(
        [2 * n0, 2 * n0 + 1, 2 * n1, 2 * n1 + 1, 2 * n2, 2 * n2 + 1, 2 * n3, 2 * n3 + 1],
        axis=-1,
    ).reshape(n_el, 8)

    i_k = np.repeat(edof, 8, axis=1).ravel()
    j_k = np.tile(edof, (1, 8)).ravel()
    ke = _q4_element_stiffness(nu=0.30)
    ke_flat = ke.ravel()

    # Boundary conditions (fixed DOFs at monitor root edge)
    node_y = y0 + np.arange(ny + 1) * dy
    node_x = x0 + np.arange(nx + 1) * dx
    if mount_edge == "side":
        fix_ix = np.where(node_x <= x_root + 1.5)[0]
        fix_iy = np.where((node_y >= -39.0) & (node_y <= 39.0))[0]
        fix_nodes = np.add.outer(fix_iy * (nx + 1), fix_ix).ravel()
    else:
        fix_iy = np.where(node_y <= y_root + 1.5)[0]
        fix_ix = np.where(np.abs(node_x) <= 35.0)[0]
        fix_nodes = np.add.outer(fix_iy * (nx + 1), fix_ix).ravel()

    fixed_dofs = np.concatenate([2 * fix_nodes, 2 * fix_nodes + 1])
    all_dofs = np.arange(n_dof)
    free_dofs = np.setdiff1d(all_dofs, fixed_dofs)

    # Multi-load case F (n_dof x 3)
    f_mat = np.zeros((n_dof, 3), dtype=np.float64)

    def nearest_node(px: float, py: float) -> int:
        ix = int(np.clip(round((px - x0) / dx), 0, nx))
        iy = int(np.clip(round((py - y0) / dy), 0, ny))
        return iy * (nx + 1) + ix

    # Load 1: Vertical downward gravity + phone tap on cradle hub
    for deg in (-150.0, -90.0, -30.0):
        nd = nearest_node(31.5 * math.cos(math.radians(deg)), 31.5 * math.sin(math.radians(deg)))
        f_mat[2 * nd + 1, 0] -= 6.0

    # Load 2: MagSafe peel/torque couple across upper tips & bottom hub
    nd_tip_r = nearest_node(31.5 * math.cos(math.radians(4.0)), 31.5 * math.sin(math.radians(4.0)))
    nd_tip_l = nearest_node(31.5 * math.cos(math.radians(-184.0)), 31.5 * math.sin(math.radians(-184.0)))
    nd_bot = nearest_node(0.0, -31.5)
    f_mat[2 * nd_tip_r + 1, 1] += 6.0
    f_mat[2 * nd_tip_l + 1, 1] -= 6.0
    f_mat[2 * nd_bot, 1] += 4.0

    # Load 3: Oblique pull / cord tug
    f_mat[2 * nd_tip_r, 2] += 4.5
    f_mat[2 * nd_tip_r + 1, 2] -= 4.5
    f_mat[2 * nd_tip_l, 2] -= 4.5
    f_mat[2 * nd_tip_l + 1, 2] -= 4.5

    h_mat, h_sum = _build_sensitivity_filter(ny, nx, SIMP_R_MIN_ELEM)

    # Initialize density respecting void and solid non-design domains
    rho = np.full(n_el, SIMP_VOL_FRAC, dtype=np.float64)
    v_flat = void_mask.ravel()
    s_flat = solid_mask.ravel()
    rho[v_flat] = 1e-4
    rho[s_flat] = 1.0

    e_min = 1e-5
    e0 = 1.0
    compliance_hist: List[float] = []
    weights = (1.0, 0.7, 0.5)

    u_free_all = np.zeros((free_dofs.size, 3), dtype=np.float64)
    u_full = np.zeros((n_dof, 3), dtype=np.float64)

    for _it in range(SIMP_ITERS):
        stiff = e_min + (rho ** SIMP_PENAL) * (e0 - e_min)
        s_vals = np.outer(stiff, ke_flat).ravel()
        k_glob = coo_matrix((s_vals, (i_k, j_k)), shape=(n_dof, n_dof)).tocsc()
        k_ff = k_glob[free_dofs, :][:, free_dofs]
        lu = splu(k_ff)
        u_free_all = lu.solve(f_mat[free_dofs, :])
        u_full.fill(0.0)
        u_full[free_dofs, :] = u_free_all

        ce_total = np.zeros(n_el, dtype=np.float64)
        c_iter = 0.0
        for lc in range(3):
            ue = u_full[edof, lc]
            ce = np.einsum("ei,ij,ej->e", ue, ke, ue)
            c_iter += weights[lc] * float(np.sum(stiff * ce))
            ce_total += weights[lc] * ce
        compliance_hist.append(c_iter)

        dc = -SIMP_PENAL * (rho ** (SIMP_PENAL - 1.0)) * (e0 - e_min) * ce_total
        # Sensitivity filter
        dc_filt = (h_mat @ (rho * dc)) / (np.maximum(rho, 1e-3) * h_sum)
        dc_filt = np.minimum(dc_filt, -1e-9)

        # Optimality Criteria (OC) update over active design elements
        l1, l2, move = 0.0, 1e9, 0.18
        rho_new = rho.copy()
        active = ~(v_flat | s_flat)
        target_sum = float(np.sum(s_flat)) + SIMP_VOL_FRAC * float(np.sum(active))
        for _bis in range(32):
            lmid = 0.5 * (l1 + l2)
            cand = np.clip(
                np.minimum(rho + move, np.minimum(1.0, rho * np.sqrt(-dc_filt / max(lmid, 1e-18)))),
                np.maximum(1e-4, rho - move),
                1.0,
            )
            rho_new[active] = cand[active]
            rho_new[v_flat] = 1e-4
            rho_new[s_flat] = 1.0
            if float(np.sum(rho_new)) > target_sum:
                l1 = lmid
            else:
                l2 = lmid
            if (l2 - l1) / max(l1 + l2, 1e-12) < 1e-4:
                break
        rho = rho_new
        if mount_edge == "top":
            rho_2d = rho.reshape(ny, nx)
            rho_2d = 0.5 * (rho_2d + rho_2d[:, ::-1])
            rho = rho_2d.ravel()

    # Compute Von Mises stress field from final displacements (load case 0 + 1 combined)
    nu = 0.30
    d_mat = (1.0 / (1.0 - nu * nu)) * np.array(
        [[1.0, nu, 0.0], [nu, 1.0, 0.0], [0.0, 0.0, (1.0 - nu) / 2.0]]
    )
    b_center = 0.5 * np.array(
        [[-1, 0, 1, 0, 1, 0, -1, 0], [0, -1, 0, -1, 0, 1, 0, 1], [-1, -1, -1, 1, 1, 1, 1, -1]],
        dtype=np.float64,
    )
    ue0 = u_full[edof, 0] + 0.6 * u_full[edof, 1]
    sig = (d_mat @ (b_center @ ue0.T)).T * rho[:, None]
    svm = np.sqrt(np.maximum(0.0, sig[:, 0] ** 2 - sig[:, 0] * sig[:, 1] + sig[:, 1] ** 2 + 3.0 * sig[:, 2] ** 2))
    svm_max = float(np.percentile(svm[~v_flat], 99.0)) + 1e-12
    stress_vm = np.clip((svm / svm_max).reshape(ny, nx), 0.0, 1.0)
    stress_vm[void_mask] = 0.0

    return SimpResult(
        mode=mode,
        x0=x0,
        x1=x1,
        y0=y0,
        y1=y1,
        nx=nx,
        ny=ny,
        rho=rho.reshape(ny, nx),
        stress_vm=stress_vm,
        compliance_hist=compliance_hist,
        neck_pts=neck_pts,
        cord_pts=cord_pts,
        boot_deg=boot_deg,
        x_root=x_root,
        y_root=y_root,
    )


# ---------------------------------------------------------------------------
# Pure-NumPy Marching Squares + Chaikin Smoothing -> manifold3d.CrossSection
# ---------------------------------------------------------------------------
def _marching_squares_loops(field: np.ndarray, x0: float, x1: float, y0: float, y1: float, level: float = 0.5) -> List[List[Tuple[float, float]]]:
    """Extract closed contour loops from 2D field[ny, nx] at `level`."""
    ny, nx = field.shape
    padded = np.zeros((ny + 2, nx + 2), dtype=np.float64)
    padded[1:-1, 1:-1] = field

    dx = (x1 - x0) / (nx - 1)
    dy = (y1 - y0) / (ny - 1)

    def pos(edge_key: Tuple[str, int, int]) -> Tuple[float, float]:
        kind, r, c = edge_key
        if kind == "h":
            v0, v1 = padded[r, c], padded[r, c + 1]
            t = (level - v0) / (v1 - v0) if abs(v1 - v0) > 1e-12 else 0.5
            t = max(0.02, min(0.98, t))
            px = x0 + (c - 1 + t) * dx
            py = y0 + (r - 1) * dy
        else:
            v0, v1 = padded[r, c], padded[r + 1, c]
            t = (level - v0) / (v1 - v0) if abs(v1 - v0) > 1e-12 else 0.5
            t = max(0.02, min(0.98, t))
            px = x0 + (c - 1) * dx
            py = y0 + (r - 1 + t) * dy
        return (px, py)

    # Cell edges: 0=bottom('h', r, c), 1=right('v', r, c+1), 2=top('h', r+1, c), 3=left('v', r, c)
    # Segments directed so interior (field >= level) is on the LEFT.
    table = {
        0: [],
        1: [(3, 0)],
        2: [(0, 1)],
        3: [(3, 1)],
        4: [(1, 2)],
        6: [(0, 2)],
        7: [(3, 2)],
        8: [(2, 3)],
        9: [(2, 0)],
        11: [(2, 1)],
        12: [(1, 3)],
        13: [(1, 0)],
        14: [(0, 3)],
        15: [],
    }

    adj: Dict[Tuple[str, int, int], List[Tuple[str, int, int]]] = {}
    ny_p, nx_p = padded.shape
    for r in range(ny_p - 1):
        for c in range(nx_p - 1):
            f00 = padded[r, c]
            f10 = padded[r, c + 1]
            f11 = padded[r + 1, c + 1]
            f01 = padded[r + 1, c]
            case = (
                (1 if f00 >= level else 0)
                | (2 if f10 >= level else 0)
                | (4 if f11 >= level else 0)
                | (8 if f01 >= level else 0)
            )
            if case == 0 or case == 15:
                continue
            if case == 5:
                avg = 0.25 * (f00 + f10 + f11 + f01)
                segs = [(3, 2), (1, 0)] if avg >= level else [(3, 0), (1, 2)]
            elif case == 10:
                avg = 0.25 * (f00 + f10 + f11 + f01)
                segs = [(0, 1), (2, 3)] if avg >= level else [(0, 3), (2, 1)]
            else:
                segs = table[case]

            ek = (
                ("h", r, c),
                ("v", r, c + 1),
                ("h", r + 1, c),
                ("v", r, c),
            )
            for a, b in segs:
                adj.setdefault(ek[a], []).append(ek[b])

    loops: List[List[Tuple[float, float]]] = []
    while adj:
        start = next(iter(adj))
        chain = [start]
        curr = start
        while True:
            nxt_list = adj.get(curr)
            if not nxt_list:
                adj.pop(curr, None)
                break
            nxt = nxt_list.pop(0)
            if not nxt_list:
                adj.pop(curr, None)
            if nxt == start:
                break
            chain.append(nxt)
            curr = nxt
            if len(chain) > 20000:
                break
        if len(chain) >= 4:
            pts = [pos(k) for k in chain]
            loops.append(pts)
    return loops


def _chaikin_closed(pts: List[Tuple[float, float]], passes: int = 2) -> List[Tuple[float, float]]:
    cur = pts
    for _ in range(passes):
        n = len(cur)
        if n < 3:
            break
        nxt: List[Tuple[float, float]] = []
        for i in range(n):
            ax, ay = cur[i]
            bx, by = cur[(i + 1) % n]
            nxt.append((0.75 * ax + 0.25 * bx, 0.75 * ay + 0.25 * by))
            nxt.append((0.25 * ax + 0.75 * bx, 0.25 * ay + 0.75 * by))
        cur = nxt
    return cur


def _poly_area(pts: List[Tuple[float, float]]) -> float:
    x = np.array([p[0] for p in pts])
    y = np.array([p[1] for p in pts])
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def simp_to_cross_section(simp: SimpResult) -> Tuple[manifold3d.CrossSection, manifold3d.CrossSection]:
    """
    Convert SIMP density array into two clean smoothed 2D CrossSections:
      - cs_web: full organic SIMP truss silhouette
      - cs_chord: full-depth primary load chords (collar + cable spine + root)
    """
    up = 4
    rho_hi = zoom(simp.rho, up, order=3)
    ny_h, nx_h = rho_hi.shape
    xc = np.linspace(simp.x0, simp.x1, nx_h)
    yc = np.linspace(simp.y0, simp.y1, ny_h)
    gx, gy = np.meshgrid(xc, yc)
    r = np.hypot(gx, gy)
    ang = np.degrees(np.arctan2(gy, gx))

    # Reinforce collar + neck spine + rear cord spine + root BEFORE smoothing
    in_open = (ang > 7.5) & (ang < 172.5)
    in_arc = ~in_open
    rho_hi[in_arc & (r >= BORE_R_MM - 0.1) & (r <= CRADLE_OUTER_R_MM + 0.1)] = 1.0
    ux_b = math.cos(math.radians(simp.boot_deg))
    uy_b = math.sin(math.radians(simp.boot_deg))
    p_feed_end = (NECK_FEED_END_R_MM * ux_b, NECK_FEED_END_R_MM * uy_b)
    neck_feed_pts = [simp.neck_pts[0], p_feed_end]
    neck_tail_pts = [p_feed_end, simp.neck_pts[-1]]
    d_nk_feed = _dist_to_polyline(gx, gy, neck_feed_pts)
    d_nk_tail = _dist_to_polyline(gx, gy, neck_tail_pts)
    d_cd = _dist_to_polyline(gx, gy, simp.cord_pts)
    rho_hi[(d_nk_feed <= NECK_FEED_SPINE_HALF_W) & (r >= BORE_R_MM - 0.1) & ~(in_open & (gy > -1.0))] = 1.0
    rho_hi[(d_nk_tail <= NECK_TAIL_SPINE_HALF_W) & (r >= BORE_R_MM - 0.1) & ~(in_open & (gy > -1.0))] = 1.0
    rho_hi[(d_cd <= CORD_SPINE_HALF_W) & (r >= BORE_R_MM - 0.1) & ~(in_open & (gy > -1.0))] = 1.0
    if simp.mode.startswith("side"):
        rho_hi[(gx <= simp.x_root + 5.0) & (gx >= simp.x_root - 4.0) & (gy >= -40.5) & (gy <= 40.5)] = 1.0
    else:
        rho_hi[(gy <= simp.y_root + 5.0) & (gy >= simp.y_root - 4.0) & (np.abs(gx) <= 36.0)] = 1.0

    # Smooth organic boundary transitions, then enforce exact void cutouts
    rho_hi = gaussian_filter(rho_hi, sigma=2.1)
    rho_hi[r < BORE_R_MM - 0.1] = 0.0
    rho_hi[in_open & (gy > -1.0)] = 0.0
    rho_hi[(gx > -27.2) & (gx < 27.2) & (gy > 3.5)] = 0.0

    raw_loops = _marching_squares_loops(rho_hi, simp.x0, simp.x1, simp.y0, simp.y1, level=0.50)
    clean_loops: List[List[Tuple[float, float]]] = []
    for lp in raw_loops:
        if abs(_poly_area(lp)) < 8.0:
            continue
        sm = _chaikin_closed(lp, passes=3)
        clean_loops.append(sm)

    cs_web = manifold3d.CrossSection(clean_loops, manifold3d.FillRule.EvenOdd).simplify(0.14)

    # Build primary structural chord CrossSection (11.55 mm uniform front plane)
    c_arc = _make_arc_annulus_cs(
        r_in=BORE_R_MM,
        r_out=CRADLE_OUTER_R_MM,
        deg_start=-187.5,
        deg_end=7.5,
        n_seg=96,
    )
    neck_feed_poly = _polyline_capsule_cs(neck_feed_pts, half_w=NECK_FEED_SPINE_HALF_W)
    neck_tail_poly = _polyline_capsule_cs(neck_tail_pts, half_w=NECK_TAIL_SPINE_HALF_W)
    cord_poly = _polyline_capsule_cs(simp.cord_pts, half_w=CORD_SPINE_HALF_W)
    if simp.mode.startswith("side"):
        root_box = manifold3d.CrossSection.square([9.0, 80.0], center=True).translate(
            [simp.x_root + 0.5, 0.0]
        )
    else:
        root_box = manifold3d.CrossSection.square([72.0, 9.0], center=True).translate(
            [0.0, simp.y_root + 0.5]
        )
    cs_rim = cs_web - cs_web.offset(-3.0)
    cs_chord = (c_arc + neck_feed_poly + neck_tail_poly + cord_poly + root_box + cs_rim).simplify(0.08)
    cs_chord = (cs_chord ^ cs_web).simplify(0.08)

    return cs_web, cs_chord


# ---------------------------------------------------------------------------
# 2D & 3D Geometry Builders (manifold3d)
# ---------------------------------------------------------------------------
def _make_arc_annulus_cs(
    r_in: float, r_out: float, deg_start: float, deg_end: float, n_seg: int = 96
) -> manifold3d.CrossSection:
    angs = np.linspace(math.radians(deg_start), math.radians(deg_end), n_seg + 1)
    outer = [(r_out * math.cos(a), r_out * math.sin(a)) for a in angs]
    inner = [(r_in * math.cos(a), r_in * math.sin(a)) for a in reversed(angs)]
    return manifold3d.CrossSection([outer + inner])


def _polyline_capsule_cs(pts: List[Tuple[float, float]], half_w: float) -> manifold3d.CrossSection:
    segs = []
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        if L < 1e-6:
            continue
        ang = math.degrees(math.atan2(dy, dx))
        rect = manifold3d.CrossSection.square([L, 2.0 * half_w], center=True).translate([L * 0.5, 0.0]).rotate(ang).translate([ax, ay])
        c0 = manifold3d.CrossSection.circle(half_w, 24).translate([ax, ay])
        c1 = manifold3d.CrossSection.circle(half_w, 24).translate([bx, by])
        segs.append(rect + c0 + c1)
    return manifold3d.CrossSection.batch_boolean(segs, manifold3d.OpType.Add)


def _extrude_chamfered_top(
    cs: manifold3d.CrossSection, z0: float, z1: float, chamfer: float = RIB_CHAMFER_MM
) -> manifold3d.Manifold:
    """Extrude 2D cross-section with a 45-deg top chamfer (flat bottom at z0 for bed adhesion)."""
    h_total = z1 - z0
    if chamfer <= 0.05 or h_total <= chamfer + 0.5:
        return cs.extrude(h_total).translate([0.0, 0.0, z0])
    base_h = h_total - chamfer
    parts = [cs.extrude(base_h + 0.05)]
    n_steps = 3
    dz = chamfer / n_steps
    for k in range(1, n_steps + 1):
        inset = -chamfer * (k / n_steps)
        cs_k = cs.offset(inset)
        if cs_k.is_empty():
            break
        parts.append(cs_k.extrude(dz + 0.04).translate([0.0, 0.0, base_h + (k - 1) * dz]))
    return manifold3d.Manifold.batch_boolean(parts, manifold3d.OpType.Add).translate([0.0, 0.0, z0])


def build_cradle_and_arm(simp: SimpResult) -> manifold3d.Manifold:
    """
    Build the complete Charger C-Cradle + SIMP Arm + Drop-In Cable Channel
    in local Cradle coordinates (puck center at 0,0, Z_c=0 flat back).
    """
    cs_web, cs_chord = simp_to_cross_section(simp)

    # 1. Dual-depth SIMP Truss Arm
    # Side mounts print Cradle-Back-Down (Z_c = 0 flat on bed, chamfered front at 7.20 / 11.55 mm).
    # Top mounts print Face-Down (Z_c = 11.55 mm front face dead-flat on bed -> >2,000 mm2 bed contact).
    if simp.mode.startswith("top"):
        web_solid = cs_web.extrude(WEB_THICK_MM).translate([0.0, 0.0, CRADLE_HEIGHT_MM - WEB_THICK_MM])
        chord_solid = cs_chord.extrude(CHORD_THICK_MM)
    else:
        web_solid = _extrude_chamfered_top(cs_web, 0.0, WEB_THICK_MM, RIB_CHAMFER_MM)
        chord_solid = _extrude_chamfered_top(cs_chord, 0.0, CHORD_THICK_MM, RIB_CHAMFER_MM)
    arm_solid = web_solid + chord_solid

    # 2. Full 195-deg C-Cradle Backplate & Wall with Zero-Gap Front Bevel
    # Backplate disk covering the 195-deg sector + slight flare to match collar
    back_disk = _make_arc_annulus_cs(0.001, CRADLE_OUTER_R_MM, -187.5, 7.5, 96)
    # Fill inner pie cleanly with a small center circle so there is no pinhole
    back_full = (back_disk + manifold3d.CrossSection.circle(6.0, 32)).simplify(0.05)
    backplate = back_full.extrude(BACKPLATE_T_MM)

    # Cradle ring up to start of outer chamfer (Z = 0 .. 10.45 mm)
    r_tip_outer = BORE_R_MM + FLEX_ARM_THICK_MM + FLEX_SLOT_W_MM + FLEX_GUARD_THICK_MM  # 34.275 mm
    collar_main = _make_arc_annulus_cs(BORE_R_MM, CRADLE_OUTER_R_MM, -187.5, 7.5, 96)
    ear_r = _make_arc_annulus_cs(BORE_R_MM, r_tip_outer, 7.5 - FLEX_SLOT_SPAN_DEG, 7.5, 24)
    ear_l = _make_arc_annulus_cs(BORE_R_MM, r_tip_outer, -187.5, -187.5 + FLEX_SLOT_SPAN_DEG, 24)
    collar_all = (collar_main + ear_r + ear_l).simplify(0.05)

    z_outer_chamfer_start = CRADLE_HEIGHT_MM - OUTER_RIM_CHAMFER_MM  # 10.45 mm
    z_lip_start = CRADLE_HEIGHT_MM - RET_LIP_RADIAL_MM              # 11.30 mm

    wall_lower = collar_all.extrude(z_outer_chamfer_start + 0.02)

    # Upper retention ring (Z = 10.45 .. 11.85 mm): stepped 45-deg outer chamfer + 45-deg inward lip
    # Build via clean axisymmetric frustum-annulus difference / boolean stack
    ring_steps: List[manifold3d.Manifold] = []
    n_z = 5
    dz_top = (CRADLE_HEIGHT_MM - z_outer_chamfer_start) / n_z
    wedge_cut = _make_arc_annulus_cs(10.0, 50.0, 7.5, 172.5, 48).extrude(CRADLE_HEIGHT_MM + 4.0).translate([0, 0, -1.0])

    for i in range(n_z):
        za = z_outer_chamfer_start + i * dz_top
        zb = za + dz_top + 0.03
        zm = 0.5 * (za + zb)
        t_out = (zm - z_outer_chamfer_start) / OUTER_RIM_CHAMFER_MM
        r_out_z = CRADLE_OUTER_R_MM - OUTER_RIM_CHAMFER_MM * t_out
        if zm >= z_lip_start:
            t_in = (zm - z_lip_start) / RET_LIP_RADIAL_MM
            r_in_z = BORE_R_MM - RET_LIP_RADIAL_MM * t_in
        else:
            r_in_z = BORE_R_MM
        cs_ring = _make_arc_annulus_cs(r_in_z, max(r_in_z + 1.4, r_out_z), -187.5, 7.5, 96)
        ring_steps.append(cs_ring.extrude(zb - za).translate([0.0, 0.0, za]))

    cradle_rim = manifold3d.Manifold.batch_boolean(ring_steps, manifold3d.OpType.Add)
    cradle_solid = arm_solid + backplate + wall_lower + cradle_rim

    # 3. Compliant Spring-Flex Relief Slots behind both upper 195-deg tips
    r_slot_in = BORE_R_MM + FLEX_ARM_THICK_MM
    r_slot_out = r_slot_in + FLEX_SLOT_W_MM
    slot_r = _make_arc_annulus_cs(r_slot_in, r_slot_out, 7.5 - FLEX_SLOT_SPAN_DEG + 3.0, 8.5, 24)
    slot_l = _make_arc_annulus_cs(r_slot_in, r_slot_out, -188.5, -187.5 + FLEX_SLOT_SPAN_DEG - 3.0, 24)
    flex_cut = (slot_r + slot_l).extrude(CRADLE_HEIGHT_MM + 2.0).translate([0.0, 0.0, BACKPLATE_T_MM - 0.5])

    # 4. Open Entry Chute & Puck Bore Safety Clear Cut (guarantees zero protrusion into 59.25 mm bore)
    bore_clear = manifold3d.CrossSection.circle(BORE_R_MM, 96).extrude(z_lip_start - BACKPLATE_T_MM + 0.02).translate(
        [0.0, 0.0, BACKPLATE_T_MM]
    )
    entry_chute = (
        manifold3d.CrossSection.square([2.0 * BORE_R_MM - 2.0, 46.0], center=True)
        .translate([0.0, 24.0])
        .extrude(CRADLE_HEIGHT_MM + 4.0)
        .translate([0.0, 0.0, BACKPLATE_T_MM])
    )

    # 5. Rear VHB Pocket (32 x 32 x 0.5 mm) + Centered 18 mm Thermal / Push-Out Vent
    vhb_pocket = (
        manifold3d.CrossSection.square([PUCK_VHB_SIZE_MM, PUCK_VHB_SIZE_MM], center=True)
        .extrude(PUCK_VHB_DEPTH_MM + 1.0)
        .translate([0.0, 0.0, BACKPLATE_T_MM - PUCK_VHB_DEPTH_MM])
    )
    thermal_vent = (
        manifold3d.CrossSection.circle(THERMAL_VENT_DIA_MM / 2.0, 48)
        .extrude(BACKPLATE_T_MM + 3.0)
        .translate([0.0, 0.0, -1.0])
    )

    # 6. Front-Concealed, Rear Drop-In Rigid Neck (6x6x29 mm) + Braided Cord Channel
    ux = math.cos(math.radians(simp.boot_deg))
    uy = math.sin(math.radians(simp.boot_deg))

    # 6a. Contoured collar notch (clears entire curved retaining lip + bore wall across 14.40 mm feed-in width)
    outer_cyl_cs = manifold3d.CrossSection.circle(CRADLE_OUTER_R_MM + 0.05, 96)
    bore_cyl_cs = manifold3d.CrossSection.circle(BORE_R_MM - 0.05, 96)
    strip_start_r = 23.0
    strip_end_r = CRADLE_OUTER_R_MM + 1.0
    strip_len = strip_end_r - strip_start_r
    strip_mid_r = strip_start_r + strip_len / 2.0
    neck_strip_cs = (
        manifold3d.CrossSection.square([strip_len, NECK_FEED_W_MM], center=True)
        .translate([strip_mid_r, 0.0])
        .rotate(simp.boot_deg)
    )
    neck_lip_wall_cut = (
        (neck_strip_cs ^ outer_cyl_cs)
        .extrude(CRADLE_HEIGHT_MM - BACKPLATE_T_MM + 2.5)
        .translate([0.0, 0.0, BACKPLATE_T_MM - 0.05])
    )
    neck_floor_cut = (
        ((neck_strip_cs ^ outer_cyl_cs) - bore_cyl_cs)
        .extrude(CRADLE_HEIGHT_MM + 2.0)
        .translate([0.0, 0.0, -0.5])
    )

    # 6b. Stepped rear-open USB-C feed-in window (14.40 mm, r=30.5..50.0) + snug rigid neck tail pocket (7.40 mm, r=49..60.1)
    feed_start_r = 30.5
    feed_end_r = NECK_FEED_END_R_MM
    feed_len = feed_end_r - feed_start_r
    feed_mid_r = feed_start_r + feed_len / 2.0
    neck_feed_pocket = (
        manifold3d.CrossSection.square([feed_len + 0.4, NECK_FEED_W_MM], center=True)
        .extrude(NECK_FASCIA_Z_MM + 0.5)
        .rotate([0.0, 0.0, simp.boot_deg])
        .translate([feed_mid_r * ux, feed_mid_r * uy, -0.5])
    )

    tail_start_r = NECK_FEED_END_R_MM - 1.0
    tail_end_r = BORE_R_MM + NECK_LEN_MM
    tail_len = tail_end_r - tail_start_r
    tail_mid_r = tail_start_r + tail_len / 2.0
    neck_tail_pocket = (
        manifold3d.CrossSection.square([tail_len + 0.6, NECK_TAIL_W_MM], center=True)
        .extrude(NECK_FASCIA_Z_MM + 0.5)
        .rotate([0.0, 0.0, simp.boot_deg])
        .translate([tail_mid_r * ux, tail_mid_r * uy, -0.5])
    )

    # 6c. Sleek vaulted open-back braided cord channel (5.40 x 6.40 mm with 45-deg self-supporting roof)
    cord_cs_base = _polyline_capsule_cs(simp.cord_pts, half_w=CORD_CH_W_MM / 2.0)
    cord_lower = cord_cs_base.extrude(4.85 + 0.5).translate([0.0, 0.0, -0.5])
    vault_parts = [cord_lower]
    n_v = 3
    z_v0 = 4.80
    z_v1 = CORD_CH_DEPTH_MM
    dz_v = (z_v1 - z_v0) / n_v
    for k in range(n_v):
        zk = z_v0 + k * dz_v
        hw_k = (CORD_CH_W_MM / 2.0) - (dz_v * (k + 0.5))
        cs_vk = _polyline_capsule_cs(simp.cord_pts, half_w=max(1.1, hw_k))
        vault_parts.append(cs_vk.extrude(dz_v + 0.05).translate([0.0, 0.0, zk]))
    cord_trench = manifold3d.Manifold.batch_boolean(vault_parts, manifold3d.OpType.Add)

    cradle_solid = (
        cradle_solid
        - flex_cut
        - bore_clear
        - entry_chute
        - wedge_cut
        - vhb_pocket
        - thermal_vent
        - neck_lip_wall_cut
        - neck_floor_cut
        - neck_feed_pocket
        - neck_tail_pocket
        - cord_trench
    )

    # 7. Staggered snap-in retention detents (Z_c = 0.0..1.50 mm) along neck tail & braided cord channel
    nibs: List[manifold3d.Manifold] = []
    nx_v, ny_v = -uy, ux
    # Neck tail pocket rear retention detents (0.45 mm overhang at r=53.5 and r=58.0, clear of r<=50 feed window)
    for r_nib, side_sign in ((53.5, +1.0), (58.0, -1.0)):
        off_lat = side_sign * (NECK_TAIL_W_MM / 2.0 - 0.45 * 0.40)
        cx_n = r_nib * ux + off_lat * nx_v
        cy_n = r_nib * uy + off_lat * ny_v
        nibs.append(
            manifold3d.CrossSection.square([4.0, 1.4], center=True)
            .extrude(1.30)
            .rotate([0.0, 0.0, simp.boot_deg])
            .translate([cx_n, cy_n, 0.0])
        )

    # Cord trench staggered snap-in detents (0.75 mm overhang -> 3.90 mm click-in throat)
    ca, cb = simp.cord_pts[0], simp.cord_pts[1]
    cdx, cdy = cb[0] - ca[0], cb[1] - ca[1]
    clen = math.hypot(cdx, cdy)
    if clen > 10.0:
        cang = math.degrees(math.atan2(cdy, cdx))
        cnx, cny = -cdy / clen, cdx / clen
        detent_fracs = ((0.22, +1.0), (0.52, -1.0), (0.82, +1.0)) if clen > 45.0 else ((0.30, +1.0), (0.65, -1.0))
        for frac, side_sign in detent_fracs:
            px = ca[0] + frac * cdx
            py = ca[1] + frac * cdy
            off_lat = side_sign * (CORD_CH_W_MM / 2.0 - CORD_NIB_OVERHANG_MM * 0.42)
            nibs.append(
                manifold3d.CrossSection.square([4.2, CORD_NIB_OVERHANG_MM + 1.1], center=True)
                .extrude(1.50)
                .rotate([0.0, 0.0, cang])
                .translate([px + off_lat * cnx, py + off_lat * cny, 0.0])
            )

    if nibs:
        cradle_solid = cradle_solid + manifold3d.Manifold.batch_boolean(nibs, manifold3d.OpType.Add)

    return cradle_solid


# ---------------------------------------------------------------------------
# ThinkVision T24i Bezel Saddle + Keep-Out Volumes (Monitor Frame)
# ---------------------------------------------------------------------------
def build_bezel_saddle_and_keepout(variant: MountVariant) -> Tuple[manifold3d.Manifold, manifold3d.Manifold]:
    """
    Build the Monitor Bezel U-Channel Saddle and the Monitor + LCD Active-Area
    Keep-Out solid in Monitor Coordinates (for Right-side or Top-edge).
    """
    t = SADDLE_WALL_T_MM
    gap = SADDLE_GAP_MM                    # 17.5 mm (16.5 bezel + 1.0 VHB)
    z_rear_in = -MON_BEZEL_T_MM - 0.5      # -17.0 mm (leaves 0.5 mm VHB behind 16.5 bezel)
    z_front_in = 0.5                       # +0.5 mm (leaves 0.5 mm VHB on front)
    z_rear_out = z_rear_in - t             # -20.8 mm
    z_front_out = z_front_in + SADDLE_FRONT_WALL_MM  # +2.9 mm

    if variant.mount_edge == "side":
        span = SADDLE_SPAN_SIDE_MM
        # Build for Right edge (+X_m = 0 is monitor edge, monitor body is X_m <= 0)
        # Side outer spine plate at X_m = 0 .. +t
        # Rear VHB wing at X_m = -SADDLE_REAR_WING_MM .. +t, Z_m = z_rear_out .. z_rear_in
        # Front registration lip at X_m = -SADDLE_FRONT_LIP_MM .. +t, Z_m = z_front_in .. z_front_out
        prof_pts = [
            (-SADDLE_REAR_WING_MM, z_rear_out),
            (t, z_rear_out),
            (t, z_front_out),
            (-SADDLE_FRONT_LIP_MM, z_front_out),
            (-SADDLE_FRONT_LIP_MM, z_front_in),
            (0.0, z_front_in),
            (0.0, z_rear_in),
            (-SADDLE_REAR_WING_MM, z_rear_in),
        ]
        # Extrude along Y_m centered at 0
        cs_u = manifold3d.CrossSection([prof_pts])
        saddle = cs_u.extrude(span).translate([0.0, 0.0, -span / 2.0])
        # Map (X_m=px, Y_m=pz, Z_m=w) -> rotate_x(+90): (px, -w, pz) -> (X_m, Y_m, Z_m)
        prof_pos = [(px, pz) for px, pz in prof_pts]
        saddle = manifold3d.CrossSection([prof_pos]).extrude(span).translate([0.0, 0.0, -span / 2.0]).rotate([90.0, 0.0, 0.0])

        # Add subtle 0.4 mm deep VHB tape alignment channels on inner rear + side faces
        vhb_cut_rear = manifold3d.Manifold.cube([SADDLE_REAR_WING_MM - 2.0, span - 8.0, 1.0], center=True).translate(
            [-SADDLE_REAR_WING_MM / 2.0 - 0.5, 0.0, z_rear_in - 0.2]
        )
        vhb_cut_side = manifold3d.Manifold.cube([1.0, span - 8.0, MON_BEZEL_T_MM - 2.5], center=True).translate(
            [0.2, 0.0, -MON_BEZEL_T_MM / 2.0]
        )
        saddle = saddle - vhb_cut_rear - vhb_cut_side

        # Keep-out: Monitor chassis + forward LCD active-area clearance (X_m < -SADDLE_FRONT_LIP_MM)
        mon_body = manifold3d.Manifold.cube([120.0, 180.0, MON_BEZEL_T_MM], center=True).translate(
            [-60.0, 0.0, -MON_BEZEL_T_MM / 2.0]
        )
        lcd_clear = manifold3d.Manifold.cube([120.0, 180.0, 120.0], center=True).translate(
            [-60.0 - SADDLE_FRONT_LIP_MM - 0.05, 0.0, 60.0]
        )
        keepout = mon_body + lcd_clear
        return saddle, keepout

    else:
        # Top edge: Y_m = 0 is monitor top edge, monitor body is Y_m <= 0
        span = SADDLE_SPAN_TOP_MM
        prof_pts = [
            (-SADDLE_REAR_WING_MM, z_rear_out),
            (t, z_rear_out),
            (t, z_front_out),
            (-SADDLE_FRONT_LIP_MM, z_front_out),
            (-SADDLE_FRONT_LIP_MM, z_front_in),
            (0.0, z_front_in),
            (0.0, z_rear_in),
            (-SADDLE_REAR_WING_MM, z_rear_in),
        ]
        # Here 2D (py, pz) maps to (X_m=w, Y_m=py, Z_m=pz)
        prof_flip = [(py, -pz) for py, pz in reversed(prof_pts)]
        saddle = (
            manifold3d.CrossSection([prof_flip])
            .extrude(span)
            .translate([0.0, 0.0, -span / 2.0])
            .rotate([90.0, 0.0, 0.0])
            .rotate([0.0, 0.0, 90.0])
        )
        # Wait: check rotation! (u, v) extruded along w:
        # rotate_x(+90): (u, v, w) -> (u, -w, v)
        # rotate_z(+90): (u, -w, v) -> (w, u, v). Since u=py, v=-pz -> wait!
        # Let's trace exact coordinates:
        # Initial: X=py, Y=-pz, Z=w in [-span/2, span/2]
        # rotate_x(+90): X'=X=py, Y'=-Z=-w, Z'=Y=-pz -> Z_m = -pz (Wait! We wanted +pz!)
        # Actually if initial Y = +pz, rotate_x(+90) gives Z' = +pz!
        prof_pos = [(py, pz) for py, pz in prof_pts]
        saddle = (
            manifold3d.CrossSection([prof_pos])
            .extrude(span)
            .translate([0.0, 0.0, -span / 2.0])
            .rotate([90.0, 0.0, 0.0])
            .rotate([0.0, 0.0, 90.0])
        )
        # Trace: (X=py, Y=pz, Z=w) -> rx(+90): (py, -w, pz) -> rz(+90): (w, py, pz)!
        vhb_cut_rear = manifold3d.Manifold.cube([span - 8.0, SADDLE_REAR_WING_MM - 2.0, 1.0], center=True).translate(
            [0.0, -SADDLE_REAR_WING_MM / 2.0 - 0.5, z_rear_in - 0.2]
        )
        vhb_cut_top = manifold3d.Manifold.cube([span - 8.0, 1.0, MON_BEZEL_T_MM - 2.5], center=True).translate(
            [0.0, 0.2, -MON_BEZEL_T_MM / 2.0]
        )
        saddle = saddle - vhb_cut_rear - vhb_cut_top

        mon_body = manifold3d.Manifold.cube([180.0, 120.0, MON_BEZEL_T_MM], center=True).translate(
            [0.0, -60.0, -MON_BEZEL_T_MM / 2.0]
        )
        lcd_clear = manifold3d.Manifold.cube([180.0, 120.0, 120.0], center=True).translate(
            [0.0, -60.0 - SADDLE_FRONT_LIP_MM - 0.05, 60.0]
        )
        keepout = mon_body + lcd_clear
        return saddle, keepout


def assemble_variant(variant: MountVariant, simp: SimpResult) -> Tuple[manifold3d.Manifold, dict]:
    """
    Assemble full 3D mount for one variant, fuse root gusset + saddle, trim keep-out,
    orient flat for clean FDM printing, and run verification checks.
    """
    cradle_arm_local = build_cradle_and_arm(simp)

    # Always compute rotation for canonical Right/Center yaw first, then mirror X for Left
    canon_yaw = -abs(variant.yaw_deg) if variant.mount_edge == "side" else 0.0
    r_mount = compute_mount_rotation(variant.mon_pitch_deg, variant.target_pitch_deg, canon_yaw)
    if variant.mount_edge == "side":
        p_hub_m = np.array([variant.offset_mm, variant.y_hub_mm, variant.z_hub_mm], dtype=np.float64)
        phone_hw = 40.0 if variant.orientation == "portrait" else 82.5
        phone_hh = 82.5 if variant.orientation == "portrait" else 40.0
        phone_corners_c = np.array([
            [px, py, pz]
            for px in (-phone_hw, phone_hw)
            for py in (-phone_hh, phone_hh)
            for pz in (11.7, 21.7)
        ])
        phone_corners_m = p_hub_m + (r_mount @ phone_corners_c.T).T
        min_phone_xm = float(phone_corners_m[:, 0].min())
        min_req_xm = SADDLE_WALL_T_MM if abs(variant.yaw_deg) > 25.0 else 0.5
        if min_phone_xm <= min_req_xm:
            raise RuntimeError(
                f"Phone bezel clearance violation in {variant.key}: min X_m={min_phone_xm:.2f} mm (<= {min_req_xm:.2f} mm)"
            )
    else:
        p_hub_m = np.array([0.0, variant.offset_mm, variant.z_hub_mm], dtype=np.float64)

    m_4x4 = mat4_from_rt(r_mount, p_hub_m)
    arm_in_mon = cradle_arm_local.transform(m_4x4[:3, :])

    saddle, keepout = build_bezel_saddle_and_keepout(variant)

    # Solid compound-angle root bridge + vaulted detented 5.40 mm cord exit trench on rear VHB wing
    z_wing_back = -MON_BEZEL_T_MM - 0.5 - SADDLE_WALL_T_MM  # -20.8 mm
    cord_trench_mon = (
        _polyline_capsule_cs(simp.cord_pts, half_w=CORD_CH_W_MM / 2.0)
        .extrude(CORD_CH_DEPTH_MM + 0.5)
        .translate([0.0, 0.0, -0.5])
        .transform(m_4x4[:3, :])
    )
    ux_g_cut = math.cos(math.radians(simp.boot_deg))
    uy_g_cut = math.sin(math.radians(simp.boot_deg))
    feed_cut_len = NECK_FEED_END_R_MM - 30.5
    feed_cut_mid = 30.5 + feed_cut_len / 2.0
    neck_feed_gusset_cut = (
        manifold3d.CrossSection.square([feed_cut_len + 0.6, NECK_FEED_W_MM], center=True)
        .extrude(NECK_FASCIA_Z_MM + 12.0)
        .rotate([0.0, 0.0, simp.boot_deg])
        .translate([feed_cut_mid * ux_g_cut, feed_cut_mid * uy_g_cut, -12.0])
        .transform(m_4x4[:3, :])
    )
    if variant.mount_edge == "side":
        root_slab_local = manifold3d.Manifold.cube([5.5, 78.0, CHORD_THICK_MM - 0.6], center=True).translate(
            [simp.x_root + 1.8, 0.0, (CHORD_THICK_MM - 0.6) / 2.0]
        )
        root_slab_mon = root_slab_local.transform(m_4x4[:3, :])
        saddle_spine = manifold3d.Manifold.cube([SADDLE_WALL_T_MM, SADDLE_SPAN_SIDE_MM, 23.0], center=True).translate(
            [SADDLE_WALL_T_MM / 2.0, 0.0, -9.0]
        )
        # Carve cord_trench & feed_window ONLY from gusset before unioning arm_in_mon so arm detents stay intact
        gusset = manifold3d.Manifold.hull(root_slab_mon + saddle_spine) - cord_trench_mon - neck_feed_gusset_cut

        p_cord_end = simp.cord_pts[-1]
        p_exit_m = p_hub_m + r_mount @ np.array([simp.x_root + 1.0, p_cord_end[1], 3.0])
        y_exit_m = float(p_exit_m[1])

        rear_rib = manifold3d.Manifold.cube([SADDLE_REAR_WING_MM + 2.5, 12.0, 2.5], center=True).translate(
            [-SADDLE_REAR_WING_MM / 2.0 + 1.25, y_exit_m, z_wing_back - 1.1]
        )
        x_trench_lo = -SADDLE_REAR_WING_MM - 2.0
        x_trench_hi = max(8.0, float(p_exit_m[0]) + 4.0)
        wing_trench_len = x_trench_hi - x_trench_lo
        wing_trench_cx = 0.5 * (x_trench_lo + x_trench_hi)
        wing_trench = manifold3d.Manifold.cube([wing_trench_len, CORD_CH_W_MM, 5.2], center=True).translate(
            [wing_trench_cx, y_exit_m, z_wing_back - 0.1]
        )
        root_trench_local = manifold3d.Manifold.cube([14.0, CORD_CH_W_MM, CORD_CH_DEPTH_MM + 0.8], center=True).translate(
            [simp.x_root, p_cord_end[1], (CORD_CH_DEPTH_MM - 0.4) / 2.0]
        )
        root_trench_mon = root_trench_local.transform(m_4x4[:3, :])

        # Ensure far end of 7.40 mm neck tail pocket stays clear of root gusset
        ux_n = math.cos(math.radians(simp.boot_deg))
        uy_n = math.sin(math.radians(simp.boot_deg))
        neck_end_cut_mon = (
            manifold3d.CrossSection.square([12.0, NECK_TAIL_W_MM], center=True)
            .extrude(NECK_FASCIA_Z_MM + 0.5)
            .rotate([0.0, 0.0, simp.boot_deg])
            .translate([(BORE_R_MM + NECK_LEN_MM - 5.0) * ux_n, (BORE_R_MM + NECK_LEN_MM - 5.0) * uy_n, -0.5])
            .transform(m_4x4[:3, :])
        )
        # Add staggered rear VHB wing retention clips AFTER subtracting trenches so detents protrude cleanly
        clip_a = manifold3d.Manifold.cube([4.0, CORD_NIB_OVERHANG_MM + 1.0, 1.4], center=True).translate(
            [-4.0, y_exit_m + (CORD_CH_W_MM / 2.0 - CORD_NIB_OVERHANG_MM * 0.42), z_wing_back - 1.5]
        )
        clip_b = manifold3d.Manifold.cube([4.0, CORD_NIB_OVERHANG_MM + 1.0, 1.4], center=True).translate(
            [-12.5, y_exit_m - (CORD_CH_W_MM / 2.0 - CORD_NIB_OVERHANG_MM * 0.42), z_wing_back - 1.5]
        )
        full_mon = ((arm_in_mon + saddle + gusset + rear_rib) - wing_trench - root_trench_mon) + clip_a + clip_b - neck_end_cut_mon - keepout
    else:
        root_slab_local = manifold3d.Manifold.cube([70.0, 5.5, CHORD_THICK_MM - 0.6], center=True).translate(
            [0.0, simp.y_root + 1.8, (CHORD_THICK_MM - 0.6) / 2.0]
        )
        root_slab_mon = root_slab_local.transform(m_4x4[:3, :])
        saddle_spine = manifold3d.Manifold.cube([SADDLE_SPAN_TOP_MM, SADDLE_WALL_T_MM, 23.0], center=True).translate(
            [0.0, SADDLE_WALL_T_MM / 2.0, -9.0]
        )
        gusset = manifold3d.Manifold.hull(root_slab_mon + saddle_spine) - cord_trench_mon - neck_feed_gusset_cut

        rear_rib = manifold3d.Manifold.cube([12.0, SADDLE_REAR_WING_MM + 3.8, 2.5], center=True).translate(
            [0.0, -SADDLE_REAR_WING_MM / 2.0 + 1.9, z_wing_back - 1.1]
        )
        wing_trench = manifold3d.Manifold.cube([CORD_CH_W_MM, SADDLE_REAR_WING_MM + 12.0, 5.4], center=True).translate(
            [0.0, -SADDLE_REAR_WING_MM / 2.0 + 5.0, z_wing_back - 0.1]
        )
        top_turn_trench = manifold3d.Manifold.cube([CORD_CH_W_MM, 14.0, 14.0], center=True).translate(
            [0.0, 5.5, z_wing_back + 4.0]
        )
        root_trench_local = manifold3d.Manifold.cube([CORD_CH_W_MM, 22.0, CORD_CH_DEPTH_MM + 1.2], center=True).translate(
            [0.0, simp.y_root - 3.0, (CORD_CH_DEPTH_MM - 0.4) / 2.0]
        )
        root_trench_mon = root_trench_local.transform(m_4x4[:3, :])

        neck_end_cut_mon = (
            manifold3d.CrossSection.square([NECK_TAIL_W_MM, 12.0], center=True)
            .extrude(NECK_FASCIA_Z_MM + 0.5)
            .translate([0.0, -(BORE_R_MM + NECK_LEN_MM - 5.0), -0.5])
            .transform(m_4x4[:3, :])
        )
        clip_a = manifold3d.Manifold.cube([CORD_NIB_OVERHANG_MM + 1.0, 4.0, 1.4], center=True).translate(
            [CORD_CH_W_MM / 2.0 - CORD_NIB_OVERHANG_MM * 0.42, -4.0, z_wing_back - 1.5]
        )
        clip_b = manifold3d.Manifold.cube([CORD_NIB_OVERHANG_MM + 1.0, 4.0, 1.4], center=True).translate(
            [-(CORD_CH_W_MM / 2.0 - CORD_NIB_OVERHANG_MM * 0.42), -12.5, z_wing_back - 1.5]
        )
        full_mon = ((arm_in_mon + saddle + gusset + rear_rib) - wing_trench - top_turn_trench - root_trench_mon) + clip_a + clip_b - neck_end_cut_mon - keepout

    # Keep only main connected body (in case tiny keepout slivers clipped)
    comps = full_mon.decompose()
    if len(comps) > 1:
        comps.sort(key=lambda c: c.volume(), reverse=True)
        # Keep only if secondary fragments are tiny slivers (< 0.5% volume)
        if comps[1].volume() / comps[0].volume() > 0.005:
            raise RuntimeError(f"Disconnected major SIMP components in {variant.key}: {[c.volume() for c in comps]}")
        full_mon = comps[0]

    # Exact 3D Boolean Floating-Lip, USB-C Feed-In Plug & Wing Cord Clearance Checks
    inner_outer_cyl_g = manifold3d.CrossSection.circle(CRADLE_OUTER_R_MM - 0.05, 96)
    g_start_r = 24.0
    g_end_r = CRADLE_OUTER_R_MM + 0.2
    neck_strip_g = (
        manifold3d.CrossSection.square([g_end_r - g_start_r, NECK_FEED_W_MM - 0.08], center=True)
        .translate([0.5 * (g_start_r + g_end_r), 0.0])
        .rotate(simp.boot_deg)
    )
    collar_lip_gauge = (
        (neck_strip_g ^ inner_outer_cyl_g)
        .extrude(CRADLE_HEIGHT_MM - BACKPLATE_T_MM + 1.0)
        .translate([0.0, 0.0, BACKPLATE_T_MM + 0.05])
        .transform(m_4x4[:3, :])
    )
    lip_hit = float((full_mon ^ collar_lip_gauge).volume())
    if lip_hit > 1e-3:
        raise RuntimeError(f"Floating retaining lip / collar sliver in {variant.key}: {lip_hit:.4f} mm3")

    # 12.5 x 7.5 x 42.0 mm tilted virtual USB-C plug feed-in check through 14.40 x 10.55 mm collar window
    plug_feed_gauge = (
        manifold3d.Manifold.cube([42.0, 12.5, 7.5], center=True)
        .rotate([0.0, 38.0, 0.0])
        .translate([38.8, 0.0, 1.27])
        .rotate([0.0, 0.0, simp.boot_deg])
        .transform(m_4x4[:3, :])
    )
    plug_hit = float((full_mon ^ plug_feed_gauge).volume())
    if plug_hit > 1e-3:
        raise RuntimeError(f"USB-C plug feed-in window boolean interference in {variant.key}: {plug_hit:.4f} mm3")

    # 4.4 x 2.1 mm braided cord core gauge along rear VHB wing exit behind snap clips
    if variant.mount_edge == "side":
        wing_cord_gauge = manifold3d.Manifold.cube([SADDLE_REAR_WING_MM + 2.0, 4.4, 2.1], center=True).translate(
            [-SADDLE_REAR_WING_MM / 2.0 - 0.5, y_exit_m, z_wing_back + 1.25]
        )
    else:
        wing_cord_gauge = manifold3d.Manifold.cube([4.4, SADDLE_REAR_WING_MM + 2.0, 2.1], center=True).translate(
            [0.0, -SADDLE_REAR_WING_MM / 2.0 - 0.5, z_wing_back + 1.25]
        )
    wing_hit = float((full_mon ^ wing_cord_gauge).volume())
    if wing_hit > 1e-3:
        raise RuntimeError(f"Rear VHB wing cord channel boolean interference in {variant.key}: {wing_hit:.4f} mm3")

    # Mirror across X_m = 0 for Left side variants (and verify optical vector in world space)
    if variant.side == "left":
        full_mon = full_mon.mirror([1.0, 0.0, 0.0])
        _ = compute_mount_rotation(variant.mon_pitch_deg, variant.target_pitch_deg, variant.yaw_deg)

    # Rotate back into optimal FDM print orientation:
    # For Side mounts: Cradle back face (Z_c = 0) lies flat on the bed (+Z_print = +Z_c)
    # For Top mounts: Tilt back 36 deg around X_c so both the saddle and SIMP arm self-support cleanly
    # while keeping the puck bore and rear cable channel free of internal support scarring.
    m_inv_r = r_mount.T
    if variant.side == "left":
        # Mirrored across X_m=0 -> corresponding cradle rotation has yaw = +SIDE_YAW_MAG_DEG
        r_left = compute_mount_rotation(variant.mon_pitch_deg, variant.target_pitch_deg, variant.yaw_deg)
        m_inv_r = r_left.T

    m_to_cradle = np.eye(4, dtype=np.float64)
    m_to_cradle[:3, :3] = m_inv_r
    print_solid = full_mon.transform(m_to_cradle[:3, :])

    if variant.mount_edge == "top":
        # Top mounts print Face-Down (flat front cradle + SIMP truss face at Z_print = 0.000)
        print_solid = print_solid.rotate([180.0, 0.0, 0.0])

    # Place flat on bed (Z_min = 0.000) and center XY
    bb = print_solid.bounding_box()
    cx = 0.5 * (bb[0] + bb[3])
    cy = 0.5 * (bb[1] + bb[4])
    print_solid = print_solid.translate([-cx, -cy, -bb[2]])
    bb = print_solid.bounding_box()

    # Verification assertions (including flat bed-contact area >= 1200 mm2)
    status = print_solid.status()
    n_comp = len(print_solid.decompose())
    vol_cm3 = print_solid.volume() / 1000.0
    if status != manifold3d.Error.NoError or n_comp != 1 or vol_cm3 <= 5.0:
        raise RuntimeError(f"Verification failed for {variant.key}: status={status}, comp={n_comp}, vol={vol_cm3}")

    pm = print_solid.to_mesh()
    pv = np.array(pm.vert_properties, dtype=np.float64)[:, :3]
    pf = np.array(pm.tri_verts, dtype=np.int32)
    pt = pv[pf]
    p_cross = np.cross(pt[:, 1] - pt[:, 0], pt[:, 2] - pt[:, 0])
    p_area = 0.5 * np.linalg.norm(p_cross, axis=1)
    p_nz = p_cross[:, 2] / np.maximum(2.0 * p_area, 1e-12)
    on_bed = (np.max(pt[:, :, 2], axis=1) < 0.15) & (p_nz < -0.98)
    flat_bed_area_mm2 = float(np.sum(p_area[on_bed]))
    if flat_bed_area_mm2 < 1200.0:
        raise RuntimeError(f"Insufficient flat bed contact for {variant.key}: {flat_bed_area_mm2:.1f} mm2 (< 1200 mm2)")

    # Verify puck bore, 6x6x29 mm rigid neck pocket, and USB-C tunnel clearances in Cradle frame
    cradle_check = full_mon.transform(m_to_cradle[:3, :])
    hub_offset = np.array([
        (-variant.offset_mm if variant.side == "left" else variant.offset_mm) if variant.mount_edge == "side" else 0.0,
        variant.offset_mm if variant.mount_edge == "top" else variant.y_hub_mm,
        variant.z_hub_mm,
    ])
    hub_in_c = m_inv_r @ hub_offset
    mesh_c = cradle_check.to_mesh()
    vc = np.array(mesh_c.vert_properties)[:, :3] - hub_in_c
    # Mirror X back to canonical Right frame if left-hand variant for uniform neck/tunnel checks
    if variant.side == "left":
        vc[:, 0] = -vc[:, 0]

    r_v = np.hypot(vc[:, 0], vc[:, 1])
    z_lip_chk = CRADLE_HEIGHT_MM - RET_LIP_RADIAL_MM - 0.1
    in_cavity = (vc[:, 2] > BACKPLATE_T_MM + 0.2) & (vc[:, 2] < z_lip_chk) & (r_v < BORE_R_MM - 0.2)
    cav_viol = int(np.sum(in_cavity))
    if cav_viol > 0:
        raise RuntimeError(f"Puck cavity intrusion in {variant.key}: {cav_viol} vertices")

    # 6.4 x 6.4 x 29.5 mm rigid neck core + 5.2 mm rear drop-in access checks in Cradle frame
    ux_c = math.cos(math.radians(simp.boot_deg))
    uy_c = math.sin(math.radians(simp.boot_deg))
    along_neck = vc[:, 0] * ux_c + vc[:, 1] * uy_c - BORE_R_MM
    perp_neck = np.abs(-vc[:, 0] * uy_c + vc[:, 1] * ux_c)
    neck_viol = int(
        np.sum(
            (along_neck > 0.5)
            & (along_neck < 29.5)
            & (perp_neck < 3.2)
            & (vc[:, 2] > 4.25)
            & (vc[:, 2] < 10.50)
        )
    )
    if neck_viol > 0:
        raise RuntimeError(f"Rigid 6x6x29 mm neck intrusion in {variant.key}: {neck_viol} vertices")

    neck_rear_viol = int(
        np.sum(
            (along_neck > 5.0)
            & (along_neck < 29.5)
            & (perp_neck < 2.6)
            & (vc[:, 2] > 0.2)
            & (vc[:, 2] < 4.2)
        )
    )
    if neck_rear_viol > 0:
        raise RuntimeError(f"Neck rear drop-in slot blocked in {variant.key}: {neck_rear_viol} vertices")

    # 4.6 x 4.4 mm braided cord corridor vertex check behind 1.50 mm snap-in detents
    ta, tb = simp.cord_pts[0], simp.cord_pts[1]
    tvx, tvy = tb[0] - ta[0], tb[1] - ta[1]
    tlen = math.hypot(tvx, tvy)
    if tlen > 10.0:
        tux, tuy = tvx / tlen, tvy / tlen
        t_along = (vc[:, 0] - ta[0]) * tux + (vc[:, 1] - ta[1]) * tuy
        t_perp = np.abs(-(vc[:, 0] - ta[0]) * tuy + (vc[:, 1] - ta[1]) * tux)
        cord_viol = int(
            np.sum(
                (t_along > 1.0)
                & (t_along < tlen - 4.5)
                & (t_perp < 2.3)
                & (vc[:, 2] > 1.65)
                & (vc[:, 2] < 4.70)
            )
        )
        if cord_viol > 0:
            raise RuntimeError(f"Rear cord channel intrusion in {variant.key}: {cord_viol} vertices")

    stats = {
        "key": variant.key,
        "style": variant.style,
        "label": variant.label,
        "tris": print_solid.num_tri(),
        "vol_cm3": round(vol_cm3, 2),
        "mass_g_petg": round(vol_cm3 * 1.27, 1),
        "dim_x": round(bb[3] - bb[0], 1),
        "dim_y": round(bb[4] - bb[1], 1),
        "dim_z": round(bb[5] - bb[2], 1),
        "z_min": round(bb[2], 3),
        "bed_cm2": round(flat_bed_area_mm2 / 100.0, 1),
        "components": n_comp,
        "cavity_violations": cav_viol,
    }
    return print_solid, stats


# ---------------------------------------------------------------------------
# Binary STL Exporter
# ---------------------------------------------------------------------------
def export_manifold_binary_stl(m: manifold3d.Manifold, out_path: str, header_text: str) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    mesh = m.to_mesh()
    verts = np.array(mesh.vert_properties, dtype=np.float32)[:, :3]
    faces = np.array(mesh.tri_verts, dtype=np.int32)
    tris = verts[faces]
    v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
    norms = np.cross(v1 - v0, v2 - v0)
    nlen = np.linalg.norm(norms, axis=1, keepdims=True)
    nlen = np.where(nlen < 1e-12, 1.0, nlen)
    norms = (norms / nlen).astype(np.float32)

    hdr = header_text.encode("ascii", errors="ignore")[:80].ljust(80, b"\0")
    n_tri = tris.shape[0]
    rec_dtype = np.dtype([("n", "<3f4"), ("v0", "<3f4"), ("v1", "<3f4"), ("v2", "<3f4"), ("attr", "<u2")])
    buf = np.empty(n_tri, dtype=rec_dtype)
    buf["n"] = norms
    buf["v0"] = v0
    buf["v1"] = v1
    buf["v2"] = v2
    buf["attr"] = 0

    with open(out_path, "wb") as f:
        f.write(hdr)
        f.write(struct.pack("<I", n_tri))
        f.write(buf.tobytes())


# ---------------------------------------------------------------------------
# Studio 3D Software Rasterizer & Preview Generators
# ---------------------------------------------------------------------------
def rasterize_studio(
    m: manifold3d.Manifold,
    azim_deg: float = -32.0,
    elev_deg: float = 28.0,
    width_px: int = 560,
    height_px: int = 560,
    ssaa: int = 2,
    base_rgb: Tuple[int, int, int] = (58, 62, 70),
    bg_rgb: Tuple[int, int, int] = (233, 233, 236),
    drop_shadow: bool = True,
) -> Image.Image:
    """Crisp orthographic Z-buffer Phong rasterizer with soft studio floor shadow."""
    mesh = m.to_mesh()
    verts = np.array(mesh.vert_properties, dtype=np.float64)[:, :3]
    faces = np.array(mesh.tri_verts, dtype=np.int32)
    tris = verts[faces]

    v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
    fn = np.cross(v1 - v0, v2 - v0)
    flen = np.linalg.norm(fn, axis=1, keepdims=True)
    valid = flen[:, 0] > 1e-10
    tris = tris[valid]
    fn = fn[valid] / flen[valid]

    az = math.radians(azim_deg)
    el = math.radians(elev_deg)
    # Camera direction D (from origin toward camera)
    D = np.array([math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)], dtype=np.float64)
    D /= np.linalg.norm(D)
    world_up = np.array([0.0, 0.0, 1.0], dtype=np.float64)
    U = np.cross(world_up, D)
    if np.linalg.norm(U) < 1e-6:
        U = np.array([1.0, 0.0, 0.0])
    U /= np.linalg.norm(U)
    V = np.cross(D, U)
    V /= np.linalg.norm(V)

    # Studio 3-point lighting
    L_key = U * (-0.45) + V * 0.62 + D * 0.64
    L_key /= np.linalg.norm(L_key)
    L_fill = U * 0.65 + V * 0.25 + D * 0.72
    L_fill /= np.linalg.norm(L_fill)
    L_rim = U * 0.15 + V * (-0.65) + D * 0.74
    L_rim /= np.linalg.norm(L_rim)

    # Backface cull
    vis = (fn @ D) > 0.0
    tris = tris[vis]
    fn = fn[vis]

    u = tris @ U
    v = tris @ V
    d = tris @ D

    key = np.clip(fn @ L_key, 0.0, 1.0)
    fill = np.clip(fn @ L_fill, 0.0, 1.0)
    rim = np.clip(fn @ L_rim, 0.0, 1.0)
    H_vec = L_key + D
    H_vec /= np.linalg.norm(H_vec)
    spec = np.clip(fn @ H_vec, 0.0, 1.0) ** 18
    lum = np.clip(0.24 + 0.56 * key + 0.20 * fill + 0.12 * rim + 0.18 * spec, 0.0, 1.15)

    u_all = verts @ U
    v_all = verts @ V
    u_min, u_max = float(u_all.min()), float(u_all.max())
    v_min, v_max = float(v_all.min()), float(v_all.max())

    W = width_px * ssaa
    H = height_px * ssaa
    pad = 0.09
    span = max((u_max - u_min) / (1.0 - 2 * pad), (v_max - v_min) / (1.0 - 2 * pad) * (W / H))
    scale = min(W * (1.0 - 2 * pad) / max(u_max - u_min, 1e-3), H * (1.0 - 2 * pad) / max(v_max - v_min, 1e-3))
    u_ctr = 0.5 * (u_min + u_max)
    v_ctr = 0.5 * (v_min + v_max)

    sx = (u - u_ctr) * scale + W * 0.5
    sy = H * 0.5 - (v - v_ctr) * scale

    tri_xmin = np.clip(np.floor(np.min(sx, axis=1)).astype(np.int32), 0, W - 1)
    tri_xmax = np.clip(np.ceil(np.max(sx, axis=1)).astype(np.int32), 0, W - 1)
    tri_ymin = np.clip(np.floor(np.min(sy, axis=1)).astype(np.int32), 0, H - 1)
    tri_ymax = np.clip(np.ceil(np.max(sy, axis=1)).astype(np.int32), 0, H - 1)

    zbuf = np.full((H, W), -1e9, dtype=np.float32)
    fbuf = np.full((H, W), -1.0, dtype=np.float32)

    bw = tri_xmax - tri_xmin + 1
    bh = tri_ymax - tri_ymin + 1
    tiny = (bw <= 2) & (bh <= 2)
    if np.any(tiny):
        ti = np.where(tiny)[0]
        order = ti[np.argsort(d[ti].mean(axis=1))]
        cx = np.clip(np.round(sx[order].mean(axis=1)).astype(np.int32), 0, W - 1)
        cy = np.clip(np.round(sy[order].mean(axis=1)).astype(np.int32), 0, H - 1)
        cz = d[order].mean(axis=1).astype(np.float32)
        cl = lum[order].astype(np.float32)
        mz = cz > zbuf[cy, cx]
        zbuf[cy[mz], cx[mz]] = cz[mz]
        fbuf[cy[mz], cx[mz]] = cl[mz]

    for idx in np.where(~tiny)[0]:
        x0, y0 = sx[idx, 0], sy[idx, 0]
        x1, y1 = sx[idx, 1], sy[idx, 1]
        x2, y2 = sx[idx, 2], sy[idx, 2]
        denom = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(denom) < 1e-6:
            continue
        inv_d = 1.0 / denom
        xmin, xmax = tri_xmin[idx], tri_xmax[idx]
        ymin, ymax = tri_ymin[idx], tri_ymax[idx]
        xs_g = np.arange(xmin, xmax + 1, dtype=np.float32) + 0.5
        ys_g = np.arange(ymin, ymax + 1, dtype=np.float32) + 0.5
        gx, gy = np.meshgrid(xs_g, ys_g)
        w0 = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) * inv_d
        w1 = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) * inv_d
        w2 = 1.0 - w0 - w1
        inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not np.any(inside):
            continue
        pz = w0 * d[idx, 0] + w1 * d[idx, 1] + w2 * d[idx, 2]
        sub_z = zbuf[ymin : ymax + 1, xmin : xmax + 1]
        upd = inside & (pz > sub_z)
        if np.any(upd):
            sub_z[upd] = pz[upd]
            fbuf[ymin : ymax + 1, xmin : xmax + 1][upd] = lum[idx]

    img = np.empty((H, W, 3), dtype=np.float32)
    img[:, :] = bg_rgb

    if drop_shadow:
        # Soft floor shadow from silhouette shifted slightly down-right
        sil = (fbuf >= 0.0).astype(np.float32)
        sh = gaussian_filter(np.roll(sil, shift=(int(H * 0.03), int(W * 0.015)), axis=(0, 1)), sigma=W * 0.025)
        img *= (1.0 - 0.16 * sh[:, :, None])

    fg = fbuf >= 0.0
    l_fg = fbuf[fg]
    img[fg, 0] = np.clip(l_fg * (base_rgb[0] * 2.15) + 18.0, 0, 255)
    img[fg, 1] = np.clip(l_fg * (base_rgb[1] * 2.15) + 19.0, 0, 255)
    img[fg, 2] = np.clip(l_fg * (base_rgb[2] * 2.15) + 21.0, 0, 255)

    pil_img = Image.fromarray(img.astype(np.uint8), mode="RGB")
    if ssaa > 1:
        pil_img = pil_img.resize((width_px, height_px), Image.Resampling.LANCZOS)
    return pil_img


def _jet_colormap(val: np.ndarray) -> np.ndarray:
    """Vectorized Jet/Turbo-inspired FEA heatmap RGB [0..255]."""
    v = np.clip(val, 0.0, 1.0)
    r = np.clip(1.5 - np.abs(4.0 * v - 3.0), 0.0, 1.0)
    g = np.clip(1.5 - np.abs(4.0 * v - 2.0), 0.0, 1.0)
    b = np.clip(1.5 - np.abs(4.0 * v - 1.0), 0.0, 1.0)
    return (np.stack([r, g, b], axis=-1) * 255.0).astype(np.uint8)


def render_previews(
    solids: Dict[str, manifold3d.Manifold],
    simp_cache: Dict[str, SimpResult],
    write_thumb: bool = False,
) -> None:
    os.makedirs(PREVIEWS_DIR, exist_ok=True)
    title_font = ImageFont.truetype(os.path.join(WIN_FONTS, "arialbd.ttf"), 24)
    sub_font = ImageFont.truetype(os.path.join(WIN_FONTS, "arialbd.ttf"), 17)
    small_font = ImageFont.truetype(os.path.join(WIN_FONTS, "arial.ttf"), 14)

    # 1. Optional software catalog thumbnail (preserve Blender Cycles thumbnail.png by default)
    if write_thumb:
        s1 = solids["qi2_side_0deg_right_portrait"].rotate([0.0, 0.0, 155.0]).translate([-96.0, 74.0, 0.0])
        s2 = solids["qi2_side_21p8deg_right_portrait"].rotate([0.0, 0.0, 155.0]).translate([82.0, 74.0, 0.0])
        s3_up = solids["qi2_top_21p8deg_landscape"].rotate([180.0, 0.0, 0.0])
        s3_bb = s3_up.bounding_box()
        s3 = s3_up.translate([0.0, 0.0, -s3_bb[2]]).rotate([0.0, 0.0, 18.0]).translate([-92.0, -78.0, 0.0])
        s4 = solids["qi2_side_0deg_yaw45_right_landscape"].rotate([0.0, 0.0, 155.0]).translate([82.0, -74.0, 0.0])
        hero_asm = s1 + s2 + s3 + s4
        thumb = rasterize_studio(
            hero_asm,
            azim_deg=-26.0,
            elev_deg=38.0,
            width_px=640,
            height_px=640,
            ssaa=2,
            base_rgb=(46, 49, 54),
            bg_rgb=(233, 233, 236),
            drop_shadow=True,
        )
        thumb_path = os.path.join(HERE, "thumbnail.png")
        thumb.save(thumb_path)
        print(f"Saved software catalog thumbnail: {thumb_path}")

    # 2. SIMP Density & Von Mises FEA Heatmap Sheet (4 columns)
    keys = ["side_portrait", "side_landscape", "side_landscape_yaw45", "top_landscape"]
    titles = [
        "Side 12deg Portrait (53.2 mm)",
        "Side 12deg Landscape (90.0 mm)",
        "Side 45deg Zoom (116.1 mm)",
        "Top Landscape (65.2 mm)",
    ]
    cell_w, cell_h = 310, 230
    sheet = Image.new("RGB", (40 + 4 * (cell_w + 18), 650), (242, 243, 246))
    draw = ImageDraw.Draw(sheet)
    draw.text((28, 20), "SIMP Topology Optimization Telemetry (Alien Meter 60%, Multi-Load Q4 FEA)", fill=(26, 29, 36), font=title_font)
    draw.text((28, 52), "Top Row: Optimized Solid Density Field (rho >= 0.50)   |   Bottom Row: Normalized Von Mises Strain Stress Heatmap", fill=(85, 92, 104), font=small_font)

    for idx, (k, ttl) in enumerate(zip(keys, titles)):
        simp = simp_cache[k]
        px = 28 + idx * (cell_w + 18)
        draw.text((px, 82), ttl, fill=(32, 36, 44), font=sub_font)

        # Render density field (flip Y so +Y is up)
        rho_up = zoom(simp.rho, 4, order=1)[::-1, :]
        rho_rgb = np.full((*rho_up.shape, 3), 232, dtype=np.uint8)
        solid_px = rho_up >= 0.50
        # Dark slate solid with subtle edge shading
        shade = np.clip((1.0 - 0.55 * rho_up) * 255, 42, 228).astype(np.uint8)
        rho_rgb[solid_px, 0] = 44
        rho_rgb[solid_px, 1] = 48
        rho_rgb[solid_px, 2] = 56
        rho_rgb[~solid_px, 0] = shade[~solid_px]
        rho_rgb[~solid_px, 1] = shade[~solid_px]
        rho_rgb[~solid_px, 2] = np.clip(shade[~solid_px] + 4, 0, 255)
        img_d = Image.fromarray(rho_rgb, mode="RGB").resize((cell_w, cell_h), Image.Resampling.NEAREST)
        sheet.paste(img_d, (px, 110))

        # Render Von Mises heatmap
        svm_up = zoom(simp.stress_vm, 4, order=1)[::-1, :]
        jet = _jet_colormap(svm_up)
        bg_mask = rho_up < 0.35
        jet[bg_mask] = (232, 234, 238)
        img_s = Image.fromarray(jet, mode="RGB").resize((cell_w, cell_h), Image.Resampling.BILINEAR)
        sheet.paste(img_s, (px, 110 + cell_h + 26))

        c0, cf = simp.compliance_hist[0], simp.compliance_hist[-1]
        draw.text((px, 110 + 2 * cell_h + 34), f"{simp.nx}x{simp.ny} | C: {c0:.0f}->{cf:.0f} | Vf={SIMP_VOL_FRAC:.2f}", fill=(72, 78, 90), font=small_font)

    heatmap_path = os.path.join(PREVIEWS_DIR, "topo_fea_heatmap.png")
    sheet.save(heatmap_path)
    print(f"Saved FEA heatmap: {heatmap_path}")

    # 3. 5-Style Multi-Angle Inspection Matrix
    rep_keys = [
        ("Style 1: Side 0 deg -> 12 deg yaw (Portrait, Right)", "qi2_side_0deg_right_portrait"),
        ("Style 2: Side 21.8 deg -> 11 deg pitch, 12 deg yaw (Portrait, Right)", "qi2_side_21p8deg_right_portrait"),
        ("Style 3: Top 21.8 deg -> 11 deg pitch, 0 deg yaw (Landscape)", "qi2_top_21p8deg_landscape"),
        ("Style 4: Side 0 deg -> 45 deg Zoom Cam (Landscape, Right)", "qi2_side_0deg_yaw45_right_landscape"),
        ("Style 5: Side 21.8 deg -> 11 deg pitch, 45 deg Zoom Cam (Landscape, Right)", "qi2_side_21p8deg_yaw45_right_landscape"),
    ]
    cw, ch = 360, 270
    mat = Image.new("RGB", (40 + 3 * (cw + 18), 96 + 5 * (ch + 36)), (242, 243, 246))
    mdraw = ImageDraw.Draw(mat)
    mdraw.text((28, 20), "ThinkVision T24i Qi2 Mount Family: 5-Style Multi-Angle Inspection", fill=(26, 29, 36), font=title_font)
    mdraw.text((28, 52), "Left Col: Front Isometric (100% Concealed Cable)   |   Center Col: Rear Isometric (Drop-In Cord Channel & VHB Wing)   |   Right Col: Side Profile", fill=(85, 92, 104), font=small_font)

    for r_i, (r_lbl, r_key) in enumerate(rep_keys):
        ry = 86 + r_i * (ch + 36)
        mdraw.text((28, ry), r_lbl, fill=(32, 36, 44), font=sub_font)
        m_obj = solids[r_key].rotate([180.0, 0.0, 0.0]) if r_key.startswith("qi2_top_") else solids[r_key]
        v_front = rasterize_studio(m_obj, azim_deg=-35.0, elev_deg=36.0, width_px=cw, height_px=ch - 26, base_rgb=(66, 72, 82))
        v_rear = rasterize_studio(m_obj.rotate([180.0, 0.0, 0.0]), azim_deg=-35.0, elev_deg=34.0, width_px=cw, height_px=ch - 26, base_rgb=(66, 72, 82))
        v_side = rasterize_studio(m_obj, azim_deg=90.0, elev_deg=12.0, width_px=cw, height_px=ch - 26, base_rgb=(66, 72, 82))
        mat.paste(v_front, (28, ry + 26))
        mat.paste(v_rear, (28 + cw + 18, ry + 26))
        mat.paste(v_side, (28 + 2 * (cw + 18), ry + 26))

    matrix_path = os.path.join(PREVIEWS_DIR, "style_matrix.png")
    mat.save(matrix_path)
    print(f"Saved style matrix: {matrix_path}")

    # 4. Close-Up of Open 195-deg Cradle, 14.4x10.55 mm USB-C Feed-In Window & Detented 5.4 mm Cord Channel
    cradle_local = build_cradle_and_arm(simp_cache["side_landscape"])
    c_front = rasterize_studio(cradle_local, azim_deg=-20.0, elev_deg=52.0, width_px=520, height_px=460, base_rgb=(70, 76, 88))
    c_rear = rasterize_studio(solids["qi2_side_0deg_right_landscape"].rotate([180.0, 0.0, 0.0]), azim_deg=-32.0, elev_deg=44.0, width_px=520, height_px=460, base_rgb=(70, 76, 88))

    cl_img = Image.new("RGB", (1100, 560), (242, 243, 246))
    cdraw = ImageDraw.Draw(cl_img)
    cdraw.text((28, 18), "Hybrid USB-C Feed Window (14.4x10.55 mm) & Detented Cord Channel (5.4x6.4 mm)", fill=(26, 29, 36), font=title_font)
    cdraw.text((28, 48), "59.25 mm bore | 14.4x20.4 mm collar feed-in opening -> 7.4 mm neck tail -> 5.4x6.4 mm vaulted cord channel + staggered snap detents", fill=(85, 92, 104), font=small_font)
    cl_img.paste(c_front, (28, 76))
    cl_img.paste(c_rear, (558, 76))
    cdraw.text((28, 540 - 4), "Front: Flush contoured collar notch, 1.00 mm concealed fascia", fill=(45, 50, 60), font=small_font)
    cdraw.text((558, 540 - 4), "Rear: 14.4 mm USB-C feed window + 5.4 mm detented cord channel & VHB clips", fill=(45, 50, 60), font=small_font)

    closeup_path = os.path.join(PREVIEWS_DIR, "cradle_closeup.png")
    cl_img.save(closeup_path)
    print(f"Saved cradle closeup: {closeup_path}")


# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------
def main() -> None:
    parser = argparse.ArgumentParser(description="ThinkVision T24i SIMP Qi2 Monitor Mount Generator")
    parser.add_argument("--all", action="store_true", help="Export all 18 binary STL variants")
    parser.add_argument("--previews", action="store_true", help="Render preview sheets (keeps Cycles thumbnail.png unless --software-thumb)")
    parser.add_argument("--software-thumb", action="store_true", help="Overwrite thumbnail.png with software rasterizer render")
    args = parser.parse_args()

    t0 = time.perf_counter()
    catalog = build_variant_catalog()

    # Solve unique SIMP domains once (7 solves total)
    simp_cache: Dict[str, SimpResult] = {}
    unique_domains: Dict[str, Tuple[str, str, float]] = {}
    for var in catalog:
        unique_domains.setdefault(var.simp_key, (var.mount_edge, var.orientation, var.reach_mm))

    print("=== Solving Multi-Load Q4 SIMP Topology Optimization (Alien Meter 60%) ===")
    for skey, (edge, ori, reach_mm) in unique_domains.items():
        ts = time.perf_counter()
        res = solve_simp_domain(skey, edge, ori, reach_mm)
        simp_cache[skey] = res
        print(
            f"  [SIMP] {skey:<24s}: grid {res.nx}x{res.ny}, "
            f"compliance {res.compliance_hist[0]:.2f} -> {res.compliance_hist[-1]:.2f} "
            f"({time.perf_counter() - ts:.2f}s)"
        )

    solids: Dict[str, manifold3d.Manifold] = {}
    stats_list: List[dict] = []

    print(f"\n=== Assembling & Verifying {len(catalog)} Manifold Mount Variants ===")
    for var in catalog:
        simp = simp_cache[var.simp_key]
        solid, st = assemble_variant(var, simp)
        solids[var.key] = solid
        stats_list.append(st)
        if args.all:
            out_path = os.path.join(EXPORTS_DIR, f"{var.key}.stl")
            export_manifold_binary_stl(solid, out_path, f"ThinkVision T24i Qi2 {var.key}")
        print(
            f"  [OK] {st['key']:<38s} | vol={st['vol_cm3']:5.2f} cm3 (~{st['mass_g_petg']:4.1f}g PETG) | "
            f"bed={st['bed_cm2']:4.1f} cm2 | bbox={st['dim_x']}x{st['dim_y']}x{st['dim_z']} mm | tris={st['tris']}"
        )

    if args.previews:
        print("\n=== Rendering Preview Sheets ===")
        render_previews(solids, simp_cache, write_thumb=args.software_thumb)

    print(f"\nCompleted {len(solids)} variants in {time.perf_counter() - t0:.2f}s.")


if __name__ == "__main__":
    main()
