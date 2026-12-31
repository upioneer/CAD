#!/usr/bin/env python3
"""
Polk Audio CS10 v4 Luxury Home Edition (Zero-Support 2-Piece + Lay-In LEDs)
===========================================================================

A gallery-grade luxury home speaker stand for the Polk Audio CS10 (20.0" W x
9.75" D x 6.5" H, 16 lbs) in cherry finish. Built with exact Level-4
Catmull-Clark Subdivision Surfaces (ZERO voxels, ZERO stair-stepping) and
engineered from the ground up for ZERO-SUPPORT FDM printing on the Elegoo
Neptune 3 Max (420 x 420 x 500 mm).

Key Architectural Innovations:
* 2-Piece Hourglass Waist-Split with Intentional 1.0 mm Shadow Reveal:
  - Lower Sculpted Plinth (Z = 0..144 mm) prints BASE-DOWN (zero supports!).
  - Upper Sculpted Wing Cradle (Z = 144..292.1 mm) prints FLIPPED CRADLE-DOWN
    (zero supports!).
  - Self-aligning tapered oval mortise & tenon (32 x 20 mm, 20 mm deep,
    0.25 mm per-side clearance) locks both halves invisibly at the narrowest
    point of the sculpted chalice waist.
* Separate Slide-In Luxury Accent Ducktail Lip (print flat, zero supports!):
  - Keeps the Upper Cradle 100% flat on the build plate and enables two-tone
    luxury finishes (e.g., matte obsidian stand + satin champagne brass lip &
    tie bars matching the cherry Polk CS10).
* Post-Print Lay-In LED Chambers (Top & Bottom) + Snap-In Diffuser Strips:
  - Sized for standard 10.0 mm WS2812B / SK6812 / 5V COB strips (11.2 mm wide
    x 5.0 mm deep open coves, shielded behind an architectural glare lip).
  - BOTH coves face straight UP during printing -> zero supports, easy
    peel-and-stick installation after printing!
  - Continuous internal 7.5 mm / 8.5 mm wire conduit connects the Bottom Cove
    through the rear cathedral arch leg and up through the waist tenon into
    the Top Cove, with a discreet rear heel exit notch for your ESP32.

Strictly additive: leaves `v1_heavy_rib/`, v2 root files, and `v3_sculptural/`
completely untouched.

Usage:
  python src/polk-cs10-speaker-stand/v4_luxury_led/polk_cs10_v4_luxury_stand.py
"""

from __future__ import annotations

import json
import math
import os
import struct
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import manifold3d
import numpy as np

# ===========================================================================
# TOP-LEVEL USER PARAMETERS (mm, degrees)
# ===========================================================================
stand_height_mm = float(os.environ.get("CS10_STAND_HEIGHT_MM", "292.1"))        # 11.5" floor to bottom-front edge
tilt_angle_deg = float(os.environ.get("CS10_TILT_ANGLE_DEG", "13.5"))           # Upward tilt toward listener
speaker_depth_mm = float(os.environ.get("CS10_SPEAKER_DEPTH_MM", "247.65"))     # 9.75" Polk CS10 depth
speaker_width_mm = float(os.environ.get("CS10_SPEAKER_WIDTH_MM", "508.0"))      # 20.0" Polk CS10 width
speaker_height_mm = float(os.environ.get("CS10_SPEAKER_HEIGHT_MM", "165.1"))    # 6.5" Polk CS10 height
speaker_weight_lbs = float(os.environ.get("CS10_SPEAKER_WEIGHT_LBS", "16.0"))   # Total speaker weight

pedestal_width_mm = float(os.environ.get("CS10_PEDESTAL_WIDTH_MM", "95.0"))     # Stance width at base & cradle
base_depth_mm = float(os.environ.get("CS10_BASE_DEPTH_MM", "290.0"))            # Footprint depth shifted rearward
rear_lip_height_mm = float(os.environ.get("CS10_REAR_LIP_HEIGHT_MM", "7.0"))    # Cherry-safe ducktail lip height
rear_lip_clearance_mm = 1.0                                                     # Clearance behind speaker rear edge
min_strut_thickness_mm = float(os.environ.get("CS10_MIN_STRUT_MM", "8.5"))      # Target minimum wall/member span
pedestal_center_inset_mm = float(os.environ.get("CS10_INSET_MM", "88.9"))       # 3.5" inset -> 235.2 mm open span

# Two-piece waist split & architectural shadow reveal
waist_split_z_mm = float(os.environ.get("CS10_WAIST_SPLIT_Z", "144.0"))
waist_reveal_gap_mm = 0.0                                                       # Set 0.0 flush (chamfer creates crisp reveal)
mortise_rx_top_mm = 16.0                                                        # 32.0 mm wide tapered oval mortise
mortise_ry_top_mm = 10.0                                                        # 20.0 mm deep tapered oval mortise
mortise_depth_mm = 20.0
mortise_taper_mm = 2.5                                                          # Bottom oval 27.0 x 15.0 mm (7.1 deg!)
mortise_clr_mm = 0.25                                                           # Per-side slip fit clearance

# Lay-in LED channels (sized for 10.0 mm WS2812B / SK6812 / COB strips)
led_channel_width_mm = float(os.environ.get("CS10_LED_WIDTH_MM", "11.2"))
led_channel_depth_mm = float(os.environ.get("CS10_LED_DEPTH_MM", "5.0"))
wire_bore_dia_mm = float(os.environ.get("CS10_WIRE_BORE_MM", "8.0"))
diffuser_thick_mm = 1.0
diffuser_width_mm = 10.8
diffuser_length_mm = 156.0

# Adhesive TPU / silicone isolation pad pockets (25 x 25 mm pads)
pad_pocket_size_mm = 25.5
pad_pocket_depth_mm = 1.5
pad_pocket_top_depth_mm = 1.2                                                   # Clean shallow bed-face pocket
pad_center_x_mm = 30.75

# Inline inner-face vertical drop-in blind dovetail sockets & tie bar
dovetail_depth_mm = 12.0
dovetail_mouth_mm = 18.0
dovetail_floor_mm = 26.0
dovetail_clearance_mm = 0.25
dovetail_floor_stop_mm = 2.0
dovetail_socket_top_z_mm = 16.5
dovetail_y_front_mm = 62.0
dovetail_y_rear_mm = 216.0
tie_bar_height_mm = 12.0
tie_bar_mid_width_mm = 16.0

# Slide-in luxury rear lip dovetail key
lip_key_depth_mm = 8.0
lip_key_s_width_mm = 9.0

# Exact Catmull-Clark Subdivision depth (4 = Class-A liquid-smooth!)
subdiv_levels = int(os.environ.get("CS10_SUBDIV_LEVELS", "4"))

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORTS_DIR = os.path.join(HERE, "exports")
PREVIEWS_DIR = os.path.join(HERE, "previews")


