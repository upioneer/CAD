#!/usr/bin/env python3
"""
ThinkPad dock tray preview: front elevation + side section as SVG.

Pure standard library (no FreeCAD), so it runs anywhere. Layout
constants mirror dock_tray_freecad.py and must be kept in sync.

Usage:
    python preview.py            # writes preview.svg next to this file
"""

import os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- Layout mirror of dock_tray_freecad.py (keep in sync) ----
PANEL_W, PANEL_H, FACE_T = 253.0, 43.65, 4.0
HOLE_DX, HOLE_ROW_DY, HOLE_D = 236.5, 31.75, 8.0
SLOT_EXTRA, CORNER_R = 4.0, 3.0
DOCK_W, DOCK_H, DOCK_D = 171.0, 30.8, 80.0
DOCK_CX = 0.0
POCKET_CLR, WALL_T, FLOOR_T = 0.5, 2.5, 3.0
FLOOR_W, FLOOR_D = 220.0, 95.0
LIP = 3.0
SIDE_WALL_H, REAR_LIP_H, REAR_LIP_W = 20.0, 4.0, 6.0
REAR_LIP_Z0, WALL_Z1 = 86.5, 94.0
VENT_W, VENT_Z0, VENT_Z1 = 6.0, 12.0, 72.0
NOTCH_D = (59.0, 83.0)  # DP1, HDMI: measured depths, facing the dock rear
NOTCH_W = 20.0
NOTCH_MERGE = 8.0

DOCK_Y0 = -PANEL_H / 2.0 + FLOOR_T
DOCK_CY = DOCK_Y0 + DOCK_H / 2.0
POCK_HALF = DOCK_W / 2.0 + POCKET_CLR
WIN_W, WIN_H = DOCK_W - 2 * LIP, DOCK_H - 2 * LIP
DOCK_Z0, DOCK_Z1 = FACE_T, FACE_T + DOCK_D
Y_BOT = -PANEL_H / 2.0
Y_FLR = Y_BOT + FLOOR_T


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
    x, y = X(DOCK_CX), Y(DOCK_CY)
    p.append(f'<rect x="{x - DOCK_W * s / 2:.1f}" y="{y - DOCK_H * s / 2:.1f}" '
             f'width="{DOCK_W * s:.1f}" height="{DOCK_H * s:.1f}" fill="none" '
             f'stroke="#4a6fa5" stroke-width="1" stroke-dasharray="5 4"/>')
    p.append(f'<rect x="{x - WIN_W * s / 2:.1f}" y="{y - WIN_H * s / 2:.1f}" '
             f'width="{WIN_W * s:.1f}" height="{WIN_H * s:.1f}" '
             f'fill="#05070c" stroke="#ff2fb3" stroke-width="1.5"/>')
    p.append(f'<text x="{ox - PANEL_W * s / 2:.1f}" y="{oy + PANEL_H * s / 2 + 18:.1f}" '
             f'font-family="monospace" font-size="12" fill="#ddd">'
             f'{PANEL_W:.0f} x {PANEL_H:.2f}  dock {DOCK_W:.0f}x{DOCK_H:.1f}x{DOCK_D:.0f}  '
             f'win {WIN_W:.0f}x{WIN_H:.1f} lip {LIP:.0f}</text>')
    return "\n    ".join(p)


def section(ox, oy, s):
    """Side section through the pocket (Y vertical, Z depth to the right)."""
    def X(z):
        return ox + z * s

    def Y(y):
        return oy - y * s

    p = []
    p.append(f'<rect x="{X(0):.1f}" y="{Y(Y_FLR):.1f}" '
             f'width="{FLOOR_D * s:.1f}" height="{FLOOR_T * s:.1f}" fill="#2a2a30"/>')
    for wy0, wy1 in ((DOCK_CY + WIN_H / 2, PANEL_H / 2), (Y_BOT, DOCK_CY - WIN_H / 2)):
        p.append(f'<rect x="{X(0):.1f}" y="{Y(wy1):.1f}" '
                 f'width="{FACE_T * s:.1f}" height="{(wy1 - wy0) * s:.1f}" fill="#17171b" '
                 f'stroke="#555" stroke-width="0.5"/>')
    p.append(f'<rect x="{X(DOCK_Z0):.1f}" y="{Y(DOCK_Y0 + DOCK_H):.1f}" '
             f'width="{DOCK_D * s:.1f}" height="{DOCK_H * s:.1f}" '
             f'fill="#12325a" stroke="#4a6fa5" stroke-width="1"/>')
    p.append(f'<rect x="{X(REAR_LIP_Z0):.1f}" y="{Y(Y_FLR + REAR_LIP_H):.1f}" '
             f'width="{REAR_LIP_W * s:.1f}" height="{REAR_LIP_H * s:.1f}" fill="#c7a15c"/>')
    p.append(f'<rect x="{X(FACE_T):.1f}" y="{Y(Y_FLR + SIDE_WALL_H):.1f}" '
             f'width="{(WALL_Z1 - FACE_T) * s:.1f}" height="{SIDE_WALL_H * s:.1f}" fill="none" '
             f'stroke="#4a6fa5" stroke-width="1" stroke-dasharray="5 4"/>')
    p.append(f'<text x="{X(DOCK_Z0 + DOCK_D / 2):.1f}" y="{Y(DOCK_Y0 + DOCK_H / 2) + 4:.1f}" '
             f'font-family="monospace" font-size="10" fill="#cfe3ff" text-anchor="middle">40AS</text>')
    p.append(f'<text x="{X(REAR_LIP_Z0 + REAR_LIP_W + 4):.1f}" y="{Y(Y_FLR + REAR_LIP_H / 2) + 3:.1f}" '
             f'font-family="monospace" font-size="10" fill="#c7a15c">lip</text>')
    p.append(f'<text x="{X(0):.1f}" y="{Y(PANEL_H / 2 + 6):.1f}" '
             f'font-family="monospace" font-size="10" fill="#ddd">FRONT</text>')
    p.append(f'<text x="{X(FLOOR_D):.1f}" y="{Y(PANEL_H / 2 + 6):.1f}" '
             f'font-family="monospace" font-size="10" fill="#ddd" text-anchor="end">REAR (cables over lip)</text>')
    p.append(f'<text x="{X(FLOOR_D / 2):.1f}" y="{Y(Y_BOT - 8):.1f}" '
             f'font-family="monospace" font-size="10" fill="#ddd" text-anchor="middle">'
             f'floor vents 3x{VENT_W:.0f} (z {VENT_Z0:.0f}..{VENT_Z1:.0f})</text>')
    return "\n    ".join(p)


