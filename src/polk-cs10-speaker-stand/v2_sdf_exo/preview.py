#!/usr/bin/env python3
"""
Polk Audio CS10 v2 3D Biomimetic Exo-Frame schematic: dark orthographic
side elevation showing exact 30 Bezier bone struts & open cathedral arch,
front elevation showcasing the dramatic 95 -> 35 mm hourglass pinch + open
235.2 mm rear bass reflex port span + skeletal tie bars, and plan/dovetail
detail views.

Pure standard library. Reads exports/design_metrics.json written by
polk_cs10_exo_stand.py.

Usage:
    python preview.py            # writes preview.svg next to this file
"""

import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
METRICS_PATH = os.path.join(HERE, "exports", "design_metrics.json")


def _bez(ctrl, n=18):
    pts = []
    for i in range(n):
        t = i / float(n - 1)
        mt = 1.0 - t
        x = mt**3 * ctrl[0][0] + 3 * mt**2 * t * ctrl[1][0] + 3 * mt * t**2 * ctrl[2][0] + t**3 * ctrl[3][0]
        y = mt**3 * ctrl[0][1] + 3 * mt**2 * t * ctrl[1][1] + 3 * mt * t**2 * ctrl[2][1] + t**3 * ctrl[3][1]
        z = mt**3 * ctrl[0][2] + 3 * mt**2 * t * ctrl[1][2] + 3 * mt * t**2 * ctrl[2][2] + t**3 * ctrl[3][2]
        pts.append((x, y, z))
    return pts


def _dim_line(x1, y1, x2, y2, label, color="#4fd1c5", off=(0, -5), size=9.5, anchor="middle"):
    mx, my = 0.5 * (x1 + x2) + off[0], 0.5 * (y1 + y2) + off[1]
    return "\n    ".join([
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="1" stroke-dasharray="3 2"/>',
        f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="2.1" fill="{color}"/>',
        f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="2.1" fill="{color}"/>',
        f'<text x="{mx:.1f}" y="{my:.1f}" font-family="monospace" font-size="{size}" fill="{color}" text-anchor="{anchor}">{label}</text>',
    ])