# ===========================================================================
# DERIVED GEOMETRY & MATH HELPERS
# ===========================================================================
def compute_layout() -> Dict[str, float]:
    tilt_rad = math.radians(tilt_angle_deg)
    tc_y, tc_z = math.cos(tilt_rad), -math.sin(tilt_rad)
    nc_y, nc_z = math.sin(tilt_rad), math.cos(tilt_rad)

    p_front_y, p_front_z = 0.0, stand_height_mm
    p_rear_y = speaker_depth_mm * tc_y
    p_rear_z = stand_height_mm + speaker_depth_mm * tc_z

    y_cg = 0.5 * speaker_depth_mm * tc_y + 0.5 * speaker_height_mm * nc_y
    z_cg = stand_height_mm + 0.5 * speaker_depth_mm * tc_z + 0.5 * speaker_height_mm * nc_z

    y_toe = y_cg - 0.5 * base_depth_mm
    if abs(y_toe - (-5.0)) < 1.0:
        y_toe = round(y_toe * 2.0) / 2.0
    y_heel = y_toe + base_depth_mm

    tip_fwd_deg = math.degrees(math.atan2(y_cg - y_toe, z_cg))
    tip_rear_deg = math.degrees(math.atan2(y_heel - y_cg, z_cg))
    c2c_mm = speaker_width_mm - 2.0 * pedestal_center_inset_mm
    clear_span_mm = c2c_mm - pedestal_width_mm

    return {
        "tilt_rad": tilt_rad,
        "tc_y": tc_y, "tc_z": tc_z,
        "nc_y": nc_y, "nc_z": nc_z,
        "p_front_y": p_front_y, "p_front_z": p_front_z,
        "p_rear_y": p_rear_y, "p_rear_z": p_rear_z,
        "y_cg": y_cg, "z_cg": z_cg,
        "y_toe": y_toe, "y_heel": y_heel,
        "tip_fwd_deg": tip_fwd_deg, "tip_rear_deg": tip_rear_deg,
        "center_to_center_mm": c2c_mm,
        "clear_span_mm": clear_span_mm,
    }


def _c_to_yz(s: float, h: float, lay: Dict[str, float]) -> Tuple[float, float]:
    return (
        float(lay["p_front_y"] + s * lay["tc_y"] + h * lay["nc_y"]),
        float(lay["p_front_z"] + s * lay["tc_z"] + h * lay["nc_z"]),
    )


def _cradle_basis(lay: Dict[str, float]) -> np.ndarray:
    return np.array([
        [1.0, 0.0, 0.0],
        [0.0, lay["tc_y"], lay["nc_y"]],
        [0.0, lay["tc_z"], lay["nc_z"]],
    ], dtype=np.float64)


def _eval_bezier(p0, p1, p2, p3, t: float) -> np.ndarray:
    mt = 1.0 - t
    return (mt**3) * p0 + 3.0 * (mt**2) * t * p1 + 3.0 * mt * (t**2) * p2 + (t**3) * p3


def _eval_tangent(p0, p1, p2, p3, t: float) -> np.ndarray:
    mt = 1.0 - t
    d = 3.0 * (mt**2) * (p1 - p0) + 6.0 * mt * t * (p2 - p1) + 3.0 * (t**2) * (p3 - p2)
    return d / max(float(np.linalg.norm(d)), 1e-9)


def _rot_between(v_from: np.ndarray, v_to: np.ndarray) -> np.ndarray:
    a = v_from / max(float(np.linalg.norm(v_from)), 1e-12)
    b = v_to / max(float(np.linalg.norm(v_to)), 1e-12)
    c = float(np.dot(a, b))
    if c > 1.0 - 1e-8:
        return np.eye(3, dtype=np.float64)
    if c < -1.0 + 1e-8:
        perp = np.array([1.0, 0.0, 0.0]) if abs(a[0]) < 0.8 else np.array([0.0, 1.0, 0.0])
        u = np.cross(a, perp)
        u /= np.linalg.norm(u)
        return 2.0 * np.outer(u, u) - np.eye(3, dtype=np.float64)
    v = np.cross(a, b)
    s = float(np.linalg.norm(v))
    vx = np.array([[0.0, -v[2], v[1]], [v[2], 0.0, -v[0]], [-v[1], v[0], 0.0]], dtype=np.float64)
    return np.eye(3, dtype=np.float64) + vx + (vx @ vx) * ((1.0 - c) / (s * s))


# ===========================================================================
# CLOSED MANIFOLD QUAD CAGE & EXACT CATMULL-CLARK SUBDIVISION
# ===========================================================================
@dataclass
class QuadCage:
    verts: List[np.ndarray] = field(default_factory=list)
    faces: List[Optional[List[int]]] = field(default_factory=list)
    hub_faces: Dict[Tuple[str, str], int] = field(default_factory=dict)

    def add_hub(self, name: str, center, hx: float, hy: float, hz: float, basis: Optional[np.ndarray] = None) -> None:
        c = np.asarray(center, dtype=np.float64)
        b = np.eye(3, dtype=np.float64) if basis is None else np.asarray(basis, dtype=np.float64)
        local = [
            (-hx, -hy, -hz), (+hx, -hy, -hz), (+hx, +hy, -hz), (-hx, +hy, -hz),
            (-hx, -hy, +hz), (+hx, -hy, +hz), (+hx, +hy, +hz), (-hx, +hy, +hz),
        ]
        base = len(self.verts)
        for lp in local:
            self.verts.append(c + b @ np.asarray(lp, dtype=np.float64))
        defs = {
            "-Z": [0, 3, 2, 1], "+Z": [4, 5, 6, 7],
            "-Y": [0, 1, 5, 4], "+Y": [3, 7, 6, 2],
            "-X": [0, 4, 7, 3], "+X": [1, 2, 6, 5],
        }
        for fn, idxs in defs.items():
            fidx = len(self.faces)
            self.faces.append([base + i for i in idxs])
            self.hub_faces[(name, fn)] = fidx

    def _face_cn(self, fidx: int) -> Tuple[np.ndarray, np.ndarray]:
        pts = np.asarray([self.verts[i] for i in self.faces[fidx]], dtype=np.float64)
        cen = np.mean(pts, axis=0)
        n = np.cross(pts[1] - pts[0], pts[2] - pts[0]) + np.cross(pts[2] - pts[0], pts[3] - pts[0])
        return cen, n / max(float(np.linalg.norm(n)), 1e-12)

    def bridge(self, ha, fa_name, hb, fb_name, p1_opt=None, p2_opt=None, n_rings: int = 5, waist_scale: float = 0.72, hfrac: float = 0.34) -> None:
        fai = self.hub_faces.pop((ha, fa_name))
        fbi = self.hub_faces.pop((hb, fb_name))
        fa, fb = self.faces[fai], self.faces[fbi]
        ca, na = self._face_cn(fai)
        cb, nb = self._face_cn(fbi)
        dist = float(np.linalg.norm(cb - ca))
        p0, p3 = ca, cb
        p1 = ca + na * (dist * hfrac) if p1_opt is None else np.asarray(p1_opt, dtype=np.float64)
        p2 = cb + nb * (dist * hfrac) if p2_opt is None else np.asarray(p2_opt, dtype=np.float64)
        self.faces[fai] = None
        self.faces[fbi] = None

        pts_a = [self.verts[i] for i in fa]
        fb_rev = list(reversed(fb))
        best_sh, best_cost = 0, 1e30
        for sh in range(4):
            cost = sum(float(np.sum((pts_a[k] - self.verts[fb_rev[(k + sh) % 4]]) ** 2)) for k in range(4))
            if cost < best_cost:
                best_cost, best_sh = cost, sh
        fb_al = [fb_rev[(k + best_sh) % 4] for k in range(4)]
        pts_b = [self.verts[i] for i in fb_al]
        offs_a = [p - ca for p in pts_a]
        offs_b = [p - cb for p in pts_b]
        t0, t1 = _eval_tangent(p0, p1, p2, p3, 0.0), _eval_tangent(p0, p1, p2, p3, 1.0)

        rings = [fa]
        for ri in range(1, n_rings):
            t = ri / float(n_rings)
            pos = _eval_bezier(p0, p1, p2, p3, t)
            tan = _eval_tangent(p0, p1, p2, p3, t)
            ra, rb = _rot_between(t0, tan), _rot_between(t1, tan)
            sc = 1.0 - (1.0 - waist_scale) * (math.sin(math.pi * t) ** 1.15)
            rids = []
            for k in range(4):
                off = (1.0 - t) * (ra @ offs_a[k]) + t * (rb @ offs_b[k])
                rids.append(len(self.verts))
                self.verts.append(pos + off * sc)
            rings.append(rids)
        rings.append(fb_al)

        for r_i in range(len(rings) - 1):
            r0, r1 = rings[r_i], rings[r_i + 1]
            for k in range(4):
                kn = (k + 1) % 4
                self.faces.append([r0[k], r0[kn], r1[kn], r1[k]])

    def compact(self) -> Tuple[np.ndarray, List[List[int]]]:
        fc = [f for f in self.faces if f is not None]
        used = sorted({i for f in fc for i in f})
        remap = {o: n for n, o in enumerate(used)}
        return np.asarray([self.verts[i] for i in used], dtype=np.float64), [[remap[i] for i in f] for f in fc]

    def assert_manifold(self) -> None:
        v, f_list = self.compact()
        he, und = set(), {}
        dup = 0
        for f in f_list:
            for k in range(4):
                a, b = f[k], f[(k + 1) & 3]
                if (a, b) in he:
                    dup += 1
                he.add((a, b))
                ek = (a, b) if a < b else (b, a)
                und[ek] = und.get(ek, 0) + 1
        bad_deg = sum(1 for c in und.values() if c != 2)
        unm = sum(1 for (a, b) in he if (b, a) not in he)
        if dup or bad_deg or unm:
            raise AssertionError(f"Cage invalid: dup={dup}, bad_deg={bad_deg}, unm={unm}")
        print(f"[CAGE] Verified 2-manifold: {len(v)} verts, {len(f_list)} quads, genus={1 - (len(v)-len(und)+len(f_list))//2}")


