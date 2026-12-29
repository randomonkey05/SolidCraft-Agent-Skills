---
name: "solidcraft-robust-build-order"
description: "Use when modeling any part in SolidCraft (not only timed tests): reliable build order, boolean and fillet traps, verification against analytic values, and parametric configuration generators."
---

# SolidCraft: robust general modeling workflow

Checked on SolidCraft 0.77 (section 0; the coplanar, fillet, shell, sweep and draft cases re-run on 0.77.0).

Lessons validated on tapered and pocketed arm parts from timed tests and on a tutorial hook. Apply to any part, timed or not.

## 0. SolidCraft 0.53 to 0.77 note
Since the solidcore kernel (0.40) and fixes up to 0.53 (spot-checked on 0.57, where native drafts beside a loft also work), these are NO LONGER needed: lengthening parts to avoid coplanar faces, R+1 offsets for coincident cylinders, one fillet per call, concave-before-convex or vertical-before-horizontal order, `fit: reduce` for small R2 rounds, avoiding shells on filleted bodies or next to bores, avoiding sphere and draft joins, half body + mirror for fillets across a revolve seam. An intersect after a bore also gave the right volume. Build the drawing directly; keep checkpoints and analytic volume checks. The old rules, for a step that really fails: `references/rules-0.24-0.30.md`. Full list with what still fails: `solidcraft-speed-modeling-lessons` section 0.

## 1. Build order (fewest failures)
1. Base body from one profile sketch, extruded symmetric (operation new).
2. Second profile (other plane) extruded with operation `intersect` on the base. Intersect before other cuts is still the simplest order; intersecting late, check the volume.
3. Bores and holes: `solid.cylinder` cuts with explicit base, axis and targets (then a circular or linear pattern of the cut), or a sketch-circle extrude cut.
4. Pockets and cavities: sketch a polygon, extrude it as a separate "Cutter" body, trim it with `solid.box` or cylinders (targets `[Cutter]`). A cut through the middle splits it into `Cutter` and `Cutter (1)`. Finish with `solid.combine` cut using ALL tool bodies.
5. Fillets and chamfers: on a simple prismatic body, right after the base and before the holes (3a); fillets on hole edges come after the holes. Complex body (sphere, loft, sweep, draft, cavity): last, or before the complex feature is added (3b).

Fewest features and bodies possible. Fillets work best on one simple body; the kernel computes less.

## 2. Boolean rules
- Risky steps (combine, big fillets) in their own call: a failed batch rolls back everything.
- `Boolean retry: tool displacement` is a yellow flag: verify with `measure`.
- Sheet-metal tools coplanar with a sheet face: exact on 0.77 (cylinder, sketch cut, counterbore). On older releases keep a 0.5-1 mm margin.
- Booleans touching swept bodies: `solidcraft-sweep-and-boolean-hangs`.

## 3. Fillets and chamfers: two regimes
### 3a. Simple prismatic body
A profile extruded, straight edges parallel to the extrusion, only planar neighbours. Validated on a tutorial hook (12 corner edges, 15 mm thick): R4 on 3 edges 0.4 s, R2 on 9 edges 1 s, chamfer loops 1 s; volume within 0.001 % of analytic. Corner correction: area change = +/- r^2 (tan(d/2) - d/2), d = deflection angle = 180 - interior angle; negative for convex corners, positive for concave corners or holes.
- Fillets right after the base extrude, before the holes and any complicating feature. Fillets on hole edges come after the holes.
- Group by radius: ONE `solid.fillet` call per radius with all its edges (a point on each edge at mid-thickness), largest radius first.
- Chamfers after fillets. One pick per face outline loop: the tangent chain takes the whole loop, through fillet arcs too. Hole-edge chamfers in a separate call.
- Still `file.save` a checkpoint before the first fillet and `measure` after each call (cylinder-face count, volume).

### 3b. Complex body
Sphere, loft, sweep, draft, torus crown, thin lip, shell.
- On 0.53+, several fillet features per batch are fine (3 took 5.4 s); 0.24-0.30 needed one small group per call (`references/rules-0.24-0.30.md`).
- `file.save` a checkpoint before each fillet group.
- Prefer filleting the flat part BEFORE joining the sphere, cavity or sweep (1-50 s) rather than after (35-100 s).
- Read warnings. `radius is reduced to 0.06 mm` is useless: undo. Fillets near narrow ends or knife-edge lips (`blend larger than neighbouring faces`, `both faces must be planar`) can take minutes or block the app: skip or reduce, and record it.

### 3c. Both regimes
- Picks lie on the edge; one pick takes the whole tangent chain.
- Fillet before shell unless the edge belongs to the removed face.
- Do every feature in the drawing rather than skipping fillets to save time, but pick the regime first so the risk is contained.

## 4. Verification
- After the body stage, `measure` and compare volume with an analytic estimate (numeric integration in Python, or the corner formula above). The centre of mass lies on symmetry planes.
- `inspect_design {measure:false, sketches:false}` shows per-feature warnings.

## 5. Device behaviour
- A call that times out (about 60 s) may still run: do not resend. Call `pending` once. App silent? Tell the user, who restarts it; reopen the last checkpoint. Do not poll with `sleep`. User says not to retry a failed step? Deliver without it and state what is missing.
- A design named "Untitled" means the app restarted: rebuild from the last checkpoint. After a restart, never repeat the same boolean more than once.

## 6. Parametric configurations (design-table style)
- A Python generator `gen(D, L, A, ...)` emits the whole command list from the drawing's formulas (tangent points from a circle centre and an angle, offset lines via w/cos(slope), picks at a fixed x). Each configuration: one `file.new`, one build batch, a checkpoint, fillets per 3a/3b. Compare volumes across configurations.
- Example formulas: R = D/2 + wall, tangent point T = (L - R sinA, R cosA), line back to x = -e: y = T.y - (T.x + e) tanA.

## 7. Ideas not yet tested
- `solid.shell` plus `solid.mirror` for half-model workflows. (`solid.draft` for wall drafts works on 0.57, also beside a loft: `solidcraft-speed-modeling-lessons` section 0.)
