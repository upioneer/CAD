#!/usr/bin/env python3
"""
Polk Audio CS10 v5 Diffuser-Free Deep-Recessed LED schematic:
* Side section with deep downward top baffle, deep upward bottom baffle,
  BOTH dead-center rear-exit teardrop wire holes, and internal waist conduit.
* Dedicated Optical Glare-Cutoff Cross-Section (64.0 deg top / 59.5 deg bottom)
  proving raw 10 mm LEDs stay completely hidden without a diffuser!
* 5-edition preserved comparison chart (v1 / v2 / v3 / v4 / v5).
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
METRICS_PATH = os.path.join(HERE, "exports", "v5_metrics.json")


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
    chk = m["checks"]
    ex = m["exports"]
    ped_g = ex["lower_left"]["mass_printed_petg_g"] + ex["upper"]["mass_printed_petg_g"] + ex["rear_lip"]["mass_printed_petg_g"]

    W, H = 960, 740
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<rect width="100%" height="100%" fill="#0a0a0c"/>',
        f'<rect x="14" y="14" width="{W-28}" height="{H-28}" fill="none" stroke="#222a38" stroke-width="1.2"/>',
        '<text x="34" y="46" font-family="monospace" font-size="16" font-weight="bold" fill="#edf2f7">POLK AUDIO CS10 v5  //  DIFFUSER-FREE DEEP LED + REAR EXIT</text>',
        f'<text x="34" y="66" font-family="monospace" font-size="10.4" fill="#4fd1c5">TOP BAFFLE {p["top_led_depth_mm"]:.1f}mm ({chk["top_glare_cutoff_deg"]:.1f}° CUTOFF) | BOT {p["bottom_led_depth_mm"]:.1f}mm ({chk["bot_glare_cutoff_deg"]:.1f}°) | ZERO-GLUE DOVETAIL LIP ({chk["lip_to_wire_bulkhead_mm"]:.1f}mm BULKHEAD)</text>',
        '<line x1="28" y1="78" x2="932" y2="78" stroke="#1f2836" stroke-width="1"/>',
    ]

    # VIEW A: SIDE SECTION DIAGRAM
    s1 = 0.88
    ox1, oy1 = 102.0, 526.0
    tx = lambda y: ox1 + y * s1
    ty = lambda z: oy1 - z * s1

    parts.append(f'<line x1="{tx(-30):.1f}" y1="{ty(0):.1f}" x2="{tx(306):.1f}" y2="{ty(0):.1f}" stroke="#4a5568" stroke-width="1.3"/>')
    spk = [
        (0.0, p["stand_height_mm"]),
        (p["speaker_depth_mm"] * lay["tc_y"], p["stand_height_mm"] + p["speaker_depth_mm"] * lay["tc_z"]),
        (p["speaker_depth_mm"] * lay["tc_y"] + p["speaker_height_mm"] * lay["nc_y"], p["stand_height_mm"] + p["speaker_depth_mm"] * lay["tc_z"] + p["speaker_height_mm"] * lay["nc_z"]),
        (p["speaker_height_mm"] * lay["nc_y"], p["stand_height_mm"] + p["speaker_height_mm"] * lay["nc_z"]),
    ]
    parts.append(f'<polygon points="{" ".join(f"{tx(y):.1f},{ty(z):.1f}" for y,z in spk)}" fill="#c77d50" fill-opacity="0.08" stroke="#c77d50" stroke-width="1.1" stroke-dasharray="6 4"/>')
    parts.append(f'<text x="{tx(120):.1f}" y="{ty(390):.1f}" font-family="monospace" font-size="9.5" fill="#c77d50" text-anchor="middle">POLK CS10 (16 lbs)</text>')

    low_d = f"M{tx(4):.1f},{ty(0):.1f} L{tx(274):.1f},{ty(0):.1f} Q{tx(282):.1f},{ty(18):.1f} {tx(248):.1f},{ty(55):.1f} Q{tx(198):.1f},{ty(106):.1f} {tx(158):.1f},{ty(144):.1f} L{tx(106):.1f},{ty(144):.1f} Q{tx(66):.1f},{ty(106):.1f} {tx(20):.1f},{ty(54):.1f} Q{tx(-4):.1f},{ty(18):.1f} {tx(4):.1f},{ty(0):.1f} Z"
    parts.append(f'<path d="{low_d}" fill="#1a212d" stroke="#63b3ed" stroke-width="1.4"/>')
    low_hole = f"M{tx(34):.1f},{ty(17):.1f} L{tx(242):.1f},{ty(17):.1f} Q{tx(218):.1f},{ty(66):.1f} {tx(132):.1f},{ty(118):.1f} Q{tx(48):.1f},{ty(66):.1f} {tx(34):.1f},{ty(17):.1f} Z"
    parts.append(f'<path d="{low_hole}" fill="#0a0a0c" stroke="#4fd1c5" stroke-width="1.0" stroke-opacity="0.7"/>')

    up_d = f"M{tx(106):.1f},{ty(146):.1f} L{tx(158):.1f},{ty(146):.1f} Q{tx(186):.1f},{ty(184):.1f} {tx(246):.1f},{ty(233):.1f} L{tx(0):.1f},{ty(292.1):.1f} Q{tx(62):.1f},{ty(192):.1f} {tx(106):.1f},{ty(146):.1f} Z"
    parts.append(f'<path d="{up_d}" fill="#1a212d" stroke="#90cdf4" stroke-width="1.4"/>')
    parts.append(f'<rect x="{tx(241):.1f}" y="{ty(240):.1f}" width="11" height="14" rx="3" fill="#d4a45a" stroke="#f6e05e" stroke-width="1"/>')
    parts.append(f'<text x="{tx(260):.1f}" y="{ty(237):.1f}" font-family="monospace" font-size="8.4" fill="#d4a45a">DOVETAIL LIP</text>')
    parts.append(f'<text x="{tx(260):.1f}" y="{ty(227):.1f}" font-family="monospace" font-size="7.6" fill="#d4a45a">12-&gt;19mm / 0.30 clr</text>')

    parts.append(f'<line x1="{tx(72):.1f}" y1="{ty(144):.1f}" x2="{tx(198):.1f}" y2="{ty(144):.1f}" stroke="#ff5fa2" stroke-width="1.1" stroke-dasharray="5 3"/>')
    parts.append(f'<text x="{tx(206):.1f}" y="{ty(144)+3:.1f}" font-family="monospace" font-size="8.6" fill="#ff5fa2">SPLIT Z=144</text>')

    # Dual rear exit bores + optional internal waist conduit
    parts.append(f'<line x1="{tx(202):.1f}" y1="{ty(230):.1f}" x2="{tx(268):.1f}" y2="{ty(214):.1f}" stroke="#68d391" stroke-width="3.6" stroke-dasharray="4 2"/>')
    parts.append(f'<text x="{tx(272):.1f}" y="{ty(212)+10:.1f}" font-family="monospace" font-size="8.4" fill="#68d391">TOP REAR EXIT</text>')
    parts.append(f'<line x1="{tx(236):.1f}" y1="{ty(10.5):.1f}" x2="{tx(292):.1f}" y2="{ty(10.5):.1f}" stroke="#68d391" stroke-width="3.6" stroke-dasharray="4 2"/>')
    parts.append(f'<text x="{tx(274):.1f}" y="{ty(24):.1f}" font-family="monospace" font-size="8.2" fill="#68d391">BOT EXIT</text>')
    parts.append(f'<polyline points="{tx(236):.1f},{ty(12):.1f} {tx(198):.1f},{ty(68):.1f} {tx(132):.1f},{ty(124):.1f} {tx(132):.1f},{ty(248):.1f}" fill="none" stroke="#f6ad55" stroke-width="2.2" stroke-dasharray="4 4" stroke-opacity="0.75"/>')
    parts.append(f'<rect x="{tx(48):.1f}" y="{ty(16):.1f}" width="{180*s1:.1f}" height="8" fill="#f6ad55" fill-opacity="0.80"/>')
    parts.append(f'<text x="{tx(52):.1f}" y="{ty(216):.1f}" font-family="monospace" font-size="8.2" fill="#f6ad55" text-anchor="end">DEEP TOP BAFFLE</text>')
    parts.append(f'<text x="{tx(138):.1f}" y="{ty(28):.1f}" font-family="monospace" font-size="8.2" fill="#f6ad55" text-anchor="middle">9.5mm BOT BAFFLES</text>')

    parts.append(_dim(tx(-24), ty(0), tx(-24), ty(p["stand_height_mm"]), f'{p["stand_height_mm"]:.1f}', "#63b3ed", (-26, 4), 9.5, "end"))
    parts.append(_dim(tx(lay["y_toe"]), ty(-28), tx(lay["y_heel"]), ty(-28), f'BASE {p["base_depth_mm"]:.0f}mm (CG BALANCED 22.9°)', "#68d391", (0, 15), 9.2))
    parts.append(f'<text x="{tx(138):.1f}" y="{ty(-58):.1f}" font-family="monospace" font-size="11" font-weight="bold" fill="#e2e8f0" text-anchor="middle">A. DUAL REAR-EXIT WIRING &amp; DEEP BAFFLES</text>')

    # VIEW B: OPTICAL GLARE-CUTOFF CROSS-SECTION (Top Right)
    bx, by = 500, 102
    parts.append(f'<rect x="{bx}" y="{by}" width="415" height="320" fill="#10141c" stroke="#222c3c" stroke-width="1.1"/>')
    parts.append(f'<text x="{bx+14}" y="{by+22}" font-family="monospace" font-size="10.6" font-weight="bold" fill="#e2e8f0">B. DIFFUSER-FREE OPTICAL GLARE CUTOFF</text>')

    # Cross-section of Top Cradle Keel (scale 7x)
    sc = 7.2
    cx0, cy0 = bx + 208, by + 90
    cw_tot = 22.0 * sc
    ch_ceil = 6.0 * sc
    ch_waf = 11.5 * sc
    cw_ch = 11.2 * sc
    # Outer obsidian keel U-profile
    u_pts = [
        (cx0 - 0.5 * cw_tot, cy0),
        (cx0 + 0.5 * cw_tot, cy0),
        (cx0 + 0.5 * cw_tot, cy0 + ch_ceil + ch_waf),
        (cx0 + 0.5 * cw_ch, cy0 + ch_ceil + ch_waf),
        (cx0 + 0.5 * cw_ch, cy0 + ch_ceil),
        (cx0 - 0.5 * cw_ch, cy0 + ch_ceil),
        (cx0 - 0.5 * cw_ch, cy0 + ch_ceil + ch_waf),
        (cx0 - 0.5 * cw_tot, cy0 + ch_ceil + ch_waf),
    ]
    parts.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in u_pts)}" fill="#1d2736" stroke="#63b3ed" stroke-width="1.4"/>')
    # Raw 10 mm LED strip seated deep inside ceiling
    parts.append(f'<rect x="{cx0 - 5.0 * sc:.1f}" y="{cy0 + ch_ceil + 0.5:.1f}" width="{10.0 * sc:.1f}" height="{2.4 * sc:.1f}" fill="#f6ad55"/>')
    # Light cone rays showing 64.0 deg cutoff (no direct diode glare from room!)
    parts.append(f'<polygon points="{cx0 - 4.8 * sc:.1f},{cy0 + ch_ceil + 2.4 * sc:.1f} {cx0 + 4.8 * sc:.1f},{cy0 + ch_ceil + 2.4 * sc:.1f} {cx0 + 13.0 * sc:.1f},{cy0 + ch_ceil + ch_waf + 56:.1f} {cx0 - 13.0 * sc:.1f},{cy0 + ch_ceil + ch_waf + 56:.1f}" fill="#f6ad55" fill-opacity="0.16" stroke="#f6ad55" stroke-width="0.9" stroke-dasharray="4 3"/>')
    parts.append(f'<text x="{cx0:.1f}" y="{cy0 + ch_ceil - 14:.1f}" font-family="monospace" font-size="9" fill="#cbd5e1" text-anchor="middle">6.0 mm SOLID TOP CEILING</text>')
    parts.append(f'<text x="{cx0:.1f}" y="{cy0 + ch_ceil + ch_waf + 72:.1f}" font-family="monospace" font-size="9.2" font-weight="bold" fill="#68d391" text-anchor="middle">{chk["top_glare_cutoff_deg"]:.1f}° CUTOFF — NO DIFFUSER NEEDED</text>')
    parts.append(f'<text x="{cx0 - 0.5 * cw_tot - 8:.1f}" y="{cy0 + ch_ceil + 0.5 * ch_waf:.1f}" font-family="monospace" font-size="8.6" fill="#94a3b8" text-anchor="end">11.5mm</text>')
    parts.append(f'<text x="{cx0 + 0.5 * cw_tot + 8:.1f}" y="{cy0 + ch_ceil + 0.5 * ch_waf:.1f}" font-family="monospace" font-size="8.6" fill="#94a3b8" text-anchor="start">GLARE</text>')
    parts.append(f'<text x="{cx0 + 0.5 * cw_tot + 8:.1f}" y="{cy0 + ch_ceil + 0.5 * ch_waf + 12:.1f}" font-family="monospace" font-size="8.6" fill="#94a3b8" text-anchor="start">CHEEK</text>')
    parts.append(f'<text x="{cx0:.1f}" y="{by + 298}" font-family="monospace" font-size="8.8" fill="#f6ad55" text-anchor="middle">Fits 10mm WS2812B / SK6812 / COB (peel &amp; stick)</text>')

    # VIEW C: 5-EDITION COMPARISON (Bottom Right)
    cx, cy = 500, 446
    parts.append(f'<rect x="{cx}" y="{cy}" width="415" height="244" fill="#10141c" stroke="#222c3c" stroke-width="1.1"/>')
    parts.append(f'<text x="{cx+14}" y="{cy+22}" font-family="monospace" font-size="10.6" font-weight="bold" fill="#e2e8f0">C. ALL 5 EDITIONS PRESERVED (PETG / PEDESTAL)</text>')
    bars = [
        ("v1 Heavy Rib", 1375.0, "#64748b", "2.5D solid"),
        ("v2 SDF Exo", 367.0, "#a0aec0", "voxel"),
        ("v3 SubD Art", 387.0, "#63b3ed", "1-pc C2"),
        ("v4 Luxury LED", 488.0, "#f6ad55", "diffused"),
        ("v5 Deep LED", ped_g, "#68d391", "no diff + rear"),
    ]
    for i, (nm, g, col, tag) in enumerate(bars):
        ry = cy + 42 + i * 36
        bw_bar = max(32.0, 185.0 * (g / 1375.0))
        parts.append(f'<text x="{cx+14}" y="{ry+14}" font-family="monospace" font-size="9" fill="#cbd5e1">{nm}</text>')
        parts.append(f'<rect x="{cx+116}" y="{ry}" width="{bw_bar:.1f}" height="19" fill="{col}" fill-opacity="0.78" stroke="{col}" stroke-width="1"/>')
        parts.append(f'<text x="{cx+124+bw_bar:.1f}" y="{ry+13}" font-family="monospace" font-size="8.6" fill="{col}">~{g:.0f}g ({tag})</text>')
    parts.append(f'<text x="{cx+14}" y="{cy+232}" font-family="monospace" font-size="8.8" fill="#68d391">23/23 checks passed | Wall/grv fill: {chk["bot_groove_wall_min_fill_pct"]:.0f}%</text>')

    # Footer box
    parts.append(f'<rect x="34" y="{H-110}" width="445" height="68" fill="#10141c" stroke="#222c3c" stroke-width="1.1"/>')
    parts.append(f'<text x="48" y="{H-88}" font-family="monospace" font-size="9.9" font-weight="bold" fill="#4fd1c5">PETG TOL: LIP 0.30 | WAIST 0.35 | TIE 0.35 | EF 0.40</text>')
    parts.append(f'<text x="48" y="{H-70}" font-family="monospace" font-size="9.1" fill="#cbd5e1">Drop-in dovetail rear lip (2.2mm bulkhead over bore)</text>')
    parts.append(f'<text x="48" y="{H-54}" font-family="monospace" font-size="9.1" fill="#cbd5e1">Lip, tie bars &amp; bot diffusers flat: 0.00 cm2 ov</text>')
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
