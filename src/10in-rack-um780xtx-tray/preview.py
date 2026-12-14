#!/usr/bin/env python3
"""
UM780XTX tray preview: front elevation + side section as SVG.

Pure standard library (no FreeCAD), so it runs anywhere. Layout
constants mirror um780xtx_tray_freecad.py and must be kept in sync.

Usage:
    python preview.py            # writes preview.svg next to this file
"""

import os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- Layout mirror of um780xtx_tray_freecad.py (keep in sync) ----
PANEL_W, PANEL_H, FACE_T = 253.0, 88.1, 4.0
HOLE_DX, HOLE_DY, HOLE_D = 236.5, 44.45, 8.0
SLOT_EXTRA, CORNER_R = 4.0, 3.0
PC_W, PC_H, PC_D = 130.0, 61.0, 127.0
PC_CX = 0.0
POCKET_CLR, WALL_T, FLOOR_T = 0.5, 2.5, 4.0
FLOOR_W, FLOOR_D = 220.0, 150.0
LIP = 3.0
SIDE_WALL_H, STOP_H, STOP_W = 25.0, 6.0, 5.0
WALL_Z1 = 140.0
STOP_END_W = 8.0
WALL_VENT_N, WALL_VENT_W, WALL_VENT_H = 7, 7.0, 15.0
WALL_VENT_Y_OFF, WALL_VENT_Z0, WALL_VENT_Z1 = 5.0, 20.0, 112.0
KEY_WIN_W, KEY_WIN_H, KEY_WIN_OFF = 14.7, 16.3, 1.6
KEY_MOD_W, KEY_MOD_H, KEY_MOD_D = 14.5, 16.0, 32.5
KEY_PITCH, KEY_FRM_Z1 = 18.3, 12.0
KEY_SIDE_X0 = 68.0
KEY_FACE_D, KEY_CAV_Z1 = 1.5, 9.4
KEY_CAV_Y0, KEY_CAV_Y1 = -11.75, 11.75
KEY_BACK_Y0, KEY_BACK_Y1 = -9.75, 9.75
KEY_FUNNEL = ((1.5, -6.55, 9.75),
              (2.4, -7.51, 9.75),
              (4.4, -9.63, 11.75),
              (6.4, -11.75, 11.75),
              (9.4, -11.75, 11.75))
KEY_CX = []
for _sx in (-1.0, 1.0):
    _lo = -KEY_SIDE_X0 - 2 * WALL_T - 2 * KEY_WIN_W - 3.6 if _sx < 0 \
        else KEY_SIDE_X0
    _cA = _lo + WALL_T + KEY_WIN_W / 2.0
    KEY_CX += [_cA, _cA + KEY_PITCH]
VENT_N, VENT_W, VENT_Z0, VENT_Z1 = 4, 8.0, 14.0, 122.0

PC_Y0 = -PANEL_H / 2.0 + FLOOR_T
PC_CY = PC_Y0 + PC_H / 2.0
POCK_HALF = PC_W / 2.0 + POCKET_CLR
WIN_W, WIN_H = PC_W - 2 * LIP, PC_H - 2 * LIP
PC_Z0, PC_Z1 = FACE_T, FACE_T + PC_D
STOP_Z0 = PC_Z1 + 1.0
Y_BOT = -PANEL_H / 2.0
Y_FLR = Y_BOT + FLOOR_T