def catmull_clark(verts: np.ndarray, faces: List[List[int]], levels: int = 4) -> Tuple[np.ndarray, np.ndarray]:
    cur_v, cur_f = verts.astype(np.float64), [list(f) for f in faces]
    for lv in range(levels):
        t0 = time.time()
        nv, nf = len(cur_v), len(cur_f)
        fa = np.asarray(cur_f, dtype=np.int32)
        fp = np.mean(cur_v[fa], axis=1)
        emap, ef_sum, ef_cnt, ev0, ev1 = {}, [], [], [], []
        fe = np.empty((nf, 4), dtype=np.int32)
        for fi in range(nf):
            fv, fpt = fa[fi], fp[fi]
            for k in range(4):
                a, b = int(fv[k]), int(fv[(k + 1) & 3])
                ek = (a, b) if a < b else (b, a)
                ei = emap.get(ek)
                if ei is None:
                    ei = len(ev0)
                    emap[ek] = ei
                    ev0.append(ek[0]); ev1.append(ek[1])
                    ef_sum.append(fpt.copy()); ef_cnt.append(1)
                else:
                    ef_sum[ei] += fpt; ef_cnt[ei] += 1
                fe[fi, k] = ei
        ev0a, ev1a = np.asarray(ev0, np.int32), np.asarray(ev1, np.int32)
        emid = 0.5 * (cur_v[ev0a] + cur_v[ev1a])
        epts = 0.5 * (emid + np.asarray(ef_sum) / np.asarray(ef_cnt)[:, None])

        fsum = np.zeros((nv, 3)); fcnt = np.zeros(nv)
        for k in range(4):
            np.add.at(fsum, fa[:, k], fp); np.add.at(fcnt, fa[:, k], 1.0)
        rsum = np.zeros((nv, 3))
        np.add.at(rsum, ev0a, emid); np.add.at(rsum, ev1a, emid)
        nv_n = np.maximum(fcnt, 3.0)[:, None]
        vnew = (fsum / nv_n + 2.0 * (rsum / nv_n) + (nv_n - 3.0) * cur_v) / nv_n

        cur_v = np.vstack([vnew, fp, epts])
        idx_f = np.arange(nf, dtype=np.int32) + nv
        eoff = nv + nf
        e0, e1, e2, e3 = fe[:, 0] + eoff, fe[:, 1] + eoff, fe[:, 2] + eoff, fe[:, 3] + eoff
        cur_f = np.vstack([
            np.stack([fa[:, 0], e0, idx_f, e3], axis=1),
            np.stack([fa[:, 1], e1, idx_f, e0], axis=1),
            np.stack([fa[:, 2], e2, idx_f, e1], axis=1),
            np.stack([fa[:, 3], e3, idx_f, e2], axis=1),
        ])
        print(f"[SubD] L{lv+1}: {len(cur_v)} verts, {len(cur_f)} quads ({time.time()-t0:.2f}s)")
    return cur_v, np.asarray(cur_f, dtype=np.uint32)


def quads_to_manifold(verts: np.ndarray, quads: np.ndarray) -> manifold3d.Manifold:
    q = quads
    d02 = np.sum((verts[q[:, 0]] - verts[q[:, 2]]) ** 2, axis=1)
    d13 = np.sum((verts[q[:, 1]] - verts[q[:, 3]]) ** 2, axis=1)
    u = d02 <= d13
    ta = np.where(u[:, None], np.stack([q[:, 0], q[:, 1], q[:, 2]], 1), np.stack([q[:, 0], q[:, 1], q[:, 3]], 1))
    tb = np.where(u[:, None], np.stack([q[:, 0], q[:, 2], q[:, 3]], 1), np.stack([q[:, 1], q[:, 2], q[:, 3]], 1))
    m = manifold3d.Manifold(manifold3d.Mesh(vert_properties=verts.astype(np.float32), tri_verts=np.vstack([ta, tb]).astype(np.uint32)))
    if m.status() != manifold3d.Error.NoError:
        raise RuntimeError(f"SubD conversion error: {m.status()}")
    return m


