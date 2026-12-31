#!/usr/bin/env python3
"""
Polk Audio CS10 Topology-Optimized Dual-Pedestal Speaker Stand schematic:
dark orthographic side elevation with ACTUAL solved Q4 SIMP cutouts, front
elevation showing open 235.2 mm rear bass reflex port breathing span & seated
tie bars, plus dovetail socket / silicone pad pocket detail view.

Pure standard library. Reads exports/design_metrics.json written by
polk_cs10_stand_freecad.py.

Usage:
    python preview.py            # writes preview.svg next to this file
"""

import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
METRICS_PATH = os.path.join(HERE, "exports", "design_metrics.json")


def _load_metrics():
    with open(METRICS_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


def _poly_d(pts, tx, ty):
    if not pts:
        return ""
    coords = " ".join(f"{tx(p[0]):.1f},{ty(p[1]):.1f}" for p in pts)
    return f"M {coords} Z"


def _dim_line(x1, y1, x2, y2, label, color="#4fd1c5", tx_off=(0, -5), font_size=10.5, anchor="middle"):
    mx, my = 0.5 * (x1 + x2) + tx_off[0], 0.5 * (y1 + y2) + tx_off[1]
    return "\n    ".join([
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="1" stroke-dasharray="3 2"/>',
        f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="2.2" fill="{color}"/>',
        f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="2.2" fill="{color}"/>',
        f'<text x="{mx:.1f}" y="{my:.1f}" font-family="monospace" font-size="{font_size}" fill="{color}" text-anchor="{anchor}">{label}</text>',
    ])


def build_svg(m):
    p = m["parameters"]
    lay = m["layout"]
    simp = m["simp"]
    outer = m["outer_poly_uv"]
    voids = m["void_contours_uv"]

    W, H = 960, 740
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<rect width="100%" height="100%" fill="#0a0a0c"/>',
        # Outer border & subtle engineering header
        f'<rect x="14" y="14" width="{W-28}" height="{H-28}" fill="none" stroke="#222a38" stroke-width="1.2"/>',
        '<text x="34" y="46" font-family="monospace" font-size="16" font-weight="bold" fill="#edf2f7">POLK AUDIO CS10  //  SIMP 75% DUAL-PEDESTAL STAND</text>',
        f'<text x="34" y="66" font-family="monospace" font-size="11" fill="#4fd1c5">H={p["stand_height_mm"]:.1f}mm (11.5") | TILT={p["tilt_angle_deg"]:.1f}deg | BASE={p["base_depth_mm"]:.0f}x{p["pedestal_width_mm"]:.0f}mm | MIN STRUT &gt;={p["min_strut_thickness_mm"]:.1f}mm | FS={simp["fs_static"]:.1f}</text>',
        '<line x1="28" y1="78" x2="932" y2="78" stroke="#1f2836" stroke-width="1"/>',
    ]

    # ------------------------------------------------------------------
    # VIEW A: SIDE ELEVATION (Left side, exact solved SIMP voids)
    # ------------------------------------------------------------------
    s1 = 0.88
    ox1, oy1 = 102.0, 526.0

    def tx1(u):
        return ox1 + u * s1

    def ty1(v):
        return oy1 - v * s1

    # Ground line
    parts.append(f'<line x1="{tx1(-36):.1f}" y1="{ty1(0):.1f}" x2="{tx1(315):.1f}" y2="{ty1(0):.1f}" stroke="#4a5568" stroke-width="1.4"/>')
    parts.append(f'<text x="{tx1(-32):.1f}" y="{ty1(0)+14:.1f}" font-family="monospace" font-size="9.5" fill="#718096">FLOOR DATUM V=0</text>')

    # Ghosted Polk Audio CS10 speaker silhouette (tilted 13.5 deg)
    spk_pts = [
        (0.0, p["stand_height_mm"]),
        (p["speaker_depth_mm"] * lay["tc_u"], p["stand_height_mm"] + p["speaker_depth_mm"] * lay["tc_v"]),
        (p["speaker_depth_mm"] * lay["tc_u"] + p["speaker_height_mm"] * lay["nc_u"],
         p["stand_height_mm"] + p["speaker_depth_mm"] * lay["tc_v"] + p["speaker_height_mm"] * lay["nc_v"]),
        (p["speaker_height_mm"] * lay["nc_u"], p["stand_height_mm"] + p["speaker_height_mm"] * lay["nc_v"]),
    ]
    parts.append(f'<path d="{_poly_d(spk_pts, tx1, ty1)}" fill="#c77d50" fill-opacity="0.09" stroke="#c77d50" stroke-width="1.2" stroke-dasharray="6 4"/>')

    # Tweeter axis arrow (+13.5 deg aiming toward listener ear height)
    tw_u = 0.5 * p["speaker_height_mm"] * lay["nc_u"]
    tw_v = p["stand_height_mm"] + 0.5 * p["speaker_height_mm"] * lay["nc_v"]
    ax_u = tw_u - 58.0 * lay["tc_u"]
    ax_v = tw_v - 58.0 * lay["tc_v"]
    parts.append(f'<line x1="{tx1(tw_u):.1f}" y1="{ty1(tw_v):.1f}" x2="{tx1(ax_u):.1f}" y2="{ty1(ax_v):.1f}" stroke="#f6ad55" stroke-width="1.4" stroke-dasharray="4 3"/>')
    parts.append(f'<circle cx="{tx1(tw_u):.1f}" cy="{ty1(tw_v):.1f}" r="3.2" fill="#f6ad55"/>')
    parts.append(f'<text x="{tx1(ax_u)-2:.1f}" y="{ty1(ax_v)-10:.1f}" font-family="monospace" font-size="9.5" fill="#f6ad55" text-anchor="start">AIM +{p["tilt_angle_deg"]:.1f} deg</text>')
    parts.append(f'<text x="{tx1(122):.1f}" y="{ty1(392):.1f}" font-family="monospace" font-size="9.5" fill="#c77d50" text-anchor="middle">POLK CS10</text>')

    # CG plumb line + symmetric anti-tip angles
    parts.append(f'<line x1="{tx1(lay["u_cg"]):.1f}" y1="{ty1(lay["v_cg"]):.1f}" x2="{tx1(lay["u_cg"]):.1f}" y2="{ty1(0):.1f}" stroke="#68d391" stroke-width="1" stroke-dasharray="4 3"/>')
    parts.append(f'<circle cx="{tx1(lay["u_cg"]):.1f}" cy="{ty1(lay["v_cg"]):.1f}" r="4.0" fill="none" stroke="#68d391" stroke-width="1.4"/>')
    parts.append(f'<circle cx="{tx1(lay["u_cg"]):.1f}" cy="{ty1(lay["v_cg"]):.1f}" r="1.5" fill="#68d391"/>')
    parts.append(f'<line x1="{tx1(lay["u_cg"]):.1f}" y1="{ty1(lay["v_cg"]):.1f}" x2="{tx1(lay["u_toe"]):.1f}" y2="{ty1(0):.1f}" stroke="#68d391" stroke-width="0.7" stroke-opacity="0.5"/>')
    parts.append(f'<line x1="{tx1(lay["u_cg"]):.1f}" y1="{ty1(lay["v_cg"]):.1f}" x2="{tx1(lay["u_heel"]):.1f}" y2="{ty1(0):.1f}" stroke="#68d391" stroke-width="0.7" stroke-opacity="0.5"/>')
    parts.append(f'<text x="{tx1(lay["u_cg"]):.1f}" y="{ty1(lay["v_cg"])-10:.1f}" font-family="monospace" font-size="9.5" fill="#68d391" text-anchor="middle">CG ({lay["u_cg"]:.0f},{lay["v_cg"]:.0f})</text>')

    # Main pedestal silhouette using evenodd fill rule so exact SIMP voids punch cleanly!
    path_d = _poly_d(outer, tx1, ty1) + " " + " ".join(_poly_d(v, tx1, ty1) for v in voids)
    parts.append(f'<path d="{path_d}" fill="#1d2736" fill-rule="evenodd" stroke="#63b3ed" stroke-width="1.6"/>')

    # Highlight dovetail sockets on inner face (dashed cyan)
    for dt_u in (lay["dt_u_front"], lay["dt_u_rear"]):
        hw = 0.5 * p["dovetail_floor_mm"]
        parts.append(
            f'<rect x="{tx1(dt_u-hw):.1f}" y="{ty1(p["dovetail_socket_top_v_mm"]):.1f}" '
            f'width="{2*hw*s1:.1f}" height="{(p["dovetail_socket_top_v_mm"]-p["dovetail_floor_stop_mm"])*s1:.1f}" '
            f'fill="#4fd1c5" fill-opacity="0.22" stroke="#4fd1c5" stroke-width="1.1" stroke-dasharray="3 2"/>'
        )

    # Dimension lines for Side Elevation
    parts.append(_dim_line(tx1(-24), ty1(0), tx1(-24), ty1(p["stand_height_mm"]), f'{p["stand_height_mm"]:.1f}', "#63b3ed", (-26, 4), 10, "end"))
    parts.append(_dim_line(tx1(lay["u_toe"]), ty1(-28), tx1(lay["u_heel"]), ty1(-28), f'BASE {p["base_depth_mm"]:.0f} mm (FWD {lay["tip_fwd_deg"]:.1f}° / REAR {lay["tip_rear_deg"]:.1f}°)', "#68d391", (0, 15), 9.5))
    parts.append(f'<text x="{tx1(262):.1f}" y="{ty1(lay["p_rear_v"])-8:.1f}" font-family="monospace" font-size="9.5" fill="#ff9f43">LIP {p["rear_lip_height_mm"]:.0f}mm R{p["rear_lip_fillet_mm"]:.0f}</text>')
    parts.append(f'<line x1="{tx1(256):.1f}" y1="{ty1(lay["p_rear_v"]+2):.1f}" x2="{tx1(265):.1f}" y2="{ty1(lay["p_rear_v"]+2)+1:.1f}" stroke="#ff9f43" stroke-width="0.9"/>')
    parts.append(f'<text x="{tx1(135):.1f}" y="{ty1(-58):.1f}" font-family="monospace" font-size="11" font-weight="bold" fill="#e2e8f0" text-anchor="middle">A. SIDE ELEVATION (SIMP {len(voids)} VOIDS, -{simp["mass_reduction_pct"]:.1f}%)</text>')

    # ------------------------------------------------------------------
    # VIEW B: FRONT ELEVATION (Right side top, open rear port span)
    # ------------------------------------------------------------------
    s2 = 0.65
    cx2 = 700.0
    oy2 = 382.0

    def tx2(x):
        return cx2 + x * s2

    def ty2(z):
        return oy2 - z * s2

    # Ground line
    parts.append(f'<line x1="{tx2(-280):.1f}" y1="{ty2(0):.1f}" x2="{tx2(280):.1f}" y2="{ty2(0):.1f}" stroke="#4a5568" stroke-width="1.3"/>')

    # Ghosted CS10 front silhouette
    sw2 = 0.5 * p["speaker_width_mm"]
    sh = p["speaker_height_mm"]
    parts.append(
        f'<rect x="{tx2(-sw2):.1f}" y="{ty2(p["stand_height_mm"]+sh):.1f}" '
        f'width="{p["speaker_width_mm"]*s2:.1f}" height="{sh*s2:.1f}" '
        f'fill="#c77d50" fill-opacity="0.09" stroke="#c77d50" stroke-width="1.2" stroke-dasharray="6 4"/>'
    )
    # Dashed rear bass reflex port breathing zone indicator in center span
    parts.append(
        f'<circle cx="{tx2(0):.1f}" cy="{ty2(p["stand_height_mm"]+0.5*sh):.1f}" r="{34*s2:.1f}" '
        f'fill="none" stroke="#ff5fa2" stroke-width="1.2" stroke-dasharray="4 3"/>'
    )
    parts.append(f'<text x="{tx2(0):.1f}" y="{ty2(p["stand_height_mm"]+0.5*sh)+4:.1f}" font-family="monospace" font-size="8.5" fill="#ff5fa2" text-anchor="middle">REAR PORT</text>')
    parts.append(f'<text x="{tx2(0):.1f}" y="{ty2(p["stand_height_mm"]+sh)-8:.1f}" font-family="monospace" font-size="9.5" fill="#c77d50" text-anchor="middle">CS10 508.0 mm (20.0")</text>')

    # Left and Right pedestals
    c2c = lay["center_to_center_mm"]
    pw = p["pedestal_width_mm"]
    for sign in (-1.0, 1.0):
        px0 = sign * 0.5 * c2c - 0.5 * pw
        parts.append(
            f'<rect x="{tx2(px0):.1f}" y="{ty2(p["stand_height_mm"]):.1f}" '
            f'width="{pw*s2:.1f}" height="{p["stand_height_mm"]*s2:.1f}" '
            f'fill="#1d2736" stroke="#63b3ed" stroke-width="1.5"/>'
        )
        # Indicate chamfered inner truss cavity ribs
        for zv in (85, 160, 230):
            parts.append(f'<line x1="{tx2(px0+10):.1f}" y1="{ty2(zv):.1f}" x2="{tx2(px0+pw-10):.1f}" y2="{ty2(zv):.1f}" stroke="#2d3c52" stroke-width="1" stroke-dasharray="3 3"/>')

    # Low-profile seated anti-splay tie bar (between pedestals)
    span_h = 0.5 * lay["clear_span_mm"]
    tb_h = p["tie_bar_height_mm"]
    tb_z0 = p["dovetail_floor_stop_mm"]
    parts.append(
        f'<rect x="{tx2(-span_h):.1f}" y="{ty2(tb_z0+tb_h):.1f}" '
        f'width="{lay["clear_span_mm"]*s2:.1f}" height="{tb_h*s2:.1f}" '
        f'fill="#4fd1c5" fill-opacity="0.38" stroke="#4fd1c5" stroke-width="1.2"/>'
    )
    parts.append(f'<text x="{tx2(0):.1f}" y="{ty2(tb_z0+tb_h)-8:.1f}" font-family="monospace" font-size="9" fill="#4fd1c5" text-anchor="middle">TIE BAR x2 (OPTIONAL)</text>')

    # Span dimension callouts
    parts.append(_dim_line(tx2(-span_h), ty2(150), tx2(span_h), ty2(150), f'OPEN SPAN {lay["clear_span_mm"]:.1f} mm', "#ff5fa2", (0, -7), 9.5))
    parts.append(_dim_line(tx2(-0.5*c2c), ty2(-24), tx2(0.5*c2c), ty2(-24), f'C-C {c2c:.1f} mm', "#63b3ed", (0, 15), 9.5))
    parts.append(f'<text x="{cx2:.1f}" y="{ty2(-68):.1f}" font-family="monospace" font-size="11" font-weight="bold" fill="#e2e8f0" text-anchor="middle">B. FRONT ELEVATION &amp; PORT CLEARANCE</text>')

    # ------------------------------------------------------------------
    # VIEW C: DOVETAIL SOCKET & SILICONE PAD POCKET DETAIL (Bottom Right)
    # ------------------------------------------------------------------
    bx, by, bw, bh = 500, 480, 415, 210
    parts.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="#10141c" stroke="#222c3c" stroke-width="1.1"/>')
    parts.append(f'<text x="{bx+14}" y="{by+22}" font-family="monospace" font-size="11" font-weight="bold" fill="#e2e8f0">C. DOVETAIL &amp; PAD POCKET DETAIL (SUPPORT-FREE)</text>')

    # Dovetail cross-section (top-down in U, Z_print)
    ds = 2.6
    dcx, dcy = bx + 115, by + 135
    d_dep = p["dovetail_depth_mm"]
    hm = 0.5 * p["dovetail_mouth_mm"]
    hf = 0.5 * p["dovetail_floor_mm"]
    # Pedestal block outline
    parts.append(f'<rect x="{dcx-64:.1f}" y="{dcy-48:.1f}" width="128" height="48" fill="#1d2736" stroke="#63b3ed" stroke-width="1.3"/>')
    # Socket trapezoid cut (open at inner pedestal face on bottom line)
    sock_pts = [
        (dcx - hm * ds, dcy + 1.0),
        (dcx + hm * ds, dcy + 1.0),
        (dcx + hf * ds, dcy - d_dep * ds),
        (dcx - hf * ds, dcy - d_dep * ds),
    ]
    parts.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in sock_pts)}" fill="#0a0a0c" stroke="#4fd1c5" stroke-width="1.4"/>')
    parts.append(f'<line x1="{dcx - hm * ds + 1.5:.1f}" y1="{dcy:.1f}" x2="{dcx + hm * ds - 1.5:.1f}" y2="{dcy:.1f}" stroke="#0a0a0c" stroke-width="3.2"/>')
    parts.append(f'<text x="{dcx:.1f}" y="{dcy+16:.1f}" font-family="monospace" font-size="9.5" fill="#4fd1c5" text-anchor="middle">18.0 -> 26.0 mm (18.4°)</text>')
    parts.append(f'<text x="{dcx:.1f}" y="{dcy+30:.1f}" font-family="monospace" font-size="9" fill="#94a3b8" text-anchor="middle">depth {d_dep:.1f}mm | 0.25mm clr</text>')
    parts.append(f'<text x="{dcx:.1f}" y="{dcy-56:.1f}" font-family="monospace" font-size="9.5" fill="#e2e8f0" text-anchor="middle">INNER FACE DOVETAIL</text>')

    # Silicone Pad Pocket Detail
    pcx, pcy = bx + 310, by + 115
    ps = 2.0
    psz = p["pad_pocket_size_mm"] * ps
    parts.append(f'<rect x="{pcx-0.5*psz:.1f}" y="{pcy-0.5*psz:.1f}" width="{psz:.1f}" height="{psz:.1f}" fill="#1d2736" stroke="#f6ad55" stroke-width="1.4"/>')
    parts.append(f'<line x1="{pcx-0.5*psz:.1f}" y1="{pcy-0.5*psz-6:.1f}" x2="{pcx+0.5*psz:.1f}" y2="{pcy-0.5*psz-6:.1f}" stroke="#f6ad55" stroke-width="0.9" stroke-dasharray="3 2"/>')
    parts.append(f'<text x="{pcx:.1f}" y="{pcy+4:.1f}" font-family="monospace" font-size="9.5" fill="#f6ad55" text-anchor="middle">25.5x25.5</text>')
    parts.append(f'<text x="{pcx:.1f}" y="{pcy+42:.1f}" font-family="monospace" font-size="9.5" fill="#f6ad55" text-anchor="middle">x 1.5 mm (45° roof)</text>')
    parts.append(f'<text x="{pcx:.1f}" y="{pcy+56:.1f}" font-family="monospace" font-size="9" fill="#94a3b8" text-anchor="middle">4 cradle + 4 base pads</text>')
    parts.append(f'<text x="{pcx:.1f}" y="{pcy-42:.1f}" font-family="monospace" font-size="9.5" fill="#e2e8f0" text-anchor="middle">SILICONE PAD POCKET</text>')

    # Bottom footer strip
    parts.append(f'<rect x="34" y="{H-110}" width="445" height="68" fill="#10141c" stroke="#222c3c" stroke-width="1.1"/>')
    parts.append(f'<text x="48" y="{H-88}" font-family="monospace" font-size="10.5" font-weight="bold" fill="#4fd1c5">PRINT ORIENTATION: SIDE-FLAT (Z_print = 0..95.0 mm)</text>')
    parts.append(f'<text x="48" y="{H-70}" font-family="monospace" font-size="9.5" fill="#cbd5e1">Bed: Elegoo Neptune 3 Max (420x420x500) | Supports: NONE</text>')
    parts.append(f'<text x="48" y="{H-54}" font-family="monospace" font-size="9.5" fill="#cbd5e1">Exports: Left, Right, Tie Bar (STEP + STL) | Alien Meter 75%</text>')

    parts.append('</svg>')
    return "\n".join(parts)


def main():
    m = _load_metrics()
    svg = build_svg(m)
    out = os.path.join(HERE, "preview.svg")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(svg)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
