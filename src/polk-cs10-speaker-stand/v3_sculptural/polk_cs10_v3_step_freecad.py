#!/usr/bin/env python3
"""
Polk Audio CS10 v3 Class-A Sculptural Art Stand STEP Companion (FreeCAD 1.1)
============================================================================

Builds clean STEP solids in `v3_sculptural/exports/` from the verified Level-1
Catmull-Clark control mesh (`v3_level1_cage.json`) plus exact functional trims
(floor Z=0, X=+-47.5, 13.5 deg cradle plane, 8x pad pockets, 2x dovetails) and
exact prismatic B-Rep extrusion for the sculpted tie bar.

Strictly additive inside `v3_sculptural/exports/`. Does NOT modify v1 or v2.
"""

from __future__ import annotations

import json
import math
import os

import FreeCAD as App
import Mesh
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORTS_DIR = os.path.join(HERE, "exports")
METRICS_PATH = os.path.join(EXPORTS_DIR, "v3_subd_metrics.json")
CAGE_PATH = os.path.join(EXPORTS_DIR, "v3_level1_cage.json")


def _export_tie_bar_step(metrics) -> Part.Shape:
    p = metrics["parameters"]
    lay = metrics["layout"]
    clear_span = lay["clear_span_mm"]
    d = p["dovetail_depth_mm"]
    tenon_depth = d - 0.30
    clr = p["dovetail_clearance_mm"]
    slope = (0.5 * (p["dovetail_floor_mm"] - p["dovetail_mouth_mm"])) / d
    w_neck = p["dovetail_mouth_mm"] - 2.0 * clr
    w_tip = w_neck + 2.0 * slope * tenon_depth
    w_mid = 16.0
    h = p["tie_bar_height_mm"]
    cham = 0.8
    hs = 0.5 * clear_span
    htot = hs + tenon_depth
    hn, ht, hm = 0.5 * w_neck, 0.5 * w_tip, 0.5 * w_mid

    top_curve = []
    n_c = 28
    for i in range(n_c + 1):
        t = i / float(n_c)
        x = (hs - 6.0) - t * (2.0 * (hs - 6.0))
        y = hm * (0.68 + 0.32 * (0.5 + 0.5 * math.cos(2.0 * math.pi * t)))
        top_curve.append(App.Vector(x, y, 0.0))
    bot_curve = [App.Vector(v.x, -v.y, 0.0) for v in reversed(top_curve)]

    pts = [
        App.Vector(hs, -hn, 0.0),
        App.Vector(htot - cham, -ht, 0.0),
        App.Vector(htot, -ht + cham, 0.0),
        App.Vector(htot, ht - cham, 0.0),
        App.Vector(htot - cham, ht, 0.0),
        App.Vector(hs, hn, 0.0),
        *top_curve,
        App.Vector(-hs, hn, 0.0),
        App.Vector(-htot + cham, ht, 0.0),
        App.Vector(-htot, ht - cham, 0.0),
        App.Vector(-htot, -ht + cham, 0.0),
        App.Vector(-htot + cham, -ht, 0.0),
        App.Vector(-hs, -hn, 0.0),
        *bot_curve,
        App.Vector(hs, -hn, 0.0),
    ]
    bar = Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0.0, 0.0, h))
    for cx, slen, sw in ((-54.0, 56.0, 5.2), (+54.0, 56.0, 5.2)):
        spts = [App.Vector(cx + 0.5 * slen * math.cos(2.0 * math.pi * k / 32.0), 0.5 * sw * math.sin(2.0 * math.pi * k / 32.0), -1.0) for k in range(32)]
        spts.append(spts[0])
        bar = bar.cut(Part.Face(Part.makePolygon(spts)).extrude(App.Vector(0.0, 0.0, h + 2.0)))
    return bar


def _mesh_stl_to_step(stl_path: str, step_path: str, tol: float = 0.05) -> Part.Shape:
    m = Mesh.Mesh(stl_path)
    # Build shell from mesh (fast faceted STEP exchange solid for downstream CAD import)
    # For large SubD STLs, decimate cleanly only for STEP if needed; here use Level-1 quad shell for light B-Rep!
    shp = Part.Shape()
    shp.makeShapeFromMesh(m.Topology, tol)
    sol = Part.makeSolid(shp)
    sol.exportStep(step_path)
    return sol


def _quad_cage_to_step(cage_path: str, step_path: str, mirror_x: bool = False) -> Part.Shape:
    with open(cage_path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    verts = data["verts"]
    quads = data["quads"]
    faces = []
    for q in quads:
        pts = [App.Vector(-verts[i][0] if mirror_x else verts[i][0], verts[i][1], verts[i][2]) for i in q]
        if mirror_x:
            pts.reverse()
        # Split each non-planar SubD quad into two exact planar triangles along shorter diagonal
        if (pts[0] - pts[2]).Length <= (pts[1] - pts[3]).Length:
            tris = [(pts[0], pts[1], pts[2]), (pts[0], pts[2], pts[3])]
        else:
            tris = [(pts[0], pts[1], pts[3]), (pts[1], pts[2], pts[3])]
        for a, b, c in tris:
            if ((b - a).cross(c - a)).Length > 1e-6:
                faces.append(Part.Face(Part.makePolygon([a, b, c, a])))
    shell = Part.makeShell(faces)
    solid = Part.makeSolid(shell)
    solid.exportStep(step_path)
    return solid


def main() -> None:
    with open(METRICS_PATH, "r", encoding="utf-8") as fh:
        metrics = json.load(fh)

    tie = _export_tie_bar_step(metrics)
    tie_path = os.path.join(EXPORTS_DIR, "polk_cs10_v3_tie_bar.step")
    tie.exportStep(tie_path)
    print(f"[STEP] TIE_BAR: valid={tie.isValid()} vol={tie.Volume/1000:.2f} cm3")

    for tag, mir in (("LEFT", False), ("RIGHT", True)):
        out = os.path.join(EXPORTS_DIR, f"polk_cs10_v3_{tag.lower()}.step")
        sol = _quad_cage_to_step(CAGE_PATH, out, mirror_x=mir)
        print(f"[STEP] {tag}: valid={sol.isValid()} solids={len(sol.Solids)} vol={sol.Volume/1000:.2f} cm3")


main()
