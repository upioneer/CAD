#!/usr/bin/env python3
"""
Elegoo Neptune 3 Pro Reinforced Spool Holder Remix (3 Alien Meter Variants)

Loads the stock Spool_holder_EN3P.stl, preserves the exact bit-for-bit stock
external thread geometry (shifted +2.90mm in Z), and reinforces BOTH weak
points identified from a snapped PLA print:
  1. End plate thickened from 2.10mm -> 5.00mm with an R=5.0mm concave root
     fillet + tapered internal reinforcement sleeve (ID 19.0mm, 5.5mm root wall).
  2. Threaded mounting end reinforced with a matching tapered internal sleeve
     (ID 19.0mm), increasing thread root wall thickness from 1.44mm -> 4.44mm
     (over 3x thicker) plus a smooth spool-side shoulder collar blend.

Exports 3 watertight, 100% support-free upright-printable STL variants:
  * exports/spool_holder_en3p_solid_0pct.stl  (0% Classical Solid)
  * exports/spool_holder_en3p_aero_50pct.stl  (50% Aerospace Topo)
  * exports/spool_holder_en3p_alien_80pct.stl (80% Biomimetic Exo-Frame)
"""

import math
import os
import struct
import numpy as np
import manifold3d as m3d

HERE = os.path.dirname(os.path.abspath(__file__))
STOCK_STL = os.path.join(HERE, "Spool_holder_EN3P.stl")
OUT_DIR = os.path.join(HERE, "exports")

# ==============================================================================
# PARAMETRIC SPECIFICATIONS (Millimeters)
# ==============================================================================

Z_SHIFT = 2.90                  # shifts stock flange top 2.10 -> 5.00mm
STOCK_TOP_Z = 106.102           # measured from Spool_holder_EN3P.stl
NEW_TOP_Z = STOCK_TOP_Z + Z_SHIFT  # 109.002mm

FLANGE_R = 22.50                # 45.0mm OD (matches stock)
FLANGE_H = 5.00                 # thickened from 2.10mm
FLANGE_CHAMFER = 0.80           # bottom/top outer rim chamfer
FILLET_R = 5.00                 # concave flange-to-barrel root fillet (Z=5..10)

BARREL_OD_R = 15.00             # 30.0mm OD (matches stock)
BARREL_ID_R = 12.50             # 25.0mm stock bore
REINF_ID_R = 9.50               # 19.0mm reinforced bore at both ends
SLEEVE_OUT_R = 13.40            # overlaps 0.90mm into barrel wall, <13.935 thread root!

# Flange internal tapered sleeve (Z=0..22)
FLANGE_SLEEVE_FULL_Z = 12.00
FLANGE_SLEEVE_END_Z = 22.00

# Thread-end internal tapered sleeve (Z=84..109.002)
THREAD_SLEEVE_START_Z = 84.00
THREAD_SLEEVE_FULL_Z = 92.00

# External spool-side collar ramp (strictly below Z=99.0 bracket seating face)
COLLAR_BLEND_Z0 = 94.50
COLLAR_BLEND_Z1 = 98.00
COLLAR_R = 15.98

CIRC_SEG = 128                  # smooth circular revolution facets
FILLET_STEPS = 24


# ==============================================================================
# BINARY STL IO
# ==============================================================================

def load_binary_stl(path):
    with open(path, "rb") as f:
        f.read(80)
        n_tri = struct.unpack("<I", f.read(4))[0]
        raw = np.frombuffer(
            f.read(n_tri * 50),
            dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]),
        )
    pts = raw["v"].reshape(-1, 3)
    uniq, inv = np.unique(np.round(pts, 4), axis=0, return_inverse=True)
    tris = inv.reshape(-1, 3).astype(np.uint32)
    return m3d.Manifold(m3d.Mesh(vert_properties=uniq.astype(np.float32), tri_verts=tris))


def save_binary_stl(manifold_obj, path, header=b"Neptune3Pro Reinforced Spool Holder"):
    mesh = manifold_obj.to_mesh()
    verts = np.asarray(mesh.vert_properties[:, :3], dtype=np.float32)
    tris = np.asarray(mesh.tri_verts, dtype=np.uint32)
    v0 = verts[tris[:, 0]]
    v1 = verts[tris[:, 1]]
    v2 = verts[tris[:, 2]]
    cross = np.cross(v1 - v0, v2 - v0)
    norms = np.linalg.norm(cross, axis=1, keepdims=True)
    norms = np.where(norms < 1e-12, 1.0, norms)
    normals = (cross / norms).astype(np.float32)

    rec = np.zeros(len(tris), dtype=np.dtype([
        ("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")
    ]))
    rec["n"] = normals
    rec["v"][:, 0, :] = v0
    rec["v"][:, 1, :] = v1
    rec["v"][:, 2, :] = v2

    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        hdr = header[:80].ljust(80, b"\x00")
        f.write(hdr)
        f.write(struct.pack("<I", len(tris)))
        f.write(rec.tobytes())
    return verts, tris, normals


