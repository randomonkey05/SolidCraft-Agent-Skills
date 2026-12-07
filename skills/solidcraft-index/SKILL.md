---
name: solidcraft-index
description: Use first on any SolidCraft task (new part, edit, assembly, mechanism, sheet metal, drawing, Model Mania, DFM, export) to pick which 2-3 solidcraft-* skills to load now and which to load only when a trigger fires.
---

# SolidCraft skill router

Checked on SolidCraft 0.57 (routes and triggers checked against the 0.57 skills with `check_router.py`; router used on the NEMA 17 bracket example on 0.53).

Read this first, then load only what the route says. Loading every
solidcraft-* skill wastes context and mixes rules from different regimes.

## Rules

1. **One base skill, always.** `solidcraft-modeling` for anything new;
   `solidcraft-editing` when the design already exists and you change it.
   (Assemblies and mechanisms still need `solidcraft-modeling` for the parts.)
2. **At most 2 more at the start** (3 in total), taken from the route row.
3. **Everything else loads on a trigger** (table below), at the moment it fires.
4. **Always finish with `solidcraft-delivery-gate`** before saying a model,
   export or drawing is done.

## Routes (pick the row that matches the request)

| # | Request | Base | Add at start | Usual triggers later |
|---|---------|------|--------------|----------------------|
| R1 | New part from a vague brief / a few dimensions | modeling | requirements-and-sanity, robust-build-order | T3, T4, T5, T6 |
| R2 | New part from a drawing, PDF, video or tutorial (no time limit) | modeling | drawing-and-tutorial-reading, robust-build-order | T1, T2, T7 |
| R3 | Model Mania / speed modeling (timed, from a drawing) | modeling | speed-modeling-lessons, drawing-and-tutorial-reading | T1, T2, T8 |
| R4 | Steps written in GUI terms (sketch, extrude, revolve...) | modeling | tutorial-recipes | T1, T2 |
| R5 | Change / fix / extend an existing design | editing | robust-build-order | T1, T2, T4, T9 |
| R6 | Sheet metal / chapa quinada / flat pattern / DXF | modeling | sheet-metal | T4, T10, T11 |
| R7 | Flat-pack enclosure (laser-cut plates, ear tabs, slits) | modeling | sheet-metal, sheet-metal-flatpack | T4, T12 |
| R8 | Static multi-part assembly | modeling | assemblies | T4, T12 |
| R9 | Mechanism: joints, motion, linkage, DOF | modeling | mechanisms, assemblies | T12 |
| R10 | Part to be 3D printed (FDM, Bambu A1 mini) | modeling | 3d-print-dfm | T1, T2, T4, T5 |
| R11 | "Can this be bent / laser-cut / machined?" DFM review | editing | dfm-review | T4 |
| R12 | Engineering drawing / 2D views / shop drawing | (none: the part exists) | engineering-drawing | T11 |
| R13 | Port or regression-check a design (build123d, CadQuery, OpenSCAD, STEP, git) | modeling | checking | T4, T12 |

Names in the table drop the `solidcraft-` prefix. If two rows match, merge
them and keep the base + the 2 most specific adds; the rest become triggers.

## Triggers (load the skill when this happens)

Any trigger can fire on any route; the route column only lists the usual ones.

| # | When | Load |
|---|------|------|
| T1 | You need `solid.shell`, or a shell fails/hangs | shell-and-tangent-arcs |
| T2 | You need `solid.sweep`, or a cut/join touches a swept or high-face-count body, or the app hangs | sweep-and-boolean-hangs |
| T3 | The part will be 3D printed | 3d-print-dfm |
| T4 | Screw/tapped holes, counterbores, slots, pockets or spur gears | hole-fastener-rules |
| T5 | Vague brief with blocking unknowns (load-bearing, mating parts) | requirements-and-sanity |
| T6 | A fillet, boolean or build order fails | robust-build-order |
| T7 | A bracket, bent plate + rib, angled tube or revolve on a custom plane | speed-modeling-lessons (section 6) |
| T8 | A crash, wrong volume or timeout during a timed build | speed-modeling-lessons (sections 2-4: `references/failures-0.24-0.30.md`) |
| T9 | Parametric ranges, exact STEP comparison, or a regression test | checking |
| T10 | It will be ordered/cut (SendCutSend, laser, press brake) | dfm-review |
| T11 | A drawing or DXF must be handed over | engineering-drawing |
| T12 | Real screws, bearings, motors or profiles instead of placeholders | step-parts |

## Finish (every route)

`solidcraft-delivery-gate` → screenshot of the result → report verified vs
unverified claims.

## Maintenance

When a solidcraft-* skill is added, renamed or removed, update both tables.
Check: every name in the tables must exist, every solidcraft-* skill must be
reached by a row or a trigger, and no row may load more than 3 at the start, and every `reference/` or `references/` file a skill names must exist and be named by its skill
(`python scripts/check_router.py` does this; run it from this skill's folder).
It also warns, without failing, when a route loads more than about 8,000 tokens
at the start or a skill's `Checked on SolidCraft X.Y` line is missing or older
than the collection's version.