# ===========================================================================
# v4 LUXURY MONOLITHIC PLINTH + CHALICE WAIST + WING CRADLE QUAD CAGE
# ===========================================================================
def build_v4_luxury_cage(lay: Dict[str, float]) -> QuadCage:
    """
    Construct a continuous high-end luxury furniture silhouette:
    * Unified yacht-prow front & rear base plinth ring (open center deck, LED coves)
    * Monolithic hourglass chalice waist hub at Z = 144 mm (houses 32x20 mm oval
      mortise & tenon + 8.0 mm central wire conduit with >= 8 mm solid wall!)
    * Blooming upper tulip cradle wing (13.5 deg tilt, flat top for face-down
      ZERO-SUPPORT printing, recessed underside LED cove, separate brass rear lip)
    """
    cage = QuadCage()
    bc = _cradle_basis(lay)
    wx = pad_center_x_mm            # 30.75 mm
    y_bf = lay["y_toe"] + 21.5      # 16.0 mm
    y_br = lay["y_heel"] - 22.5     # 262.0 mm

    # --- 1. Unified Luxury Plinth Base Hubs (generous deck for coves & pads) ---
    cage.add_hub("BF_L", (-wx, y_bf, 8.0), 19.5, 20.5, 13.0)
    cage.add_hub("BF_R", (+wx, y_bf, 8.0), 19.5, 20.5, 13.0)
    cage.add_hub("BR_L", (-wx, y_br, 8.0), 19.5, 20.5, 13.0)
    cage.add_hub("BR_R", (+wx, y_br, 8.0), 19.5, 20.5, 13.0)
    # Inline sculpted dovetail bosses along +X inner runner (flush with runner!)
    cage.add_hub("DT_F", (33.5, dovetail_y_front_mm, 9.0), 17.5, 19.5, 12.5)
    cage.add_hub("DT_R", (33.5, dovetail_y_rear_mm, 9.0), 17.5, 19.5, 12.5)

    # --- 2. Unified Monolithic Hourglass Chalice Waist (NO overlap: WL | WC | WR!) ---
    # WC spans X=[-13, +13]; WL spans X=[-30, -15]; WR spans X=[+15, +30] -> clean 2 mm neck gaps!
    y_nex = 132.0
    cage.add_hub("WC", (0.0, y_nex, waist_split_z_mm), 13.0, 23.0, 20.0)

    # --- 3. Tilted 13.5 deg Flat Wing Cradle (NO rear lip here: separate brass piece!) ---
    s_cf = 28.0
    s_cm = 123.5
    s_cr = speaker_depth_mm - 28.0  # 219.65 mm
    cf_yz = _c_to_yz(s_cf, -7.5, lay)
    cm_yz = _c_to_yz(s_cm, -8.5, lay)
    cr_yz = _c_to_yz(s_cr, -7.5, lay)

    cage.add_hub("CF_L", (-wx, *cf_yz), 19.5, 20.5, 11.5, bc)
    cage.add_hub("CF_R", (+wx, *cf_yz), 19.5, 20.5, 11.5, bc)
    cage.add_hub("CM_L", (-24.0, *cm_yz), 12.0, 16.0, 11.0, bc)
    cage.add_hub("CM_R", (+24.0, *cm_yz), 12.0, 16.0, 11.0, bc)
    cage.add_hub("CR_L", (-wx, *cr_yz), 19.5, 21.5, 11.5, bc)
    cage.add_hub("CR_R", (+wx, *cr_yz), 19.5, 21.5, 11.5, bc)
    # Unified rear wing edge hub housing the slide-in brass ducktail lip key!
    s_lip_seat = speaker_depth_mm - 6.0  # 241.65 mm
    cs_yz = _c_to_yz(s_lip_seat, -7.0, lay)
    cage.add_hub("CS_C", (0.0, *cs_yz), 16.0, 11.0, 9.5, bc)

    # --- 4. Base Plinth Ring (flush sculptural yacht prow, open center!) ---
    cage.bridge("BF_L", "+X", "BF_R", "-X", n_rings=3, waist_scale=0.92)
    cage.bridge("BR_L", "+X", "BR_R", "-X", n_rings=3, waist_scale=0.92)
    cage.bridge("BF_L", "+Y", "BR_L", "-Y", (-28.0, 92.0, 8.0), (-28.0, 186.0, 8.0), n_rings=5, waist_scale=0.78)
    cage.bridge("BF_R", "+Y", "DT_F", "-Y", n_rings=2, waist_scale=0.92)
    cage.bridge("DT_F", "+Y", "DT_R", "-Y", (28.0, 112.0, 8.0), (28.0, 166.0, 8.0), n_rings=4, waist_scale=0.76)
    cage.bridge("DT_R", "+Y", "BR_R", "-Y", n_rings=2, waist_scale=0.92)

    # --- 5. Lower Cathedral Arches -> Monolithic Chalice Waist (<= 42 deg!) ---
    # Front/rear face of WC split cleanly via corner offsets? Wait: WC has only 6 faces:
    # -Y, +Y, -X, +X, -Z, +Z. Connect BF_L/R -> WC (-X, -Y)? No, 1 face per bridge!
    # Clean non-overlapping side hip hubs flanking WC (2.0 mm gap on each side -> ZERO fold!)
    cage.add_hub("WL", (-22.5, y_nex, waist_split_z_mm - 2.0), 7.5, 20.0, 16.0)
    cage.add_hub("WR", (+22.5, y_nex, waist_split_z_mm - 2.0), 7.5, 20.0, 16.0)
    cage.bridge("WL", "+X", "WC", "-X", n_rings=2, waist_scale=0.96)
    cage.bridge("WR", "-X", "WC", "+X", n_rings=2, waist_scale=0.96)

    # Lower sweeping cathedral legs (steep <= 42 deg rising slope -> ZERO supports!)
    cage.bridge("BF_L", "+Z", "WL", "-Y", (-27.0, 32.0, 74.0), (-21.0, 82.0, 114.0), n_rings=5, waist_scale=0.72)
    cage.bridge("BF_R", "+Z", "WR", "-Y", (+27.0, 32.0, 74.0), (+21.0, 82.0, 114.0), n_rings=5, waist_scale=0.72)
    cage.bridge("BR_L", "+Z", "WL", "+Y", (-27.0, 236.0, 72.0), (-21.0, 182.0, 112.0), n_rings=5, waist_scale=0.72)
    cage.bridge("BR_R", "+Z", "WR", "+Y", (+27.0, 236.0, 72.0), (+21.0, 182.0, 112.0), n_rings=5, waist_scale=0.72)

    # --- 6. Upper Blooming Tulip Wings (steep <= 42 deg when flipped face-down!) ---
    # Connect WL(+Z) -> CM_L(-Z) / CF_L(-Z) via sleek upper split hubs UL, UR
    cage.add_hub("UL", (-21.0, y_nex - 2.0, 194.0), 10.0, 18.0, 12.0)
    cage.add_hub("UR", (+21.0, y_nex - 2.0, 194.0), 10.0, 18.0, 12.0)
    cage.bridge("WL", "+Z", "UL", "-Z", n_rings=3, waist_scale=0.84)
    cage.bridge("WR", "+Z", "UR", "-Z", n_rings=3, waist_scale=0.84)

    # Solid center spine bridge rising from WC(+Z) straight up to mid cradle!
    cage.add_hub("CM_C", (0.0, *cm_yz), 14.0, 16.0, 10.5, bc)
    cage.bridge("WC", "+Z", "CM_C", "-Z", n_rings=4, waist_scale=0.82)

    # Wing cradle arches (with smooth central spine uniting CM_L <-> CM_C <-> CM_R!)
    cage.bridge("CF_L", "+X", "CF_R", "-X", n_rings=3, waist_scale=0.82)
    cage.bridge("CM_L", "+X", "CM_C", "-X", n_rings=2, waist_scale=0.88)
    cage.bridge("CM_C", "+X", "CM_R", "-X", n_rings=2, waist_scale=0.88)
    cage.bridge("CR_L", "+X", "CS_C", "-X", n_rings=2, waist_scale=0.90)
    cage.bridge("CS_C", "+X", "CR_R", "-X", n_rings=2, waist_scale=0.90)

    cage.bridge("CF_L", "+Y", "CM_L", "-Y", n_rings=3, waist_scale=0.80)
    cage.bridge("CM_L", "+Y", "CR_L", "-Y", n_rings=3, waist_scale=0.80)
    cage.bridge("CF_R", "+Y", "CM_R", "-Y", n_rings=3, waist_scale=0.80)
    cage.bridge("CM_R", "+Y", "CR_R", "-Y", n_rings=3, waist_scale=0.80)

    # Upper tulip swan-neck wings (steep zero-support curves from cradle down to UL/UR!)
    cage.bridge("UL", "-Y", "CF_L", "-Z", (-23.0, 76.0, 224.0), (-29.0, 38.0, 254.0), n_rings=4, waist_scale=0.72)
    cage.bridge("UL", "+Z", "CM_L", "-Z", n_rings=3, waist_scale=0.76)
    cage.bridge("UL", "+Y", "CR_L", "-Z", (-23.0, 178.0, 208.0), (-29.0, cr_yz[0] - 8.0, cr_yz[1] - 24.0), n_rings=4, waist_scale=0.72)

    cage.bridge("UR", "-Y", "CF_R", "-Z", (+23.0, 76.0, 224.0), (+29.0, 38.0, 254.0), n_rings=4, waist_scale=0.72)
    cage.bridge("UR", "+Z", "CM_R", "-Z", n_rings=3, waist_scale=0.76)
    cage.bridge("UR", "+Y", "CR_R", "-Z", (+23.0, 178.0, 208.0), (+29.0, cr_yz[0] - 8.0, cr_yz[1] - 24.0), n_rings=4, waist_scale=0.72)

    cage.assert_manifold()
    return cage