def front(ox, oy, s):
    """Front elevation: panel, slots, window, PC ghost."""
    def X(x):
        return ox - x * s  # CAD +X appears viewer-LEFT

    def Y(y):
        return oy - y * s

    p = [f'<rect x="{X(PANEL_W / 2):.1f}" y="{Y(PANEL_H / 2):.1f}" '
         f'width="{PANEL_W * s:.1f}" height="{PANEL_H * s:.1f}" rx="{CORNER_R * s:.1f}" '
         f'fill="#17171b" stroke="#555" stroke-width="1"/>']
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = X(sx * HOLE_DX / 2), Y(sy * HOLE_DY / 2)
            a, r = SLOT_EXTRA / 2 * s, HOLE_D * s / 2
            p.append(f'<rect x="{cx - a:.1f}" y="{cy - r:.1f}" '
                     f'width="{2 * a:.1f}" height="{2 * r:.1f}" fill="#000"/>')
            p.append(f'<circle cx="{cx - a:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#000"/>')
            p.append(f'<circle cx="{cx + a:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#000"/>')
    # PC ghost behind the bezel (dashed) + window cut (dark opening)
    x, y = X(PC_CX), Y(PC_CY)
    p.append(f'<rect x="{x - PC_W * s / 2:.1f}" y="{y - PC_H * s / 2:.1f}" '
             f'width="{PC_W * s:.1f}" height="{PC_H * s:.1f}" fill="none" '
             f'stroke="#4a6fa5" stroke-width="1" stroke-dasharray="5 4"/>')
    p.append(f'<rect x="{x - WIN_W * s / 2:.1f}" y="{y - WIN_H * s / 2:.1f}" '
             f'width="{WIN_W * s:.1f}" height="{WIN_H * s:.1f}" '
             f'fill="#05070c" stroke="#ff2fb3" stroke-width="1.5"/>')
    for kcx in KEY_CX:
        kx, ky = X(kcx), Y(PC_CY + KEY_WIN_OFF)
        p.append(f'<rect x="{kx - KEY_MOD_W * s / 2:.1f}" y="{ky - KEY_MOD_H * s / 2:.1f}" '
                 f'width="{KEY_MOD_W * s:.1f}" height="{KEY_MOD_H * s:.1f}" fill="none" '
                 f'stroke="#4a6fa5" stroke-width="1" stroke-dasharray="4 3"/>')
        p.append(f'<rect x="{kx - KEY_WIN_W * s / 2:.1f}" y="{ky - KEY_WIN_H * s / 2:.1f}" '
                 f'width="{KEY_WIN_W * s:.1f}" height="{KEY_WIN_H * s:.1f}" '
                 f'fill="#05070c" stroke="#ff2fb3" stroke-width="1.2"/>')
    p.append(f'<text x="{ox - PANEL_W * s / 2:.1f}" y="{oy + PANEL_H * s / 2 + 18:.1f}" '
             f'font-family="monospace" font-size="12" fill="#ddd">'
             f'{PANEL_W:.0f} x {PANEL_H:.1f}  PC {PC_W:.0f}x{PC_H:.0f}x{PC_D:.0f}  '
             f'win {WIN_W:.0f}x{WIN_H:.0f} lip {LIP:.0f}  keys 4x{KEY_WIN_W:.1f}x{KEY_WIN_H:.1f}</text>')
    return "\n    ".join(p)


def section(ox, oy, s):
    """Side section through the pocket (Y vertical, Z depth to the right)."""
    def X(z):
        return ox + z * s

    def Y(y):
        return oy - y * s

    p = []
    # floor (z 0..150)
    p.append(f'<rect x="{X(0):.1f}" y="{Y(Y_FLR):.1f}" '
             f'width="{FLOOR_D * s:.1f}" height="{FLOOR_T * s:.1f}" fill="#2a2a30"/>')
    # bezel with window gap (face at left)
    for wy0, wy1 in ((PC_CY + WIN_H / 2, PANEL_H / 2), (Y_BOT, PC_CY - WIN_H / 2)):
        p.append(f'<rect x="{X(0):.1f}" y="{Y(wy1):.1f}" '
                 f'width="{FACE_T * s:.1f}" height="{(wy1 - wy0) * s:.1f}" fill="#17171b" '
                 f'stroke="#555" stroke-width="0.5"/>')
    # PC block seated against bezel
    p.append(f'<rect x="{X(PC_Z0):.1f}" y="{Y(PC_Y0 + PC_H):.1f}" '
             f'width="{PC_D * s:.1f}" height="{PC_H * s:.1f}" '
             f'fill="#12325a" stroke="#4a6fa5" stroke-width="1"/>')
    # end stops behind PC (dashed: off the center plane, middle open)
    p.append(f'<rect x="{X(STOP_Z0):.1f}" y="{Y(Y_FLR + STOP_H):.1f}" '
             f'width="{STOP_W * s:.1f}" height="{STOP_H * s:.1f}" fill="none" '
             f'stroke="#c7a15c" stroke-width="1" stroke-dasharray="5 4"/>')
    # side wall ghost (dashed, off the center plane) + louver ticks
    p.append(f'<rect x="{X(FACE_T):.1f}" y="{Y(Y_FLR + SIDE_WALL_H):.1f}" '
             f'width="{(WALL_Z1 - FACE_T) * s:.1f}" height="{SIDE_WALL_H * s:.1f}" fill="none" '
             f'stroke="#4a6fa5" stroke-width="1" stroke-dasharray="5 4"/>')
    _pitch = (WALL_VENT_Z1 - WALL_VENT_Z0 - WALL_VENT_W) / (WALL_VENT_N - 1)
    for _i in range(WALL_VENT_N):
        _zc = WALL_VENT_Z0 + WALL_VENT_W / 2.0 + _i * _pitch
        p.append(f'<line x1="{X(_zc):.1f}" y1="{Y(Y_FLR + WALL_VENT_Y_OFF + WALL_VENT_H):.1f}" '
                 f'x2="{X(_zc):.1f}" y2="{Y(Y_FLR + WALL_VENT_Y_OFF):.1f}" '
                 f'stroke="#4a6fa5" stroke-width="1.5"/>')
    # labels
    p.append(f'<text x="{X(PC_Z0 + PC_D / 2):.1f}" y="{Y(PC_Y0 + PC_H / 2) + 4:.1f}" '
             f'font-family="monospace" font-size="10" fill="#cfe3ff" text-anchor="middle">UM780XTX</text>')
    p.append(f'<text x="{X(STOP_Z0 + STOP_W + 4):.1f}" y="{Y(Y_FLR + STOP_H / 2) + 3:.1f}" '
             f'font-family="monospace" font-size="10" fill="#c7a15c">end stops</text>')
    p.append(f'<text x="{X(0):.1f}" y="{Y(PANEL_H / 2 + 6):.1f}" '
             f'font-family="monospace" font-size="10" fill="#ddd">FRONT</text>')
    p.append(f'<text x="{X(FLOOR_D):.1f}" y="{Y(PANEL_H / 2 + 6):.1f}" '
             f'font-family="monospace" font-size="10" fill="#ddd" text-anchor="end">REAR (open)</text>')
    p.append(f'<text x="{X(FLOOR_D / 2):.1f}" y="{Y(Y_BOT - 8):.1f}" '
             f'font-family="monospace" font-size="10" fill="#ddd" text-anchor="middle">'
             f'floor vents {VENT_N}x{VENT_W:.0f} (z {VENT_Z0:.0f}..{VENT_Z1:.0f})</text>')
    return "\n    ".join(p)