def build_svg(m):
    p = m["parameters"]
    lay = m["layout"]
    skel = m["skeleton"]
    fea = m["fea_3d"]
    ex_l = m["exports"]["left"]

    W, H = 960, 740
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<rect width="100%" height="100%" fill="#0a0a0c"/>',
        f'<rect x="14" y="14" width="{W-28}" height="{H-28}" fill="none" stroke="#222a38" stroke-width="1.2"/>',
        '<text x="34" y="46" font-family="monospace" font-size="16" font-weight="bold" fill="#edf2f7">POLK AUDIO CS10 v2  //  3D BIOMIMETIC EXO-FRAME</text>',
        f'<text x="34" y="66" font-family="monospace" font-size="10.8" fill="#4fd1c5">H={p["stand_height_mm"]:.1f}mm | TILT={p["tilt_angle_deg"]:.1f}deg | {ex_l["volume_cm3"]:.0f}cm3 (~{ex_l["mass_printed_petg_g"]:.0f}g PETG) | STRUTS &gt;={p["min_strut_thickness_mm"]:.1f}mm | FS={fea["fs_exo"]:.1f}</text>',
        '<line x1="28" y1="78" x2="932" y2="78" stroke="#1f2836" stroke-width="1"/>',
    ]

    # ------------------------------------------------------------------
    # VIEW A: SIDE ELEVATION (Left side, true 3D Bezier bone struts)
    # ------------------------------------------------------------------
    s1 = 0.88
    ox1, oy1 = 102.0, 526.0
    tx1 = lambda y: ox1 + y * s1
    ty1 = lambda z: oy1 - z * s1

    parts.append(f'<line x1="{tx1(-30):.1f}" y1="{ty1(0):.1f}" x2="{tx1(306):.1f}" y2="{ty1(0):.1f}" stroke="#4a5568" stroke-width="1.3"/>')
    parts.append(f'<text x="{tx1(-26):.1f}" y="{ty1(0)+14:.1f}" font-family="monospace" font-size="9" fill="#718096">FLOOR DATUM Z=0</text>')

    # Ghosted CS10 silhouette
    spk = [
        (0.0, p["stand_height_mm"]),
        (p["speaker_depth_mm"] * lay["tc_y"], p["stand_height_mm"] + p["speaker_depth_mm"] * lay["tc_z"]),
        (p["speaker_depth_mm"] * lay["tc_y"] + p["speaker_height_mm"] * lay["nc_y"],
         p["stand_height_mm"] + p["speaker_depth_mm"] * lay["tc_z"] + p["speaker_height_mm"] * lay["nc_z"]),
        (p["speaker_height_mm"] * lay["nc_y"], p["stand_height_mm"] + p["speaker_height_mm"] * lay["nc_z"]),
    ]
    d_spk = " ".join(f"{tx1(y):.1f},{ty1(z):.1f}" for y, z in spk)
    parts.append(f'<polygon points="{d_spk}" fill="#c77d50" fill-opacity="0.08" stroke="#c77d50" stroke-width="1.1" stroke-dasharray="6 4"/>')
    parts.append(f'<text x="{tx1(122):.1f}" y="{ty1(392):.1f}" font-family="monospace" font-size="9.5" fill="#c77d50" text-anchor="middle">POLK CS10 (16 lbs)</text>')

    # CG plumb line
    parts.append(f'<line x1="{tx1(lay["y_cg"]):.1f}" y1="{ty1(lay["z_cg"]):.1f}" x2="{tx1(lay["y_cg"]):.1f}" y2="{ty1(0):.1f}" stroke="#68d391" stroke-width="0.9" stroke-dasharray="4 3"/>')
    parts.append(f'<circle cx="{tx1(lay["y_cg"]):.1f}" cy="{ty1(lay["z_cg"]):.1f}" r="3.8" fill="none" stroke="#68d391" stroke-width="1.3"/>')
    parts.append(f'<text x="{tx1(lay["y_cg"]):.1f}" y="{ty1(lay["z_cg"])-10:.1f}" font-family="monospace" font-size="9" fill="#68d391" text-anchor="middle">CG ({lay["y_cg"]:.0f},{lay["z_cg"]:.0f})</text>')

    # Draw actual 30 Bezier struts projected to (Y, Z)
    for st in skel["struts"]:
        pts = _bez(st["ctrl"], 16)
        d = " ".join(f"{tx1(pt[1]):.1f},{ty1(pt[2]):.1f}" for pt in pts)
        is_hx = st["group"] in ("helix", "tendon")
        col = "#f6ad55" if is_hx else "#63b3ed"
        sw = 6.2 if st["group"] in ("corner", "base", "cradle") else (4.4 if is_hx else 5.2)
        parts.append(f'<polyline points="{d}" fill="none" stroke="{col}" stroke-opacity="0.28" stroke-width="{sw*1.7:.1f}" stroke-linecap="round"/>')
        parts.append(f'<polyline points="{d}" fill="none" stroke="{col}" stroke-width="{sw*0.75:.1f}" stroke-linecap="round"/>')

    # Foot pads + dovetail bosses
    for bp in skel["base_pads"][:2]:
        parts.append(f'<rect x="{tx1(bp["y"]-16.75):.1f}" y="{ty1(10):.1f}" width="{33.5*s1:.1f}" height="{10*s1:.1f}" rx="2" fill="#1d2736" stroke="#63b3ed" stroke-width="1.2"/>')
    for bp in skel["base_pads"][2:]:
        parts.append(f'<rect x="{tx1(bp["y"]-16.75):.1f}" y="{ty1(10):.1f}" width="{33.5*s1:.1f}" height="{10*s1:.1f}" rx="2" fill="#1d2736" stroke="#63b3ed" stroke-width="1.2"/>')
    for dy_c in (p["dovetail_y_front_mm"], p["dovetail_y_rear_mm"]):
        parts.append(f'<rect x="{tx1(dy_c-13):.1f}" y="{ty1(p["dovetail_socket_top_z_mm"]):.1f}" width="{26*s1:.1f}" height="{(p["dovetail_socket_top_z_mm"]-p["dovetail_floor_stop_mm"])*s1:.1f}" fill="#4fd1c5" fill-opacity="0.25" stroke="#4fd1c5" stroke-width="1" stroke-dasharray="3 2"/>')

    # Rear stop lip callout
    parts.append(f'<text x="{tx1(260):.1f}" y="{ty1(lay["p_rear_z"])-10:.1f}" font-family="monospace" font-size="9" fill="#ff9f43">LIP {p["rear_lip_height_mm"]:.0f}mm R{p["rear_lip_fillet_mm"]:.1f}</text>')
    parts.append(_dim_line(tx1(-24), ty1(0), tx1(-24), ty1(p["stand_height_mm"]), f'{p["stand_height_mm"]:.1f}', "#63b3ed", (-26, 4), 9.5, "end"))
    parts.append(_dim_line(tx1(lay["y_toe"]), ty1(-28), tx1(lay["y_heel"]), ty1(-28), f'BASE {p["base_depth_mm"]:.0f}mm (FWD {lay["tip_fwd_deg"]:.1f}° / REAR {lay["tip_rear_deg"]:.1f}°)', "#68d391", (0, 15), 9.2))
    parts.append(f'<text x="{tx1(138):.1f}" y="{ty1(-58):.1f}" font-family="monospace" font-size="11" font-weight="bold" fill="#e2e8f0" text-anchor="middle">A. SIDE ELEVATION (MAX RISING {skel["max_rising_overhang_deg"]:.1f}°)</text>')

    # ------------------------------------------------------------------
    # VIEW B: FRONT ELEVATION (True 3D hourglass pinch + open port span)
    # ------------------------------------------------------------------
    s2 = 0.65
    cx2, oy2 = 700.0, 382.0
    tx2 = lambda x: cx2 + x * s2
    ty2 = lambda z: oy2 - z * s2

    parts.append(f'<line x1="{tx2(-280):.1f}" y1="{ty2(0):.1f}" x2="{tx2(280):.1f}" y2="{ty2(0):.1f}" stroke="#4a5568" stroke-width="1.2"/>')
    sw2, sh = 0.5 * p["speaker_width_mm"], p["speaker_height_mm"]
    parts.append(f'<rect x="{tx2(-sw2):.1f}" y="{ty2(p["stand_height_mm"]+sh):.1f}" width="{p["speaker_width_mm"]*s2:.1f}" height="{sh*s2:.1f}" fill="#c77d50" fill-opacity="0.08" stroke="#c77d50" stroke-width="1.1" stroke-dasharray="6 4"/>')
    parts.append(f'<circle cx="{tx2(0):.1f}" cy="{ty2(p["stand_height_mm"]+0.5*sh):.1f}" r="{34*s2:.1f}" fill="none" stroke="#ff5fa2" stroke-width="1.2" stroke-dasharray="4 3"/>')
    parts.append(f'<text x="{tx2(0):.1f}" y="{ty2(p["stand_height_mm"]+0.5*sh)+3:.1f}" font-family="monospace" font-size="8.2" fill="#ff5fa2" text-anchor="middle">REAR PORT</text>')
    parts.append(f'<text x="{tx2(0):.1f}" y="{ty2(p["stand_height_mm"]+sh)-8:.1f}" font-family="monospace" font-size="9.5" fill="#c77d50" text-anchor="middle">CS10 508.0 mm (20.0")</text>')

    c2c = lay["center_to_center_mm"]
    for sign in (-1.0, 1.0):
        px_c = sign * 0.5 * c2c
        for st in skel["struts"]:
            pts = _bez(st["ctrl"], 12)
            d = " ".join(f"{tx2(px_c + pt[0]):.1f},{ty2(pt[2]):.1f}" for pt in pts)
            is_hx = st["group"] in ("helix", "tendon")
            col = "#f6ad55" if is_hx else "#63b3ed"
            parts.append(f'<polyline points="{d}" fill="none" stroke="{col}" stroke-width="{2.6 if not is_hx else 1.8:.1f}" stroke-opacity="0.88" stroke-linecap="round"/>')

    # Seated tie bar
    sh_span = 0.5 * lay["clear_span_mm"]
    parts.append(f'<rect x="{tx2(-sh_span):.1f}" y="{ty2(14):.1f}" width="{lay["clear_span_mm"]*s2:.1f}" height="{p["tie_bar_height_mm"]*s2:.1f}" fill="#4fd1c5" fill-opacity="0.40" stroke="#4fd1c5" stroke-width="1.1"/>')
    parts.append(f'<text x="{tx2(0):.1f}" y="{ty2(14)-8:.1f}" font-family="monospace" font-size="8.8" fill="#4fd1c5" text-anchor="middle">SKELETAL TIE BAR x2</text>')
    parts.append(_dim_line(tx2(-sh_span), ty2(150), tx2(sh_span), ty2(150), f'OPEN SPAN {lay["clear_span_mm"]:.1f} mm', "#ff5fa2", (0, -7), 9.2))
    parts.append(_dim_line(tx2(-0.5*c2c), ty2(-24), tx2(0.5*c2c), ty2(-24), f'C-C {c2c:.1f} mm | WAIST {2*lay["waist_x_mm"]:.0f} mm', "#63b3ed", (0, 15), 9.0))
    parts.append(f'<text x="{cx2:.1f}" y="{ty2(-68):.1f}" font-family="monospace" font-size="11" font-weight="bold" fill="#e2e8f0" text-anchor="middle">B. FRONT HOURGLASS &amp; PORT CLEARANCE</text>')

    # ------------------------------------------------------------------
    # VIEW C: V1 vs V2 COMPARISON & DOVETAIL DETAIL
    # ------------------------------------------------------------------
    bx, by, bw, bh = 500, 480, 415, 210
    parts.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="#10141c" stroke="#222c3c" stroke-width="1.1"/>')
    parts.append(f'<text x="{bx+14}" y="{by+22}" font-family="monospace" font-size="10.8" font-weight="bold" fill="#e2e8f0">C. V1 VS V2 LIGHTWEIGHTING &amp; DOVETAIL</text>')

    # Dovetail cross-section
    ds = 2.4
    dcx, dcy = bx + 98, by + 132
    d_dep = p["dovetail_depth_mm"]
    hm, hf = 0.5 * p["dovetail_mouth_mm"], 0.5 * p["dovetail_floor_mm"]
    parts.append(f'<rect x="{dcx-56:.1f}" y="{dcy-44:.1f}" width="112" height="44" fill="#1d2736" stroke="#63b3ed" stroke-width="1.2"/>')
    sp = [(dcx-hm*ds, dcy+1), (dcx+hm*ds, dcy+1), (dcx+hf*ds, dcy-d_dep*ds), (dcx-hf*ds, dcy-d_dep*ds)]
    parts.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in sp)}" fill="#0a0a0c" stroke="#4fd1c5" stroke-width="1.3"/>')
    parts.append(f'<line x1="{dcx-hm*ds+1.2:.1f}" y1="{dcy:.1f}" x2="{dcx+hm*ds-1.2:.1f}" y2="{dcy:.1f}" stroke="#0a0a0c" stroke-width="3.0"/>')
    parts.append(f'<text x="{dcx:.1f}" y="{dcy+16:.1f}" font-family="monospace" font-size="8.8" fill="#4fd1c5" text-anchor="middle">18->26mm (0° ov)</text>')
    parts.append(f'<text x="{dcx:.1f}" y="{dcy-52:.1f}" font-family="monospace" font-size="9" fill="#e2e8f0" text-anchor="middle">INNER DOVETAIL</text>')

    # Bars comparing v1 vs v2 PETG mass per pedestal
    pct_cut = 100.0 * (1.0 - ex_l["mass_printed_petg_g"] / 1375.0)
    gx0, gy0 = bx + 190, by + 62
    parts.append(f'<text x="{gx0}" y="{gy0}" font-family="monospace" font-size="9.5" fill="#94a3b8">PETG MASS PER PEDESTAL</text>')
    parts.append(f'<rect x="{gx0}" y="{gy0+12}" width="192" height="22" fill="#2b3545" stroke="#64748b" stroke-width="0.9"/>')
    parts.append(f'<text x="{gx0+6}" y="{gy0+27}" font-family="monospace" font-size="9" fill="#e2e8f0">v1 Rib (saved): ~1375 g</text>')
    bar_w = max(36.0, 192.0 * (ex_l["mass_printed_petg_g"] / 1375.0))
    parts.append(f'<rect x="{gx0}" y="{gy0+46}" width="{bar_w:.1f}" height="22" fill="#4fd1c5" fill-opacity="0.72" stroke="#4fd1c5" stroke-width="1"/>')
    parts.append(f'<text x="{gx0+bar_w+8:.1f}" y="{gy0+61}" font-family="monospace" font-size="9.5" font-weight="bold" fill="#68d391">~{ex_l["mass_printed_petg_g"]:.0f} g</text>')
    parts.append(f'<text x="{gx0}" y="{gy0+92}" font-family="monospace" font-size="10" font-weight="bold" fill="#68d391">-{pct_cut:.1f}% FILAMENT REDUCTION</text>')
    parts.append(f'<text x="{gx0}" y="{gy0+110}" font-family="monospace" font-size="8.8" fill="#cbd5e1">Whole pair prints on 1 spool!</text>')

    # Footer box
    parts.append(f'<rect x="34" y="{H-110}" width="445" height="68" fill="#10141c" stroke="#222c3c" stroke-width="1.1"/>')
    parts.append(f'<text x="48" y="{H-88}" font-family="monospace" font-size="10.2" font-weight="bold" fill="#4fd1c5">PRINT ORIENTATION: UPRIGHT (Z = 0..289.4 mm)</text>')
    parts.append(f'<text x="48" y="{H-70}" font-family="monospace" font-size="9.2" fill="#cbd5e1">Tree supports: BUILDPLATE ONLY under cradle halo</text>')
    parts.append(f'<text x="48" y="{H-54}" font-family="monospace" font-size="9.2" fill="#cbd5e1">Bed: {ex_l["bed_contact_cm2"]:.1f} cm2 | Tie bar flat: 0.0% overhangs</text>')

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
