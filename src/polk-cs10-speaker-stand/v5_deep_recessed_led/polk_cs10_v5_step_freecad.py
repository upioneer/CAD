#!/usr/bin/env python3
"""
Polk Audio CS10 v5 Companion Valid STEP Builder (FreeCAD 1.1)
Exports clean `isValid() = True` STEP solids for `rear_lip` and `tie_bar`.
"""

from __future__ import annotations

import json
import math
import os

import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORTS_DIR = os.path.join(HERE, "exports")
METRICS_PATH = os.path.join(EXPORTS_DIR, "v5_metrics.json")


def build_rear_lip(p, tol) -> Part.Shape:
    w, t_lip, h_tot, r = 90.0, 9.0, p["rear_lip_height_mm"] + tol["lip_dovetail_depth_mm"], 3.4
    pts = [App.Vector(-0.5 * t_lip, 0.0, 0.0), App.Vector(+0.5 * t_lip, 0.0, 0.0)]
    for k in range(13):
        a = math.pi * (k / 12.0)
        cx = (0.5 * t_lip - r) if k < 6 else (-(0.5 * t_lip - r))
        pts.append(App.Vector(cx + r * math.cos(a), h_tot - r + r * math.sin(a), 0.0))
    pts.append(pts[0])
    bar = Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0.0, 0.0, w))
    bar.translate(App.Vector(0.0, 0.0, -0.5 * w))
    mat = App.Matrix()
    mat.A11, mat.A12, mat.A13 = 0.0, 0.0, 1.0
    mat.A21, mat.A22, mat.A23 = 1.0, 0.0, 0.0
    mat.A31, mat.A32, mat.A33 = 0.0, 1.0, 0.0
    bar = bar.transformGeometry(mat)
    bar.translate(App.Vector(0.0, tol.get("lip_bar_extra_rear_gap_mm", 0.15), 0.0))

    neck = tol["lip_dovetail_neck_mm"]
    head = tol["lip_dovetail_head_mm"]
    d_len = tol["lip_dovetail_len_mm"]
    clr = tol["lip_dovetail_flank_clr_mm"]
    rear_gap = tol["lip_rear_gap_mm"]
    front_clr = tol["lip_front_clr_mm"]
    t_thick = tol["lip_tongue_thick_mm"]

    slope = (0.5 * (head - neck)) / d_len
    dx_perp = clr / math.cos(math.atan(slope))
    y_rear = -0.5 * t_lip - rear_gap
    y_embed = -3.0
    y_tip = y_rear - d_len + front_clr
    cham = 0.9
    hw_neck = 0.5 * neck - dx_perp
    hw_at_cham = 0.5 * neck + slope * (y_rear - (y_tip + cham)) - dx_perp
    t_pts = [
        App.Vector(-(hw_at_cham - cham), y_tip, 0.0),
        App.Vector(+(hw_at_cham - cham), y_tip, 0.0),
        App.Vector(+hw_at_cham, y_tip + cham, 0.0),
        App.Vector(+hw_neck, y_rear, 0.0),
        App.Vector(+hw_neck, y_embed, 0.0),
        App.Vector(-hw_neck, y_embed, 0.0),
        App.Vector(-hw_neck, y_rear, 0.0),
        App.Vector(-hw_at_cham, y_tip + cham, 0.0),
        App.Vector(-(hw_at_cham - cham), y_tip, 0.0),
    ]
    tongue = Part.Face(Part.makePolygon(t_pts)).extrude(App.Vector(0.0, 0.0, t_thick))
    return bar.fuse(tongue)


