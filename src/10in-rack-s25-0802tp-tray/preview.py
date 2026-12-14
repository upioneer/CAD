#!/usr/bin/env python3
"""
S25-0802TP tray preview: front elevation + side section as SVG.

Pure standard library (no FreeCAD), so it runs anywhere. Layout
constants mirror switch_tray_freecad.py and must be kept in sync.

Usage:
    python preview.py            # writes preview.svg next to this file
"""

import os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- Layout mirror of switch_tray_freecad.py (keep in sync) ----
PANEL_W, PANEL_H, FACE_T = 253.0, 41.65, 4.0
HOLE_DX, HOLE_ROW_DY, HOLE_D = 236.5, 31.75, 8.0
SLOT_EXTRA, CORNER_R = 4.0, 3.0
SW_W, SW_H, SW_D = 217.5, 44.45, 174.6
SW_CX = 0.0
FLOOR_T, FLOOR_W, FLOOR_D = 5.0, 220.0, 190.0
LIP_SIDE, LIP_BOT = 3.0, 3.0
REAR_LIP_H, REAR_LIP_W, REAR_PLAY = 4.0, 6.0, 2.5
REAR_LIP_X = 108.0

SW_Y0 = -PANEL_H / 2.0 + FLOOR_T
SW_CY = SW_Y0 + SW_H / 2.0
WIN_W = SW_W - 2 * LIP_SIDE
WIN_Y0 = SW_Y0 + LIP_BOT
WIN_Y1 = PANEL_H / 2.0 - 2.0
SW_Z0, SW_Z1 = FACE_T, FACE_T + SW_D
REAR_LIP_Z0 = SW_Z1 + REAR_PLAY
Y_BOT = -PANEL_H / 2.0
Y_FLR = Y_BOT + FLOOR_T
PROTRUDE = SW_Y0 + SW_H - 44.45 / 2.0


def front(ox, oy, s):
    """Front elevation: panel, slots, window, switch ghost (protruding)."""
    def X(x):
        return ox - x * s  # CAD +X appears viewer-LEFT

    def Y(y):
        return oy - y * s

    p = [f'<rect x="{X(PANEL_W / 2):.1f}" y="{Y(PANEL_H / 2):.1f}" '
         f'width="{PANEL_W * s:.1f}" height="{PANEL_H * s:.1f}" rx="{CORNER_R * s:.1f}" '
         f'fill="#17171b" stroke="#555" stroke-width="1"/>']
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = X(sx * HOLE_DX / 2), Y(sy * HOLE_ROW_DY / 2)
            a, r = SLOT_EXTRA / 2 * s, HOLE_D * s / 2
            p.append(f'<rect x="{cx - a:.1f}" y="{cy - r:.1f}" '
                     f'width="{2 * a:.1f}" height="{2 * r:.1f}" fill="#000"/>')
            p.append(f'<circle cx="{cx - a:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#000"/>')
            p.append(f'<circle cx="{cx + a:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#000"/>')
    x, y = X(SW_CX), Y(SW_CY)
    p.append(f'<rect x="{x - SW_W * s / 2:.1f}" y="{y - SW_H * s / 2:.1f}" '
             f'width="{SW_W * s:.1f}" height="{SW_H * s:.1f}" fill="none" '
             f'stroke="#4a6fa5" stroke-width="1" stroke-dasharray="5 4"/>')
    p.append(f'<rect x="{X(SW_CX + WIN_W / 2):.1f}" y="{Y(WIN_Y1):.1f}" '
             f'width="{WIN_W * s:.1f}" height="{(WIN_Y1 - WIN_Y0) * s:.1f}" '
             f'fill="#05070c" stroke="#ff2fb3" stroke-width="1.5"/>')
    p.append(f'<text x="{ox - PANEL_W * s / 2:.1f}" y="{oy + PANEL_H * s / 2 + 18:.1f}" '
             f'font-family="monospace" font-size="12" fill="#ddd">'
             f'{PANEL_W:.0f} x {PANEL_H:.2f}  sw {SW_W:.1f}x{SW_H:.2f}x{SW_D:.1f}  '
             f'win {WIN_W:.1f}x{WIN_Y1 - WIN_Y0:.1f}  PROTRUDES {PROTRUDE:.1f} ABOVE 1U</text>')
    p.append(f'<text x="{ox + PANEL_W * s / 2:.1f}" y="{Y(PANEL_H / 2) - 8:.1f}" '
             f'font-family="monospace" font-size="11" fill="#ff5555" text-anchor="end">'
             f'KEEP U ABOVE EMPTY</text>')
    return "\n    ".join(p)