# ==============================================================================
# SOLID BUILDERS
# ==============================================================================

def _revolve_profile_rz(rz_pts, segs=CIRC_SEG):
    """Revolves a closed CCW 2D (r, z) polygon around the Z axis."""
    cs = m3d.CrossSection([[(float(r), float(z)) for r, z in rz_pts]])
    return m3d.Manifold.revolve(cs, circular_segments=segs)


def build_base_reinforced():
    """Builds the 0% solid reinforced manifold preserving exact stock threads."""
    stock = load_binary_stl(STOCK_STL).translate((0.0, 0.0, Z_SHIFT))
    if stock.status() != m3d.Error.NoError or stock.is_empty():
        raise RuntimeError(f"Stock STL failed manifold load: {stock.status()}")

    # 1. Thickened 5.0mm chamfered flange + R=5.0mm concave fillet + flange root sleeve
    # Note: r starts slightly inside REINF_ID_R (9.0) and we subtract exact Ø19.0 core at end.
    flange_rz = [
        (REINF_ID_R - 0.5, 0.0),
        (FLANGE_R - FLANGE_CHAMFER, 0.0),
        (FLANGE_R, FLANGE_CHAMFER),
        (FLANGE_R, FLANGE_H - FLANGE_CHAMFER),
        (FLANGE_R - FLANGE_CHAMFER, FLANGE_H),
    ]
    # Concave R=5.0 fillet arc centered at (20.0, 10.0), theta from -90° to -180°
    cx, cz = BARREL_OD_R + FILLET_R, FLANGE_H + FILLET_R
    for i in range(FILLET_STEPS + 1):
        ang = math.radians(-90.0 - 90.0 * (i / FILLET_STEPS))
        flange_rz.append((cx + FILLET_R * math.cos(ang), cz + FILLET_R * math.sin(ang)))
    flange_rz.extend([
        (SLEEVE_OUT_R, FLANGE_H + FILLET_R),
        (SLEEVE_OUT_R, FLANGE_SLEEVE_END_Z),
        (BARREL_ID_R + 0.05, FLANGE_SLEEVE_END_Z),
        (REINF_ID_R - 0.5, FLANGE_SLEEVE_FULL_Z),
    ])
    flange_solid = _revolve_profile_rz(flange_rz)

    # 2. Threaded-end internal tapered reinforcement sleeve (strictly inside thread roots)
    # Overshoot Z=109.5 and clip cleanly at NEW_TOP_Z to avoid coplanar z-fighting.
    thread_rz = [
        (BARREL_ID_R + 0.05, THREAD_SLEEVE_START_Z),
        (SLEEVE_OUT_R, THREAD_SLEEVE_START_Z),
        (SLEEVE_OUT_R, NEW_TOP_Z + 0.5),
        (REINF_ID_R - 0.5, NEW_TOP_Z + 0.5),
        (REINF_ID_R - 0.5, THREAD_SLEEVE_FULL_Z),
    ]
    thread_sleeve = _revolve_profile_rz(thread_rz)

    # 3. External spool-side collar ramp blend (strictly below Z=99.0 bracket shoulder)
    collar_rz = [
        (SLEEVE_OUT_R, COLLAR_BLEND_Z0),
        (BARREL_OD_R, COLLAR_BLEND_Z0),
        (COLLAR_R, COLLAR_BLEND_Z1),
        (SLEEVE_OUT_R, COLLAR_BLEND_Z1),
    ]
    collar_blend = _revolve_profile_rz(collar_rz)

    combined = stock + flange_solid + thread_sleeve + collar_blend

    # Clip cleanly to [0.0, NEW_TOP_Z] and cut exact Ø19.0mm through-bore
    clip_box = m3d.Manifold.cube((60.0, 60.0, NEW_TOP_Z), center=True).translate(
        (0.0, 0.0, NEW_TOP_Z / 2.0)
    )
    bore = m3d.Manifold.cylinder(NEW_TOP_Z + 4.0, REINF_ID_R, REINF_ID_R, CIRC_SEG).translate(
        (0.0, 0.0, -2.0)
    )
    return (combined ^ clip_box) - bore


