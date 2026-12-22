#!/usr/bin/env python3
"""
Dual vertical 3.5in LCD + dual JetKVM Mini rack plate schematic preview (Rev 2).

Pure standard library (no FreeCAD). Mirrors dual_lcd_kvm_plate_freecad.py
and writes preview.svg in the repository's dark schematic house style.

Usage:
    python preview.py
"""

import os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- Layout mirror of dual_lcd_kvm_plate_freecad.py (Rev 2, keep in sync) ----
PANEL_W, PANEL_H, FACE_T = 253.0, 88.1, 4.0
LCD_LIP_T = 1.80
HOLE_DX, HOLE_DY, HOLE_D = 236.5, 76.20, 8.0
SLOT_EXTRA, CORNER_R = 4.0, 3.0

# Caliper-measured AIDA64 portrait LCD + loose Option 1 drop-in pocket
LCD_W, LCD_H, LCD_T = 56.14, 86.24, 7.80
LCD_ACT_W, LCD_ACT_H = 49.0, 74.0
LCD_BEZ_T, LCD_BEZ_B = 2.8, 8.7
LCD_OY = (LCD_BEZ_B - LCD_BEZ_T) / 2.0  # +2.95mm
LCD_X_CLR = 0.68                        # -> 57.50mm smooth pocket
LCD_BOT_STOP_H = 1.40                   # open top!
WIN_W, WIN_H = 52.0, 76.0

PY0, PY1 = -PANEL_H / 2.0, +PANEL_H / 2.0
LCD_PY0 = PY0 + LCD_BOT_STOP_H          # -42.65
LCD_PY1 = LCD_PY0 + LCD_H               # +43.59 (0.46mm inside top)
LCD_MCY = (LCD_PY0 + LCD_PY1) / 2.0     # +0.47
LCD_AY = LCD_MCY + LCD_OY               # +3.42

# Option 1 rear Omega-spring retaining bar slots
CLIP_SLOT_Y = 31.0
CLIP_SLOT_H = 8.40
CLIP_SLOT_Z0, CLIP_SLOT_Z1 = 10.15, 13.85
CLIP_BEAM_Z0 = 10.20

# JetKVM Mini (+0.10mm/side gentle outward relief -> 43.00mm pocket)
MINI_W, MINI_H, MINI_D = 42.0, 42.0, 22.9
MINI_GLASS, MINI_WIN = 39.1, 34.0
MINI_LIP_T = 1.0
MINI_FRONT_Z = MINI_LIP_T - 0.1
MINI_REAR_Z = MINI_FRONT_Z + MINI_D
MINI_Z1 = MINI_REAR_Z + 4.0
BTN_PITCH, BTN_D, BTN_DEPTH = 16.5, 5.8, 12.8
BTN_SLOT_W, BTN_EXTRA = 12.0, 3.75
BTN_Z = MINI_FRONT_Z + BTN_DEPTH
SLOT_HALF = BTN_PITCH / 2.0 + BTN_D / 2.0 + BTN_EXTRA

MINI_HOOK_W, MINI_HOOK_T, MINI_HOOK_CATCH = 5.0, 1.5, 1.0
MINI_HOOK_Y_CLR, MINI_HOOK_ROOT_Z1 = 0.2, 12.8
MINI_HOOK_TOOTH_Z0 = MINI_REAR_Z + 0.4
MINI_HOOK_TIP_Z = MINI_HOOK_TOOTH_Z0 + 2.6

MINI_POCKET_CLR = 0.50
CENTER_WALL_T, DIV_WALL_T, WALL_T = 6.00, 4.00, 2.50
LCD_TUB_Z1 = 16.80
CORNER_STOP_W, CORNER_STOP_Z1 = 8.0, 11.80

TRUSS_X0, TRUSS_X1 = 69.00, 103.00
TRUSS_Y0, TRUSS_Y1 = 26.50, 38.50
EAR_POCKET_X0, EAR_POCKET_X1 = 114.5, 122.5
EAR_POCKET_HY, EAR_POCKET_SY = 20.0, 11.0