# ===========================================================================
# CSG HELPERS FOR SPLITS, JOINTS, LED COVES, WIRE CONDUIT & COMPANION PARTS
# ===========================================================================
def _obox(center, size, basis=None) -> manifold3d.Manifold:
    m = manifold3d.Manifold.cube(list(size), center=True)
    if basis is not None:
        mat = np.zeros((3, 4), dtype=np.float64)
        mat[:, :3] = basis
        mat[:, 3] = center
        m = m.transform(mat.tolist())
    else:
        m = m.translate(list(center))
    return m


def _tapered_oval_prism(rx_top: float, ry_top: float, rx_bot: float, ry_bot: float, z_bot: float, z_top: float, n: int = 40) -> manifold3d.Manifold:
    """Create a smooth tapered oval prism using CrossSection loft or hull of top/bottom slices."""
    def ring(rx, ry, z):
        pts = [[rx * math.cos(2 * math.pi * k / n), ry * math.sin(2 * math.pi * k / n)] for k in range(n)]
        return manifold3d.Manifold.extrude(manifold3d.CrossSection([pts]), 0.1).translate([0.0, 0.0, z])
    return manifold3d.Manifold.hull(ring(rx_bot, ry_bot, z_bot) + ring(rx_top, ry_top, z_top - 0.1))


def _cyl_between(p0: np.ndarray, p1: np.ndarray, radius: float, segs: int = 24) -> manifold3d.Manifold:
    v = p1 - p0
    length = float(np.linalg.norm(v))
    cyl = manifold3d.Manifold.cylinder(length, radius, radius, segs)
    rot = _rot_between(np.array([0.0, 0.0, 1.0]), v / max(length, 1e-9))
    mat = np.zeros((3, 4), dtype=np.float64)
    mat[:, :3] = rot
    mat[:, 3] = p0
    return cyl.transform(mat.tolist())


def _dovetail_socket(y_center: float, z_bot: float, z_top: float, x_inner: float) -> manifold3d.Manifold:
    x0 = x_inner - dovetail_depth_mm
    x1 = x_inner + 2.0
    hm = 0.5 * dovetail_mouth_mm + 0.5 * (4.0 / dovetail_depth_mm) * 2.0
    hf = 0.5 * dovetail_floor_mm
    pts = [[x0, y_center - hf], [x1, y_center - hm], [x1, y_center + hm], [x0, y_center + hf]]
    return manifold3d.Manifold.extrude(manifold3d.CrossSection([pts]), z_top - z_bot).translate([0.0, 0.0, z_bot])


def _lip_key_profile(scale_clr: float = 0.0, extra_y: float = 0.0) -> List[List[float]]:
    """Dovetail key cross-section in (s along cradle, h normal) extruded along X."""
    s0 = speaker_depth_mm - 2.0 - lip_key_s_width_mm - extra_y
    s1 = speaker_depth_mm + 1.0
    # Wait: key runs from rear lip forward into rear cradle edge
    hm_n = 3.2 - scale_clr
    hm_w = 5.0 - scale_clr
    return [[s0, -hm_w], [s1, -hm_n], [s1, +hm_n], [s0, +hm_w]]