def keysec(ox, oy, s):
    """Side detail through one keystone pocket (Y vertical, Z right)."""
    cy = PC_CY
    y0 = cy - (KEY_CAV_Y1 + WALL_T)
    y1 = cy + (KEY_CAV_Y1 + WALL_T)

    def X(z):
        return ox + z * s

    def Y(y):
        return oy - y * s

    p = [f'<rect x="{X(0):.1f}" y="{Y(y1):.1f}" '
         f'width="{KEY_FRM_Z1 * s:.1f}" height="{(y1 - y0) * s:.1f}" fill="none" '
         f'stroke="#555" stroke-width="1" stroke-dasharray="5 4"/>']
    # funnel profile polyline (front bore -> ramps -> cavity -> back step)
    pts = [(0.0, -6.55)]
    pts += [(z, ya) for z, ya, yb in KEY_FUNNEL[1:]]
    pts += [(KEY_CAV_Z1, KEY_BACK_Y0), (KEY_FRM_Z1, KEY_BACK_Y0)]
    top = [(KEY_FRM_Z1, KEY_BACK_Y1), (KEY_CAV_Z1, KEY_BACK_Y1)]
    top += [(z, yb) for z, ya, yb in reversed(KEY_FUNNEL[1:])]
    top += [(0.0, 9.75)]
    poly = " ".join(f"{X(z):.1f},{Y(cy + y):.1f}" for z, y in pts + top)
    p.append(f'<polygon points="{poly}" fill="#05070c" stroke="#4a6fa5" '
             f'stroke-width="1"/>')
    # module ghost seated at the window, passing into open air
    p.append(f'<rect x="{X(FACE_T):.1f}" y="{Y(cy + KEY_WIN_OFF + KEY_MOD_H / 2):.1f}" '
             f'width="{KEY_MOD_D * s:.1f}" height="{KEY_MOD_H * s:.1f}" '
             f'fill="#12325a" stroke="#4a6fa5" stroke-width="1" stroke-dasharray="5 4"/>')
    p.append(f'<text x="{X(FACE_T + KEY_MOD_D / 2):.1f}" y="{Y(cy) + 3:.1f}" '
             f'font-family="monospace" font-size="9" fill="#cfe3ff" text-anchor="middle">keystone</text>')
    p.append(f'<text x="{X(FACE_T + KEY_MOD_D + 2):.1f}" y="{Y(y0) + 14:.1f}" '
             f'font-family="monospace" font-size="9" fill="#ddd" text-anchor="end">open air</text>')
    p.append(f'<text x="{X(0):.1f}" y="{Y(y1 + 6):.1f}" '
             f'font-family="monospace" font-size="9" fill="#ddd">FRONT</text>')
    return "\n    ".join(p)


def write_svg(path):
    s_front, s_sec = 2.4, 3.0
    fx, fy = 30 + PANEL_W * s_front / 2, 50 + PANEL_H * s_front / 2
    front_bottom = 50 + PANEL_H * s_front + 40
    sx = 60
    sy = front_bottom + 120 + PANEL_H * s_sec / 2
    kx, ky, s_key = 555, sy, 3.0
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="700" height="810" viewBox="0 0 700 810">
  <rect width="700" height="810" fill="#0a0a0c"/>
  <text x="20" y="30" font-family="monospace" font-size="15" fill="#fff">FRONT (rack face, window + PC ghost)</text>
    {front(fx, fy, s_front)}
  <text x="20" y="{front_bottom + 30:.1f}" font-family="monospace" font-size="15" fill="#fff">SIDE SECTION 3:1 (seated PC, end stops, louvers, open exhaust)</text>
    {section(sx, sy, s_sec)}
  <text x="500" y="{ky - 66:.1f}" font-family="monospace" font-size="15" fill="#fff">KEYSTONE 3:1</text>
    {keysec(kx, ky, s_key)}
</svg>
'''
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"[preview] wrote {path}")


if __name__ == "__main__":
    write_svg(os.path.join(HERE, "preview.svg"))