def _radial_diamond_wedge(half_ang_deg, half_h, r_in, r_out, z_c, angle_deg, bevel=0.6):
    """Builds a self-supporting radial wedge diamond cutter (<=45 deg overhang)."""
    # Create a 2D diamond in (X=radial, Y=height) -> extrude? Better:
    # Build an extruded prism along X with slight rounded/flat side corners,
    # tapered in angle by slicing a diamond cross-section from r_in to r_out!
    # Easiest exact watertight method: loft/hull 8 vertices in manifold3d!
    a0 = math.radians(-half_ang_deg)
    a1 = math.radians(+half_ang_deg)
    verts = []
    for r in (r_in, r_out):
        # 4 corners: right (+a), top (+h), left (-a), bottom (-h)
        # Slightly truncated side tips (bevel) give crisp aerospace fillets
        verts.extend([
            [r * math.cos(a1), r * math.sin(a1), z_c - bevel],
            [r * math.cos(a1), r * math.sin(a1), z_c + bevel],
            [r, 0.0, z_c + half_h],
            [r * math.cos(a0), r * math.sin(a0), z_c + bevel],
            [r * math.cos(a0), r * math.sin(a0), z_c - bevel],
            [r, 0.0, z_c - half_h],
        ])
    hull = m3d.Manifold.batch_hull([m3d.Manifold.hull_points(verts)])
    return hull.rotate((0.0, 0.0, angle_deg))


def _flange_arc_window_rounded(r_in, r_out, half_ang_deg, corner_r, z0, z1, angle_deg, steps=12):
    """Builds a clean rounded-corner CCW sector cutout through the flange."""
    pts = []
    # CCW: outer arc (-half -> +half), then inner arc (+half -> -half)
    for i in range(steps + 1):
        a = math.radians(-half_ang_deg + 2.0 * half_ang_deg * (i / steps))
        pts.append([r_out * math.cos(a), r_out * math.sin(a)])
    for i in range(steps + 1):
        a = math.radians(+half_ang_deg - 2.0 * half_ang_deg * (i / steps))
        pts.append([r_in * math.cos(a), r_in * math.sin(a)])
    cs = m3d.CrossSection([pts]).offset(-corner_r, m3d.JoinType.Round, circular_segments=20)
    cs = cs.offset(+corner_r, m3d.JoinType.Round, circular_segments=20)
    return cs.extrude(z1 - z0).translate((0.0, 0.0, z0)).rotate((0.0, 0.0, angle_deg))


def build_aero_50(base):
    """50% Aerospace Topo: 6 teardrop flange cutouts + 2 staggered diamond truss rings."""
    cutters = []
    # 6 rounded radial flange cutouts (leaves 2.0mm outer rim + 6 wide buttress spokes)
    for k in range(6):
        ang = k * 60.0
        cutters.append(_flange_arc_window_rounded(
            r_in=17.4, r_out=20.5, half_ang_deg=13.0, corner_r=0.9,
            z0=-1.0, z1=11.0, angle_deg=ang,
        ))
    # 2 staggered rings of 6 self-supporting 45-deg diamond barrel vents (Z=29..75)
    # Strictly clear of flange sleeve (Z<=22) and thread sleeve (Z>=84).
    for z_c, phase in ((38.0, 0.0), (66.0, 30.0)):
        for k in range(6):
            cutters.append(_radial_diamond_wedge(
                half_ang_deg=17.0, half_h=9.0,
                r_in=10.5, r_out=17.5,
                z_c=z_c, angle_deg=phase + k * 60.0, bevel=0.8,
            ))
    return base - m3d.Manifold.batch_boolean(cutters, m3d.OpType.Add)


def build_alien_80(base):
    """80% Biomimetic Exo-Frame: scalloped flange lobes + 4 helical diamond rings."""
    cutters = []
    # 6 sculpted skeletal flange windows aligned with primary OD lobes (0,60,...)
    for k in range(6):
        ang = k * 60.0
        cutters.append(_flange_arc_window_rounded(
            r_in=16.5, r_out=20.2, half_ang_deg=16.0, corner_r=1.0,
            z0=-1.0, z1=11.5, angle_deg=ang,
        ))
    # 6 organic perimeter arch scallops between lobes (30,90,...), dipping to r=20.5mm
    for k in range(6):
        ang = math.radians(30.0 + k * 60.0)
        sc_r = 3.6
        sc_dist = 20.5 + sc_r
        cutters.append(
            m3d.Manifold.cylinder(12.0, sc_r, sc_r, 40).translate(
                (sc_dist * math.cos(ang), sc_dist * math.sin(ang), -1.0)
            )
        )
    # 4 staggered helical rings of tall <=45-deg organic barrel fenestrations (Z=22..81)
    # Keeps flange root sleeve (0..22) and thread root sleeve (84..109) 100% solid.
    for z_c, phase in ((29.0, 0.0), (44.0, 30.0), (59.0, 0.0), (74.0, 30.0)):
        for k in range(6):
            cutters.append(_radial_diamond_wedge(
                half_ang_deg=19.0, half_h=7.2,
                r_in=10.5, r_out=17.5,
                z_c=z_c, angle_deg=phase + k * 60.0, bevel=1.0,
            ))
    return base - m3d.Manifold.batch_boolean(cutters, m3d.OpType.Add)


