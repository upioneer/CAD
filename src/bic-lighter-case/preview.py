#!/usr/bin/env python3
"""
BIC Lighter Case NOLA Remix schematic: front/back/side elevations, vertical
cutaway showing +1.0 mm walls & beveled bottom ejection hole, and oval plan.

Pure standard library. Mirrors bic_nola_remix.py.

Usage:
    python preview.py            # writes preview.svg next to this file
"""

import os

HERE = os.path.dirname(os.path.abspath(__file__))

W_MM, D_MM, H_MM = 29.35, 22.79, 70.70
CAV_D = 69.0
FLOOR_T = 1.70
PUNCH_D, BEVEL_D = 10.0, 12.2


def elevations(ox, oy, s):
    p = []
    # Front (-Y): NOLA Stacked 2x2
    fx = ox
    p.append(f'<rect x="{fx - W_MM * 0.5 * s:.1f}" y="{oy - H_MM * s:.1f}" width="{W_MM * s:.1f}" height="{H_MM * s:.1f}" rx="{2 * s:.1f}" fill="#171b24" stroke="#63b3ed" stroke-width="1.4"/>')
    p.append(f'<text x="{fx:.1f}" y="{oy - 54 * s:.1f}" font-family="serif" font-weight="bold" font-size="22" fill="#e2c99d" text-anchor="middle">NO</text>')
    p.append(f'<text x="{fx:.1f}" y="{oy - 41 * s:.1f}" font-family="serif" font-weight="bold" font-size="22" fill="#e2c99d" text-anchor="middle">LA</text>')
    p.append(f'<text x="{fx:.1f}" y="{oy + 18:.1f}" font-family="monospace" font-size="10" fill="#ddd" text-anchor="middle">FRONT (-Y)</text>')

    # Back (+Y): Fleur de Lis
    bx = ox + 145
    p.append(f'<rect x="{bx - W_MM * 0.5 * s:.1f}" y="{oy - H_MM * s:.1f}" width="{W_MM * s:.1f}" height="{H_MM * s:.1f}" rx="{2 * s:.1f}" fill="#171b24" stroke="#c7a15c" stroke-width="1.4"/>')
    fy = oy - 50 * s
    p.append(f'<polygon points="{bx:.1f},{fy - 14 * s:.1f} {bx + 5 * s:.1f},{fy:.1f} {bx:.1f},{fy + 12 * s:.1f} {bx - 5 * s:.1f},{fy:.1f}" fill="#c7a15c"/>')
    p.append(f'<path d="M {bx - 10 * s:.1f},{fy - 2 * s:.1f} Q {bx - 5 * s:.1f},{fy - 12 * s:.1f} {bx:.1f},{fy + 4 * s:.1f} Q {bx + 5 * s:.1f},{fy - 12 * s:.1f} {bx + 10 * s:.1f},{fy - 2 * s:.1f}" fill="none" stroke="#c7a15c" stroke-width="3"/>')
    p.append(f'<text x="{bx:.1f}" y="{oy + 18:.1f}" font-family="monospace" font-size="10" fill="#c7a15c" text-anchor="middle">BACK (+Y) Fleur</text>')

    # Side (+X): showing embossed reliefs
    sx = ox + 290
    p.append(f'<rect x="{sx - 10.6 * s:.1f}" y="{oy - H_MM * s:.1f}" width="{21.2 * s:.1f}" height="{H_MM * s:.1f}" rx="{1 * s:.1f}" fill="#171b24" stroke="#4fd1c5" stroke-width="1.4"/>')
    p.append(f'<rect x="{sx - 12.6 * s:.1f}" y="{oy - 58 * s:.1f}" width="{2.0 * s:.1f}" height="{18 * s:.1f}" fill="#e2c99d"/>')
    p.append(f'<rect x="{sx + 10.6 * s:.1f}" y="{oy - 60 * s:.1f}" width="{2.2 * s:.1f}" height="{24 * s:.1f}" fill="#c7a15c"/>')
    p.append(f'<text x="{sx:.1f}" y="{oy + 18:.1f}" font-family="monospace" font-size="10" fill="#4fd1c5" text-anchor="middle">SIDE (+X) {D_MM:.1f}</text>')
    return "\n    ".join(p)


