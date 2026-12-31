#!/usr/bin/env python3
"""
Castellar "503" Brick Address Sign dark technical orthographic schematic.

Generates `preview.svg` using real Castellar glyph contours extracted via
`address_sign_503.py` in the repository's `#0a0a0c` dark technical style.
"""

from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import address_sign_503 as gen


def poly_to_d(pts, ox, oy, s):
    if not pts:
        return ""
    coords = [f"{ox + x * s:.2f},{oy - y * s:.2f}" for x, y in pts]
    return "M " + " L ".join(coords) + " Z"


def dim_h(x1, x2, y, label, col="#4ac6b7", tick=5, text_dy=-5):
    cx = 0.5 * (x1 + x2)
    return "\n  ".join([
        f'<line x1="{x1:.1f}" y1="{y - tick:.1f}" x2="{x1:.1f}" y2="{y + tick:.1f}" stroke="{col}" stroke-width="0.9"/>',
        f'<line x1="{x2:.1f}" y1="{y - tick:.1f}" x2="{x2:.1f}" y2="{y + tick:.1f}" stroke="{col}" stroke-width="0.9"/>',
        f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{col}" stroke-width="0.9"/>',
        f'<text x="{cx:.1f}" y="{y + text_dy:.1f}" font-family="monospace" font-size="9.5" fill="{col}" text-anchor="middle">{label}</text>',
    ])


def dim_v(x, y1, y2, label, col="#4ac6b7", tick=5, side="right"):
    cy = 0.5 * (y1 + y2)
    tx = x + 7 if side == "right" else x - 7
    anchor = "start" if side == "right" else "end"
    return "\n  ".join([
        f'<line x1="{x - tick:.1f}" y1="{y1:.1f}" x2="{x + tick:.1f}" y2="{y1:.1f}" stroke="{col}" stroke-width="0.9"/>',
        f'<line x1="{x - tick:.1f}" y1="{y2:.1f}" x2="{x + tick:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="0.9"/>',
        f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="0.9"/>',
        f'<text x="{tx:.1f}" y="{cy + 3.5:.1f}" font-family="monospace" font-size="9.2" fill="{col}" text-anchor="{anchor}">{label}</text>',
    ])


