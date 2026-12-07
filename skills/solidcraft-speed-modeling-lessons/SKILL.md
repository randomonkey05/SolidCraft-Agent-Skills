---
name: solidcraft-speed-modeling-lessons
description: Use when modelling a part from a drawing under time pressure in SolidCraft (speed-modeling challenges such as SolidWorks Model Mania) or when a build crashes, hangs or returns a wrong volume: recorded failures, workarounds and bent-plate or angled-tube tactics.
---

# SolidCraft speed-modeling lessons

Checked on SolidCraft 0.57 (section 0 retested on 0.53 on 2026-12-01 and spot-checked on 0.57 on 2026-12-07).

Collected from about a dozen timed builds of SolidWorks Model Mania speed-modeling drawings (2001-2005 editions) plus a 2024 phase-1 part. The drawings and solution files belong to their authors and are not included. Only the lessons are. Each build was done blind from the drawing first and then redone after watching the author's solution video. Use with `solidcraft-modeling`, `solidcraft-robust-build-order` and `solidcraft-drawing-and-tutorial-reading`.

## 0. Status on SolidCraft 0.53 (retested 2026-12-01) and 0.57 (spot-checked 2026-12-07)
**0.57 spot checks** (micro-tests, each volume against an analytic value): native `solid.draft` beside a loft now WORKS (two side faces of a box joined to a square-to-circle loft, 0.15 s; a dia 10 boss on the loft's top drafted 3 deg in 3 s to exactly the frustum volume, 705.95 mm3), so the first "still needed" item below is no longer needed in these cases. Also confirmed on 0.57: the twisted hex-cup sweep with a coplanar bottom join and cuts through its wall, a filleted box shelled, a shell beside a bore, a ring cut whose inner circle is the boss wall (exact), cone plus sphere joined and filleted at their edge, and R2/R3 fillets on both circular edges of a full 360 deg revolve (exact Pappus value, 15 529.73 mm3). Not retested on 0.57: knife-edge fillets, the old-design rebuild, Model Mania 2024 phase 1 as a whole.

SolidCraft 0.40 moved to a new geometry kernel (solidcore) and 0.41-0.53 fixed many fillet, shell, boolean and draft cases. Most failures in sections 2-4 were recorded on 0.24-0.30. Each was retested on 0.53 WITHOUT its workaround (Model Mania 2024 phase 1 rebuilt with every R2 fillet, plus isolated micro-tests). Result per item:

No longer needed (built first time, no hang, volume checked against an analytic value):
- Coplanar faces: a plate and tube extruded exactly to width and trimmed by a plan whose sides are coplanar gave the exact volume, and every later fillet built. A rib sitting exactly on the plate top joins cleanly.
- Timeouts and one fillet per call: 3 fillet features in one batch took 5.4 s, 5 edges in one call 1.9 s. The slowest step in all tests was a reduced fillet at 22 s.
- `fillet larger than faces` on the top of a 4 mm rib (both R2 edges, a full round): builds at the exact radius in 4.8 s. A base R2 no longer needs `fit: reduce`.
- `blend ending in an earlier round`: horizontal edges first, then vertical ones, builds.
- Shell on a filleted box, shell where the bore wall equals the shell thickness (was an endless computation, now 6.8 s), shell on an outline whose tangent points are rounded to 5 decimals (4.4 s).
- Joins with an exactly coincident circular face; a cut with a ring of the SAME radius as the boss (no R+1 needed).
- A 15 deg drafted cone plus a plateau plus a sphere join, and a fillet at the sphere/cone edge (milliseconds).
- Intersect with a sphere in both orders; an intersect of a side profile with a large hole followed by a plan intersect (volume within 0.005 % of a voxel estimate).
- A second curved surface crossing a curved top (R75 extrude cut across an arc top): 0.1 s.
- A revolve cut of a thin triangular sliver around a boss (to make a draft): 0.24 s, volume exact.
- Booleans on a swept (twisted, scaled) body: a coplanar bottom join, a hole and a box cut through the twisted wall.
- Fillets on both sides of a full 360 deg revolve seam, and a box cut into a cylinder: the half-body + mirror workaround is not needed for these cases.
- Reopening a design with filleted cavities: 28 s instead of 3-4 minutes.

Still needed:
- (0.53; works on 0.57 in the cases above) Native `solid.draft` on a face beside a loft failed (`offset is refused ... no certified bound`). Put the draft in the feature instead: extrude with `taper` (`-3 deg` narrows away from the sketch, `+3 deg` widens), also as a join next to the loft.
- Fillets on a real knife edge or on edges that run tangent into a neighbour (2005 cavity: column/wall and wall/skirt edges) are refused at once with the largest radius that fits (0.02-0.04 mm). `fit: reduce` now finishes (22 s) instead of hanging, but the radius is useless: skip and record.
- An old design can rebuild differently on the new kernel. A fillet saved on 0.2x (`FilletBossBottom`) failed with `not a closed solid` until `timeline.edit {set: {tangent_chain: false}}`.
Not retested: sheet-metal tools coplanar with a sheet face, very large sweeps (hundreds of faces) with revolve cuts.
Still good practice: a checkpoint before risky steps, analytic volume checks, one body for fillets.

## 1. Habits that worked
- Save a checkpoint before fillets and before any heavy batch.
- Order: flat parts and fillets, then holes, then spheres and cavities LAST.
- Watch and transcribe the audio of the solution video BEFORE rebuilding, and only then measure against the solution file.
- Compare every `measure` with an analytic estimate. The bounding box can match while the volume still exposes wrong details.
- For several configurations of one drawing, generate the commands with a parametric Python script (D, L, A, ...). This produced all configurations of one test without boolean errors.
- Keep to one simple body and few features when fillets are needed (see `solidcraft-robust-build-order`).

## 2-4. Failures recorded on 0.24-0.30 (app crashes and timeouts, booleans, fillets)
Most no longer happen on 0.53 (section 0). When a crash, timeout, wrong volume or failed fillet does happen, or you work on an older release, read `references/failures-0.24-0.30.md`.

## 5. Failures: reading the drawing (the blind build diverges from the solution)
- Only the video or transcript fixes these:
  - A hemisphere D70 (revolve 180 deg) UNITED with a lobe was drawn as a dome that cut the part. Only the audio showed it, after which the bbox matched the solution.
  - A 75 mm radius that is a revolve cut of the R250 arc around an axis parallel to X, 75 mm from the peak (a toroid), not a second arc.
- Assumptions that cost volume: a counterbore size assumed, a web width read from the wrong view, a dimension not used directly (a curve R55 plus a tangent arc), a missing dome on a plate, a bent plate or underside rib missed (-16 % volume), an eye height and web thickness assumed, a 7 deg inclination and 3 mm fillets omitted (+12.5 %), a 4 mm wall made by subtracting an inner body (+41 %), a step without its own thickness, a missing draft and fillet.
- Compare with the solution file (STEP): the bounding box can match (right layout) while the volume reveals wrong details.
- Timings do not include the time spent reading the drawing before the file was created. Report both if a time matters.

## 6. Bent plate, angled tube and revolve tactics (verified with `measure` and screenshots)
- Read the drawing:
  - A thickness dimension on a bent profile means a bent plate, not a solid web. Cross-check widths in the plan view.
  - A tube whose axis is at 45 deg lies in the side-view plane. The dimension to the end face gives its centre, and the section view gives body and flange lengths.
  - Do the geometry in the (z, y) coordinates of the side view and convert to the sketch coordinates of the plane you use.
- Side-profile sketch on `{origin:[x0,0,0], x_dir:[0,1,0], y_dir:[0,0,1]}` (sketch x = world Y, sketch y = world Z). Extrude with a positive `distance` for a rib and `direction:"symmetric"` for a centred plate.
- Arcs: `sketch.arc.three_point {start,end,through}` with a computed midpoint is easier than `center_point`. Lines from `sketch.line {points:[...]}` chain automatically.
- A bent plate is ONE closed polygon with two concentric arcs (R outside, R+thickness inside), extruded symmetric to the plate width.
- A rib under a plate: let its top edge sit several mm INSIDE the plate (an offset arc R-4, concentric) to avoid coplanar booleans.
- An angled tube: sketch on the plane `{origin: end_face_centre, x_dir: axis_dir, y_dir:[1,0,0]}` with the profile (axial, radial) closed on the axis. `solid.revolve axis:"x"` join, then a second revolve cut for the bore.
- Counterbored holes: a point sketch on an XY plane at the top face offset, then `solid.hole sketch diameter type:counterbore cb_diameter cb_depth`.
- A rib base fillet: `solid.fillet edges:[[x,y,z_top]] fit:"reduce"` worked.
- Fillet traps: a pick on a circular edge that hits the seam gives `edge is smooth`, so pick a point opposite the seam. A concave tube-step fillet next to a plate gave `degenerate rolling-ball spine`: try the other side, or skip it and say so.
- If the plate is wider than the tube body, the corners stay. A dome fixes it: intersect the plate end with a cylinder about the tube axis.

## 7. Other command notes
- Batch commands use the key `command` (not `cmd`). `edit.undo` has no `steps` parameter, and there is no undo after opening a file.
- `inspect_design` with many sketches returns enormous replies. Use `measure` or `body_topology` instead.
