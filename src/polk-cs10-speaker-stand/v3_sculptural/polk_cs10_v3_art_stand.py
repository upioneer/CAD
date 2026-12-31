#!/usr/bin/env python3
"""
Polk Audio CS10 v3 Class-A Sculptural Art Speaker Stand (Catmull-Clark SubD)
=============================================================================

A restrained, gallery-grade sculptural speaker stand for the Polk Audio CS10
(20.0" W x 9.75" D x 6.5" H, 16 lbs) in cherry finish. Built from a verified
100% closed quad-only manifold control cage subdivided with exact Level-4
Catmull-Clark Subdivision Surfaces (ZERO voxels, ZERO marching cubes, ZERO
stair-stepping or rough facets!).

Strictly additive: leaves `v1_heavy_rib/` and all v2 files completely intact.

Design Language:
* Hourglass Tulip / Bionic Wishbone Arch inspired by Ross Lovegrove and Zaha
  Hadid sculptural furniture: a single continuous flowing form pinching cleanly
  from a 95 mm grounded stance to a sleek hourglass waist and blooming back
  out into a 13.5 deg tilted wing cradle with twin teardrop portals.
* Sculpted Porsche-style ducktail rear retention lip (7.0 mm tall, rounded C2
  crown) protecting the cherry finish from scratches.
* Exact `manifold3d` flat boolean finishing for dead-flat floor pads, 13.5 deg
  tilted speaker contact plane, 8x recessed 25.5 x 25.5 x 1.5 mm silicone pad
  pockets, and 2x inline inner-face vertical blind dovetail sockets.
* Matching sculpted organic tie bar (SubD-smoothed hourglass beam with exact
  parallel 0.25 mm-clearance dovetail tenons).

Usage:
  python src/polk-cs10-speaker-stand/v3_sculptural/polk_cs10_v3_art_stand.py

Outputs (inside v3_sculptural/exports/):
  polk_cs10_v3_left.stl
  polk_cs10_v3_right.stl
  polk_cs10_v3_tie_bar.stl
  v3_subd_metrics.json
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

pedestal_width_mm = float(os.environ.get("CS10_PEDESTAL_WIDTH_MM", "95.0"))     # Flared stance width at base/cradle
base_depth_mm = float(os.environ.get("CS10_BASE_DEPTH_MM", "290.0"))            # Footprint depth shifted rearward
rear_lip_height_mm = float(os.environ.get("CS10_REAR_LIP_HEIGHT_MM", "7.0"))    # Sculpted ducktail rear stop lip
rear_lip_clearance_mm = 1.0                                                     # Clearance behind speaker rear edge
min_strut_thickness_mm = float(os.environ.get("CS10_MIN_STRUT_MM", "8.5"))      # Target minimum wall/member span
pedestal_center_inset_mm = float(os.environ.get("CS10_INSET_MM", "88.9"))       # 3.5" inset -> 235.2 mm open span

# Adhesive TPU / silicone isolation pad pockets (25 x 25 mm pads)
pad_pocket_size_mm = 25.5
pad_pocket_depth_mm = 1.5
pad_center_x_mm = 30.75                                                         # Centers +-30.75 -> outer +-47.5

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

# Exact Catmull-Clark Subdivision depth (4 = Class-A liquid-smooth reflections!)
subdiv_levels = int(os.environ.get("CS10_SUBDIV_LEVELS", "4"))

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORTS_DIR = os.path.join(HERE, "exports")
PREVIEWS_DIR = os.path.join(HERE, "previews")


# ===========================================================================
# DERIVED GEOMETRY & COORDINATE HELPERS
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
    ped_force_n = 0.5 * speaker_weight_lbs * 4.448221615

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
        "pedestal_force_n": ped_force_n,
    }


def _c_to_yz(s: float, h: float, lay: Dict[str, float]) -> Tuple[float, float]:
    return (
        float(lay["p_front_y"] + s * lay["tc_y"] + h * lay["nc_y"]),
        float(lay["p_front_z"] + s * lay["tc_z"] + h * lay["nc_z"]),
    )


def _eval_cubic_bezier(p0, p1, p2, p3, t: float) -> np.ndarray:
    mt = 1.0 - t
    return (mt**3) * p0 + 3.0 * (mt**2) * t * p1 + 3.0 * mt * (t**2) * p2 + (t**3) * p3


def _eval_cubic_tangent(p0, p1, p2, p3, t: float) -> np.ndarray:
    mt = 1.0 - t
    d = 3.0 * (mt**2) * (p1 - p0) + 6.0 * mt * t * (p2 - p1) + 3.0 * (t**2) * (p3 - p2)
    ln = float(np.linalg.norm(d))
    return d / max(ln, 1e-9)


def _rot_between(v_from: np.ndarray, v_to: np.ndarray) -> np.ndarray:
    """Minimal-angle Rodrigues rotation matrix aligning unit vector v_from to v_to."""
    a = v_from / max(float(np.linalg.norm(v_from)), 1e-12)
    b = v_to / max(float(np.linalg.norm(v_to)), 1e-12)
    c = float(np.dot(a, b))
    if c > 1.0 - 1e-8:
        return np.eye(3, dtype=np.float64)
    if c < -1.0 + 1e-8:
        # 180 deg around an arbitrary perpendicular axis
        perp = np.array([1.0, 0.0, 0.0]) if abs(a[0]) < 0.8 else np.array([0.0, 1.0, 0.0])
        u = np.cross(a, perp)
        u /= np.linalg.norm(u)
        return 2.0 * np.outer(u, u) - np.eye(3, dtype=np.float64)
    v = np.cross(a, b)
    s = float(np.linalg.norm(v))
    vx = np.array([
        [0.0, -v[2], v[1]],
        [v[2], 0.0, -v[0]],
        [-v[1], v[0], 0.0],
    ], dtype=np.float64)
    return np.eye(3, dtype=np.float64) + vx + (vx @ vx) * ((1.0 - c) / (s * s))


# ===========================================================================
# VERIFIED CLOSED QUAD-ONLY MANIFOLD CONTROL CAGE BUILDER
# ===========================================================================
@dataclass
class QuadCage:
    verts: List[np.ndarray] = field(default_factory=list)
    faces: List[Optional[List[int]]] = field(default_factory=list)
    hub_faces: Dict[Tuple[str, str], int] = field(default_factory=dict)

    def add_hub(
        self,
        name: str,
        center: Tuple[float, float, float],
        hx: float,
        hy: float,
        hz: float,
        basis: Optional[np.ndarray] = None,
    ) -> None:
        c = np.asarray(center, dtype=np.float64)
        b = np.eye(3, dtype=np.float64) if basis is None else np.asarray(basis, dtype=np.float64)
        local = [
            (-hx, -hy, -hz),  # 0
            (+hx, -hy, -hz),  # 1
            (+hx, +hy, -hz),  # 2
            (-hx, +hy, -hz),  # 3
            (-hx, -hy, +hz),  # 4
            (+hx, -hy, +hz),  # 5
            (+hx, +hy, +hz),  # 6
            (-hx, +hy, +hz),  # 7
        ]
        base = len(self.verts)
        for lp in local:
            self.verts.append(c + b @ np.asarray(lp, dtype=np.float64))

        # Strict outward CCW faces for a right-handed box
        defs = {
            "-Z": [0, 3, 2, 1],
            "+Z": [4, 5, 6, 7],
            "-Y": [0, 1, 5, 4],
            "+Y": [3, 7, 6, 2],
            "-X": [0, 4, 7, 3],
            "+X": [1, 2, 6, 5],
        }
        for fname, idxs in defs.items():
            fidx = len(self.faces)
            self.faces.append([base + i for i in idxs])
            self.hub_faces[(name, fname)] = fidx

    def _face_center_normal(self, fidx: int) -> Tuple[np.ndarray, np.ndarray]:
        f = self.faces[fidx]
        assert f is not None
        pts = np.asarray([self.verts[i] for i in f], dtype=np.float64)
        cen = np.mean(pts, axis=0)
        n = np.cross(pts[1] - pts[0], pts[2] - pts[0]) + np.cross(pts[2] - pts[0], pts[3] - pts[0])
        n /= max(float(np.linalg.norm(n)), 1e-12)
        return cen, n

    def bridge(
        self,
        hub_a: str,
        face_a: str,
        hub_b: str,
        face_b: str,
        mid_ctrl_1: Optional[Tuple[float, float, float]] = None,
        mid_ctrl_2: Optional[Tuple[float, float, float]] = None,
        n_rings: int = 5,
        waist_scale: float = 0.72,
        handle_frac: float = 0.34,
        scale_profile: Optional[List[Tuple[float, float]]] = None,
    ) -> None:
        """
        Bridge two hub faces smoothly along a 3D cubic Bezier curve with
        zero twist (minimum-distance cyclic vertex alignment) and outward CCW
        winding. Deletes both interior hub faces to keep the cage 2-manifold.
        """
        fa_idx = self.hub_faces.pop((hub_a, face_a))
        fb_idx = self.hub_faces.pop((hub_b, face_b))
        fa = self.faces[fa_idx]
        fb = self.faces[fb_idx]
        assert fa is not None and fb is not None

        ca, na = self._face_center_normal(fa_idx)
        cb, nb = self._face_center_normal(fb_idx)
        dist = float(np.linalg.norm(cb - ca))

        p0 = ca
        p3 = cb
        p1 = ca + na * (dist * handle_frac) if mid_ctrl_1 is None else np.asarray(mid_ctrl_1, dtype=np.float64)
        p2 = cb + nb * (dist * handle_frac) if mid_ctrl_2 is None else np.asarray(mid_ctrl_2, dtype=np.float64)

        # Remove interior faces before stitching bridge walls
        self.faces[fa_idx] = None
        self.faces[fb_idx] = None

        # Align ring B (reversed so outward normal stays consistent!) to ring A via min distance
        pts_a = [self.verts[i] for i in fa]
        fb_rev = list(reversed(fb))
        best_shift = 0
        best_cost = 1e30
        for sh in range(4):
            cost = sum(float(np.sum((pts_a[k] - self.verts[fb_rev[(k + sh) % 4]]) ** 2)) for k in range(4))
            if cost < best_cost:
                best_cost = cost
                best_shift = sh
        fb_aligned = [fb_rev[(k + best_shift) % 4] for k in range(4)]
        pts_b = [self.verts[i] for i in fb_aligned]

        # Frame offsets relative to start/end face centers
        offs_a = [p - ca for p in pts_a]
        offs_b = [p - cb for p in pts_b]
        t0 = _eval_cubic_tangent(p0, p1, p2, p3, 0.0)
        t1 = _eval_cubic_tangent(p0, p1, p2, p3, 1.0)

        rings: List[List[int]] = [fa]
        for ri in range(1, n_rings):
            t = ri / float(n_rings)
            pos = _eval_cubic_bezier(p0, p1, p2, p3, t)
            tan = _eval_cubic_tangent(p0, p1, p2, p3, t)
            ra = _rot_between(t0, tan)
            rb = _rot_between(t1, tan)

            # Smooth waist taper: 1.0 at ends, dips smoothly toward waist_scale in middle
            if scale_profile is not None:
                # Linear interp of (sx, sy) tuple list along t
                sf = t * (len(scale_profile) - 1)
                i0 = min(len(scale_profile) - 2, int(sf))
                u = sf - i0
                sc = (1.0 - u) * scale_profile[i0][0] + u * scale_profile[i0 + 1][0]
            else:
                sc = 1.0 - (1.0 - waist_scale) * (math.sin(math.pi * t) ** 1.15)

            ring_ids = []
            for k in range(4):
                va = ra @ offs_a[k]
                vb = rb @ offs_b[k]
                off = (1.0 - t) * va + t * vb
                ring_ids.append(len(self.verts))
                self.verts.append(pos + off * sc)
            rings.append(ring_ids)
        rings.append(fb_aligned)

        # Stitch adjacent rings with outward CCW quads (opposite of fa's internal edges!)
        for r_i in range(len(rings) - 1):
            r0 = rings[r_i]
            r1 = rings[r_i + 1]
            for k in range(4):
                kn = (k + 1) % 4
                # Since fa was DELETED, the new bridge wall quad must inherit
                # fa's directed edge (r0[k] -> r0[kn]) to pair with hub_a's remaining wall!
                self.faces.append([r0[k], r0[kn], r1[kn], r1[k]])

    def compact(self) -> Tuple[np.ndarray, List[List[int]]]:
        faces_clean = [f for f in self.faces if f is not None]
        used = sorted({i for f in faces_clean for i in f})
        remap = {old: new for new, old in enumerate(used)}
        v_arr = np.asarray([self.verts[i] for i in used], dtype=np.float64)
        f_list = [[remap[i] for i in f] for f in faces_clean]
        return v_arr, f_list

    def assert_manifold(self) -> None:
        v_arr, f_list = self.compact()
        half_edges = set()
        undirected: Dict[Tuple[int, int], int] = {}
        dup_he = 0
        for f in f_list:
            n = len(f)
            for k in range(n):
                a, b = f[k], f[(k + 1) % n]
                if (a, b) in half_edges:
                    dup_he += 1
                half_edges.add((a, b))
                ek = (min(a, b), max(a, b))
                undirected[ek] = undirected.get(ek, 0) + 1
        bad_deg = sum(1 for c in undirected.values() if c != 2)
        unmatched = sum(1 for (a, b) in half_edges if (b, a) not in half_edges)
        euler = len(v_arr) - len(undirected) + len(f_list)
        genus = 1 - euler // 2
        if dup_he or bad_deg or unmatched:
            raise AssertionError(
                f"Cage is NOT closed oriented 2-manifold: dup_he={dup_he}, bad_deg={bad_deg}, unmatched={unmatched}"
            )
        print(f"[CAGE] Manifold verified: {len(v_arr)} verts, {len(f_list)} quads, {len(undirected)} edges, genus={genus}")


# ===========================================================================
# EXACT CATMULL-CLARK SUBDIVISION (LEVEL 4 -> CLASS-A C2 SURFACE)
# ===========================================================================
def catmull_clark(verts: np.ndarray, faces: List[List[int]], levels: int = 4) -> Tuple[np.ndarray, np.ndarray]:
    """Pure-Python exact Catmull-Clark subdivision returning quad arrays (V, F)."""
    cur_v = verts.astype(np.float64)
    cur_f = [list(f) for f in faces]

    for lv in range(levels):
        t0 = time.time()
        nv = len(cur_v)
        nf = len(cur_f)

        # 1. Face points
        f_arr = np.asarray(cur_f, dtype=np.int32)  # (nf, 4) for all quad cages
        f_pts = np.mean(cur_v[f_arr], axis=1)      # (nf, 3)

        # 2. Build unique edge index mapping & adjacent face sums
        edge_map: Dict[Tuple[int, int], int] = {}
        edge_f_sum = []
        edge_f_cnt = []
        edge_v0 = []
        edge_v1 = []
        face_edges = np.empty((nf, 4), dtype=np.int32)

        for fi in range(nf):
            fv = f_arr[fi]
            fp = f_pts[fi]
            for k in range(4):
                a, b = int(fv[k]), int(fv[(k + 1) & 3])
                ek = (a, b) if a < b else (b, a)
                ei = edge_map.get(ek)
                if ei is None:
                    ei = len(edge_v0)
                    edge_map[ek] = ei
                    edge_v0.append(ek[0])
                    edge_v1.append(ek[1])
                    edge_f_sum.append(fp.copy())
                    edge_f_cnt.append(1)
                else:
                    edge_f_sum[ei] += fp
                    edge_f_cnt[ei] += 1
                face_edges[fi, k] = ei

        ne = len(edge_v0)
        ev0 = np.asarray(edge_v0, dtype=np.int32)
        ev1 = np.asarray(edge_v1, dtype=np.int32)
        e_mid = 0.5 * (cur_v[ev0] + cur_v[ev1])
        ef_avg = np.asarray(edge_f_sum, dtype=np.float64) / np.asarray(edge_f_cnt, dtype=np.float64)[:, None]
        e_pts = 0.5 * (e_mid + ef_avg)

        # 3. Vertex updates: V' = (F + 2*R + (n - 3)*P) / n
        f_sum_v = np.zeros((nv, 3), dtype=np.float64)
        f_cnt_v = np.zeros(nv, dtype=np.float64)
        for k in range(4):
            np.add.at(f_sum_v, f_arr[:, k], f_pts)
            np.add.at(f_cnt_v, f_arr[:, k], 1.0)

        r_sum_v = np.zeros((nv, 3), dtype=np.float64)
        np.add.at(r_sum_v, ev0, e_mid)
        np.add.at(r_sum_v, ev1, e_mid)

        n_val = np.maximum(f_cnt_v, 3.0)[:, None]
        new_v_orig = (f_sum_v / n_val + 2.0 * (r_sum_v / n_val) + (n_val - 3.0) * cur_v) / n_val

        # Combine vertex arrays: [0..nv-1]=orig, [nv..nv+nf-1]=face pts, [nv+nf..]=edge pts
        next_v = np.vstack([new_v_orig, f_pts, e_pts])
        f_off = nv
        e_off = nv + nf

        # 4. Split each quad into 4 quads vectorized
        idx_f = np.arange(nf, dtype=np.int32) + f_off
        e0 = face_edges[:, 0] + e_off
        e1 = face_edges[:, 1] + e_off
        e2 = face_edges[:, 2] + e_off
        e3 = face_edges[:, 3] + e_off

        q0 = np.stack([f_arr[:, 0], e0, idx_f, e3], axis=1)
        q1 = np.stack([f_arr[:, 1], e1, idx_f, e0], axis=1)
        q2 = np.stack([f_arr[:, 2], e2, idx_f, e1], axis=1)
        q3 = np.stack([f_arr[:, 3], e3, idx_f, e2], axis=1)
        next_f = np.vstack([q0, q1, q2, q3])

        cur_v = next_v
        cur_f = next_f
        print(f"[SubD] Level {lv+1}: {len(cur_v)} verts, {len(cur_f)} quads ({time.time()-t0:.2f}s)")

    return cur_v, np.asarray(cur_f, dtype=np.uint32)


def quads_to_manifold(verts: np.ndarray, quads: np.ndarray) -> manifold3d.Manifold:
    """Triangulate quads along their shorter diagonal for minimal shading skew."""
    q = quads
    d02 = np.sum((verts[q[:, 0]] - verts[q[:, 2]]) ** 2, axis=1)
    d13 = np.sum((verts[q[:, 1]] - verts[q[:, 3]]) ** 2, axis=1)
    use02 = d02 <= d13

    t_a = np.where(use02[:, None], np.stack([q[:, 0], q[:, 1], q[:, 2]], axis=1), np.stack([q[:, 0], q[:, 1], q[:, 3]], axis=1))
    t_b = np.where(use02[:, None], np.stack([q[:, 0], q[:, 2], q[:, 3]], axis=1), np.stack([q[:, 1], q[:, 2], q[:, 3]], axis=1))
    tris = np.vstack([t_a, t_b]).astype(np.uint32)

    mesh = manifold3d.Mesh(vert_properties=verts.astype(np.float32), tri_verts=tris)
    m = manifold3d.Manifold(mesh)
    if m.status() != manifold3d.Error.NoError:
        raise RuntimeError(f"SubD mesh conversion failed: {m.status()}")
    return m


# ===========================================================================
# BUILD SCULPTURAL HOURGLASS TULIP / WISHBONE ARCH CONTROL CAGE
# ===========================================================================
def build_v3_control_cage(lay: Dict[str, float]) -> QuadCage:
    cage = QuadCage()
    basis_c = np.array([
        [1.0, 0.0, 0.0],
        [0.0, lay["tc_y"], lay["nc_y"]],
        [0.0, lay["tc_z"], lay["nc_z"]],
    ], dtype=np.float64)

    # Corner stances (pre-SubD slightly oversized so rounded rims generously frame 25.5 mm pockets)
    wx = pad_center_x_mm        # 30.75 mm
    y_bf = lay["y_toe"] + 21.5  # 16.0 mm
    y_br = lay["y_heel"] - 22.5 # 262.0 mm

    # --- 1. Base Wishbone Ring Hubs ---
    # Extended below Z=0 so exact flat floor trim leaves generous sculpted feet
    cage.add_hub("BF_L", (-wx, y_bf, 6.0), 19.5, 19.5, 11.5)
    cage.add_hub("BF_R", (+wx, y_bf, 6.0), 19.5, 19.5, 11.5)
    cage.add_hub("BR_L", (-wx, y_br, 6.0), 19.5, 19.5, 11.5)
    cage.add_hub("BR_R", (+wx, y_br, 6.0), 19.5, 19.5, 11.5)

    # Inline sculpted dovetail bosses seamlessly built into the +X inner base runner!
    cage.add_hub("DT_F", (33.5, dovetail_y_front_mm, 8.0), 17.5, 19.5, 12.5)
    cage.add_hub("DT_R", (33.5, dovetail_y_rear_mm, 8.0), 17.5, 19.5, 12.5)

    # --- 2. Central Sculpted Hourglass Waist & Upper Tulip Split ---
    # Pinches dramatically from 95 mm stance inward to ~46 mm hourglass waist!
    y_nex = 132.0
    cage.add_hub("W_L", (-19.5, y_nex, 128.0), 9.0, 16.0, 11.5)
    cage.add_hub("W_R", (+19.5, y_nex, 128.0), 9.0, 16.0, 11.5)

    cage.add_hub("U_L", (-21.0, y_nex - 3.0, 188.0), 8.5, 17.0, 10.5)
    cage.add_hub("U_R", (+21.0, y_nex - 3.0, 188.0), 8.5, 17.0, 10.5)

    # --- 3. Tilted 13.5 deg Cradle Wing Hubs + Sweeping Ducktail Lip ---
    s_cf = 28.0
    s_cm = 123.5
    s_cr = speaker_depth_mm - 28.0   # 219.65 mm
    s_lp = speaker_depth_mm + rear_lip_clearance_mm + 5.5  # 254.15 mm

    cf_yz = _c_to_yz(s_cf, -5.0, lay)
    cm_yz = _c_to_yz(s_cm, -5.0, lay)
    cr_yz = _c_to_yz(s_cr, -5.0, lay)
    lp_yz = _c_to_yz(s_lp, 0.5, lay)

    cage.add_hub("CF_L", (-wx, *cf_yz), 19.5, 19.5, 9.5, basis_c)
    cage.add_hub("CF_R", (+wx, *cf_yz), 19.5, 19.5, 9.5, basis_c)
    cage.add_hub("CM_L", (-23.0, *cm_yz), 9.0, 13.5, 8.5, basis_c)
    cage.add_hub("CM_R", (+23.0, *cm_yz), 9.0, 13.5, 8.5, basis_c)
    cage.add_hub("CR_L", (-wx, *cr_yz), 19.5, 19.5, 9.5, basis_c)
    cage.add_hub("CR_R", (+wx, *cr_yz), 19.5, 19.5, 9.5, basis_c)
    # Sculpted rear ducktail lip hubs (continuous curved crest behind speaker)
    cage.add_hub("LP_L", (-wx, *lp_yz), 18.5, 6.2, 11.5, basis_c)
    cage.add_hub("LP_R", (+wx, *lp_yz), 18.5, 6.2, 11.5, basis_c)

    # --- 4. Connect Flowing Manifold Bridges ---
    # Base wishbone ring (gracefully pinched curves, completely open center!)
    cage.bridge("BF_L", "+X", "BF_R", "-X", (-10.0, y_bf + 8.0, 5.5), (10.0, y_bf + 8.0, 5.5), n_rings=4, waist_scale=0.62)
    cage.bridge("BR_L", "+X", "BR_R", "-X", (-10.0, y_br - 8.0, 5.5), (10.0, y_br - 8.0, 5.5), n_rings=4, waist_scale=0.62)
    cage.bridge("BF_L", "+Y", "BR_L", "-Y", (-22.0, 92.0, 5.5), (-22.0, 186.0, 5.5), n_rings=5, waist_scale=0.58)
    # Inline seamless right (+X) runner flowing straight through both sculpted dovetail bosses
    cage.bridge("BF_R", "+Y", "DT_F", "-Y", n_rings=2, waist_scale=0.86)
    cage.bridge("DT_F", "+Y", "DT_R", "-Y", (24.0, 112.0, 6.0), (24.0, 166.0, 6.0), n_rings=4, waist_scale=0.62)
    cage.bridge("DT_R", "+Y", "BR_R", "-Y", n_rings=2, waist_scale=0.86)

    # Central hourglass waist vault arch uniting L & R halves
    cage.bridge("W_L", "+X", "W_R", "-X", (-7.0, y_nex, 134.0), (7.0, y_nex, 134.0), n_rings=3, waist_scale=0.84)

    # Sweeping lower cathedral legs (graceful S-curve rising <= 42 deg from vertical!)
    cage.bridge("BF_L", "+Z", "W_L", "-Y", (-26.0, 38.0, 74.0), (-21.0, 96.0, 108.0), n_rings=5, waist_scale=0.64)
    cage.bridge("BF_R", "+Z", "W_R", "-Y", (+26.0, 38.0, 74.0), (+21.0, 96.0, 108.0), n_rings=5, waist_scale=0.64)
    cage.bridge("BR_L", "+Z", "W_L", "+Y", (-26.0, 236.0, 72.0), (-21.0, 174.0, 108.0), n_rings=5, waist_scale=0.64)
    cage.bridge("BR_R", "+Z", "W_R", "+Y", (+26.0, 236.0, 72.0), (+21.0, 174.0, 108.0), n_rings=5, waist_scale=0.64)

    # Sculpted hourglass waist neck
    cage.bridge("W_L", "+Z", "U_L", "-Z", n_rings=3, waist_scale=0.78)
    cage.bridge("W_R", "+Z", "U_R", "-Z", n_rings=3, waist_scale=0.78)

    # Tilted cradle wing cross-arches + sweeping ducktail lip crest
    cage.bridge("CF_L", "+X", "CF_R", "-X", (-10.0, *_c_to_yz(s_cf + 6.0, -7.5, lay)), (10.0, *_c_to_yz(s_cf + 6.0, -7.5, lay)), n_rings=4, waist_scale=0.62)
    cage.bridge("CM_L", "+X", "CM_R", "-X", (-8.0, *_c_to_yz(s_cm, -10.5, lay)), (8.0, *_c_to_yz(s_cm, -10.5, lay)), n_rings=3, waist_scale=0.78)
    cage.bridge("CR_L", "+X", "CR_R", "-X", (-10.0, *_c_to_yz(s_cr - 6.0, -7.5, lay)), (10.0, *_c_to_yz(s_cr - 6.0, -7.5, lay)), n_rings=4, waist_scale=0.62)
    cage.bridge("LP_L", "+X", "LP_R", "-X", (-10.0, *_c_to_yz(s_lp, 0.8, lay)), (10.0, *_c_to_yz(s_lp, 0.8, lay)), n_rings=3, waist_scale=0.88)

    # Ducktail lip side transitions
    cage.bridge("CR_L", "+Y", "LP_L", "-Y", n_rings=2, waist_scale=0.88)
    cage.bridge("CR_R", "+Y", "LP_R", "-Y", n_rings=2, waist_scale=0.88)

    # Flowing hourglass cradle wing rails
    cage.bridge("CF_L", "+Y", "CM_L", "-Y", n_rings=3, waist_scale=0.74)
    cage.bridge("CM_L", "+Y", "CR_L", "-Y", n_rings=3, waist_scale=0.74)
    cage.bridge("CF_R", "+Y", "CM_R", "-Y", n_rings=3, waist_scale=0.74)
    cage.bridge("CM_R", "+Y", "CR_R", "-Y", n_rings=3, waist_scale=0.74)

    # Sweeping upper tulip / swan-neck wings (creates 2 gorgeous teardrop portals per side!)
    cage.bridge("U_L", "-Y", "CF_L", "-Z", (-22.0, 82.0, 224.0), (-29.0, 44.0, 250.0), n_rings=4, waist_scale=0.64)
    cage.bridge("U_L", "+Z", "CM_L", "-Z", (-21.0, 126.0, 220.0), (-22.5, cm_yz[0], cm_yz[1] - 24.0), n_rings=3, waist_scale=0.72)
    cage.bridge("U_L", "+Y", "CR_L", "-Z", (-22.0, 174.0, 206.0), (-29.0, cr_yz[0] - 8.0, cr_yz[1] - 22.0), n_rings=4, waist_scale=0.64)

    cage.bridge("U_R", "-Y", "CF_R", "-Z", (+22.0, 82.0, 224.0), (+29.0, 44.0, 250.0), n_rings=4, waist_scale=0.64)
    cage.bridge("U_R", "+Z", "CM_R", "-Z", (+21.0, 126.0, 220.0), (+22.5, cm_yz[0], cm_yz[1] - 24.0), n_rings=3, waist_scale=0.72)
    cage.bridge("U_R", "+Y", "CR_R", "-Z", (+22.0, 174.0, 206.0), (+29.0, cr_yz[0] - 8.0, cr_yz[1] - 22.0), n_rings=4, waist_scale=0.64)

    cage.assert_manifold()
    return cage


# ===========================================================================
# EXACT FUNCTIONAL CSG TRIMMING & MATCHING SCULPTURAL TIE BAR
# ===========================================================================
def _oriented_box_manifold(center, size, basis=None) -> manifold3d.Manifold:
    m = manifold3d.Manifold.cube(list(size), center=True)
    if basis is not None:
        mat = np.zeros((3, 4), dtype=np.float64)
        mat[:, :3] = basis
        mat[:, 3] = center
        m = m.transform(mat.tolist())
    else:
        m = m.translate(list(center))
    return m


def _dovetail_socket_manifold(y_center: float, z_bot: float, z_top: float, x_inner: float) -> manifold3d.Manifold:
    """CCW vertical drop-in blind dovetail socket cutting inward (-X) from x_inner."""
    x0 = x_inner - dovetail_depth_mm
    x1 = x_inner + 2.0
    hm = 0.5 * dovetail_mouth_mm + 0.5 * (4.0 / dovetail_depth_mm) * 2.0
    hf = 0.5 * dovetail_floor_mm
    pts = [
        [x0, y_center - hf],
        [x1, y_center - hm],
        [x1, y_center + hm],
        [x0, y_center + hf],
    ]
    return manifold3d.Manifold.extrude(manifold3d.CrossSection([pts]), z_top - z_bot).translate([0.0, 0.0, z_bot])


def build_left_pedestal_v3(lay: Dict[str, float]) -> Tuple[manifold3d.Manifold, Dict]:
    cage = build_v3_control_cage(lay)
    v0, f0 = cage.compact()
    v_sub, f_sub = catmull_clark(v0, f0, levels=subdiv_levels)
    m = quads_to_manifold(v_sub, f_sub)
    print(f"[SUBD] Raw Class-A shell: status={m.status()} vol={m.volume()/1000:.2f} cm3 tris={m.num_tri()}")

    basis_c = np.array([
        [1.0, 0.0, 0.0],
        [0.0, lay["tc_y"], lay["nc_y"]],
        [0.0, lay["tc_z"], lay["nc_z"]],
    ], dtype=np.float64)

    half_w = 0.5 * pedestal_width_mm

    # 1. Exact flat floor plane at Z = 0.000
    m = m - manifold3d.Manifold.cube([320.0, 520.0, 80.0], center=True).translate([0.0, 140.0, -40.0])

    # 2. Exact flat inner face X = +47.5 & outer bound X = -47.5
    m = m - manifold3d.Manifold.cube([60.0, 520.0, 440.0], center=True).translate([half_w + 30.0, 140.0, 160.0])
    m = m - manifold3d.Manifold.cube([60.0, 520.0, 440.0], center=True).translate([-half_w - 30.0, 140.0, 160.0])

    # 3. Exact flat 13.5 deg tilted speaker contact plane (stops cleanly before ducktail lip!)
    spk_clear_cut = _oriented_box_manifold(
        center=np.array([0.0, *_c_to_yz(0.5 * (speaker_depth_mm + rear_lip_clearance_mm) - 12.0, 26.0, lay)]),
        size=(170.0, speaker_depth_mm + rear_lip_clearance_mm + 24.0, 52.0),
        basis=basis_c,
    )
    m = m - spk_clear_cut

    # Trim ducktail lip crest strictly to rear_lip_height_mm (7.0 mm) max height
    lip_cap_cut = _oriented_box_manifold(
        center=np.array([0.0, *_c_to_yz(speaker_depth_mm + 12.0, rear_lip_height_mm + 20.0, lay)]),
        size=(170.0, 60.0, 40.0),
        basis=basis_c,
    )
    m = m - lip_cap_cut

    # 4. Crisp 4x underside silicone pad pockets (25.5 x 25.5 x 1.5 mm)
    y_bf = lay["y_toe"] + 21.5
    y_br = lay["y_heel"] - 22.5
    for px in (-pad_center_x_mm, +pad_center_x_mm):
        for py in (y_bf, y_br):
            pk = manifold3d.Manifold.cube([pad_pocket_size_mm, pad_pocket_size_mm, pad_pocket_depth_mm + 1.0], center=True)
            pk = pk.translate([px, py, 0.5 * (pad_pocket_depth_mm - 1.0)])
            m = m - pk

    # 5. Crisp 4x top tilted cradle silicone pad pockets (25.5 x 25.5 x 1.5 mm)
    for px in (-pad_center_x_mm, +pad_center_x_mm):
        for s_p in (28.0, speaker_depth_mm - 28.0):
            cy, cz = _c_to_yz(s_p, -0.5 * (pad_pocket_depth_mm - 1.0), lay)
            pk = _oriented_box_manifold(
                center=np.array([px, cy, cz]),
                size=(pad_pocket_size_mm, pad_pocket_size_mm, pad_pocket_depth_mm + 1.0),
                basis=basis_c,
            )
            m = m - pk

    # 6. Crisp 2x inline inner-face vertical drop-in blind dovetail sockets
    for dy_c in (dovetail_y_front_mm, dovetail_y_rear_mm):
        m = m - _dovetail_socket_manifold(dy_c, dovetail_floor_stop_mm, dovetail_socket_top_z_mm + 20.0, half_w)

    parts = m.decompose()
    if len(parts) > 1:
        parts.sort(key=lambda pm: pm.volume(), reverse=True)
        m = parts[0]

    bb = m.bounding_box()
    if abs(bb[2]) > 1e-4:
        m = m.translate([0.0, 0.0, -bb[2]])

    info = {
        "raw_subd_quads": int(len(f_sub)),
        "raw_subd_verts": int(len(v_sub)),
        "cage_verts": int(len(v0)),
        "cage_quads": int(len(f0)),
    }
    return m, info


def build_sculptural_tie_bar(lay: Dict[str, float]) -> manifold3d.Manifold:
    """Smooth hourglass organic anti-splay tie bar with parallel dovetail tenons."""
    clear_span = lay["clear_span_mm"]
    tenon_depth = dovetail_depth_mm - 0.30
    clr = dovetail_clearance_mm
    slope = (0.5 * (dovetail_floor_mm - dovetail_mouth_mm)) / dovetail_depth_mm
    w_neck = dovetail_mouth_mm - 2.0 * clr
    w_tip = w_neck + 2.0 * slope * tenon_depth
    w_mid = tie_bar_mid_width_mm
    h = tie_bar_height_mm
    cham = 0.8

    hs = 0.5 * clear_span
    htot = hs + tenon_depth
    hn, ht, hm = 0.5 * w_neck, 0.5 * w_tip, 0.5 * w_mid

    # Smooth cosine-waisted sculptural perimeter along center span
    top_curve = []
    n_c = 28
    for i in range(n_c + 1):
        t = i / float(n_c)
        x = (hs - 6.0) - t * (2.0 * (hs - 6.0))
        y = hm * (0.68 + 0.32 * math.cos(math.pi * (t - 0.5) * 2.0) * 0.5 + 0.16)
        # Smooth dip in center: hm at ends, 0.68*hm at center
        y = hm * (0.68 + 0.32 * (0.5 + 0.5 * math.cos(2.0 * math.pi * t)))
        top_curve.append([x, y])

    bot_curve = [[x, -y] for x, y in reversed(top_curve)]

    pts = [
        [hs, -hn],
        [htot - cham, -ht],
        [htot, -ht + cham],
        [htot, ht - cham],
        [htot - cham, ht],
        [hs, hn],
        *top_curve,
        [-hs, hn],
        [-htot + cham, ht],
        [-htot, ht - cham],
        [-htot, -ht + cham],
        [-htot + cham, -ht],
        [-hs, -hn],
        *bot_curve,
    ]
    bar = manifold3d.Manifold.extrude(manifold3d.CrossSection([pts]), h)

    # Single sleek smooth teardrop/ellipse twin lightening portals
    for cx, slen, sw in ((-54.0, 56.0, 5.2), (+54.0, 56.0, 5.2)):
        spts = []
        for k in range(32):
            a = 2.0 * math.pi * (k / 32.0)
            spts.append([cx + 0.5 * slen * math.cos(a), 0.5 * sw * math.sin(a)])
        bar = bar - manifold3d.Manifold.extrude(manifold3d.CrossSection([spts]), h + 2.0).translate([0.0, 0.0, -1.0])

    return bar


# ===========================================================================
# EXPORT & VERIFICATION
# ===========================================================================
def write_binary_stl(m: manifold3d.Manifold, path: str) -> Dict:
    mesh = m.to_mesh()
    verts = mesh.vert_properties[:, :3].astype(np.float32)
    tris = mesh.tri_verts.astype(np.int32)
    v0, v1, v2 = verts[tris[:, 0]], verts[tris[:, 1]], verts[tris[:, 2]]
    cr = np.cross(v1 - v0, v2 - v0)
    norms = cr / np.maximum(np.linalg.norm(cr, axis=1, keepdims=True), 1e-12)

    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"Polk Audio CS10 v3 Class-A Catmull-Clark SubD STL".ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        rec = np.zeros(len(tris), dtype=np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("a", "<u2")]))
        rec["n"] = norms
        rec["v"][:, 0] = v0
        rec["v"][:, 1] = v1
        rec["v"][:, 2] = v2
        f.write(rec.tobytes())

    areas = 0.5 * np.linalg.norm(cr, axis=1)
    tot_area_cm2 = float(np.sum(areas)) / 100.0
    zc = (v0[:, 2] + v1[:, 2] + v2[:, 2]) / 3.0
    bed_area_cm2 = float(np.sum(areas[(zc < 0.08) & (norms[:, 2] < -0.92)])) / 100.0

    elev_down = (zc >= 0.4) & (norms[:, 2] < -1e-4)
    ang_v = np.degrees(np.arcsin(np.clip(-norms[elev_down, 2], 0.0, 1.0)))
    ov50_cm2 = float(np.sum(areas[elev_down][ang_v > 50.0])) / 100.0

    vol_cm3 = float(m.volume()) / 1000.0
    shell_vol = min(vol_cm3, tot_area_cm2 * 0.145)
    core_vol = max(0.0, vol_cm3 - shell_vol)
    est_petg_g = (shell_vol + 0.25 * core_vol) * 1.27

    bb = m.bounding_box()
    return {
        "stl": os.path.basename(path),
        "status": str(m.status()),
        "shells": len(m.decompose()),
        "tris": int(len(tris)),
        "volume_cm3": round(vol_cm3, 2),
        "mass_solid_petg_g": round(vol_cm3 * 1.27, 1),
        "mass_printed_petg_g": round(est_petg_g, 1),
        "surface_area_cm2": round(tot_area_cm2, 1),
        "bed_contact_cm2": round(bed_area_cm2, 1),
        "elev_overhang_gt50_cm2": round(ov50_cm2, 2),
        "bbox_mm": [round(bb[3] - bb[0], 2), round(bb[4] - bb[1], 2), round(bb[5] - bb[2], 2)],
        "z_min": round(float(bb[2]), 4),
    }


def verify_assembly(left_m: manifold3d.Manifold, right_m: manifold3d.Manifold, tie_m: manifold3d.Manifold, lay: Dict[str, float]) -> Dict:
    c2c = lay["center_to_center_mm"]
    l_asm = left_m.translate([-0.5 * c2c, 0.0, 0.0])
    r_asm = right_m.translate([+0.5 * c2c, 0.0, 0.0])

    basis_c = np.array([
        [1.0, 0.0, 0.0],
        [0.0, lay["tc_y"], lay["nc_y"]],
        [0.0, lay["tc_z"], lay["nc_z"]],
    ], dtype=np.float64)
    spk_c = _c_to_yz(0.5 * speaker_depth_mm, 0.5 * speaker_height_mm + 0.05, lay)
    spk = _oriented_box_manifold(np.array([0.0, spk_c[0], spk_c[1]]), (speaker_width_mm, speaker_depth_mm, speaker_height_mm), basis_c)

    hit_spk_l = float((l_asm ^ spk).volume())
    hit_spk_r = float((r_asm ^ spk).volume())

    port_zone = manifold3d.Manifold.cube([200.0, 170.0, 300.0], center=True).translate([0.0, 235.0, 300.0])
    hit_port = float((l_asm ^ port_zone).volume() + (r_asm ^ port_zone).volume())

    tie_hits = {}
    for name, yc in (("front", dovetail_y_front_mm), ("rear", dovetail_y_rear_mm)):
        tb_asm = tie_m.translate([0.0, yc, dovetail_floor_stop_mm + 0.02])
        tie_hits[name] = (float((l_asm ^ tb_asm).volume()), float((r_asm ^ tb_asm).volume()))

    res = {
        "speaker_vs_left_mm3": round(hit_spk_l, 4),
        "speaker_vs_right_mm3": round(hit_spk_r, 4),
        "rear_port_span_mm": round(lay["clear_span_mm"], 2),
        "rear_port_zone_interference_mm3": round(hit_port, 4),
        "tie_front_left_mm3": round(tie_hits["front"][0], 4),
        "tie_front_right_mm3": round(tie_hits["front"][1], 4),
        "tie_rear_left_mm3": round(tie_hits["rear"][0], 4),
        "tie_rear_right_mm3": round(tie_hits["rear"][1], 4),
        "all_passed": (
            hit_spk_l < 1e-2 and hit_spk_r < 1e-2 and hit_port < 1e-2
            and max(tie_hits["front"]) < 1e-2 and max(tie_hits["rear"]) < 1e-2
        ),
    }
    print(f"[CHECK] Assembly verification: {res}")
    return res


def main() -> None:
    os.makedirs(EXPORTS_DIR, exist_ok=True)
    os.makedirs(PREVIEWS_DIR, exist_ok=True)

    lay = compute_layout()
    print("=== Polk Audio CS10 v3 Class-A Sculptural Art Stand (Catmull-Clark SubD) ===")
    print(f"Front H: {stand_height_mm:.1f} mm | Tilt: {tilt_angle_deg:.1f} deg | CG: ({lay['y_cg']:.1f}, {lay['z_cg']:.1f}) | Tip F/R: {lay['tip_fwd_deg']:.1f}/{lay['tip_rear_deg']:.1f} deg")

    left_m, subd_info = build_left_pedestal_v3(lay)
    right_m = left_m.scale([-1.0, 1.0, 1.0])
    tie_m = build_sculptural_tie_bar(lay)

    checks = verify_assembly(left_m, right_m, tie_m, lay)

    exp_l = write_binary_stl(left_m, os.path.join(EXPORTS_DIR, "polk_cs10_v3_left.stl"))
    exp_r = write_binary_stl(right_m, os.path.join(EXPORTS_DIR, "polk_cs10_v3_right.stl"))
    exp_t = write_binary_stl(tie_m, os.path.join(EXPORTS_DIR, "polk_cs10_v3_tie_bar.stl"))

    for nm, rec in (("LEFT", exp_l), ("RIGHT", exp_r), ("TIE_BAR", exp_t)):
        print(
            f"[EXPORT] {nm}: {rec['status']} shells={rec['shells']} vol={rec['volume_cm3']} cm3 "
            f"printed_petg=~{rec['mass_printed_petg_g']}g bed={rec['bed_contact_cm2']} cm2 "
            f"ov>50={rec['elev_overhang_gt50_cm2']} cm2 bbox={rec['bbox_mm']} z_min={rec['z_min']}"
        )

    # Also save Level-1 control mesh JSON for FreeCAD STEP builder & schematic
    cage = build_v3_control_cage(lay)
    v0, f0 = cage.compact()
    v1, f1 = catmull_clark(v0, f0, levels=1)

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
            "min_strut_thickness_mm": min_strut_thickness_mm,
            "pedestal_center_inset_mm": pedestal_center_inset_mm,
            "pad_pocket_size_mm": pad_pocket_size_mm,
            "pad_pocket_depth_mm": pad_pocket_depth_mm,
            "dovetail_depth_mm": dovetail_depth_mm,
            "dovetail_mouth_mm": dovetail_mouth_mm,
            "dovetail_floor_mm": dovetail_floor_mm,
            "dovetail_clearance_mm": dovetail_clearance_mm,
            "dovetail_floor_stop_mm": dovetail_floor_stop_mm,
            "dovetail_socket_top_z_mm": dovetail_socket_top_z_mm,
            "dovetail_y_front_mm": dovetail_y_front_mm,
            "dovetail_y_rear_mm": dovetail_y_rear_mm,
            "tie_bar_height_mm": tie_bar_height_mm,
            "subdiv_levels": subdiv_levels,
        },
        "layout": {k: round(float(v), 4) for k, v in lay.items()},
        "subd": subd_info,
        "checks": checks,
        "exports": {"left": exp_l, "right": exp_r, "tie_bar": exp_t},
    }
    with open(os.path.join(EXPORTS_DIR, "v3_subd_metrics.json"), "w", encoding="utf-8") as fh:
        json.dump(metrics, fh, indent=2)

    with open(os.path.join(EXPORTS_DIR, "v3_level1_cage.json"), "w", encoding="utf-8") as fh:
        json.dump({"verts": [[round(float(c), 3) for c in p] for p in v1], "quads": f1.tolist()}, fh)


if __name__ == "__main__":
    main()
