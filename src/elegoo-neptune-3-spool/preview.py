#!/usr/bin/env python3
"""
Elegoo Neptune 3 Pro reinforced spool holder schematic: axial cutaway section,
3 Alien Meter variant elevations, and reinforced bottom flange plan as SVG.

Pure standard library. Mirrors neptune3_spool_remix.py.

Usage:
    python preview.py            # writes preview.svg next to this file
"""

import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))

TOTAL_H = 109.002
FLANGE_OD = 45.0
FLANGE_H = 5.0
FILLET_R = 5.0
BARREL_OD = 30.0
BARREL_ID = 25.0
REINF_ID = 19.0
THREAD_Z0 = 99.0


def axial_cutaway(ox, oy, s):
    """Half-section axial cutaway (X radial, Z up)."""
    p = []
    def Z(z):
        return oy - z * s

    # Centerline
    p.append(f'<line x1="{ox:.1f}" y1="{Z(-4):.1f}" x2="{ox:.1f}" y2="{Z(TOTAL_H + 5):.1f}" stroke="#555" stroke-width="1" stroke-dasharray="6 4"/>')

    # Outer symmetric walls (left & right silhouette)
    for side in (-1, 1):
        def X(r):
            return ox + side * r * s

        pts = [
            (X(REINF_ID / 2), Z(0.0)),
            (X(FLANGE_OD / 2 - 0.8), Z(0.0)),
            (X(FLANGE_OD / 2), Z(0.8)),
            (X(FLANGE_OD / 2), Z(FLANGE_H - 0.8)),
            (X(FLANGE_OD / 2 - 0.8), Z(FLANGE_H)),
            (X(BARREL_OD / 2 + FILLET_R), Z(FLANGE_H)),
            (X(BARREL_OD / 2 + 1.5), Z(FLANGE_H + 1.5)),
            (X(BARREL_OD / 2), Z(FLANGE_H + FILLET_R)),
            (X(BARREL_OD / 2), Z(94.5)),
            (X(15.98), Z(98.0)),
            (X(15.98), Z(THREAD_Z0)),
            (X(14.5), Z(100.2)),
            (X(15.9), Z(101.4)),
            (X(14.5), Z(102.6)),
            (X(15.9), Z(103.8)),
            (X(14.5), Z(105.0)),
            (X(15.9), Z(106.2)),
            (X(14.5), Z(107.4)),
            (X(15.2), Z(TOTAL_H)),
            (X(REINF_ID / 2), Z(TOTAL_H)),
            (X(REINF_ID / 2), Z(92.0)),
            (X(BARREL_ID / 2), Z(84.0)),
            (X(BARREL_ID / 2), Z(22.0)),
            (X(REINF_ID / 2), Z(12.0)),
        ]
        d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        p.append(f'<polygon points="{d}" fill="#1b2433" stroke="#63b3ed" stroke-width="1.3"/>')

        # Highlight reinforced root sleeves in amber/teal
        sl_bot = f"{X(REINF_ID/2):.1f},{Z(0):.1f} {X(BARREL_ID/2):.1f},{Z(0):.1f} {X(BARREL_ID/2):.1f},{Z(22):.1f} {X(REINF_ID/2):.1f},{Z(12):.1f}"
        sl_top = f"{X(REINF_ID/2):.1f},{Z(92):.1f} {X(BARREL_ID/2):.1f},{Z(84):.1f} {X(BARREL_ID/2):.1f},{Z(TOTAL_H):.1f} {X(REINF_ID/2):.1f},{Z(TOTAL_H):.1f}"
        p.append(f'<polygon points="{sl_bot}" fill="#c7a15c" fill-opacity="0.32" stroke="#c7a15c" stroke-width="0.9"/>')
        p.append(f'<polygon points="{sl_top}" fill="#c7a15c" fill-opacity="0.32" stroke="#c7a15c" stroke-width="0.9"/>')

    # Callouts
    p.append(f'<text x="{ox + 72:.1f}" y="{Z(103):.1f}" font-family="monospace" font-size="9.5" fill="#ff2fb3">Stock thread Z=99..109</text>')
    p.append(f'<text x="{ox + 72:.1f}" y="{Z(88):.1f}" font-family="monospace" font-size="9.5" fill="#c7a15c">4.44 mm root wall (3x)</text>')
    p.append(f'<text x="{ox + 72:.1f}" y="{Z(54):.1f}" font-family="monospace" font-size="9.5" fill="#68d391">ID 25.0 -&gt; OD 30.0</text>')
    p.append(f'<text x="{ox + 72:.1f}" y="{Z(15):.1f}" font-family="monospace" font-size="9.5" fill="#c7a15c">ID 19.0 sleeve (5.5w)</text>')
    p.append(f'<text x="{ox + 72:.1f}" y="{Z(2):.1f}" font-family="monospace" font-size="9.5" fill="#ddd">5.0 mm flange + R5</text>')
    p.append(f'<text x="{ox:.1f}" y="{oy + 18:.1f}" font-family="monospace" font-size="10" fill="#aaa" text-anchor="middle">H = {TOTAL_H:.3f} mm | OD 45.0</text>')
    return "\n    ".join(p)