def cutaway_section(ox, oy, s):
    p = []
    # Outer wall & reinforced cavity
    p.append(f'<rect x="{ox - 14.7 * s:.1f}" y="{oy - H_MM * s:.1f}" width="{29.4 * s:.1f}" height="{H_MM * s:.1f}" fill="#1b2433" stroke="#63b3ed" stroke-width="1.3"/>')
    p.append(f'<rect x="{ox - 12.7 * s:.1f}" y="{oy - H_MM * s:.1f}" width="{25.4 * s:.1f}" height="{CAV_D * s:.1f}" fill="#0a0a0c" stroke="#4fd1c5" stroke-width="1.1"/>')
    # Enlarged beveled finger ejection hole through 1.70 mm floor
    p.append(f'<polygon points="{ox - PUNCH_D * 0.5 * s:.1f},{oy - FLOOR_T * s:.1f} {ox + PUNCH_D * 0.5 * s:.1f},{oy - FLOOR_T * s:.1f} {ox + BEVEL_D * 0.5 * s:.1f},{oy:.1f} {ox - BEVEL_D * 0.5 * s:.1f},{oy:.1f}" fill="#0a0a0c" stroke="#ff2fb3" stroke-width="1.3"/>')
    p.append(f'<text x="{ox:.1f}" y="{oy - 44 * s:.1f}" font-family="monospace" font-size="9.5" fill="#4fd1c5" text-anchor="middle">BIC cavity</text>')
    p.append(f'<text x="{ox:.1f}" y="{oy - 32 * s:.1f}" font-family="monospace" font-size="9.5" fill="#4fd1c5" text-anchor="middle">69.0 deep</text>')
    p.append(f'<text x="{ox + 56:.1f}" y="{oy - 10:.1f}" font-family="monospace" font-size="9.5" fill="#ff2fb3">O10.0 -&gt; O12.2</text>')
    p.append(f'<text x="{ox + 56:.1f}" y="{oy + 6:.1f}" font-family="monospace" font-size="9.5" fill="#ddd">1.70 mm floor</text>')
    p.append(f'<text x="{ox:.1f}" y="{oy + 18:.1f}" font-family="monospace" font-size="10" fill="#aaa" text-anchor="middle">Wall 1.72..2.00 mm (+1.0)</text>')
    return "\n    ".join(p)


def oval_plan(ox, oy, s):
    p = []
    # Top rim oval & bottom finger punch oval side by side
    p.append(f'<ellipse cx="{ox:.1f}" cy="{oy:.1f}" rx="{14.7 * s:.1f}" ry="{10.6 * s:.1f}" fill="#171b24" stroke="#63b3ed" stroke-width="1.4"/>')
    p.append(f'<ellipse cx="{ox:.1f}" cy="{oy:.1f}" rx="{12.7 * s:.1f}" ry="{8.6 * s:.1f}" fill="#0a0a0c" stroke="#4fd1c5" stroke-width="1.2"/>')
    p.append(f'<text x="{ox:.1f}" y="{oy + 40:.1f}" font-family="monospace" font-size="10" fill="#ddd" text-anchor="middle">TOP RIM (+Z) 2.0 mm wall</text>')

    bx = ox + 260
    p.append(f'<ellipse cx="{bx:.1f}" cy="{oy:.1f}" rx="{14.7 * s:.1f}" ry="{10.6 * s:.1f}" fill="#171b24" stroke="#c7a15c" stroke-width="1.4"/>')
    p.append(f'<circle cx="{bx:.1f}" cy="{oy:.1f}" r="{BEVEL_D * 0.5 * s:.1f}" fill="#0a0a0c" stroke="#ff2fb3" stroke-width="1.3"/>')
    p.append(f'<circle cx="{bx:.1f}" cy="{oy:.1f}" r="{PUNCH_D * 0.5 * s:.1f}" fill="none" stroke="#ff2fb3" stroke-width="1" stroke-dasharray="3 2"/>')
    p.append(f'<text x="{bx:.1f}" y="{oy + 40:.1f}" font-family="monospace" font-size="10" fill="#ff2fb3" text-anchor="middle">BOTTOM (-Z) Beveled punch</text>')
    p.append(f'<text x="{ox + 130:.1f}" y="{oy + 64:.1f}" font-family="monospace" font-size="10" fill="#aaa" text-anchor="middle">H = {H_MM:.2f} mm | W = {W_MM:.2f} mm | D = {D_MM:.2f} mm | Print upright Z=0 (0 supports)</text>')
    return "\n    ".join(p)


def write_svg(path):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="700" height="540" viewBox="0 0 700 540">
  <rect width="700" height="540" fill="#0a0a0c"/>
  <text x="24" y="32" font-family="monospace" font-size="15" fill="#fff">ELEVATIONS (Front NOLA, Back Fleur, Side)</text>
    {elevations(95, 315, 3.1)}
  <text x="490" y="32" font-family="monospace" font-size="15" fill="#fff">CUTAWAY</text>
    {cutaway_section(536, 315, 3.1)}
  <text x="24" y="388" font-family="monospace" font-size="15" fill="#fff">OVAL PLAN (Top Rim &amp; Beveled Bottom Ejection Hole)</text>
    {oval_plan(200, 446, 2.75)}
</svg>
'''
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"[preview] wrote {path}")


if __name__ == "__main__":
    write_svg(os.path.join(HERE, "preview.svg"))