def section(ox, oy, s):
    """Side section (Y vertical, Z depth right): tall device on floor."""
    def X(z):
        return ox + z * s

    def Y(y):
        return oy - y * s

    y_top = SW_Y0 + SW_H
    p = []
    p.append(f'<rect x="{X(0):.1f}" y="{Y(Y_FLR):.1f}" '
             f'width="{FLOOR_D * s:.1f}" height="{FLOOR_T * s:.1f}" fill="#2a2a30"/>')
    p.append(f'<rect x="{X(0):.1f}" y="{Y(WIN_Y1):.1f}" '
             f'width="{FACE_T * s:.1f}" height="{(PANEL_H / 2 - WIN_Y1) * s:.1f}" '
             f'fill="#17171b" stroke="#555" stroke-width="0.5"/>')
    p.append(f'<rect x="{X(0):.1f}" y="{Y(WIN_Y0):.1f}" '
             f'width="{FACE_T * s:.1f}" height="{(WIN_Y0 - Y_BOT) * s:.1f}" '
             f'fill="#17171b" stroke="#555" stroke-width="0.5"/>')
    p.append(f'<rect x="{X(SW_Z0):.1f}" y="{Y(y_top):.1f}" '
             f'width="{SW_D * s:.1f}" height="{SW_H * s:.1f}" '
             f'fill="#12325a" stroke="#4a6fa5" stroke-width="1"/>')
    p.append(f'<rect x="{X(REAR_LIP_Z0):.1f}" y="{Y(Y_FLR + REAR_LIP_H):.1f}" '
             f'width="{REAR_LIP_W * s:.1f}" height="{REAR_LIP_H * s:.1f}" fill="#c7a15c"/>')
    p.append(f'<line x1="{X(0):.1f}" y1="{Y(PANEL_H / 2):.1f}" '
             f'x2="{X(FLOOR_D):.1f}" y2="{Y(PANEL_H / 2):.1f}" '
             f'stroke="#ff5555" stroke-width="1" stroke-dasharray="6 4"/>')
    p.append(f'<text x="{X(SW_Z0 + SW_D / 2):.1f}" y="{Y(SW_Y0 + SW_H / 2) + 4:.1f}" '
             f'font-family="monospace" font-size="10" fill="#cfe3ff" text-anchor="middle">S25-0802TP</text>')
    p.append(f'<text x="{X(FLOOR_D):.1f}" y="{Y(PANEL_H / 2) - 6:.1f}" '
             f'font-family="monospace" font-size="10" fill="#ff5555" text-anchor="end">'
             f'1U TOP: DEVICE +{PROTRUDE:.1f} ABOVE</text>')
    p.append(f'<text x="{X(0):.1f}" y="{Y(y_top + 6):.1f}" '
             f'font-family="monospace" font-size="10" fill="#ddd">FRONT</text>')
    p.append(f'<text x="{X(FLOOR_D):.1f}" y="{Y(y_top + 6):.1f}" '
             f'font-family="monospace" font-size="10" fill="#ddd" text-anchor="end">REAR (open)</text>')
    return "\n    ".join(p)