LCD_PW = LCD_W + 2.0 * LCD_X_CLR        # 57.50
MINI_PW = MINI_W + 2.0 * MINI_POCKET_CLR  # 43.00

C_HALF = CENTER_WALL_T / 2.0            # 3.00
LCD_IN = C_HALF                         # 3.00
LCD_OUT = LCD_IN + LCD_PW               # 60.50
DIV_OUT = LCD_OUT + DIV_WALL_T          # 64.50
MINI_IN = DIV_OUT                       # 64.50
MINI_OUT = MINI_IN + MINI_PW            # 107.50
OUTER_OUT = MINI_OUT + WALL_T           # 110.00

LCD_MCX = (LCD_IN + LCD_OUT) / 2.0      # 31.75
MINI_MCX = (MINI_IN + MINI_OUT) / 2.0   # 86.00
MINI_PLO, MINI_PHI = -MINI_PW / 2.0, +MINI_PW / 2.0
MINI_BAND_Y0, MINI_BAND_Y1 = MINI_PLO - WALL_T, MINI_PHI + WALL_T


def _warren_triangles_xy(x0, x1, y0, y1):
    w, h = x1 - x0, y1 - y0
    specs = [
        [(0.0, 0.0), (14.0 / 34.0, 0.0), (7.0 / 34.0, 1.0)],
        [(10.0 / 34.0, 1.0), (24.0 / 34.0, 1.0), (17.0 / 34.0, 0.0)],
        [(20.0 / 34.0, 0.0), (1.0, 0.0), (27.0 / 34.0, 1.0)],
    ]
    return [[(x0 + u * w, y0 + v * h) for u, v in sp] for sp in specs]


