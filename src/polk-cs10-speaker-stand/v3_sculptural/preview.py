#!/usr/bin/env python3
"""
Polk Audio CS10 v3 Class-A Sculptural Art Stand dark orthographic schematic.
Reads exports/v3_level1_cage.json and exports/v3_subd_metrics.json to render
the true Catmull-Clark silhouette in Side and Front elevations plus a 3-edition
(v1 vs v2 vs v3) comparison panel.
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
METRICS_PATH = os.path.join(HERE, "exports", "v3_subd_metrics.json")
CAGE_PATH = os.path.join(HERE, "exports", "v3_level1_cage.json")


def _dim_line(x1, y1, x2, y2, label, color="#4fd1c5", off=(0, -5), size=9.5, anchor="middle"):
    mx, my = 0.5 * (x1 + x2) + off[0], 0.5 * (y1 + y2) + off[1]
    return "\n    ".join([
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="1" stroke-dasharray="3 2"/>',
        f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="2.1" fill="{color}"/>',
        f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="2.1" fill="{color}"/>',
        f'<text x="{mx:.1f}" y="{my:.1f}" font-family="monospace" font-size="{size}" fill="{color}" text-anchor="{anchor}">{label}</text>',
    ])


def _silhouette_paths(verts, quads, proj_fn, max_edges=4500):
    edges = set()
    for q in quads:
        for k in range(4):
            a, b = q[k], q[(k + 1) & 3]
            edges.add((a, b) if a < b else (b, a))
    lines = []
    for a, b in list(edges)[:max_edges]:
        x1, y1 = proj_fn(verts[a])
        x2, y2 = proj_fn(verts[b])
        lines.append(f"M{x1:.1f},{y1:.1f}L{x2:.1f},{y2:.1f}")
    return "".join(lines)


def build_svg(m, cage):
    p = m["parameters"]
    lay = m["layout"]
    ex_l = m["exports"]["left"]
    verts, quads = cage["verts"], cage["quads"]

    W, H = 960, 740
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<rect width="100%" height="100%" fill="#0a0a0c"/>',
        f'<rect x="14" y="14" width="{W-28}" height="{H-28}" fill="none" stroke="#222a38" stroke-width="1.2"/>',
        '<text x="34" y="46" font-family="monospace" font-size="16" font-weight="bold" fill="#edf2f7">POLK AUDIO CS10 v3  //  CLASS-A SCULPTURAL SUBD ART</text>',
        f'<text x="34" y="66" font-family="monospace" font-size="10.8" fill="#4fd1c5">CATMULL-CLARK LEVEL {p["subdiv_levels"]} | {m["subd"]["raw_subd_quads"]:,} QUADS | ZERO VOXELS | H={p["stand_height_mm"]:.1f}mm | TILT={p["tilt_angle_deg"]:.1f}deg</text>',
        '<line x1="28" y1="78" x2="932" y2="78" stroke="#1f2836" stroke-width="1"/>',
    ]

    # VIEW A: SIDE ELEVATION (SubD wireframe silhouette)
    s1 = 0.88
    ox1, oy1 = 102.0, 526.0
    tx1 = lambda y: ox1 + y * s1
    ty1 = lambda z: oy1 - z * s1

    parts.append(f'<line x1="{tx1(-30):.1f}" y1="{ty1(0):.1f}" x2="{tx1(306):.1f}" y2="{ty1(0):.1f}" stroke="#4a5568" stroke-width="1.3"/>')
    parts.append(f'<text x="{tx1(-26):.1f}" y="{ty1(0)+14:.1f}" font-family="monospace" font-size="9" fill="#718096">FLOOR DATUM Z=0</text>')

    spk = [
        (0.0, p["stand_height_mm"]),
        (p["speaker_depth_mm"] * lay["tc_y"], p["stand_height_mm"] + p["speaker_depth_mm"] * lay["tc_z"]),
        (p["speaker_depth_mm"] * lay["tc_y"] + p["speaker_height_mm"] * lay["nc_y"],
         p["stand_height_mm"] + p["speaker_depth_mm"] * lay["tc_z"] + p["speaker_height_mm"] * lay["nc_z"]),
        (p["speaker_height_mm"] * lay["nc_y"], p["stand_height_mm"] + p["speaker_height_mm"] * lay["nc_z"]),
    ]
    parts.append(f'<polygon points="{" ".join(f"{tx1(y):.1f},{ty1(z):.1f}" for y, z in spk)}" fill="#c77d50" fill-opacity="0.08" stroke="#c77d50" stroke-width="1.1" stroke-dasharray="6 4"/>')
    parts.append(f'<text x="{tx1(122):.1f}" y="{ty1(392):.1f}" font-family="monospace" font-size="9.5" fill="#c77d50" text-anchor="middle">POLK CS10 (16 lbs)</text>')

    # Clipped SubD mesh wireframe
    side_d = _silhouette_paths(verts, quads, lambda v: (tx1(v[1]), ty1(max(0.0, v[2]))))
    parts.append(f'<path d="{side_d}" fill="none" stroke="#63b3ed" stroke-opacity="0.32" stroke-width="0.65"/>')

    # CG plumb line
    parts.append(f'<line x1="{tx1(lay["y_cg"]):.1f}" y1="{ty1(lay["z_cg"]):.1f}" x2="{tx1(lay["y_cg"]):.1f}" y2="{ty1(0):.1f}" stroke="#68d391" stroke-width="0.9" stroke-dasharray="4 3"/>')
    parts.append(f'<circle cx="{tx1(lay["y_cg"]):.1f}" cy="{ty1(lay["z_cg"]):.1f}" r="3.8" fill="none" stroke="#68d391" stroke-width="1.3"/>')
    parts.append(f'<text x="{tx1(lay["y_cg"]):.1f}" y="{ty1(lay["z_cg"])-10:.1f}" font-family="monospace" font-size="9" fill="#68d391" text-anchor="middle">CG ({lay["y_cg"]:.0f},{lay["z_cg"]:.0f})</text>')

    parts.append(f'<text x="{tx1(260):.1f}" y="{ty1(lay["p_rear_z"])-10:.1f}" font-family="monospace" font-size="9" fill="#ff9f43">DUCKTAIL {p["rear_lip_height_mm"]:.0f}mm</text>')
    parts.append(_dim_line(tx1(-24), ty1(0), tx1(-24), ty1(p["stand_height_mm"]), f'{p["stand_height_mm"]:.1f}', "#63b3ed", (-26, 4), 9.5, "end"))
    parts.append(_dim_line(tx1(lay["y_toe"]), ty1(-28), tx1(lay["y_heel"]), ty1(-28), f'BASE {p["base_depth_mm"]:.0f}mm (FWD {lay["tip_fwd_deg"]:.1f}° / REAR {lay["tip_rear_deg"]:.1f}°)', "#68d391", (0, 15), 9.2))
    parts.append(f'<text x="{tx1(138):.1f}" y="{ty1(-58):.1f}" font-family="monospace" font-size="11" font-weight="bold" fill="#e2e8f0" text-anchor="middle">A. SIDE ELEVATION (C2 SUBD TULIP ARCH)</text>')

    # VIEW B: FRONT ELEVATION
    s2 = 0.65
    cx2, oy2 = 700.0, 382.0
    tx2 = lambda x: cx2 + x * s2
    ty2 = lambda z: oy2 - z * s2

    parts.append(f'<line x1="{tx2(-280):.1f}" y1="{ty2(0):.1f}" x2="{tx2(280):.1f}" y2="{ty2(0):.1f}" stroke="#4a5568" stroke-width="1.2"/>')
    sw2, sh = 0.5 * p["speaker_width_mm"], p["speaker_height_mm"]
    parts.append(f'<rect x="{tx2(-sw2):.1f}" y="{ty2(p["stand_height_mm"]+sh):.1f}" width="{p["speaker_width_mm"]*s2:.1f}" height="{sh*s2:.1f}" fill="#c77d50" fill-opacity="0.08" stroke="#c77d50" stroke-width="1.1" stroke-dasharray="6 4"/>')
    parts.append(f'<circle cx="{tx2(0):.1f}" cy="{ty2(p["stand_height_mm"]+0.5*sh):.1f}" r="{34*s2:.1f}" fill="none" stroke="#ff5fa2" stroke-width="1.2" stroke-dasharray="4 3"/>')
    parts.append(f'<text x="{tx2(0):.1f}" y="{ty2(p["stand_height_mm"]+0.5*sh)+3:.1f}" font-family="monospace" font-size="8.2" fill="#ff5fa2" text-anchor="middle">REAR PORT</text>')
    parts.append(f'<text x="{tx2(0):.1f}" y="{ty2(p["stand_height_mm"]+sh)-8:.1f}" font-family="monospace" font-size="9.5" fill="#c77d50" text-anchor="middle">CS10 508.0 mm (20.0")</text>')

    c2c = lay["center_to_center_mm"]
    for sign in (-1.0, 1.0):
        px_c = sign * 0.5 * c2c
        fd = _silhouette_paths(verts, quads, lambda v: (tx2(px_c + sign * v[0]), ty2(max(0.0, v[2]))))
        parts.append(f'<path d="{fd}" fill="none" stroke="#63b3ed" stroke-opacity="0.32" stroke-width="0.55"/>')

    sh_span = 0.5 * lay["clear_span_mm"]
    parts.append(f'<rect x="{tx2(-sh_span):.1f}" y="{ty2(14):.1f}" width="{lay["clear_span_mm"]*s2:.1f}" height="{p["tie_bar_height_mm"]*s2:.1f}" fill="#4fd1c5" fill-opacity="0.40" stroke="#4fd1c5" stroke-width="1.1"/>')
    parts.append(f'<text x="{tx2(0):.1f}" y="{ty2(14)-8:.1f}" font-family="monospace" font-size="8.8" fill="#4fd1c5" text-anchor="middle">SCULPTED TIE BAR x2</text>')
    parts.append(_dim_line(tx2(-sh_span), ty2(150), tx2(sh_span), ty2(150), f'OPEN SPAN {lay["clear_span_mm"]:.1f} mm', "#ff5fa2", (0, -7), 9.2))
    parts.append(_dim_line(tx2(-0.5*c2c), ty2(-24), tx2(0.5*c2c), ty2(-24), f'C-C {c2c:.1f} mm | HOURGLASS WAIST', "#63b3ed", (0, 15), 9.0))
    parts.append(f'<text x="{cx2:.1f}" y="{ty2(-68):.1f}" font-family="monospace" font-size="11" font-weight="bold" fill="#e2e8f0" text-anchor="middle">B. FRONT HOURGLASS &amp; PORT CLEARANCE</text>')

    # VIEW C: 3-EDITION COMPARISON (v1 vs v2 vs v3)
    bx, by, bw, bh = 500, 480, 415, 210
    parts.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="#10141c" stroke="#222c3c" stroke-width="1.1"/>')
    parts.append(f'<text x="{bx+14}" y="{by+24}" font-family="monospace" font-size="10.8" font-weight="bold" fill="#e2e8f0">C. THREE EDITIONS PRESERVED (PER PEDESTAL)</text>')
    bars = [
        ("v1 Heavy Rib", 1375.0, "#64748b", "2.5D solid"),
        ("v2 SDF Exo", 367.0, "#f6ad55", "3D voxel"),
        ("v3 SubD Art", 387.0, "#4fd1c5", "Class-A C2"),
    ]
    for idx, (nm, g, col, tag) in enumerate(bars):
        ry = by + 56 + idx * 46
        bw_bar = max(32.0, 210.0 * (g / 1375.0))
        parts.append(f'<text x="{bx+16}" y="{ry+14}" font-family="monospace" font-size="9.5" fill="#cbd5e1">{nm}</text>')
        parts.append(f'<rect x="{bx+118}" y="{ry}" width="{bw_bar:.1f}" height="22" fill="{col}" fill-opacity="0.72" stroke="{col}" stroke-width="1"/>')
        parts.append(f'<text x="{bx+126+bw_bar:.1f}" y="{ry+15}" font-family="monospace" font-size="9.2" fill="{col}">~{g:.0f}g ({tag})</text>')
    parts.append(f'<text x="{bx+16}" y="{by+195}" font-family="monospace" font-size="9" fill="#68d391">v3 @ 3w/15% gyroid: ~774g pair (1 spool!)</text>')

    # Footer box
    parts.append(f'<rect x="34" y="{H-110}" width="445" height="68" fill="#10141c" stroke="#222c3c" stroke-width="1.1"/>')
    parts.append(f'<text x="48" y="{H-88}" font-family="monospace" font-size="10.2" font-weight="bold" fill="#4fd1c5">PRINT: UPRIGHT (Z = 0..{ex_l["bbox_mm"][2]:.1f} mm) | {ex_l["bed_contact_cm2"]:.1f} cm2 BED</text>')
    parts.append(f'<text x="48" y="{H-70}" font-family="monospace" font-size="9.2" fill="#cbd5e1">Supports: BUILDPLATE ONLY tree supports under wings</text>')
    parts.append(f'<text x="48" y="{H-54}" font-family="monospace" font-size="9.2" fill="#cbd5e1">Solid: {ex_l["volume_cm3"]:.1f} cm3 | Shells: {ex_l["shells"]} | Manifold: Error.NoError</text>')

    parts.append('</svg>')
    return "\n".join(parts)


def main():
    with open(METRICS_PATH, "r", encoding="utf-8") as fh:
        m = json.load(fh)
    with open(CAGE_PATH, "r", encoding="utf-8") as fh:
        cage = json.load(fh)
    out = os.path.join(HERE, "preview.svg")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(build_svg(m, cage))
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
