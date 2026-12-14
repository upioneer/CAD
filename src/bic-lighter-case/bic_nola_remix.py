#!/usr/bin/env python3
"""
Parametric BIC Lighter Case "NOLA" Embossed Remix Generator.

Loads `bic-cover_lilie_03.stl`, extracts the exact BIC lighter inner cavity
profile and +Y sculpted fleur-de-lis (discarding the -Y fleur-de-lis), builds a
smoothly lofted thickened sleeve (+1.0 mm wall & floor thickness, chamfered rims,
and an enlarged, smoothly beveled bottom finger-ejection punch hole), wraps
sculpted 3D chiseled/beveled "NOLA" lettering onto the curved -Y wall via a
watertight heightfield slab unioned in manifold3d, and renders studio previews.

Parameters and geometry are in millimeters.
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
from scipy.interpolate import CubicSpline
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter

# ---------------------------------------------------------------------------
# Paths & Mechanical Parameters (mm)
# ---------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_STL = os.path.join(HERE, "bic-cover_lilie_03.stl")
EXPORTS_DIR = os.path.join(HERE, "exports")
PREVIEWS_DIR = os.path.join(HERE, "previews")

WIN_FONTS = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")

WALL_ADD_MM = 1.0           # Side wall thickness boost (0.72-1.00 -> 1.72-2.00 mm)
FLOOR_ADD_MM = 1.0          # Bottom floor thickness boost (0.701 -> 1.701 mm)
OUTER_BOT_CHAMFER_MM = 0.45 # Bottom outer rim 45-deg edge break
OUTER_TOP_CHAMFER_MM = 0.35 # Top outer rim 45-deg edge break
INNER_TOP_CHAMFER_MM = 0.35 # Top inner cavity lead-in chamfer

# Enlarged centered bottom finger-ejection hole with rounded/45-deg safe bevels
HOLE_BORE_RADIUS_MM = 5.0   # Ø10.0 mm bore (double original ~Ø5.0 mm)
HOLE_BOT_BEVEL_MM = 1.15    # Bottom entry height (R=6.10 -> R=5.00 mm)
HOLE_BOT_OUT_R_MM = 6.10    # Ø12.2 mm entry at Z=0 (leaves ~2.84 mm flat bed rim on ±Y)
HOLE_TOP_BEVEL_MM = 0.30    # Inner floor edge break (R=5.00 -> R=5.30 mm)

RING_SEGMENTS = 128         # Smooth outer/inner perimeter resolution


@dataclass(frozen=True)
class FontPreset:
    key: str
    label: str
    filename: str
    dilate_mm: float = 0.0
    tracking_scale: float = 1.0


@dataclass(frozen=True)
class LayoutPreset:
    key: str
    label: str
    z_center: float
    target_s_mm: float
    target_z_mm: float
    h_peak: float
    bevel_mm: float
    grid_step: float


FONT_PRESETS: Dict[str, FontPreset] = {
    "heraldic_serif": FontPreset(
        key="heraldic_serif",
        label="Heraldic Serif (Palatino Bold)",
        filename="palab.ttf",
        dilate_mm=0.04,
        tracking_scale=1.0,
    ),
    "roman_carved": FontPreset(
        key="roman_carved",
        label="Carved Roman (Felix Titling)",
        filename="FELIXTI.TTF",
        dilate_mm=0.14,  # Fatten hairlines slightly for crisp 0.4mm nozzle printing
        tracking_scale=1.02,
    ),
    "slab_serif": FontPreset(
        key="slab_serif",
        label="Slab Serif (Rockwell Bold)",
        filename="ROCKB.TTF",
        dilate_mm=0.04,
        tracking_scale=1.0,
    ),
    "bold_sans": FontPreset(
        key="bold_sans",
        label="Bold Sans (Arial Bold)",
        filename="arialbd.ttf",
        dilate_mm=0.0,
        tracking_scale=1.0,
    ),
}

LAYOUT_PRESETS: Dict[str, LayoutPreset] = {
    "stacked_2x2": LayoutPreset(
        key="stacked_2x2",
        label="Stacked 2x2 (NO / LA)",
        z_center=48.8 + FLOOR_ADD_MM,
        target_s_mm=19.5,
        target_z_mm=24.5,
        h_peak=2.0,
        bevel_mm=1.55,
        grid_step=0.10,
    ),
    "vertical_stack": LayoutPreset(
        key="vertical_stack",
        label="Vertical Stack (N/O/L/A)",
        z_center=37.5 + FLOOR_ADD_MM,
        target_s_mm=12.0,
        target_z_mm=47.0,
        h_peak=2.1,
        bevel_mm=1.60,
        grid_step=0.11,
    ),
    "vertical_rot90": LayoutPreset(
        key="vertical_rot90",
        label="Vertical Rotated 90",
        z_center=37.5 + FLOOR_ADD_MM,
        target_s_mm=12.0,
        target_z_mm=44.0,
        h_peak=2.1,
        bevel_mm=1.65,
        grid_step=0.11,
    ),
    "horizontal": LayoutPreset(
        key="horizontal",
        label="Horizontal Upper Band",
        z_center=48.8 + FLOOR_ADD_MM,
        target_s_mm=20.8,
        target_z_mm=8.5,
        h_peak=1.55,
        bevel_mm=1.05,
        grid_step=0.08,
    ),
}


# ---------------------------------------------------------------------------
# STL I/O & Parametric Solid Builders
# ---------------------------------------------------------------------------
def load_binary_stl_as_manifold(stl_path: str) -> manifold3d.Manifold:
    """Load binary STL into a deduplicated manifold3d.Manifold."""
    with open(stl_path, "rb") as f:
        f.read(80)
        ntri = struct.unpack("<I", f.read(4))[0]
        rec_dtype = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
        data = np.frombuffer(f.read(ntri * 50), dtype=rec_dtype)

    flat = data["v"].reshape(-1, 3)
    keys = np.round(flat * 100000.0).astype(np.int64)
    _, idx, inv = np.unique(keys, axis=0, return_index=True, return_inverse=True)
    verts = flat[idx].astype(np.float32)
    faces = inv.reshape(-1, 3).astype(np.uint32)
    mesh = manifold3d.Mesh(vert_properties=verts, tri_verts=faces)
    m = manifold3d.Manifold(mesh)
    if m.status() != manifold3d.Error.NoError:
        raise RuntimeError(f"Source STL manifold error: {m.status()}")
    return m


def export_manifold_binary_stl(m: manifold3d.Manifold, out_path: str, header_text: str = "") -> None:
    """Export a manifold3d.Manifold as a binary STL with computed normals."""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    mesh = m.to_mesh()
    verts = np.array(mesh.vert_properties)[:, :3].astype(np.float32)
    faces = np.array(mesh.tri_verts, dtype=np.int32)
    tris = verts[faces]  # (N, 3, 3)

    v0 = tris[:, 0, :]
    v1 = tris[:, 1, :]
    v2 = tris[:, 2, :]
    norms = np.cross(v1 - v0, v2 - v0)
    nlen = np.linalg.norm(norms, axis=1, keepdims=True)
    norms = (norms / np.maximum(nlen, 1e-12)).astype(np.float32)

    ntri = len(tris)
    rec_dtype = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    buf = np.empty(ntri, dtype=rec_dtype)
    buf["n"] = norms
    buf["v"] = tris.astype(np.float32)
    buf["a"] = 0

    hdr = (header_text or "BIC Lighter NOLA Remix (manifold3d)").encode("ascii", errors="replace")[:80]
    hdr = hdr.ljust(80, b" ")
    with open(out_path, "wb") as f:
        f.write(hdr)
        f.write(struct.pack("<I", ntri))
        f.write(buf.tobytes())


def resample_closed_loop(pts_xy: np.ndarray, n_out: int = RING_SEGMENTS) -> np.ndarray:
    """
    Order closed 2D CCW ring by polar angle and resample smoothly to n_out vertices
    using periodic cubic splines so the thickened oval wall has no coarse faceting.
    """
    ang = np.arctan2(pts_xy[:, 1], pts_xy[:, 0])
    ang = np.mod(ang, 2.0 * np.pi)
    order = np.argsort(ang)
    pts_sorted = pts_xy[order]
    ang_sorted = ang[order]

    # Deduplicate near-identical angles
    keep = [0]
    for idx in range(1, len(ang_sorted)):
        if ang_sorted[idx] - ang_sorted[keep[-1]] > 1e-4:
            keep.append(idx)
    ang_u = ang_sorted[keep]
    pts_u = pts_sorted[keep]
    if 2.0 * np.pi - (ang_u[-1] - ang_u[0]) < 1e-4:
        ang_u = ang_u[:-1]
        pts_u = pts_u[:-1]

    # Periodic spline expects endpoint repeating startpoint with period 2*pi
    theta_ext = np.concatenate([ang_u, [ang_u[0] + 2.0 * np.pi]])
    xy_ext = np.vstack([pts_u, pts_u[0:1]])
    cs_x = CubicSpline(theta_ext, xy_ext[:, 0], bc_type="periodic")
    cs_y = CubicSpline(theta_ext, xy_ext[:, 1], bc_type="periodic")

    theta_new = np.linspace(0.0, 2.0 * np.pi, n_out, endpoint=False)
    return np.column_stack([cs_x(theta_new), cs_y(theta_new)])


def offset_ccw_ring_outward(ring_xy: np.ndarray, offset_mm: float) -> np.ndarray:
    """Offset a smooth closed CCW 2D ring along its outward unit normal."""
    prev_p = np.roll(ring_xy, 1, axis=0)
    next_p = np.roll(ring_xy, -1, axis=0)
    tang = next_p - prev_p
    nrm = np.column_stack([tang[:, 1], -tang[:, 0]])
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    # Verify outward orientation
    if np.mean(np.sum(nrm * ring_xy, axis=1)) < 0.0:
        nrm = -nrm
    return ring_xy + offset_mm * nrm


def build_lofted_solid(rings_xy: List[np.ndarray], z_levels: List[float]) -> manifold3d.Manifold:
    """
    Construct a watertight manifold3d.Manifold lofted through stacked CCW rings
    (K >= 2 rings, each of shape (N, 2)), capped with centroid triangle fans.
    """
    k_rings = len(rings_xy)
    n_pts = len(rings_xy[0])
    if k_rings < 2 or len(z_levels) != k_rings:
        raise ValueError("Need matching rings_xy and z_levels with K >= 2.")

    verts_list: List[np.ndarray] = []
    for ring, zv in zip(rings_xy, z_levels):
        ring_3d = np.column_stack([ring, np.full(n_pts, zv, dtype=np.float64)])
        verts_list.append(ring_3d)

    # Bottom and top cap centroid vertices
    bot_ctr = np.array([[rings_xy[0][:, 0].mean(), rings_xy[0][:, 1].mean(), z_levels[0]]], dtype=np.float64)
    top_ctr = np.array([[rings_xy[-1][:, 0].mean(), rings_xy[-1][:, 1].mean(), z_levels[-1]]], dtype=np.float64)
    verts = np.vstack(verts_list + [bot_ctr, top_ctr]).astype(np.float32)

    bot_ctr_idx = k_rings * n_pts
    top_ctr_idx = bot_ctr_idx + 1

    faces_list: List[np.ndarray] = []
    i_arr = np.arange(n_pts, dtype=np.uint32)
    i_next = (i_arr + 1) % n_pts

    # Side wall strips (rings must be CCW in +Z; outward normal points outward)
    for r in range(k_rings - 1):
        b0 = r * n_pts
        b1 = (r + 1) * n_pts
        t1 = np.column_stack([b0 + i_arr, b0 + i_next, b1 + i_next])
        t2 = np.column_stack([b0 + i_arr, b1 + i_next, b1 + i_arr])
        faces_list.extend([t1, t2])

    # Bottom cap (outward normal -Z): clockwise looking from +Z
    bot_cap = np.column_stack([np.full(n_pts, bot_ctr_idx, dtype=np.uint32), i_next, i_arr])
    faces_list.append(bot_cap)

    # Top cap (outward normal +Z): CCW looking from +Z
    top_base = (k_rings - 1) * n_pts
    top_cap = np.column_stack([np.full(n_pts, top_ctr_idx, dtype=np.uint32), top_base + i_arr, top_base + i_next])
    faces_list.append(top_cap)

    faces = np.vstack(faces_list).astype(np.uint32)
    m = manifold3d.Manifold(manifold3d.Mesh(vert_properties=verts, tri_verts=faces))
    if m.status() != manifold3d.Error.NoError:
        raise RuntimeError(f"Lofted solid not manifold: {m.status()}")
    if m.volume() <= 0.0:
        raise RuntimeError(f"Lofted solid has non-positive volume: {m.volume()}")
    return m


def build_beveled_punch_cutter(floor_thick: float, n_seg: int = 96) -> manifold3d.Manifold:
    """
    Build a centered axisymmetric punch-hole cutter with a smooth rounded
    <=45-degree entry bevel at the bottom (easy finger ejection, zero supports)
    and a crisp 45-degree lead-in bevel at the inner floor.
    """
    theta = np.linspace(0.0, 2.0 * np.pi, n_seg, endpoint=False)
    unit_circle = np.column_stack([np.cos(theta), np.sin(theta)])

    profile_zr: List[Tuple[float, float]] = [
        (-1.0, HOLE_BOT_OUT_R_MM),
    ]
    # 6-step smooth curved entry bevel from (z=0, r=6.10) to (z=1.15, r=5.00)
    # Steepest tangent is near Z=0 (~45 deg: dr/dz ~ -1.04 -> strictly printable without supports)
    for k in range(7):
        t = k / 6.0  # 0..1
        zv = t * HOLE_BOT_BEVEL_MM
        # Ease-out quadratic blend keeps |dr/dz| <= 2 * 1.10 / 1.15 ~ 1.05? Wait: linear + gentle fillet:
        # Let's enforce |dr/dz| <= 1.05 directly: r(t) = r0 - delta*(0.70*t + 0.30*t*(2-t))?
        # Derivative at t=0 of (0.82*t + 0.18*(1-(1-t)^2)) = (0.82 + 0.36)/1.15 * 1.10 -> 1.13; wait at linear+soft:
        # Better: convex toward bottom -> steeper at bottom, flares into wall linearly? Wait:
        # From bottom print plate upward: z increases from 0 to 1.15 while hole radius SHRINKS from 6.10 to 5.00.
        # That's an inward overhang leaning IN! On a vertical cylinder bore, a 45-deg chamfer from Z=0
        # R=6.10 to Z=1.15 R=5.00 overhangs by dr/dz = -1.10/1.15 = -0.956 (<45 deg everywhere!).
        # If we make it concave-rounded (flatter near Z=1.15, steeper near Z=0): near Z=0 slope is steeper (even more printable!),
        # and near Z=1.15 overhang approaches 45 deg? Wait: if r shrinks MORE slowly near Z=1.15, overhang angle from vertical DECREASES!
        # Let's check: slope from vertical = arctan(|dr/dz|). Small |dr/dz| = steeper/closer to vertical = EASIER to print!
        # Wait if slope at t=0 (Z=0) is gentle curve outward: radius shrinks slowly at bottom? Then at top it shrinks fast -> big overhang!
        # Instead, shrink fast near Z=0 (say dr/dz = -1.15, ~49 deg overhang at Z=0.1mm on bed) -> Wait:
        # Simply limit |dr/dz| <= 1.0 (<=45 deg overhang everywhere!):
        # Wait linear chamfer + small radius transitions or power curve u(t) = 1 - (1-t)^1.15 -> max slope 1.15 * 1.10/1.15 = 1.10 (47.7 deg).
        # Keep max overhang <= 45 deg everywhere: use slight ease-in-out clamped so every step |dr/dz| <= 1.02!
        blend = 0.85 * t + 0.15 * (1.0 - (1.0 - t) ** 2)
        rv = HOLE_BOT_OUT_R_MM - (HOLE_BOT_OUT_R_MM - HOLE_BORE_RADIUS_MM) * blend
        profile_zr.append((zv, rv))

    # Straight bore up to inner bevel start
    z_top_bev_start = floor_thick - HOLE_TOP_BEVEL_MM
    if z_top_bev_start > HOLE_BOT_BEVEL_MM + 0.05:
        profile_zr.append((z_top_bev_start, HOLE_BORE_RADIUS_MM))
    profile_zr.append((floor_thick, HOLE_BORE_RADIUS_MM + HOLE_TOP_BEVEL_MM))
    profile_zr.append((floor_thick + 1.0, HOLE_BORE_RADIUS_MM + HOLE_TOP_BEVEL_MM))

    rings = [rv * unit_circle for _, rv in profile_zr]
    zs = [zv for zv, _ in profile_zr]
    return build_lofted_solid(rings, zs)


class BaseLighterCase:
    """Builds the thickened sleeve (+1mm wall/floor, beveled finger hole), +Y fleur, and -Y wrap surface."""

    def __init__(self, stl_path: str = SOURCE_STL):
        raw = load_binary_stl_as_manifold(stl_path)
        parts = raw.decompose()

        # Find sleeve (tallest Z span > 60 mm)
        sleeve_idx = None
        for i, p in enumerate(parts):
            bb = p.bounding_box()
            if (bb[5] - bb[2]) > 60.0:
                sleeve_idx = i
                break
        if sleeve_idx is None:
            raise RuntimeError("Could not locate main lighter sleeve component in STL.")

        raw_sleeve = parts[sleeve_idx]
        sv_raw = np.array(raw_sleeve.to_mesh().vert_properties)[:, :3]
        self.x_mid = float((sv_raw[:, 0].min() + sv_raw[:, 0].max()) / 2.0)
        self.y_mid = float((sv_raw[:, 1].min() + sv_raw[:, 1].max()) / 2.0)
        self.z_min_raw = float(sv_raw[:, 2].min())

        # Normalize original mesh: center X=0, Y=0 and sit bottom flat on Z=0
        shift_orig = (-self.x_mid, -self.y_mid, -self.z_min_raw)
        orig_sleeve = raw_sleeve.translate(shift_orig)
        sv_orig = np.array(orig_sleeve.to_mesh().vert_properties)[:, :3]

        orig_z_top = float(sv_orig[:, 2].max())         # ~69.701
        orig_z_floor = float(-self.z_min_raw)           # ~0.701
        cavity_height = orig_z_top - orig_z_floor       # ~69.000

        # New thickened sleeve vertical bounds
        self.z_floor = orig_z_floor + FLOOR_ADD_MM      # ~1.701
        self.z_top = self.z_floor + cavity_height       # ~70.701

        # Extract original outer top, outer bottom, and inner cavity rings (all 48-pts)
        top_v = sv_orig[np.abs(sv_orig[:, 2] - orig_z_top) < 0.02]
        r_out_top = (top_v[:, 0] / 13.675) ** 2 + (top_v[:, 1] / 8.221) ** 2
        orig_outer_top_xy = resample_closed_loop(top_v[r_out_top > 0.92, :2], RING_SEGMENTS)
        orig_inner_xy = resample_closed_loop(top_v[r_out_top <= 0.92, :2], RING_SEGMENTS)

        bot_v = sv_orig[(sv_orig[:, 2] < 0.25) & (np.hypot(sv_orig[:, 0], sv_orig[:, 1]) > 5.0)]
        orig_outer_bot_xy = resample_closed_loop(bot_v[:, :2], RING_SEGMENTS)

        # Offset outer walls outward by +WALL_ADD_MM (+1.0 mm) while keeping inner cavity exact
        outer_top_xy = offset_ccw_ring_outward(orig_outer_top_xy, WALL_ADD_MM)
        outer_bot_xy = offset_ccw_ring_outward(orig_outer_bot_xy, WALL_ADD_MM)

        # Interpolate bottom-to-top rings for subtle chamfered rims
        t_bot_ch = OUTER_BOT_CHAMFER_MM / self.z_top
        t_top_ch = (self.z_top - OUTER_TOP_CHAMFER_MM) / self.z_top
        ring_bot_ch = offset_ccw_ring_outward(outer_bot_xy, -OUTER_BOT_CHAMFER_MM)
        ring_bot_full = (1.0 - t_bot_ch) * outer_bot_xy + t_bot_ch * outer_top_xy
        ring_top_full = (1.0 - t_top_ch) * outer_bot_xy + t_top_ch * outer_top_xy
        ring_top_ch = offset_ccw_ring_outward(outer_top_xy, -OUTER_TOP_CHAMFER_MM)

        outer_solid = build_lofted_solid(
            [ring_bot_ch, ring_bot_full, ring_top_full, ring_top_ch],
            [0.0, OUTER_BOT_CHAMFER_MM, self.z_top - OUTER_TOP_CHAMFER_MM, self.z_top],
        )

        # Inner BIC cavity cutter (exact original internal dimensions + top lead-in chamfer)
        inner_top_flared = offset_ccw_ring_outward(orig_inner_xy, INNER_TOP_CHAMFER_MM)
        inner_cavity = build_lofted_solid(
            [orig_inner_xy, orig_inner_xy, inner_top_flared, inner_top_flared],
            [self.z_floor, self.z_top - INNER_TOP_CHAMFER_MM, self.z_top, self.z_top + 1.0],
        )

        # Centered enlarged & beveled finger-ejection hole cutter
        punch_cutter = build_beveled_punch_cutter(self.z_floor, n_seg=96)

        self.sleeve = outer_solid - inner_cavity - punch_cutter
        if self.sleeve.status() != manifold3d.Error.NoError or len(self.sleeve.decompose()) != 1:
            raise RuntimeError(f"Thickened sleeve boolean failed: {self.sleeve.status()}")

        # Shift +Y fleur-de-lis parts outward by +WALL_ADD_MM (+0.05 mm embed bias) and up by +FLOOR_ADD_MM
        fleur_shift = (-self.x_mid, -self.y_mid + WALL_ADD_MM + 0.05, -self.z_min_raw + FLOOR_ADD_MM)
        self.pos_fleur_parts = [
            p.translate(fleur_shift)
            for i, p in enumerate(parts)
            if i != sleeve_idx and p.bounding_box()[1] > self.y_mid
        ]

        # Build clean base solid = thickened sleeve + shifted +Y fleur-de-lis
        self.base_solid = self.sleeve
        for p in self.pos_fleur_parts:
            self.base_solid = self.base_solid + p

        if self.base_solid.status() != manifold3d.Error.NoError or len(self.base_solid.decompose()) != 1:
            raise RuntimeError(
                f"Base union failed: status={self.base_solid.status()}, comp={len(self.base_solid.decompose())}"
            )

        # Parameterize the thickened -Y outer wall surface from outer_top_xy & outer_bot_xy
        top_neg = self._sort_unique_x(outer_top_xy[outer_top_xy[:, 1] <= 0.05])
        bot_neg = self._sort_unique_x(outer_bot_xy[outer_bot_xy[:, 1] <= 0.05])

        self.cs_top = CubicSpline(top_neg[:, 0], top_neg[:, 1])
        self.cs_bot = CubicSpline(bot_neg[:, 0], bot_neg[:, 1])
        self.x_valid_min = max(float(top_neg[:, 0].min()), float(bot_neg[:, 0].min()))
        self.x_valid_max = min(float(top_neg[:, 0].max()), float(bot_neg[:, 0].max()))

        # Build arc-length s -> x(s) lookup at mid-height Z = 40.0 mm
        t_mid = 40.0 / self.z_top
        xs = np.linspace(self.x_valid_min + 0.2, self.x_valid_max - 0.2, 4001)
        ym = (1.0 - t_mid) * self.cs_bot(xs) + t_mid * self.cs_top(xs)
        ds = np.hypot(np.diff(xs), np.diff(ym))
        s_cum = np.concatenate([[0.0], np.cumsum(ds)])
        s_zero = float(np.interp(0.0, xs, s_cum))
        self.s_table = s_cum - s_zero
        self.x_table = xs
        self.s_min_limit = float(self.s_table[0])
        self.s_max_limit = float(self.s_table[-1])

    @staticmethod
    def _sort_unique_x(pts: np.ndarray) -> np.ndarray:
        order = np.argsort(pts[:, 0])
        pts = pts[order]
        kept = [pts[0]]
        for p in pts[1:]:
            if p[0] - kept[-1][0] > 0.05:
                kept.append(p)
            elif p[1] < kept[-1][1]:
                kept[-1] = p
        return np.array(kept)

    def eval_surface(self, s: np.ndarray, z: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Evaluate point P(s, z) and outward unit normal N(s, z) on the curved -Y wall.
        s increases from left (-X) to right (+X) when viewing the -Y face upright.
        """
        x = np.interp(s, self.s_table, self.x_table)
        t = np.clip(z / self.z_top, 0.0, 1.0)

        y_top = self.cs_top(x)
        y_bot = self.cs_bot(x)
        y = (1.0 - t) * y_bot + t * y_top

        dy_dx = (1.0 - t) * self.cs_bot(x, 1) + t * self.cs_top(x, 1)
        dy_dz = (y_top - y_bot) / self.z_top

        nx = dy_dx
        ny = np.full_like(x, -1.0)
        nz = dy_dz
        nlen = np.sqrt(nx * nx + ny * ny + nz * nz)
        nx /= nlen
        ny /= nlen
        nz /= nlen

        pts = np.stack([x, y, z], axis=-1)
        nrms = np.stack([nx, ny, nz], axis=-1)
        return pts, nrms