def front(ox, oy, s):
    # Viewer looks from -Z: CAD +X appears LEFT, so negate X to draw truth.
    def X(x):
        return ox - x * s

    def Y(y):
        return oy - y * s

    def rect(cx, cy, w, h, dash=None, **kw):
        attrs = " ".join(f'{k}="{v}"' for k, v in kw.items())
        if dash:
            attrs += f' stroke-dasharray="{dash}"'
        return (f'<rect x="{X(cx + w / 2):.1f}" y="{Y(cy + h / 2):.1f}" '
                f'width="{w * s:.1f}" height="{h * s:.1f}" {attrs}/>')

    p = [f'<rect x="{X(PANEL_W / 2):.1f}" y="{Y(PANEL_H / 2):.1f}" '
         f'width="{PANEL_W * s:.1f}" height="{PANEL_H * s:.1f}" rx="{CORNER_R * s:.1f}" '
         f'fill="#17171b" stroke="#555" stroke-width="1"/>']

    # RackStud slots
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = X(sx * HOLE_DX / 2), Y(sy * HOLE_DY / 2)
            a, r = SLOT_EXTRA / 2 * s, HOLE_D * s / 2
            p.append(f'<rect x="{cx - a:.1f}" y="{cy - r:.1f}" '
                     f'width="{2 * a:.1f}" height="{2 * r:.1f}" fill="#000"/>')
            p.append(f'<circle cx="{cx - a:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#000"/>')
            p.append(f'<circle cx="{cx + a:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#000"/>')

    # Rear ear hex pockets (dashed behind face)
    cx_abs = (EAR_POCKET_X0 + EAR_POCKET_X1) / 2.0
    for sx in (-1, 1):
        x0, x1, cx = (EAR_POCKET_X0, EAR_POCKET_X1, cx_abs) if sx > 0 else (
            -EAR_POCKET_X1, -EAR_POCKET_X0, -cx_abs)
        pts = [(cx, -EAR_POCKET_HY), (x1, -EAR_POCKET_SY), (x1, EAR_POCKET_SY),
               (cx, EAR_POCKET_HY), (x0, EAR_POCKET_SY), (x0, -EAR_POCKET_SY)]
        d = " ".join(f"{X(px):.1f},{Y(py):.1f}" for px, py in pts)
        p.append(f'<polygon points="{d}" fill="none" stroke="#3a4552" '
                 f'stroke-width="0.9" stroke-dasharray="3 2"/>')

    # 4 symmetric Warren aerospace truss through-cutouts
    for sx in (-1, 1):
        tx0, tx1 = (TRUSS_X0, TRUSS_X1) if sx > 0 else (-TRUSS_X1, -TRUSS_X0)
        for sy in (-1, 1):
            ty0, ty1 = (TRUSS_Y0, TRUSS_Y1) if sy > 0 else (-TRUSS_Y1, -TRUSS_Y0)
            for tri in _warren_triangles_xy(tx0, tx1, ty0, ty1):
                d = " ".join(f"{X(px):.1f},{Y(py):.1f}" for px, py in tri)
                p.append(f'<polygon points="{d}" fill="#05070c" stroke="#4ac6b7" '
                         f'stroke-width="1.1" stroke-linejoin="round"/>')

    # 2x vertical LCD bays (caliper 56.14x86.24 inside 57.50 loose pocket, open top)
    for sx in (1, -1):
        mcx = sx * LCD_MCX
        p.append(rect(mcx, LCD_MCY, LCD_PW, LCD_H, "5 4",
                      fill="none", stroke="#4a6fa5", **{"stroke-width": "0.9"}))
        p.append(rect(mcx, LCD_AY, LCD_ACT_W, LCD_ACT_H, "2 3",
                      fill="#0a2038", stroke="#4a6fa5", **{"stroke-width": "1"}))
        p.append(rect(mcx, LCD_AY, WIN_W, WIN_H,
                      fill="#05070c", stroke="#ff2fb3", **{"stroke-width": "1.5"}))
        # Retainer clip bar dashed behind window at Y = +/-31.0
        for sy in (1, -1):
            p.append(rect(mcx, sy * CLIP_SLOT_Y, LCD_PW + 2.4, 7.6, "3 2",
                          fill="none", stroke="#e0861c", **{"stroke-width": "0.9"}))

    # 2x JetKVM Mini bays
    for sx in (1, -1):
        mcx = sx * MINI_MCX
        p.append(rect(mcx, 0.0, MINI_GLASS, MINI_GLASS, "5 4",
                      fill="none", stroke="#4a6fa5", **{"stroke-width": "1"}))
        p.append(rect(mcx, 0.0, MINI_WIN, MINI_WIN,
                      fill="#05070c", stroke="#ff2fb3", **{"stroke-width": "1.5"}))

    p.append(f'<text x="{X(PANEL_W / 2):.1f}" y="{Y(PY0) + 17:.1f}" '
             f'font-family="monospace" font-size="10" fill="#ddd">'
             f'253.0 x 88.1mm | 220mm tray (8.75in) | 1.8mm LCD lip | 40mm dual notches | 4 Vent Styles</text>')
    return "\n    ".join(p)


