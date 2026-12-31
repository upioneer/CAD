#!/usr/bin/env python3
"""
Parametric Magnetic Pocket Case dark orthographic schematic preview.

Pure Python stdlib (no FreeCAD). Mirrors `magnetic_pocket_case.py` defaults and
writes `preview.svg` in the repository's `#0a0a0c` dark technical schematic style.

Usage:
    python preview.py
"""

import os

HERE = os.path.dirname(os.path.abspath(__file__))

# Mirrors magnetic_pocket_case.py default 6-channel / 6-magnet build
CH_N = 6
CH_D = 15.875
CH_R = CH_D / 2.0
CH_L = 101.6
DIV_T = 1.80
PERIM_W = 5.60
HALF_H = 10.60
CLOSED_H = 2.0 * HALF_H

BODY_W = CH_N * CH_D + (CH_N - 1) * DIV_T + 2.0 * PERIM_W   # 115.45
BODY_L = CH_L + 2.0 * PERIM_W                                # 112.80
GROOVE_W = BODY_W - PERIM_W                                  # 109.85
GROOVE_L = BODY_L - PERIM_W                                  # 107.20
MAG_D = 10.0
MAG_H = 0.95
MAG_PKT_D = 10.45
MAG_Z0, MAG_Z1 = 9.00, 10.20
MAG_SKIN = 0.40
BOSS_R = MAG_PKT_D / 2.0 + 2.40
LIP_T, LIP_H, LIP_CLR = 1.60, 1.60, 0.35


def ch_centers_x():
    start = -BODY_W / 2.0 + PERIM_W + CH_R
    return [start + i * (CH_D + DIV_T) for i in range(CH_N)]


def mag_centers():
    cx, cy = BODY_W / 2.0 + 2.60, BODY_L / 2.0 + 2.60
    return [(-cx, -cy, True), (+cx, -cy, True), (+cx, +cy, True), (-cx, +cy, True),
            (0.0, -(BODY_L / 2.0 + 6.20), False), (0.0, +(BODY_L / 2.0 + 6.20), False)]


def plan_view(ox, oy, s):
    def X(x):
        return ox + x * s

    def Y(y):
        return oy - y * s

    p = []
    p.append(f'<rect x="{X(-BODY_W/2):.1f}" y="{Y(BODY_L/2):.1f}" width="{BODY_W*s:.1f}" '
             f'height="{BODY_L*s:.1f}" rx="{5*s:.1f}" fill="#17171b" stroke="#666" stroke-width="1.2"/>')
    for mx, my, is_corner in mag_centers():
        col = "#4ac6b7" if is_corner else "#e0861c"
        dash = "" if is_corner else ' stroke-dasharray="3 2"'
        p.append(f'<circle cx="{X(mx):.1f}" cy="{Y(my):.1f}" r="{BOSS_R*s:.1f}" '
                 f'fill="#17171b" stroke="#666" stroke-width="1"{dash}/>')
        p.append(f'<circle cx="{X(mx):.1f}" cy="{Y(my):.1f}" r="{(MAG_PKT_D/2)*s:.1f}" '
                 f'fill="#0c1e24" stroke="{col}" stroke-width="1.1"{dash}/>')
    p.append(f'<rect x="{X(-GROOVE_W/2):.1f}" y="{Y(GROOVE_L/2):.1f}" width="{GROOVE_W*s:.1f}" '
             f'height="{GROOVE_L*s:.1f}" rx="{3*s:.1f}" fill="none" stroke="#ff2fb3" '
             f'stroke-width="1.1" stroke-dasharray="4 2"/>')
    for cx in ch_centers_x():
        p.append(f'<rect x="{X(cx - CH_R):.1f}" y="{Y(CH_L/2):.1f}" width="{CH_D*s:.1f}" '
                 f'height="{CH_L*s:.1f}" rx="1.5" fill="#0d1b2e" stroke="#4a6fa5" stroke-width="1.1"/>')
        p.append(f'<line x1="{X(cx):.1f}" y1="{Y(-CH_L/2):.1f}" x2="{X(cx):.1f}" y2="{Y(CH_L/2):.1f}" '
                 f'stroke="#2c4f7a" stroke-width="0.7" stroke-dasharray="3 3"/>')
    p.append(f'<text x="{ox:.1f}" y="{Y(-BODY_L/2 - 19.5):.1f}" font-family="monospace" font-size="9.5" fill="#ddd" text-anchor="middle">'
             f'6 x 15.88mm (5/8") x 101.6mm (4")  |  BODY {BODY_W:.1f} x {BODY_L:.1f}mm  |  4 OR 6 MAGNETS (--magnets 4|6)</text>')
    p.append(f'<text x="{X(0):.1f}" y="{Y(BODY_L/2 + 15.5):.1f}" font-family="monospace" font-size="8.8" fill="#e0861c" text-anchor="middle">'
             f'OPTIONAL MID-END LUGS (6-MAGNET DEFAULT)</text>')
    return "\n  ".join(p)


