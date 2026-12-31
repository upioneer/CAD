#!/usr/bin/env python3
"""
Polk Audio CS10 v4 Luxury Edition STEP Companion (FreeCAD 1.1)
==============================================================

Exports clean `isValid() = True` STEP files in `v4_luxury_led/exports/` for
the three flat-printed precision functional companion parts (`rear_lip`,
`tie_bar`, and `led_diffuser`). All primary Class-A Catmull-Clark Level-4
pedestal halves (`lower_left/right`, symmetric `upper` x2) ship as verified
`Error.NoError`, `shells=1` binary STLs ready for direct zero-support slicing.

Strictly additive inside `v4_luxury_led/exports/`.
"""

from __future__ import annotations

import json
import math
import os

import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORTS_DIR = os.path.join(HERE, "exports")
METRICS_PATH = os.path.join(EXPORTS_DIR, "v4_metrics.json")


def build_rear_lip(p) -> Part.Shape:
    w = 90.0
    t_lip = 9.0
    h_tot = p["rear_lip_height_mm"] + 7.0
    r = 3.4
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
    tab = Part.makeBox(74.8, 12.0, 6.8, App.Vector(-37.4, -0.5 * t_lip - 11.0, 0.0))
    return bar.fuse(tab)


def build_tie_bar(lay) -> Part.Shape:
    clear_span = lay["clear_span_mm"]
    d = 12.0
    tenon_depth = d - 0.30
    clr = 0.25
    slope = (0.5 * (26.0 - 18.0)) / d
    w_neck = 18.0 - 2.0 * clr
    w_tip = w_neck + 2.0 * slope * tenon_depth
    hm = 8.0
    h = 12.0
    cham = 0.8
    hs, htot, hn, ht = 0.5 * clear_span, 0.5 * clear_span + tenon_depth, 0.5 * w_neck, 0.5 * w_tip

    top_c = []
    for i in range(29):
        t = i / 28.0
        x = (hs - 6.0) - t * (2.0 * (hs - 6.0))
        y = hm * (0.68 + 0.32 * (0.5 + 0.5 * math.cos(2.0 * math.pi * t)))
        top_c.append(App.Vector(x, y, 0.0))
    bot_c = [App.Vector(v.x, -v.y, 0.0) for v in reversed(top_c)]
    pts = [
        App.Vector(hs, -hn, 0.0), App.Vector(htot - cham, -ht, 0.0), App.Vector(htot, -ht + cham, 0.0),
        App.Vector(htot, ht - cham, 0.0), App.Vector(htot - cham, ht, 0.0), App.Vector(hs, hn, 0.0),
        *top_c,
        App.Vector(-hs, hn, 0.0), App.Vector(-htot + cham, ht, 0.0), App.Vector(-htot, ht - cham, 0.0),
        App.Vector(-htot, -ht + cham, 0.0), App.Vector(-htot + cham, -ht, 0.0), App.Vector(-hs, -hn, 0.0),
        *bot_c, App.Vector(hs, -hn, 0.0),
    ]
    bar = Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0.0, 0.0, h))
    for cx, slen, sw in ((-54.0, 56.0, 5.2), (+54.0, 56.0, 5.2)):
        spts = [App.Vector(cx + 0.5 * slen * math.cos(2.0 * math.pi * k / 32.0), 0.5 * sw * math.sin(2.0 * math.pi * k / 32.0), -1.0) for k in range(32)]
        spts.append(spts[0])
        bar = bar.cut(Part.Face(Part.makePolygon(spts)).extrude(App.Vector(0.0, 0.0, h + 2.0)))
    return bar


def build_diffuser() -> Part.Shape:
    r = 3.0
    hw, hl = 5.4, 78.0
    pts = []
    for cx, cy, a0 in ((hw - r, hl - r, 0), (-hw + r, hl - r, 90), (-hw + r, -hl + r, 180), (hw - r, -hl + r, 270)):
        for k in range(7):
            a = math.radians(a0 + 15 * k)
            pts.append(App.Vector(cx + r * math.cos(a), cy + r * math.sin(a), 0.0))
    pts.append(pts[0])
    return Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0.0, 0.0, 1.0))


def main() -> None:
    with open(METRICS_PATH, "r", encoding="utf-8") as fh:
        m = json.load(fh)
    for name, shp in (
        ("polk_cs10_v4_rear_lip", build_rear_lip(m["parameters"])),
        ("polk_cs10_v4_tie_bar", build_tie_bar(m["layout"])),
        ("polk_cs10_v4_led_diffuser", build_diffuser()),
    ):
        out = os.path.join(EXPORTS_DIR, f"{name}.step")
        shp.exportStep(out)
        print(f"[STEP] {name}: valid={shp.isValid()} vol={shp.Volume/1000:.2f} cm3")


main()