def plan(ox, oy, s):
    """Top-down plan (X horizontal, Z grows downward): floor, dock, lip."""
    def X(x):
        return ox - x * s  # same handedness as the front view

    def Z(z):
        return oy + z * s

    p = [f'<rect x="{X(FLOOR_W / 2):.1f}" y="{Z(0):.1f}" '
         f'width="{FLOOR_W * s:.1f}" height="{FLOOR_D * s:.1f}" fill="none" '
         f'stroke="#555" stroke-width="1"/>']
    p.append(f'<rect x="{X(DOCK_CX + DOCK_W / 2):.1f}" y="{Z(DOCK_Z0):.1f}" '
             f'width="{DOCK_W * s:.1f}" height="{DOCK_D * s:.1f}" fill="#12325a" '
             f'stroke="#4a6fa5" stroke-width="1" stroke-dasharray="5 4"/>')
    lx0 = DOCK_CX - (DOCK_W / 2.0 + POCKET_CLR + WALL_T)
    lx1 = DOCK_CX + (DOCK_W / 2.0 + POCKET_CLR + WALL_T)
    if any(v is None for v in NOTCH_D):
        p.append(f'<rect x="{X(lx1):.1f}" y="{Z(REAR_LIP_Z0):.1f}" '
                 f'width="{(lx1 - lx0) * s:.1f}" height="{REAR_LIP_W * s:.1f}" '
                 f'fill="#c7a15c" opacity="0.35"/>')
        p.append(f'<text x="{ox:.1f}" y="{Z(REAR_LIP_Z0 + REAR_LIP_W / 2) + 4:.1f}" '
                 f'font-family="monospace" font-size="11" fill="#ff5555" text-anchor="middle">'
                 f'MEASURE PORTS (NOTCH_D_MM)</text>')
    else:
        raw = sorted((DOCK_CX - DOCK_W / 2.0 + d - NOTCH_W / 2.0,
                        DOCK_CX - DOCK_W / 2.0 + d + NOTCH_W / 2.0) for d in NOTCH_D)
        cuts = []
        for lo, hi in raw:
            if cuts and lo - cuts[-1][1] < NOTCH_MERGE:
                cuts[-1][1] = max(cuts[-1][1], hi)
            else:
                cuts.append([lo, hi])
        segs, cursor = [], lx0
        for lo, hi in cuts:
            if lo - cursor >= 0.5:
                segs.append((cursor, lo))
            cursor = max(cursor, hi)
        if lx1 - cursor >= 0.5:
            segs.append((cursor, lx1))
        for a, b in segs:
            p.append(f'<rect x="{X(b):.1f}" y="{Z(REAR_LIP_Z0):.1f}" '
                     f'width="{(b - a) * s:.1f}" height="{REAR_LIP_W * s:.1f}" fill="#c7a15c"/>')
        p.append(f'<text x="{ox:.1f}" y="{Z(FLOOR_D) + 16:.1f}" '
                 f'font-family="monospace" font-size="10" fill="#ddd" text-anchor="middle">'
                 f'notches d={NOTCH_D} w={NOTCH_W:.0f}</text>')
    p.append(f'<text x="{X(FLOOR_W / 2 + 8):.1f}" y="{Z(0) + 4:.1f}" '
             f'font-family="monospace" font-size="10" fill="#ddd">FRONT</text>')
    return "\n    ".join(p)


def write_svg(path):
    s_front, s_sec, s_plan = 2.4, 4.5, 1.2
    fx, fy = 30 + PANEL_W * s_front / 2, 50 + PANEL_H * s_front / 2
    front_bottom = 50 + PANEL_H * s_front + 40
    sx = 60
    sy = front_bottom + 120 + PANEL_H * s_sec / 2
    sec_bottom = sy + PANEL_H * s_sec / 2 + 60
    px, py = 200, sec_bottom + 70
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="700" height="810" viewBox="0 0 700 810">
  <rect width="700" height="810" fill="#0a0a0c"/>
  <text x="20" y="30" font-family="monospace" font-size="15" fill="#fff">FRONT (rack face, window + dock ghost)</text>
    {front(fx, fy, s_front)}
  <text x="20" y="{front_bottom + 30:.1f}" font-family="monospace" font-size="15" fill="#fff">SIDE SECTION 4.5:1 (seated dock, rear lip, cables over)</text>
    {section(sx, sy, s_sec)}
  <text x="20" y="{sec_bottom + 30:.1f}" font-family="monospace" font-size="15" fill="#fff">PLAN 1.2:1 (floor, dock, notched rear lip)</text>
    {plan(px, py, s_plan)}
</svg>
'''
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"[preview] wrote {path}")


if __name__ == "__main__":
    write_svg(os.path.join(HERE, "preview.svg"))