# ==============================================================================
# VERIFICATION & AUDIT
# ==============================================================================

def audit_variant(label, manifold_obj, stock_shifted_verts, stl_path):
    status = manifold_obj.status()
    comps = len(manifold_obj.decompose())
    vol_cm3 = manifold_obj.volume() / 1000.0
    petg_g = vol_cm3 * 1.27

    verts, tris, norms = save_binary_stl(manifold_obj, stl_path, header=label.encode("ascii", "ignore"))
    mn, mx = verts.min(axis=0), verts.max(axis=0)
    sz = mx - mn

    # Thread preservation check: max outer radius in Z=[100..108.5] must match stock
    m_thr_new = (verts[:, 2] >= 100.0) & (verts[:, 2] <= 108.5)
    m_thr_stk = (stock_shifted_verts[:, 2] >= 100.0) & (stock_shifted_verts[:, 2] <= 108.5)
    r_new_max = np.hypot(verts[m_thr_new, 0], verts[m_thr_new, 1]).max()
    r_stk_max = np.hypot(stock_shifted_verts[m_thr_stk, 0], stock_shifted_verts[m_thr_stk, 1]).max()
    r_diff = abs(r_new_max - r_stk_max)

    # Elevated overhang breakdown (excluding Z=0 bed contact & stock thread undersides Z>=98.5)
    v0, v1, v2 = verts[tris[:, 0]], verts[tris[:, 1]], verts[tris[:, 2]]
    z_mean = (v0[:, 2] + v1[:, 2] + v2[:, 2]) / 3.0
    area = 0.5 * np.linalg.norm(np.cross(v1 - v0, v2 - v0), axis=1)
    bed = (z_mean < 0.05) & (norms[:, 2] < -0.9)
    non_bed_area = area.sum() - area[bed].sum()
    custom_ovh = (z_mean >= 0.05) & (z_mean < 98.5) & (norms[:, 2] < -0.7071)
    ovh_area = area[custom_ovh].sum()

    ok = (
        status == m3d.Error.NoError
        and comps == 1
        and abs(mn[2]) < 0.01
        and abs(mx[2] - NEW_TOP_Z) < 0.05
        and r_diff < 0.02
    )
    print(f"[{'OK' if ok else 'FAIL'}] {label}:")
    print(f"    tris={len(tris):6d} | vol={vol_cm3:6.2f} cm3 (~{petg_g:5.1f}g PETG) | comps={comps} | genus={manifold_obj.genus()}")
    print(f"    BBox: {sz[0]:.2f} x {sz[1]:.2f} x {sz[2]:.3f}mm (Z: {mn[2]:.3f}..{mx[2]:.3f})")
    print(f"    Bed contact: {area[bed].sum()/100:.2f} cm2 | Thread outer R delta: {r_diff:.4f}mm")
    print(f"    Custom-zone overhangs (<45deg, Z<98.5): {ovh_area:.1f} mm2 ({100*ovh_area/non_bed_area:.2f}% non-bed)")
    if not ok:
        raise RuntimeError(f"Audit failed for {label}")


def main():
    print("==================================================================")
    print("Elegoo Neptune 3 Pro Reinforced Spool Holder Remix (3 Variants)")
    print("==================================================================")
    stock_raw = load_binary_stl(STOCK_STL).translate((0.0, 0.0, Z_SHIFT))
    stock_verts = np.asarray(stock_raw.to_mesh().vert_properties[:, :3], dtype=np.float32)
    print(f"[Stock] vol={stock_raw.volume()/1000:.2f} cm3 (~{stock_raw.volume()/1000*1.27:.1f}g PETG) | shifted Z={Z_SHIFT:.2f}..{NEW_TOP_Z:.3f}mm")

    base = build_base_reinforced()
    aero = build_aero_50(base)
    alien = build_alien_80(base)

    variants = [
        ("Solid_0pct", base, os.path.join(OUT_DIR, "spool_holder_en3p_solid_0pct.stl")),
        ("Aero_50pct", aero, os.path.join(OUT_DIR, "spool_holder_en3p_aero_50pct.stl")),
        ("Alien_80pct", alien, os.path.join(OUT_DIR, "spool_holder_en3p_alien_80pct.stl")),
    ]
    for label, obj, path in variants:
        audit_variant(label, obj, stock_verts, path)

    print("==================================================================")
    print("All 3 reinforced variants exported cleanly.")


if __name__ == "__main__":
    main()