def section_lcd_side(ox, oy, s):
    """Side section through a vertical LCD bay (open top, bottom rest ledge, clip slots)."""
    def X(z):
        return ox + z * s

    def Y(y):
        return oy - y * s

    p = []
    win_y0, win_y1 = LCD_AY - WIN_H / 2.0, LCD_AY + WIN_H / 2.0
    # Bezel top & bottom bars (stepped 1.80mm lip recess shown)
    for wy0, wy1 in ((win_y1, PY1), (PY0, win_y0)):
        p.append(f'<rect x="{X(0):.1f}" y="{Y(wy1):.1f}" '
                 f'width="{LCD_LIP_T * s:.1f}" height="{(wy1 - wy0) * s:.1f}" '
                 f'fill="#25252c" stroke="#555" stroke-width="0.6"/>')
    p.append(f'<rect x="{X(0):.1f}" y="{Y(LCD_PY0):.1f}" '
             f'width="{FACE_T * s:.1f}" height="{LCD_BOT_STOP_H * s:.1f}" '
             f'fill="#17171b" stroke="#555" stroke-width="0.6"/>')
    # Bottom-only corner rest ledge (1.40mm tall, TOP IS OPEN!)
    p.append(f'<rect x="{X(LCD_LIP_T):.1f}" y="{Y(LCD_PY0):.1f}" '
             f'width="{(CORNER_STOP_Z1 - LCD_LIP_T) * s:.1f}" height="{LCD_BOT_STOP_H * s:.1f}" '
             f'fill="#2a2a30" stroke="#4ac6b7" stroke-width="0.8"/>')
    # LCD module (56.14 x 86.24 x 7.80mm seated forward at Z=1.80..9.60)
    p.append(f'<rect x="{X(LCD_LIP_T):.1f}" y="{Y(LCD_PY1):.1f}" '
             f'width="{LCD_T * s:.1f}" height="{LCD_H * s:.1f}" '
             f'fill="#12325a" stroke="#4a6fa5" stroke-width="1"/>')
    # Side wall behind (dashed outline showing 16.8mm depth + 40mm cable notch dashed)
    p.append(f'<rect x="{X(FACE_T):.1f}" y="{Y(PY1):.1f}" '
             f'width="{(LCD_TUB_Z1 - FACE_T) * s:.1f}" height="{PANEL_H * s:.1f}" '
             f'fill="none" stroke="#3a3a44" stroke-width="1" stroke-dasharray="4 3"/>')
    p.append(f'<rect x="{X(2.60):.1f}" y="{Y(20.0):.1f}" '
             f'width="{(LCD_TUB_Z1 - 2.60) * s:.1f}" height="{40.0 * s:.1f}" '
             f'fill="none" stroke="#e07a5f" stroke-width="0.9" stroke-dasharray="3 2"/>')
    # Retainer clip cross-sections at Y = +/-31.0
    for sy in (1, -1):
        cy = sy * CLIP_SLOT_Y
        p.append(f'<rect x="{X(CLIP_SLOT_Z0):.1f}" y="{Y(cy + CLIP_SLOT_H / 2):.1f}" '
                 f'width="{(CLIP_SLOT_Z1 - CLIP_SLOT_Z0) * s:.1f}" height="{CLIP_SLOT_H * s:.1f}" '
                 f'fill="none" stroke="#888" stroke-width="0.8" stroke-dasharray="2 2"/>')
        p.append(f'<rect x="{X(CLIP_BEAM_Z0):.1f}" y="{Y(cy + 3.8):.1f}" '
                 f'width="{3.3 * s:.1f}" height="{7.6 * s:.1f}" '
                 f'fill="#e0861c" opacity="0.9" stroke="#a85c0a" stroke-width="0.6"/>')
    p.append(f'<text x="{X(LCD_TUB_Z1 / 2):.1f}" y="{Y(PY1) - 6:.1f}" '
             f'font-family="monospace" font-size="9" fill="#4ac6b7" text-anchor="middle">'
             f'OPEN TOP (+0.46)</text>')
    p.append(f'<text x="{X(LCD_TUB_Z1 / 2):.1f}" y="{Y(PY0) + 14:.1f}" '
             f'font-family="monospace" font-size="10" fill="#ddd" text-anchor="middle">'
             f'LCD BAY (OPTION 1 CLIP)</text>')
    return "\n    ".join(p)