def variant_elevations(ox, oy, s):
    p = []
    specs = [
        ("0% Solid", 0, "#63b3ed", "FS 3.60"),
        ("50% Aero", 2, "#4fd1c5", "FS 1.63"),
        ("80% Alien", 4, "#c084fc", "FS 1.02"),
    ]
    for idx, (label, rows, col, fs_txt) in enumerate(specs):
        cx = ox + idx * 112
        # Flange + barrel + threads silhouette
        p.append(f'<rect x="{cx - 22.5 * s:.1f}" y="{oy - 5 * s:.1f}" width="{45 * s:.1f}" height="{5 * s:.1f}" rx="2" fill="#171b24" stroke="{col}" stroke-width="1.3"/>')
        p.append(f'<rect x="{cx - 15 * s:.1f}" y="{oy - 99 * s:.1f}" width="{30 * s:.1f}" height="{94 * s:.1f}" fill="#171b24" stroke="{col}" stroke-width="1.3"/>')
        p.append(f'<rect x="{cx - 15.5 * s:.1f}" y="{oy - TOTAL_H * s:.1f}" width="{31 * s:.1f}" height="{10 * s:.1f}" fill="#1e2430" stroke="{col}" stroke-width="1.3"/>')
        # Diamond apertures
        if rows == 2:
            for zc in (38, 66):
                for dx in (-7, 7):
                    px, py = cx + dx * s, oy - zc * s
                    p.append(f'<polygon points="{px:.1f},{py - 7 * s:.1f} {px + 4.2 * s:.1f},{py:.1f} {px:.1f},{py + 7 * s:.1f} {px - 4.2 * s:.1f},{py:.1f}" fill="#0a0a0c" stroke="{col}" stroke-width="1"/>')
        elif rows == 4:
            for r_i, zc in enumerate((29, 44, 59, 74)):
                dxs = (-8.5, 0, 8.5) if r_i % 2 == 0 else (-5, 5)
                for dx in dxs:
                    px, py = cx + dx * s, oy - zc * s
                    p.append(f'<polygon points="{px:.1f},{py - 5.2 * s:.1f} {px + 3.4 * s:.1f},{py:.1f} {px:.1f},{py + 5.2 * s:.1f} {px - 3.4 * s:.1f},{py:.1f}" fill="#0a0a0c" stroke="{col}" stroke-width="1"/>')
        p.append(f'<text x="{cx:.1f}" y="{oy + 18:.1f}" font-family="monospace" font-size="10.5" fill="{col}" text-anchor="middle">{label}</text>')
        p.append(f'<text x="{cx:.1f}" y="{oy + 32:.1f}" font-family="monospace" font-size="9.5" fill="#aaa" text-anchor="middle">{fs_txt}</text>')
    return "\n    ".join(p)


def flange_plan(ox, oy, s):
    p = []
    # Bottom flange circles
    p.append(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{FLANGE_OD * 0.5 * s:.1f}" fill="#171b24" stroke="#4fd1c5" stroke-width="1.5"/>')
    # 6 rounded arc cutouts (50% Aero preview)
    for k in range(6):
        a = math.radians(k * 60.0)
        x = ox + 19.0 * s * math.cos(a)
        y = oy + 19.0 * s * math.sin(a)
        p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{2.4 * s:.1f}" fill="#0a0a0c" stroke="#4fd1c5" stroke-width="1"/>')
    p.append(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{BARREL_OD * 0.5 * s:.1f}" fill="none" stroke="#63b3ed" stroke-width="1.1" stroke-dasharray="4 3"/>')
    p.append(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{REINF_ID * 0.5 * s:.1f}" fill="#0a0a0c" stroke="#c7a15c" stroke-width="1.4"/>')
    p.append(f'<text x="{ox:.1f}" y="{oy + 4:.1f}" font-family="monospace" font-size="10" fill="#c7a15c" text-anchor="middle">ID 19</text>')
    p.append(f'<text x="{ox + FLANGE_OD * 0.5 * s + 18:.1f}" y="{oy - 10:.1f}" font-family="monospace" font-size="10.5" fill="#ddd">Flange OD 45.0 mm (5.0 mm thick)</text>')
    p.append(f'<text x="{ox + FLANGE_OD * 0.5 * s + 18:.1f}" y="{oy + 8:.1f}" font-family="monospace" font-size="10" fill="#4fd1c5">6x rounded sector cutouts (50% / 80%)</text>')
    p.append(f'<text x="{ox + FLANGE_OD * 0.5 * s + 18:.1f}" y="{oy + 26:.1f}" font-family="monospace" font-size="10" fill="#aaa">Upright print Z=0 | 0.01% custom overhang</text>')
    return "\n    ".join(p)


def write_svg(path):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="700" height="650" viewBox="0 0 700 650">
  <rect width="700" height="650" fill="#0a0a0c"/>
  <text x="24" y="32" font-family="monospace" font-size="15" fill="#fff">AXIAL CUTAWAY SECTION (Reinforced Sleeves &amp; Root Fillet)</text>
    {axial_cutaway(120, 395, 2.95)}
  <text x="355" y="76" font-family="monospace" font-size="15" fill="#fff">ALIEN METER VARIANTS</text>
    {variant_elevations(415, 395, 2.35)}
  <text x="24" y="468" font-family="monospace" font-size="15" fill="#fff">BOTTOM FLANGE PLAN (Z=0 Bed Contact Face)</text>
    {flange_plan(125, 558, 2.65)}
</svg>
'''
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"[preview] wrote {path}")


if __name__ == "__main__":
    write_svg(os.path.join(HERE, "preview.svg"))
