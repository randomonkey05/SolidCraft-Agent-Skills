# SolidCraft command reference for agents

These are the shapes of the commands a part build needs, so an agent rarely has to call `find_commands`. The worked example at the end runs in CI (`skill_reference_example_builds_as_documented` in `crates/mcp/src/tests.rs`).

- Lengths are in mm.
- Lengths take a unit suffix, in parameters and in feature fields: `"16 in"` is 406.4 mm, and `length:"1 in"` works in `solid.box`. `measure` still reports mm.
- Angles inside expressions take units: `"30 deg"`.
- Any numeric field can be an expression that names parameters: `"w/2 - wall - 6"`.

## MCP tools in SolidCraft 0.53-0.57 (bridged to the app)

The 0.53 to 0.57 servers expose eight tools: `batch`, `call_command`, `find_commands`, `measure`, `body_topology`, `inspect_design`, `pending` and `skill_reference`. Everything else is a command id, run with `call_command {"id", "params"}` or as a `batch` step. Older notes and the bundled skills may still name the removed tools:

| Old tool | 0.53-0.57 |
|---|---|
| `execute {command, params}` | `call_command {id, params}` |
| `list_commands`, `describe_command` | `find_commands {query, detail?}` |
| `new_design` | `file.new {name, new_tab?}` (`new_tab: true` keeps the open design) |
| `open` | `doc.open {path, new_tab?}` |
| `save` | `file.save {}` / `file.save_as {path, format?: "json"}` |
| `export` | `file.export {path}`, `file.save_mesh {path}` (3mf/stl), `file.export_step` |
| `screenshot` | `view.isometric` / `view.top` / `view.apply`, then `render.start {}` and `render.export {path, job}` (a 1024 x 768 PNG) |
| `undo`, `redo` | `edit.undo`, `edit.redo` |
| `set_parameter` | `parameters.change {name, expression}` (`parameters.add` for a new one) |
| `check_parameters` | `inspect.parameter_variants {variants}` |
| `compare_picture` | `inspect.compare_picture` |
| `crash_reports` | `diagnostics.crash_reports`, `diagnostics.crash_report {id}` |
| `running`, `cancel` | `pending` (waits up to 60 s for a request still running); cancel from the app's operations panel |

**Several open designs:** after `file.new` or `doc.open` with `new_tab: true`, check `document.list` and call `document.activate {document_id}` before editing. Seen on 0.53: a `batch` with `edit.undo` and `file.save` acted on another open tab than the `call_command` calls just before it.

## Sketch planes: where sketch (x, y) lands in the world

| `plane` | sketch x | sketch y | normal (+distance) |
|---|---|---|---|
| `"XY"` | +X | +Y | +Z |
| `"XZ"` | +X | **-Z** | +Y |
| `"YZ"` | +Y | +Z | +X |
| `{origin, x_dir, y_dir}` | x_dir | y_dir | x_dir x y_dir |

- `offset: "expr"` on `sketch.create` moves the plane along its normal and follows parameters.
- **Front wall (-Y) of a part centred on the origin:**
  - Sketch on `{"plane":"XZ","offset":"-d/2"}`.
  - Draw a feature at height z at sketch y = **-z**.
  - A cut with a positive distance goes into the wall.
- **Top face:** sketch on `{"plane":"XY","offset":"h"}`.
- **Hole direction:** `solid.hole {sketch}` drills into the part from the face nearest the sketch. A hole sketch at z=0, or below the part, drills up into the bottom face. Put the sketch on the face the hole starts from.

## Features