def section_mini_side(ox, oy, s):
    """Side section through a JetKVM Mini bay + Warren truss vent + gusset."""
    def X(z):
        return ox + z * s

    def Y(y):
        return oy - y * s

    p = []
    clr = MINI_PW
    for wy0, wy1 in ((clr / 2.0, TRUSS_Y0), (TRUSS_Y1, PY1),
                     (-TRUSS_Y0, -clr / 2.0), (PY0, -TRUSS_Y1)):
        p.append(f'<rect x="{X(0):.1f}" y="{Y(wy1):.1f}" '
                 f'width="{FACE_T * s:.1f}" height="{(wy1 - wy0) * s:.1f}" '
                 f'fill="#17171b" stroke="#555" stroke-width="0.6"/>')
    for wy0, wy1 in ((MINI_WIN / 2.0, clr / 2.0), (-clr / 2.0, -MINI_WIN / 2.0)):
        p.append(f'<rect x="{X(0):.1f}" y="{Y(wy1):.1f}" '
                 f'width="{MINI_LIP_T * s:.1f}" height="{(wy1 - wy0) * s:.1f}" '
                 f'fill="#2e2e36" stroke="#555" stroke-width="0.6"/>')
    for ly0 in (MINI_PLO - WALL_T, MINI_PHI):
        p.append(f'<rect x="{X(FACE_T - 0.5):.1f}" y="{Y(ly0 + WALL_T):.1f}" '
                 f'width="{(MINI_HOOK_ROOT_Z1 - FACE_T + 0.5) * s:.1f}" height="{WALL_T * s:.1f}" '
                 f'fill="none" stroke="#3a3a44" stroke-width="1.4" stroke-dasharray="4 3"/>')
    for sy in (1, -1):
        y_in = sy * (MINI_H / 2.0 + MINI_HOOK_Y_CLR)
        y_out = sy * (MINI_H / 2.0 + MINI_HOOK_Y_CLR + MINI_HOOK_T)
        fy0, fy1 = min(y_in, y_out), max(y_in, y_out)
        p.append(f'<rect x="{X(MINI_HOOK_ROOT_Z1 - 0.8):.1f}" y="{Y(fy1):.1f}" '
                 f'width="{(MINI_HOOK_TIP_Z - (MINI_HOOK_ROOT_Z1 - 0.8)) * s:.1f}" '
                 f'height="{(fy1 - fy0) * s:.1f}" fill="#c7a15c" opacity="0.9"/>')
        y_base = y_in + sy * 0.5
        y_tip = sy * (MINI_H / 2.0 - MINI_HOOK_CATCH)
        tpts = [(MINI_HOOK_TOOTH_Z0, y_base), (MINI_HOOK_TOOTH_Z0, y_tip),
                (MINI_HOOK_TIP_Z, y_base)]
        td = " ".join(f"{X(z):.1f},{Y(y):.1f}" for z, y in tpts)
        p.append(f'<polygon points="{td}" fill="#c7a15c" stroke="#7a5f2a" stroke-width="0.5"/>')
    for sy in (1, -1):
        pts = [(FACE_T, sy * MINI_BAND_Y1), (FACE_T, sy * 41.5), (12.0, sy * MINI_BAND_Y1)]
        d = " ".join(f"{X(z):.1f},{Y(y):.1f}" for z, y in pts)
        p.append(f'<polygon points="{d}" fill="none" stroke="#4ac6b7" '
                 f'stroke-width="1" stroke-dasharray="3 2"/>')
    p.append(f'<rect x="{X(MINI_FRONT_Z):.1f}" y="{Y(MINI_H / 2.0):.1f}" '
             f'width="{MINI_D * s:.1f}" height="{MINI_H * s:.1f}" '
             f'fill="#12325a" stroke="#4a6fa5" stroke-width="1"/>')
    p.append(f'<line x1="{X(BTN_Z):.1f}" y1="{Y(-14.9):.1f}" '
             f'x2="{X(BTN_Z):.1f}" y2="{Y(14.9):.1f}" '
             f'stroke="#4a6fa5" stroke-width="1" stroke-dasharray="3 3"/>')
    p.append(f'<circle cx="{X(BTN_Z):.1f}" cy="{Y(0):.1f}" r="2" fill="#4a6fa5"/>')
    p.append(f'<text x="{X(MINI_Z1 / 2):.1f}" y="{Y(PY0) + 14:.1f}" '
             f'font-family="monospace" font-size="10" fill="#ddd" text-anchor="middle">'
             f'MINI (43.0) + VENTS + GUSSET</text>')
    return "\n    ".join(p)


