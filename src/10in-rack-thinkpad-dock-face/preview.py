#!/usr/bin/env python3
"""
ThinkPad dock faceplate preview: front elevation + mounting section.

Pure standard library (no FreeCAD), so it runs anywhere. Layout
constants mirror dock_face_freecad.py and must be kept in sync.

Usage:
    python preview.py            # writes preview.svg next to this file
"""

import os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- Layout mirror of dock_face_freecad.py (keep in sync) ----
PANEL_W, PANEL_H, FACE_T = 253.0, 43.65, 4.0
HOLE_DX, HOLE_ROW_DY, HOLE_D = 236.5, 31.75, 8.0
SLOT_EXTRA, CORNER_R = 4.0, 3.0
DOCK_W, DOCK_H, DOCK_D = 171.0, 30.8, 80.0
DOCK_CX = 0.0
DOCK_BASE_Y = -17.825
LIP = 3.0

WIN_W, WIN_H = DOCK_W - 2 * LIP, DOCK_H - 2 * LIP
WIN_CY = DOCK_BASE_Y + DOCK_H / 2.0
Y_BOT = -PANEL_H / 2.0


def front(ox, oy, s):
    """Front elevation: panel, slots, window, dock ghost."""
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
    x, y = X(DOCK_CX), Y(WIN_CY)
    p.append(f'<rect x="{x - DOCK_W * s / 2:.1f}" y="{y - DOCK_H * s / 2:.1f}" '
             f'width="{DOCK_W * s:.1f}" height="{DOCK_H * s:.1f}" fill="none" '
             f'stroke="#4a6fa5" stroke-width="1" stroke-dasharray="5 4"/>')
    p.append(f'<rect x="{x - WIN_W * s / 2:.1f}" y="{y - WIN_H * s / 2:.1f}" '
             f'width="{WIN_W * s:.1f}" height="{WIN_H * s:.1f}" '
             f'fill="#05070c" stroke="#ff2fb3" stroke-width="1.5"/>')
    p.append(f'<text x="{ox - PANEL_W * s / 2:.1f}" y="{oy + PANEL_H * s / 2 + 18:.1f}" '
             f'font-family="monospace" font-size="12" fill="#ddd">'
             f'{PANEL_W:.0f} x {PANEL_H:.2f}  face {DOCK_W:.0f}x{DOCK_H:.1f}  '
             f'win {WIN_W:.0f}x{WIN_H:.1f} base y={DOCK_BASE_Y:.2f}</text>')
    return "\n    ".join(p)


def mounting(ox, oy, s):
    """Side mounting view: plate, your shelf, dock ghost on the shelf."""
    SHELF_T, SHELF_D = 4.0, 100.0

    def X(z):
        return ox + z * s

    def Y(y):
        return oy - y * s

    p = []
    # plate with window gap
    for wy0, wy1 in ((WIN_CY + WIN_H / 2, PANEL_H / 2), (Y_BOT, WIN_CY - WIN_H / 2)):
        p.append(f'<rect x="{X(0):.1f}" y="{Y(wy1):.1f}" '
                 f'width="{FACE_T * s:.1f}" height="{(wy1 - wy0) * s:.1f}" fill="#17171b" '
                 f'stroke="#555" stroke-width="0.5"/>')
    # your shelf (ghosted: not part of this print)
    p.append(f'<rect x="{X(FACE_T):.1f}" y="{Y(DOCK_BASE_Y):.1f}" '
             f'width="{SHELF_D * s:.1f}" height="{SHELF_T * s:.1f}" fill="none" '
             f'stroke="#7a7a80" stroke-width="1" stroke-dasharray="6 4"/>')
    # dock ghost resting on the shelf
    p.append(f'<rect x="{X(FACE_T):.1f}" y="{Y(DOCK_BASE_Y + DOCK_H):.1f}" '
             f'width="{DOCK_D * s:.1f}" height="{DOCK_H * s:.1f}" '
             f'fill="#12325a" stroke="#4a6fa5" stroke-width="1" stroke-dasharray="5 4"/>')
    p.append(f'<text x="{X(FACE_T + DOCK_D / 2):.1f}" y="{Y(DOCK_BASE_Y + DOCK_H / 2) + 4:.1f}" '
             f'font-family="monospace" font-size="10" fill="#cfe3ff" text-anchor="middle">40AS</text>')
    p.append(f'<text x="{X(FACE_T + SHELF_D):.1f}" y="{Y(DOCK_BASE_Y - 3):.1f}" '
             f'font-family="monospace" font-size="10" fill="#7a7a80" text-anchor="end">YOUR SHELF (measure!)</text>')
    p.append(f'<text x="{X(0):.1f}" y="{Y(PANEL_H / 2 + 6):.1f}" '
             f'font-family="monospace" font-size="10" fill="#ddd">FRONT</text>')
    return "\n    ".join(p)


def notes(oy):
    lines = [
        "DOCK_BASE_Y assumes a 4mm shelf floor at the bottom of the U",
        "(dock base y=-17.82). Measure your shelf top and adjust",
        "DOCK_BASE_Y_MM in dock_face_freecad.py before printing.",
        "",
        "Window lip (3mm) stops the dock sliding forward; gravity",
        "and your shelf hold the rest. Flat print, zero supports.",
    ]
    p = []
    for i, ln in enumerate(lines):
        p.append(f'<text x="20" y="{oy + i * 20:.1f}" '
                 f'font-family="monospace" font-size="12" fill="#bbb">{ln}</text>')
    return "\n    ".join(p)


def write_svg(path):
    s_front, s_sec = 2.4, 4.5
    fx, fy = 30 + PANEL_W * s_front / 2, 50 + PANEL_H * s_front / 2
    front_bottom = 50 + PANEL_H * s_front + 40
    sx = 60
    sy = front_bottom + 120 + PANEL_H * s_sec / 2
    sec_bottom = sy + PANEL_H * s_sec / 2 + 60
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="700" height="810" viewBox="0 0 700 810">
  <rect width="700" height="810" fill="#0a0a0c"/>
  <text x="20" y="30" font-family="monospace" font-size="15" fill="#fff">FRONT (rack face, window + dock ghost)</text>
    {front(fx, fy, s_front)}
  <text x="20" y="{front_bottom + 30:.1f}" font-family="monospace" font-size="15" fill="#fff">MOUNTING 4.5:1 (plate + your shelf + dock ghost)</text>
    {mounting(sx, sy, s_sec)}
  <text x="20" y="{sec_bottom + 10:.1f}" font-family="monospace" font-size="15" fill="#fff">SHELF NOTE</text>
    {notes(sec_bottom + 36)}
</svg>
'''
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"[preview] wrote {path}")


if __name__ == "__main__":
    write_svg(os.path.join(HERE, "preview.svg"))
