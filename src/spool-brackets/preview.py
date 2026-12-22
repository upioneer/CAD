#!/usr/bin/env python3
"""
Spool bracket set schematic: cantilever side elevation, front mounting faces
(center, left end, right end), and M4 stopper collar section as SVG.

Pure standard library. Mirrors spool_bracket.py.

Usage:
    python preview.py            # writes preview.svg next to this file
"""

import os

HERE = os.path.dirname(os.path.abspath(__file__))

ARM_LEN = 152.4
WIDTH = 36.0
FLANGE_T = 10.0
Z_TOP, Z_BOT = 30.0, -75.0
BORE_D = 24.20
CONDUIT_OD = 23.42
COLLAR_ID, COLLAR_OD, COLLAR_W = 23.8, 36.0, 16.0


def side_elevation(ox, oy, s):
    p = []
    def Y(y):
        return ox + y * s

    def Z(z):
        return oy - z * s

    # Outer cantilever profile
    pts = [
        (Y(0), Z(Z_BOT)),
        (Y(ARM_LEN - 18.1), Z(-14.0)),
        (Y(ARM_LEN + 18.1), Z(-14.0)),
        (Y(ARM_LEN + 18.1), Z(20.0)),
        (Y(ARM_LEN + 12.1), Z(20.0)),
        (Y(ARM_LEN + 12.1), Z(0.0)),
        (Y(ARM_LEN - 12.1), Z(0.0)),
        (Y(ARM_LEN - 12.1), Z(20.0)),
        (Y(ARM_LEN - 18.1), Z(20.0)),
        (Y(ARM_LEN - 18.1), Z(22.0)),
        (Y(0), Z(Z_TOP)),
    ]
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    p.append(f'<polygon points="{d}" fill="#171b24" stroke="#63b3ed" stroke-width="1.5"/>')
    # Truss lightening cutout
    tri = f"{Y(18):.1f},{Z(-50):.1f} {Y(ARM_LEN - 30):.1f},{Z(-8):.1f} {Y(18):.1f},{Z(14):.1f}"
    p.append(f'<polygon points="{tri}" fill="#0a0a0c" stroke="#4a6fa5" stroke-width="1.2"/>')
    # Conduit bore circle & pin hole
    p.append(f'<circle cx="{Y(ARM_LEN):.1f}" cy="{Z(0):.1f}" r="{BORE_D * 0.5 * s:.1f}" fill="#12325a" fill-opacity="0.5" stroke="#4fd1c5" stroke-width="1.3" stroke-dasharray="4 3"/>')
    p.append(f'<circle cx="{Y(ARM_LEN):.1f}" cy="{Z(14):.1f}" r="{2.6 * s:.1f}" fill="#ff2fb3"/>')
    # Mounting screw axes
    for sz in (18, -22, -60):
        p.append(f'<line x1="{Y(-6):.1f}" y1="{Z(sz):.1f}" x2="{Y(14):.1f}" y2="{Z(sz):.1f}" stroke="#c7a15c" stroke-width="1.2" stroke-dasharray="3 2"/>')
    # Dimension annotations
    p.append(f'<text x="{Y(ARM_LEN * 0.5):.1f}" y="{Z(39):.1f}" font-family="monospace" font-size="10.5" fill="#ddd" text-anchor="middle">152.4 mm (6.0 in) reach</text>')
    p.append(f'<text x="{Y(ARM_LEN) + 46:.1f}" y="{Z(0) + 4:.1f}" font-family="monospace" font-size="10" fill="#4fd1c5">O24.20 bore</text>')
    p.append(f'<text x="{Y(ARM_LEN) + 46:.1f}" y="{Z(14) + 4:.1f}" font-family="monospace" font-size="9.5" fill="#ff2fb3">M5 pin</text>')
    p.append(f'<text x="{Y(0) - 10:.1f}" y="{Z(-22):.1f}" font-family="monospace" font-size="10" fill="#c7a15c" text-anchor="end">105</text>')
    p.append(f'<text x="{Y(0) - 10:.1f}" y="{Z(-8):.1f}" font-family="monospace" font-size="10" fill="#c7a15c" text-anchor="end">mm</text>')
    p.append(f'<text x="{Y(ARM_LEN * 0.5):.1f}" y="{Z(Z_BOT) + 20:.1f}" font-family="monospace" font-size="10" fill="#aaa" text-anchor="middle">36 mm wide | Print flat on side (0 supports)</text>')
    return "\n    ".join(p)