def section_horizontal_clips(ox, oy, s):
    """Top-down horizontal cut showing smooth 57.50mm LCD pockets + Omega retainer bars."""
    def X(x):
        return ox - x * s

    def Z(z):
        return oy + z * s

    p = []
    # Bezel cross-section bar (Z=0..4)
    p.append(f'<rect x="{X(PANEL_W / 2):.1f}" y="{Z(0):.1f}" '
             f'width="{PANEL_W * s:.1f}" height="{FACE_T * s:.1f}" '
             f'fill="#17171b" stroke="#555" stroke-width="0.6"/>')
    # Walls: center (3.6), dividers (2.5), outer Mini (2.5)
    for x0, x1, z1 in ((-C_HALF, C_HALF, LCD_TUB_Z1),
                       (LCD_OUT, DIV_OUT, LCD_TUB_Z1),
                       (-DIV_OUT, -LCD_OUT, LCD_TUB_Z1),
                       (MINI_OUT, OUTER_OUT, MINI_Z1),
                       (-OUTER_OUT, -MINI_OUT, MINI_Z1)):
        p.append(f'<rect x="{X(x1):.1f}" y="{Z(FACE_T):.1f}" '
                 f'width="{(x1 - x0) * s:.1f}" height="{(z1 - FACE_T) * s:.1f}" '
                 f'fill="#2a2a30" stroke="#555" stroke-width="0.6"/>')
    # LCD modules (56.14 x 7.80mm, seated forward at Z=1.80..9.60)
    for sx in (1, -1):
        mcx = sx * LCD_MCX
        p.append(f'<rect x="{X(mcx + LCD_W / 2):.1f}" y="{Z(LCD_LIP_T):.1f}" '
                 f'width="{LCD_W * s:.1f}" height="{LCD_T * s:.1f}" '
                 f'fill="#12325a" stroke="#4a6fa5" stroke-width="0.8"/>')
        # Retainer clip bar engaging 1.2mm into both wall slots + center Omega arch hint
        p.append(f'<rect x="{X(mcx + LCD_PW / 2 + 1.2):.1f}" y="{Z(CLIP_BEAM_Z0):.1f}" '
                 f'width="{(LCD_PW + 2.4) * s:.1f}" height="{3.0 * s:.1f}" '
                 f'fill="#e0861c" opacity="0.9"/>')
        p.append(f'<path d="M {X(mcx + 7.5):.1f} {Z(CLIP_BEAM_Z0 + 3.0):.1f} '
                 f'A {7.5 * s:.1f} {7.5 * s:.1f} 0 0 0 {X(mcx - 7.5):.1f} {Z(CLIP_BEAM_Z0 + 3.0):.1f}" '
                 f'fill="none" stroke="#e0861c" stroke-width="2.2"/>')
    p.append(f'<text x="{ox:.1f}" y="{Z(MINI_Z1) + 16:.1f}" '
             f'font-family="monospace" font-size="9.5" fill="#ddd" text-anchor="middle">'
             f'PLAN SECTION: SMOOTH 57.50mm POCKETS + OPTION 1 OMEGA RETAINING BARS (NO SIDE HOOKS)</text>')
    return "\n    ".join(p)


def write_svg(path):
    w, h = 640, 740
    s_front = 2.25
    fx, fy = w / 2.0, 48 + PANEL_H * s_front / 2.0
    front_bot = 48 + PANEL_H * s_front + 36
    s_sec = 2.75
    sy = front_bot + 20 + PANEL_H * s_sec / 2.0 + 18
    plan_y = sy + PANEL_H * s_sec / 2.0 + 48
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <rect width="{w}" height="{h}" fill="#0a0a0c"/>
  <text x="20" y="28" font-family="monospace" font-size="13" fill="#fff">FRONT REV 3 (Stepped 1.8mm LCD Lip, 220mm Tray, 40mm Dual Notches)</text>
    {front(fx, fy, s_front)}
  <text x="20" y="{front_bot + 12:.1f}" font-family="monospace" font-size="13" fill="#fff">BAY SECTIONS (LCD Option 1 Clip left, Mini + Vents + Gusset right)</text>
    {section_lcd_side(105, sy, s_sec)}
    {section_mini_side(395, sy, s_sec)}
    {section_horizontal_clips(w / 2.0, plan_y, 2.15)}
</svg>
'''
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"[preview] wrote {path}")


if __name__ == "__main__":
    write_svg(os.path.join(HERE, "preview.svg"))