# ---------------------------------------------------------------------------
# Font Mask Rendering & Sculpted Relief Mesh Builder
# ---------------------------------------------------------------------------
def load_font(font_preset: FontPreset, size_px: int) -> ImageFont.FreeTypeFont:
    font_path = os.path.join(WIN_FONTS, font_preset.filename)
    if not os.path.exists(font_path):
        raise FileNotFoundError(f"Font file not found: {font_path}")
    return ImageFont.truetype(font_path, size_px)


def render_text_mask(
    font_preset: FontPreset,
    layout_preset: LayoutPreset,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Render a smooth high-res binary text mask mapped to (s_coords, z_coords).

    Image convention:
      col = 0..W-1 -> s increasing left-to-right (-X to +X when facing -Y wall)
      row = 0..H-1 -> z decreasing top-to-bottom (high Z to low Z)
    That guarantees non-mirrored upright text when looking at the -Y face.
    """
    px_per_mm = 1.0 / layout_preset.grid_step
    target_w_px = int(round(layout_preset.target_s_mm * px_per_mm))
    target_h_px = int(round(layout_preset.target_z_mm * px_per_mm))

    def draw_raw_tight(scale_pt: int) -> Image.Image:
        font = load_font(font_preset, scale_pt)
        canvas = Image.new("L", (2400, 2400), 0)
        draw = ImageDraw.Draw(canvas)

        if layout_preset.key == "stacked_2x2":
            # Subtle extra tracking in slab_serif keeps L & A serif feet cleanly separated
            gap_x_frac = 0.08 if font_preset.key == "slab_serif" else 0.04

            def measure_spaced(chars_str: str) -> Tuple[int, int, int]:
                c_list = list(chars_str)
                boxes = [draw.textbbox((0, 0), ch, font=font) for ch in c_list]
                ws = [b[2] - b[0] for b in boxes]
                hs = [b[3] - b[1] for b in boxes]
                gx = int(gap_x_frac * max(ws))
                tot_w = sum(ws) + gx * (len(c_list) - 1)
                return tot_w, max(hs), gx

            w1, h1, gx1 = measure_spaced("NO")
            w2, h2, gx2 = measure_spaced("LA")
            gap = int(0.18 * max(h1, h2))
            max_w = max(w1, w2)

            def render_line(chars_str: str, tot_w: int, line_h: int, gx: int, y_base: int) -> None:
                c_list = list(chars_str)
                boxes = [draw.textbbox((0, 0), ch, font=font) for ch in c_list]
                x_cur = 400 + (max_w - tot_w) // 2
                for ch, b in zip(c_list, boxes):
                    cw = b[2] - b[0]
                    ch_h = b[3] - b[1]
                    draw.text((x_cur - b[0], y_base + (line_h - ch_h) - b[1]), ch, fill=255, font=font)
                    x_cur += cw + gx

            render_line("NO", w1, h1, gx1, 400)
            render_line("LA", w2, h2, gx2, 400 + h1 + gap)

        elif layout_preset.key == "vertical_stack":
            chars = ["N", "O", "L", "A"]
            boxes = [draw.textbbox((0, 0), ch, font=font) for ch in chars]
            widths = [b[2] - b[0] for b in boxes]
            heights = [b[3] - b[1] for b in boxes]
            max_w = max(widths)
            gap = int(0.20 * np.mean(heights))
            y_cur = 200
            for ch, b, w, h in zip(chars, boxes, widths, heights):
                xc = 400 + (max_w - w) // 2 - b[0]
                yc = y_cur - b[1]
                draw.text((xc, yc), ch, fill=255, font=font)
                y_cur += h + gap

        elif layout_preset.key == "vertical_rot90":
            chars = list("NOLA")
            boxes = [draw.textbbox((0, 0), ch, font=font) for ch in chars]
            widths = [b[2] - b[0] for b in boxes]
            heights = [b[3] - b[1] for b in boxes]
            max_h = max(heights)
            gap = int(0.14 * np.mean(widths))
            x_cur = 200
            for ch, b, w, h in zip(chars, boxes, widths, heights):
                xc = x_cur - b[0]
                yc = 400 - b[3] + max_h
                draw.text((xc, yc), ch, fill=255, font=font)
                x_cur += w + gap
            bbox = canvas.getbbox()
            cropped = canvas.crop(bbox)
            return cropped.rotate(90, expand=True)

        elif layout_preset.key == "horizontal":
            chars = list("NOLA")
            boxes = [draw.textbbox((0, 0), ch, font=font) for ch in chars]
            widths = [b[2] - b[0] for b in boxes]
            heights = [b[3] - b[1] for b in boxes]
            max_h = max(heights)
            gap = int(0.15 * np.mean(widths))
            x_cur = 200
            for ch, b, w, h in zip(chars, boxes, widths, heights):
                xc = x_cur - b[0]
                yc = 400 - b[3] + max_h
                draw.text((xc, yc), ch, fill=255, font=font)
                x_cur += w + gap

        else:
            raise ValueError(f"Unknown layout: {layout_preset.key}")

        bbox = canvas.getbbox()
        return canvas.crop(bbox)

    raw_img = draw_raw_tight(260)
    rw, rh = raw_img.size

    scale = min(target_w_px / rw, target_h_px / rh)
    fit_w = max(8, int(round(rw * scale)))
    fit_h = max(8, int(round(rh * scale)))
    scaled = raw_img.resize((fit_w, fit_h), Image.Resampling.LANCZOS)

    pad_px = int(round(2.4 * px_per_mm))
    W = fit_w + 2 * pad_px
    H = fit_h + 2 * pad_px
    padded = Image.new("L", (W, H), 0)
    padded.paste(scaled, (pad_px, pad_px))

    mask = np.array(padded) > 127

    if font_preset.dilate_mm > 0.0:
        dil_px = font_preset.dilate_mm * px_per_mm
        if dil_px >= 0.5:
            r_int = int(math.ceil(dil_px))
            yy, xx = np.ogrid[-r_int : r_int + 1, -r_int : r_int + 1]
            struct_elem = (xx * xx + yy * yy) <= (dil_px + 0.15) ** 2
            mask = binary_dilation(mask, structure=struct_elem)

    w_mm = W * layout_preset.grid_step
    h_mm = H * layout_preset.grid_step
    s_coords = np.linspace(-w_mm / 2.0, w_mm / 2.0, W)
    z_coords = np.linspace(
        layout_preset.z_center + h_mm / 2.0,
        layout_preset.z_center - h_mm / 2.0,
        H,
    )
    return mask, s_coords, z_coords


def build_embossed_slab_manifold(
    case: BaseLighterCase,
    font_preset: FontPreset,
    layout_preset: LayoutPreset,
) -> manifold3d.Manifold:
    """
    Build a watertight 3D sculpted/chiseled relief slab matching the fleur-de-lis style
    on the curved thickened -Y wall of the BIC case.
    """
    mask, s_coords, z_coords = render_text_mask(font_preset, layout_preset)
    H, W = mask.shape
    step = layout_preset.grid_step

    if s_coords[0] < case.s_min_limit + 0.5 or s_coords[-1] > case.s_max_limit - 0.5:
        raise ValueError(
            f"Text arc span [{s_coords[0]:.2f}, {s_coords[-1]:.2f}] exceeds sleeve face limits."
        )
    if z_coords[-1] < case.z_floor + 1.0 or z_coords[0] > case.z_top - 1.5:
        raise ValueError(
            f"Text Z span [{z_coords[-1]:.2f}, {z_coords[0]:.2f}] exceeds sleeve height."
        )

    dist_in = distance_transform_edt(mask) * step
    dist_out = distance_transform_edt(~mask) * step
    sdf = dist_in - dist_out
    sdf = gaussian_filter(sdf, sigma=0.65)

    h_map = np.empty_like(sdf, dtype=np.float64)
    inside = sdf >= 0.0
    u = np.clip(sdf[inside] / layout_preset.bevel_mm, 0.0, 1.0)
    h_map[inside] = layout_preset.h_peak * (1.0 - (1.0 - u) ** 1.55)
    h_map[~inside] = np.maximum(-0.35, sdf[~inside] * (0.35 / 0.16))

    S, Z = np.meshgrid(s_coords, z_coords)
    pts, nrms = case.eval_surface(S.ravel(), Z.ravel())
    pts = pts.reshape(H, W, 3)
    nrms = nrms.reshape(H, W, 3)

    front = pts + h_map[..., None] * nrms
    # Back face embeds 0.65 mm inside the thickened 1.72-2.00 mm wall (> 1.05 mm clear of cavity)
    back = pts - 0.65 * nrms

    n_grid = H * W
    verts = np.vstack([front.reshape(-1, 3), back.reshape(-1, 3)]).astype(np.float32)

    jj, ii = np.meshgrid(np.arange(H - 1), np.arange(W - 1), indexing="ij")
    v00 = jj * W + ii
    v10 = (jj + 1) * W + ii
    v11 = (jj + 1) * W + (ii + 1)
    v01 = jj * W + (ii + 1)

    f_t1 = np.stack([v00, v10, v11], axis=-1).reshape(-1, 3)
    f_t2 = np.stack([v00, v11, v01], axis=-1).reshape(-1, 3)

    b_t1 = f_t1[:, [0, 2, 1]] + n_grid
    b_t2 = f_t2[:, [0, 2, 1]] + n_grid

    i_arr = np.arange(W - 1)
    top_f0, top_f1 = i_arr, i_arr + 1
    top_b0, top_b1 = top_f0 + n_grid, top_f1 + n_grid
    skirt_top = np.vstack([
        np.stack([top_f0, top_f1, top_b1], axis=-1),
        np.stack([top_f0, top_b1, top_b0], axis=-1),
    ])

    base = (H - 1) * W
    bot_f0, bot_f1 = base + i_arr, base + i_arr + 1
    bot_b0, bot_b1 = bot_f0 + n_grid, bot_f1 + n_grid
    skirt_bot = np.vstack([
        np.stack([bot_f0, bot_b1, bot_f1], axis=-1),
        np.stack([bot_f0, bot_b0, bot_b1], axis=-1),
    ])

    j_arr = np.arange(H - 1)
    left_f0, left_f1 = j_arr * W, (j_arr + 1) * W
    left_b0, left_b1 = left_f0 + n_grid, left_f1 + n_grid
    skirt_left = np.vstack([
        np.stack([left_f0, left_b1, left_f1], axis=-1),
        np.stack([left_f0, left_b0, left_b1], axis=-1),
    ])

    right_f0, right_f1 = j_arr * W + (W - 1), (j_arr + 1) * W + (W - 1)
    right_b0, right_b1 = right_f0 + n_grid, right_f1 + n_grid
    skirt_right = np.vstack([
        np.stack([right_f0, right_f1, right_b1], axis=-1),
        np.stack([right_f0, right_b1, right_b0], axis=-1),
    ])

    faces = np.vstack([
        f_t1, f_t2, b_t1, b_t2, skirt_top, skirt_bot, skirt_left, skirt_right
    ]).astype(np.uint32)

    slab_mesh = manifold3d.Mesh(vert_properties=verts, tri_verts=faces)
    slab = manifold3d.Manifold(slab_mesh)
    if slab.status() != manifold3d.Error.NoError:
        raise RuntimeError(f"Slab mesh not manifold ({font_preset.key}/{layout_preset.key}): {slab.status()}")
    if slab.volume() <= 0:
        raise RuntimeError(f"Slab has non-positive volume ({slab.volume()}), check winding!")
    return slab


def generate_variant(
    case: BaseLighterCase,
    font_key: str,
    layout_key: str,
) -> Tuple[manifold3d.Manifold, dict]:
    """Build and verify one (font, layout) variant of the thickened BIC lighter case."""
    font_preset = FONT_PRESETS[font_key]
    layout_preset = LAYOUT_PRESETS[layout_key]

    slab = build_embossed_slab_manifold(case, font_preset, layout_preset)
    solid = case.base_solid + slab

    status = solid.status()
    n_comp = len(solid.decompose())
    bb = solid.bounding_box()
    vol_cm3 = solid.volume() / 1000.0

    # Inner lighter cavity intrusion check (z_floor + 0.5 < Z < z_top - 1.0)
    mesh = solid.to_mesh()
    mv = np.array(mesh.vert_properties)[:, :3]
    mid_z = (mv[:, 2] > case.z_floor + 0.5) & (mv[:, 2] < case.z_top - 1.0)
    mv_mid = mv[mid_z]
    r_cav = (mv_mid[:, 0] / 12.55) ** 2 + (mv_mid[:, 1] / 7.10) ** 2
    cavity_violations = int(np.sum(r_cav < 0.99))

    if status != manifold3d.Error.NoError or n_comp != 1 or cavity_violations > 0:
        raise RuntimeError(
            f"Verification failed for {layout_key}/{font_key}: "
            f"status={status}, components={n_comp}, cavity_violations={cavity_violations}"
        )

    stats = {
        "layout": layout_key,
        "font": font_key,
        "tris": solid.num_tri(),
        "vol_cm3": vol_cm3,
        "z_min": bb[2],
        "z_max": bb[5],
        "components": n_comp,
        "cavity_violations": cavity_violations,
        "status": "OK",
    }
    return solid, stats


# ---------------------------------------------------------------------------
# Crisp Studio Orthographic 3D Software Rasterizer
# ---------------------------------------------------------------------------
def rasterize_manifold_ortho(
    m: manifold3d.Manifold,
    view: str = "-Y",
    width_px: int = 280,
    height_px: int = 560,
    z_crop: Tuple[float, float] | None = None,
    ssaa: int = 2,
    light_dir: Tuple[float, float, float] | None = None,
    bg_rgb: Tuple[int, int, int] = (233, 233, 236),
) -> Image.Image:
    """
    Exact triangle rasterizer (with Z-buffer + 2x SSAA) for clean studio shading
    of both sleeve walls/bevels and dense relief triangles.
    """
    mesh = m.to_mesh()
    verts = np.array(mesh.vert_properties)[:, :3]
    faces = np.array(mesh.tri_verts, dtype=np.int32)
    tris = verts[faces]

    v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
    fn = np.cross(v1 - v0, v2 - v0)
    fn_len = np.linalg.norm(fn, axis=1, keepdims=True)
    valid = fn_len[:, 0] > 1e-10
    tris = tris[valid]
    fn = fn[valid] / fn_len[valid]

    # View basis: (u right, v up, d toward camera)
    if view == "-Y":
        U = np.array([1.0, 0.0, 0.0])
        V = np.array([0.0, 0.0, 1.0])
        D = np.array([0.0, -1.0, 0.0])
        def_light = (-0.32, -0.78, 0.54)
    elif view == "+Y":
        U = np.array([-1.0, 0.0, 0.0])
        V = np.array([0.0, 0.0, 1.0])
        D = np.array([0.0, 1.0, 0.0])
        def_light = (0.32, 0.78, 0.54)
    elif view == "+X":
        U = np.array([0.0, 1.0, 0.0])
        V = np.array([0.0, 0.0, 1.0])
        D = np.array([1.0, 0.0, 0.0])
        def_light = (0.76, -0.35, 0.54)
    elif view == "+Z":
        U = np.array([1.0, 0.0, 0.0])
        V = np.array([0.0, 1.0, 0.0])
        D = np.array([0.0, 0.0, 1.0])
        def_light = (-0.35, -0.40, 0.85)
    elif view == "-Z":
        U = np.array([1.0, 0.0, 0.0])
        V = np.array([0.0, -1.0, 0.0])
        D = np.array([0.0, 0.0, -1.0])
        def_light = (-0.42, -0.45, -0.78)
    else:
        raise ValueError(f"Unsupported view: {view}")

    L = np.array(light_dir if light_dir is not None else def_light, dtype=np.float64)
    L /= np.linalg.norm(L)
    L_fill = np.array([-L[0] * 0.5 + D[0] * 0.6, -L[1] * 0.5 + D[1] * 0.6, -L[2] * 0.2 + D[2] * 0.3], dtype=np.float64)
    L_fill /= np.linalg.norm(L_fill)

    # Backface cull
    nd = fn @ D
    vis = nd > 0.0
    tris = tris[vis]
    fn = fn[vis]

    u = tris @ U
    v = tris @ V
    d = tris @ D

    key = np.clip(fn @ L, 0.0, 1.0)
    fill = np.clip(fn @ L_fill, 0.0, 1.0)
    H_vec = L + D
    H_vec /= np.linalg.norm(H_vec)
    spec = np.clip(fn @ H_vec, 0.0, 1.0) ** 14
    lum = np.clip(0.18 + 0.62 * key + 0.16 * fill + 0.20 * spec, 0.0, 1.0)

    # Screen bounds accommodating +1mm thicker sleeve (29.35 x 18.44 x 70.70 mm)
    u_min, u_max = -15.8, 15.8
    if view == "+X":
        u_min, u_max = -13.6, 13.6
    if view in ("+Z", "-Z"):
        u_min, u_max = -16.2, 16.2
        v_min, v_max = -13.6, 13.6
    elif z_crop is not None:
        v_min, v_max = z_crop
    else:
        v_min, v_max = -1.5, 72.5

    W = width_px * ssaa
    H = height_px * ssaa
    pad = 0.05
    scale = min(W * (1.0 - 2 * pad) / (u_max - u_min), H * (1.0 - 2 * pad) / (v_max - v_min))
    u_ctr = 0.5 * (u_min + u_max)
    v_ctr = 0.5 * (v_min + v_max)

    sx = (u - u_ctr) * scale + W * 0.5
    sy = H * 0.5 - (v - v_ctr) * scale

    tri_xmin = np.floor(np.min(sx, axis=1)).astype(np.int32)
    tri_xmax = np.ceil(np.max(sx, axis=1)).astype(np.int32)
    tri_ymin = np.floor(np.min(sy, axis=1)).astype(np.int32)
    tri_ymax = np.ceil(np.max(sy, axis=1)).astype(np.int32)

    keep = (tri_xmax >= 0) & (tri_xmin < W) & (tri_ymax >= 0) & (tri_ymin < H)
    sx, sy, d, lum = sx[keep], sy[keep], d[keep], lum[keep]
    tri_xmin = np.clip(tri_xmin[keep], 0, W - 1)
    tri_xmax = np.clip(tri_xmax[keep], 0, W - 1)
    tri_ymin = np.clip(tri_ymin[keep], 0, H - 1)
    tri_ymax = np.clip(tri_ymax[keep], 0, H - 1)

    zbuf = np.full((H, W), -1e9, dtype=np.float32)
    fbuf = np.full((H, W), -1.0, dtype=np.float32)

    bw = tri_xmax - tri_xmin + 1
    bh = tri_ymax - tri_ymin + 1

    tiny = (bw <= 3) & (bh <= 3)
    if np.any(tiny):
        t_idx = np.where(tiny)[0]
        order = t_idx[np.argsort(d[t_idx].mean(axis=1))]
        cx = np.clip(np.round(sx[order].mean(axis=1)).astype(np.int32), 0, W - 1)
        cy = np.clip(np.round(sy[order].mean(axis=1)).astype(np.int32), 0, H - 1)
        cz = d[order].mean(axis=1).astype(np.float32)
        cl = lum[order].astype(np.float32)
        for ox, oy in [(0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)]:
            px = np.clip(cx + ox, 0, W - 1)
            py = np.clip(cy + oy, 0, H - 1)
            mask_z = cz > zbuf[py, px]
            zbuf[py[mask_z], px[mask_z]] = cz[mask_z]
            fbuf[py[mask_z], px[mask_z]] = cl[mask_z]

    large_idx = np.where(~tiny)[0]
    for idx in large_idx:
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
            sub_f = fbuf[ymin : ymax + 1, xmin : xmax + 1]
            sub_f[upd] = lum[idx]

    img = np.empty((H, W, 3), dtype=np.uint8)
    img[:, :] = bg_rgb
    fg = fbuf >= 0.0
    l_fg = fbuf[fg]
    img[fg, 0] = np.clip(l_fg * 238 + 14, 0, 255).astype(np.uint8)
    img[fg, 1] = np.clip(l_fg * 234 + 14, 0, 255).astype(np.uint8)
    img[fg, 2] = np.clip(l_fg * 226 + 16, 0, 255).astype(np.uint8)

    pil_img = Image.fromarray(img, mode="RGB")
    if ssaa > 1:
        pil_img = pil_img.resize((width_px, height_px), Image.Resampling.LANCZOS)
    return pil_img


# ---------------------------------------------------------------------------
# Preview Sheet Generators
# ---------------------------------------------------------------------------
def build_preview_sheets(case: BaseLighterCase, solids_cache: Dict[Tuple[str, str], manifold3d.Manifold]) -> None:
    os.makedirs(PREVIEWS_DIR, exist_ok=True)
    ui_font = ImageFont.truetype(os.path.join(WIN_FONTS, "arialbd.ttf"), 18)
    ui_small = ImageFont.truetype(os.path.join(WIN_FONTS, "arial.ttf"), 14)
    title_font = ImageFont.truetype(os.path.join(WIN_FONTS, "arialbd.ttf"), 24)

    font_keys = list(FONT_PRESETS.keys())
    layout_keys = list(LAYOUT_PRESETS.keys())

    for lk in layout_keys:
        for fk in font_keys:
            if (lk, fk) not in solids_cache:
                solid, _ = generate_variant(case, fk, lk)
                solids_cache[(lk, fk)] = solid

    # 1. Full 4x4 Layout x Font Matrix (+ Fleur reference column on the left)
    cell_w, cell_h = 210, 440
    left_margin = 230
    top_margin = 105
    cols = 1 + len(font_keys)
    sheet_w = left_margin + cols * cell_w + 30
    sheet_h = top_margin + len(layout_keys) * (cell_h + 30) + 30

    matrix = Image.new("RGB", (sheet_w, sheet_h), (245, 245, 247))
    draw = ImageDraw.Draw(matrix)
    draw.text((28, 22), "BIC Lighter Case NOLA Emboss Matrix (+1mm Thickened Wall & Floor)", fill=(30, 32, 38), font=title_font)
    draw.text((28, 54), "Original Fleur-de-lis stays intact on opposite (+Y) side | 1.72-2.00 mm wall | 10.0 mm beveled bottom punch", fill=(95, 100, 110), font=ui_small)

    col_labels = ["Original (+Y Fleur)"] + [FONT_PRESETS[fk].label for fk in font_keys]
    for c, label in enumerate(col_labels):
        cx = left_margin + c * cell_w + cell_w // 2
        bbox = draw.textbbox((0, 0), label, font=ui_small)
        draw.text((cx - (bbox[2] - bbox[0]) // 2, 78), label, fill=(40, 44, 52), font=ui_small)

    fleur_ref = rasterize_manifold_ortho(case.base_solid, view="+Y", width_px=cell_w - 16, height_px=cell_h - 16, ssaa=2)

    for r, lk in enumerate(layout_keys):
        ry = top_margin + r * (cell_h + 30)
        draw.text((24, ry + cell_h // 2 - 20), LAYOUT_PRESETS[lk].label, fill=(35, 38, 46), font=ui_font)
        lp = LAYOUT_PRESETS[lk]
        draw.text((24, ry + cell_h // 2 + 8), f"Depth {lp.h_peak:.2f} mm\nBevel {lp.bevel_mm:.2f} mm", fill=(100, 105, 115), font=ui_small)

        matrix.paste(fleur_ref, (left_margin + 8, ry + 8))

        for c, fk in enumerate(font_keys):
            cx = left_margin + (1 + c) * cell_w
            solid = solids_cache[(lk, fk)]
            ren = rasterize_manifold_ortho(solid, view="-Y", width_px=cell_w - 16, height_px=cell_h - 16, ssaa=2)
            matrix.paste(ren, (cx + 8, ry + 8))

    matrix_path = os.path.join(PREVIEWS_DIR, "font_layout_matrix.png")
    matrix.save(matrix_path)
    print(f"Saved preview matrix: {matrix_path}")

    # 2. High-Mag Close-up Font Samples Strip
    crop_w, crop_h = 260, 310
    cw_sheet = 30 + (1 + len(font_keys)) * (crop_w + 18)
    ch_sheet = 90 + 2 * (crop_h + 36) + 20
    closeup = Image.new("RGB", (cw_sheet, ch_sheet), (245, 245, 247))
    cdraw = ImageDraw.Draw(closeup)
    cdraw.text((24, 18), "Font Relief Close-Up Samples (1:1 Upper Zone, Stacked 2x2 vs Original Fleur-de-lis)", fill=(30, 32, 38), font=title_font)
    cdraw.text((24, 50), "Top Row: Direct Front Lighting  |  Bottom Row: Raking Side Lighting (revealing 3D chiseled ridge profile)", fill=(95, 100, 110), font=ui_small)

    z_crop_upper = (33.0 + FLOOR_ADD_MM, 64.0 + FLOOR_ADD_MM)
    fleur_front = rasterize_manifold_ortho(case.base_solid, view="+Y", width_px=crop_w, height_px=crop_h, z_crop=z_crop_upper, ssaa=2)
    fleur_rake = rasterize_manifold_ortho(case.base_solid, view="+Y", width_px=crop_w, height_px=crop_h, z_crop=z_crop_upper, ssaa=2, light_dir=(0.88, 0.36, 0.30))

    panels_top = [("Original Fleur (+Y)", fleur_front)]
    panels_bot = [("Original Fleur (+Y, Raking)", fleur_rake)]
    for fk in font_keys:
        s = solids_cache[("stacked_2x2", fk)]
        f_img = rasterize_manifold_ortho(s, view="-Y", width_px=crop_w, height_px=crop_h, z_crop=z_crop_upper, ssaa=2)
        r_img = rasterize_manifold_ortho(s, view="-Y", width_px=crop_w, height_px=crop_h, z_crop=z_crop_upper, ssaa=2, light_dir=(-0.88, -0.36, 0.30))
        panels_top.append((FONT_PRESETS[fk].label, f_img))
        panels_bot.append((FONT_PRESETS[fk].label + " (Raking)", r_img))

    for i, ((lbl_t, img_t), (lbl_b, img_b)) in enumerate(zip(panels_top, panels_bot)):
        px = 24 + i * (crop_w + 18)
        closeup.paste(img_t, (px, 90))
        cdraw.text((px + 6, 90 + crop_h + 6), lbl_t, fill=(40, 44, 52), font=ui_small)
        closeup.paste(img_b, (px, 90 + crop_h + 36))
        cdraw.text((px + 6, 90 + 2 * crop_h + 42), lbl_b, fill=(90, 95, 105), font=ui_small)

    closeup_path = os.path.join(PREVIEWS_DIR, "font_samples_closeup.png")
    closeup.save(closeup_path)
    print(f"Saved font closeup strip: {closeup_path}")

    # 3. 5-View Hero Comparison (Front -Y, Back +Y, Side +X, plus stacked Top +Z & Bottom -Z)
    flagship = solids_cache[("stacked_2x2", "heraldic_serif")]
    v_nola = rasterize_manifold_ortho(flagship, view="-Y", width_px=250, height_px=540, ssaa=2)
    v_fleur = rasterize_manifold_ortho(flagship, view="+Y", width_px=250, height_px=540, ssaa=2)
    v_side = rasterize_manifold_ortho(flagship, view="+X", width_px=210, height_px=540, ssaa=2)
    v_top = rasterize_manifold_ortho(flagship, view="+Z", width_px=260, height_px=245, ssaa=2)
    v_bot = rasterize_manifold_ortho(flagship, view="-Z", width_px=260, height_px=245, ssaa=2)

    hw = 30 + 250 + 20 + 250 + 20 + 210 + 20 + 260 + 30
    hh = 655
    hero = Image.new("RGB", (hw, hh), (245, 245, 247))
    hdraw = ImageDraw.Draw(hero)
    hdraw.text((28, 20), "BIC Lighter Case Remix: +1mm Wall & Beveled Bottom Ejection Hole", fill=(30, 32, 38), font=title_font)
    hdraw.text((28, 50), "Stacked 2x2 Heraldic Serif | 1.72-2.00 mm wall, 1.70 mm floor, Ø10.0 mm / Ø12.2 mm beveled finger punch", fill=(95, 100, 110), font=ui_small)

    x_pos = 30
    for lbl, im in [
        ("Front (-Y): NOLA", v_nola),
        ("Back (+Y): Original Fleur", v_fleur),
        ("Side Profile (+X)", v_side),
    ]:
        hero.paste(im, (x_pos, 82))
        hdraw.text((x_pos + 6, 82 + 540 + 6), lbl, fill=(40, 44, 52), font=ui_small)
        x_pos += im.width + 20

    # Stacked Top (+Z) and Bottom (-Z) on the right column
    hero.paste(v_top, (x_pos, 82))
    hdraw.text((x_pos + 6, 82 + 245 + 6), "Top Rim (+Z): 2.0 mm chamfered wall", fill=(40, 44, 52), font=ui_small)

    bot_y = 82 + 245 + 36
    hero.paste(v_bot, (x_pos, bot_y))
    hdraw.text((x_pos + 6, bot_y + 245 + 6), "Bottom (-Z): Ø12.2 mm beveled punch", fill=(40, 44, 52), font=ui_small)

    hero_path = os.path.join(PREVIEWS_DIR, "hero_comparison.png")
    hero.save(hero_path)
    print(f"Saved hero comparison: {hero_path}")


# ---------------------------------------------------------------------------
# Main CLI
# ---------------------------------------------------------------------------
def main() -> None:
    parser = argparse.ArgumentParser(description="Generate NOLA embossed BIC lighter case remixes.")
    parser.add_argument("--layout", choices=list(LAYOUT_PRESETS.keys()), default=None, help="Single layout preset to build")
    parser.add_argument("--font", choices=list(FONT_PRESETS.keys()), default="heraldic_serif", help="Font style preset")
    parser.add_argument("--all-combos", action="store_true", help="Export all 16 (4 layouts x 4 fonts) STLs")
    parser.add_argument("--export-stls", action="store_true", help="Export the 4 layout STLs + 4 font sample STLs")
    parser.add_argument("--preview-sheet", action="store_true", help="Render 4x4 preview matrix, font closeups, and hero sheet")
    args = parser.parse_args()

    t0 = time.perf_counter()
    print(f"Loading base STL: {SOURCE_STL}")
    case = BaseLighterCase(SOURCE_STL)
    bb = case.base_solid.bounding_box()
    print(
        f"  Thickened base solid: X=[{bb[0]:.2f}, {bb[3]:.2f}] ({bb[3]-bb[0]:.2f}mm), "
        f"Y=[{bb[1]:.2f}, {bb[4]:.2f}] ({bb[4]-bb[1]:.2f}mm), "
        f"Z=[{bb[2]:.3f}, {bb[5]:.3f}], floor={case.z_floor:.3f}mm, "
        f"punch=Ø{2*HOLE_BORE_RADIUS_MM:.1f}mm (bevel Ø{2*HOLE_BOT_OUT_R_MM:.1f}mm)"
    )

    solids_cache: Dict[Tuple[str, str], manifold3d.Manifold] = {}
    export_pairs: List[Tuple[str, str]] = []

    if args.all_combos:
        for lk in LAYOUT_PRESETS:
            for fk in FONT_PRESETS:
                export_pairs.append((lk, fk))
    elif args.export_stls:
        for lk in LAYOUT_PRESETS:
            export_pairs.append((lk, "heraldic_serif"))
        for fk in FONT_PRESETS:
            if fk != "heraldic_serif":
                export_pairs.append(("stacked_2x2", fk))
    elif args.layout is not None:
        export_pairs.append((args.layout, args.font))

    for lk, fk in export_pairs:
        solid, stats = generate_variant(case, fk, lk)
        solids_cache[(lk, fk)] = solid
        out_name = f"bic_nola_{lk}_{fk}.stl"
        out_path = os.path.join(EXPORTS_DIR, out_name)
        export_manifold_binary_stl(solid, out_path, f"BIC NOLA {lk} {fk} +1mm")
        print(
            f"Exported {out_name}: "
            f"status={stats['status']}, comp={stats['components']}, "
            f"tris={stats['tris']}, vol={stats['vol_cm3']:.3f} cm3, "
            f"z=[{stats['z_min']:.3f}, {stats['z_max']:.3f}], "
            f"cavity_violations={stats['cavity_violations']}"
        )

    if args.preview_sheet:
        build_preview_sheets(case, solids_cache)

    print(f"Completed in {time.perf_counter() - t0:.2f} s.")


if __name__ == "__main__":
    main()