def plan(ox, oy, s):
    """Top-down plan (X horizontal, Z grows downward): rails, floor, device."""
    def X(x):
        return ox - x * s  # same handedness as the front view

    def Z(z):
        return oy + z * s

    p = []
    for rx in (-111.0, 111.0):
        p.append(f'<line x1="{X(rx):.1f}" y1="{Z(-8):.1f}" x2="{X(rx):.1f}" y2="{Z(FLOOR_D + 8):.1f}" '
                 f'stroke="#666" stroke-width="1" stroke-dasharray="6 4"/>')
    p.append(f'<rect x="{X(FLOOR_W / 2):.1f}" y="{Z(0):.1f}" '
             f'width="{FLOOR_W * s:.1f}" height="{FLOOR_D * s:.1f}" fill="none" '
             f'stroke="#555" stroke-width="1"/>')
    p.append(f'<rect x="{X(SW_CX + SW_W / 2):.1f}" y="{Z(SW_Z0):.1f}" '
             f'width="{SW_W * s:.1f}" height="{SW_D * s:.1f}" fill="#12325a" '
             f'stroke="#4a6fa5" stroke-width="1" stroke-dasharray="5 4"/>')
    p.append(f'<rect x="{X(REAR_LIP_X):.1f}" y="{Z(REAR_LIP_Z0):.1f}" '
             f'width="{2 * REAR_LIP_X * s:.1f}" height="{REAR_LIP_W * s:.1f}" fill="#c7a15c"/>')
    for sx in (-1, 1):
        cx = X(sx * HOLE_DX / 2)
        a, r = SLOT_EXTRA / 2 * s, HOLE_D * s / 2
        p.append(f'<rect x="{cx - a:.1f}" y="{Z(-1):.1f}" '
                 f'width="{2 * a:.1f}" height="{(FACE_T + 2) * s:.1f}" fill="#000"/>')
    p.append(f'<text x="{X(0):.1f}" y="{Z(FLOOR_D) + 16:.1f}" '
             f'font-family="monospace" font-size="10" fill="#ddd" text-anchor="middle">'
             f'floor {FLOOR_W:.0f} in rails 222 (1.0/side!)  sw {SW_W:.1f} (1.25/side, no walls fit)</text>')
    p.append(f'<text x="{X(-FLOOR_W / 2):.1f}" y="{Z(0) - 6:.1f}" '
             f'font-family="monospace" font-size="10" fill="#ddd">FRONT</text>')
    return "\n    ".join(p)


def write_svg(path):
    s_front, s_sec, s_plan = 2.4, 3.0, 1.2
    fx, fy = 30 + PANEL_W * s_front / 2, 70 + PANEL_H * s_front / 2
    front_bottom = 70 + PANEL_H * s_front + 40
    sec_h = (SW_Y0 + SW_H + 8 - (Y_BOT - 8)) * s_sec
    sx = 60
    sy = front_bottom + 60 + sec_h / 2
    sec_bottom = sy + sec_h / 2 + 20
    px, py = 200, sec_bottom + 60
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="700" height="810" viewBox="0 0 700 810">
  <rect width="700" height="810" fill="#0a0a0c"/>
  <text x="20" y="30" font-family="monospace" font-size="15" fill="#fff">FRONT (1U flange, window + switch ghost above)</text>
    {front(fx, fy, s_front)}
  <text x="20" y="{front_bottom + 30:.1f}" font-family="monospace" font-size="15" fill="#fff">SIDE SECTION (tall switch on floor, open top + rear)</text>
    {section(sx, sy, s_sec)}
  <text x="20" y="{sec_bottom + 30:.1f}" font-family="monospace" font-size="15" fill="#fff">PLAN (floor in rails, switch footprint, rear lip)</text>
    {plan(px, py, s_plan)}
</svg>
'''
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"[preview] wrote {path}")


if __name__ == "__main__":
    write_svg(os.path.join(HERE, "preview.svg"))
