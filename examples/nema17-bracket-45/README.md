# Example: a printed NEMA 17 bracket for a 45x45 profile, routed by `solidcraft-index`

A small, ordinary part built to test the [`solidcraft-index`](../../skills/solidcraft-index/SKILL.md) router on a real build. The question was not "can the agent model an L-bracket" but "does loading only the skills the router picks give a correct, printable part with every number checked".

It is a **design, not a tested part**. It has not been printed or loaded (see [What is and is not verified](#what-is-and-is-not-verified)).

| Motor side (SolidCraft render) | Inner side (render of the exported STL) |
|---|---|
| ![Motor side](images/nema17-bracket-motor-side.png) | ![Inner side](images/nema17-bracket-inner-side.png) |

## The brief

The agent wrote the brief itself, as a test of the router:

> A 3D-printed bracket (FDM, 0.4 mm nozzle) that holds a NEMA 17 stepper on top of a 45x45 aluminium profile with 10 mm slots. Motor screws M3, profile screws M8 in the slot. Print without supports.

## Files

| File | What it is |
|---|---|
| [`nema17-bracket-45.json`](nema17-bracket-45.json) | Editable SolidCraft design (10 timeline items, no errors or warnings) |
| [`nema17-bracket-45.step`](nema17-bracket-45.step) | One solid, 22 faces |
| [`nema17-bracket-45.3mf`](nema17-bracket-45.3mf) | For the slicer, in print orientation (base on the bed) |

## Routing

| Step | Skills loaded |
|---|---|
| Route R10 (part to be 3D printed) | `solidcraft-modeling`, `solidcraft-3d-print-dfm` |
| Trigger T4 (screw holes), fired at once | `solidcraft-hole-fastener-rules` |
| Finish (every route) | `solidcraft-delivery-gate` |

Four of the twenty-one skills were loaded. None of the others turned out to be needed: no shell, no sweep, no hang, no failed fillet or boolean.

## Interface values, checked against sources before modelling

| Value | Used | Source |
|---|---|---|
| NEMA 17 hole pattern | 4 x M3 on a 31 mm square | NEMA 17 datasheets and the RepRap wiki |
| NEMA 17 pilot boss | 22 mm diameter | motor datasheets |
| 45 series profile slot | 10 mm, M8 | Misumi, Bosch Rexroth and Motedis catalogues |
| Clearance holes | M3 3.4, M8 9.0 (ISO 273 medium) | `solidcraft-hole-fastener-rules` |
| Horizontal hole compensation | +0.2 mm on the radius (M3 holes 3.8, pilot 22.4) | `solidcraft-3d-print-dfm`, marked UNVERIFIED there |

## Design

- An L profile (base 45 x 6, motor plate 55 x 6) drawn on the YZ plane and extruded 50 mm symmetric, with an R3 fillet in the inner corner.
- Two 4.8 mm gussets (a multiple of the 0.4 mm nozzle). Each gusset sketch reaches 3 mm into the L so the join has real overlap and no coplanar faces; the part outside the L is exactly the triangle (6,6), (36,6), (6,41).
- The pilot hole is a **teardrop** with a 45 degree roof pointing up, so the 22.4 mm horizontal hole prints without supports.
- The motor centre is 30 mm above the bed. The M3 heads sit 1.9 mm clear of the gussets and the M8 heads (13 mm) 1.7 mm clear.
- Print orientation is the installed one: base on the bed. Every overhang is 45 degrees or less, and no bridge is longer than the M3 holes.

## Build and checks

Two batches, each with the volume and bounding box computed beforehand and passed as `expect`:

| Stage | Expected volume (mm3) | Measured (mm3) |
|---|---|---|
| L + fillet + gussets | 33 318.03 | 33 318.03 |
| + teardrop, 4 x M3, 2 x M8 | 29 756.43 | 29 756.43 |

The part is symmetric, so the volume does not prove where the holes are. `body_topology {"faces":"cylinders"}` gave every hole's axis and radius: pilot at x 0, z 30 (r 11.2); M3 at x +/-15.5, z 14.5 and 45.5 (r 1.9); M8 at x +/-12, y 22.5 (r 4.5).

Delivery gate on the exported files: the STL has 17 416 triangles, 0 open or non-manifold edges, the same bounding box (50 x 45 x 55) and a volume 0.018 % above the design (tessellation). The STEP has one manifold solid.

## What it taught

- **The router held up.** Four skills were enough, and the triggers fired when a feature called for them (holes), not up front.
- **Rendering on 0.53:** `render.start` cannot run inside a `batch` ("must be sent as an individual engine.execute request") and no longer accepts `source`. After the first render it kept the first camera: `view.apply` and `view.back` changed the app view but not the next `render.start`. The inner-side picture was therefore rendered from the exported STL. This contradicts the render notes in `solidcraft-modeling` (an official skill), so it is reported here until it is fixed upstream.

## What is and is not verified

Labels from `solidcraft-delivery-gate`.

**Verified** (measured on the final design or files): volume, bounding box, every hole position and size, a closed STL, one STEP solid, minimum wall 7.6 mm around the motor holes.

**Inferred** (from the build): head clearances to the gussets (1.7 and 1.9 mm, from hole positions and catalogue head sizes); no overhang above 45 degrees.

**Unverified:** the +0.2 mm hole compensation and the teardrop on a real print; strength and stiffness under the motor's torque and belt pull (no load case was given); fit of the motor body against whatever else sits on the profile.