| Command | Minimal params | Traps |
|---|---|---|
| `solid.extrude` | `distance` | `profiles` defaults to **every region**, with a region inside another as a hole in it: two concentric circles give a ring. Pick regions with `[{"point":[x,y]}]` or `[index]`. Other options: `operation` (new/join/cut/intersect/auto), `direction` (positive/negative/symmetric), `through_all: true`, `start_offset`, `to`/`from` (To/From Object: a point `[x,y,z]`, or `{"plane":"Name"}` / `{"construct_point":"Name"}`, which the extrude follows when a parameter moves it; a slanted plane cuts the end along it, a plane the extrusion runs along is refused). A cut that misses reports success. |
| `solid.box` | `length`, `width`, `height` | `center:[x,y,z]` or `corner`. The quickest way to block out a part. `body_name` names the body it makes. With `operation:"cut"`, `targets:["Top"]` cuts only the bodies listed, so the cutter can pass through other bodies. |
| `solid.cylinder` | `radius` or `diameter`, `height` | `base` is the centre of the bottom (default origin), `axis` defaults to `Z`. Expressions work in `base`, and unitless ones in `axis`; `references` ties the base to edges, and `solid.cone` takes the same (see `reference/more-features.md`). Always pass `operation`. `body_name` and `targets` work as for `solid.box`. |
| `sketch.slot.overall` / `sketch.slot.center_to_center` | `p0`, `p1` (overall ends / arc centres), `width` | Ids and dof are in `reference/sketch.md`. |
| `solid.fillet` / `solid.chamfer` | `edges:[[x,y,z]]`, `radius` / `distance` | The pick snaps to the **nearest** edge. A pick farther than 5% of the body's size from every edge is refused, so check that the face count changed. A pick where two bodies have an edge, shown or hidden (parts touching, the halves of a split), is refused naming both: give `body`. One pick takes the whole tangent chain: a rounded rim needs 1 point, not 8. |
| `solid.shell` | `faces:[[x,y,z]]`, `thickness` | A point on each face to remove, or its name from `body_topology`. Fillet first, except an edge of a removed face or a fillet between curved faces (see Order in `SKILL.md`). Bodies with lofted or swept faces are refused (`offset: only bodies with planes, cylinders, cones, spheres and tori`): hollow a loft with a smaller loft and `operation: cut`. |
| `solid.hole` | `position:[x,y,z]` on a face (numbers or length expressions such as `["40", "width/2", "t"]`, which the hole then follows) + `diameter`, or `sketch` (+ `points`) | `clearance:"M3"`. `depth` defaults to through all and, like `cb_depth`, is measured from the snapped entry face, not from `position` (`measure_from:"position"`: see `reference/more-features.md`). `type` is one of simple/drilled/counterbore/countersink. A `countersink` needs `cs_diameter` and `cs_angle`; a `counterbore` needs `cb_diameter` and `cb_depth`, or `head:"ISO 4762"` (socket head) / `"ISO 7380-1"` (button head) with `clearance`: the recess is then the head's diameter plus `head_gap` (default 0.5 mm) each side, and the head's height plus `head_gap` deep. `head:"ISO 10642"` (countersunk head) with `clearance` makes a 90° countersink the head's diameter plus `head_gap` each side wide instead. `position` is a fixed point; to tie it to the part, add `references: [{edge:[x,y,z], distance}]` (up to two straight edges of the face): the centre then sits at those distances from the edges and follows them. |
| `solid.pattern.rectangular` | `features` or `bodies`, `dir1`, `count1`, `spacing1` (+ `dir2`, `count2`, `spacing2`); `distance1`/`distance2`: `count_extent` (count + `extent1`, first copy to last), `spacing_extent` (spacing + `extent1`, `copy_at_end1`) or `count_list` (count + `spacing_list1`, or `spacing_list2` for direction 2; gaps used in turn and repeated) | Spacing and extent take expressions and follow parameters. `skip` omits placements; `skip_members` omits individual openings or bodies (see below). |
| `solid.pattern.circular` | `features` or `bodies`, `axis` (`"Z"`, `{origin, dir}` whose origin may be length expressions the pattern follows, or `{face: [x,y,z]}` / `{edge: [x,y,z]}` on a cylinder wall or circular edge, which the pattern follows), `count` | `angle` defaults to 360 deg. A full pattern keeps the COM on the axis, so check its radius with a top-view picture. Supports `skip` and `skip_members` (see below). |
| `solid.mirror` | `features:[names]` or `bodies:[names]`, `plane` (`XY`/`XZ`/`YZ`, a construction plane, or `{origin, normal}` whose origin may use length expressions) | Follows parameters. A mirror or pattern feature cannot be listed in `features` of another mirror or pattern, but `bodies` can mirror the body it made. The mirror is a new body with the first free default name: `Body1`, `Body2` from `features`, and `Side (2)`, `Side (3)` from `bodies:["Side"]`. Read the name from `created_bodies`. With `combine:true`, a mirror that overlaps the original joins it and makes no new body. `features` copies only the features listed, so a later cut is left out unless you list it too. `bodies` copies the finished body. To name the mirror, use `body.rename {"body":"Side (2)","name":"Side_L"}`. The new name stays when parameters change. |

- **Names:** name every feature (`"name":"Standoff"`) and keep names unique across sketches and features. `timeline.roll_to {"feature":"Plate"}` picks the first match, which can be the sketch.
- **Counts as parameters:** `parameters.add {"name":"n","expression":"6","unit":""}` creates a unitless parameter, and `"count":"n"` uses it in a pattern.
- **Holes on a parametric bolt circle:**
  1. Cut one hole with `solid.cylinder {"diameter":6.6,"height":"T + 2","base":["bcd/2",0,-1],"operation":"cut","name":"BoltHole"}`.
  2. Repeat it with `solid.pattern.circular {"features":["BoltHole"],"axis":"Z","count":"n"}`.

  Both the radius and the count follow their parameters.
- **Parameter changes:** for one change, call `call_command parameters.change {"name":"L","expression":"120 mm"}`. For several, use one `batch` of `parameters.change` steps (with `coalesce_parameters: true` for one rebuild).
- **Primitive booleans:** a `solid.box` or `solid.cylinder` cut that touches curved faces of the target can fail with `the exact fallback ... takes planar faces only`. Use a sketch profile and an extrude cut instead, for example a slot sketch rather than a box plus 2 cylinders.

## Read when needed

This file is the part read before the first call. The rest is in `reference/`, read when the topic comes up:

| File | Read when |
|---|---|
| `reference/sketch.md` | you count sketch ids, constrain a slot, or dimension circles and arcs |
| `reference/worked-example.md` | you want a complete one-batch build to copy (plate with counterbored holes) |
| `reference/measure-and-errors.md` | you read a `measure` reply or a boolean warning, an error comes back, a reply is large, or you set the camera |
| `reference/fillets-at-corners.md` | you fillet or chamfer edges that meet at a corner, or near the radius limit |
| `reference/command-scripts.md` | there is no MCP session and you run the commands from a shell with `solidcraft-cli` (`eval`, `run`, `--param`) |
| `reference/more-features.md` | you use a finger joint, a path pattern, a loft with connectors, skip copies in a pattern, need pattern copy names, a hole that starts in the air (`measure_from`), or an angled or edge-referenced cylinder |