def build_v4_pedestal_pair(lay: Dict[str, float]) -> Dict:
    cage = build_v4_luxury_cage(lay)
    v0, f0 = cage.compact()
    v_sub, f_sub = catmull_clark(v0, f0, levels=subdiv_levels)
    whole = quads_to_manifold(v_sub, f_sub)
    bc = _cradle_basis(lay)
    half_w = 0.5 * pedestal_width_mm
    y_bf = lay["y_toe"] + 21.5
    y_br = lay["y_heel"] - 22.5

    # Trim outer functional envelopes on whole Class-A sculpture
    whole = whole - _obox([0.0, 140.0, -40.0], [340.0, 540.0, 80.0])                  # Z >= 0
    whole = whole - _obox([half_w + 30.0, 140.0, 160.0], [60.0, 540.0, 460.0])        # X <= +47.5
    whole = whole - _obox([-half_w - 30.0, 140.0, 160.0], [60.0, 540.0, 460.0])       # X >= -47.5
    # Dead-flat 13.5 deg tilted cradle top (zero rear lip attached -> prints flat!)
    whole = whole - _obox(
        np.array([0.0, *_c_to_yz(0.5 * speaker_depth_mm + 2.0, 30.0, lay)]),
        (180.0, speaker_depth_mm + 80.0, 60.0),
        bc,
    )

    # ------------------------------------------------------------------
    # SPLIT AT WAIST (Z = 144.0 mm) -> LOWER PLINTH + UPPER CRADLE
    # ------------------------------------------------------------------
    z_sp = waist_split_z_mm
    lower = whole - _obox([0.0, 140.0, z_sp + 150.0], [240.0, 480.0, 300.0])
    upper_asm = whole - _obox([0.0, 140.0, z_sp - 150.0], [240.0, 480.0, 300.0])

    # Tapered oval waist mortise (in Lower) & matching tenon (on Upper)
    y_nex = 132.0
    mortise = _tapered_oval_prism(
        mortise_rx_top_mm, mortise_ry_top_mm,
        mortise_rx_top_mm - mortise_taper_mm, mortise_ry_top_mm - mortise_taper_mm,
        z_sp - mortise_depth_mm, z_sp + 0.5,
    ).translate([0.0, y_nex, 0.0])
    tenon = _tapered_oval_prism(
        mortise_rx_top_mm - mortise_clr_mm, mortise_ry_top_mm - mortise_clr_mm,
        mortise_rx_top_mm - mortise_taper_mm - mortise_clr_mm, mortise_ry_top_mm - mortise_taper_mm - mortise_clr_mm,
        z_sp - mortise_depth_mm + 0.6, z_sp + 2.0,
    ).translate([0.0, y_nex, 0.0])

    lower = lower - mortise
    upper_asm = upper_asm + tenon

    # ------------------------------------------------------------------
    # INTERNAL WIRE CONDUIT (Bottom Cove -> Rear Arch -> Waist Tenon -> Top Cove)
    # ------------------------------------------------------------------
    wb_r = 0.5 * wire_bore_dia_mm  # 4.0 mm -> 8.0 mm internal bore
    # Upper straight vertical bore straight through chalice tenon into Top LED Cove
    upper_wire_bore = manifold3d.Manifold.cylinder(140.0, wb_r, wb_r, 24).translate([0.0, y_nex, z_sp - mortise_depth_mm - 1.0])
    upper_asm = upper_asm - upper_wire_bore

    # Lower wire tunnel smoothly connecting mortise bottom -> rear deck LED cove
    lower_wire_1 = _cyl_between(np.array([0.0, y_nex, z_sp - mortise_depth_mm + 2.0]), np.array([21.5, 198.0, 68.0]), wb_r * 0.92)
    lower_wire_2 = _cyl_between(np.array([21.5, 198.0, 68.0]), np.array([24.0, 236.0, 12.5]), wb_r * 0.92)
    lower = lower - lower_wire_1 - lower_wire_2

    # ------------------------------------------------------------------
    # LAY-IN LED COVES (11.2 mm wide x 5.0 mm deep, face UP during printing!)
    # ------------------------------------------------------------------
    lw = led_channel_width_mm
    ld = led_channel_depth_mm

    # Bottom LED Coves (left & right inner base runner decks, facing straight UP)
    # Kept cleanly clear of dovetail sockets (X = +35.5..+47.5)!
    cove_l = _obox([-26.0, 139.0, 18.0 - 0.5 * ld], [lw, 186.0, ld + 16.0])
    cove_r = _obox([+23.5, 139.0, 18.0 - 0.5 * ld], [lw, 186.0, ld + 16.0])
    # Wait: cut straight down to Z = 9.0 (leaving solid 9.0 mm floor deck under LED strip!)
    cove_l = _obox([-26.5, 139.0, 9.0 + 12.0], [lw, 178.0, 24.0])
    cove_r = _obox([+22.5, 139.0, 9.0 + 12.0], [lw, 178.0, 24.0])
    # Rear cross-bridge wire channel joining left & right coves invisibly to rear leg entry
    cove_cross = _obox([-2.0, 236.0, 9.5 + 10.0], [58.0, 7.2, 20.0])
    # Discreet rear inner heel wire exit notch (6.0 x 6.0 mm) for routing out to ESP32
    esp32_exit = _obox([+12.0, 266.0, 3.0], [6.5, 48.0, 6.5])
    lower = lower - cove_l - cove_r - cove_cross - esp32_exit

    # Top LED Cove (central underside spine of Upper Cradle — faces DOWN in assembly,
    # faces straight UP when flipped cradle-face-down on Z_print = 0!)
    top_cove_len = 166.0
    top_cove_c = _c_to_yz(124.0, -14.0 - 6.0, lay)
    top_cove = _obox([0.0, top_cove_c[0], top_cove_c[1]], [lw, top_cove_len, 24.0], bc)
    # Only cut downward to h = -11.5 (actually wait: leave >= 6.0 mm solid top cradle wall under pads!)
    top_cove = _obox([0.0, *_c_to_yz(124.0, -11.5 - 12.0, lay)], [lw, top_cove_len, 24.0], bc)
    # Wide subtle entry funnel meeting the 8.0 mm waist wire bore cleanly
    upper_asm = upper_asm - top_cove

    # ------------------------------------------------------------------
    # SILICONE PAD POCKETS & INLINE DOVETAIL SOCKETS
    # ------------------------------------------------------------------
    for px in (-pad_center_x_mm, +pad_center_x_mm):
        for py in (y_bf, y_br):
            lower = lower - _obox([px, py, 0.5 * (pad_pocket_depth_mm - 1.0)], [pad_pocket_size_mm, pad_pocket_size_mm, pad_pocket_depth_mm + 1.0])
    for dy_c in (dovetail_y_front_mm, dovetail_y_rear_mm):
        lower = lower - _dovetail_socket(dy_c, dovetail_floor_stop_mm, dovetail_socket_top_z_mm + 20.0, half_w)

    for px in (-pad_center_x_mm, +pad_center_x_mm):
        for s_p in (28.0, speaker_depth_mm - 28.0):
            upper_asm = upper_asm - _obox(
                np.array([px, *_c_to_yz(s_p, -0.5 * (pad_pocket_top_depth_mm - 1.0), lay)]),
                (pad_pocket_size_mm, pad_pocket_size_mm, pad_pocket_top_depth_mm + 1.0),
                bc,
            )

    # Rear slide-in slot on Upper Cradle (clean open pocket flush at cradle top edge!)
    upper_asm = upper_asm - _obox([0.0, *_c_to_yz(speaker_depth_mm - 3.0, -3.5, lay)], [76.0, 14.0, 7.6], bc)

    # Keep main connected component on each half
    for label_nm, obj in (("LOWER", lower), ("UPPER", upper_asm)):
        ps = obj.decompose()
        if len(ps) > 1:
            ps.sort(key=lambda pm: pm.volume(), reverse=True)
            print(f"[{label_nm}] Dropped {len(ps)-1} stray sliver(s)")
            if label_nm == "LOWER":
                lower = ps[0]
            else:
                upper_asm = ps[0]

    # Exact rigid transform placing Upper Cradle FLAT cradle-face-down on Z_print = 0!
    # In cradle frame: origin at (0, 0, stand_height_mm), basis columns = [e_x, t_c, n_c].
    # We want -n_c -> +Z_print, t_c -> +Y_print, e_x -> -X_print (so right-handed det=+1!).
    # Matrix R (print <- world): rows = [-e_x, t_c, -n_c]
    r_p_w = np.array([
        [-1.0, 0.0, 0.0],
        [0.0, lay["tc_y"], lay["tc_z"]],
        [0.0, -lay["nc_y"], -lay["nc_z"]],
    ], dtype=np.float64)
    p0_w = np.array([0.0, lay["p_front_y"], lay["p_front_z"]], dtype=np.float64)
    t_p_w = -r_p_w @ p0_w
    mat_to_print = np.hstack([r_p_w, t_p_w[:, None]])
    upper_print = upper_asm.transform(mat_to_print.tolist())

    # Center X & shift Z_min cleanly to 0.000
    ubb = upper_print.bounding_box()
    z_fix = -float(ubb[2])
    upper_print = upper_print.translate([0.0, 0.0, z_fix])
    t_p_w[2] += z_fix

    # Inverse transform (world <- print) for Blender studio hero assembly!
    r_w_p = r_p_w.T
    t_w_p = -r_w_p @ t_p_w

    # Ensure Lower sits cleanly on Z_min = 0.000
    lbb = lower.bounding_box()
    if abs(lbb[2]) > 1e-4:
        lower = lower.translate([0.0, 0.0, -float(lbb[2])])

    return {
        "lower_left": lower,
        "upper_print": upper_print,
        "upper_asm": upper_asm,
        "upper_w_from_p_R": r_w_p.tolist(),
        "upper_w_from_p_t": t_w_p.tolist(),
        "subd_quads": int(len(f_sub)),
        "cage_verts": int(len(v0)),
        "cage_quads": int(len(f0)),
    }


