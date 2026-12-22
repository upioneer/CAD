#!/usr/bin/env python3
"""
Rasterize dark schematic preview.svg files to crisp 640 px wide PNG thumbnails
using Microsoft Edge headless and Pillow Lanczos downsampling.

Usage:
    python project_details/playbooks/svg_to_png.py <input.svg> <output.png> [--width 640]
"""

import argparse
import os
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def _find_edge():
    for path in EDGE_CANDIDATES:
        if os.path.exists(path):
            return path
    raise FileNotFoundError("Microsoft Edge executable not found in standard paths.")


def _parse_svg_dims(svg_text):
    root = ET.fromstring(svg_text)
    vb = root.attrib.get("viewBox")
    if vb:
        parts = [float(p) for p in re.split(r"[\s,]+", vb.strip()) if p]
        if len(parts) == 4:
            return parts[2], parts[3]

    def _num(val, default):
        if not val:
            return default
        m = re.match(r"^\s*([0-9.]+)", val)
        return float(m.group(1)) if m else default

    return _num(root.attrib.get("width"), 700.0), _num(root.attrib.get("height"), 700.0)


def convert_svg_to_png(svg_path, png_path, target_width=640):
    svg_path = Path(svg_path).resolve()
    png_path = Path(png_path).resolve()
    png_path.parent.mkdir(parents=True, exist_ok=True)

    svg_text = svg_path.read_text(encoding="utf-8")
    vb_w, vb_h = _parse_svg_dims(svg_text)

    # Render at 2x target width for crisp text and strokes, then downsample cleanly.
    render_w = max(int(target_width * 2), int(round(vb_w)))
    render_h = int(round(render_w * (vb_h / vb_w)))

    edge_exe = _find_edge()

    with tempfile.TemporaryDirectory() as tmpdir:
        html_path = Path(tmpdir) / "wrapper.html"
        raw_png = Path(tmpdir) / "raw.png"
        # Embed SVG inline via file URI object or img for clean scaling without scrollbars.
        svg_uri = svg_path.as_uri()
        html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  html, body {{
    margin: 0;
    padding: 0;
    width: {render_w}px;
    height: {render_h}px;
    overflow: hidden;
    background: #0a0a0c;
  }}
  img {{
    display: block;
    width: {render_w}px;
    height: {render_h}px;
  }}
</style>
</head>
<body><img src="{svg_uri}" alt="schematic"></body>
</html>
"""
        html_path.write_text(html, encoding="utf-8")
        cmd = [
            edge_exe,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            f"--window-size={render_w},{render_h}",
            f"--screenshot={str(raw_png)}",
            html_path.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if not raw_png.exists():
            raise RuntimeError(
                f"Edge screenshot failed (code {res.returncode}): {res.stderr.strip()}"
            )

        with Image.open(raw_png) as im:
            rgb = im.convert("RGB")
            # Edge headless sometimes pads slightly at window borders; crop exact render box
            if rgb.size[0] >= render_w and rgb.size[1] >= render_h:
                rgb = rgb.crop((0, 0, render_w, render_h))
            out_h = int(round(target_width * (vb_h / vb_w)))
            resized = rgb.resize((target_width, out_h), Image.Resampling.LANCZOS)
            resized.save(png_path, format="PNG", optimize=True)
            print(f"[svg_to_png] wrote {png_path} ({target_width}x{out_h})")


def main():
    parser = argparse.ArgumentParser(description="Convert preview.svg to dark PNG schematic.")
    parser.add_argument("input_svg", help="Path to source SVG file")
    parser.add_argument("output_png", help="Path to output PNG file")
    parser.add_argument("--width", type=int, default=640, help="Target PNG width in px")
    args = parser.parse_args()
    convert_svg_to_png(args.input_svg, args.output_png, target_width=args.width)


if __name__ == "__main__":
    main()
