#!/usr/bin/env python3
"""
Live script: Polk Audio CS10 v5 diffuser-free deep recessed LED speaker stand.

Run this file ONCE inside the FreeCAD GUI (Macro -> Macros... -> Run, or
paste into the Python console). Saving polk_cs10_v5_step_freecad.py then
rebuilds the B-Rep STEP model live in the 3D viewport.
"""

import os
import sys

LABEL = "polk_cs10_speaker_stand"
TARGET_RELATIVE = os.path.join("src", "polk-cs10-speaker-stand", "v5_deep_recessed_led", "polk_cs10_v5_step_freecad.py")
TARGET_FALLBACK = r"C:\dev\Projects\CAD\src\polk-cs10-speaker-stand\v5_deep_recessed_led\polk_cs10_v5_step_freecad.py"


def _live_dir():
    try:
        return os.path.dirname(os.path.abspath(__file__))
    except Exception:
        return r"C:\dev\Projects\CAD\src\live"


LIVE_DIR = _live_dir()
if LIVE_DIR not in sys.path:
    sys.path.insert(0, LIVE_DIR)

REPO_ROOT = os.path.dirname(os.path.dirname(LIVE_DIR))

from live_core import watch  # noqa: E402

watch(LABEL, [os.path.join(REPO_ROOT, TARGET_RELATIVE), TARGET_FALLBACK])
