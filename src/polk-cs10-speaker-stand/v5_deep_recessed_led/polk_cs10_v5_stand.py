#!/usr/bin/env python3
"""
Polk Audio CS10 v5 Diffuser-Free Deep-Recessed LED & Rear-Exit Wiring Edition
=============================================================================

Refines v4's two-piece luxury Catmull-Clark Level-4 SubD architecture with:
* Deep-Recessed Downward Top LED Baffle (11.2 mm wide x 11.5 mm deep, 64.0 deg
  optical glare cutoff) carved inside a continuous sculpted central keel on the
  Upper Cradle — hides raw 10 mm WS2812B / SK6812 / COB strips from direct line
  of sight with NO diffuser required!
* Deep-Recessed Upward Bottom LED Baffles (11.2 mm wide x 9.5 mm deep, 59.5 deg
  optical glare cutoff) inside deepened Lower Plinth runner decks.
* Clean Dead-Center Self-Supporting 8.0 mm Teardrop Rear-Exit Wire Bores:
  - Upper Cradle rear hole exits straight out the center back below the satin
    brass ducktail rear lip slot (never pinched by the lip!).
  - Lower Base rear heel hole exits dead-center straight out the back heel.
  - Internal 8.0 mm waist conduit is ALSO preserved so you can either run a
    single hidden cable bottom-to-top OR independent rear-exit feeds straight
    to your ESP32 behind the Polk Audio CS10!

Strictly additive: leaves `v1_heavy_rib/`, v2 root files, `v3_sculptural/`, and
`v4_luxury_led/` completely untouched.

Usage:
  python src/polk-cs10-speaker-stand/v5_deep_recessed_led/polk_cs10_v5_stand.py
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

pedestal_width_mm = float(os.environ.get("CS10_PEDESTAL_WIDTH_MM", "95.0"))
base_depth_mm = float(os.environ.get("CS10_BASE_DEPTH_MM", "290.0"))
rear_lip_height_mm = float(os.environ.get("CS10_REAR_LIP_HEIGHT_MM", "7.0"))
rear_lip_clearance_mm = 1.0
min_strut_thickness_mm = float(os.environ.get("CS10_MIN_STRUT_MM", "8.5"))
pedestal_center_inset_mm = float(os.environ.get("CS10_INSET_MM", "88.9"))

# Two-piece hourglass waist split & tapered oval mortise/tenon (PETG calibrated)
waist_split_z_mm = 144.0
mortise_rx_top_mm = 16.0
mortise_ry_top_mm = 10.0
mortise_depth_mm = 20.0
mortise_taper_mm = 2.5
mortise_clr_mm = 0.35
mortise_bottom_clr_mm = 1.2
mortise_leadin_mm = 0.8

# Zero-glue drop-in mechanical dovetail rear lip lock (PETG calibrated)
lip_bar_width_mm = 90.0
lip_bar_thick_mm = 9.0
lip_dovetail_neck_mm = 12.0                                                     # Rear pocket mouth width
lip_dovetail_head_mm = 19.0                                                     # Flared inner head width (18.1 deg inc.)
lip_dovetail_len_mm = 22.0
lip_dovetail_depth_mm = 6.4                                                     # Pocket h = 0.0..-6.4 mm
lip_dovetail_clr_mm = 0.40                                                      # True perpendicular PETG flank clr/side
lip_rear_gap_mm = 0.30                                                          # Cradle step pocket reference (do not change!)
lip_bar_extra_rear_gap_mm = 0.15                                                # Extra bar-face clr -> 0.45 mm total gap to cradle step
lip_front_clr_mm = 0.45                                                         # End clearance at flared nose
lip_tongue_thick_mm = 5.8                                                       # 0.60 mm sub-flush below h=0 plane
lip_elephant_chamfer_mm = 0.60                                                  # Smooth 45 deg miter bottom lead-in bevel (no convex hull!)

# Diffuser-free deep-recessed LED baffles (10.0 mm WS2812B / SK6812 / COB)
led_channel_width_mm = 11.4                                                     # +0.70 mm/side PETG slip & solder clr
top_led_depth_mm = 11.5                                                         # 63.6 deg glare cutoff!
top_led_ceiling_mm = 6.0                                                        # Solid cradle top under CS10
bottom_led_depth_mm = 9.5                                                       # 59.0 deg glare cutoff!
bottom_led_floor_mm = 6.5                                                       # Solid plinth floor
wire_bore_dia_mm = 8.0                                                          # Self-supporting teardrop rear exits
upper_rear_bore_h_mm = -12.6                                                    # 2.20 mm solid bulkhead below lip pocket

# Snap-in frosted bottom LED diffusers (PETG calibrated, zero supports)
bot_snap_groove_depth_mm = 0.85                                                 # 45 deg V-groove widening 5.70->6.55 mm
bot_diffuser_width_mm = 10.90                                                   # 0.25 mm/side throat clr in 11.40 mm slot
bot_diffuser_len_mm = 177.2                                                     # 0.40 mm/end clr in 178.0 mm slot
bot_diffuser_lens_mm = 1.20                                                     # Optical translucent PETG thickness
bot_diffuser_leg_h_mm = 3.60                                                    # Total height 4.80 mm
bot_diffuser_leg_wall_mm = 1.10                                                 # Compliant PETG spring clip wall
bot_diffuser_bead_out_mm = 0.70                                                 # +0.45 mm/side lock past 5.70 throat
bot_diffuser_seated_top_z_mm = 20.30                                            # Recessed 1.3..3.4 mm below rim

# Silicone / TPU isolation pad pockets (25 x 25 mm pads)
pad_pocket_size_mm = 25.8                                                       # +0.40 mm/side PETG clearance
pad_pocket_depth_mm = 1.5
pad_pocket_top_depth_mm = 1.2
pad_center_x_mm = 30.75

# Inline blind vertical dovetail sockets & anti-splay tie bar (PETG calibrated)
dovetail_depth_mm = 12.0
dovetail_mouth_mm = 18.0
dovetail_floor_mm = 26.0
dovetail_clearance_mm = 0.50                                                    # True perpendicular PETG flank clr/side (fixed slope)
dovetail_end_clr_mm = 0.65                                                      # End clearance to socket floor
tie_elephant_chamfer_mm = 0.80                                                  # 45 deg bottom lead-in + elephant's foot bevel
dovetail_floor_stop_mm = 2.0
dovetail_y_front_mm = 62.0
dovetail_y_rear_mm = 216.0
dovetail_socket_top_z_mm = 17.5
tie_bar_height_mm = 12.0
tie_bar_mid_width_mm = 16.0

subdiv_levels = int(os.environ.get("CS10_SUBDIV_LEVELS", "4"))

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORTS_DIR = os.path.join(HERE, "exports")
PREVIEWS_DIR = os.path.join(HERE, "previews")


# ===========================================================================
# GEOMETRY & MATH HELPERS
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
    return {
        "tilt_rad": tilt_rad, "tc_y": tc_y, "tc_z": tc_z, "nc_y": nc_y, "nc_z": nc_z,
        "p_front_y": p_front_y, "p_front_z": p_front_z, "p_rear_y": p_rear_y, "p_rear_z": p_rear_z,
        "y_cg": y_cg, "z_cg": z_cg, "y_toe": y_toe, "y_heel": y_heel,
        "tip_fwd_deg": math.degrees(math.atan2(y_cg - y_toe, z_cg)),
        "tip_rear_deg": math.degrees(math.atan2(y_heel - y_cg, z_cg)),
        "center_to_center_mm": speaker_width_mm - 2.0 * pedestal_center_inset_mm,
        "clear_span_mm": (speaker_width_mm - 2.0 * pedestal_center_inset_mm) - pedestal_width_mm,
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
        u = np.cross(a, perp); u /= np.linalg.norm(u)
        return 2.0 * np.outer(u, u) - np.eye(3, dtype=np.float64)
    v = np.cross(a, b); s = float(np.linalg.norm(v))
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
        raise RuntimeError(f"SubD error: {m.status()}")
    return m


# ===========================================================================
# v5 QUAD CAGE WITH DEEPENED CENTRAL UNDERSIDE KEEL & BASE PLINTH DECK
# ===========================================================================
def build_v5_cage(lay: Dict[str, float]) -> QuadCage:
    cage = QuadCage()
    bc = _cradle_basis(lay)
    wx = pad_center_x_mm            # 30.75 mm
    y_bf = lay["y_toe"] + 21.5      # 16.0 mm
    y_br = lay["y_heel"] - 22.5     # 262.0 mm

    # --- 1. Deepened Lower Plinth Base (Z = 0..17 mm deck for 9.5 mm deep LED baffles!) ---
    cage.add_hub("BF_L", (-wx, y_bf, 9.5), 19.5, 20.5, 14.5)
    cage.add_hub("BF_R", (+wx, y_bf, 9.5), 19.5, 20.5, 14.5)
    cage.add_hub("BR_L", (-wx, y_br, 9.5), 19.5, 20.5, 14.5)
    cage.add_hub("BR_R", (+wx, y_br, 9.5), 19.5, 20.5, 14.5)
    cage.add_hub("DT_F", (29.5, dovetail_y_front_mm, 10.5), 21.0, 20.0, 14.5)
    cage.add_hub("DT_R", (29.5, dovetail_y_rear_mm, 10.5), 21.0, 20.0, 14.5)

    # --- 2. Non-Overlapping Monolithic Chalice Waist (WL | WC | WR!) ---
    y_nex = 132.0
    cage.add_hub("WC", (0.0, y_nex, waist_split_z_mm), 13.0, 23.0, 20.0)
    cage.add_hub("WL", (-22.5, y_nex, waist_split_z_mm - 2.0), 7.5, 20.0, 16.0)
    cage.add_hub("WR", (+22.5, y_nex, waist_split_z_mm - 2.0), 7.5, 20.0, 16.0)
    cage.bridge("WL", "+X", "WC", "-X", n_rings=2, waist_scale=0.96)
    cage.bridge("WR", "-X", "WC", "+X", n_rings=2, waist_scale=0.96)

    # --- 3. Upper Tulip Wing Cradle with Continuous Deep Central Keel (CF_C <-> CM_C <-> CS_C) ---
    s_cf = 28.0
    s_cm = 123.5
    s_cr = speaker_depth_mm - 28.0  # 219.65 mm
    s_lip_seat = speaker_depth_mm - 6.0  # 241.65 mm

    cf_yz = _c_to_yz(s_cf, -8.5, lay)
    cm_yz = _c_to_yz(s_cm, -10.5, lay)
    cr_yz = _c_to_yz(s_cr, -8.5, lay)
    cs_yz = _c_to_yz(s_lip_seat, -10.5, lay)

    cage.add_hub("CF_L", (-wx, *cf_yz), 19.5, 20.5, 11.5, bc)
    cage.add_hub("CF_R", (+wx, *cf_yz), 19.5, 20.5, 11.5, bc)
    cage.add_hub("CM_L", (-24.0, *cm_yz), 11.5, 16.0, 11.0, bc)
    cage.add_hub("CM_R", (+24.0, *cm_yz), 11.5, 16.0, 11.0, bc)
    cage.add_hub("CR_L", (-wx, *cr_yz), 19.5, 21.5, 11.5, bc)
    cage.add_hub("CR_R", (+wx, *cr_yz), 19.5, 21.5, 11.5, bc)

    # Continuous Deep Central Underside Keel (hosts 11.2 x 11.5 mm downward LED baffle
    # + 8.0 mm dead-center rear exit bore cleanly BELOW the brass lip slot!)
    cage.add_hub("CF_C", (0.0, *_c_to_yz(s_cf + 4.0, -10.0, lay)), 11.0, 12.0, 11.5, bc)
    cage.add_hub("CM_C", (0.0, *cm_yz), 11.0, 16.0, 12.5, bc)
    cage.add_hub("CS_C", (0.0, *cs_yz), 11.5, 14.0, 12.5, bc)

    # --- 4. Base Plinth Ring (solid deepened runners) ---
    cage.bridge("BF_L", "+X", "BF_R", "-X", n_rings=3, waist_scale=0.92)
    cage.bridge("BR_L", "+X", "BR_R", "-X", n_rings=3, waist_scale=0.92)
    cage.bridge("BF_L", "+Y", "BR_L", "-Y", (-28.0, 92.0, 10.8), (-28.0, 186.0, 10.8), n_rings=5, waist_scale=0.92)
    cage.bridge("BF_R", "+Y", "DT_F", "-Y", n_rings=2, waist_scale=0.92)
    cage.bridge("DT_F", "+Y", "DT_R", "-Y", (27.0, 112.0, 10.8), (27.0, 166.0, 10.8), n_rings=4, waist_scale=0.92)
    cage.bridge("DT_R", "+Y", "BR_R", "-Y", n_rings=2, waist_scale=0.92)

    # --- 5. Lower Cathedral Arches -> Waist ---
    cage.bridge("BF_L", "+Z", "WL", "-Y", (-27.0, 32.0, 74.0), (-22.0, 82.0, 114.0), n_rings=5, waist_scale=0.72)
    cage.bridge("BF_R", "+Z", "WR", "-Y", (+27.0, 32.0, 74.0), (+22.0, 82.0, 114.0), n_rings=5, waist_scale=0.72)
    cage.bridge("BR_L", "+Z", "WL", "+Y", (-27.0, 236.0, 72.0), (-22.0, 182.0, 112.0), n_rings=5, waist_scale=0.72)
    cage.bridge("BR_R", "+Z", "WR", "+Y", (+27.0, 236.0, 72.0), (+22.0, 182.0, 112.0), n_rings=5, waist_scale=0.72)

    # --- 6. Upper Tulip Split Hubs & Central Keel Spine ---
    cage.add_hub("UL", (-21.0, y_nex - 2.0, 194.0), 10.0, 18.0, 12.0)
    cage.add_hub("UR", (+21.0, y_nex - 2.0, 194.0), 10.0, 18.0, 12.0)
    cage.bridge("WL", "+Z", "UL", "-Z", n_rings=3, waist_scale=0.84)
    cage.bridge("WR", "+Z", "UR", "-Z", n_rings=3, waist_scale=0.84)
    cage.bridge("WC", "+Z", "CM_C", "-Z", n_rings=4, waist_scale=0.86)

    # Continuous central keel longitudinally (CF_C <-> CM_C <-> CS_C) — ZERO sidewall breakthrough!
    cage.bridge("CF_C", "+Y", "CM_C", "-Y", n_rings=4, waist_scale=0.95)
    cage.bridge("CM_C", "+Y", "CS_C", "-Y", n_rings=4, waist_scale=0.95)

    # Lateral cradle cross-wings
    cage.bridge("CF_L", "+X", "CF_C", "-X", n_rings=2, waist_scale=0.90)
    cage.bridge("CF_C", "+X", "CF_R", "-X", n_rings=2, waist_scale=0.90)
    cage.bridge("CM_L", "+X", "CM_C", "-X", n_rings=2, waist_scale=0.90)
    cage.bridge("CM_C", "+X", "CM_R", "-X", n_rings=2, waist_scale=0.90)
    cage.bridge("CR_L", "+X", "CS_C", "-X", n_rings=2, waist_scale=0.90)
    cage.bridge("CS_C", "+X", "CR_R", "-X", n_rings=2, waist_scale=0.90)

    # Longitudinal outer cradle wings
    cage.bridge("CF_L", "+Y", "CM_L", "-Y", n_rings=3, waist_scale=0.82)
    cage.bridge("CM_L", "+Y", "CR_L", "-Y", n_rings=3, waist_scale=0.82)
    cage.bridge("CF_R", "+Y", "CM_R", "-Y", n_rings=3, waist_scale=0.82)
    cage.bridge("CM_R", "+Y", "CR_R", "-Y", n_rings=3, waist_scale=0.82)

    # Upper tulip swan-neck wings
    cage.bridge("UL", "-Y", "CF_L", "-Z", (-23.0, 76.0, 224.0), (-29.0, 38.0, 254.0), n_rings=4, waist_scale=0.72)
    cage.bridge("UL", "+Z", "CM_L", "-Z", n_rings=3, waist_scale=0.76)
    cage.bridge("UL", "+Y", "CR_L", "-Z", (-23.0, 178.0, 208.0), (-29.0, cr_yz[0] - 8.0, cr_yz[1] - 24.0), n_rings=4, waist_scale=0.72)

    cage.bridge("UR", "-Y", "CF_R", "-Z", (+23.0, 76.0, 224.0), (+29.0, 38.0, 254.0), n_rings=4, waist_scale=0.72)
    cage.bridge("UR", "+Z", "CM_R", "-Z", n_rings=3, waist_scale=0.76)
    cage.bridge("UR", "+Y", "CR_R", "-Z", (+23.0, 178.0, 208.0), (+29.0, cr_yz[0] - 8.0, cr_yz[1] - 24.0), n_rings=4, waist_scale=0.72)

    cage.assert_manifold()
    return cage


# ===========================================================================
# CSG PRIMITIVES: TEARDROP BORES, DEEP BAFFLES, JOINTS & COMPANION PARTS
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


def _teardrop_bore_y(x_c: float, z_c: float, y0: float, y1: float, radius: float, peak_up_sign: float = +1.0, basis=None, origin=None) -> manifold3d.Manifold:
    """
    Self-supporting teardrop bore running along local Y from y0 to y1.
    Pointed 45 deg peak faces `peak_up_sign * Z` (+1 for base-down print, -1 in
    cradle frame so it faces +Z_print when Upper Cradle prints face-down!).
    """
    pts = []
    # Circular bottom 270 deg + pointed 45 deg crown apex at r * sqrt(2)
    for k in range(25):
        a = math.radians(135.0 + 270.0 * (k / 24.0))  # CCW around -45..+225? Actually from 135..405!
        px = radius * math.cos(a)
        pz = radius * math.sin(a) * peak_up_sign
        pts.append([px, pz])
    pts.append([0.0, radius * math.sqrt(2.0) * peak_up_sign])
    # Ensure CCW winding
    area2 = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    if area2 < 0:
        pts.reverse()
    length = y1 - y0
    # Extrude along +Z_tmp then map (x_tmp=X, y_tmp=Z, z_tmp=Y) -> (X, Y, Z)
    # Wait: det of [[1,0,0],[0,0,1],[0,1,0]] is -1, so use [[1,0,0],[0,0,1],[0,-1,0]]?
    # Better: map (x_tmp=X, y_tmp=-Z, z_tmp=Y) -> det = +1! So pass -pz into CrossSection.
    pts_ccw = [[p[0], -p[1]] for p in pts]
    a2 = sum(pts_ccw[i][0] * pts_ccw[(i + 1) % len(pts_ccw)][1] - pts_ccw[(i + 1) % len(pts_ccw)][0] * pts_ccw[i][1] for i in range(len(pts_ccw)))
    if a2 < 0:
        pts_ccw.reverse()
    m = manifold3d.Manifold.extrude(manifold3d.CrossSection([pts_ccw]), length)
    mat_y = [[1.0, 0.0, 0.0, x_c], [0.0, 0.0, 1.0, y0], [0.0, -1.0, 0.0, z_c]]
    m = m.transform(mat_y)
    if basis is not None:
        mat_b = np.zeros((3, 4), dtype=np.float64)
        mat_b[:, :3] = basis
        mat_b[:, 3] = [0.0, 0.0, 0.0] if origin is None else origin
        m = m.transform(mat_b.tolist())
    return m


def _teardrop_bore_between(p0: np.ndarray, p1: np.ndarray, radius: float, peak_up_sign: float = +1.0) -> manifold3d.Manifold:
    """
    Self-supporting horizontal teardrop bore running in XY from p0 to p1
    (equal Z) with 45 deg crown apex facing peak_up_sign * +Z.
    """
    d = np.asarray(p1, dtype=np.float64) - np.asarray(p0, dtype=np.float64)
    length = float(np.linalg.norm(d))
    u = d / max(length, 1e-9)
    v = np.array([-u[1], u[0], 0.0], dtype=np.float64)
    w = np.array([0.0, 0.0, 1.0], dtype=np.float64)
    pts = []
    for k in range(25):
        a = math.radians(135.0 + 270.0 * (k / 24.0))
        pts.append([radius * math.cos(a), radius * math.sin(a) * peak_up_sign])
    pts.append([0.0, radius * math.sqrt(2.0) * peak_up_sign])
    a2 = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    if a2 < 0.0:
        pts.reverse()
    m = manifold3d.Manifold.extrude(manifold3d.CrossSection([pts]), length)
    mat = np.array([
        [v[0], w[0], u[0], float(p0[0])],
        [v[1], w[1], u[1], float(p0[1])],
        [v[2], w[2], u[2], float(p0[2])],
    ], dtype=np.float64)
    return m.transform(mat.tolist())


def _tapered_oval_prism(rx_top: float, ry_top: float, rx_bot: float, ry_bot: float, z_bot: float, z_top: float, n: int = 40) -> manifold3d.Manifold:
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
    slope = (0.5 * (dovetail_floor_mm - dovetail_mouth_mm)) / dovetail_depth_mm
    x0 = x_inner - dovetail_depth_mm
    x1 = x_inner + 2.0
    hm = 0.5 * dovetail_mouth_mm - slope * 2.0
    hf = 0.5 * dovetail_floor_mm
    pts = [[x0, y_center - hf], [x1, y_center - hm], [x1, y_center + hm], [x0, y_center + hf]]
    return manifold3d.Manifold.extrude(manifold3d.CrossSection([pts]), z_top - z_bot).translate([0.0, 0.0, z_bot])


def _lip_dovetail_pocket(lay: Dict[str, float], bc: np.ndarray) -> manifold3d.Manifold:
    s_rear = speaker_depth_mm + rear_lip_clearance_mm - lip_rear_gap_mm
    s_front = s_rear - lip_dovetail_len_mm
    hw_head = 0.5 * lip_dovetail_head_mm
    hw_neck = 0.5 * lip_dovetail_neck_mm
    pts = [
        [-hw_head, s_front],
        [+hw_head, s_front],
        [+hw_neck, s_rear],
        [+hw_neck, s_rear + 1.0],
        [-hw_neck, s_rear + 1.0],
        [-hw_neck, s_rear],
    ]
    a2 = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    if a2 < 0.0:
        pts.reverse()
    pkt = manifold3d.Manifold.extrude(manifold3d.CrossSection([pts]), lip_dovetail_depth_mm + 0.5).translate([0.0, 0.0, -lip_dovetail_depth_mm])
    mat = np.zeros((3, 4), dtype=np.float64)
    mat[:, :3] = bc
    mat[:, 3] = [0.0, lay["p_front_y"], lay["p_front_z"]]
    return pkt.transform(mat.tolist())


def _bot_led_channel_with_snap_grooves(x_c: float, y0: float, y1: float) -> manifold3d.Manifold:
    """
    11.40 mm wide bottom LED channel (Z = 6.50..30.50) with symmetric 45 deg
    self-supporting sidewall snap grooves widening |x| from 5.70 to 6.55 mm
    at Z = 16.50 -> 17.35 -> 18.45 -> 19.30 mm.
    """
    hw = 0.5 * led_channel_width_mm
    hw_g = hw + bot_snap_groove_depth_mm
    z0, z1 = bottom_led_floor_mm, bottom_led_floor_mm + 24.0
    zg0, zg1, zg2, zg3 = 16.50, 17.35, 18.45, 19.30
    pts = [
        [-hw, z0], [+hw, z0],
        [+hw, zg0], [+hw_g, zg1], [+hw_g, zg2], [+hw, zg3],
        [+hw, z1], [-hw, z1],
        [-hw, zg3], [-hw_g, zg2], [-hw_g, zg1], [-hw, zg0],
    ]
    # Extrude along +Z_tmp then map (x_tmp=X, y_tmp=-Z, z_tmp=Y) -> det = +1
    pts_ccw = [[p[0], -p[1]] for p in pts]
    a2 = sum(pts_ccw[i][0] * pts_ccw[(i + 1) % len(pts_ccw)][1] - pts_ccw[(i + 1) % len(pts_ccw)][0] * pts_ccw[i][1] for i in range(len(pts_ccw)))
    if a2 < 0.0:
        pts_ccw.reverse()
    m = manifold3d.Manifold.extrude(manifold3d.CrossSection([pts_ccw]), y1 - y0)
    mat_y = [[1.0, 0.0, 0.0, x_c], [0.0, 0.0, 1.0, y0], [0.0, -1.0, 0.0, 0.0]]
    return m.transform(mat_y)


def build_bot_diffuser() -> manifold3d.Manifold:
    """
    Zero-support translucent PETG snap-in diffuser for bottom LED channels.
    Prints flat optical face down on Z = 0 with 4 segmented spring clips per
    side, 0.30 mm elephant's-foot chamfer, and a rear service pry notch.
    """
    hw = 0.5 * bot_diffuser_width_mm                    # 5.45 mm
    hb = hw + bot_diffuser_bead_out_mm                  # 6.15 mm
    ht = hw - 0.35                                      # 5.10 mm tapered tip
    hi = hw - bot_diffuser_leg_wall_mm                  # 4.35 mm inner leg wall
    h_tot = bot_diffuser_lens_mm + bot_diffuser_leg_h_mm  # 4.80 mm
    ef = 0.30
    pts = [
        [-(hw - ef), 0.0], [+(hw - ef), 0.0],
        [+hw, ef], [+hw, 1.40],
        [+hb, 2.10], [+hb, 2.70], [+hw, 3.40],
        [+ht, h_tot], [+hi, h_tot],
        [+hi, 1.50], [+(hi - 0.30), bot_diffuser_lens_mm],
        [-(hi - 0.30), bot_diffuser_lens_mm], [-hi, 1.50],
        [-hi, h_tot], [-ht, h_tot],
        [-hw, 3.40], [-hb, 2.70], [-hb, 2.10],
        [-hw, 1.40], [-hw, ef],
    ]
    pts_ccw = [[p[0], -p[1]] for p in pts]
    a2 = sum(pts_ccw[i][0] * pts_ccw[(i + 1) % len(pts_ccw)][1] - pts_ccw[(i + 1) % len(pts_ccw)][0] * pts_ccw[i][1] for i in range(len(pts_ccw)))
    if a2 < 0.0:
        pts_ccw.reverse()
    length = bot_diffuser_len_mm
    m = manifold3d.Manifold.extrude(manifold3d.CrossSection([pts_ccw]), length)
    mat_y = [[1.0, 0.0, 0.0, 0.0], [0.0, 0.0, 1.0, -0.5 * length], [0.0, -1.0, 0.0, 0.0]]
    diff = m.transform(mat_y)

    # 3 transverse flex-relief slots splitting each leg into 4 independent spring clips
    for ys in (-44.0, 0.0, +44.0):
        slot = _obox([0.0, ys, 3.50], [16.0, 2.0, 4.00])  # Z = 1.50..5.50
        diff = diff - slot

    # Rear service pry notch (+Y end) for easy removal without marring channels
    pry = _obox([0.0, 0.5 * length - 0.3, 2.50], [3.2, 2.4, 6.0])  # Y = +87.1..+89.5
    diff = diff - pry

    bb = diff.bounding_box()
    if abs(bb[2]) > 1e-4:
        diff = diff.translate([0.0, 0.0, -float(bb[2])])
    return diff


def build_v5_pair(lay: Dict[str, float]) -> Dict:
    cage = build_v5_cage(lay)
    v0, f0 = cage.compact()
    v_sub, f_sub = catmull_clark(v0, f0, levels=subdiv_levels)
    whole = quads_to_manifold(v_sub, f_sub)
    bc = _cradle_basis(lay)
    half_w = 0.5 * pedestal_width_mm
    y_bf = lay["y_toe"] + 21.5
    y_br = lay["y_heel"] - 22.5
    y_nex = 132.0
    z_sp = waist_split_z_mm

    # Trim outer functional planes
    whole = whole - _obox([0.0, 140.0, -40.0], [340.0, 540.0, 80.0])
    whole = whole - _obox([half_w + 30.0, 140.0, 160.0], [60.0, 540.0, 460.0])
    whole = whole - _obox([-half_w - 30.0, 140.0, 160.0], [60.0, 540.0, 460.0])
    whole = whole - _obox(np.array([0.0, *_c_to_yz(0.5 * speaker_depth_mm + 2.0, 30.0, lay)]), (180.0, speaker_depth_mm + 80.0, 60.0), bc)

    # Split at hourglass chalice waist
    lower = whole - _obox([0.0, 140.0, z_sp + 150.0], [240.0, 480.0, 300.0])
    upper_asm = whole - _obox([0.0, 140.0, z_sp - 150.0], [240.0, 480.0, 300.0])

    # Tapered oval waist mortise & tenon (PETG calibrated with lead-in & tip chamfers)
    mortise_body = _tapered_oval_prism(
        mortise_rx_top_mm, mortise_ry_top_mm,
        mortise_rx_top_mm - mortise_taper_mm, mortise_ry_top_mm - mortise_taper_mm,
        z_sp - mortise_depth_mm, z_sp + 0.5,
    )
    mortise_leadin = _tapered_oval_prism(
        mortise_rx_top_mm + mortise_leadin_mm, mortise_ry_top_mm + mortise_leadin_mm,
        mortise_rx_top_mm, mortise_ry_top_mm,
        z_sp - mortise_leadin_mm, z_sp + 0.5,
    )
    mortise = (mortise_body + mortise_leadin).translate([0.0, y_nex, 0.0])

    tenon_rx_top = mortise_rx_top_mm - mortise_clr_mm
    tenon_ry_top = mortise_ry_top_mm - mortise_clr_mm
    tenon_z_bot = z_sp - mortise_depth_mm + mortise_bottom_clr_mm
    tenon_cham = 0.8
    tenon_rx_bot = mortise_rx_top_mm - mortise_taper_mm - mortise_clr_mm
    tenon_ry_bot = mortise_ry_top_mm - mortise_taper_mm - mortise_clr_mm
    tenon_body = _tapered_oval_prism(
        tenon_rx_top, tenon_ry_top,
        tenon_rx_bot, tenon_ry_bot,
        tenon_z_bot + tenon_cham, z_sp + 2.0,
    )
    tenon_tip = _tapered_oval_prism(
        tenon_rx_bot, tenon_ry_bot,
        tenon_rx_bot - tenon_cham, tenon_ry_bot - tenon_cham,
        tenon_z_bot, tenon_z_bot + tenon_cham + 0.1,
    )
    tenon = (tenon_body + tenon_tip).translate([0.0, y_nex, 0.0])
    lower = lower - mortise
    upper_asm = upper_asm + tenon

    # ------------------------------------------------------------------
    # DIFFUSER-FREE DEEP-RECESSED LED BAFFLES (FACE UP WHEN PRINTING!)
    # ------------------------------------------------------------------
    lw = led_channel_width_mm  # 11.4 mm
    bot_led_left_x = -28.0
    bot_led_right_x = +24.5
    bot_led_y0 = 52.0
    bot_led_y1 = 230.0
    bot_led_yc = 0.5 * (bot_led_y0 + bot_led_y1)
    bot_led_len = bot_led_y1 - bot_led_y0
    # 1. BOTTOM BAFFLES: 11.4 mm wide x 9.5 mm deep (Z = 6.5..16.0 mm, 59.0 deg glare cutoff)
    #    with symmetric 45 deg self-supporting sidewall snap grooves for frosted diffusers
    cove_l = _bot_led_channel_with_snap_grooves(bot_led_left_x, bot_led_y0, bot_led_y1)
    cove_r = _bot_led_channel_with_snap_grooves(bot_led_right_x, bot_led_y0, bot_led_y1)
    # Enclosed angled Y-junction 8.0 mm teardrop tunnels connecting BOTH bottom LED channels
    # directly into the dead-center rear heel exit bore (rear arch bridge stays unbroken!)
    lower_y_left = _teardrop_bore_between(np.array([bot_led_left_x, 224.0, 10.5]), np.array([0.0, 262.0, 10.5]), 0.5 * wire_bore_dia_mm, peak_up_sign=+1.0)
    lower_y_right = _teardrop_bore_between(np.array([bot_led_right_x, 224.0, 10.5]), np.array([0.0, 262.0, 10.5]), 0.5 * wire_bore_dia_mm, peak_up_sign=+1.0)
    lower_rear_bore = _teardrop_bore_y(0.0, 10.5, 254.0, 294.0, 0.5 * wire_bore_dia_mm, peak_up_sign=+1.0)
    # Internal wire conduit rising inside rear-right cathedral leg to waist mortise
    lw1 = _cyl_between(np.array([0.0, y_nex, z_sp - mortise_depth_mm + 2.0]), np.array([21.5, 198.0, 68.0]), 0.46 * wire_bore_dia_mm)
    lw2 = _cyl_between(np.array([21.5, 198.0, 68.0]), np.array([bot_led_right_x, 224.0, 10.5]), 0.46 * wire_bore_dia_mm)
    lower = lower - cove_l - cove_r - lower_y_left - lower_y_right - lower_rear_bore - lw1 - lw2

    # 2. TOP DEEP-RECESSED DOWNWARD BAFFLE: 11.2 mm wide x 11.5 mm deep!
    # Floor at h = -6.0 mm (solid 6.0 mm top ceiling under CS10), opening downward to h = -24 mm ->
    # gives full 11.5 mm+ glare-shield cheeks (64.0 deg cutoff angle -> ZERO diffuser needed!).
    top_cove_len = 174.0  # s = 40..214 mm
    top_baffle = _obox([0.0, *_c_to_yz(127.0, -top_led_ceiling_mm - 12.0, lay)], [lw, top_cove_len, 24.0], bc)
    # Straight vertical internal wire conduit stopping safely BELOW the flat top speaker surface
    # (Z = 123..249 mm -> opens right inside the deep downward LED baffle floor, zero pinhole on top!)
    upper_waist_bore = manifold3d.Manifold.cylinder(126.0, 0.5 * wire_bore_dia_mm, 0.5 * wire_bore_dia_mm, 24).translate([0.0, y_nex, z_sp - mortise_depth_mm - 1.0])
    # DEAD-CENTER 8.0 mm TEARDROP REAR-EXIT WIRE BORE exiting cleanly BELOW the dovetail lip pocket!
    # (Lip pocket is h = 0..-6.4; bore center at h = -12.6 -> bore ceiling at -8.6 -> 2.20 mm solid PETG bulkhead!)
    upper_rear_bore = _teardrop_bore_y(
        x_c=0.0,
        z_c=upper_rear_bore_h_mm,
        y0=206.0,
        y1=262.0,
        radius=0.5 * wire_bore_dia_mm,
        peak_up_sign=-1.0,  # Points toward -n_c = +Z_print when flipped face-down!
        basis=bc,
        origin=np.array([0.0, lay["p_front_y"], lay["p_front_z"]]),
    )
    upper_asm = upper_asm - top_baffle - upper_waist_bore - upper_rear_bore

    # ------------------------------------------------------------------
    # SILICONE PAD POCKETS, DOVETAILS & BRASS REAR LIP DOVETAIL LOCK
    # ------------------------------------------------------------------
    for px in (-pad_center_x_mm, +pad_center_x_mm):
        for py in (y_bf, y_br):
            lower = lower - _obox([px, py, 0.5 * (pad_pocket_depth_mm - 1.0)], [pad_pocket_size_mm, pad_pocket_size_mm, pad_pocket_depth_mm + 1.0])
    for dy_c in (dovetail_y_front_mm, dovetail_y_rear_mm):
        lower = lower - _dovetail_socket(dy_c, dovetail_floor_stop_mm, dovetail_socket_top_z_mm + 20.0, half_w)

    for px in (-pad_center_x_mm, +pad_center_x_mm):
        for s_p in (28.0, speaker_depth_mm - 28.0):
            upper_asm = upper_asm - _obox(np.array([px, *_c_to_yz(s_p, -0.5 * (pad_pocket_top_depth_mm - 1.0), lay)]), (pad_pocket_size_mm, pad_pocket_size_mm, pad_pocket_top_depth_mm + 1.0), bc)

    # Rear flush step + flared zero-glue vertical drop-in dovetail pocket (h = 0 .. -6.4 mm, 2.20 mm bulkhead above wire bore!)
    s_lip_rear = speaker_depth_mm + rear_lip_clearance_mm - lip_rear_gap_mm
    rear_step = _obox(
        [0.0, *_c_to_yz(s_lip_rear + 8.0, -0.5 * (lip_dovetail_depth_mm - 0.5), lay)],
        [96.0, 16.0, lip_dovetail_depth_mm + 0.5],
        bc,
    )
    upper_asm = upper_asm - rear_step - _lip_dovetail_pocket(lay, bc)

    for label_nm, obj in (("LOWER", lower), ("UPPER", upper_asm)):
        ps = obj.decompose()
        if len(ps) > 1:
            ps.sort(key=lambda pm: pm.volume(), reverse=True)
            if label_nm == "LOWER":
                lower = ps[0]
            else:
                upper_asm = ps[0]

    # Flip Upper Cradle dead-flat cradle-face-down on Z_print = 0
    r_p_w = np.array([[-1.0, 0.0, 0.0], [0.0, lay["tc_y"], lay["tc_z"]], [0.0, -lay["nc_y"], -lay["nc_z"]]], dtype=np.float64)
    p0_w = np.array([0.0, lay["p_front_y"], lay["p_front_z"]], dtype=np.float64)
    t_p_w = -r_p_w @ p0_w
    upper_print = upper_asm.transform(np.hstack([r_p_w, t_p_w[:, None]]).tolist())
    ubb = upper_print.bounding_box()
    z_fix = -float(ubb[2])
    upper_print = upper_print.translate([0.0, 0.0, z_fix])
    t_p_w[2] += z_fix
    r_w_p = r_p_w.T
    t_w_p = -r_w_p @ t_p_w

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


def build_rear_lip(lay: Dict[str, float]) -> Tuple[manifold3d.Manifold, Dict]:
    w, t_lip, h_tot, r = lip_bar_width_mm, lip_bar_thick_mm, rear_lip_height_mm + lip_dovetail_depth_mm, 3.4
    prof = [[-0.5 * t_lip, 0.0], [+0.5 * t_lip, 0.0]]
    for k in range(13):
        a = math.pi * (k / 12.0)
        cx = (0.5 * t_lip - r) if k < 6 else (-(0.5 * t_lip - r))
        prof.append([cx + r * math.cos(a), h_tot - r + r * math.sin(a)])
    m_rot = [[0.0, 0.0, 1.0, 0.0], [1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0]]
    bar = manifold3d.Manifold.extrude(manifold3d.CrossSection([prof]), w).translate([0.0, 0.0, -0.5 * w]).transform(m_rot)
    bar = bar.translate([0.0, lip_bar_extra_rear_gap_mm, 0.0])

    # Flared zero-glue drop-in dovetail tongue with exact perpendicular PETG flank clearance
    slope = (0.5 * (lip_dovetail_head_mm - lip_dovetail_neck_mm)) / lip_dovetail_len_mm
    dx_perp = lip_dovetail_clr_mm / math.cos(math.atan(slope))
    y_rear = -0.5 * t_lip - lip_rear_gap_mm
    y_embed = -3.0
    y_tip = y_rear - lip_dovetail_len_mm + lip_front_clr_mm
    cham = 0.9
    hw_neck = 0.5 * lip_dovetail_neck_mm - dx_perp
    hw_at_cham = 0.5 * lip_dovetail_neck_mm + slope * (y_rear - (y_tip + cham)) - dx_perp
    t_pts = [
        [-(hw_at_cham - cham), y_tip],
        [+(hw_at_cham - cham), y_tip],
        [+hw_at_cham, y_tip + cham],
        [+hw_neck, y_rear],
        [+hw_neck, y_embed],
        [-hw_neck, y_embed],
        [-hw_neck, y_rear],
        [-hw_at_cham, y_tip + cham],
    ]
    a2 = sum(t_pts[i][0] * t_pts[(i + 1) % len(t_pts)][1] - t_pts[(i + 1) % len(t_pts)][0] * t_pts[i][1] for i in range(len(t_pts)))
    if a2 < 0.0:
        t_pts.reverse()
    ef = lip_elephant_chamfer_mm
    # Exact inward miter offset for smooth 45 deg bottom lead-in bevel (zero convex-hull bulge!)
    n_p = len(t_pts)
    pts_in: List[List[float]] = []
    for i in range(n_p):
        p_prev = t_pts[(i - 1) % n_p]
        p_cur = t_pts[i]
        p_next = t_pts[(i + 1) % n_p]
        dx1, dy1 = p_cur[0] - p_prev[0], p_cur[1] - p_prev[1]
        dx2, dy2 = p_next[0] - p_cur[0], p_next[1] - p_cur[1]
        l1 = max(math.hypot(dx1, dy1), 1e-9)
        l2 = max(math.hypot(dx2, dy2), 1e-9)
        n1x, n1y = -dy1 / l1, dx1 / l1
        n2x, n2y = -dy2 / l2, dx2 / l2
        bx, by = n1x + n2x, n1y + n2y
        denom = max(bx * n1x + by * n1y, 0.35)
        pts_in.append([p_cur[0] + ef * bx / denom, p_cur[1] + ef * by / denom])
    v_bot = np.array([[p[0], p[1], 0.0] for p in pts_in], dtype=np.float32)
    v_mid = np.array([[p[0], p[1], ef] for p in t_pts], dtype=np.float32)
    v_top = np.array([[p[0], p[1], lip_tongue_thick_mm] for p in t_pts], dtype=np.float32)
    verts = np.vstack([v_bot, v_mid, v_top])
    bot_t = np.asarray(manifold3d.triangulate([pts_in]), dtype=np.uint32)[:, [0, 2, 1]]
    top_t = np.asarray(manifold3d.triangulate([t_pts]), dtype=np.uint32) + 2 * n_p
    side_t = []
    for i in range(n_p):
        j = (i + 1) % n_p
        side_t.append([i, j, n_p + j])
        side_t.append([i, n_p + j, n_p + i])
        side_t.append([n_p + i, n_p + j, 2 * n_p + j])
        side_t.append([n_p + i, 2 * n_p + j, 2 * n_p + i])
    tris = np.vstack([bot_t, top_t, np.asarray(side_t, dtype=np.uint32)])
    tongue = manifold3d.Manifold(manifold3d.Mesh(vert_properties=verts, tri_verts=tris))
    if tongue.status() != manifold3d.Error.NoError:
        raise RuntimeError(f"rear_lip tongue bevel mesh error: {tongue.status()}")
    lip = bar + tongue
    bb = lip.bounding_box()
    lip = lip.translate([0.0, 0.0, -float(bb[2])])
    pos_c = _c_to_yz(speaker_depth_mm + rear_lip_clearance_mm + 0.5 * t_lip, -lip_dovetail_depth_mm, lay)
    return lip, {"pos_yz": list(pos_c), "basis": _cradle_basis(lay).tolist()}


def build_tie_bar(lay: Dict[str, float]) -> manifold3d.Manifold:
    clear_span = lay["clear_span_mm"]
    d, clr = dovetail_depth_mm, dovetail_clearance_mm
    tenon_depth = d - dovetail_end_clr_mm
    slope = (0.5 * (dovetail_floor_mm - dovetail_mouth_mm)) / d
    dy_perp = clr / math.cos(math.atan(slope))
    hn = 0.5 * dovetail_mouth_mm - dy_perp
    cham = 1.0
    ht_at_cham = hn + slope * (tenon_depth - cham)
    ht_tip = ht_at_cham - cham
    hm, h = 0.5 * tie_bar_mid_width_mm, tie_bar_height_mm
    hs, htot = 0.5 * clear_span, 0.5 * clear_span + tenon_depth
    top_c = [[(hs - 6.0) - (i / 28.0) * (2.0 * (hs - 6.0)), hm * (0.68 + 0.32 * (0.5 + 0.5 * math.cos(2.0 * math.pi * (i / 28.0))))] for i in range(29)]
    bot_c = [[x, -y] for x, y in reversed(top_c)]
    pts = [
        [hs, -hn], [htot - cham, -ht_at_cham], [htot, -ht_tip],
        [htot, +ht_tip], [htot - cham, +ht_at_cham], [hs, +hn],
        *top_c,
        [-hs, +hn], [-htot + cham, +ht_at_cham], [-htot, +ht_tip],
        [-htot, -ht_tip], [-htot + cham, -ht_at_cham], [-hs, -hn],
        *bot_c,
    ]
    a2 = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    if a2 < 0.0:
        pts.reverse()
    # Deduplicate any near-coincident consecutive vertices for clean miter normals
    clean_pts: List[List[float]] = []
    for p in pts:
        if not clean_pts or math.hypot(p[0] - clean_pts[-1][0], p[1] - clean_pts[-1][1]) > 1e-5:
            clean_pts.append([float(p[0]), float(p[1])])
    if len(clean_pts) > 2 and math.hypot(clean_pts[0][0] - clean_pts[-1][0], clean_pts[0][1] - clean_pts[-1][1]) <= 1e-5:
        clean_pts.pop()
    pts = clean_pts
    n_p = len(pts)
    ef = tie_elephant_chamfer_mm
    # Exact inward miter offset for smooth 45 deg printable bottom lead-in bevel (ov > 50 = 0.00 cm2)
    pts_in: List[List[float]] = []
    for i in range(n_p):
        p_prev = pts[(i - 1) % n_p]
        p_cur = pts[i]
        p_next = pts[(i + 1) % n_p]
        dx1, dy1 = p_cur[0] - p_prev[0], p_cur[1] - p_prev[1]
        dx2, dy2 = p_next[0] - p_cur[0], p_next[1] - p_cur[1]
        l1 = max(math.hypot(dx1, dy1), 1e-9)
        l2 = max(math.hypot(dx2, dy2), 1e-9)
        n1x, n1y = -dy1 / l1, dx1 / l1
        n2x, n2y = -dy2 / l2, dx2 / l2
        bx, by = n1x + n2x, n1y + n2y
        denom = max(bx * n1x + by * n1y, 0.35)
        pts_in.append([p_cur[0] + ef * bx / denom, p_cur[1] + ef * by / denom])
    v_bot = np.array([[p[0], p[1], 0.0] for p in pts_in], dtype=np.float32)
    v_mid = np.array([[p[0], p[1], ef] for p in pts], dtype=np.float32)
    v_top = np.array([[p[0], p[1], h] for p in pts], dtype=np.float32)
    verts = np.vstack([v_bot, v_mid, v_top])
    bot_t = np.asarray(manifold3d.triangulate([pts_in]), dtype=np.uint32)[:, [0, 2, 1]]
    top_t = np.asarray(manifold3d.triangulate([pts]), dtype=np.uint32) + 2 * n_p
    side_t = []
    for i in range(n_p):
        j = (i + 1) % n_p
        side_t.append([i, j, n_p + j])
        side_t.append([i, n_p + j, n_p + i])
        side_t.append([n_p + i, n_p + j, 2 * n_p + j])
        side_t.append([n_p + i, 2 * n_p + j, 2 * n_p + i])
    tris = np.vstack([bot_t, top_t, np.asarray(side_t, dtype=np.uint32)])
    bar = manifold3d.Manifold(manifold3d.Mesh(vert_properties=verts, tri_verts=tris))
    if bar.status() != manifold3d.Error.NoError:
        raise RuntimeError(f"tie_bar bevel mesh error: {bar.status()}")
    for cx, slen, sw in ((-54.0, 56.0, 5.2), (+54.0, 56.0, 5.2)):
        spts = [[cx + 0.5 * slen * math.cos(2 * math.pi * k / 32.0), 0.5 * sw * math.sin(2 * math.pi * k / 32.0)] for k in range(32)]
        bar = bar - manifold3d.Manifold.extrude(manifold3d.CrossSection([spts]), h + 2.0).translate([0.0, 0.0, -1.0])
    return bar


def write_stl(m: manifold3d.Manifold, path: str) -> Dict:
    mesh = m.to_mesh()
    verts = mesh.vert_properties[:, :3].astype(np.float32)
    tris = mesh.tri_verts.astype(np.int32)
    v0, v1, v2 = verts[tris[:, 0]], verts[tris[:, 1]], verts[tris[:, 2]]
    cr = np.cross(v1 - v0, v2 - v0)
    norms = cr / np.maximum(np.linalg.norm(cr, axis=1, keepdims=True), 1e-12)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"Polk Audio CS10 v5 Deep-Recessed LED Rear-Exit STL".ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        rec = np.zeros(len(tris), dtype=np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("a", "<u2")]))
        rec["n"], rec["v"][:, 0], rec["v"][:, 1], rec["v"][:, 2] = norms, v0, v1, v2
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
        "stl": os.path.basename(path), "status": str(m.status()), "shells": len(m.decompose()),
        "tris": int(len(tris)), "volume_cm3": round(vol_cm3, 2), "mass_printed_petg_g": round(est_g, 1),
        "bed_contact_cm2": round(bed_cm2, 1), "ov_gt50_cm2": round(ov50_cm2, 2), "ov_gt55_cm2": round(ov55_cm2, 2),
        "bbox_mm": [round(bb[3] - bb[0], 2), round(bb[4] - bb[1], 2), round(bb[5] - bb[2], 2)],
        "z_min": round(float(bb[2]), 4),
    }


def main() -> None:
    os.makedirs(EXPORTS_DIR, exist_ok=True)
    os.makedirs(PREVIEWS_DIR, exist_ok=True)
    lay = compute_layout()
    print("=== Polk Audio CS10 v5 Diffuser-Free Deep LED & Rear-Exit Wiring ===")
    res = build_v5_pair(lay)
    lip, lip_meta = build_rear_lip(lay)
    tie = build_tie_bar(lay)
    bot_diff = build_bot_diffuser()

    low_l = res["lower_left"]
    low_r = low_l.scale([-1.0, 1.0, 1.0])
    up = res["upper_print"]

    exports = {
        "lower_left": write_stl(low_l, os.path.join(EXPORTS_DIR, "polk_cs10_v5_lower_left.stl")),
        "lower_right": write_stl(low_r, os.path.join(EXPORTS_DIR, "polk_cs10_v5_lower_right.stl")),
        "upper": write_stl(up, os.path.join(EXPORTS_DIR, "polk_cs10_v5_upper.stl")),
        "rear_lip": write_stl(lip, os.path.join(EXPORTS_DIR, "polk_cs10_v5_rear_lip.stl")),
        "tie_bar": write_stl(tie, os.path.join(EXPORTS_DIR, "polk_cs10_v5_tie_bar.stl")),
        "bot_diffuser": write_stl(bot_diff, os.path.join(EXPORTS_DIR, "polk_cs10_v5_bot_diffuser.stl")),
    }
    for k, rec in exports.items():
        print(f"[EXPORT] {k:11s}: {rec['status']} shells={rec['shells']} vol={rec['volume_cm3']:6.2f} cm3 ~{rec['mass_printed_petg_g']:5.1f}g bed={rec['bed_contact_cm2']:5.1f}cm2 ov>50={rec['ov_gt50_cm2']:5.2f}cm2 zmin={rec['z_min']}")

    # Strict 3D gauge checks: LED strips, rear-exit wires, waist joint, speaker, port, tie bars
    bc = _cradle_basis(lay)
    c2c = lay["center_to_center_mm"]
    low_l_asm = low_l.translate([-0.5 * c2c, 0.0, 0.0])
    low_r_asm = low_r.translate([+0.5 * c2c, 0.0, 0.0])
    up_l_asm = res["upper_asm"]
    spk = _obox(np.array([0.0, *_c_to_yz(0.5 * speaker_depth_mm, 0.5 * speaker_height_mm + 0.05, lay)]), (speaker_width_mm, speaker_depth_mm, speaker_height_mm), bc)
    port_z = _obox([0.0, 235.0, 300.0], [200.0, 170.0, 300.0])
    tie_f = tie.translate([0.0, dovetail_y_front_mm, dovetail_floor_stop_mm + 0.02])
    tie_r = tie.translate([0.0, dovetail_y_rear_mm, dovetail_floor_stop_mm + 0.02])

    # Virtual 10.0 x 2.5 mm LED strip gauges seated at baffle floors
    led_top_gauge = _obox([0.0, *_c_to_yz(127.0, -top_led_ceiling_mm - 1.3, lay)], [10.0, 160.0, 2.5], bc)
    led_bot_l_gauge = _obox([-28.0, 141.0, bottom_led_floor_mm + 1.3], [10.0, 160.0, 2.5])
    led_bot_r_gauge = _obox([+24.5, 141.0, bottom_led_floor_mm + 1.3], [10.0, 160.0, 2.5])
    # Virtual 6.0 mm rear-exit & angled Y-junction cable gauges (Upper + BOTH Lower LED channels!)
    wire_top_rear = _cyl_between(np.array([0.0, *_c_to_yz(208.0, upper_rear_bore_h_mm, lay)]), np.array([0.0, *_c_to_yz(260.0, upper_rear_bore_h_mm, lay)]), 3.0)
    wire_bot_left_y = _cyl_between(np.array([-28.0, 224.0, 10.5]), np.array([0.0, 262.0, 10.5]), 3.0)
    wire_bot_right_y = _cyl_between(np.array([+24.5, 224.0, 10.5]), np.array([0.0, 262.0, 10.5]), 3.0)
    wire_bot_rear = _cyl_between(np.array([0.0, 258.0, 10.5]), np.array([0.0, 290.0, 10.5]), 3.0)

    # Continuous lower LED sidewall integrity check (all 4 side walls, Z = 7.0..14.0 mm, Y = 59..223 mm)
    wall_probe_vol = 3.0 * 164.0 * 7.0
    wall_fills = {}
    for wname, wx_p in (("L_out", -35.7), ("L_in", -20.3), ("R_in", +16.8), ("R_out", +32.2)):
        probe = _obox([wx_p, 141.0, 10.5], [3.0, 164.0, 7.0])
        wall_fills[wname] = round(100.0 * float((low_l ^ probe).volume()) / wall_probe_vol, 2)
    bot_led_wall_min_fill_pct = min(wall_fills.values())

    # Seated snap-in bottom diffusers (flipped 180 deg around X, top lens at Z = 20.30 mm)
    mat_flip_x = np.array([[1.0, 0.0, 0.0, 0.0], [0.0, -1.0, 0.0, 0.0], [0.0, 0.0, -1.0, bot_diffuser_seated_top_z_mm]], dtype=np.float64)
    diff_l_asm = bot_diff.transform(mat_flip_x.tolist()).translate([-28.0, 141.0, 0.0])
    diff_r_asm = bot_diff.transform(mat_flip_x.tolist()).translate([+24.5, 141.0, 0.0])
    diff_l_pull = diff_l_asm.translate([0.0, 0.0, 1.5])
    diff_vs_lw = float(
        (diff_l_asm ^ led_bot_l_gauge).volume()
        + (diff_r_asm ^ led_bot_r_gauge).volume()
        + (diff_l_asm ^ wire_bot_left_y).volume()
        + (diff_r_asm ^ wire_bot_right_y).volume()
    )

    # Groove-level sidewall integrity check (2.0 mm strips 0.5 mm outside the 6.55 mm groove edge, Z = 16.5..19.3 mm)
    grv_probe_vol = 2.0 * 164.0 * 2.8
    grv_fills = {}
    for wname, wx_p in (("L_out", -36.05), ("L_in", -19.95), ("R_in", +16.45), ("R_out", +32.55)):
        probe = _obox([wx_p, 141.0, 17.9], [2.0, 164.0, 2.8])
        grv_fills[wname] = round(100.0 * float((low_l ^ probe).volume()) / grv_probe_vol, 2)
    bot_groove_wall_min_fill_pct = min(grv_fills.values())

    # Seated rear lip in assembled Upper Cradle coordinates + rearward pullout interlock test
    lip_mat = np.zeros((3, 4), dtype=np.float64)
    lip_mat[:, :3] = np.array(lip_meta["basis"], dtype=np.float64)
    lip_mat[:, 3] = [0.0, lip_meta["pos_yz"][0], lip_meta["pos_yz"][1]]
    lip_asm = lip.transform(lip_mat.tolist())
    lip_pull3 = lip_asm.translate([0.0, 3.0 * lay["tc_y"], 3.0 * lay["tc_z"]])
    lip_pull5 = lip_asm.translate([0.0, 5.0 * lay["tc_y"], 5.0 * lay["tc_z"]])

    # Glare cutoff angles: atan(depth / (width / 2))
    top_cutoff_deg = math.degrees(math.atan2(top_led_depth_mm, 0.5 * led_channel_width_mm))
    bot_cutoff_deg = math.degrees(math.atan2(bottom_led_depth_mm, 0.5 * led_channel_width_mm))
    bulkhead_mm = round(abs(upper_rear_bore_h_mm) - 0.5 * wire_bore_dia_mm - lip_dovetail_depth_mm, 2)

    checks = {
        "waist_mortise_tenon_mm3": round(float((low_l ^ up_l_asm).volume()), 4),
        "speaker_vs_upper_mm3": round(float((up_l_asm.translate([-0.5 * c2c, 0.0, 0.0]) ^ spk).volume()), 4),
        "rear_port_zone_mm3": round(float((low_l_asm ^ port_z).volume() + (low_r_asm ^ port_z).volume()), 4),
        "tie_front_mm3": round(float((low_l_asm ^ tie_f).volume() + (low_r_asm ^ tie_f).volume()), 4),
        "tie_rear_mm3": round(float((low_l_asm ^ tie_r).volume() + (low_r_asm ^ tie_r).volume()), 4),
        "tie_front_wiggle_y045_mm3": round(float(
            (low_l_asm ^ tie_f.translate([0.0, +0.45, 0.0])).volume()
            + (low_r_asm ^ tie_f.translate([0.0, +0.45, 0.0])).volume()
            + (low_l_asm ^ tie_f.translate([0.0, -0.45, 0.0])).volume()
            + (low_r_asm ^ tie_f.translate([0.0, -0.45, 0.0])).volume()
        ), 4),
        "tie_rear_wiggle_y045_mm3": round(float(
            (low_l_asm ^ tie_r.translate([0.0, +0.45, 0.0])).volume()
            + (low_r_asm ^ tie_r.translate([0.0, +0.45, 0.0])).volume()
            + (low_l_asm ^ tie_r.translate([0.0, -0.45, 0.0])).volume()
            + (low_r_asm ^ tie_r.translate([0.0, -0.45, 0.0])).volume()
        ), 4),
        "tie_splay_lock_5mm_mm3": round(float(
            (low_l_asm.translate([-2.5, 0.0, 0.0]) ^ tie_f).volume()
            + (low_r_asm.translate([+2.5, 0.0, 0.0]) ^ tie_f).volume()
        ), 2),
        "led_top_strip_gauge_mm3": round(float((up_l_asm ^ led_top_gauge).volume()), 4),
        "led_bot_strip_gauge_mm3": round(float((low_l ^ led_bot_l_gauge).volume()), 4),
        "led_bot_right_strip_gauge_mm3": round(float((low_l ^ led_bot_r_gauge).volume()), 4),
        "wire_top_rear_exit_mm3": round(float((up_l_asm ^ wire_top_rear).volume()), 4),
        "wire_bot_left_y_mm3": round(float((low_l ^ wire_bot_left_y).volume()), 4),
        "wire_bot_right_y_mm3": round(float((low_l ^ wire_bot_right_y).volume()), 4),
        "wire_bot_rear_exit_mm3": round(float((low_l ^ wire_bot_rear).volume()), 4),
        "rear_lip_seated_mm3": round(float((up_l_asm ^ lip_asm).volume()), 4),
        "rear_lip_vs_speaker_mm3": round(float((lip_asm.translate([-0.5 * c2c, 0.0, 0.0]) ^ spk).volume()), 4),
        "rear_lip_vs_wire_mm3": round(float((lip_asm ^ wire_top_rear).volume()), 4),
        "rear_lip_wiggle_x035_mm3": round(float(
            (up_l_asm ^ lip_asm.translate([+0.35, 0.0, 0.0])).volume()
            + (up_l_asm ^ lip_asm.translate([-0.35, 0.0, 0.0])).volume()
        ), 4),
        "rear_lip_pullout_lock_mm3": round(float((up_l_asm ^ lip_pull3).volume()), 2),
        "rear_lip_pullout_5mm_mm3": round(float((up_l_asm ^ lip_pull5).volume()), 2),
        "bot_led_wall_fills_pct": wall_fills,
        "bot_led_wall_min_fill_pct": bot_led_wall_min_fill_pct,
        "bot_diffuser_left_seated_mm3": round(float((low_l ^ diff_l_asm).volume()), 4),
        "bot_diffuser_right_seated_mm3": round(float((low_l ^ diff_r_asm).volume()), 4),
        "bot_diffuser_vs_leds_wires_mm3": round(diff_vs_lw, 4),
        "bot_diffuser_snap_lock_mm3": round(float((low_l ^ diff_l_pull).volume()), 2),
        "bot_groove_wall_fills_pct": grv_fills,
        "bot_groove_wall_min_fill_pct": bot_groove_wall_min_fill_pct,
        "lip_to_wire_bulkhead_mm": bulkhead_mm,
        "top_glare_cutoff_deg": round(top_cutoff_deg, 1),
        "bot_glare_cutoff_deg": round(bot_cutoff_deg, 1),
    }
    checks["all_passed"] = (
        all(
            v < 1e-2
            for k, v in checks.items()
            if k.endswith("_mm3") and k not in ("rear_lip_pullout_lock_mm3", "rear_lip_pullout_5mm_mm3", "bot_diffuser_snap_lock_mm3", "tie_splay_lock_5mm_mm3")
        )
        and checks["tie_splay_lock_5mm_mm3"] > 100.0
        and checks["rear_lip_pullout_lock_mm3"] > 2.0
        and checks["rear_lip_pullout_5mm_mm3"] > 60.0
        and checks["bot_diffuser_snap_lock_mm3"] > 30.0
        and bulkhead_mm >= 2.0
        and bot_led_wall_min_fill_pct >= 95.0
        and bot_groove_wall_min_fill_pct >= 98.0
    )
    print(f"[CHECK] {checks}")

    with open(os.path.join(EXPORTS_DIR, "v5_transforms.json"), "w", encoding="utf-8") as fh:
        json.dump({
            "center_to_center_mm": c2c, "waist_split_z_mm": waist_split_z_mm,
            "upper_w_from_p_R": res["upper_w_from_p_R"], "upper_w_from_p_t": res["upper_w_from_p_t"],
            "lip_meta": lip_meta,
        }, fh, indent=2)

    with open(os.path.join(EXPORTS_DIR, "v5_metrics.json"), "w", encoding="utf-8") as fh:
        json.dump({
            "parameters": {
                "stand_height_mm": stand_height_mm, "tilt_angle_deg": tilt_angle_deg,
                "speaker_depth_mm": speaker_depth_mm, "speaker_width_mm": speaker_width_mm,
                "speaker_height_mm": speaker_height_mm, "pedestal_width_mm": pedestal_width_mm,
                "base_depth_mm": base_depth_mm, "rear_lip_height_mm": rear_lip_height_mm,
                "led_channel_width_mm": led_channel_width_mm, "top_led_depth_mm": top_led_depth_mm,
                "top_led_ceiling_mm": top_led_ceiling_mm, "bottom_led_depth_mm": bottom_led_depth_mm,
                "bottom_led_floor_mm": bottom_led_floor_mm, "wire_bore_dia_mm": wire_bore_dia_mm,
                "upper_rear_bore_h_mm": upper_rear_bore_h_mm,
                "waist_split_z_mm": waist_split_z_mm, "subdiv_levels": subdiv_levels,
            },
            "tolerances": {
                "waist_radial_clr_mm": mortise_clr_mm,
                "waist_bottom_clr_mm": mortise_bottom_clr_mm,
                "waist_leadin_mm": mortise_leadin_mm,
                "lip_dovetail_neck_mm": lip_dovetail_neck_mm,
                "lip_dovetail_head_mm": lip_dovetail_head_mm,
                "lip_dovetail_len_mm": lip_dovetail_len_mm,
                "lip_dovetail_depth_mm": lip_dovetail_depth_mm,
                "lip_dovetail_flank_clr_mm": lip_dovetail_clr_mm,
                "lip_rear_gap_mm": lip_rear_gap_mm,
                "lip_bar_extra_rear_gap_mm": lip_bar_extra_rear_gap_mm,
                "lip_front_clr_mm": lip_front_clr_mm,
                "lip_tongue_thick_mm": lip_tongue_thick_mm,
                "lip_elephant_chamfer_mm": lip_elephant_chamfer_mm,
                "tie_dovetail_flank_clr_mm": dovetail_clearance_mm,
                "tie_dovetail_end_clr_mm": dovetail_end_clr_mm,
                "tie_elephant_chamfer_mm": tie_elephant_chamfer_mm,
                "led_channel_width_mm": led_channel_width_mm,
                "bot_snap_groove_depth_mm": bot_snap_groove_depth_mm,
                "bot_diffuser_width_mm": bot_diffuser_width_mm,
                "bot_diffuser_len_mm": bot_diffuser_len_mm,
                "bot_diffuser_lens_mm": bot_diffuser_lens_mm,
                "bot_diffuser_leg_h_mm": bot_diffuser_leg_h_mm,
                "bot_diffuser_leg_wall_mm": bot_diffuser_leg_wall_mm,
                "bot_diffuser_bead_out_mm": bot_diffuser_bead_out_mm,
                "bot_diffuser_seated_top_z_mm": bot_diffuser_seated_top_z_mm,
                "pad_pocket_size_mm": pad_pocket_size_mm,
                "lip_to_wire_bulkhead_mm": bulkhead_mm,
            },
            "layout": {k: round(float(v), 4) for k, v in lay.items()},
            "subd": {"cage_verts": res["cage_verts"], "cage_quads": res["cage_quads"], "subd_quads": res["subd_quads"]},
            "checks": checks,
            "exports": exports,
        }, fh, indent=2)


if __name__ == "__main__":
    main()
