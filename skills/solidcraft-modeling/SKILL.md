---
name: solidcraft-modeling
description: Use when building a new part, enclosure, bracket, plate, flange or any other 3D solid in SolidCraft through its MCP server (tools such as batch, call_command, find_commands, measure), or when a SolidCraft session is using many tool calls or tokens.
---

# SolidCraft modeling

Checked on SolidCraft 0.57 (synced with the official 0.57.0 skill; MCP tool names as the 0.57 server exposes them).

> Modified copy: based on the SolidCraft 0.57.0 skill (first copied from 0.24.0), with notes added by SolidCraft-Agent-Skills, the MCP tool names updated for SolidCraft 0.53-0.57 (see the tool table in `solidcraft-modeling/reference.md`), and the reference split into a core read first and files in `reference/` read on demand.

## Overview
Work the part out as numbers first. Then build it in a few large `batch` calls, and check each stage with `measure` against values you computed yourself. A clean build takes 3-4 build batches, about 10-13 calls with the checks. Tool names, plane axes and feature shapes are in `reference.md` next to this file; ids, a worked example, reply sizes, errors and the camera are in `reference/`, read when needed. You do not need to explore the command catalog.

## Before the first call
1. Read `reference.md` next to this file (in SolidCraft's own chat, where this file is not on disk, call `skill_reference {"skill":"solidcraft-modeling"}` instead). Do not read both: the built-in copy is the whole reference and still names tools removed in 0.53 (`execute`, `list_commands`, `set_parameter`, `screenshot`); map them with the tool table. Use `skill_reference` or `find_commands` only for a command the files here do not cover.
2. Run `inspect_design {"measure":false,"sketches":false}`, even when you think the session is empty.
   - The SolidCraft server's instructions end with `Backend: connected to the SolidCraft app` when it drives the user's open app, and with `Backend: headless` otherwise.
   - If the design has timeline features, ask before calling `file.new` or `doc.open` without `new_tab: true`, because both replace the open design and discard unsaved work. You can also build into the open design.
3. The user's current selection comes with every reply; when they say 'this', 'these' or 'the selected', use it. It is a text block at the end of a reply (`[Selected in SolidCraft right now: ...]`), left out when nothing is selected; faces and edges come with the names and indices the tools take.
4. Write a plan:
   - the parameters
   - the placement: centre the part on the origin so patterns and mirrors can work from the planes
   - every feature, with the world point you will use for each edge or face pick
   - the expected volume and bounding box

## Build
- **Stages:** use one batch per stage:
  1. parameters, sketch, dimensions, finish and the first feature
  2. fillets and shell
  3. holes, cuts and patterns
- **Failures:** a batch is all-or-nothing. On failure, read `failed.index` and `failed.error`, fix that step only, and send the batch again.
- **Kept, but failing:** an error with `failing` and no `failed` means every step went through and is kept, but a feature now fails (a parameter change made a wall too thick, for example). Do not send the batch again: fix the feature (`timeline.edit`) or `edit.undo`. A dry run (`dry_run: true`, `rolled_back: true`) kept nothing: do not undo, change the steps instead.
- **Expected numbers in the call:** give `batch` an `expect` `{volume_mm3, tol, bodies, bbox}` with the values you computed; the design is measured after the last step and a mismatch comes back as an error that names it (the design is kept as built). That saves a separate `measure` call per stage.
- **Risky steps:** put a risky step in a batch of its own, so a failure does not roll back the work around it. This covers booleans between curved faces that touch, and anything you have not done before.
- **Reply size:** in large designs, pass `"verbose": false` to `batch`.
- **Sketch ids are predictable,** so later steps in the same batch can use them:
  - Each sketch counts each kind from 1 (`l1`, `c1`, `a1`, `p1`).
  - Count what the earlier steps of that sketch created. For example, `rectangle.center` makes `l1`-`l6` and `p1`-`p5`.
  - Do not split a batch just to read ids back.
- **Positions that must follow a parameter** come from:
  - sketch dimensions to `"origin"` with expression values (`"w/2 - wall - 6"`)
  - expression fields such as `solid.cylinder base:["w/2-6","d/2-6","wall"]`

  A plain number never follows a parameter.
- **Repeats:** `solid.pattern.rectangular` takes expression spacing; `solid.mirror` takes `XY`/`XZ`/`YZ`, a construction plane or `{origin, normal}` (origin coordinates may be length expressions such as `["half", 0, 0]`). A mirror or pattern feature cannot be mirrored or patterned again.
- **Cell grids:** `solid.cell_grid` cuts or raises a field of cells (hex, brick, any closed sketch profile): `reference/more-features.md`.
- **Edge and face picks** snap to the nearest edge or face. An edge pick farther than 5% of the body's size from every edge is refused (`the nearest edge is 15.000 mm away`). On a large body that limit is wide (about 48 mm on a 949 mm board), so compute the exact midpoint from your geometry (the vertical corner edge of a centred box is `[w/2, d/2, h/2]`).
  - Picks must be plain numbers.
  - A pick is resolved once and then follows its edge when parameters change.
  - A face can be given by name instead of a point (`faces:["F1:+z"]`, the `face` of `sheet.convert`). `body_topology` lists each face's `name`, a `point` that lies on it (the centroid of a face with a hole is in the hole) and, for a cylinder, `{origin, axis, radius}`.
- **Profiles:** extrude takes every region by default, and a region inside another is a hole in it: two concentric circles give a ring. A third circle inside the ring gives a separate disc body. Pass `profiles` to choose regions.
- **Order:** fillet the outside edges before you shell, so the shell follows the fillets. There are two exceptions:
  - An edge of the face the shell removes, such as the rim of an open box: round it after the shell, because the shell can fail on it.
  - A fillet between two curved faces, such as a sphere joined to a cylinder: the shell then fails with `offset: only bodies with planes, cylinders, cones, spheres and tori`. Shell first. The inside corner then stays sharp, so the wall there is thinner than `thickness`.

## Fillets and chamfers at corners
Edges meeting at a vertex round with a spherical patch; the radius limit is half the side where fillets of neighbouring edges meet, and a failed fillet leaves the design unchanged. Tested values and check formulas: `reference/fillets-at-corners.md`.

## Verify
- **Each stage:** run `measure {}` (about 0.9 KB per body; `{"summary":true}` keeps only name, volume, bbox, face count and `closed` per body), or put the numbers in the batch's `expect`, and compare the volume, bbox and face count with your numbers. A cut or hole that leaves the volume unchanged has missed, even though it reported success.
- **Timeline health:** `inspect_design {"measure":false,"sketches":false}` shows each feature's `error` and `warning`.
- **Parameter test:** run `parameters.change`. Expect `errors: []`, then `measure` again; the COM and bbox should move by the amounts you computed.
- **Compare proposals:** `call_command inspect.parameter_variants` with named sets of values, when several parameters change together or to try values without keeping them. Compare the baseline and each result's volume, mass and regressions before applying a choice. Every variant starts from the open design and leaves it unchanged.
- **Positions:** `measure` does not say where a feature sits.
  - On an asymmetric part, check the COM shift you computed.
  - On a symmetric part (a mirrored or patterned layout) the COM does not move, so take a top-view picture (`view.top`, `render.start`, `render.export`) and compare distances in pixels against a known size.
  - For round holes and bosses, `body_topology {"body":"Body1","faces":"cylinders"}`: one entry per cylinder (`radius`, `origin`, `axis`, `extent` along the axis, the merged faces' `names`), a few lines.
    - Holes of one radius on one axis line, such as blind holes from both sides, merge into one entry whose `extent` spans the material between them. Check their depths with the `measure` volume.
    - Features that are not round, such as a square hole or a rectangular boss, have no cylinder entry. Check them with the top-view picture.
  - The full `body_topology` is a last resort: it costs 25-45 KB and splits cylinders into half faces.
- **Final look:** `view.isometric` (and `view.fit`), then `render.start {}` and `render.export {path, job}` with the `job` it returns: a PNG you can read and send. Use `view.top` for features inside walls, which the iso view hides.
  - The picture is 1024 x 768 and uses the app's current camera. When the server is bridged, `view.isometric` and `view.top` also turn the user's camera, so set it back with `view.apply` if the user wants their view kept.

## Finish
`file.export {path}` writes `.step` for CAD, `.3mf`/`.stl` for printing (or `file.save_mesh`), or `.urdf` (an assembly with joints, for robot simulators). `file.save_as {path}` writes `.sc` (`format: "json"` for plain JSON; `.solidcraft` files from earlier releases still open). A design saved by a newer release may not open in an older one (0.28 and older cannot open 0.29's `solidcraft/46`): keep the original.

**3D printing:** mark each body's print face (`body.print_face`) and export with `lay_on_print_faces: true`, so parts reach the slicer lying flat: steps in `reference/more-features.md`.

## Red flags

| Thought | Do instead |
|---|---|
| "Offset inward means a negative distance" | `sketch.offset` goes toward its `side` point when one is given, whatever the sign; without `side`, positive is left of the chain (inward on a `sketch.rectangle`). Tested on 0.57; a wrong side still succeeds, so measure. |
| "List all commands first" | `reference.md`, or `find_commands {"query":"<distinctive word>"}`. |
| "Inspect the sketch" | `sketch.solve` returns dof and the profile count in under 100 bytes. Run `sketch.inspect` on its own, never inside a big batch. |
| "file.new for a clean start" | Use `file.new {"new_tab": true}`, or ask first when the server is bridged and the open design has work. |
| "It reported ok, so it worked" | Only a `measure` that matches the computed values counts. |
