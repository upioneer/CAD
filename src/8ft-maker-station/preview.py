#!/usr/bin/env python3
"""
8ft Maker Station schematic: front elevation (96 x 78.75 in), side section
(30 in deep zero-collision partitions), and zero-waste plywood rip plan as SVG.

Pure standard library. Mirrors workbench_freecad.py / readme.md BOM.

Usage:
    python preview.py            # writes preview.svg next to this file
"""

import os

HERE = os.path.dirname(os.path.abspath(__file__))

W_IN, D_IN, H_IN = 96.0, 30.0, 78.75
DECK_H, UPPER_D = 30.0, 18.0
GANTRY_H, ROD1_H, ROD2_H = 59.5, 63.5, 71.0


def front_elevation(ox, oy, s):
    p = []
    def X(x):
        return ox + x * s

    def Z(z):
        return oy - z * s

    # Rear posts (3 bents: X=0, 46.25, 92.5)
    for px in (0, 46.25, 92.5):
        p.append(f'<rect x="{X(px):.1f}" y="{Z(78.0):.1f}" width="{3.5 * s:.1f}" height="{78.0 * s:.1f}" fill="#5c4023" stroke="#c7a15c" stroke-width="0.9"/>')
    # Upper shelf plywood cap
    p.append(f'<rect x="{X(0):.1f}" y="{Z(H_IN):.1f}" width="{W_IN * s:.1f}" height="{0.75 * s:.1f}" fill="#b59160" stroke="#e2c99d" stroke-width="1"/>')
    # Main benchtop plywood
    p.append(f'<rect x="{X(0):.1f}" y="{Z(DECK_H):.1f}" width="{W_IN * s:.1f}" height="{0.75 * s:.1f}" fill="#b59160" stroke="#e2c99d" stroke-width="1"/>')
    # Rails & lower stretcher
    p.append(f'<rect x="{X(0):.1f}" y="{Z(29.25):.1f}" width="{W_IN * s:.1f}" height="{3.5 * s:.1f}" fill="#7c562c" stroke="#c7a15c" stroke-width="0.9"/>')
    p.append(f'<rect x="{X(0):.1f}" y="{Z(7.0):.1f}" width="{W_IN * s:.1f}" height="{3.5 * s:.1f}" fill="#7c562c" stroke="#c7a15c" stroke-width="0.9"/>')
    p.append(f'<rect x="{X(0):.1f}" y="{Z(78.0):.1f}" width="{W_IN * s:.1f}" height="{3.5 * s:.1f}" fill="#7c562c" stroke="#c7a15c" stroke-width="0.9"/>')
    # Spool conduit rods (Row 1 & Row 2 in left bay)
    p.append(f'<line x1="{X(1.75):.1f}" y1="{Z(ROD1_H):.1f}" x2="{X(48.0):.1f}" y2="{Z(ROD1_H):.1f}" stroke="#cbd5e1" stroke-width="3"/>')
    p.append(f'<line x1="{X(1.75):.1f}" y1="{Z(ROD2_H):.1f}" x2="{X(48.0):.1f}" y2="{Z(ROD2_H):.1f}" stroke="#cbd5e1" stroke-width="3"/>')
    # Printer gantry clearance line
    p.append(f'<line x1="{X(0):.1f}" y1="{Z(GANTRY_H):.1f}" x2="{X(W_IN):.1f}" y2="{Z(GANTRY_H):.1f}" stroke="#ff5555" stroke-width="1" stroke-dasharray="5 4"/>')
    p.append(f'<text x="{X(W_IN) + 8:.1f}" y="{Z(H_IN) + 4:.1f}" font-family="monospace" font-size="9.5" fill="#e2c99d">78.75 in</text>')
    p.append(f'<text x="{X(W_IN) + 8:.1f}" y="{Z(ROD2_H) + 3:.1f}" font-family="monospace" font-size="9.5" fill="#cbd5e1">Rod 2: 71.0</text>')
    p.append(f'<text x="{X(W_IN) + 8:.1f}" y="{Z(ROD1_H) + 3:.1f}" font-family="monospace" font-size="9.5" fill="#cbd5e1">Rod 1: 63.5</text>')
    p.append(f'<text x="{X(W_IN) + 8:.1f}" y="{Z(GANTRY_H) + 3:.1f}" font-family="monospace" font-size="9.5" fill="#ff5555">Gantry: 59.5</text>')
    p.append(f'<text x="{X(W_IN) + 8:.1f}" y="{Z(DECK_H) + 4:.1f}" font-family="monospace" font-size="9.5" fill="#e2c99d">Deck: 30.0</text>')
    p.append(f'<text x="{X(W_IN * 0.5):.1f}" y="{oy + 18:.1f}" font-family="monospace" font-size="10" fill="#ddd" text-anchor="middle">96.0 in wide (3 bents, short-ways 3.5x1.5 posts)</text>')
    return "\n    ".join(p)