def section_aa(ox, oy, s):
    """Cross section A-A across 6 channels (Base + Lid closed, stepped rim)."""
    def X(x):
        return ox + x * s

    def Z(z):
        return oy - z * s

    p = []
    p.append(f'<rect x="{X(-BODY_W/2):.1f}" y="{Z(HALF_H):.1f}" width="{BODY_W*s:.1f}" '
             f'height="{HALF_H*s:.1f}" fill="#1f2228" stroke="#666" stroke-width="1"/>')
    p.append(f'<rect x="{X(-BODY_W/2):.1f}" y="{Z(CLOSED_H):.1f}" width="{BODY_W*s:.1f}" '
             f'height="{HALF_H*s:.1f}" fill="#262c36" stroke="#777" stroke-width="1"/>')
    for cx in ch_centers_x():
        p.append(f'<circle cx="{X(cx):.1f}" cy="{Z(HALF_H):.1f}" r="{CH_R*s:.1f}" '
                 f'fill="#0a0a0c" stroke="#4a6fa5" stroke-width="1.1"/>')
    for sx in (-1.0, +1.0):
        gx = sx * GROOVE_W / 2.0
        gw = LIP_T + 2.0 * LIP_CLR
        p.append(f'<rect x="{X(gx - gw/2):.1f}" y="{Z(HALF_H + LIP_H + 0.40):.1f}" '
                 f'width="{gw*s:.1f}" height="{(LIP_H + 0.40)*s:.1f}" fill="#0a0a0c" stroke="#ff2fb3" stroke-width="0.9"/>')
        p.append(f'<rect x="{X(gx - LIP_T/2):.1f}" y="{Z(HALF_H + LIP_H):.1f}" '
                 f'width="{LIP_T*s:.1f}" height="{LIP_H*s:.1f}" fill="#4ac6b7" stroke="#2c8f83" stroke-width="0.7"/>')
    p.append(f'<text x="{ox:.1f}" y="{Z(0) + 17:.1f}" font-family="monospace" font-size="9.2" fill="#ddd" text-anchor="middle">'
             f'SECTION A-A: CLOSED {CLOSED_H:.1f}mm  |  1.8mm DIVIDERS  |  +0.35mm/SIDE STEPPED SHEAR-LOCK RIM</text>')
    return "\n  ".join(p)


def detail_magnet(ox, oy, s):
    """Zoomed Detail B: embedded magnet pause-at-layer cutaway (Base half, Z=0..10.60)."""
    def X(x):
        return ox + x * s

    def Z(z):
        return oy - (z - 7.2) * s

    p = []
    p.append(f'<rect x="{X(-BOSS_R):.1f}" y="{Z(HALF_H):.1f}" width="{2*BOSS_R*s:.1f}" '
             f'height="{(HALF_H - 7.2)*s:.1f}" fill="#1f2228" stroke="#666" stroke-width="1"/>')
    p.append(f'<rect x="{X(-MAG_PKT_D/2):.1f}" y="{Z(MAG_Z1):.1f}" width="{MAG_PKT_D*s:.1f}" '
             f'height="{(MAG_Z1 - MAG_Z0)*s:.1f}" fill="#0a0a0c" stroke="#4ac6b7" stroke-width="1"/>')
    p.append(f'<rect x="{X(-MAG_D/2):.1f}" y="{Z(MAG_Z0 + MAG_H):.1f}" width="{MAG_D*s:.1f}" '
             f'height="{MAG_H*s:.1f}" fill="#b8c0cc" stroke="#e2e8f0" stroke-width="0.9"/>')
    p.append(f'<line x1="{X(-BOSS_R - 3.0):.1f}" y1="{Z(MAG_Z1):.1f}" '
             f'x2="{X(BOSS_R + 3.0):.1f}" y2="{Z(MAG_Z1):.1f}" stroke="#e0861c" stroke-width="1.3" stroke-dasharray="4 2"/>')
    p.append(f'<text x="{X(BOSS_R + 4.0):.1f}" y="{Z(HALF_H) - 4:.1f}" font-family="monospace" font-size="8.6" fill="#4ac6b7">'
             f'0.40mm SKIN (2 LAYERS @ 0.20)</text>')
    p.append(f'<text x="{X(BOSS_R + 4.0):.1f}" y="{Z(MAG_Z1) + 10:.1f}" font-family="monospace" font-size="9" fill="#e0861c">'
             f'PAUSE @ LAYER 52 (Z = 10.20mm)</text>')
    p.append(f'<text x="{X(BOSS_R + 4.0):.1f}" y="{Z(MAG_Z0) + 10:.1f}" font-family="monospace" font-size="8.6" fill="#cbd5e1">'
             f'10.0 x 0.95mm MAGNET (+0.25mm HEADROOM)</text>')
    p.append(f'<text x="{ox:.1f}" y="{Z(7.2) + 16:.1f}" font-family="monospace" font-size="9.2" fill="#ddd" text-anchor="middle">'
             f'DETAIL B: EMBEDDED MAGNET CAVITY (10.45 x 1.20mm)</text>')
    return "\n  ".join(p)


def write_svg(path):
    w, h = 640, 740
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <rect width="{w}" height="{h}" fill="#0a0a0c"/>
  <text x="20" y="28" font-family="monospace" font-size="12" fill="#fff">PARAMETRIC MAGNETIC POCKET CASE (6x 5/8" x 4" | EMBEDDED MAGNETS)</text>
  {plan_view(w / 2.0, 212, 2.30)}
  <text x="20" y="420" font-family="monospace" font-size="12" fill="#fff">CLOSED CROSS-SECTION A-A (INTERLOCKING STEPPED RIM)</text>
  {section_aa(w / 2.0, 515, 3.60)}
  <text x="20" y="575" font-family="monospace" font-size="12" fill="#fff">DETAIL B: PAUSE-AT-LAYER MAGNET INSERTION CUTAWAY</text>
  {detail_magnet(155, 682, 16.0)}
</svg>
'''
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"[preview] wrote {path}")


if __name__ == "__main__":
    write_svg(os.path.join(HERE, "preview.svg"))
