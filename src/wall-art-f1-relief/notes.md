# Wall Art F1 Relief Session Notes

## Status

Paused while the user finishes a reusable modeling and intake skill so future pieces can skip repeating manual discovery steps. Ready to resume design and CAD generation once open specifications below are confirmed.

## Project Goal

Create laser cut layered wood relief wall art with an F1 subject. This build serves as a test bed to establish a repeatable end to end CAD, nesting, and preview pipeline for future wall art pieces.

## Reference Media

* [H06ce7bcb60894ed4891e5fa1c9abab8ab.jpg](./media/H06ce7bcb60894ed4891e5fa1c9abab8ab.jpg): Framed full scale vertical slat relief mounted on a wall under overhead grazing spotlights.
* [H51f489cdabc540e896c5f75f86545051Q.jpg](./media/H51f489cdabc540e896c5f75f86545051Q.jpg): Closeup showing evenly spaced thin contoured MDF or wood fins mounted perpendicular to the backing plane.

## Art Style Identification

* **Parametric Slat Wall Art** / **Parametric Ribbed Relief** / **Lamella Relief** (1D parallel slice sculpture).
* Each thin rib has a flat rear edge mounted to the backplane and a contoured front edge representing one cross section of a 3D surface.
* Raking overhead light casts deep shadows between the fins so the 3D form reads clearly and shifts subtly as the viewer walks past.

## Proposed Reusable Pipeline (Test Bed Architecture)

* **Flexible source input**: Accept either a 3D mesh (`STL`, `OBJ`, `GLB`) rendered orthographically to a 16 bit depth map (best for crisp mechanical subjects such as an F1 car) or a grayscale heightmap image (best for abstract waves, terrain, or graphic art).
* **Bas relief conditioning**: Normalize depth into a target physical relief envelope (`z_min` structural spine depth up to `z_max` peak relief), apply gentle path smoothing to prevent laser head stutter on micro jaggies, and optionally blend the subject into an aerodynamic wake wave field.
* **Self aligning joinery**:
  * **Option A (Slotted backer board)**: Registration tabs along the rear edge of each slat drop into laser cut mortise slots on a backing sheet for fast, exact alignment when sized to a single bed.
  * **Option B (Hidden rear comb spine rails)**: Two or three notched horizontal spine strips lock into matching rear notches behind the minimum relief depth, saving sheet material and scaling cleanly past a single laser bed.
  * **Part indexing**: Automatically laser score sequence numbers (`01`, `02`, ..., `N`) and an `UP` orientation mark on the hidden rear edge of every slat.
* **Automated sheet nesting**: Pack contoured slats head to toe across numbered `SVG` or `DXF` cut sheets sized to the usable laser bed, with separate `CUT` and `SCORE` layers and kerf compensation ready for LightBurn or vendor laser software.
* **Pre cut visualization**: Generate Blender Cycles renders with grazing overhead lighting (front, 3/4 left, 3/4 right, and macro closeup) to inspect slat pitch, relief depth, and subject readability before cutting any stock.

## Key Design Tradeoffs

* **Slat pitch vs. F1 detail readability**: Abstract wave surfaces stay legible at wide rib spacing, while F1 details (front wing, halo, tires, sidepods) can alias if pitch is too wide. Tighter pitch improves detail at the cost of sheet count, material usage, and cut time.
* **Laser char on front contour edges**: The cut edge faces the viewer directly. Charred edges can read as dark line art on raw light wood, whereas a clean monochromatic plaster or wood look like the reference photos requires light sanding plus spray primer and paint.
* **Slat orientation**: Vertical slats match the reference photos (strong fit for side profile or diagonal 3/4 views). Horizontal slats can create a wind tunnel streamline look for a top down F1 car.
* **Existing repository laser reference**: `xTool S1 20W` is documented in `src/GTA VI lightbox/design2-freestanding-statue/readme.md`. Confirm whether this project targets the same machine and bed envelope.

## Open Decisions to Resume With

* **Laser machine and bed size**: Exact machine model, usable working area (mm or inches), and preferred export format (`SVG` or `DXF`, plus layer color conventions).
* **Material and kerf**: Stock material (for example, MDF, basswood plywood, or Baltic birch), nominal and measured thickness, and target kerf allowance.
* **Target dimensions**: Compact single bed test prototype (roughly `300 x 200 mm` to `450 x 300 mm`) versus a larger multi panel wall piece.
* **F1 subject and asset source**: Desired composition (top down car, side profile, front 3/4, aero wake waves, circuit layout, or helmet) and whether to import an existing 3D mesh/image or build/source one.
* **Orientation, frame, and finish**: Vertical versus horizontal slats, included laser cut perimeter frame versus separate wood frame, and monochromatic paint versus raw wood with charred edges.
* **Assembly joinery**: Slotted backer board (tab and slot) versus hidden notched rear comb rails.