def build_tie_bar(lay, tol) -> Part.Shape:
    clear_span = lay["clear_span_mm"]
    d = 12.0
    clr = tol["tie_dovetail_flank_clr_mm"]
    end_clr = tol["tie_dovetail_end_clr_mm"]
    tenon_depth = d - end_clr
    slope = (0.5 * (26.0 - 18.0)) / d
    dy_perp = clr / math.cos(math.atan(slope))
    hn = 0.5 * 18.0 - dy_perp
    cham = 1.0
    ht_at_cham = hn + slope * (tenon_depth - cham)
    ht_tip = ht_at_cham - cham
    hm, h = 8.0, 12.0
    hs, htot = 0.5 * clear_span, 0.5 * clear_span + tenon_depth
    top_c = [App.Vector((hs - 6.0) - (i / 28.0) * (2.0 * (hs - 6.0)), hm * (0.68 + 0.32 * (0.5 + 0.5 * math.cos(2.0 * math.pi * (i / 28.0)))), 0.0) for i in range(29)]
    bot_c = [App.Vector(v.x, -v.y, 0.0) for v in reversed(top_c)]
    pts = [
        App.Vector(hs, -hn, 0.0), App.Vector(htot - cham, -ht_at_cham, 0.0), App.Vector(htot, -ht_tip, 0.0),
        App.Vector(htot, +ht_tip, 0.0), App.Vector(htot - cham, +ht_at_cham, 0.0), App.Vector(hs, +hn, 0.0),
        *top_c,
        App.Vector(-hs, +hn, 0.0), App.Vector(-htot + cham, +ht_at_cham, 0.0), App.Vector(-htot, +ht_tip, 0.0),
        App.Vector(-htot, -ht_tip, 0.0), App.Vector(-htot + cham, -ht_at_cham, 0.0), App.Vector(-hs, -hn, 0.0),
        *bot_c, App.Vector(hs, -hn, 0.0),
    ]
    bar = Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0.0, 0.0, h))
    for cx, slen, sw in ((-54.0, 56.0, 5.2), (+54.0, 56.0, 5.2)):
        spts = [App.Vector(cx + 0.5 * slen * math.cos(2.0 * math.pi * k / 32.0), 0.5 * sw * math.sin(2.0 * math.pi * k / 32.0), -1.0) for k in range(32)]
        spts.append(spts[0])
        bar = bar.cut(Part.Face(Part.makePolygon(spts)).extrude(App.Vector(0.0, 0.0, h + 2.0)))
    return bar


def build_bot_diffuser(tol) -> Part.Shape:
    hw = 0.5 * tol["bot_diffuser_width_mm"]
    hb = hw + tol["bot_diffuser_bead_out_mm"]
    ht = hw - 0.35
    hi = hw - tol["bot_diffuser_leg_wall_mm"]
    lens = tol["bot_diffuser_lens_mm"]
    h_tot = lens + tol["bot_diffuser_leg_h_mm"]
    length = tol["bot_diffuser_len_mm"]
    ef = 0.30
    xz = [
        (-(hw - ef), 0.0), (+(hw - ef), 0.0),
        (+hw, ef), (+hw, 1.40),
        (+hb, 2.10), (+hb, 2.70), (+hw, 3.40),
        (+ht, h_tot), (+hi, h_tot),
        (+hi, 1.50), (+(hi - 0.30), lens),
        (-(hi - 0.30), lens), (-hi, 1.50),
        (-hi, h_tot), (-ht, h_tot),
        (-hw, 3.40), (-hb, 2.70), (-hb, 2.10),
        (-hw, 1.40), (-hw, ef),
    ]
    pts = [App.Vector(x, -0.5 * length, z) for x, z in xz]
    pts.append(pts[0])
    diff = Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0.0, length, 0.0))
    for ys in (-44.0, 0.0, +44.0):
        diff = diff.cut(Part.makeBox(16.0, 2.0, 4.0, App.Vector(-8.0, ys - 1.0, 1.50)))
    diff = diff.cut(Part.makeBox(3.2, 2.4, 6.0, App.Vector(-1.6, 0.5 * length - 1.5, -0.5)))
    return diff


def main() -> None:
    with open(METRICS_PATH, "r", encoding="utf-8") as fh:
        m = json.load(fh)
    for name, shp in (
        ("polk_cs10_v5_rear_lip", build_rear_lip(m["parameters"], m["tolerances"])),
        ("polk_cs10_v5_tie_bar", build_tie_bar(m["layout"], m["tolerances"])),
        ("polk_cs10_v5_bot_diffuser", build_bot_diffuser(m["tolerances"])),
    ):
        out = os.path.join(EXPORTS_DIR, f"{name}.step")
        shp.exportStep(out)
        print(f"[STEP] {name}: valid={shp.isValid()} vol={shp.Volume/1000:.2f} cm3")


main()
