---
name: "solidcraft-checking"
description: "Use alongside solidcraft-modeling and solidcraft-editing whenever you build, change or port a SolidCraft design. Checks for errors SolidCraft does not report (parameter ranges, every allowed value, exact STEP comparison), regression tests, designs kept in git, porting from build123d, CadQuery, OpenSCAD or STEP."
---

# SolidCraft checking

Checked on SolidCraft 0.77 (synced with the official 0.77.0 skill; all 72 `scripts/tests` pass on 0.77.0 with build123d installed).

> Modified copy: the SolidCraft 0.77.0 skill (first copied from 0.24.0) with notes added by SolidCraft-Agent-Skills (steps 7 and 8, trap 9 and the dof note in step 2) and the check loop shortened.

`solidcraft-modeling` and `solidcraft-editing` cover the commands, plane axes, ids, edge picks and the MCP workflow: load the one that fits first. This skill adds checks for errors SolidCraft does not report, and the work around a design kept in a repo.

## The check loop
One build that reports `ok` proves nothing.
1. **Write the checks first:** what must be true, the command that measures it, the expected number (by hand, from the request) and the tolerance. Critical sizes and fits (an M6 clearance hole 6.4 to 6.6 mm), hole count and positions, walls, clearance and interference through the motion, dof and travel, and that it still rebuilds after a parameter change. Volume alone never proves a feature is in place.
2. **Build** a stage. Say what each command should change, then compare with the reply: `report: true` on `batch`. A cut that changed no body missed.
3. **Run the checks** and read the numbers. A picture is for the user, never a check.
4. **Fix the cause,** then run every check again, not only the failed one.
5. **Report** each check: expected, measured, pass or fail.

Which command answers which check, with an engine and a robot arm worked through: `reference/check-loop.md`.

`$SKILL` below is the folder this file is in (`~/.claude/skills/solidcraft-checking` for a user install). `scripts/tests/test_facts.py` checks every trap and convention below, and the facts behind the corrections in `solidcraft-modeling`. After a SolidCraft upgrade, run the tests and fix the text where they fail:
`PYTHONDONTWRITEBYTECODE=1 uv run --no-project --with pytest --with build123d pytest -p no:cacheprovider $SKILL/scripts/tests`

## Scripts

An MCP `batch` and a command script (`{"commands": [...]}`, run by `solidcraft-cli run`) take the same command list. Build with a script when the design goes into a repo or must be rebuilt later: a script rebuilds the design from scratch on every run. Subagents share the session's one MCP design, so agents that run in parallel use `solidcraft-cli` only.

In `$SKILL/scripts/`:
- `python3 $SKILL/scripts/run.py script.json [--in <design>] [--save <name>.json]` runs a script and prints `FAIL`, a `WARN` line per feature warning, a `SKETCH` line per sketch above dof 0 and a `BODY` line per body, for the end state and for each `document.inspect` inside the script.
- `scb.py` gives a generator a `Script` with sketch helpers that come out at dof 0 (`hexagon`, `circle`, `rounded_rectangle`, `place`) and `cmd` for any other command. It rejects repeated sketch, feature and body names. Import it with `sys.path.insert(0, "<$SKILL>/scripts")`.
- `uv run --no-project --with build123d python $SKILL/scripts/compare_step.py actual.step expected.step` gives the exact volume of the difference between two STEP files and where it sits. It and the tests run OpenCASCADE through build123d as a separate tool, the way `tools/freecad-oracle` runs FreeCAD: SolidCraft does not use, link, vendor or ship any of it.
- `solidcraft-cli snapshot <design or script> --out shot.png --view iso` renders a PNG to look at.

