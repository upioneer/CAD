#!/usr/bin/env python3
"""
Polk Audio CS10 v4 Luxury Home Edition dark orthographic schematic:
illustrates the 2-piece waist-split zero-support printing architecture,
internal 8.0 mm LED wire conduit, top & bottom 11.2 x 5.0 mm lay-in LED
coves, separate satin brass ducktail lip, and 4-edition mass comparison.
"""

import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
METRICS_PATH = os.path.join(HERE, "exports", "v4_metrics.json")


def _dim(x1, y1, x2, y2, lbl, col="#4fd1c5", off=(0, -5), sz=9.5, anchor="middle"):
    mx, my = 0.5 * (x1 + x2) + off[0], 0.5 * (y1 + y2) + off[1]
    return "\n    ".join([
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="1" stroke-dasharray="3 2"/>',
        f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="2.1" fill="{col}"/>',
        f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="2.1" fill="{col}"/>',
        f'<text x="{mx:.1f}" y="{my:.1f}" font-family="monospace" font-size="{sz}" fill="{col}" text-anchor="{anchor}">{lbl}</text>',
    ])


def build_svg(m):
    p = m["parameters"]
    lay = m["layout"]
    ex = m["exports"]
    ped_g = ex["lower_left"]["mass_printed_petg_g"] + ex["upper"]["mass_printed_petg_g"] + ex["rear_lip"]["mass_printed_petg_g"]

    W, H = 960, 740
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<rect width="100%" height="100%" fill="#0a0a0c"/>',
        f'<rect x="14" y="14" width="{W-28}" height="{H-28}" fill="none" stroke="#222a38" stroke-width="1.2"/>',
        '<text x="34" y="46" font-family="monospace" font-size="16" font-weight="bold" fill="#edf2f7">POLK AUDIO CS10 v4  //  LUXURY 2-PIECE + LAY-IN LEDs</text>',
        f'<text x="34" y="66" font-family="monospace" font-size="10.8" fill="#4fd1c5">WAIST SPLIT Z={p["waist_split_z_mm"]:.0f}mm | LED COVES {p["led_channel_width_mm"]:.1f}x{p["led_channel_depth_mm"]:.1f}mm | WIRE BORE {p["wire_bore_dia_mm"]:.1f}mm | {m["subd"]["subd_quads"]:,} SUBD QUADS</text>',
        '<line x1="28" y1="78" x2="932" y2="78" stroke="#1f2836" stroke-width="1"/>',
    ]

    # VIEW A: SIDE SECTION DIAGRAM (Split + Internal Wire Conduit + LED Coves)
    s1 = 0.88
    ox1, oy1 = 102.0, 526.0
    tx = lambda y: ox1 + y * s1
    ty = lambda z: oy1 - z * s1

    parts.append(f'<line x1="{tx(-30):.1f}" y1="{ty(0):.1f}" x2="{tx(306):.1f}" y2="{ty(0):.1f}" stroke="#4a5568" stroke-width="1.3"/>')
    # Ghosted CS10
    spk = [
        (0.0, p["stand_height_mm"]),
        (p["speaker_depth_mm"] * lay["tc_y"], p["stand_height_mm"] + p["speaker_depth_mm"] * lay["tc_z"]),
        (p["speaker_depth_mm"] * lay["tc_y"] + p["speaker_height_mm"] * lay["nc_y"], p["stand_height_mm"] + p["speaker_depth_mm"] * lay["tc_z"] + p["speaker_height_mm"] * lay["nc_z"]),
        (p["speaker_height_mm"] * lay["nc_y"], p["stand_height_mm"] + p["speaker_height_mm"] * lay["nc_z"]),
    ]
    parts.append(f'<polygon points="{" ".join(f"{tx(y):.1f},{ty(z):.1f}" for y,z in spk)}" fill="#c77d50" fill-opacity="0.08" stroke="#c77d50" stroke-width="1.1" stroke-dasharray="6 4"/>')
    parts.append(f'<text x="{tx(120):.1f}" y="{ty(390):.1f}" font-family="monospace" font-size="9.5" fill="#c77d50" text-anchor="middle">POLK CS10 (16 lbs)</text>')

    # Lower plinth stylized architectural silhouette
    low_d = f"M{tx(4):.1f},{ty(0):.1f} L{tx(274):.1f},{ty(0):.1f} Q{tx(282):.1f},{ty(18):.1f} {tx(248):.1f},{ty(55):.1f} Q{tx(198):.1f},{ty(106):.1f} {tx(158):.1f},{ty(144):.1f} L{tx(106):.1f},{ty(144):.1f} Q{tx(66):.1f},{ty(106):.1f} {tx(20):.1f},{ty(54):.1f} Q{tx(-4):.1f},{ty(18):.1f} {tx(4):.1f},{ty(0):.1f} Z"
    parts.append(f'<path d="{low_d}" fill="#1a212d" stroke="#63b3ed" stroke-width="1.4"/>')
    low_hole = f"M{tx(34):.1f},{ty(16):.1f} L{tx(242):.1f},{ty(16):.1f} Q{tx(218):.1f},{ty(66):.1f} {tx(132):.1f},{ty(118):.1f} Q{tx(48):.1f},{ty(66):.1f} {tx(34):.1f},{ty(16):.1f} Z"
    parts.append(f'<path d="{low_hole}" fill="#0a0a0c" stroke="#4fd1c5" stroke-width="1.0" stroke-opacity="0.7"/>')

    # Upper wing cradle silhouette
    up_d = f"M{tx(106):.1f},{ty(146):.1f} L{tx(158):.1f},{ty(146):.1f} Q{tx(186):.1f},{ty(184):.1f} {tx(246):.1f},{ty(233):.1f} L{tx(0):.1f},{ty(292.1):.1f} Q{tx(62):.1f},{ty(192):.1f} {tx(106):.1f},{ty(146):.1f} Z"
    parts.append(f'<path d="{up_d}" fill="#1a212d" stroke="#90cdf4" stroke-width="1.4"/>')
    # Separate brass rear lip highlight
    parts.append(f'<rect x="{tx(241):.1f}" y="{ty(240):.1f}" width="11" height="14" rx="3" fill="#d4a45a" stroke="#f6e05e" stroke-width="1"/>')
    parts.append(f'<text x="{tx(260):.1f}" y="{ty(234):.1f}" font-family="monospace" font-size="9" fill="#d4a45a">BRASS LIP</text>')

    # Waist split line & mortise/tenon indicator
    parts.append(f'<line x1="{tx(72):.1f}" y1="{ty(144):.1f}" x2="{tx(198):.1f}" y2="{ty(144):.1f}" stroke="#ff5fa2" stroke-width="1.1" stroke-dasharray="5 3"/>')
    parts.append(f'<text x="{tx(206):.1f}" y="{ty(144)+3:.1f}" font-family="monospace" font-size="8.8" fill="#ff5fa2">SPLIT Z=144</text>')
    parts.append(f'<rect x="{tx(120):.1f}" y="{ty(144):.1f}" width="{24*s1:.1f}" height="{20*s1:.1f}" fill="#121721" stroke="#f6ad55" stroke-width="1.1"/>')

    # Internal continuous wire conduit path (Bottom Cove -> Rear Arch -> Waist -> Top Cove)
    wire_pts = f"{tx(236):.1f},{ty(12):.1f} {tx(198):.1f},{ty(68):.1f} {tx(132):.1f},{ty(124):.1f} {tx(132):.1f},{ty(250):.1f}"
    parts.append(f'<polyline points="{wire_pts}" fill="none" stroke="#f6ad55" stroke-width="3.2" stroke-dasharray="5 3"/>')
    parts.append(f'<rect x="{tx(48):.1f}" y="{ty(14):.1f}" width="{180*s1:.1f}" height="6" fill="#f6ad55" fill-opacity="0.82"/>')
    parts.append(f'<text x="{tx(138):.1f}" y="{ty(24):.1f}" font-family="monospace" font-size="8.2" fill="#f6ad55" text-anchor="middle">BOTTOM LED COVE 11.2x5mm</text>')
    parts.append(f'<text x="{tx(116):.1f}" y="{ty(224):.1f}" font-family="monospace" font-size="8.2" fill="#f6ad55" text-anchor="end">TOP LED COVE</text>')
    parts.append(f'<text x="{tx(218):.1f}" y="{ty(84):.1f}" font-family="monospace" font-size="8.2" fill="#f6ad55">WIRE BORE</text>')
    parts.append(f'<text x="{tx(256):.1f}" y="{ty(6):.1f}" font-family="monospace" font-size="8" fill="#68d391">ESP32 EXIT</text>')

    parts.append(_dim(tx(-24), ty(0), tx(-24), ty(p["stand_height_mm"]), f'{p["stand_height_mm"]:.1f}', "#63b3ed", (-26, 4), 9.5, "end"))
    parts.append(_dim(tx(lay["y_toe"]), ty(-28), tx(lay["y_heel"]), ty(-28), f'BASE {p["base_depth_mm"]:.0f}mm (CG BALANCED 22.9°)', "#68d391", (0, 15), 9.2))
    parts.append(f'<text x="{tx(138):.1f}" y="{ty(-58):.1f}" font-family="monospace" font-size="11" font-weight="bold" fill="#e2e8f0" text-anchor="middle">A. 2-PIECE SECTION &amp; LED WIRE CONDUIT</text>')

    # VIEW B: ZERO-SUPPORT PRINT BED LAYOUT (Top Right)
    bx, by = 500, 102
    parts.append(f'<rect x="{bx}" y="{by}" width="415" height="340" fill="#10141c" stroke="#222c3c" stroke-width="1.1"/>')
    parts.append(f'<text x="{bx+14}" y="{by+22}" font-family="monospace" font-size="10.8" font-weight="bold" fill="#e2e8f0">B. NEPTUNE 3 MAX ZERO-SUPPORT PRINT ORIENTATION</text>')
    # Lower base-down card
    parts.append(f'<rect x="{bx+20}" y="{by+44}" width="176" height="128" fill="#151b26" stroke="#63b3ed" stroke-width="1.1"/>')
    parts.append(f'<text x="{bx+108}" y="{by+66}" font-family="monospace" font-size="9.5" font-weight="bold" fill="#63b3ed" text-anchor="middle">LOWER PLINTH</text>')
    parts.append(f'<text x="{bx+108}" y="{by+84}" font-family="monospace" font-size="8.6" fill="#cbd5e1" text-anchor="middle">Print: BASE-DOWN</text>')
    parts.append(f'<text x="{bx+108}" y="{by+102}" font-family="monospace" font-size="8.6" fill="#cbd5e1" text-anchor="middle">Bed: {ex["lower_left"]["bed_contact_cm2"]:.1f} cm2</text>')
    parts.append(f'<text x="{bx+108}" y="{by+120}" font-family="monospace" font-size="8.6" fill="#f6ad55" text-anchor="middle">Bottom LED Cove: FACE UP</text>')
    parts.append(f'<text x="{bx+108}" y="{by+140}" font-family="monospace" font-size="8.8" fill="#68d391" text-anchor="middle">~{ex["lower_left"]["mass_printed_petg_g"]:.0f}g PETG</text>')
    # Upper cradle-down card
    parts.append(f'<rect x="{bx+216}" y="{by+44}" width="176" height="128" fill="#151b26" stroke="#90cdf4" stroke-width="1.1"/>')
    parts.append(f'<text x="{bx+304}" y="{by+66}" font-family="monospace" font-size="9.5" font-weight="bold" fill="#90cdf4" text-anchor="middle">UPPER CRADLE</text>')
    parts.append(f'<text x="{bx+304}" y="{by+84}" font-family="monospace" font-size="8.6" fill="#cbd5e1" text-anchor="middle">Print: CRADLE-FACE-DOWN</text>')
    parts.append(f'<text x="{bx+304}" y="{by+102}" font-family="monospace" font-size="8.6" fill="#cbd5e1" text-anchor="middle">Bed: {ex["upper"]["bed_contact_cm2"]:.1f} cm2</text>')
    parts.append(f'<text x="{bx+304}" y="{by+120}" font-family="monospace" font-size="8.6" fill="#f6ad55" text-anchor="middle">Top LED Cove: FACE UP</text>')
    parts.append(f'<text x="{bx+304}" y="{by+140}" font-family="monospace" font-size="8.8" fill="#68d391" text-anchor="middle">~{ex["upper"]["mass_printed_petg_g"]:.0f}g PETG</text>')
    # Companion flat parts
    parts.append(f'<rect x="{bx+20}" y="{by+192}" width="372" height="128" fill="#151b26" stroke="#d4a45a" stroke-width="1.1"/>')
    parts.append(f'<text x="{bx+206}" y="{by+216}" font-family="monospace" font-size="9.5" font-weight="bold" fill="#d4a45a" text-anchor="middle">FLAT TWO-TONE ACCENT &amp; DIFFUSER PARTS (0.00 cm2 OV)</text>')
    parts.append(f'<text x="{bx+206}" y="{by+242}" font-family="monospace" font-size="8.8" fill="#cbd5e1" text-anchor="middle">Rear Ducktail Lip x2: 16.3 cm2 bed | 0.00 cm2 ov | ~10.8g</text>')
    parts.append(f'<text x="{bx+206}" y="{by+264}" font-family="monospace" font-size="8.8" fill="#cbd5e1" text-anchor="middle">Anti-Splay Tie Bar x2: 32.5 cm2 bed | 0.00 cm2 ov | ~28.2g</text>')
    parts.append(f'<text x="{bx+206}" y="{by+286}" font-family="monospace" font-size="8.8" fill="#f6ad55" text-anchor="middle">Frosted LED Diffuser x4: 16.8 cm2 bed | 0.00 cm2 ov | ~2.1g</text>')

    # VIEW C: 4-EDITION MASS COMPARISON (Bottom Right)
    cx, cy = 500, 472
    parts.append(f'<rect x="{cx}" y="{cy}" width="415" height="218" fill="#10141c" stroke="#222c3c" stroke-width="1.1"/>')
    parts.append(f'<text x="{cx+14}" y="{cy+24}" font-family="monospace" font-size="10.8" font-weight="bold" fill="#e2e8f0">C. ALL 4 EDITIONS PRESERVED (PETG / PEDESTAL)</text>')
    bars = [
        ("v1 Heavy Rib", 1375.0, "#64748b", "2.5D solid"),
        ("v2 SDF Exo", 367.0, "#a0aec0", "voxel"),
        ("v3 SubD Art", 387.0, "#63b3ed", "1-pc C2"),
        ("v4 Luxury LED", ped_g, "#d4a45a", "2-pc + LED"),
    ]
    for i, (nm, g, col, tag) in enumerate(bars):
        ry = cy + 48 + i * 38
        bw_bar = max(32.0, 195.0 * (g / 1375.0))
        parts.append(f'<text x="{cx+14}" y="{ry+14}" font-family="monospace" font-size="9.2" fill="#cbd5e1">{nm}</text>')
        parts.append(f'<rect x="{cx+118}" y="{ry}" width="{bw_bar:.1f}" height="20" fill="{col}" fill-opacity="0.78" stroke="{col}" stroke-width="1"/>')
        parts.append(f'<text x="{cx+126+bw_bar:.1f}" y="{ry+14}" font-family="monospace" font-size="9" fill="{col}">~{g:.0f}g ({tag})</text>')
    parts.append(f'<text x="{cx+14}" y="{cy+206}" font-family="monospace" font-size="9" fill="#68d391">v4 full pair + accents + diffusers ~1040g (minimal supports!)</text>')

    # Footer box
    parts.append(f'<rect x="34" y="{H-110}" width="445" height="68" fill="#10141c" stroke="#222c3c" stroke-width="1.1"/>')
    parts.append(f'<text x="48" y="{H-88}" font-family="monospace" font-size="10.2" font-weight="bold" fill="#4fd1c5">LED SPEC: 10mm WS2812B / SK6812 / COB (POST-PRINT LAY-IN)</text>')
    parts.append(f'<text x="48" y="{H-70}" font-family="monospace" font-size="9.2" fill="#cbd5e1">Coves face UP when printing | Glare-shielded indirect glow</text>')
    parts.append(f'<text x="48" y="{H-54}" font-family="monospace" font-size="9.2" fill="#cbd5e1">Open rear port span: {lay["clear_span_mm"]:.1f} mm | Zero collisions</text>')
    parts.append('</svg>')
    return "\n".join(parts)


def main():
    with open(METRICS_PATH, "r", encoding="utf-8") as fh:
        m = json.load(fh)
    out = os.path.join(HERE, "preview.svg")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(build_svg(m))
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
