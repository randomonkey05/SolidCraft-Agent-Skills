# Retest results on SolidCraft 0.53, 0.57 and 0.77 (full list)

Part of `solidcraft-speed-modeling-lessons`, read when you need the evidence for an item in section 0: what was retested, how, and the numbers.

## 0.77.0 micro-tests (2026-12-29)
Run with the official `solidcraft-cli` 0.77.0; the command list and a sheet-metal volume matched the desktop app on 0.77.0. Each against an analytic value where there is one.

| Case | Result |
|---|---|
| 40 mm cube, all 12 edges R5 / R19 / R20 | 61 592.18 / 35 999.60 / 33 510.32 mm3, exact; R20 (a full sphere, 1 face) was refused on 0.57 |
| Same cube, 3 edges at a vertex R5 / R15 / R39 | 63 377.12 / 58 770.74 / 34 761.13 mm3, exact; R40 refused, builds at 39.99 |
| Box joined to a loft, two side faces drafted 3 deg | builds, closed, 0.4 s |
| Dia 10 boss on the loft top drafted 3 deg | adds 642.28 mm3, exactly the 9 mm frustum |
| R2 and R3 on both ends of a cylinder; cone plus sphere plus R2 | build in 0.1-0.2 s |
| Shell: filleted box, beside a bore, teardrop rounded to 5 decimals, loft through 3 circles, square-to-circle loft | all closed, 1 s or less; beside the bore 9 872.09 mm3, exact |
| Twisted, scaled sweeps with joins and cuts | see `solidcraft-sweep-and-boolean-hangs` section 0 |
| Sheet-metal tools coplanar with a sheet face | exact |

Not retested on 0.77: knife-edge fillets of the 2005 cavity, the old-design fillet rebuild, whole Model Mania parts.

## Status on SolidCraft 0.53 (retested 2026-12-01) and 0.57 (spot-checked 2026-12-07)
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
Not retested on 0.53: sheet-metal tools coplanar with a sheet face (exact on 0.77), very large sweeps (hundreds of faces) with revolve cuts.
Still good practice: a checkpoint before risky steps, analytic volume checks, one body for fillets.
