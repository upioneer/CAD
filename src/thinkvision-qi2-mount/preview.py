#!/usr/bin/env python3
"""
ThinkVision T24i Qi2 mount family schematic: front C-cradle & arm elevation,
hybrid USB-C feed / cord channel section, and optical yaw plan matrix as SVG.

Pure standard library (no CAD dependencies). Mirrors qi2_monitor_mount.py.

Usage:
    python preview.py            # writes preview.svg next to this file
"""

import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- Dimension mirror of qi2_monitor_mount.py ----
PUCK_DIA, PUCK_T = 58.75, 8.50
BORE_R = 29.625
OUTER_R = 33.625
BACK_T = 3.20
CRADLE_H = 11.55
LIP_RAD = 0.55
NECK_FEED_W = 14.40
NECK_TAIL_W = 7.40
CORD_W, CORD_D = 5.40, 6.40
FASCIA_Z = 10.55
SADDLE_W = 17.50
BEZEL_D = 16.50
FRONT_LIP = 1.80
REAR_WING = 18.00


def _arc_path(cx, cy, r, a0_deg, a1_deg, steps=40):
    pts = []
    for i in range(steps + 1):
        a = math.radians(a0_deg + (a1_deg - a0_deg) * (i / steps))
        pts.append((cx + r * math.cos(a), cy - r * math.sin(a)))
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def front_elevation(ox, oy, s):
    p = []
    # Outer C-cradle (open top 165 deg -> wrap from -187.5 to +7.5 deg)
    p.append(f'<path d="{_arc_path(ox, oy, OUTER_R * s, -187.5, 7.5)}" fill="none" stroke="#4a6fa5" stroke-width="2"/>')
    p.append(f'<path d="{_arc_path(ox, oy, BORE_R * s, -187.5, 7.5)}" fill="none" stroke="#68d391" stroke-width="1.3"/>')
    # Puck ghost circle
    p.append(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{PUCK_DIA * 0.5 * s:.1f}" fill="#12325a" fill-opacity="0.45" stroke="#63b3ed" stroke-width="1" stroke-dasharray="5 3"/>')
    # Thermal / push-out vent bore
    p.append(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{9.0 * s:.1f}" fill="#0a0a0c" stroke="#8892a4" stroke-width="1"/>')
    # SIMP truss arm extending right to saddle
    arm_x0 = ox + (OUTER_R - 2.0) * s
    arm_x1 = ox + 88.0 * s
    p.append(f'<polygon points="{arm_x0:.1f},{oy - 14 * s:.1f} {arm_x1:.1f},{oy - 22 * s:.1f} {arm_x1:.1f},{oy + 22 * s:.1f} {arm_x0:.1f},{oy + 18 * s:.1f}" fill="#171b24" stroke="#5a6578" stroke-width="1.5"/>')
    # Truss lightening triangles inside arm
    p.append(f'<polygon points="{arm_x0 + 8 * s:.1f},{oy - 9 * s:.1f} {arm_x1 - 24 * s:.1f},{oy - 14 * s:.1f} {arm_x0 + 26 * s:.1f},{oy + 4 * s:.1f}" fill="#0a0a0c" stroke="#3c4658" stroke-width="1"/>')
    p.append(f'<polygon points="{arm_x1 - 16 * s:.1f},{oy - 11 * s:.1f} {arm_x1 - 6 * s:.1f},{oy - 15 * s:.1f} {arm_x1 - 6 * s:.1f},{oy + 13 * s:.1f} {arm_x1 - 22 * s:.1f},{oy + 6 * s:.1f}" fill="#0a0a0c" stroke="#3c4658" stroke-width="1"/>')
    # USB-C feed window dashed highlight along -158 deg exit
    ang = math.radians(-158.0)
    wx, wy = ox + 39.0 * s * math.cos(ang), oy - 39.0 * s * math.sin(ang)
    p.append(f'<rect x="{wx - 10 * s:.1f}" y="{wy - 7.2 * s:.1f}" width="{20.4 * s:.1f}" height="{NECK_FEED_W * s:.1f}" rx="2" fill="none" stroke="#ff2fb3" stroke-width="1.4" stroke-dasharray="4 3"/>')
    # Saddle flange bar
    p.append(f'<rect x="{arm_x1:.1f}" y="{oy - 41 * s:.1f}" width="{7.5 * s:.1f}" height="{82 * s:.1f}" fill="#1e2430" stroke="#c7a15c" stroke-width="1.4"/>')
    # Dimension labels
    p.append(f'<text x="{ox:.1f}" y="{oy + 3:.1f}" font-family="monospace" font-size="10" fill="#cfe3ff" text-anchor="middle">O59.25</text>')
    p.append(f'<text x="{ox:.1f}" y="{oy + OUTER_R * s + 18:.1f}" font-family="monospace" font-size="10" fill="#ddd" text-anchor="middle">195 deg open C-cradle | O18 vent</text>')
    p.append(f'<text x="{arm_x1 + 14:.1f}" y="{oy - 28 * s:.1f}" font-family="monospace" font-size="10" fill="#c7a15c">82 mm</text>')
    p.append(f'<text x="{arm_x1 + 14:.1f}" y="{oy - 14 * s:.1f}" font-family="monospace" font-size="10" fill="#c7a15c">T24i</text>')
    p.append(f'<text x="{arm_x1 + 14:.1f}" y="{oy + 0 * s:.1f}" font-family="monospace" font-size="10" fill="#c7a15c">saddle</text>')
    p.append(f'<text x="{wx - 12 * s:.1f}" y="{wy - 12 * s:.1f}" font-family="monospace" font-size="10" fill="#ff2fb3" text-anchor="middle">14.4 feed</text>')
    p.append(f'<text x="{(arm_x0 + arm_x1) / 2:.1f}" y="{oy + 36 * s:.1f}" font-family="monospace" font-size="10" fill="#68d391" text-anchor="middle">SIMP truss (Alien 60%)</text>')
    return "\n    ".join(p)


def cable_section(ox, oy, s):
    p = []
    # Cradle cross section along puck center + feed window + neck tail + vaulted cord trench
    y_bot = oy + CRADLE_H * s * 0.5
    def Z(z):
        return y_bot - z * s

    # Solid mount backplate / fascia bar (0..11.55 mm)
    p.append(f'<rect x="{ox:.1f}" y="{Z(CRADLE_H):.1f}" width="{160 * s:.1f}" height="{CRADLE_H * s:.1f}" fill="#1a1f29" stroke="#5a6578" stroke-width="1"/>')
    # Puck cavity
    p.append(f'<rect x="{ox + 4 * s:.1f}" y="{Z(BACK_T + PUCK_T):.1f}" width="{58.75 * s:.1f}" height="{PUCK_T * s:.1f}" fill="#12325a" stroke="#63b3ed" stroke-width="1.2"/>')
    # Retaining lip bevel indicator
    p.append(f'<line x1="{ox + 4 * s:.1f}" y1="{Z(CRADLE_H):.1f}" x2="{ox + 62.75 * s:.1f}" y2="{Z(CRADLE_H):.1f}" stroke="#ff2fb3" stroke-width="1.4" stroke-dasharray="4 3"/>')
    # Feed window cutout (14.40 x 10.55 mm, 1.00 mm front fascia)
    p.append(f'<rect x="{ox + 64 * s:.1f}" y="{Z(FASCIA_Z):.1f}" width="{36 * s:.1f}" height="{FASCIA_Z * s:.1f}" fill="#0a0a0c" stroke="#ff2fb3" stroke-width="1.4"/>')
    # Neck tail pocket (7.40 x 10.55 mm)
    p.append(f'<rect x="{ox + 100 * s:.1f}" y="{Z(FASCIA_Z):.1f}" width="{22 * s:.1f}" height="{FASCIA_Z * s:.1f}" fill="#0a0a0c" stroke="#c7a15c" stroke-width="1.2"/>')
    # Vaulted cord channel (5.40 x 6.40 mm)
    p.append(f'<rect x="{ox + 122 * s:.1f}" y="{Z(CORD_D):.1f}" width="{38 * s:.1f}" height="{CORD_D * s:.1f}" fill="#0a0a0c" stroke="#68d391" stroke-width="1.2"/>')
    # Labels
    p.append(f'<text x="{ox + 33 * s:.1f}" y="{Z(BACK_T + PUCK_T * 0.5) + 4:.1f}" font-family="monospace" font-size="10" fill="#cfe3ff" text-anchor="middle">ESR Qi2 puck</text>')
    p.append(f'<text x="{ox + 82 * s:.1f}" y="{Z(5.2) + 4:.1f}" font-family="monospace" font-size="9.5" fill="#ff2fb3" text-anchor="middle">14.4x10.55</text>')
    p.append(f'<text x="{ox + 111 * s:.1f}" y="{Z(5.2) + 4:.1f}" font-family="monospace" font-size="9" fill="#c7a15c" text-anchor="middle">7.4</text>')
    p.append(f'<text x="{ox + 141 * s:.1f}" y="{Z(3.0) + 4:.1f}" font-family="monospace" font-size="9" fill="#68d391" text-anchor="middle">5.4x6.4</text>')
    p.append(f'<text x="{ox + 82 * s:.1f}" y="{Z(CRADLE_H) - 8:.1f}" font-family="monospace" font-size="10" fill="#ddd" text-anchor="middle">1.00 mm fascia (5 layers)</text>')
    p.append(f'<text x="{ox:.1f}" y="{y_bot + 18:.1f}" font-family="monospace" font-size="10" fill="#aaa">0.15 mm recessed lip | 3.20 backplate | 0.75 mm cord detents</text>')
    return "\n    ".join(p)


def optical_plan(ox, oy, s):
    p = []
    # Monitor bezel cross-section block + U saddle + 12 deg vs 45 deg yaw rays
    def draw_unit(cx, title, yaw_deg, pitch_txt, color):
        # Monitor bezel top-down strip
        p.append(f'<rect x="{cx - 42:.1f}" y="{oy + 12:.1f}" width="84" height="16" fill="#171b24" stroke="#5a6578" stroke-width="1"/>')
        # U-saddle wrapping left edge
        p.append(f'<rect x="{cx + 22:.1f}" y="{oy + 8:.1f}" width="24" height="24" fill="none" stroke="#c7a15c" stroke-width="1.4"/>')
        # Angled phone cradle line
        ang = math.radians(yaw_deg)
        px0, py0 = cx + 38, oy - 18
        dx, dy = 36 * math.cos(ang), 36 * math.sin(ang)
        p.append(f'<line x1="{px0 - dx * 0.5:.1f}" y1="{py0 + dy * 0.5:.1f}" x2="{px0 + dx * 0.5:.1f}" y2="{py0 - dy * 0.5:.1f}" stroke="{color}" stroke-width="4" stroke-linecap="round"/>')
        # Optical normal ray arrow
        nx, ny = -math.sin(ang) * 34, -math.cos(ang) * 34
        p.append(f'<line x1="{px0:.1f}" y1="{py0:.1f}" x2="{px0 + nx:.1f}" y2="{py0 + ny:.1f}" stroke="{color}" stroke-width="1.3" stroke-dasharray="4 3"/>')
        p.append(f'<text x="{cx + 8:.1f}" y="{oy + 50:.1f}" font-family="monospace" font-size="10.5" fill="#fff" text-anchor="middle">{title}</text>')
        p.append(f'<text x="{cx + 8:.1f}" y="{oy + 65:.1f}" font-family="monospace" font-size="9.5" fill="{color}" text-anchor="middle">yaw {yaw_deg:.0f} deg | {pitch_txt}</text>')

    draw_unit(ox + 95, "Style 1/2 Side", 12.0, "0 / 11 deg down", "#63b3ed")
    draw_unit(ox + 315, "Style 3 Top", 0.0, "11 deg down", "#68d391")
    draw_unit(ox + 535, "Style 4/5 Zoom", 45.0, "0 / 11 deg down", "#ff2fb3")

    p.append(f'<text x="{ox + 315:.1f}" y="{oy + 94:.1f}" font-family="monospace" font-size="10" fill="#bbb" text-anchor="middle">T24i Bezel U-Saddle: {SADDLE_W:.1f} mm ID (16.5 bezel + 1.0 VHB) | {FRONT_LIP:.1f} lip | {REAR_WING:.0f} rear wing</text>')
    return "\n    ".join(p)


def write_svg(path):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="700" height="690" viewBox="0 0 700 690">
  <rect width="700" height="690" fill="#0a0a0c"/>
  <text x="24" y="32" font-family="monospace" font-size="15" fill="#fff">FRONT ELEVATION (C-cradle, SIMP arm, T24i saddle)</text>
    {front_elevation(195, 165, 2.75)}
  <text x="24" y="318" font-family="monospace" font-size="15" fill="#fff">CABLE CHANNEL SECTION (USB-C feed -&gt; neck -&gt; vaulted cord)</text>
    {cable_section(44, 398, 3.8)}
  <text x="24" y="486" font-family="monospace" font-size="15" fill="#fff">PLAN (3-axis zero-roll optical yaw family, 18 STLs)</text>
    {optical_plan(24, 576, 1.0)}
</svg>
'''
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"[preview] wrote {path}")


if __name__ == "__main__":
    write_svg(os.path.join(HERE, "preview.svg"))