def side_section(ox, oy, s):
    p = []
    def Y(y):
        return ox + y * s

    def Z(z):
        return oy - z * s

    # Rear post (Y=27..28.5), Front leg (Y=1.5..3.0)
    p.append(f'<rect x="{Y(27.0):.1f}" y="{Z(78.0):.1f}" width="{1.5 * s:.1f}" height="{78.0 * s:.1f}" fill="#5c4023" stroke="#c7a15c" stroke-width="0.9"/>')
    p.append(f'<rect x="{Y(1.5):.1f}" y="{Z(25.75):.1f}" width="{1.5 * s:.1f}" height="{25.75 * s:.1f}" fill="#5c4023" stroke="#c7a15c" stroke-width="0.9"/>')
    # Main deck & upper shelf plywood
    p.append(f'<rect x="{Y(0):.1f}" y="{Z(DECK_H):.1f}" width="{D_IN * s:.1f}" height="{0.75 * s:.1f}" fill="#b59160" stroke="#e2c99d" stroke-width="1"/>')
    p.append(f'<rect x="{Y(12.0):.1f}" y="{Z(H_IN):.1f}" width="{UPPER_D * s:.1f}" height="{0.75 * s:.1f}" fill="#b59160" stroke="#e2c99d" stroke-width="1"/>')
    # Upper cantilever + main stringer + bottom slat deck
    p.append(f'<rect x="{Y(13.5):.1f}" y="{Z(78.0):.1f}" width="{13.5 * s:.1f}" height="{3.5 * s:.1f}" fill="#7c562c" stroke="#c7a15c" stroke-width="0.8"/>')
    p.append(f'<rect x="{Y(1.5):.1f}" y="{Z(29.25):.1f}" width="{25.5 * s:.1f}" height="{3.5 * s:.1f}" fill="#7c562c" stroke="#c7a15c" stroke-width="0.8"/>')
    p.append(f'<rect x="{Y(3.0):.1f}" y="{Z(7.0):.1f}" width="{24.0 * s:.1f}" height="{3.5 * s:.1f}" fill="#7c562c" stroke="#c7a15c" stroke-width="0.8"/>')
    # Conduit rods at Y=21
    for rz in (ROD1_H, ROD2_H):
        p.append(f'<circle cx="{Y(21.0):.1f}" cy="{Z(rz):.1f}" r="{1.1 * s:.1f}" fill="#cbd5e1"/>')
    p.append(f'<text x="{Y(15):.1f}" y="{oy + 18:.1f}" font-family="monospace" font-size="10" fill="#ddd" text-anchor="middle">30.0 in deep | 18.0 upper</text>')
    p.append(f'<text x="{Y(15):.1f}" y="{oy + 32:.1f}" font-family="monospace" font-size="9.5" fill="#4fd1c5" text-anchor="middle">Zero-collision Y partitions</text>')
    return "\n    ".join(p)


def plywood_rip_plan(ox, oy, s):
    p = []
    # 96 x 48 in sheet zero-waste rip
    p.append(f'<rect x="{ox:.1f}" y="{oy:.1f}" width="{96 * s:.1f}" height="{48 * s:.1f}" fill="#171b24" stroke="#666" stroke-width="1"/>')
    p.append(f'<rect x="{ox:.1f}" y="{oy:.1f}" width="{96 * s:.1f}" height="{30 * s:.1f}" fill="#5c4023" fill-opacity="0.7" stroke="#e2c99d" stroke-width="1.2"/>')
    p.append(f'<rect x="{ox:.1f}" y="{oy + 30.125 * s:.1f}" width="{96 * s:.1f}" height="{17.875 * s:.1f}" fill="#7c562c" fill-opacity="0.7" stroke="#c7a15c" stroke-width="1.2"/>')
    p.append(f'<text x="{ox + 48 * s:.1f}" y="{oy + 17 * s:.1f}" font-family="monospace" font-size="10.5" fill="#fff" text-anchor="middle">Main Deck: 30.0 x 96.0 in (3/4 birch ply)</text>')
    p.append(f'<text x="{ox + 48 * s:.1f}" y="{oy + 41 * s:.1f}" font-family="monospace" font-size="10" fill="#e2c99d" text-anchor="middle">Upper Shelf: 17.875 x 96.0 in (zero waste)</text>')
    p.append(f'<text x="{ox + 96 * s + 16:.1f}" y="{oy + 18:.1f}" font-family="monospace" font-size="10" fill="#ddd">17x 2x4 SPF</text>')
    p.append(f'<text x="{ox + 96 * s + 16:.1f}" y="{oy + 35:.1f}" font-family="monospace" font-size="10" fill="#ddd">1x 4x8 sheet</text>')
    p.append(f'<text x="{ox + 96 * s + 16:.1f}" y="{oy + 52:.1f}" font-family="monospace" font-size="10" fill="#cbd5e1">3/4 EMT rods</text>')
    return "\n    ".join(p)


def write_svg(path):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="700" height="690" viewBox="0 0 700 690">
  <rect width="700" height="690" fill="#0a0a0c"/>
  <text x="24" y="32" font-family="monospace" font-size="15" fill="#fff">FRONT ELEVATION (96 x 78.75 in)</text>
    {front_elevation(34, 326, 3.3)}
  <text x="468" y="32" font-family="monospace" font-size="15" fill="#fff">SIDE SECTION</text>
    {side_section(508, 326, 3.3)}
  <text x="24" y="408" font-family="monospace" font-size="15" fill="#fff">ZERO-WASTE 4x8 PLYWOOD RIP PLAN (3/4 in Baltic Birch)</text>
    {plywood_rip_plan(34, 428, 4.9)}
</svg>
'''
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"[preview] wrote {path}")


if __name__ == "__main__":
    write_svg(os.path.join(HERE, "preview.svg"))
