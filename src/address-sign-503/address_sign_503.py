#!/usr/bin/env python3
"""
Parametric Castellar "503" Brick Address Sign Generator (4 Stylized Variations).

Generates four monolithic, support-free outdoor PETG variations sized for the
Elegoo Neptune 3 Max (420 x 420 mm bed), plus a canonical snap-in flush screw
plug cap (Qty: 3). Designed primarily for exterior masonry construction
adhesive with rear 45-deg-safe V-groove glue channels and 4.5 mm solid perimeter
borders, backed up by three reinforced counterbored Tapcon screw bosses spaced
on the 8.0 in (203.2 mm) US modular brick course module.

Requires Python 3.11+ with manifold3d and numpy (optional pillow/opencv only
as fallback for non-TrueType fonts without a `glyf` table).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import struct
import time
from dataclasses import asdict, dataclass
from typing import Dict, List, Tuple

import manifold3d
import numpy as np

# ---------------------------------------------------------------------------
# Paths & Canonical Physical Parameters (mm)
# ---------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT_DIR = os.path.join(HERE, "exports")
DEFAULT_FONT_PATH = os.path.join(
    os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "CASTELAR.TTF"
)

# Printer bed envelope (Elegoo Neptune 3 Max)
BED_X_MM = 420.0
BED_Y_MM = 420.0

# Typography & layout defaults
DEFAULT_TEXT = "503"
DEFAULT_DIGIT_HEIGHT_MM = 127.0  # 5.0 in bold mid-setback residential sizing
BEZIER_CHORD_TOL_MM = 0.008      # Analytic TTF quadratic Bezier max chord sagitta (mm)
FONT_RASTER_PX = 1200            # Fallback raster res only if font lacks a glyf table
CONTOUR_SIMPLIFY_MM = 0.08       # Fallback simplify tol only if font lacks a glyf table
STRUCTURAL_COUNTER_MIN_AREA_MM2 = 1800.0  # Keep '0' center open; fill small inline slits
INLINE_REINFORCE_OFFSET_MM = 0.30  # Thickens Castellar hairlines for V3 open cut-through
OUTLINE_RIM_WIDTH_MM = 1.20       # 3 perimeters @ 0.4 mm nozzle for V3 accent outline
OUTLINE_ACCENT_HEIGHT_MM = 1.80   # +1.8 mm (9 layers @ 0.20 mm) raised perimeter rim
DIGIT_SEAT_OVERLAP_MM = 3.5      # Embed digit bottoms into underline bar top (Y=0)

# Fastener & mounting boss defaults (3/16 in Tapcon / #10 / M5 masonry anchor)
DEFAULT_SCREW_DIA_MM = 5.2
DEFAULT_CBORE_DIA_MM = 10.4
DEFAULT_HOLE_SPACING_MM = 203.2  # Exact 8.0 in US modular brick course module
BOSS_OUTER_DIA_MM = 18.0         # Full-thickness solid reinforced collar
FLOOR_UNDER_HEAD_MM = 5.5        # Solid PETG thickness under screw head
ADHESIVE_KEEPOUT_R_MM = 11.0     # Keep rear V-grooves clear around each screw boss

# Rear masonry adhesive V-groove tooth pattern (Z = 0, brick contact face)
PERIMETER_GLUE_BORDER_MM = 4.5   # Solid flat border blocking adhesive squeeze-out
GROOVE_HALF_W_MM = 1.25          # 2.50 mm wide at Z = 0
GROOVE_DEPTH_MM = 1.50           # Slope = atan(1.25/1.50) = 39.8 deg (< 42 deg safe)
GROOVE_PITCH_MM = 7.5            # 45-deg diagonal spacing

# Flush snap-in screw plug cap (canonical Qty: 3)
PLUG_CORE_DIA_MM = 9.90          # 0.25 mm/side radial slip inside Ø10.4 mm cbore
PLUG_RIB_RADIAL_PROTRUSION_MM = 0.22  # 3x crush ribs @ 120 deg
PLUG_RIB_WIDTH_MM = 0.90
PLUG_HEIGHT_MM = 4.40
PLUG_CHAMFER_MM = 0.40

# Layer-matched bevel stepping (matches 0.20 mm print layer height for swap math)
LAYER_STEP_MM = 0.20
CHAMFER_STEP_MM = 0.10           # Smooth 0.10 mm chamfer stepping for crisp bevels

# PETG density & overhang audit threshold
PETG_SOLID_DENSITY_G_CM3 = 1.27
PETG_PRINT_FILL_FACTOR = 0.54    # Approx 4 walls + 5 top/bot + 25% gyroid infill factor
OVERHANG_MAX_DEG_FROM_VERT = 42.0
OVERHANG_NZ_LIMIT = -math.sin(math.radians(OVERHANG_MAX_DEG_FROM_VERT))

CIRCLE_SEGMENTS = 128
OFFSET_CIRCULAR_SEGMENTS = 128
manifold3d.set_circular_segments(CIRCLE_SEGMENTS)


@dataclass
class AuditMetrics:
    name: str
    stl_file: str
    variant_key: str
    qty_to_make: int
    watertight: bool
    status: str
    components: int
    dims_mm: List[float]
    bbox_min_mm: List[float]
    bbox_max_mm: List[float]
    fits_neptune3_max: bool
    volume_cm3: float
    solid_petg_g: float
    est_print_petg_g: float
    bed_contact_cm2: float
    overhang_gt42_cm2: float
    screw_bore_clearance_mm3: float | None
    screw_cbore_clearance_mm3: float | None
    min_floor_under_head_mm: float | None
    plug_core_wiggle_mm3: float | None
    swap_z_mm: float | None
    swap_layer_020: int | None
    notes: str


# ---------------------------------------------------------------------------
# STL Writer & Mesh Analysis Helpers
# ---------------------------------------------------------------------------
def write_binary_stl(manifold: manifold3d.Manifold, path: str, header: str = "") -> None:
    mesh = manifold.to_mesh()
    verts = np.asarray(mesh.vert_properties, dtype=np.float32)[:, :3]
    tris = np.asarray(mesh.tri_verts, dtype=np.int32)
    v0 = verts[tris[:, 0]]
    v1 = verts[tris[:, 1]]
    v2 = verts[tris[:, 2]]
    normals = np.cross(v1 - v0, v2 - v0)
    lengths = np.linalg.norm(normals, axis=1, keepdims=True)
    safe = np.where(lengths > 1e-12, lengths, 1.0)
    normals = (normals / safe).astype(np.float32)

    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    rec_dtype = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    records = np.empty(len(tris), dtype=rec_dtype)
    records["n"] = normals
    records["v"][:, 0, :] = v0
    records["v"][:, 1, :] = v1
    records["v"][:, 2, :] = v2
    records["a"] = 0

    hdr_bytes = header.encode("ascii", errors="ignore")[:80].ljust(80, b" ")
    with open(path, "wb") as f:
        f.write(hdr_bytes)
        f.write(struct.pack("<I", len(tris)))
        f.write(records.tobytes())


def measure_bed_and_overhangs(manifold: manifold3d.Manifold) -> Tuple[float, float]:
    """Return (bed_contact_cm2 at Z<=0.05, unintended overhang_cm2 with nz < limit)."""
    mesh = manifold.to_mesh()
    verts = np.asarray(mesh.vert_properties, dtype=np.float64)[:, :3]
    tris = np.asarray(mesh.tri_verts, dtype=np.int32)
    v0 = verts[tris[:, 0]]
    v1 = verts[tris[:, 1]]
    v2 = verts[tris[:, 2]]
    cross = np.cross(v1 - v0, v2 - v0)
    twice_area = np.linalg.norm(cross, axis=1)
    area_mm2 = 0.5 * twice_area
    valid = twice_area > 1e-10
    nz = np.zeros_like(twice_area)
    nz[valid] = cross[valid, 2] / twice_area[valid]
    z_max = np.maximum(np.maximum(v0[:, 2], v1[:, 2]), v2[:, 2])

    bed_mask = valid & (z_max <= 0.05) & (nz < -0.95)
    ov_mask = valid & (z_max > 0.05) & (nz < OVERHANG_NZ_LIMIT)
    return float(area_mm2[bed_mask].sum() / 100.0), float(area_mm2[ov_mask].sum() / 100.0)


def bbox_of(m: manifold3d.Manifold) -> Tuple[Tuple[float, float, float], Tuple[float, float, float]]:
    bb = m.bounding_box()
    return (bb[0], bb[1], bb[2]), (bb[3], bb[4], bb[5])


def ensure_on_z0(m: manifold3d.Manifold) -> manifold3d.Manifold:
    mn, _ = bbox_of(m)
    if abs(mn[2]) > 1e-6:
        m = m.translate([0.0, 0.0, -mn[2]])
    return m


# ---------------------------------------------------------------------------
# Analytic TrueType Bezier Contour Extraction & Stepped Chamfer Builders
# ---------------------------------------------------------------------------
def _poly_signed_area(pts: List[Tuple[float, float]]) -> float:
    s = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        s += x0 * y1 - x1 * y0
    return 0.5 * s


def _point_in_poly(pt: Tuple[float, float], poly: List[Tuple[float, float]]) -> bool:
    px, py = pt
    inside = False
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        if (y0 > py) != (y1 > py):
            x_int = x0 + (py - y0) * (x1 - x0) / (y1 - y0)
            if px < x_int:
                inside = not inside
    return inside


def _parse_ttf_tables(data: bytes) -> Dict[str, Tuple[int, int]]:
    _, num_tables = struct.unpack(">IH", data[:6])
    tables: Dict[str, Tuple[int, int]] = {}
    for i in range(num_tables):
        off = 12 + i * 16
        tag = data[off : off + 4].decode("ascii", errors="ignore")
        _, toff, tlen = struct.unpack(">III", data[off + 4 : off + 16])
        tables[tag] = (toff, tlen)
    return tables


def _parse_ttf_cmap(data: bytes, off: int) -> Dict[int, int]:
    _, nsub = struct.unpack(">HH", data[off : off + 4])
    sub_off = None
    for i in range(nsub):
        pid, eid, rel = struct.unpack(">HHI", data[off + 4 + i * 8 : off + 12 + i * 8])
        if (pid == 3 and eid in (1, 10)) or pid == 0:
            sub_off = off + rel
            break
    if sub_off is None:
        raise ValueError("No Unicode cmap subtable found")
    fmt, = struct.unpack(">H", data[sub_off : sub_off + 2])
    if fmt != 4:
        raise ValueError(f"Unsupported cmap format {fmt}")
    _, _, seg_x2 = struct.unpack(">HHH", data[sub_off + 2 : sub_off + 8])
    seg_n = seg_x2 // 2
    end_off = sub_off + 14
    start_off = end_off + 2 * seg_n + 2
    delta_off = start_off + 2 * seg_n
    range_off = delta_off + 2 * seg_n
    cmap: Dict[int, int] = {}
    for i in range(seg_n):
        ec, = struct.unpack(">H", data[end_off + 2 * i : end_off + 2 * i + 2])
        sc, = struct.unpack(">H", data[start_off + 2 * i : start_off + 2 * i + 2])
        id_delta, = struct.unpack(">h", data[delta_off + 2 * i : delta_off + 2 * i + 2])
        ro, = struct.unpack(">H", data[range_off + 2 * i : range_off + 2 * i + 2])
        if sc == 0xFFFF:
            break
        for c in range(sc, ec + 1):
            if ro == 0:
                gid = (c + id_delta) & 0xFFFF
            else:
                addr = range_off + 2 * i + ro + 2 * (c - sc)
                gid, = struct.unpack(">H", data[addr : addr + 2])
                if gid != 0:
                    gid = (gid + id_delta) & 0xFFFF
            if gid != 0:
                cmap[c] = gid
    return cmap


def _parse_ttf_kern(data: bytes, off: int) -> Dict[Tuple[int, int], int]:
    pairs: Dict[Tuple[int, int], int] = {}
    _, ntab = struct.unpack(">HH", data[off : off + 4])
    p = off + 4
    for _ in range(ntab):
        _, sub_len, cov = struct.unpack(">HHH", data[p : p + 6])
        fmt = cov >> 8
        if fmt == 0 and (cov & 1):
            npairs, = struct.unpack(">H", data[p + 6 : p + 8])
            q = p + 14
            for _ in range(npairs):
                lg, rg, val = struct.unpack(">HHh", data[q : q + 6])
                pairs[(lg, rg)] = val
                q += 6
        p += sub_len
    return pairs


def _get_ttf_advance(data: bytes, hhea_off: int, hmtx_off: int, gid: int) -> int:
    n_metrics, = struct.unpack(">H", data[hhea_off + 34 : hhea_off + 36])
    if gid < n_metrics:
        adv, = struct.unpack(">H", data[hmtx_off + 4 * gid : hmtx_off + 4 * gid + 2])
    else:
        adv, = struct.unpack(">H", data[hmtx_off + 4 * (n_metrics - 1) : hmtx_off + 4 * (n_metrics - 1) + 2])
    return adv


def _get_ttf_glyph_contours(
    data: bytes, loca_off: int, glyf_off: int, loca_fmt: int, gid: int
) -> List[List[Tuple[float, float, bool]]]:
    if loca_fmt == 0:
        g0, g1 = struct.unpack(">HH", data[loca_off + 2 * gid : loca_off + 2 * gid + 4])
        g0 *= 2
        g1 *= 2
    else:
        g0, g1 = struct.unpack(">II", data[loca_off + 4 * gid : loca_off + 4 * gid + 8])
    if g0 == g1:
        return []
    p = glyf_off + g0
    n_cont, _, _, _, _ = struct.unpack(">hhhhh", data[p : p + 10])
    if n_cont < 0:
        raise ValueError(f"Composite glyph gid={gid} requires raster fallback")
    p += 10
    ends = struct.unpack(f">{n_cont}H", data[p : p + 2 * n_cont])
    p += 2 * n_cont
    ins_len, = struct.unpack(">H", data[p : p + 2])
    p += 2 + ins_len
    n_pts = ends[-1] + 1
    flags: List[int] = []
    while len(flags) < n_pts:
        fl = data[p]
        p += 1
        flags.append(fl)
        if fl & 8:
            rep = data[p]
            p += 1
            flags.extend([fl] * rep)
    xs: List[int] = []
    x = 0
    for fl in flags:
        if fl & 2:
            dx = data[p]
            p += 1
            x += dx if (fl & 16) else -dx
        elif not (fl & 16):
            dx, = struct.unpack(">h", data[p : p + 2])
            p += 2
            x += dx
        xs.append(x)
    ys: List[int] = []
    y = 0
    for fl in flags:
        if fl & 4:
            dy = data[p]
            p += 1
            y += dy if (fl & 32) else -dy
        elif not (fl & 32):
            dy, = struct.unpack(">h", data[p : p + 2])
            p += 2
            y += dy
        ys.append(y)
    contours: List[List[Tuple[float, float, bool]]] = []
    s = 0
    for e in ends:
        contours.append([(float(xs[i]), float(ys[i]), bool(flags[i] & 1)) for i in range(s, e + 1)])
        s = e + 1
    return contours


def _subdivide_quad_contour(
    pts: List[Tuple[float, float, bool]], tol_fu: float
) -> List[Tuple[float, float]]:
    """Expand implied on-curve midpoints and adaptively sample TrueType quadratic Beziers."""
    n = len(pts)
    if n < 2:
        return []
    expanded: List[Tuple[float, float, bool]] = []
    for i in range(n):
        x0, y0, on0 = pts[i]
        x1, y1, on1 = pts[(i + 1) % n]
        expanded.append((x0, y0, on0))
        if (not on0) and (not on1):
            expanded.append((0.5 * (x0 + x1), 0.5 * (y0 + y1), True))
    start_idx = next((i for i, p in enumerate(expanded) if p[2]), None)
    if start_idx is None:
        return []
    expanded = expanded[start_idx:] + expanded[:start_idx]

    out: List[Tuple[float, float]] = []
    m = len(expanded)
    i = 0
    while i < m:
        ax, ay, _ = expanded[i]
        nx, ny, non = expanded[(i + 1) % m]
        if non:
            out.append((ax, ay))
            i += 1
        else:
            bx, by, _ = expanded[(i + 2) % m]
            mx, my = 0.5 * (ax + bx), 0.5 * (ay + by)
            d = math.hypot(nx - mx, ny - my)
            steps = max(4, min(64, int(math.ceil(math.sqrt(max(d, 1e-9) / (4.0 * tol_fu))))))
            for k in range(steps):
                t = k / float(steps)
                u = 1.0 - t
                px = u * u * ax + 2.0 * u * t * nx + t * t * bx
                py = u * u * ay + 2.0 * u * t * ny + t * t * by
                out.append((px, py))
            i += 2
    return out


def _extract_ttf_bezier_contours(
    text: str, font_path: str, digit_height_mm: float
) -> Tuple[List[List[Tuple[float, float]]], List[List[Tuple[float, float]]]]:
    """
    Extract exact analytic TrueType vector contours scaled to digit_height_mm,
    returning (all_polys_mm, solid_polys_mm) centered on X=0 with bottom at Y=0.
    """
    with open(font_path, "rb") as f:
        data = f.read()
    tables = _parse_ttf_tables(data)
    if "glyf" not in tables or "loca" not in tables or "cmap" not in tables:
        raise ValueError("Font missing TrueType glyf/loca/cmap tables")

    cmap = _parse_ttf_cmap(data, tables["cmap"][0])
    head_off = tables["head"][0]
    upm, = struct.unpack(">H", data[head_off + 18 : head_off + 20])
    loca_fmt, = struct.unpack(">h", data[head_off + 50 : head_off + 52])
    hhea_off = tables["hhea"][0]
    hmtx_off = tables["hmtx"][0]
    loca_off = tables["loca"][0]
    glyf_off = tables["glyf"][0]
    kern = _parse_ttf_kern(data, tables["kern"][0]) if "kern" in tables else {}

    # Preliminary pass to compute exact font-unit height for chord tolerance scaling
    raw_glyph_contours: List[Tuple[float, List[List[Tuple[float, float, bool]]]]] = []
    pen_x = 0.0
    prev_gid = None
    ymin_fu = float("inf")
    ymax_fu = float("-inf")
    for ch in text:
        gid = cmap.get(ord(ch))
        if gid is None:
            raise ValueError(f"Character '{ch}' missing from font cmap")
        if prev_gid is not None:
            pen_x += float(kern.get((prev_gid, gid), 0))
        conts = _get_ttf_glyph_contours(data, loca_off, glyf_off, loca_fmt, gid)
        raw_glyph_contours.append((pen_x, conts))
        for c in conts:
            for _, y, _ in c:
                if y < ymin_fu:
                    ymin_fu = y
                if y > ymax_fu:
                    ymax_fu = y
        pen_x += float(_get_ttf_advance(data, hhea_off, hmtx_off, gid))
        prev_gid = gid

    raw_h_fu = max(ymax_fu - ymin_fu, 1.0)
    approx_scale = digit_height_mm / raw_h_fu
    tol_fu = max(0.05, BEZIER_CHORD_TOL_MM / approx_scale)

    # Exact adaptive Bezier evaluation in font units
    all_fu: List[List[Tuple[float, float]]] = []
    min_x = float("inf")
    max_x = float("-inf")
    min_y = float("inf")
    max_y = float("-inf")
    for gx, conts in raw_glyph_contours:
        for c in conts:
            poly = [(px + gx, py) for px, py in _subdivide_quad_contour(c, tol_fu)]
            if len(poly) < 3:
                continue
            for px, py in poly:
                if px < min_x: min_x = px
                if px > max_x: max_x = px
                if py < min_y: min_y = py
                if py > max_y: max_y = py
            all_fu.append(poly)

    scale = digit_height_mm / max(max_y - min_y, 1e-6)
    xc = 0.5 * (min_x + max_x)
    all_polys = [
        [((px - xc) * scale, (py - min_y) * scale) for px, py in poly]
        for poly in all_fu
    ]

    # Classify containment depth via ray-casting (winding-independent)
    areas = [abs(_poly_signed_area(p)) for p in all_polys]
    # Keep only meaningful contours (> 1.0 mm2)
    filtered = [(p, a) for p, a in zip(all_polys, areas) if a >= 1.0]
    all_polys = [p for p, _ in filtered]
    areas = [a for _, a in filtered]
    solid_polys: List[List[Tuple[float, float]]] = []
    for i, poly in enumerate(all_polys):
        # Use polygon vertex with slight inward test or first point slightly perturbed
        test_pt = poly[0]
        depth = 0
        for j, other in enumerate(all_polys):
            if i == j or areas[j] <= areas[i]:
                continue
            if _point_in_poly(test_pt, other):
                depth += 1
        if (depth % 2 == 0) or (areas[i] >= STRUCTURAL_COUNTER_MIN_AREA_MM2):
            solid_polys.append(poly)

    print(
        f"[font] analytic TTF Bezier ({upm} UPM, tol={BEZIER_CHORD_TOL_MM:.3f} mm): "
        f"{len(all_polys)} contours, verts={[len(p) for p in all_polys]}"
    )
    return all_polys, solid_polys


def _extract_raster_fallback_contours(
    text: str, font_path: str, digit_height_mm: float
) -> Tuple[List[List[Tuple[float, float]]], List[List[Tuple[float, float]]]]:
    """Fallback for composite glyphs or non-glyf fonts (requires pillow + opencv)."""
    import cv2
    from PIL import Image, ImageDraw, ImageFont

    font = ImageFont.truetype(font_path, FONT_RASTER_PX)
    bbox = font.getbbox(text)
    raw_w = bbox[2] - bbox[0]
    raw_h = bbox[3] - bbox[1]
    pad = 80
    img = Image.new("L", (raw_w + 2 * pad, raw_h + 2 * pad), 0)
    ImageDraw.Draw(img).text((pad - bbox[0], pad - bbox[1]), text, fill=255, font=font)
    _, bw = cv2.threshold(np.array(img), 127, 255, cv2.THRESH_BINARY)
    contours, hier = cv2.findContours(bw, cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)
    scale = digit_height_mm / float(raw_h)
    eps_px = max(0.35, CONTOUR_SIMPLIFY_MM / scale)
    x_center_px = pad + raw_w * 0.5
    y_base_px = pad + raw_h
    all_polys: List[List[Tuple[float, float]]] = []
    solid_polys: List[List[Tuple[float, float]]] = []
    for idx, cnt in enumerate(contours):
        parent = int(hier[0][idx][3])
        area_mm2 = cv2.contourArea(cnt) * scale * scale
        if area_mm2 < 1.0:
            continue
        approx = cv2.approxPolyDP(cnt, eps_px, True).reshape(-1, 2)
        if len(approx) < 3:
            continue
        pts = [
            (float((p[0] - x_center_px) * scale), float((y_base_px - p[1]) * scale))
            for p in approx
        ]
        all_polys.append(pts)
        if parent == -1 or (parent >= 0 and area_mm2 >= STRUCTURAL_COUNTER_MIN_AREA_MM2):
            solid_polys.append(pts)
    return all_polys, solid_polys


def extract_castellar_profiles(
    text: str,
    font_path: str,
    digit_height_mm: float,
) -> Dict[str, object]:
    """
    Extract exact analytic TrueType Bezier contours from CASTELAR.TTF and build
    clean EvenOdd manifold3d CrossSections scaled to digit_height_mm with baseline
    at Y = 0.0 (seated later) and horizontally centered on X = 0.0.
    """
    if not os.path.exists(font_path):
        raise FileNotFoundError(f"Font not found: {font_path}")

    try:
        all_polys, solid_polys = _extract_ttf_bezier_contours(text, font_path, digit_height_mm)
    except Exception as exc:
        print(f"[font] analytic TTF fallback triggered: {exc}")
        all_polys, solid_polys = _extract_raster_fallback_contours(text, font_path, digit_height_mm)

    solid_cs = manifold3d.CrossSection(solid_polys, manifold3d.FillRule.EvenOdd)
    inline_cs = manifold3d.CrossSection(all_polys, manifold3d.FillRule.EvenOdd)

    # Bottom 4 mm X contact runs (computed analytically from unseated solid_cs)
    sbb = solid_cs.bounds()
    strip = make_poly_cs([
        (sbb[0] - 5.0, -0.5),
        (sbb[2] + 5.0, -0.5),
        (sbb[2] + 5.0, 4.0),
        (sbb[0] - 5.0, 4.0),
    ])
    bot_slice = solid_cs ^ strip
    outer_runs_x = sorted(
        [(float(min(p[0] for p in poly)), float(max(p[0] for p in poly))) for poly in bot_slice.to_polygons() if len(poly) >= 3]
    )

    inline_reinforced_cs = inline_cs.offset(
        INLINE_REINFORCE_OFFSET_MM,
        manifold3d.JoinType.Round,
        circular_segments=OFFSET_CIRCULAR_SEGMENTS,
    )
    inline_cutouts_cs = solid_cs - inline_cs

    # Curve smoothness diagnostic on the longest contour (outer '0' loop for "503")
    longest = max(all_polys, key=len)
    smooth_turns: List[float] = []
    for i in range(len(longest)):
        a = longest[i - 1]
        b = longest[i]
        c = longest[(i + 1) % len(longest)]
        v1 = (b[0] - a[0], b[1] - a[1])
        v2 = (c[0] - b[0], c[1] - b[1])
        l1 = math.hypot(*v1)
        l2 = math.hypot(*v2)
        if l1 > 1e-6 and l2 > 1e-6:
            dot = max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (l1 * l2)))
            smooth_turns.append(math.degrees(math.acos(dot)))
    if smooth_turns:
        med_turn = float(np.median(smooth_turns))
        gt10 = int(sum(1 for t in smooth_turns if t > 10.0))
        print(
            f"[font] smoothness check (longest contour, {len(longest)} verts): "
            f"median_turn={med_turn:.2f} deg, max_turn={max(smooth_turns):.2f} deg, kinks>10deg={gt10}"
        )

    # Seat digits cleanly into the top of the underline bar (Y = -DIGIT_SEAT_OVERLAP_MM)
    dy = -DIGIT_SEAT_OVERLAP_MM
    solid_cs = solid_cs.translate([0.0, dy])
    inline_cs = inline_cs.translate([0.0, dy])
    inline_reinforced_cs = inline_reinforced_cs.translate([0.0, dy])
    inline_cutouts_cs = inline_cutouts_cs.translate([0.0, dy])

    bb = solid_cs.bounds()
    text_w = bb[2] - bb[0]
    print(
        f"[font] '{text}' @ H={digit_height_mm:.1f} mm -> W={text_w:.2f} mm | "
        f"solid_area={solid_cs.area():.1f} mm2, inline_area={inline_cs.area():.1f} mm2, "
        f"reinf_area={inline_reinforced_cs.area():.1f} mm2"
    )
    print(
        f"[font] bottom 4mm X contact runs: "
        + ", ".join(f"[{a:.1f}, {b:.1f}]" for a, b in outer_runs_x)
    )

    return {
        "solid_cs": solid_cs,
        "inline_cs": inline_cs,
        "inline_reinforced_cs": inline_reinforced_cs,
        "inline_cutouts_cs": inline_cutouts_cs,
        "all_polys_mm": [
            [(x, y + dy) for x, y in p] for p in all_polys
        ],
        "solid_polys_mm": [
            [(x, y + dy) for x, y in p] for p in solid_polys
        ],
        "bounds_mm": bb,
        "text_w_mm": text_w,
        "outer_runs_x": outer_runs_x,
    }


def make_poly_cs(pts: List[Tuple[float, float]]) -> manifold3d.CrossSection:
    return manifold3d.CrossSection([pts], manifold3d.FillRule.EvenOdd)


def extrude_with_top_chamfer(
    cs: manifold3d.CrossSection,
    z_start: float,
    total_height: float,
    chamfer_h: float,
    chamfer_inset: float | None = None,
    step_h: float = CHAMFER_STEP_MM,
) -> manifold3d.Manifold:
    """
    Extrude a 2D CrossSection from z_start to z_start + total_height with an
    upward-facing smooth stepped top chamfer (never uses convex hull, never
    creates downward overhangs).
    """
    if chamfer_inset is None:
        chamfer_inset = chamfer_h
    body_h = max(0.0, total_height - chamfer_h)
    parts: List[manifold3d.Manifold] = []
    if body_h > 1e-4:
        parts.append(cs.extrude(body_h + 0.02).translate([0.0, 0.0, z_start]))

    n_steps = max(1, int(round(chamfer_h / step_h)))
    dz = chamfer_h / n_steps
    for k in range(n_steps):
        frac = (k + 0.5) / n_steps
        inset = chamfer_inset * frac
        slice_cs = cs.offset(
            -inset,
            manifold3d.JoinType.Round,
            circular_segments=OFFSET_CIRCULAR_SEGMENTS,
        )
        if slice_cs.is_empty():
            break
        z0 = z_start + body_h + k * dz
        h = dz + (0.02 if k < n_steps - 1 else 0.0)
        parts.append(slice_cs.extrude(h).translate([0.0, 0.0, z0]))

    if len(parts) == 1:
        return parts[0]
    return manifold3d.Manifold.batch_boolean(parts, manifold3d.OpType.Add)


# ---------------------------------------------------------------------------
# Rear Adhesive V-Grooves & Reinforced Screw Boss Features
# ---------------------------------------------------------------------------
def build_rear_v_grooves(
    z0_cs: manifold3d.CrossSection,
    hole_positions: List[Tuple[float, float]],
    border_mm: float = PERIMETER_GLUE_BORDER_MM,
    keepout_r_mm: float = ADHESIVE_KEEPOUT_R_MM,
) -> manifold3d.Manifold | None:
    """
    Cut self-supporting 45-deg diagonal V-grooves on Z=0 strictly inside the
    perimeter border and outside circular screw boss keep-out zones.
    """
    zone = z0_cs.offset(
        -border_mm,
        manifold3d.JoinType.Round,
        circular_segments=OFFSET_CIRCULAR_SEGMENTS,
    )
    if zone.is_empty():
        return None
    for hx, hy in hole_positions:
        disc = manifold3d.CrossSection.circle(keepout_r_mm, CIRCLE_SEGMENTS).translate(
            [hx, hy]
        )
        zone = zone - disc
    if zone.is_empty():
        return None

    bb = zone.bounds()
    span = math.hypot(bb[2] - bb[0], bb[3] - bb[1]) + 40.0
    cx = 0.5 * (bb[0] + bb[2])
    cy = 0.5 * (bb[1] + bb[3])

    # Single V-tooth triangular prism oriented along X (overhang slope 39.8 deg < 42 deg)
    half_len = span * 0.6
    # Cross-section in YZ plane: base at Z = -0.10 (clean pierce), apex at Z = GROOVE_DEPTH_MM
    v_prof = manifold3d.CrossSection(
        [
            [
                (-GROOVE_HALF_W_MM, -0.10),
                (GROOVE_HALF_W_MM, -0.10),
                (0.0, GROOVE_DEPTH_MM),
            ]
        ],
        manifold3d.FillRule.EvenOdd,
    )
    tooth = v_prof.extrude(2.0 * half_len).translate([0.0, 0.0, -half_len])
    # Rotate so extrusion runs along X axis, width along Y, depth along +Z
    tooth = tooth.rotate([90.0, 0.0, 90.0])

    n_half = int(math.ceil(span * 0.55 / GROOVE_PITCH_MM))
    grooves: List[manifold3d.Manifold] = []
    for i in range(-n_half, n_half + 1):
        grooves.append(tooth.translate([0.0, i * GROOVE_PITCH_MM, 0.0]))
    grid = manifold3d.Manifold.batch_boolean(grooves, manifold3d.OpType.Add)
    grid = grid.rotate([0.0, 0.0, 45.0]).translate([cx, cy, 0.0])

    clip = zone.extrude(GROOVE_DEPTH_MM + 1.0).translate([0.0, 0.0, -0.25])
    return grid ^ clip


def add_reinforced_bosses_and_cut_holes(
    sign: manifold3d.Manifold,
    hole_positions: List[Tuple[float, float]],
    boss_height: float,
    screw_dia: float,
    cbore_dia: float,
    floor_h: float = FLOOR_UNDER_HEAD_MM,
) -> manifold3d.Manifold:
    """
    Ensure full-height solid reinforced collars (ØBOSS_OUTER_DIA_MM) around each
    mounting hole, then subtract Øscrew_dia through-bores and upward-opening
    Øcbore_dia counterbores (zero overhangs).
    """
    boss_parts: List[manifold3d.Manifold] = [sign]
    for hx, hy in hole_positions:
        boss = manifold3d.Manifold.cylinder(
            boss_height, BOSS_OUTER_DIA_MM * 0.5, BOSS_OUTER_DIA_MM * 0.5, CIRCLE_SEGMENTS
        ).translate([hx, hy, 0.0])
        boss_parts.append(boss)
    solid = manifold3d.Manifold.batch_boolean(boss_parts, manifold3d.OpType.Add)

    cuts: List[manifold3d.Manifold] = []
    for hx, hy in hole_positions:
        # Through bore
        cuts.append(
            manifold3d.Manifold.cylinder(
                boss_height + 4.0, screw_dia * 0.5, screw_dia * 0.5, CIRCLE_SEGMENTS
            ).translate([hx, hy, -2.0])
        )
        # Upward-opening counterbore starting at floor_h
        cuts.append(
            manifold3d.Manifold.cylinder(
                boss_height + 4.0, cbore_dia * 0.5, cbore_dia * 0.5, CIRCLE_SEGMENTS
            ).translate([hx, hy, floor_h])
        )
        # Small 0.5 mm chamfer lead-in at counterbore mouth for crisp edges
        cham_z = max(floor_h + 0.10, boss_height - 0.55)
        cham_h = max(0.0, boss_height - cham_z + 0.05)
        if cham_h >= 0.15:
            cuts.append(
                manifold3d.Manifold.cylinder(
                    cham_h, cbore_dia * 0.5, cbore_dia * 0.5 + cham_h, CIRCLE_SEGMENTS
                ).translate([hx, hy, cham_z])
            )
    cutter = manifold3d.Manifold.batch_boolean(cuts, manifold3d.OpType.Add)
    return solid - cutter


def apply_mounting_features(
    sign: manifold3d.Manifold,
    z0_cs: manifold3d.CrossSection,
    hole_positions: List[Tuple[float, float]],
    boss_height: float,
    screw_dia: float,
    cbore_dia: float,
    floor_h: float = FLOOR_UNDER_HEAD_MM,
) -> manifold3d.Manifold:
    m = add_reinforced_bosses_and_cut_holes(
        sign, hole_positions, boss_height, screw_dia, cbore_dia, floor_h
    )
    grooves = build_rear_v_grooves(z0_cs, hole_positions)
    if grooves is not None:
        m = m - grooves
    return ensure_on_z0(m)


# ---------------------------------------------------------------------------
# Variation 1: Imperial Relief (Raised Castellar Inline + Lance-Tapered Bar)
# ---------------------------------------------------------------------------
def build_v1_imperial_relief(
    prof: Dict[str, object],
    hole_spacing: float,
    screw_dia: float,
    cbore_dia: float,
) -> Tuple[manifold3d.Manifold, Dict[str, object]]:
    solid_cs: manifold3d.CrossSection = prof["solid_cs"]
    inline_cs: manifold3d.CrossSection = prof["inline_cs"]
    text_w = float(prof["text_w_mm"])

    bar_h = 24.0
    half_w = max(168.0, text_w * 0.5 + 20.4)
    tip_taper = 16.0
    bar_pts = [
        (-half_w, -bar_h * 0.5),
        (-half_w + tip_taper, 0.0),
        (-half_w + tip_taper + 6.0, 0.0),
        (half_w - tip_taper - 6.0, 0.0),
        (half_w - tip_taper, 0.0),
        (half_w, -bar_h * 0.5),
        (half_w - tip_taper, -bar_h),
        (-half_w + tip_taper, -bar_h),
    ]
    # Clean symmetric lance-ended underline polygon (top edge at Y=0, bottom at Y=-24)
    lance_pts = [
        (-half_w, -bar_h * 0.5),
        (-half_w + tip_taper, 0.0),
        (half_w - tip_taper, 0.0),
        (half_w, -bar_h * 0.5),
        (half_w - tip_taper, -bar_h),
        (-half_w + tip_taper, -bar_h),
    ]
    bar_cs = make_poly_cs(lance_pts)
    hole_y = -bar_h * 0.5
    hole_positions = [(-hole_spacing * 0.5, hole_y), (0.0, hole_y), (hole_spacing * 0.5, hole_y)]

    # Base solid layer: Z = 0..6.0 mm (2-color filament swap cleanly at Z = 6.0 mm)
    base_h = 6.0
    top_h = 4.0
    total_h = base_h + top_h

    z0_cs = solid_cs + bar_cs
    base_solid = z0_cs.extrude(base_h + 0.02)

    # Raised Castellar inline digits: Z = 6.0..10.0 mm with 0.6 mm top chamfer
    digits_top = extrude_with_top_chamfer(inline_cs, base_h, top_h, chamfer_h=0.6)

    # Raised twin architectural hairline trim bars framing the screw bosses
    trim_half_w = half_w - tip_taper - 4.0
    upper_trim = make_poly_cs([
        (-trim_half_w, -1.6),
        (trim_half_w, -1.6),
        (trim_half_w, -4.4),
        (-trim_half_w, -4.4),
    ])
    lower_trim = make_poly_cs([
        (-trim_half_w, -bar_h + 4.4),
        (trim_half_w, -bar_h + 4.4),
        (trim_half_w, -bar_h + 1.6),
        (-trim_half_w, -bar_h + 1.6),
    ])
    # Raised tapered accent diamond tips extending into each lance point
    left_tip = make_poly_cs([
        (-half_w + 5.0, hole_y),
        (-trim_half_w, -1.6),
        (-trim_half_w, -bar_h + 1.6),
    ])
    right_tip = make_poly_cs([
        (half_w - 5.0, hole_y),
        (trim_half_w, -bar_h + 1.6),
        (trim_half_w, -1.6),
    ])
    bar_trim_cs = upper_trim + lower_trim + left_tip + right_tip
    # Clear small circles around screw counterbores so trim frames bosses cleanly
    for hx, hy in hole_positions:
        bar_trim_cs = bar_trim_cs - manifold3d.CrossSection.circle(
            BOSS_OUTER_DIA_MM * 0.5 - 1.2, CIRCLE_SEGMENTS
        ).translate([hx, hy])
    bar_trim_solid = extrude_with_top_chamfer(bar_trim_cs, base_h, top_h, chamfer_h=0.6)

    sign = manifold3d.Manifold.batch_boolean(
        [base_solid, digits_top, bar_trim_solid], manifold3d.OpType.Add
    )
    sign = apply_mounting_features(
        sign, z0_cs, hole_positions, total_h, screw_dia, cbore_dia, FLOOR_UNDER_HEAD_MM
    )
    return sign, {
        "variant_key": "v1_imperial_relief",
        "label": "V1 Imperial Relief",
        "hole_positions": hole_positions,
        "boss_height": total_h,
        "swap_z_mm": base_h,
        "swap_layer_020": int(round(base_h / LAYER_STEP_MM)) + 1,
        "notes": "Raised Castellar inline on solid backing with lance-tapered twin-rule underline and flush 10.0 mm screw bosses. Clean 2-color swap at Layer 31.",
    }


# ---------------------------------------------------------------------------
# Variation 2: Chiseled Monolith (Roman V-Bevel Relief + Stepped Cornice Plinth)
# ---------------------------------------------------------------------------
def build_v2_chiseled_monolith(
    prof: Dict[str, object],
    hole_spacing: float,
    screw_dia: float,
    cbore_dia: float,
) -> Tuple[manifold3d.Manifold, Dict[str, object]]:
    solid_cs: manifold3d.CrossSection = prof["solid_cs"]
    inline_cutouts_cs: manifold3d.CrossSection = prof["inline_cutouts_cs"]
    text_w = float(prof["text_w_mm"])

    bar_h = 26.0
    half_w = max(171.0, text_w * 0.5 + 23.4)
    flare = 10.0
    plinth_pts = [
        (-half_w + flare, 0.0),
        (half_w - flare, 0.0),
        (half_w, -bar_h),
        (-half_w, -bar_h),
    ]
    bar_cs = make_poly_cs(plinth_pts)
    hole_y = -bar_h * 0.5
    hole_positions = [(-hole_spacing * 0.5, hole_y), (0.0, hole_y), (hole_spacing * 0.5, hole_y)]

    base_h = 7.2
    relief_h = 4.4
    total_h = base_h + relief_h  # 11.6 mm sculptural monolith

    z0_cs = solid_cs + bar_cs
    base_solid = z0_cs.extrude(base_h + 0.02)

    # Sculpted 45-deg/steep Roman chiseled relief on letters (1.8 mm inward over 4.4 mm rise)
    digits_chisel = extrude_with_top_chamfer(
        solid_cs, base_h, relief_h, chamfer_h=relief_h, chamfer_inset=1.8, step_h=CHAMFER_STEP_MM
    )
    # Carve crisp recessed Castellar inline flutes 2.0 mm deep into top face of letters
    flute_cut = inline_cutouts_cs.extrude(4.0).translate([0.0, 0.0, total_h - 2.0])
    digits_chisel = digits_chisel - flute_cut

    # Stepped architectural cornice plinth top (2.4 mm bevel over 4.4 mm rise)
    bar_top = extrude_with_top_chamfer(
        bar_cs, base_h, relief_h, chamfer_h=2.4, chamfer_inset=2.4, step_h=CHAMFER_STEP_MM
    )
    # Subtle circular bezel ring groove around each screw counterbore on plinth top
    bezel_cuts: List[manifold3d.Manifold] = []
    for hx, hy in hole_positions:
        ring = (
            manifold3d.CrossSection.circle(8.2, CIRCLE_SEGMENTS)
            - manifold3d.CrossSection.circle(6.8, CIRCLE_SEGMENTS)
        ).translate([hx, hy])
        bezel_cuts.append(ring.extrude(1.4).translate([0.0, 0.0, total_h - 1.0]))

    sign = manifold3d.Manifold.batch_boolean([base_solid, digits_chisel, bar_top], manifold3d.OpType.Add)
    sign = sign - manifold3d.Manifold.batch_boolean(bezel_cuts, manifold3d.OpType.Add)

    sign = apply_mounting_features(
        sign, z0_cs, hole_positions, total_h, screw_dia, cbore_dia, FLOOR_UNDER_HEAD_MM
    )
    return sign, {
        "variant_key": "v2_chiseled_monolith",
        "label": "V2 Chiseled Monolith",
        "hole_positions": hole_positions,
        "boss_height": total_h,
        "swap_z_mm": None,
        "swap_layer_020": None,
        "notes": "Sculpted Roman V-bevel relief with 2.0 mm recessed Castellar inline flutes and stepped cornice plinth.",
    }


# ---------------------------------------------------------------------------
# Variation 3: Open Castellar Ribbon (Cut-Through Castellar + Double-Rule Bar)
# ---------------------------------------------------------------------------
def _build_v3_ribbon_bar_cs(
    prof: Dict[str, object],
    hole_spacing: float,
) -> Tuple[manifold3d.CrossSection, List[Tuple[float, float]]]:
    text_w = float(prof["text_w_mm"])
    outer_runs_x: List[Tuple[float, float]] = prof["outer_runs_x"]

    bar_h = 25.0
    half_w = max(174.0, text_w * 0.5 + 26.4)
    notch_depth = 11.0
    # Chevron / swallowtail outer ribbon profile
    ribbon_pts = [
        (-half_w, 0.0),
        (half_w, 0.0),
        (half_w - notch_depth, -bar_h * 0.5),
        (half_w, -bar_h),
        (-half_w, -bar_h),
        (-half_w + notch_depth, -bar_h * 0.5),
    ]
    ribbon_cs = make_poly_cs(ribbon_pts)

    # Double-rule slot openings between upper tie rail (-5.2..0) and lower rail (-25..-9.0)
    slot_y0, slot_y1 = -9.0, -5.2
    slot_half_w = half_w - notch_depth - 10.0
    slot_cs = make_poly_cs([
        (-slot_half_w, slot_y1),
        (slot_half_w, slot_y1),
        (slot_half_w, slot_y0),
        (-slot_half_w, slot_y0),
    ])

    hole_y = -bar_h * 0.5
    hole_positions = [(-hole_spacing * 0.5, hole_y), (0.0, hole_y), (hole_spacing * 0.5, hole_y)]

    # Keep solid vertical tie pillars across the slot at screw bosses and digit centers
    pillars = manifold3d.CrossSection()
    for hx, _ in hole_positions:
        pillars = pillars + make_poly_cs([
            (hx - 11.0, 0.0),
            (hx + 11.0, 0.0),
            (hx + 11.0, -bar_h),
            (hx - 11.0, -bar_h),
        ])
    for rx0, rx1 in outer_runs_x:
        pillars = pillars + make_poly_cs([
            (rx0 - 2.0, 0.0),
            (rx1 + 2.0, 0.0),
            (rx1 + 2.0, -bar_h),
            (rx0 - 2.0, -bar_h),
        ])

    bar_cs = (ribbon_cs - slot_cs) + (ribbon_cs ^ pillars)
    return bar_cs, hole_positions


def build_v3_open_ribbon(
    prof: Dict[str, object],
    hole_spacing: float,
    screw_dia: float,
    cbore_dia: float,
) -> Tuple[manifold3d.Manifold, Dict[str, object]]:
    inline_reinf_cs: manifold3d.CrossSection = prof["inline_reinforced_cs"]
    bar_cs, hole_positions = _build_v3_ribbon_bar_cs(prof, hole_spacing)
    total_h = 10.0

    z0_cs = inline_reinf_cs + bar_cs
    sign = extrude_with_top_chamfer(z0_cs, 0.0, total_h, chamfer_h=0.8, chamfer_inset=0.8)

    sign = apply_mounting_features(
        sign, z0_cs, hole_positions, total_h, screw_dia, cbore_dia, FLOOR_UNDER_HEAD_MM
    )
    return sign, {
        "variant_key": "v3_open_ribbon",
        "label": "V3 Open Castellar Ribbon",
        "hole_positions": hole_positions,
        "boss_height": total_h,
        "swap_z_mm": None,
        "swap_layer_020": None,
        "notes": "Open cut-through Castellar (+0.30 mm reinforced strokes) over a slotted double-rule chevron ribbon bar.",
    }


def build_v3_open_ribbon_2color(
    prof: Dict[str, object],
    hole_spacing: float,
    screw_dia: float,
    cbore_dia: float,
) -> Tuple[manifold3d.Manifold, Dict[str, object]]:
    """
    Dual-color V3 Open Castellar Ribbon: base ribbon bar and screw bosses stay
    at Z = 0..10.0 mm (Color A / black), while ONLY the open Castellar digits
    rise an extra +2.4 mm to Z = 12.4 mm (Color B / accent) with 0.6 mm chamfer.
    """
    inline_reinf_cs: manifold3d.CrossSection = prof["inline_reinforced_cs"]
    bar_cs, hole_positions = _build_v3_ribbon_bar_cs(prof, hole_spacing)

    base_h = 10.0
    accent_h = 2.4
    total_h = base_h + accent_h  # 12.4 mm

    z0_cs = inline_reinf_cs + bar_cs
    bar_solid = extrude_with_top_chamfer(bar_cs, 0.0, base_h, chamfer_h=0.8, chamfer_inset=0.8)
    digits_solid = extrude_with_top_chamfer(
        inline_reinf_cs, 0.0, total_h, chamfer_h=0.6, chamfer_inset=0.6
    )
    sign = manifold3d.Manifold.batch_boolean([bar_solid, digits_solid], manifold3d.OpType.Add)

    # Keep screw bosses flush with the black ribbon bar at Z = 10.0 mm
    sign = apply_mounting_features(
        sign, z0_cs, hole_positions, base_h, screw_dia, cbore_dia, FLOOR_UNDER_HEAD_MM
    )
    return sign, {
        "variant_key": "v3_open_ribbon_2color",
        "label": "V3 Open Ribbon Dual Color",
        "hole_positions": hole_positions,
        "boss_height": base_h,
        "swap_z_mm": base_h,
        "swap_layer_020": int(round(base_h / LAYER_STEP_MM)) + 1,
        "notes": "V3 open Castellar ribbon with black base/bar (0..10.0 mm) and raised accent-only digits (+2.4 mm to 12.4 mm). 2-color swap at Layer 51.",
    }


def build_v3_open_ribbon_outline(
    prof: Dict[str, object],
    hole_spacing: float,
    screw_dia: float,
    cbore_dia: float,
) -> Tuple[manifold3d.Manifold, Dict[str, object]]:
    """
    Dual-color-face V3 Open Castellar Ribbon: base bar, screw bosses, and full
    digit interiors stay flat at Z = 0..10.0 mm (Color A / black), while ONLY
    a 1.20 mm perimeter outline rim around the Castellar strokes rises +1.80 mm
    to Z = 11.80 mm (Color B / accent) with a crisp 0.4 x 0.3 mm top chamfer.
    """
    inline_reinf_cs: manifold3d.CrossSection = prof["inline_reinforced_cs"]
    bar_cs, hole_positions = _build_v3_ribbon_bar_cs(prof, hole_spacing)

    base_h = 10.0
    rim_h = OUTLINE_ACCENT_HEIGHT_MM
    total_h = base_h + rim_h  # 11.8 mm

    z0_cs = inline_reinf_cs + bar_cs
    bar_solid = extrude_with_top_chamfer(bar_cs, 0.0, base_h, chamfer_h=0.8, chamfer_inset=0.8)
    # Straight vertical walls on digits so the raised perimeter rim has zero overhang
    digits_base = inline_reinf_cs.extrude(base_h + 0.02)

    rim_cs = inline_reinf_cs - inline_reinf_cs.offset(
        -OUTLINE_RIM_WIDTH_MM,
        manifold3d.JoinType.Round,
        circular_segments=OFFSET_CIRCULAR_SEGMENTS,
    )
    rim_solid = extrude_with_top_chamfer(rim_cs, base_h, rim_h, chamfer_h=0.4, chamfer_inset=0.3)

    sign = manifold3d.Manifold.batch_boolean(
        [bar_solid, digits_base, rim_solid], manifold3d.OpType.Add
    )

    # Keep screw bosses flush with the black ribbon bar at Z = 10.0 mm
    sign = apply_mounting_features(
        sign, z0_cs, hole_positions, base_h, screw_dia, cbore_dia, FLOOR_UNDER_HEAD_MM
    )
    return sign, {
        "variant_key": "v3_open_ribbon_outline",
        "label": "V3 Open Ribbon Accent Outline",
        "hole_positions": hole_positions,
        "boss_height": base_h,
        "swap_z_mm": base_h,
        "swap_layer_020": int(round(base_h / LAYER_STEP_MM)) + 1,
        "notes": "V3 open Castellar ribbon with black interior face and ribbon bar (0..10.0 mm) plus raised 1.20 mm accent perimeter outline (+1.80 mm to 11.80 mm). 2-color swap at Layer 51.",
    }


# ---------------------------------------------------------------------------
# Variation 4: Art Deco Crest (Contoured Shadow-Halo Backplate + Finial Bar)
# ---------------------------------------------------------------------------
def build_v4_art_deco_crest(
    prof: Dict[str, object],
    hole_spacing: float,
    screw_dia: float,
    cbore_dia: float,
) -> Tuple[manifold3d.Manifold, Dict[str, object]]:
    solid_cs: manifold3d.CrossSection = prof["solid_cs"]
    inline_cs: manifold3d.CrossSection = prof["inline_cs"]
    text_w = float(prof["text_w_mm"])

    # Sweeping Art Deco finial underline bar (26.0 mm center tapering to 16.0 mm ends)
    half_w = max(176.0, text_w * 0.5 + 28.4)
    center_h = 26.0
    end_h = 16.0
    mid_y = -center_h * 0.5
    finial_tip_x = half_w
    shoulder_x = half_w - 14.0
    taper_start_x = 128.0
    deco_pts = [
        (-finial_tip_x, mid_y),
        (-shoulder_x, mid_y + end_h * 0.5),
        (-taper_start_x, mid_y + end_h * 0.5),
        (-42.0, 0.0),
        (42.0, 0.0),
        (taper_start_x, mid_y + end_h * 0.5),
        (shoulder_x, mid_y + end_h * 0.5),
        (finial_tip_x, mid_y),
        (shoulder_x, mid_y - end_h * 0.5),
        (taper_start_x, mid_y - end_h * 0.5),
        (42.0, -center_h),
        (-42.0, -center_h),
        (-taper_start_x, mid_y - end_h * 0.5),
        (-shoulder_x, mid_y - end_h * 0.5),
    ]
    bar_cs = make_poly_cs(deco_pts)

    # Contoured halo backplate (+5.5 mm around solid letters; '0' inner hole stays open)
    halo_cs = solid_cs.offset(
        5.5,
        manifold3d.JoinType.Round,
        circular_segments=OFFSET_CIRCULAR_SEGMENTS,
    )
    z0_cs = halo_cs + bar_cs

    hole_positions = [(-hole_spacing * 0.5, mid_y), (0.0, mid_y), (hole_spacing * 0.5, mid_y)]

    # Base backplate Z = 0..4.5 mm; proud raised digits + Art Deco crests Z = 4.5..11.0 mm
    base_h = 4.5
    top_h = 6.5
    # Keep solid floor at screw boss collar >= 5.5 mm by raising boss collar to 6.0 mm max
    # (actually 4.5 + 6.5 = 11.0 mm allows boss height 5.8 mm or full 4.5 mm — let's use
    # 5.6 mm floor bosses protruding subtly as raised Art Deco medallions on the backplate!)
    boss_h = 5.6

    base_solid = z0_cs.extrude(base_h + 0.02)
    digits_top = extrude_with_top_chamfer(inline_cs, base_h, top_h, chamfer_h=0.6)

    # Raised Art Deco speed-line beads flanking the center diamond crest
    beads = manifold3d.CrossSection()
    for side in (-1.0, 1.0):
        for y_off in (3.6, -3.6):
            x0, x1 = sorted([side * 16.0, side * 90.0])
            beads = beads + make_poly_cs([
                (x0, mid_y + y_off + 1.0),
                (x1, mid_y + y_off + 1.0),
                (x1, mid_y + y_off - 1.0),
                (x0, mid_y + y_off - 1.0),
            ])
        # Outer speed-lines past the side screw bosses
        ox0, ox1 = sorted([side * 114.0, side * (shoulder_x - 3.0)])
        beads = beads + make_poly_cs([
            (ox0, mid_y + 1.2),
            (ox1, mid_y + 1.2),
            (ox1, mid_y - 1.2),
            (ox0, mid_y - 1.2),
        ])
    # Center raised diamond frame encircling the center screw boss
    center_diamond = make_poly_cs([
        (0.0, mid_y + 11.5),
        (13.0, mid_y),
        (0.0, mid_y - 11.5),
        (-13.0, mid_y),
    ]) - manifold3d.CrossSection.circle(BOSS_OUTER_DIA_MM * 0.5 - 0.8, CIRCLE_SEGMENTS).translate(
        [0.0, mid_y]
    )
    beads = beads + center_diamond
    # Keep speed-lines clear of screw bosses
    for hx, hy in hole_positions:
        beads = beads - manifold3d.CrossSection.circle(
            BOSS_OUTER_DIA_MM * 0.5 - 0.4, CIRCLE_SEGMENTS
        ).translate([hx, hy])
    beads_solid = extrude_with_top_chamfer(beads, base_h, 3.2, chamfer_h=0.5)

    # Smooth solid raised medallion ring around each screw boss (top Z = 10.0 mm)
    boss_h = 10.0
    medallions: List[manifold3d.Manifold] = []
    for hx, hy in hole_positions:
        medallions.append(
            manifold3d.Manifold.cylinder(
                boss_h, BOSS_OUTER_DIA_MM * 0.5, BOSS_OUTER_DIA_MM * 0.5, CIRCLE_SEGMENTS
            ).translate([hx, hy, 0.0])
        )

    sign = manifold3d.Manifold.batch_boolean(
        [base_solid, digits_top, beads_solid] + medallions, manifold3d.OpType.Add
    )
    # Apply mounting features using boss_height = 10.0 so counterbore fits the 4.4 mm plug cap flush
    sign = apply_mounting_features(
        sign, z0_cs, hole_positions, boss_h, screw_dia, cbore_dia, FLOOR_UNDER_HEAD_MM
    )
    return sign, {
        "variant_key": "v4_art_deco_crest",
        "label": "V4 Art Deco Crest",
        "hole_positions": hole_positions,
        "boss_height": boss_h,
        "swap_z_mm": base_h,
        "swap_layer_020": int(round(base_h / LAYER_STEP_MM)) + 1,
        "notes": "Contoured +5.5 mm shadow-halo backplate with proud raised Castellar digits, Art Deco medallions, and diamond finials. 2-color swap at Layer 23.",
    }


# ---------------------------------------------------------------------------
# Canonical Flush Snap-In Screw Plug Cap (Qty: 3)
# ---------------------------------------------------------------------------
def build_screw_plug_cap() -> Tuple[manifold3d.Manifold, manifold3d.Manifold]:
    """
    Return (full_plug_cap, core_only_for_wiggle_check).
    Prints flat cosmetic top face on Z = 0; 3x crush ribs @ 120 deg provide
    positive retention inside the Ø10.4 mm counterbore.
    """
    r_core = PLUG_CORE_DIA_MM * 0.5
    cham_h = PLUG_CHAMFER_MM
    body_h = PLUG_HEIGHT_MM - cham_h

    core_body = manifold3d.Manifold.cylinder(body_h, r_core, r_core, CIRCLE_SEGMENTS)
    cham_top = manifold3d.Manifold.cylinder(
        cham_h, r_core, r_core - cham_h, CIRCLE_SEGMENTS
    ).translate([0.0, 0.0, body_h])
    core = ensure_on_z0(core_body + cham_top)

    ribs: List[manifold3d.Manifold] = []
    rib_len = body_h
    for k in range(3):
        ang = k * 120.0
        rib = manifold3d.Manifold.cube(
            [PLUG_RIB_WIDTH_MM, r_core + PLUG_RIB_RADIAL_PROTRUSION_MM, rib_len]
        ).translate([-PLUG_RIB_WIDTH_MM * 0.5, 0.0, 0.0])
        ribs.append(rib.rotate([0.0, 0.0, ang]))

    # Taper rib leading tips near insertion end (Z = 3.0..4.0)
    full = manifold3d.Manifold.batch_boolean([core] + ribs, manifold3d.OpType.Add)
    # Clip outer ribs smoothly with insertion chamfer cone
    envelope = manifold3d.Manifold.cylinder(
        body_h + 0.05, r_core + 0.5, r_core + 0.5, CIRCLE_SEGMENTS
    ) + manifold3d.Manifold.cylinder(
        cham_h + 0.2, r_core + 0.5, r_core - cham_h, CIRCLE_SEGMENTS
    ).translate([0.0, 0.0, body_h])
    return ensure_on_z0(full ^ envelope), core


# ---------------------------------------------------------------------------
# Automated Verification & Audit
# ---------------------------------------------------------------------------
def verify_and_audit_sign(
    name: str,
    stl_filename: str,
    m: manifold3d.Manifold,
    meta: Dict[str, object],
    screw_dia: float,
    cbore_dia: float,
    plug_core: manifold3d.Manifold,
    out_dir: str,
) -> AuditMetrics:
    status = m.status()
    watertight = status == manifold3d.Error.NoError
    comps = len(m.decompose())
    mn, mx = bbox_of(m)
    dims = [mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2]]
    fits_bed = dims[0] <= BED_X_MM and dims[1] <= BED_Y_MM and mn[2] >= -1e-4

    vol_cm3 = float(m.volume() / 1000.0)
    solid_g = vol_cm3 * PETG_SOLID_DENSITY_G_CM3
    est_print_g = solid_g * PETG_PRINT_FILL_FACTOR
    bed_cm2, ov_cm2 = measure_bed_and_overhangs(m)

    hole_positions: List[Tuple[float, float]] = meta["hole_positions"]
    boss_h = float(meta["boss_height"])

    # Boolean clearance test with Ø(screw_dia - 0.2) through-bolts and Ø(cbore_dia - 0.4) heads
    probe_through = []
    probe_cbore = []
    for hx, hy in hole_positions:
        probe_through.append(
            manifold3d.Manifold.cylinder(
                boss_h + 10.0, (screw_dia - 0.2) * 0.5, (screw_dia - 0.2) * 0.5, 48
            ).translate([hx, hy, -2.0])
        )
        probe_cbore.append(
            manifold3d.Manifold.cylinder(
                boss_h + 10.0, (cbore_dia - 0.4) * 0.5, (cbore_dia - 0.4) * 0.5, 48
            ).translate([hx, hy, FLOOR_UNDER_HEAD_MM + 0.05])
        )
    through_inter = float(
        (m ^ manifold3d.Manifold.batch_boolean(probe_through, manifold3d.OpType.Add)).volume()
    )
    cbore_inter = float(
        (m ^ manifold3d.Manifold.batch_boolean(probe_cbore, manifold3d.OpType.Add)).volume()
    )

    # Check solid floor thickness under screw head using thin ring probe between screw_dia/2 and cbore_dia/2
    hx0, hy0 = hole_positions[1]
    ring_cs = (
        manifold3d.CrossSection.circle(cbore_dia * 0.5 - 0.3, 48)
        - manifold3d.CrossSection.circle(screw_dia * 0.5 + 0.3, 48)
    ).translate([hx0, hy0])
    ring_probe = ring_cs.extrude(FLOOR_UNDER_HEAD_MM)
    expected_ring_vol = ring_probe.volume()
    actual_ring_vol = (m ^ ring_probe).volume()
    floor_fill_ratio = actual_ring_vol / max(expected_ring_vol, 1e-6)
    min_floor_mm = FLOOR_UNDER_HEAD_MM * floor_fill_ratio

    # Plug cap core wiggle envelope (+/- 0.20 mm radial inside center counterbore)
    max_wiggle_vol = 0.0
    plug_seated = plug_core.rotate([180.0, 0.0, 0.0]).translate(
        [hx0, hy0, FLOOR_UNDER_HEAD_MM + PLUG_HEIGHT_MM + 0.05]
    )
    for dx, dy in [(0.0, 0.0), (0.20, 0.0), (-0.20, 0.0), (0.0, 0.20), (0.0, -0.20)]:
        v = float((m ^ plug_seated.translate([dx, dy, 0.0])).volume())
        if v > max_wiggle_vol:
            max_wiggle_vol = v

    stl_path = os.path.join(out_dir, stl_filename)
    write_binary_stl(m, stl_path, header=f"Address503 {meta['variant_key']}")

    print(
        f"[audit] {stl_filename}: watertight={watertight} comps={comps} "
        f"dims={dims[0]:.1f}x{dims[1]:.1f}x{dims[2]:.1f} mm vol={vol_cm3:.2f} cm3 "
        f"(~{est_print_g:.0f} g PETG) bed={bed_cm2:.1f} cm2 ov>42={ov_cm2:.2f} cm2 "
        f"bore_hit={through_inter:.4f} cbore_hit={cbore_inter:.4f} "
        f"floor={min_floor_mm:.2f} mm plug_wig={max_wiggle_vol:.4f}"
    )

    assert watertight, f"{stl_filename} is not watertight: {status}"
    assert comps == 1, f"{stl_filename} has {comps} disconnected components (expected 1)"
    assert fits_bed, f"{stl_filename} exceeds Neptune 3 Max bed: {dims}"
    assert ov_cm2 <= 0.01, f"{stl_filename} has unintended overhangs >42 deg: {ov_cm2:.3f} cm2"
    assert through_inter < 1e-3, f"{stl_filename} screw bore interference: {through_inter}"
    assert cbore_inter < 1e-3, f"{stl_filename} counterbore interference: {cbore_inter}"
    assert floor_fill_ratio > 0.99, f"{stl_filename} hollow screw boss floor: {floor_fill_ratio:.3f}"
    assert max_wiggle_vol < 1e-3, f"{stl_filename} plug cap core collision: {max_wiggle_vol}"

    return AuditMetrics(
        name=meta["label"],
        stl_file=stl_filename,
        variant_key=meta["variant_key"],
        qty_to_make=1,
        watertight=watertight,
        status=str(status),
        components=comps,
        dims_mm=[round(d, 2) for d in dims],
        bbox_min_mm=[round(x, 3) for x in mn],
        bbox_max_mm=[round(x, 3) for x in mx],
        fits_neptune3_max=fits_bed,
        volume_cm3=round(vol_cm3, 2),
        solid_petg_g=round(solid_g, 1),
        est_print_petg_g=round(est_print_g, 1),
        bed_contact_cm2=round(bed_cm2, 2),
        overhang_gt42_cm2=round(ov_cm2, 3),
        screw_bore_clearance_mm3=round(through_inter, 4),
        screw_cbore_clearance_mm3=round(cbore_inter, 4),
        min_floor_under_head_mm=round(min_floor_mm, 2),
        plug_core_wiggle_mm3=round(max_wiggle_vol, 4),
        swap_z_mm=meta["swap_z_mm"],
        swap_layer_020=meta["swap_layer_020"],
        notes=meta["notes"],
    )


def verify_and_audit_plug(
    plug: manifold3d.Manifold, stl_filename: str, out_dir: str
) -> AuditMetrics:
    status = plug.status()
    watertight = status == manifold3d.Error.NoError
    comps = len(plug.decompose())
    mn, mx = bbox_of(plug)
    dims = [mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2]]
    vol_cm3 = float(plug.volume() / 1000.0)
    solid_g = vol_cm3 * PETG_SOLID_DENSITY_G_CM3
    bed_cm2, ov_cm2 = measure_bed_and_overhangs(plug)

    stl_path = os.path.join(out_dir, stl_filename)
    write_binary_stl(plug, stl_path, header="Address503 ScrewPlugCap")
    print(
        f"[audit] {stl_filename}: watertight={watertight} comps={comps} "
        f"dims={dims[0]:.2f}x{dims[1]:.2f}x{dims[2]:.2f} mm vol={vol_cm3:.3f} cm3 "
        f"bed={bed_cm2:.2f} cm2 ov>42={ov_cm2:.3f} cm2"
    )
    assert watertight, f"{stl_filename} not watertight"
    assert comps == 1, f"{stl_filename} has {comps} components"
    assert ov_cm2 <= 0.01, f"{stl_filename} overhang >42 deg: {ov_cm2}"

    return AuditMetrics(
        name="Flush Screw Plug Cap",
        stl_file=stl_filename,
        variant_key="screw_plug_cap",
        qty_to_make=3,
        watertight=watertight,
        status=str(status),
        components=comps,
        dims_mm=[round(d, 2) for d in dims],
        bbox_min_mm=[round(x, 3) for x in mn],
        bbox_max_mm=[round(x, 3) for x in mx],
        fits_neptune3_max=True,
        volume_cm3=round(vol_cm3, 3),
        solid_petg_g=round(solid_g, 2),
        est_print_petg_g=round(solid_g, 2),
        bed_contact_cm2=round(bed_cm2, 2),
        overhang_gt42_cm2=round(ov_cm2, 3),
        screw_bore_clearance_mm3=None,
        screw_cbore_clearance_mm3=None,
        min_floor_under_head_mm=None,
        plug_core_wiggle_mm3=None,
        swap_z_mm=None,
        swap_layer_020=None,
        notes="Canonical snap-in cap (Qty: 3) concealing Ø10.4 mm screw counterbores flush with 3x radial crush ribs.",
    )


# ---------------------------------------------------------------------------
# Main CLI Entry Point
# ---------------------------------------------------------------------------
BUILDERS = {
    "v1": ("address_503_v1_imperial_relief.stl", build_v1_imperial_relief),
    "v2": ("address_503_v2_chiseled_monolith.stl", build_v2_chiseled_monolith),
    "v3": ("address_503_v3_open_ribbon.stl", build_v3_open_ribbon),
    "v3_2color": ("address_503_v3_open_ribbon_2color.stl", build_v3_open_ribbon_2color),
    "v3_outline": ("address_503_v3_open_ribbon_outline.stl", build_v3_open_ribbon_outline),
    "v4": ("address_503_v4_art_deco_crest.stl", build_v4_art_deco_crest),
}


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Generate parametric Castellar address sign variations."
    )
    ap.add_argument("--text", default=DEFAULT_TEXT, help="Address text (default: 503)")
    ap.add_argument(
        "--digit-height",
        type=float,
        default=DEFAULT_DIGIT_HEIGHT_MM,
        help="Digit height in mm (default: 127.0 = 5.0 in)",
    )
    ap.add_argument("--font", default=DEFAULT_FONT_PATH, help="TTF font file path")
    ap.add_argument(
        "--screw-dia",
        type=float,
        default=DEFAULT_SCREW_DIA_MM,
        help="Through-hole screw clearance diameter in mm (default: 5.2)",
    )
    ap.add_argument(
        "--cbore-dia",
        type=float,
        default=DEFAULT_CBORE_DIA_MM,
        help="Counterbore diameter in mm (default: 10.4)",
    )
    ap.add_argument(
        "--hole-spacing",
        type=float,
        default=DEFAULT_HOLE_SPACING_MM,
        help="Outer-to-outer mounting hole span in mm (default: 203.2 = 8.0 in)",
    )
    ap.add_argument(
        "--variants",
        default="all",
        help="Comma-separated subset of v1,v2,v3,v3_2color,v3_outline,v4 or 'all'",
    )
    ap.add_argument("--out-dir", default=DEFAULT_OUT_DIR, help="Output directory")
    return ap.parse_args()


def main() -> None:
    t0 = time.time()
    args = parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    selected = (
        list(BUILDERS.keys())
        if args.variants.strip().lower() == "all"
        else [v.strip().lower() for v in args.variants.split(",") if v.strip()]
    )
    for v in selected:
        if v not in BUILDERS:
            raise ValueError(f"Unknown variant '{v}'. Choose from {list(BUILDERS.keys())}")

    prof = extract_castellar_profiles(args.text, args.font, args.digit_height)
    plug_full, plug_core = build_screw_plug_cap()

    metrics_list: List[Dict[str, object]] = []
    for key in selected:
        stl_name, builder = BUILDERS[key]
        if args.text != DEFAULT_TEXT:
            slug = "".join(ch.lower() for ch in args.text if ch.isalnum()) or "sign"
            stl_name = stl_name.replace("address_503_", f"address_{slug}_")
        print(f"[build] building {key} -> {stl_name} ...")
        sign_m, meta = builder(prof, args.hole_spacing, args.screw_dia, args.cbore_dia)
        metrics = verify_and_audit_sign(
            key, stl_name, sign_m, meta, args.screw_dia, args.cbore_dia, plug_core, args.out_dir
        )
        metrics_list.append(asdict(metrics))

    plug_stl = "address_503_screw_plug_cap.stl"
    if args.text != DEFAULT_TEXT:
        slug = "".join(ch.lower() for ch in args.text if ch.isalnum()) or "sign"
        plug_stl = f"address_{slug}_screw_plug_cap.stl"
    plug_metrics = verify_and_audit_plug(plug_full, plug_stl, args.out_dir)
    metrics_list.append(asdict(plug_metrics))

    payload = {
        "text": args.text,
        "font": os.path.basename(args.font),
        "digit_height_mm": args.digit_height,
        "digit_height_in": round(args.digit_height / 25.4, 3),
        "text_width_mm": round(float(prof["text_w_mm"]), 2),
        "printer_bed_mm": [BED_X_MM, BED_Y_MM],
        "screw_dia_mm": args.screw_dia,
        "cbore_dia_mm": args.cbore_dia,
        "hole_spacing_mm": args.hole_spacing,
        "floor_under_head_mm": FLOOR_UNDER_HEAD_MM,
        "groove_border_mm": PERIMETER_GLUE_BORDER_MM,
        "groove_width_mm": GROOVE_HALF_W_MM * 2.0,
        "groove_depth_mm": GROOVE_DEPTH_MM,
        "groove_pitch_mm": GROOVE_PITCH_MM,
        "overhang_limit_deg": OVERHANG_MAX_DEG_FROM_VERT,
        "parts": metrics_list,
    }
    metrics_path = os.path.join(args.out_dir, "metrics.json")
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    print(f"[done] wrote {len(metrics_list)} STLs + metrics.json in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
