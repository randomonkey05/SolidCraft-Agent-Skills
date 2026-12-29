# Reading replies, errors and the camera

Part of the `solidcraft-modeling` reference, split out of `reference.md` to be read on demand.

## Reading `measure`

- **Tolerance:** analytic and measured volumes agree to about 0.001-0.01%, so treat a gap that small as a match. Long shallow arcs measure worse, about 0.1% (R 1000 mm over 20 degrees).
- **Face counts:** compare the logical `faces`, not the larger `kernel.faces`.
- **Reply types:** `parameters.change` returns `recomputed` as a number. A batch reply echoes every step.
- **Boolean warning:** a feature `warning` such as `Boolean retry: temporary coincident-face separation up to 2.050000e0 mm per face` means the kernel nudged faces that coincide. A join flush on a face, such as a cylinder joined onto the floor of a shelled box, or a tapered cut that starts on a face, does not log it. When the volume still matches your number the warning is harmless. When it does not, the retry may have left the geometry wrong, with no error. A standoff built as a joined cylinder with a cut pilot hole, patterned together, reports `tool displacement` (moving a tool by about 2e-4 mm) but its volume agrees with the analytic growth; a boss with its hole as one ring profile (two concentric circles, extrude the ring) builds without a warning at every height tried (3 to 20 mm).

## Reply cost (0.8, plate example)

| Call | Size |
|---|---|
| `find_commands {query}` | Returns the 5 best matches (`limit` up to 25, `detail: true` for the full parameter notes). Search with a distinctive word such as `"hole"` or `"slot"`. |
| `body_topology` | 25-45 KB |
| `inspect_design {}` | 12 KB, and it grows with the sketches |
| `inspect_design {"measure":false,"sketches":false}` | 4 KB for one part: parameters, timeline errors, bodies. About 65 B more per body (14 KB at 210 bodies) |
| `sketch.inspect` | 5 KB per small sketch |
| `parameters.list {"filter":"feature"}` | 3 KB |
| `measure {}` | about 0.9 KB per body: volume, bbox, COM, face/edge/vertex counts. On a large design, `call_command inspect.measure {"bodies":[...]}` measures only the listed bodies |
| `sketch.solve` | under 100 B: dof, status, profile count |
| `render.start {}` then `render.export {path, job}` | a 1024 x 768 PNG of the current camera (set it with `view.isometric`, `view.top`, `view.apply`). The 0.53 MCP has no `screenshot` tool; in a desktop session, computer use can also capture the window. |

## Errors

| Error text | Fix |
|---|---|
| `... is not available right now: no sketch is being edited` | Run `sketch.create` or `sketch.edit {sketch}` first, or name the sketch in the command's `sketch` parameter. |
| `<Sketch> is a sketch, which a mirror or pattern cannot copy` | Pick the features built from the sketch (its extrude), or mirror or pattern the curves inside the sketch with `sketch.mirror` or `sketch.pattern.*`. |
| `unknown sketch entity 'p1'` | Use the ids from `created`. A circle's centre is `c1.center`. |
| `the corner must join exactly two lines` | Up to 0.57: a `rectangle.center` corner. On 0.77: more than two drawn lines meet there. Use the `{a, b}` form. |
| `` `cs_diameter` must be a number or an expression `` | Countersinks need `cs_diameter` and `cs_angle`, even with `clearance`. |
| `unsupported dimension role for this creator` | Check the roles table in `reference/sketch.md`. |
| `<Feature> cannot be patterned or mirrored yet` | Common up to 0.57; on 0.77 mirrors and patterns can be repeated up to 8 deep. Pattern the original feature, for example one 2x2 rectangular pattern. |
| `an edge is a point [x,y,z], {point} or {body, index}` | An edge pick contained an expression. Use plain numbers. |
| `boolean Cut: the operation failed ... planar faces only` | See "Primitive booleans" under Features in `reference.md`. |

## Camera (`view.apply`, the camera `render.start` uses) (tested on 0.29.0)
- Observer azimuth = -90 deg - yaw. Front view yaw 0, left +pi/2, right -pi/2, back pi; iso is yaw -pi/4, pitch 0.615.
- `camera: {target, yaw, pitch, distance, fov?}` (radians, mm). A row of parts about 600 mm long fitted in the frame with distance about 650 and pitch 0.45.

## Positions and pictures

- **Positions:** `measure` does not say where a feature sits.
  - Asymmetric part: check the COM shift you computed.
  - Symmetric part (mirror, pattern): COM does not move. Take a top-view picture (`view.top`, `render.start`, `render.export`) and compare pixel distances against a known size.
  - Round holes and bosses: `body_topology {"body":"Body1","faces":"cylinders"}`, one entry per cylinder (`radius`, `origin`, `axis`, `extent`, merged `names`), a few lines. Holes of one radius on one axis (blind holes from both sides) merge into one entry whose `extent` spans the material between them: check depths with the `measure` volume. Square holes and rectangular bosses have no entry: use the top view.
  - Full `body_topology` is a last resort: 25-45 KB, cylinders split into half faces.
- **Final look:** `view.isometric` (and `view.fit`), then `render.start {}` and `render.export {path, job}` with the returned `job`: a 1024 x 768 PNG of the app's current camera. `view.top` for features inside walls, which iso hides. Bridged server: `view.isometric` and `view.top` turn the user's camera; restore with `view.apply` if they want their view kept.

## Comparing proposals

- **Compare proposals:** `call_command inspect.parameter_variants` with named value sets, when several parameters change together or to try values without keeping them. Compare baseline and each result's volume, mass, regressions before choosing. Every variant starts from the open design and leaves it unchanged.