def variant_faces(ox, oy, s):
    p = []
    specs = [
        ("CENTER", True, True, "#4fd1c5", "225.2 cm3"),
        ("END LEFT", False, True, "#63b3ed", "227.9 cm3"),
        ("END RIGHT", True, False, "#c084fc", "227.9 cm3"),
    ]
    for idx, (label, open_l, open_r, col, vol) in enumerate(specs):
        cx = ox + idx * 145
        p.append(f'<rect x="{cx - 18 * s:.1f}" y="{oy - 20 * s:.1f}" width="{36 * s:.1f}" height="{34 * s:.1f}" fill="#171b24" stroke="{col}" stroke-width="1.4"/>')
        # Conduit cradle U cut
        x0 = cx - 18 * s + (0 if open_l else 4 * s)
        x1 = cx + 18 * s - (0 if open_r else 4 * s)
        p.append(f'<rect x="{x0:.1f}" y="{oy - 20 * s:.1f}" width="{x1 - x0:.1f}" height="{24 * s:.1f}" fill="#12325a" stroke="{col}" stroke-width="1"/>')
        p.append(f'<text x="{cx:.1f}" y="{oy + 44:.1f}" font-family="monospace" font-size="10.5" fill="{col}" text-anchor="middle">{label}</text>')
        p.append(f'<text x="{cx:.1f}" y="{oy + 58:.1f}" font-family="monospace" font-size="9.5" fill="#aaa" text-anchor="middle">{vol}</text>')
    return "\n    ".join(p)


def collar_plan(ox, oy, s):
    p = []
    p.append(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{COLLAR_OD * 0.5 * s:.1f}" fill="#171b24" stroke="#c7a15c" stroke-width="1.5"/>')
    # Clamp tab
    p.append(f'<rect x="{ox + 14 * s:.1f}" y="{oy - 7 * s:.1f}" width="{16 * s:.1f}" height="{14 * s:.1f}" fill="#171b24" stroke="#c7a15c" stroke-width="1.4"/>')
    p.append(f'<line x1="{ox + 10 * s:.1f}" y1="{oy:.1f}" x2="{ox + 32 * s:.1f}" y2="{oy:.1f}" stroke="#0a0a0c" stroke-width="3"/>')
    p.append(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{COLLAR_ID * 0.5 * s:.1f}" fill="#0a0a0c" stroke="#4fd1c5" stroke-width="1.3"/>')
    p.append(f'<text x="{ox:.1f}" y="{oy + 4:.1f}" font-family="monospace" font-size="10" fill="#4fd1c5" text-anchor="middle">ID 23.8</text>')
    p.append(f'<text x="{ox + 38 * s:.1f}" y="{oy - 10:.1f}" font-family="monospace" font-size="10.5" fill="#ddd">Stopper Collar (10.98 cm3)</text>')
    p.append(f'<text x="{ox + 38 * s:.1f}" y="{oy + 8:.1f}" font-family="monospace" font-size="10" fill="#c7a15c">OD 36.0 x W 16.0 mm | M4x20 clamp bolt</text>')
    p.append(f'<text x="{ox + 38 * s:.1f}" y="{oy + 26:.1f}" font-family="monospace" font-size="10" fill="#aaa">Fits 3/4 in EMT conduit (O{CONDUIT_OD:.2f} mm)</text>')
    return "\n    ".join(p)


def write_svg(path):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="700" height="650" viewBox="0 0 700 650">
  <rect width="700" height="650" fill="#0a0a0c"/>
  <text x="24" y="32" font-family="monospace" font-size="15" fill="#fff">SIDE ELEVATION (Cantilever Arm &amp; 2x4 Mounting Flange)</text>
    {side_elevation(96, 134, 2.05)}
  <text x="24" y="346" font-family="monospace" font-size="15" fill="#fff">END STOP WALL VARIANTS (Conduit Channel Face View)</text>
    {variant_faces(190, 412, 2.0)}
  <text x="24" y="516" font-family="monospace" font-size="15" fill="#fff">STOPPER COLLAR PLAN (M4 Clamped Partition Ring)</text>
    {collar_plan(115, 586, 2.2)}
</svg>
'''
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"[preview] wrote {path}")


if __name__ == "__main__":
    write_svg(os.path.join(HERE, "preview.svg"))
