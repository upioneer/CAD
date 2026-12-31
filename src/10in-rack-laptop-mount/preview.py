#!/usr/bin/env python3
"""
Dark Technical Orthographic Schematic: 10in Rack Top-Handle Laptop Mount
Generates preview.svg comparing Option A (below-seam compliant drop-in) vs
Option B (quick-flip top-lid locking swing-arm) on the Tecmojo 10" 12U rack
with Lenovo ThinkPad T14 Gen 4 (21HE).

Usage:
  python src/10in-rack-laptop-mount/preview.py
"""

from __future__ import annotations

import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_SVG = os.path.join(HERE, "preview.svg")

# Palette matching repository dark technical schematic standard
BG = "#0a0a0c"
CARD = "#111318"
GRID = "#1c212b"
EDGE = "#cbd5e1"
MUTED = "#7e8ca2"
CYAN = "#22d3ee"
TEAL = "#14b8a6"
AMBER = "#f59e0b"
PLUM = "#c084fc"
GREEN = "#34d399"
SLATE = "#475569"


def dim_h(x1: float, x2: float, y: float, label: str, col: str = CYAN, above: bool = True, ext_y: float | None = None) -> str:
    out = []
    if ext_y is not None:
        out.append(f'<line x1="{x1:.1f}" y1="{ext_y:.1f}" x2="{x1:.1f}" y2="{y + (4 if y > ext_y else -4):.1f}" stroke="{col}" stroke-width="0.6" stroke-dasharray="2,2" opacity="0.55"/>')
        out.append(f'<line x1="{x2:.1f}" y1="{ext_y:.1f}" x2="{x2:.1f}" y2="{y + (4 if y > ext_y else -4):.1f}" stroke="{col}" stroke-width="0.6" stroke-dasharray="2,2" opacity="0.55"/>')
    out.append(f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{col}" stroke-width="0.9"/>')
    out.append(f'<path d="M {x1+5:.1f},{y-2.5:.1f} L {x1:.1f},{y:.1f} L {x1+5:.1f},{y+2.5:.1f}" fill="none" stroke="{col}" stroke-width="0.9"/>')
    out.append(f'<path d="M {x2-5:.1f},{y-2.5:.1f} L {x2:.1f},{y:.1f} L {x2-5:.1f},{y+2.5:.1f}" fill="none" stroke="{col}" stroke-width="0.9"/>')
    ty = y - 5 if above else y + 11
    out.append(f'<text x="{0.5*(x1+x2):.1f}" y="{ty:.1f}" text-anchor="middle" font-size="9.5" fill="{col}" font-family="Consolas, monospace">{label}</text>')
    return "\n".join(out)


def dim_v(y1: float, y2: float, x: float, label: str, col: str = AMBER, side: str = "right") -> str:
    out = [
        f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="0.9"/>',
        f'<path d="M {x-2.5:.1f},{y1+5:.1f} L {x:.1f},{y1:.1f} L {x+2.5:.1f},{y1+5:.1f}" fill="none" stroke="{col}" stroke-width="0.9"/>',
        f'<path d="M {x-2.5:.1f},{y2-5:.1f} L {x:.1f},{y2:.1f} L {x+2.5:.1f},{y2-5:.1f}" fill="none" stroke="{col}" stroke-width="0.9"/>',
    ]
    tx = x + 6 if side == "right" else x - 6
    anc = "start" if side == "right" else "end"
    out.append(f'<text x="{tx:.1f}" y="{0.5*(y1+y2)+3:.1f}" text-anchor="{anc}" font-size="9" fill="{col}" font-family="Consolas, monospace">{label}</text>')
    return "\n".join(out)


def generate_svg() -> str:
    W, H = 960, 740
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        f'<rect width="{W}" height="{H}" fill="{BG}"/>',
        # Header
        f'<text x="28" y="32" font-size="16" font-weight="bold" fill="#f1f5f9" font-family="Consolas, monospace">10in RACK TOP-HANDLE LAPTOP MOUNT  //  OPTION A vs OPTION B</text>',
        f'<text x="28" y="50" font-size="10.5" fill="{MUTED}" font-family="Consolas, monospace">TECMOJO 10&quot; 12U (4x M4x14mm, 254x131mm)  |  THINKPAD T14 GEN 4 (21HE, 317.7x226.9x17.9mm)  |  ALIEN METER 80%</text>',
        f'<line x1="28" y1="60" x2="{W-28}" y2="60" stroke="{GRID}" stroke-width="1.2"/>',
    ]

    # ------------------------------------------------------------------
    # PANEL 1: FRONT ELEVATION (Full width: Option A Left vs Option B Right)
    # ------------------------------------------------------------------
    parts.append(f'<rect x="28" y="72" width="904" height="275" rx="6" fill="{CARD}" stroke="{GRID}" stroke-width="1.2"/>')
    parts.append(f'<text x="42" y="92" font-size="11" font-weight="bold" fill="{CYAN}" font-family="Consolas, monospace">FRONT ELEVATION  //  AIRFLOW PLENUM &amp; OPTION A (LEFT) vs OPTION B (RIGHT)</text>')

    sc = 1.90
    cx = 480.0
    z0_y = 258.0  # Rack top surface Z = 0

    def fx(x_mm: float) -> float:
        return cx + x_mm * sc

    def fz(z_mm: float) -> float:
        return z0_y - z_mm * sc

    # Tecmojo 10" 12U top panel (X = -140..+140, below Z=0)
    parts.append(f'<rect x="{fx(-140):.1f}" y="{fz(0):.1f}" width="{280*sc:.1f}" height="28" rx="2" fill="#181c24" stroke="{SLATE}" stroke-width="1.2"/>')
    parts.append(f'<text x="{cx:.1f}" y="{fz(0)+18:.1f}" text-anchor="middle" font-size="9" fill="{MUTED}" font-family="Consolas, monospace">TECMOJO 10&quot; 12U TOP PLATE  (~280 mm)  -  UNDER-MOUNTED UPWARD FANS</text>')

    # Upward fan airflow arrows in open 226 mm central bay
    for ax in (-86, -52, -18, 18, 52, 86):
        px = fx(ax)
        parts.append(f'<line x1="{px:.1f}" y1="{fz(0)+1:.1f}" x2="{px:.1f}" y2="{fz(13.2):.1f}" stroke="{TEAL}" stroke-width="1.2" stroke-dasharray="3,2" opacity="0.8"/>')
        parts.append(f'<path d="M {px-3.5:.1f},{fz(10.0):.1f} L {px:.1f},{fz(13.8):.1f} L {px+3.5:.1f},{fz(10.0):.1f}" fill="none" stroke="{TEAL}" stroke-width="1.2"/>')
    parts.append(f'<text x="{cx:.1f}" y="{fz(7.2):.1f}" text-anchor="middle" font-size="9" fill="{TEAL}" font-family="Consolas, monospace">OPEN 226.0 mm CENTER FAN BAY</text>')

    # Bolt centerlines X = +-127
    for bx in (-127.0, +127.0):
        px = fx(bx)
        parts.append(f'<line x1="{px:.1f}" y1="{fz(0)+30:.1f}" x2="{px:.1f}" y2="{fz(12):.1f}" stroke="{AMBER}" stroke-width="0.9" stroke-dasharray="3,2"/>')
        # M4 bolt head underneath
        parts.append(f'<rect x="{px-4:.1f}" y="{fz(0)+28:.1f}" width="8" height="4" fill="{AMBER}"/>')

    # Option A Left biomimetic cradle profile (X=-165..-113)
    optA_path = (
        f'M {fx(-136.5):.1f},{fz(0):.1f} L {fx(-117.5):.1f},{fz(0):.1f} '
        f'L {fx(-117.5):.1f},{fz(6.0):.1f} Q {fx(-118):.1f},{fz(12):.1f} {fx(-113):.1f},{fz(15):.1f} '
        f'L {fx(-159.15):.1f},{fz(15):.1f} L {fx(-159.15):.1f},{fz(21.5):.1f} '
        f'L {fx(-165.0):.1f},{fz(21.5):.1f} L {fx(-165.0):.1f},{fz(12.0):.1f} '
        f'Q {fx(-148):.1f},{fz(7.5):.1f} {fx(-136.5):.1f},{fz(0):.1f} Z'
    )
    parts.append(f'<path d="{optA_path}" fill="#283548" stroke="{CYAN}" stroke-width="1.3"/>')
    # Lightening cutout inside flying buttress
    parts.append(f'<ellipse cx="{fx(-144):.1f}" cy="{fz(9.5):.1f}" rx="12" ry="4.5" transform="rotate(-32 {fx(-144):.1f} {fz(9.5):.1f})" fill="{CARD}" stroke="{CYAN}" stroke-width="0.7" opacity="0.8"/>')
    # Compliant flex finger nib callout
    parts.append(f'<rect x="{fx(-159.15):.1f}" y="{fz(20.5):.1f}" width="3.5" height="8" rx="1.2" fill="{GREEN}"/>')

    # Option B Right biomimetic cradle + double-ear clevis + Quick-Flip latch
    optB_path = (
        f'M {fx(136.5):.1f},{fz(0):.1f} L {fx(117.5):.1f},{fz(0):.1f} '
        f'L {fx(117.5):.1f},{fz(6.0):.1f} Q {fx(118):.1f},{fz(12):.1f} {fx(113):.1f},{fz(15):.1f} '
        f'L {fx(159.15):.1f},{fz(15):.1f} L {fx(159.15):.1f},{fz(21.5):.1f} '
        f'L {fx(165.0):.1f},{fz(21.5):.1f} L {fx(165.0):.1f},{fz(12.0):.1f} '
        f'Q {fx(148):.1f},{fz(7.5):.1f} {fx(136.5):.1f},{fz(0):.1f} Z'
    )
    parts.append(f'<path d="{optB_path}" fill="#283548" stroke="{PLUM}" stroke-width="1.3"/>')
    parts.append(f'<ellipse cx="{fx(144):.1f}" cy="{fz(9.5):.1f}" rx="12" ry="4.5" transform="rotate(32 {fx(144):.1f} {fz(9.5):.1f})" fill="{CARD}" stroke="{PLUM}" stroke-width="0.7" opacity="0.8"/>')
    # Clevis ear
    parts.append(f'<rect x="{fx(165.0):.1f}" y="{fz(25.0):.1f}" width="{8.8*sc:.1f}" height="{9.0*sc:.1f}" rx="3" fill="#3a2c4a" stroke="{PLUM}" stroke-width="1.1"/>')
    parts.append(f'<circle cx="{fx(169.8):.1f}" cy="{fz(21.0):.1f}" r="3.2" fill="{BG}" stroke="{PLUM}" stroke-width="1.0"/>')
    # Locked quick-flip latch C-arm
    latch_l = (
        f'M {fx(173.8):.1f},{fz(21.0):.1f} L {fx(173.6):.1f},{fz(33.5):.1f} '
        f'L {fx(168.0):.1f},{fz(37.8):.1f} L {fx(144.85):.1f},{fz(37.8):.1f} '
        f'L {fx(144.85):.1f},{fz(33.4):.1f} L {fx(166.0):.1f},{fz(33.4):.1f} '
        f'L {fx(166.0):.1f},{fz(21.0):.1f} Z'
    )
    parts.append(f'<path d="{latch_l}" fill="#0f3d3e" stroke="{TEAL}" stroke-width="1.4"/>')
    # Dashed open latch flip arc (135 deg outward)
    parts.append(f'<path d="M {fx(169.8):.1f},{fz(37.5):.1f} A 34 34 0 0 1 {fx(196):.1f},{fz(26):.1f}" fill="none" stroke="{TEAL}" stroke-width="1.1" stroke-dasharray="4,3"/>')
    parts.append(f'<text x="{fx(184):.1f}" y="{fz(44):.1f}" font-size="8.5" fill="{TEAL}" font-family="Consolas, monospace">135° FLIP OPEN</text>')

    # ThinkPad T14 Gen 4 (21HE) silhouette (X = -158.85..+158.85, Z = 15.0..32.9)
    parts.append(f'<rect x="{fx(-158.85):.1f}" y="{fz(32.9):.1f}" width="{317.7*sc:.1f}" height="{17.9*sc:.1f}" rx="2.5" fill="#1e293b" fill-opacity="0.58" stroke="{EDGE}" stroke-width="1.3"/>')
    # Lid parting seam at Z = 26.5
    parts.append(f'<line x1="{fx(-158.85):.1f}" y1="{fz(26.5):.1f}" x2="{fx(158.85):.1f}" y2="{fz(26.5):.1f}" stroke="{AMBER}" stroke-width="0.9" stroke-dasharray="5,3"/>')
    parts.append(f'<text x="{cx:.1f}" y="{fz(22.0):.1f}" text-anchor="middle" font-size="9.5" fill="{EDGE}" font-family="Consolas, monospace">THINKPAD T14 GEN 4 (317.7 x 17.9 mm)  |  SEAM ~Z 26.5 mm</text>')

    # Labels Option A / Option B
    parts.append(f'<text x="{fx(-142):.1f}" y="{fz(42):.1f}" text-anchor="middle" font-size="9.5" font-weight="bold" fill="{GREEN}" font-family="Consolas, monospace">OPTION A: COMPLIANT DROP-IN</text>')
    parts.append(f'<text x="{fx(-142):.1f}" y="{fz(37):.1f}" text-anchor="middle" font-size="8" fill="{MUTED}" font-family="Consolas, monospace">Zero latches | Free 180° lid</text>')
    parts.append(f'<text x="{fx(135):.1f}" y="{fz(48):.1f}" text-anchor="middle" font-size="9.5" font-weight="bold" fill="{PLUM}" font-family="Consolas, monospace">OPTION B: QUICK-FLIP LOCK ARM</text>')
    parts.append(f'<text x="{fx(135):.1f}" y="{fz(43):.1f}" text-anchor="middle" font-size="8" fill="{MUTED}" font-family="Consolas, monospace">+0.5 mm clear over closed lid</text>')

    # Front dimensions
    parts.append(dim_h(fx(-158.85), fx(158.85), 118.0, "317.7 mm LAPTOP WIDTH  (18.9 mm overhang/side)", EDGE, above=True, ext_y=fz(32.9)))
    parts.append(dim_h(fx(-127.0), fx(127.0), 305.0, "254.0 mm (10.0 in) HANDLE BOLT C-TO-C  (SLOTTED 251..257)", AMBER, above=False, ext_y=fz(0)+32))
    parts.append(dim_v(fz(15.0), fz(0.0), fx(-165.0) - 18, "15.0", CYAN, side="left"))
    parts.append(f'<text x="{fx(-165.0)-24:.1f}" y="{fz(7.5)+12:.1f}" text-anchor="end" font-size="7.5" fill="{CYAN}" font-family="Consolas, monospace">(0.59&quot;)</text>')
    parts.append(dim_v(fz(21.5), fz(15.0), fx(-165.0) - 18, "6.5 LIP", GREEN, side="left"))

    # ------------------------------------------------------------------
    # PANEL 2: SIDE ELEVATION (Left cradle + open port bay + 120° lid sweep)
    # ------------------------------------------------------------------
    parts.append(f'<rect x="28" y="362" width="520" height="348" rx="6" fill="{CARD}" stroke="{GRID}" stroke-width="1.2"/>')
    parts.append(f'<text x="42" y="382" font-size="11" font-weight="bold" fill="{CYAN}" font-family="Consolas, monospace">SIDE ELEVATION  //  162 mm PORT BAY &amp; 120° LID SWEEP</text>')

    ssc = 1.65
    sy_cx = 285.0
    sz0 = 640.0

    def sy(y_mm: float) -> float:
        return sy_cx + y_mm * ssc

    def sz(z_mm: float) -> float:
        return sz0 - z_mm * ssc

    # Rack top deck
    parts.append(f'<rect x="{sy(-100):.1f}" y="{sz(0):.1f}" width="{200*ssc:.1f}" height="20" fill="#181c24" stroke="{SLATE}" stroke-width="1.1"/>')
    # Handle bolt axes
    for by in (-65.5, +65.5):
        parts.append(f'<line x1="{sy(by):.1f}" y1="{sz(0)+24:.1f}" x2="{sy(by):.1f}" y2="{sz(14):.1f}" stroke="{AMBER}" stroke-width="0.9" stroke-dasharray="3,2"/>')
        parts.append(f'<rect x="{sy(by)-3.5:.1f}" y="{sz(0)+20:.1f}" width="7" height="4" fill="{AMBER}"/>')

    # Biomimetic side arch profile
    side_poly = (
        f'M {sy(-76):.1f},{sz(0):.1f} L {sy(-55):.1f},{sz(0):.1f} '
        f'L {sy(-55):.1f},{sz(6):.1f} Q {sy(0):.1f},{sz(14.5):.1f} {sy(55):.1f},{sz(6):.1f} '
        f'L {sy(55):.1f},{sz(0):.1f} L {sy(76):.1f},{sz(0):.1f} '
        f'Q {sy(96):.1f},{sz(9):.1f} {sy(118):.1f},{sz(12):.1f} '
        f'L {sy(118):.1f},{sz(21.5):.1f} L {sy(86):.1f},{sz(21.5):.1f} '
        f'L {sy(86):.1f},{sz(15):.1f} L {sy(-76):.1f},{sz(15):.1f} '
        f'L {sy(-76):.1f},{sz(21.5):.1f} L {sy(-118):.1f},{sz(21.5):.1f} '
        f'L {sy(-118):.1f},{sz(12):.1f} Q {sy(-96):.1f},{sz(9):.1f} {sy(-76):.1f},{sz(0):.1f} Z'
    )
    parts.append(f'<path d="{side_poly}" fill="#283548" stroke="{CYAN}" stroke-width="1.2"/>')
    # Side cathedral arch exhaust window
    parts.append(f'<path d="M {sy(-46):.1f},{sz(0.8):.1f} Q {sy(0):.1f},{sz(12.2):.1f} {sy(46):.1f},{sz(0.8):.1f} Z" fill="{CARD}" stroke="{TEAL}" stroke-width="0.9"/>')
    parts.append(f'<text x="{sy(0):.1f}" y="{sz(3.5):.1f}" text-anchor="middle" font-size="8" fill="{TEAL}" font-family="Consolas, monospace">EXHAUST ARCH</text>')

    # Closed ThinkPad side body
    parts.append(f'<rect x="{sy(-113.45):.1f}" y="{sz(32.9):.1f}" width="{226.9*ssc:.1f}" height="{17.9*ssc:.1f}" rx="2" fill="#1e293b" fill-opacity="0.55" stroke="{EDGE}" stroke-width="1.2"/>')
    # Open 115 deg lid ghost (hinge at Y=+110, Z=27)
    hx, hy = sy(110.0), sz(27.0)
    lid_len = 226.9 * ssc * 0.50  # compressed vertically inside panel while preserving angle label
    import math
    ang_rad = math.radians(115.0)
    lx = hx - lid_len * math.cos(math.pi - ang_rad)
    ly = hy - lid_len * math.sin(math.pi - ang_rad)
    parts.append(f'<line x1="{hx:.1f}" y1="{hy:.1f}" x2="{lx:.1f}" y2="{ly:.1f}" stroke="{PLUM}" stroke-width="3.2" stroke-linecap="round" opacity="0.72"/>')
    parts.append(f'<path d="M {sy(-10):.1f},{sz(32.9):.1f} A 145 145 0 0 1 {lx+6:.1f},{ly+14:.1f}" fill="none" stroke="{PLUM}" stroke-width="1.0" stroke-dasharray="4,3" opacity="0.75"/>')
    parts.append(f'<text x="{lx-8:.1f}" y="{ly-6:.1f}" text-anchor="end" font-size="8.5" fill="{PLUM}" font-family="Consolas, monospace">120° LID SWEEP CLEAR (0.000 mm³)</text>')
    parts.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="3.5" fill="{AMBER}"/>')

    # Side dimensions
    parts.append(dim_h(sy(-76.0), sy(+86.0), sz(42.0), "162.0 mm OPEN PORT &amp; EXHAUST BAY", GREEN, above=True, ext_y=sz(21.5)))
    parts.append(dim_h(sy(-113.45), sy(+113.45), sz(62.0), "226.9 mm LAPTOP DEPTH", EDGE, above=True, ext_y=sz(32.9)))
    parts.append(dim_h(sy(-65.5), sy(+65.5), sz0 + 36, "131.0 mm C-TO-C  (SLOTTED 126..136 mm)", AMBER, above=False, ext_y=sz0+22))
    parts.append(f'<text x="{sy(-97):.1f}" y="{sz(25):.1f}" text-anchor="middle" font-size="7.5" fill="{MUTED}" font-family="Consolas, monospace">FRONT</text>')
    parts.append(f'<text x="{sy(102):.1f}" y="{sz(25):.1f}" text-anchor="middle" font-size="7.5" fill="{MUTED}" font-family="Consolas, monospace">HINGE</text>')

    # ------------------------------------------------------------------
    # PANEL 3: TOP PLAN VIEW (Single Left Cradle Detail)
    # ------------------------------------------------------------------
    parts.append(f'<rect x="564" y="362" width="368" height="348" rx="6" fill="{CARD}" stroke="{GRID}" stroke-width="1.2"/>')
    parts.append(f'<text x="578" y="382" font-size="11" font-weight="bold" fill="{CYAN}" font-family="Consolas, monospace">PLAN DETAIL  //  LEFT CRADLE</text>')

    psc = 1.15
    px0 = 815.0  # X = 0 mapped left-ward off panel; reference X = -113 at right side
    py0 = 540.0

    def p_x(x_mm: float) -> float:
        return 755.0 + (x_mm - (-139.0)) * 2.25

    def p_y(y_mm: float) -> float:
        return py0 + y_mm * psc

    # Cradle footprint outline
    parts.append(f'<rect x="{p_x(-165):.1f}" y="{p_y(-118):.1f}" width="{52*2.25:.1f}" height="{236*psc:.1f}" rx="8" fill="#18202d" stroke="{CYAN}" stroke-width="1.2"/>')
    # Corner lips (front & rear L wraps)
    parts.append(f'<path d="M {p_x(-165):.1f},{p_y(-76):.1f} L {p_x(-159.15):.1f},{p_y(-76):.1f} L {p_x(-159.15):.1f},{p_y(-113.75):.1f} L {p_x(-140.85):.1f},{p_y(-113.75):.1f} L {p_x(-140.85):.1f},{p_y(-118):.1f} L {p_x(-165):.1f},{p_y(-118):.1f} Z" fill="#2c3f58" stroke="{GREEN}" stroke-width="1.0"/>')
    parts.append(f'<path d="M {p_x(-165):.1f},{p_y(86):.1f} L {p_x(-159.15):.1f},{p_y(86):.1f} L {p_x(-159.15):.1f},{p_y(113.75):.1f} L {p_x(-142.85):.1f},{p_y(113.75):.1f} L {p_x(-142.85):.1f},{p_y(118):.1f} L {p_x(-165):.1f},{p_y(118):.1f} Z" fill="#2c3f58" stroke="{GREEN}" stroke-width="1.0"/>')

    # Dual-axis slotted M4 bolt pads
    for by in (-65.5, +65.5):
        parts.append(f'<rect x="{p_x(-133.6):.1f}" y="{p_y(by-7.6):.1f}" width="{13.2*2.25:.1f}" height="{15.2*psc:.1f}" rx="3" fill="#0f172a" stroke="{AMBER}" stroke-width="0.9"/>')
        parts.append(f'<rect x="{p_x(-130.7):.1f}" y="{p_y(by-4.7):.1f}" width="{7.4*2.25:.1f}" height="{9.4*psc:.1f}" rx="4" fill="{BG}" stroke="{AMBER}" stroke-width="1.1"/>')

    # Silicone anti-slip pad recesses
    for sy_r in (-107.0, +95.0):
        parts.append(f'<rect x="{p_x(-150):.1f}" y="{p_y(sy_r):.1f}" width="{20*2.25:.1f}" height="{12*psc:.1f}" rx="2" fill="#0b3b3d" stroke="{TEAL}" stroke-width="0.9"/>')

    # Compliant flex fingers
    parts.append(f'<rect x="{p_x(-160.6):.1f}" y="{p_y(-101):.1f}" width="{1.45*2.25:.1f}" height="{14*psc:.1f}" fill="{GREEN}"/>')
    parts.append(f'<rect x="{p_x(-160.6):.1f}" y="{p_y(93):.1f}" width="{1.45*2.25:.1f}" height="{12*psc:.1f}" fill="{GREEN}"/>')

    # Option B dashed clevis location
    parts.append(f'<rect x="{p_x(-173.8):.1f}" y="{p_y(-104):.1f}" width="{8.8*2.25:.1f}" height="{16*psc:.1f}" rx="2" fill="none" stroke="{PLUM}" stroke-width="1.0" stroke-dasharray="3,2"/>')

    # Lightening windows
    parts.append(f'<rect x="{p_x(-126.5):.1f}" y="{p_y(-108.5):.1f}" width="{7*2.25:.1f}" height="{25*psc:.1f}" rx="4" fill="{BG}" stroke="{CYAN}" stroke-width="0.7"/>')
    parts.append(f'<rect x="{p_x(-126.5):.1f}" y="{p_y(93.5):.1f}" width="{7*2.25:.1f}" height="{17*psc:.1f}" rx="4" fill="{BG}" stroke="{CYAN}" stroke-width="0.7"/>')

    # Plan callouts
    parts.append(f'<text x="836" y="{p_y(-65.5)+3:.1f}" font-size="8.2" fill="{AMBER}" font-family="Consolas, monospace">M4 SLOT (7.4x9.4)</text>')
    parts.append(f'<text x="836" y="{p_y(-65.5)+14:.1f}" font-size="7.5" fill="{MUTED}" font-family="Consolas, monospace">+13.2x15.2 pocket</text>')
    parts.append(f'<text x="836" y="{p_y(-100):.1f}" font-size="8" fill="{TEAL}" font-family="Consolas, monospace">SILICONE PAD</text>')
    parts.append(f'<text x="836" y="{p_y(-89):.1f}" font-size="7.5" fill="{MUTED}" font-family="Consolas, monospace">20x12x1.0 recess</text>')
    parts.append(f'<text x="836" y="{p_y(0):.1f}" font-size="8.2" fill="{EDGE}" font-family="Consolas, monospace">OPEN 162 mm</text>')
    parts.append(f'<text x="836" y="{p_y(0)+11:.1f}" font-size="7.5" fill="{MUTED}" font-family="Consolas, monospace">PORT/EXHAUST BAY</text>')
    parts.append(f'<text x="{p_x(-176):.1f}" y="{p_y(-110):.1f}" text-anchor="end" font-size="7.8" fill="{PLUM}" font-family="Consolas, monospace">OPT B</text>')
    parts.append(f'<text x="{p_x(-176):.1f}" y="{p_y(-100):.1f}" text-anchor="end" font-size="7.5" fill="{PLUM}" font-family="Consolas, monospace">M3 CLEVIS</text>')
    parts.append(f'<text x="580" y="696" font-size="8.2" fill="{GREEN}" font-family="Consolas, monospace">GREEN = FLEX GRIP NIBS (0.25mm)   PURPLE = OPT B CLEVIS</text>')

    parts.append("</svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    svg = generate_svg()
    with open(OUT_SVG, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"[preview.py] Wrote {OUT_SVG} ({len(svg)} bytes)")