def build_svg() -> str:
    metrics_path = os.path.join(HERE, "exports", "metrics.json")
    metrics = {}
    if os.path.exists(metrics_path):
        with open(metrics_path, "r", encoding="utf-8") as f:
            metrics = json.load(f)

    prof = gen.extract_castellar_profiles(
        gen.DEFAULT_TEXT, gen.DEFAULT_FONT_PATH, gen.DEFAULT_DIGIT_HEIGHT_MM
    )
    all_polys = prof["all_polys_mm"]
    solid_polys = prof["solid_polys_mm"]
    bb = prof["bounds_mm"]  # xmin, ymin, xmax, ymax

    W, H = 900, 680
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        f'<rect width="{W}" height="{H}" fill="#0a0a0c"/>',
        # Outer border & subtle grid header
        f'<rect x="14" y="14" width="{W - 28}" height="{H - 28}" rx="4" fill="none" stroke="#24262e" stroke-width="1"/>',
        '<text x="32" y="42" font-family="monospace" font-size="14" font-weight="bold" fill="#e8eaed">CASTELLAR &quot;503&quot; BRICK ADDRESS SIGN</text>',
        '<text x="32" y="59" font-family="monospace" font-size="9.5" fill="#8b949e">5.0 IN (127.0 MM) DIGITS  |  ELEGOO NEPTUNE 3 MAX (420x420 MM)  |  OUTDOOR PETG  |  0.00 CM2 OVERHANGS</text>',
        '<text x="868" y="42" font-family="monospace" font-size="10" fill="#4ac6b7" text-anchor="end">V1-V4 FAMILY SCHEMATIC</text>',
        '<line x1="28" y1="69" x2="872" y2="69" stroke="#24262e" stroke-width="1"/>',
    ]

    # ── Top Panel: V1 Front Elevation (Real Castellar Contours) ─────────────
    s = 1.38
    ox = 430.0
    bar_h = 24.0
    half_w = 168.0
    tip_taper = 16.0
    oy = 276.0  # Y = 0.0 (top of underline bar)

    out.append('<text x="32" y="92" font-family="monospace" font-size="10" fill="#e0861c">A. FRONT ELEVATION  |  V1 IMPERIAL RELIEF (FLAGSHIP)</text>')

    # Solid Castellar backing silhouette
    solid_path = " ".join(poly_to_d(p, ox, oy, s) for p in solid_polys)
    inline_path = " ".join(poly_to_d(p, ox, oy, s) for p in all_polys)

    # Lance underline bar silhouette
    lance_pts = [
        (-half_w, -bar_h * 0.5),
        (-half_w + tip_taper, 0.0),
        (half_w - tip_taper, 0.0),
        (half_w, -bar_h * 0.5),
        (half_w - tip_taper, -bar_h),
        (-half_w + tip_taper, -bar_h),
    ]
    out.append(f'<path d="{poly_to_d(lance_pts, ox, oy, s)}" fill="#1f2937" stroke="#6d7f96" stroke-width="1.2"/>')
    out.append(f'<path d="{solid_path}" fill="#1f2937" fill-rule="evenodd" stroke="#6d7f96" stroke-width="1.1"/>')
    # Raised twin trim bars
    tw = half_w - tip_taper - 4.0
    for y0, y1 in [(-1.6, -4.4), (-bar_h + 4.4, -bar_h + 1.6)]:
        rect_pts = [(-tw, y0), (tw, y0), (tw, y1), (-tw, y1)]
        out.append(f'<path d="{poly_to_d(rect_pts, ox, oy, s)}" fill="#4ac6b7" fill-opacity="0.25" stroke="#4ac6b7" stroke-width="0.8"/>')
    # Raised inline digits
    out.append(f'<path d="{inline_path}" fill="#4ac6b7" fill-opacity="0.32" stroke="#4ac6b7" stroke-width="0.95" fill-rule="evenodd"/>')

    # Three mounting screw holes + brick module centerlines
    hole_y = -bar_h * 0.5
    hole_xs = [-101.6, 0.0, 101.6]
    for hx in hole_xs:
        cx = ox + hx * s
        cy = oy - hole_y * s
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{9.0 * s:.1f}" fill="#171b22" stroke="#e0861c" stroke-width="1.0"/>')
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{5.2 * s:.1f}" fill="#0a0a0c" stroke="#e0861c" stroke-width="1.1"/>')
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{2.6 * s:.1f}" fill="#0a0a0c" stroke="#ff2fb3" stroke-width="0.9"/>')
        out.append(f'<line x1="{cx:.1f}" y1="{cy - 18:.1f}" x2="{cx:.1f}" y2="{cy + 30:.1f}" stroke="#e0861c" stroke-width="0.6" stroke-dasharray="3 3"/>')

    # Elevation dimensions
    x_left = ox - half_w * s
    x_right = ox + half_w * s
    y_top = oy - bb[3] * s
    y_bar_bot = oy + bar_h * s
    out.append(dim_h(x_left, x_right, y_bar_bot + 30, "336.0 mm (13.23 in)  V1 SPAN", "#4ac6b7", tick=5, text_dy=13))
    out.append(dim_h(ox - 101.6 * s, ox + 101.6 * s, y_bar_bot + 15, "203.2 mm (8.00 in) BRICK MODULE SCREW PITCH", "#e0861c", tick=4, text_dy=-4))
    out.append(dim_v(x_right + 18, y_top, oy + 3.5 * s, "127.0 mm (5.0 in)", "#4ac6b7"))
    out.append(dim_v(x_right + 18, oy, y_bar_bot, "24.0 mm", "#e0861c"))

    # Divider
    out.append('<line x1="28" y1="358" x2="872" y2="358" stroke="#24262e" stroke-width="1"/>')

    # ── Middle Panel: Cross-Section Detail (Screw Boss + Rear V-Groove) ──────
    out.append('<text x="32" y="382" font-family="monospace" font-size="10" fill="#e0861c">B. SECTION A-A  |  REINFORCED TAPCON BOSS, V-GROOVE GLUE TOOTH &amp; PLUG CAP</text>')

    sx = 8.4
    sec_x0 = 236.0
    sec_y_z0 = 496.0  # Z = 0 brick contact face

    def PX(x_mm):
        return sec_x0 + x_mm * sx

    def PZ(z_mm):
        return sec_y_z0 - z_mm * sx

    # Cross-section solid wall with counterbore + through bore + rear V-grooves
    # Left solid half with V-grooves outside R=11 mm keep-out
    left_poly = [
        (-22.0, 0.0), (-20.0, 0.0), (-18.75, 1.5), (-17.5, 0.0),
        (-13.5, 0.0), (-12.25, 1.5), (-11.0, 0.0),
        (-2.6, 0.0), (-2.6, 5.5), (-5.2, 5.5), (-5.2, 9.45),
        (-5.75, 10.0), (-9.0, 10.0), (-9.0, 6.0), (-22.0, 6.0),
    ]
    right_poly = [(-x, z) for x, z in reversed(left_poly)]

    # Draw brick substrate hatching strip below Z=0
    out.append(f'<rect x="{PX(-24):.1f}" y="{PZ(0):.1f}" width="{48 * sx:.1f}" height="22" fill="#231917" stroke="#5b3d36" stroke-width="1"/>')
    out.append(f'<text x="{PX(-23):.1f}" y="{PZ(0) + 14:.1f}" font-family="monospace" font-size="8.2" fill="#b48375">BRICK + MASONRY ADHESIVE (PL PREMIUM)</text>')

    for poly in (left_poly, right_poly):
        pts_str = " ".join(f"{PX(x):.1f},{PZ(z):.1f}" for x, z in poly)
        out.append(f'<polygon points="{pts_str}" fill="#1f2937" stroke="#4ac6b7" stroke-width="1.3"/>')

    # Draw seated plug cap above counterbore (dashed exploded preview)
    plug_pts = [
        (-4.95, 10.6), (4.95, 10.6), (4.95, 6.6), (4.55, 6.2), (-4.55, 6.2), (-4.95, 6.6)
    ]
    out.append(f'<polygon points="{" ".join(f"{PX(x):.1f},{PZ(z):.1f}" for x, z in plug_pts)}" fill="#e0861c" fill-opacity="0.22" stroke="#e0861c" stroke-width="1.1" stroke-dasharray="3 2"/>')

    # Centerline & callouts
    out.append(f'<line x1="{PX(0):.1f}" y1="{PZ(-2.0):.1f}" x2="{PX(0):.1f}" y2="{PZ(12.2):.1f}" stroke="#ff2fb3" stroke-width="0.8" stroke-dasharray="4 3"/>')
    out.append(dim_v(PX(23.5), PZ(10.0), PZ(0.0), "10.0 mm", "#4ac6b7"))
    out.append(dim_v(PX(23.5) + 58, PZ(5.5), PZ(0.0), "5.5 FLOOR", "#e0861c"))
    out.append(dim_h(PX(-5.2), PX(5.2), PZ(10.8), "&#216;10.4 mm CBORE", "#4ac6b7", tick=3, text_dy=-4))
    out.append(dim_h(PX(-2.6), PX(2.6), PZ(-0.9), "&#216;5.2 mm", "#ff2fb3", tick=3, text_dy=12))
    out.append(f'<text x="{PX(-22.2):.1f}" y="{PZ(7.8):.1f}" font-family="monospace" font-size="8.4" fill="#9fb2c7">SWAP Z=6.0 (L31)</text>')
    out.append(f'<text x="{PX(10.2):.1f}" y="{PZ(8.0):.1f}" font-family="monospace" font-size="8.4" fill="#e0861c">PLUG CAP (QTY 3)</text>')

    # Rear V-groove detail specs box on right
    bx = 598
    out.append(f'<rect x="{bx}" y="396" width="272" height="122" rx="4" fill="#12141a" stroke="#2a2f3c" stroke-width="1"/>')
    specs = [
        ("REAR ADHESIVE INTERFACE (Z = 0)", "#e0861c"),
        ("Perimeter flat border : 4.5 mm solid", "#d1d5db"),
        ("V-groove width/depth  : 2.50 x 1.50 mm", "#d1d5db"),
        ("Groove wall angle     : 39.8 deg (&lt;42 lim)", "#4ac6b7"),
        ("Diagonal pitch        : 7.5 mm @ 45 deg", "#d1d5db"),
        ("Boss keep-out radius  : 11.0 mm solid", "#d1d5db"),
        ("Backup fastener       : 3/16 in Tapcon / M5", "#d1d5db"),
        ("Screw plug cap fit    : 9.90 mm + 3x ribs", "#d1d5db"),
    ]
    for i, (txt, col) in enumerate(specs):
        out.append(f'<text x="{bx + 14}" y="{416 + i * 13.5:.1f}" font-family="monospace" font-size="9.0" fill="{col}">{txt}</text>')

    # ── Bottom Panel: 4 Variation Comparison Cards ───────────────────────────
    out.append('<line x1="28" y1="534" x2="872" y2="534" stroke="#24262e" stroke-width="1"/>')
    out.append('<text x="32" y="556" font-family="monospace" font-size="10" fill="#e0861c">C. FOUR STYLIZED VARIATIONS  |  CROSS-SECTION &amp; METRICS SUMMARY</text>')

    cards = [
        ("V1 IMPERIAL RELIEF", "v1_imperial_relief", "6.0+4.0 mm", "Lance twin-rule bar", "2-color L31"),
        ("V2 CHISELED MONOLITH", "v2_chiseled_monolith", "7.2+4.4 mm", "Roman bevel + flutes", "Single color"),
        ("V3 OPEN RIBBON", "v3_open_ribbon", "10.0 mm", "Cut-through + slot bar", "Brick shows"),
        ("V4 ART DECO CREST", "v4_art_deco_crest", "4.5+6.5 mm", "Halo + diamond finials", "2-color L23"),
    ]
    by_key = {p["variant_key"]: p for p in metrics.get("parts", [])}
    cw = 198
    gap = 16
    x_start = 30
    cy0 = 568
    for idx, (title, key, stack, style, color_note) in enumerate(cards):
        cx = x_start + idx * (cw + gap)
        p = by_key.get(key, {})
        dims = p.get("dims_mm", [0, 0, 0])
        wt = p.get("est_print_petg_g", 0)
        ov = p.get("overhang_gt42_cm2", 0.0)
        accent = "#4ac6b7" if idx == 0 else "#6d7f96"
        out.append(f'<rect x="{cx}" y="{cy0}" width="{cw}" height="82" rx="4" fill="#12141a" stroke="{accent}" stroke-width="1"/>')
        out.append(f'<text x="{cx + 10}" y="{cy0 + 18}" font-family="monospace" font-size="9.2" font-weight="bold" fill="{accent}">{title}</text>')
        out.append(f'<text x="{cx + 10}" y="{cy0 + 34}" font-family="monospace" font-size="8.4" fill="#d1d5db">{dims[0]:.0f} x {dims[1]:.1f} x {dims[2]:.1f} mm</text>')
        out.append(f'<text x="{cx + 10}" y="{cy0 + 48}" font-family="monospace" font-size="8.2" fill="#9ca3af">{stack}  |  ~{wt:.0f} g PETG</text>')
        out.append(f'<text x="{cx + 10}" y="{cy0 + 62}" font-family="monospace" font-size="8.2" fill="#9ca3af">{style}</text>')
        out.append(f'<text x="{cx + 10}" y="{cy0 + 75}" font-family="monospace" font-size="8.0" fill="#e0861c">{color_note}  |  ov={ov:.2f} cm2</text>')

    out.append('</svg>')
    return "\n".join(out)


def main() -> None:
    svg_path = os.path.join(HERE, "preview.svg")
    content = build_svg()
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"[preview] wrote {svg_path}")


if __name__ == "__main__":
    main()