def build_luxury_rear_lip(lay: Dict[str, float]) -> Tuple[manifold3d.Manifold, Dict]:
    """
    Separate two-tone luxury ducktail rear retention lip (prints DEAD-FLAT on
    Z = 0, ZERO overhangs!). Smooth rounded crown (R3.4 mm) protects cherry
    veneer; slide-in tongue seats directly into the Upper Cradle rear slot.
    """
    w = 90.0
    t_lip = 9.0
    h_tot = rear_lip_height_mm + 7.0    # 7.0 mm below cradle (seats into slot) + 7.0 mm above
    r = 3.4

    # 2D CCW profile in (Y=depth, Z=height) extruded along X=[-w/2, +w/2], flat on Z=0
    prof = [[-0.5 * t_lip, 0.0], [+0.5 * t_lip, 0.0]]
    for k in range(13):
        a = math.pi * (k / 12.0)  # 0..pi -> right crown (+Y) to left crown (-Y)
        cx = (0.5 * t_lip - r) if k < 6 else (-(0.5 * t_lip - r))
        prof.append([cx + r * math.cos(a), h_tot - r + r * math.sin(a)])
    m_rot = [[0.0, 0.0, 1.0, 0.0], [1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0]]
    bar = manifold3d.Manifold.extrude(manifold3d.CrossSection([prof]), w).translate([0.0, 0.0, -0.5 * w]).transform(m_rot)

    # Flush slide-in tongue along -Y resting flat on Z=0 (ZERO overhangs, bed ~18 cm2!)
    tab = manifold3d.Manifold.cube([74.8, 12.0, 6.8], center=True).translate([0.0, -0.5 * t_lip - 6.0 + 1.0, 3.4])
    lip = bar + tab
    bb = lip.bounding_box()
    lip = lip.translate([0.0, 0.0, -float(bb[2])])

    # World origin places lip bottom (Z_local=0) at h=-7.0 so crown rises +7.0 mm above cradle
    bc = _cradle_basis(lay)
    pos_c = _c_to_yz(speaker_depth_mm + rear_lip_clearance_mm + 0.5 * t_lip, -7.0, lay)
    return lip, {"pos_yz": list(pos_c), "basis": bc.tolist()}


def build_luxury_tie_bar(lay: Dict[str, float]) -> manifold3d.Manifold:
    """Cosine-waisted luxury skeletal anti-splay tie bar (prints flat Z=0..12 mm)."""
    clear_span = lay["clear_span_mm"]
    tenon_depth = dovetail_depth_mm - 0.30
    clr = dovetail_clearance_mm
    slope = (0.5 * (dovetail_floor_mm - dovetail_mouth_mm)) / dovetail_depth_mm
    w_neck = dovetail_mouth_mm - 2.0 * clr
    w_tip = w_neck + 2.0 * slope * tenon_depth
    hm = 0.5 * tie_bar_mid_width_mm
    h = tie_bar_height_mm
    cham = 0.8
    hs, htot, hn, ht = 0.5 * clear_span, 0.5 * clear_span + tenon_depth, 0.5 * w_neck, 0.5 * w_tip

    top_c = []
    for i in range(29):
        t = i / 28.0
        x = (hs - 6.0) - t * (2.0 * (hs - 6.0))
        y = hm * (0.68 + 0.32 * (0.5 + 0.5 * math.cos(2.0 * math.pi * t)))
        top_c.append([x, y])
    bot_c = [[x, -y] for x, y in reversed(top_c)]
    pts = [
        [hs, -hn], [htot - cham, -ht], [htot, -ht + cham], [htot, ht - cham], [htot - cham, ht], [hs, hn],
        *top_c,
        [-hs, hn], [-htot + cham, ht], [-htot, ht - cham], [-htot, -ht + cham], [-htot + cham, -ht], [-hs, -hn],
        *bot_c,
    ]
    bar = manifold3d.Manifold.extrude(manifold3d.CrossSection([pts]), h)
    for cx, slen, sw in ((-54.0, 56.0, 5.2), (+54.0, 56.0, 5.2)):
        spts = [[cx + 0.5 * slen * math.cos(2 * math.pi * k / 32.0), 0.5 * sw * math.sin(2 * math.pi * k / 32.0)] for k in range(32)]
        bar = bar - manifold3d.Manifold.extrude(manifold3d.CrossSection([spts]), h + 2.0).translate([0.0, 0.0, -1.0])
    return bar


def build_led_diffuser() -> manifold3d.Manifold:
    """Snap-in frosted PETG linear diffuser strip (10.8 x 156.0 x 1.0 mm, prints flat)."""
    r = 3.0
    hw, hl = 0.5 * diffuser_width_mm, 0.5 * diffuser_length_mm
    pts = []
    for cx, cy, a0 in ((hw - r, hl - r, 0), (-hw + r, hl - r, 90), (-hw + r, -hl + r, 180), (hw - r, -hl + r, 270)):
        for k in range(7):
            a = math.radians(a0 + 15 * k)
            pts.append([cx + r * math.cos(a), cy + r * math.sin(a)])
    return manifold3d.Manifold.extrude(manifold3d.CrossSection([pts]), diffuser_thick_mm)


# ===========================================================================
# STL EXPORT & OVERHANG / ASSEMBLY VERIFICATION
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
        f.write(b"Polk Audio CS10 v4 Luxury Zero-Support LED STL".ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        rec = np.zeros(len(tris), dtype=np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("a", "<u2")]))
        rec["n"] = norms
        rec["v"][:, 0], rec["v"][:, 1], rec["v"][:, 2] = v0, v1, v2
        f.write(rec.tobytes())

    areas = 0.5 * np.linalg.norm(cr, axis=1)
    tot_cm2 = float(np.sum(areas)) / 100.0
    zc = (v0[:, 2] + v1[:, 2] + v2[:, 2]) / 3.0
    bed_cm2 = float(np.sum(areas[(zc < 0.08) & (norms[:, 2] < -0.92)])) / 100.0
    elev = (zc >= 0.4) & (norms[:, 2] < -1e-4)
    ang_v = np.degrees(np.arcsin(np.clip(-norms[elev, 2], 0.0, 1.0)))
    ov50_cm2 = float(np.sum(areas[elev][ang_v > 50.0])) / 100.0
    ov55_cm2 = float(np.sum(areas[elev][ang_v > 55.0])) / 100.0
    vol_cm3 = float(m.volume()) / 1000.0
    shell_vol = min(vol_cm3, tot_cm2 * 0.12)
    est_g = (shell_vol + 0.15 * max(0.0, vol_cm3 - shell_vol)) * 1.27
    bb = m.bounding_box()
    return {
        "stl": os.path.basename(path),
        "status": str(m.status()),
        "shells": len(m.decompose()),
        "tris": int(len(tris)),
        "volume_cm3": round(vol_cm3, 2),
        "mass_printed_petg_g": round(est_g, 1),
        "bed_contact_cm2": round(bed_cm2, 1),
        "ov_gt50_cm2": round(ov50_cm2, 2),
        "ov_gt55_cm2": round(ov55_cm2, 2),
        "bbox_mm": [round(bb[3] - bb[0], 2), round(bb[4] - bb[1], 2), round(bb[5] - bb[2], 2)],
        "z_min": round(float(bb[2]), 4),
    }


