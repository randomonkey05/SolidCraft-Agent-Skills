---
name: solidcraft-modeling
description: Use when building a new part, enclosure, bracket, plate, flange or any other 3D solid in SolidCraft through its MCP server (tools such as batch, call_command, find_commands, measure), or when a SolidCraft session is using many tool calls or tokens.
---

# SolidCraft modeling

Checked on SolidCraft 0.77 (synced with the official 0.77.0 skill; worked example, corner fillets, sketch chamfers, offset, shells, mirrors and patterns re-run on 0.77.0).

> Modified copy of the official 0.77.0 skill (first copied from 0.24.0): notes added, tool names mapped for 0.53-0.77 (table in `reference.md`), text shortened, reference split into a core and `reference/` files read on demand.

## Overview
Work the part out as numbers first. Build in a few large `batch` calls. Check each stage with `measure` against your own values. A clean build: 3-4 build batches, about 10-13 calls with checks. `reference.md` has tool names, plane axes and feature shapes; `reference/` has ids, a worked example, reply sizes, errors and the camera. No need to explore the command catalog.

## Before the first call
1. Read `reference.md` next to this file. In SolidCraft's own chat (file not on disk) call `skill_reference {"skill":"solidcraft-modeling"}` instead. Not both: the built-in copy still names tools removed in 0.53 (`execute`, `list_commands`, `set_parameter`, `screenshot`); map them with the tool table. `skill_reference` or `find_commands` only for a command not covered here.
2. Run `inspect_design {"measure":false,"sketches":false}`, even in a session you think is empty.
   - Server instructions end with `Backend: connected to the SolidCraft app` (driving the user's app) or `Backend: headless`.
   - Design has timeline features? Ask before `file.new` or `doc.open` without `new_tab: true`: both replace the open design and discard unsaved work. Building into the open design is also fine.
3. The user's selection comes with every reply as a text block at the end (`[Selected in SolidCraft right now: ...]`, absent when nothing is selected), faces and edges with the names and indices the tools take. Use it for 'this', 'these', 'the selected'.
4. Write a plan: the parameters; the placement (centre on the origin so patterns and mirrors work from the planes); every feature with the world point of each edge or face pick; the expected volume and bounding box, each hole's size and centre, and the thinnest wall allowed.

## Build
- **Pick the tool:** `run_script`, when your list has it, for loops and computed positions (`reference/code-mode.md`); `batch` for a list of steps; `call_command` for one change.
- **Stages, one batch each:** 1. parameters, sketch, dimensions, finish, first feature. 2. fillets and shell. 3. holes, cuts, patterns.
- **Failures:** a batch is all-or-nothing. Read `failed.index` and `failed.error`, fix that step only, send the batch again. `rolled_back: false` means the steps in `applied` are still there: inspect and undo first.
- **Kept, but failing:** `failing` without `failed` means every step ran and is kept, but a feature now fails (a parameter made a wall too thick, say). Do not resend: fix the feature (`timeline.edit`) or `edit.undo`. A dry run (`dry_run: true`, `rolled_back: true`) kept nothing: do not undo, change the steps.
- **Expected numbers in the call:** pass `expect` `{volume_mm3, tol, bodies, bbox}` to `batch`. It measures after the last step; a mismatch is an error naming it, design kept as built. Saves a `measure` call per stage. `report: true` lists the bodies each step added, removed or changed: a cut that changed none missed.
- **Risky steps** go in a batch of their own, so a failure rolls back nothing else: booleans between touching curved faces, anything new to you.
- **Reply size:** large designs: `"verbose": false` on `batch`.
- **Sketch ids are predictable,** usable later in the same batch. Each sketch counts each kind from 1 (`l1`, `c1`, `a1`, `p1`). Count what earlier steps of that sketch made: `rectangle.center` makes `l1`-`l6` and `p1`-`p5`. Do not split a batch just to read ids.
- **Positions that follow a parameter** come from sketch dimensions to `"origin"` with expression values (`"w/2 - wall - 6"`) or expression fields (`solid.cylinder base:["w/2-6","d/2-6","wall"]`). A plain number never follows a parameter.
- **Repeats:** `solid.pattern.rectangular` takes expression spacing; `solid.mirror` takes `XY`/`XZ`/`YZ`, a construction plane or `{origin, normal}` (origin may be length expressions, `["half", 0, 0]`). Up to 0.57 a mirror or pattern feature cannot be mirrored or patterned again; on 0.77 it can, up to 8 deep: list the feature it repeats too (`features:["H1","M1"]`), or only its copies are copied.
- **Cell grids:** `solid.cell_grid` cuts or raises a field of cells (hex, brick, any closed sketch profile): `reference/more-features.md`.
- **Edge and face picks** snap to the nearest edge or face. An edge pick farther than 5% of the body size is refused (`the nearest edge is 15.000 mm away`). On a large body that limit is wide (about 48 mm on a 949 mm board): compute the exact midpoint (vertical corner edge of a centred box: `[w/2, d/2, h/2]`).
  - Pick the edge's midpoint, never a corner vertex. A fillet or chamfer reply lists in `picks` the edge taken and its distance from the pick.
  - Picks are plain numbers. A pick resolves once, then follows its edge through parameter changes.
  - A face can be named instead (`faces:["F1:+z"]`, the `face` of `sheet.convert`). `body_topology` lists each face's `name`, a `point` on it (a holed face's centroid is in the hole) and, for a cylinder, `{origin, axis, radius}`.