## Checks in Python
A check that walks values is shorter as a script with the `solidcraft` package (`pip install solidcraft`; it finds an installed app or CLI, or downloads its own version's CLI once): `with sc.headless("bracket.sc") as d: d.mark(); d.call("parameters.change", name="L", expression="80"); print(d.changes())` prints what moved per body. Docs: [python-api.md](https://github.com/tangency-labs/solidcraft/blob/main/docs/python-api.md).

## Steps to add

1. **Parameters and features.** Each parameter comment states the allowed range ("whole number, 4 or more"): the user reads it in the Parameters table, and SolidCraft enforces no range. Derive sizes from measured values, so that a count parameter changes how many features there are, not how big they are. An expression that more than one sketch or feature uses becomes a named parameter. Add the derived numbers the user needs (parts to print) and mark the driving parameters favourite (`parameters.favorite`). Give each thing the user thinks of (a port, a row of standoffs) its own feature, named after it, so it can be found and changed on its own. Choose the origin so that no sketch dimension reaches 0 for any allowed value (trap 1).
2. **Every sketch at dof 0.** A sketch with dof left can solve to a different shape after a parameter change, without an error. `run.py` lists them. Sketches of a model built by hand on 0.29.0 (angled plates, T-slot) were left at dof 4 to 16; sketch chamfers on several corners also raise the dof, and on 0.57 a closed `sketch.line` polyline gets no horizontal or vertical constraints (dof 8 for a rectangle). Add dimensions or constraints, or say in the report that the sketch is not fully constrained.
3. **Every allowed value.** One script of `parameters.change` commands walks each driving parameter to both ends of its range, one change after another, and back to the default, as edits in the app do: trap 1 shows only on the change after the one that reaches 0. Put a `document.inspect {measure: true}` after each end of a range and run the walk with `run.py walk.json --in <design>`. Every state must be clean: no `FAIL`, no `SKETCH`, and `BODY` boxes, volumes, hole positions and walls that match the values you compute for that state. A boolean retry can leave the geometry wrong with only a `WARN` line (trap 4), and a sketch can come back mirrored with the same volume (trap 1): compare positions, not only sizes.
4. **Exact check** when a port has a reference, or a volume gap leaves doubt: export STEP (`file.export {path, bodies}`) and run `compare_step.py`. Before porting, in SolidCraft's own chat or any MCP client, call `skill_reference {"skill":"solidcraft-checking","file":"reference/porting.md"}`. Elsewhere, read `$SKILL/reference/porting.md`.
5. **Parts to print.** Before an STL or 3MF export, run `body.print_faces` (in a script, or through `call_command`): every body to print must be `set`, and `all_set` true. Export with `lay_on_print_faces: true` (see Finish in `solidcraft-modeling`), and compare the export's `print_faces` with the bodies you meant to lay.
6. **Kept in a repo.** Save as `<name>.json` with `run.py build.json --save <name>.json`: a `.json` design stays plain JSON when it is saved again, so git diffs stay readable. Saving over a file leaves `<name>.json.bak`, so ignore `*.bak`. An assembly of linked designs or STEP files: save it with `file.save {linked_bodies: false}` so git diffs stay small (details: `reference/linked-designs-in-git.md`). From then on the design file is the source, and changes go into it with `--in <design> --save <design>`. Copy `$SKILL/templates/test_design.py` next to the design, fill in its cases, set its tolerance as its comment says, and run it until it passes. Expected values come from an exact reference when porting, from hand calculation for simple shapes, or from a build the user has reviewed. After a change, update frozen values only where the change is meant to change them.

7. **Analytic check of corner fillets.** For fillets where edges meet at a vertex, compute the volume from the formulas in `solidcraft-modeling` (`reference/fillets-at-corners.md`) and compare it with `measure`. On 0.57 a 40 mm cube with R5 on all 12 edges measured 61 592.18 mm3 and R19 35 999.60 mm3, both within 0.001 % of the rounded-box formula (0.29.0 was up to 0.025 % off). A larger gap or a changed face count means the fillet is wrong.
8. **Holes, walls and soundness, on every finished part.** Volume cannot place a feature: on 0.77.0 two 60 x 40 x 10 plates with two dia 6 holes both measured 23 434.51 mm3, one with a hole 6 mm out of place. Write the expected values first, from the request and not from the model, then run:
   - `inspect.holes {}`: compare `diameter`, `depth`, `through` and `center` of every hole, and the `quantity` in `groups`. `unchecked` must be empty.
   - `inspect.thickness {"min":"1.2 mm","places":5}`, with `min` set to the wall the process needs. `complete: false` is no pass: send it again until `complete: true`. `thin_places` gives the thickness, face and point of each thin wall (on the plate above, the 1 mm left beside the misplaced hole). Add `edge_margin:"0.5 mm"` when the points are only on sharp edges. It does not finish inside a `dry_run` batch: run it on the kept design. `{"clear":true}` turns the colours off.
   - `inspect.check_body {}`: `verdict` must be `sound` and `complete` true.
   Fix what fails, then run all three again. Report any check that did not complete.

## Traps

1. **Zero distance.** A horizontal or vertical dimension driven to 0 keeps the side its point was drawn on: the next value puts the point back there. So does a distance between two points (`type="distance"`) that a horizontal or vertical constraint holds level or plumb; a distance whose direction other constraints fix has no side to lose. Still check every distance expression against the whole allowed range of each parameter in it, counts included: only the positions catch a point that ended up on the other side (the bounding box, or the geometry against a reference); the volume never changes, and the centre of mass can stay the same. For a point on an axis, pass `x=None` or `y=None` to `place`: it aligns the point instead of dimensioning it.
2. **Counts.** Solid patterns take whole-number counts 1..10000 (1..1000 up to 0.57), a rectangular pattern at most 10000 in all (`too many pattern instances`); a count that reaches 0 fails the rebuild. A fractional count is refused with "a count must be a whole number". Nothing in SolidCraft enforces a parameter range during a parameter change (configuration rules apply only when a configuration row is activated): choose whole-number values in range and write "whole number" and the range in the comment. If rounding is intended, pass `round(n)` as the count (6.4 gives 6 copies, 6.5 gives 7) and use the same rounded value wherever the count positions something, so a centred row stays centred.
3. **Circumscribed polygons.** `sketch.polygon.circumscribed` already keeps the polygon regular. With its centre fixed at the origin, a size dimension and one vertical side give dof 0 without an extra `sketch.constraint.polygon`. `scb.hexagon` still records that explicit constraint.
4. **Boolean retries.** A `Boolean retry: ...` warning means the result may be wrong (see "Boolean warning" in the `solidcraft-modeling` reference), so check the volume of that state. `temporary coincident-face separation` comes from faces that coincide. A tapered tool whose start or end lies on a face of a plain block, or a straight cylinder joined onto the floor of a filleted, shelled box, does not log it. A `tool displacement` warning can show when a join and a cut share one location; a standoff built as a joined cylinder with a cut pilot hole, patterned together, no longer reports it (0.67.1), and its volume is right. Starting cutters about 1 mm past the faces they pierce and sinking joins about 1 mm into the body remain good practice on a single feature. Check the volume of every state either way.
5. **Measurement accuracy.** The `solidcraft-modeling` reference gives how far measured volumes stray from computed ones. Centre of mass and bounding box come out up to about 5e-5 of the part size off. Set test tolerances as the template says.
6. **Expressions.** They have `+ - * / ^ %`, `sin cos tan asin acos atan atan2 sinh cosh tanh asinh acosh atanh sqrt abs min max floor ceil round mod trunc exp ln log log10 pow sign hypot if lt le gt ge eq ne` (`log` is base 10; the hyperbolic ones take and give unit-less numbers), `pi` and units. No comparison operators (`<`, `==`): `lt le gt ge eq ne` give 1 or 0, and `if(condition, then, else)` picks (0.77: `if(lt(a, 6 mm), 10 mm, 20 mm)` with a = 5 gave 10; not on 0.57). Build steps from `floor`, `mod`, `min`, `max` and `sign`, which gives -1 for negative values, 0 at 0 and 1 for positive values. `asin acos atan atan2` return angles, so a unitless parameter cannot hold them.
7. **Snapping.** A point created exactly on an existing point or the origin becomes coincident with it (`connect` defaults to true).
8. **Repeated body names.** A repeated `body_name` is renamed (`Body1`) without an error, so `targets` reach only the first body.
9. **Offset side.** The wrong side of a `sketch.offset` still succeeds; the volume check catches it. Rule: `solidcraft-modeling` red flags; 0.57 numbers (9 000 mm3 inward, 11 000 mm3 outward): `solidcraft-tutorial-recipes`.

## Conventions

- `taper` positive widens along the extrude direction, negative narrows it, also with `direction: negative`.
- `sketch.polygon.circumscribed` with 6 sides and `angle: 0` puts vertices up and down and flat sides facing ±x.
- A pattern of a join or cut feature repeats that join or cut. Put every join before the cuts that must stay open: a later join fills them.
- When a timeline feature fails, `solidcraft-cli run` writes nothing and the error names the feature. `run --in` and `snapshot` also accept a command script in place of a design.
- To build in the user's open app, see the bridged mode in [docs/mcp.md](https://github.com/tangency-labs/solidcraft/blob/main/docs/mcp.md): the app and the server both start with extra flags, so ask the user.
