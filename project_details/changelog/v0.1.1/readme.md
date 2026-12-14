# Release v0.1.1

Patch (`+0.0.1`) bugfix and CI maintenance release resolving physical USB C connector pass through clearance, eliminating floating retaining lip geometry around the collar notch across all 10 ThinkVision T24i Qi2 mount STLs, upgrading GitHub Actions workflows to Node.js 24 native actions, and ignoring `scratch/`.

## Fixed Defects (Root Cause & Resolution)

* **USB C Connector Channel Clearance (`src/thinkvision-qi2-mount/`)**:
  * **Root Cause**: Release `v0.1.0` sized the radial neck slot (`7.40 x 10.65 mm` with `0.45 mm` snap nibs) and rear cord channel (`5.40 x 6.40 mm` vaulted down to `2.20 mm` with `0.75 mm` snap nibs) only for the `4 mm` braided cord, physically blocking the `6.2 x 11.0 x 42.0 mm` USB C plug from passing through the collar and rear exit channel.
  * **Resolution**: Expanded every cable gap across all 10 mount variants by at least `+3.00 mm` to a `14.40 x 10.55 mm` collar and radial neck tunnel (`1.00 mm` solid front fascia) and an unobstructed `14.00 x 9.40 mm` rectangular open back cord and rear VHB wing exit trench (`>= +3.00 mm` margin over the connector flat, zero snap nibs), verified with automated `manifold3d` 3D boolean clearance checks against a `12.5 x 7.5 mm` virtual connector gauge (`0.000 mm3` collision).
* **Floating Retaining Lip Points Over Expanded Collar Notch (`src/thinkvision-qi2-mount/`)**:
  * **Root Cause**: Widening the collar slot to `14.40 mm` (`+/-7.20 mm`) exposed circular arc sagitta on the inner retaining lip (`29.075 mm` radius curving inward to `28.169 mm`) and bore wall (`29.625 mm` curving to `28.737 mm`). A flat cutter starting at `28.825 mm` left `0.656 mm` of sharp floating points (`22` to `33` vertices per model) overhanging both sides of the opening.
  * **Resolution**: Replaced the flat cutter with contoured `neck_lip_wall_cut` and `neck_floor_cut` booleans intersected cleanly with `CRADLE_OUTER_R_MM` (`33.625 mm`), clearing 100% of the retaining lip and bore wall across the `14.40 mm` width with zero outer fascia slit. Added an automated `collar_lip_gauge` 3D boolean check (`0.000 mm3` interference across all 10 variants) and verified `0` floating lip vertices across all 4 unique domains.

## CI & Repository Maintenance

* **Node.js 24 GitHub Actions Upgrade**: Upgraded [.github/workflows/ci.yml](../../../.github/workflows/ci.yml) (`actions/checkout@v7`, `actions/setup-python@v7`) and [.github/workflows/issue-triage.yml](../../../.github/workflows/issue-triage.yml) (`actions/github-script@v8`) to native Node.js 24 releases to eliminate Node.js 20 deprecation warnings.
* **Local Scratch Exclusion**: Added `scratch/` to [.gitignore](../../../.gitignore) so local inspection screenshots stay untracked.
* **Documentation Updates**: Updated [src/thinkvision-qi2-mount/readme.md](../../../src/thinkvision-qi2-mount/readme.md) and root [readme.md](../../../readme.md) with the updated channel clearances, volumes, bed contact areas, and boolean verification metrics.

## Visual Highlights

This is a parametric CAD repository without a TUI or web runtime, so static studio renders and closeups serve as visual release proof.

<img src="../../../src/thinkvision-qi2-mount/thumbnail.png" width="480" alt="ThinkVision T24i Qi2 Mounts v0.1.1">
<img src="../../../src/thinkvision-qi2-mount/previews/cradle_closeup.png" width="760" alt="Flush Contoured Collar Notch and 14.0x9.4 mm Rear USB C Channel">
<img src="../../../src/thinkvision-qi2-mount/previews/style_matrix.png" width="760" alt="ThinkVision T24i Qi2 3 Style Inspection Matrix">

## Verification

* **10 Variant STL Generation & 3D Boolean Gauges**: Executed `python src/thinkvision-qi2-mount/qi2_monitor_mount.py --all --previews` (`Completed 10 variants in 33.99s`, `0.000 mm3` boolean interference on `collar_lip_gauge`, `neck_gauge`, `cord_gauge`, and `wing_gauge`, `0` floating lip vertices across all 4 domains).
* **Python Syntax & Compile Check**: Executed `python -m compileall -q src tests` (exit code `0`).
* **Tree Bounds Test Suite**: Executed `python tests/test_tree_bounds.py` (`tree bounds OK`, exit code `0`).