- **Profiles:** extrude takes every region; a region inside another is a hole: two concentric circles give a ring, a third circle inside gives a separate disc body. Pass `profiles` to choose.
- **Order:** fillet outside edges before the shell, so the shell follows them. Two exceptions:
  - An edge of the face the shell removes (rim of an open box): round it after the shell; the shell can fail on it.
  - A fillet between two curved faces (sphere joined to a cylinder): up to 0.57 the shell fails with `offset: only bodies with planes, cylinders, cones, spheres and tori`; on 0.77 it builds after the fillet. If it is refused, shell first; the inside corner stays sharp, so the wall there is thinner than `thickness`.

## Fillets and chamfers at corners
Edges meeting at a vertex round with a spherical patch. Radius limit: half the side where neighbouring fillets meet. A failed fillet leaves the design unchanged. Values and check formulas: `reference/fillets-at-corners.md`.

## Verify
- **Each stage:** `measure {}` (about 0.9 KB per body; `{"summary":true}` keeps name, volume, bbox, face count, `closed`) or the batch's `expect`. Compare volume, bbox, face count with your numbers. A cut or hole that leaves the volume unchanged missed, even if it reported success. Volume is only the first check: it does not show a hole in the wrong place.
- **Holes and walls, on every finished part** (`call_command`): `inspect.holes {}` for each hole's diameter, depth, `through` and `center` against the plan; `inspect.thickness {"min":"1.2 mm","places":5}` with the process minimum, sent again until `complete: true`, then `thin_places` must be empty or explained; `inspect.check_body {}` must answer `sound`. How to read them: `solidcraft-checking`, step 8.
- **Fit, two or more bodies:** `inspect.interference {}` before the final look. `unchecked`, `budget_exceeded` or `truncated` means incomplete, not clear. Declare a wanted overlap with its reason: `exclude_pairs:[["Bush","Housing","press fit"]]`.
- **Timeline health:** `inspect_design {"measure":false,"sketches":false}` shows each feature's `error` and `warning`.
- **Parameter test:** `parameters.change`; expect `errors: []`, then `measure`: COM and bbox move by the amounts you computed.
- **Compare proposals:** `call_command inspect.parameter_variants` tries named value sets without keeping them: `reference/measure-and-errors.md`.
- **Positions:** `measure` does not say where a feature sits. Asymmetric part: check the COM shift. Symmetric part: top-view picture against a known size. Round holes and bosses: `body_topology {"body":"Body1","faces":"cylinders"}`. Details: `reference/measure-and-errors.md`, Positions and pictures.
- **Final look:** `view.isometric`, `render.start {}`, `render.export {path, job}`: a PNG to read and send. Camera notes: same section.

## Finish
Export (`file.export`: `.step`, `.3mf`/`.stl`, `.urdf`), save (`file.save_as`, `.sc`), file formats across releases and laying parts on their print face: `reference/more-features.md`, Finish.

## Red flags

| Thought | Do instead |
|---|---|
| "Offset inward means a negative distance" | `sketch.offset` goes toward its `side` point when given, whatever the sign; without `side`, positive is left of the chain (inward on a `sketch.rectangle`). Tested on 0.57; a wrong side still succeeds, so measure. |
| "List all commands first" | `reference.md`, or `find_commands {"query":"<distinctive word>"}`. |
| "Inspect the sketch" | `sketch.solve` returns dof and profile count in under 100 bytes. Run `sketch.inspect` alone, never inside a big batch. |
| "file.new for a clean start" | `file.new {"new_tab": true}`, or ask first when bridged and the open design has work. |
| "It reported ok, so it worked" | Only checks that match the numbers you wrote down count: volume, holes, walls. |