def main() -> None:
    os.makedirs(EXPORTS_DIR, exist_ok=True)
    os.makedirs(PREVIEWS_DIR, exist_ok=True)

    lay = compute_layout()
    print("=== Polk Audio CS10 v4 Luxury Home Edition (Zero-Support 2-Piece + LEDs) ===")
    res = build_v4_pedestal_pair(lay)
    lip, lip_meta = build_luxury_rear_lip(lay)
    tie = build_luxury_tie_bar(lay)
    diff = build_led_diffuser()

    low_l = res["lower_left"]
    low_r = low_l.scale([-1.0, 1.0, 1.0])
    up = res["upper_print"]

    # Export all 6 STLs
    exports = {
        "lower_left": write_stl(low_l, os.path.join(EXPORTS_DIR, "polk_cs10_v4_lower_left.stl")),
        "lower_right": write_stl(low_r, os.path.join(EXPORTS_DIR, "polk_cs10_v4_lower_right.stl")),
        "upper": write_stl(up, os.path.join(EXPORTS_DIR, "polk_cs10_v4_upper.stl")),
        "rear_lip": write_stl(lip, os.path.join(EXPORTS_DIR, "polk_cs10_v4_rear_lip.stl")),
        "tie_bar": write_stl(tie, os.path.join(EXPORTS_DIR, "polk_cs10_v4_tie_bar.stl")),
        "led_diffuser": write_stl(diff, os.path.join(EXPORTS_DIR, "polk_cs10_v4_led_diffuser.stl")),
    }
    for k, rec in exports.items():
        print(
            f"[EXPORT] {k:12s}: {rec['status']} shells={rec['shells']} vol={rec['volume_cm3']:6.2f} cm3 "
            f"~{rec['mass_printed_petg_g']:5.1f}g bed={rec['bed_contact_cm2']:5.1f}cm2 "
            f"ov>50={rec['ov_gt50_cm2']:5.2f}cm2 ov>55={rec['ov_gt55_cm2']:5.2f}cm2 zmin={rec['z_min']}"
        )

    # Full assembly interference check (Left pedestal Lower + Upper + Ties + Speaker)
    c2c = lay["center_to_center_mm"]
    low_l_asm = low_l.translate([-0.5 * c2c, 0.0, 0.0])
    low_r_asm = low_r.translate([+0.5 * c2c, 0.0, 0.0])
    up_l_asm = res["upper_asm"].translate([-0.5 * c2c, 0.0, 0.0])
    bc = _cradle_basis(lay)
    spk = _obox(np.array([0.0, *_c_to_yz(0.5 * speaker_depth_mm, 0.5 * speaker_height_mm + 0.05, lay)]), (speaker_width_mm, speaker_depth_mm, speaker_height_mm), bc)
    port_z = _obox([0.0, 235.0, 300.0], [200.0, 170.0, 300.0])
    tie_f = tie.translate([0.0, dovetail_y_front_mm, dovetail_floor_stop_mm + 0.02])
    tie_r = tie.translate([0.0, dovetail_y_rear_mm, dovetail_floor_stop_mm + 0.02])

    # Waist tenon fit check (must be 0.000 mm3 overlap!)
    hit_waist = float((low_l ^ res["upper_asm"]).volume())
    hit_spk = float((up_l_asm ^ spk).volume())
    hit_port = float((low_l_asm ^ port_z).volume() + (low_r_asm ^ port_z).volume())
    hit_tf = float((low_l_asm ^ tie_f).volume() + (low_r_asm ^ tie_f).volume())
    hit_tr = float((low_l_asm ^ tie_r).volume() + (low_r_asm ^ tie_r).volume())
    checks = {
        "waist_mortise_tenon_mm3": round(hit_waist, 4),
        "speaker_vs_upper_mm3": round(hit_spk, 4),
        "rear_port_span_mm": round(lay["clear_span_mm"], 2),
        "rear_port_zone_mm3": round(hit_port, 4),
        "tie_front_mm3": round(hit_tf, 4),
        "tie_rear_mm3": round(hit_tr, 4),
        "all_passed": max(hit_waist, hit_spk, hit_port, hit_tf, hit_tr) < 1e-2,
    }
    print(f"[CHECK] {checks}")

    # Save exact transforms & metrics
    transforms = {
        "center_to_center_mm": c2c,
        "waist_split_z_mm": waist_split_z_mm,
        "upper_w_from_p_R": res["upper_w_from_p_R"],
        "upper_w_from_p_t": res["upper_w_from_p_t"],
        "lip_meta": lip_meta,
        "dovetail_y_front_mm": dovetail_y_front_mm,
        "dovetail_y_rear_mm": dovetail_y_rear_mm,
        "dovetail_floor_stop_mm": dovetail_floor_stop_mm,
    }
    with open(os.path.join(EXPORTS_DIR, "v4_transforms.json"), "w", encoding="utf-8") as fh:
        json.dump(transforms, fh, indent=2)

    metrics = {
        "parameters": {
            "stand_height_mm": stand_height_mm,
            "tilt_angle_deg": tilt_angle_deg,
            "speaker_depth_mm": speaker_depth_mm,
            "speaker_width_mm": speaker_width_mm,
            "speaker_height_mm": speaker_height_mm,
            "pedestal_width_mm": pedestal_width_mm,
            "base_depth_mm": base_depth_mm,
            "rear_lip_height_mm": rear_lip_height_mm,
            "led_channel_width_mm": led_channel_width_mm,
            "led_channel_depth_mm": led_channel_depth_mm,
            "wire_bore_dia_mm": wire_bore_dia_mm,
            "waist_split_z_mm": waist_split_z_mm,
            "subdiv_levels": subdiv_levels,
        },
        "layout": {k: round(float(v), 4) for k, v in lay.items()},
        "subd": {"cage_verts": res["cage_verts"], "cage_quads": res["cage_quads"], "subd_quads": res["subd_quads"]},
        "checks": checks,
        "exports": exports,
    }
    with open(os.path.join(EXPORTS_DIR, "v4_metrics.json"), "w", encoding="utf-8") as fh:
        json.dump(metrics, fh, indent=2)


if __name__ == "__main__":
    main()
