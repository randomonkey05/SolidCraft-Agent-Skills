# SolidCraft command reference for agents

Command shapes a part build needs, so `find_commands` is rarely needed. The worked example (`reference/worked-example.md`) runs in SolidCraft's CI.

- Lengths in mm. Unit suffixes work in parameters and feature fields: `"16 in"` is 406.4 mm; `length:"1 in"` works in `solid.box`. `measure` still reports mm.
- Angles in expressions take units: `"30 deg"`.
- Any numeric field takes an expression naming parameters: `"w/2 - wall - 6"`.

## MCP tools in SolidCraft 0.53-0.77 (bridged to the app)

0.53-0.57: eight tools (`batch`, `call_command`, `find_commands`, `measure`, `body_topology`, `inspect_design`, `pending`, `skill_reference`). 0.77: the same eight plus `run_script` (many computed steps), `screenshot` (pictures) and `conjure_mode`. Use the ones your tool list shows: on 2026-12-29 a chat linked through the Claude desktop app saw only the eight, with the app on 0.77.0. Everything else is a command id: `call_command {"id", "params"}` or a `batch` step. Older notes and the bundled skills may name removed tools:

| Old tool | When it is not in your tool list |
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

**Several open designs:** after `file.new` or `doc.open` with `new_tab: true`, check `document.list`, then `document.activate {document_id}` before editing. Seen on 0.53: a `batch` with `edit.undo` and `file.save` acted on another tab than the `call_command` calls just before it.

## Sketch planes: where sketch (x, y) lands in the world

| `plane` | sketch x | sketch y | normal (+distance) |
|---|---|---|---|
| `"XY"` | +X | +Y | +Z |
| `"XZ"` | +X | **-Z** | +Y |
| `"YZ"` | +Y | +Z | +X |
| `{origin, x_dir, y_dir}` | x_dir | y_dir | x_dir x y_dir |

- `offset: "expr"` on `sketch.create` moves the plane along its normal and follows parameters.
- **Front wall (-Y), part centred on the origin:** sketch on `{"plane":"XZ","offset":"-d/2"}`. A feature at height z sits at sketch y = **-z**. A cut with positive distance goes into the wall.
- **Top face:** sketch on `{"plane":"XY","offset":"h"}`.
- **Hole direction:** `solid.hole {sketch}` drills from the face nearest the sketch. A hole sketch at z=0 or below the part drills up into the bottom face. Put the sketch on the face the hole starts from.

## Features

Short form. Full rows (extrude `to`/`from`, hole types and heads, pattern distance modes and `skip`, mirror naming): `reference/more-features.md`.

| Command | Minimal params | Traps |
|---|---|---|
| `solid.extrude` | `distance` | `profiles` defaults to **every region**; a region inside another is a hole: two concentric circles give a ring. Pick with `[{"point":[x,y]}]` or `[index]`. Options: `operation` (new/join/cut/intersect/auto), `direction` (positive/negative/symmetric), `through_all: true`, `start_offset`, `to`/`from`. A cut that misses reports success. |
| `solid.box` | `length`, `width`, `height` | `center:[x,y,z]` or `corner`. Quickest block-out. `body_name` names the body. With `operation:"cut"`, `targets:["Top"]` cuts only the listed bodies. |
| `solid.cylinder` | `radius` or `diameter`, `height` | `base` = centre of the bottom (default origin), `axis` default `Z`. Expressions work in `base`, unitless ones in `axis`; `references` ties the base to edges; `solid.cone` takes the same. Always pass `operation`. `body_name`, `targets` as `solid.box`. |
| `sketch.slot.overall` / `sketch.slot.center_to_center` | `p0`, `p1` (overall ends / arc centres), `width` | Ids and dof: `reference/sketch.md`. |
| `solid.fillet` / `solid.chamfer` | `edges:[[x,y,z]]`, `radius` / `distance` | Pick snaps to the **nearest** edge; farther than 5% of the body size is refused, so check the face count changed. An edge two bodies share (touching parts, split halves) is refused naming both: give `body`. One pick takes the whole tangent chain: a rounded rim needs 1 point, not 8. |
| `solid.shell` | `faces:[[x,y,z]]`, `thickness` | A point on each face to remove, or its name from `body_topology`. Fillet first, except an edge of a removed face or a fillet between curved faces (Order in `SKILL.md`). Lofts: refused up to 0.57; on 0.77 a loft through three circles and a square-to-circle loft both shelled 2 mm. If one is refused, cut a smaller loft from it. |
| `solid.hole` | `position:[x,y,z]` on a face (numbers or length expressions such as `["40", "width/2", "t"]`, which the hole follows) + `diameter`, or `sketch` (+ `points`) | `clearance:"M3"`. `depth` defaults to through all, measured from the snapped entry face. `type`: simple/drilled/counterbore/countersink; `head:"ISO 4762"` sizes a counterbore from `clearance`. `references: [{edge:[x,y,z], distance}]` (up to two straight edges) ties the centre to the part. `allowance:"print_allowance"` adds one parameter to every hole and keeps it an M3 hole (0.77: 3.4 became 3.6 at 0.2 mm). |
| `solid.pattern.rectangular` | `features` or `bodies`, `dir1`, `count1`, `spacing1` (+ `dir2`, `count2`, `spacing2`) | Spacing and extent take expressions and follow parameters. `skip`, `skip_members` omit copies. |
| `solid.pattern.circular` | `features`, `bodies` or `faces` (0.77: the faces of a hole or pocket that is no feature of its own), `axis` (`"Z"`, `{origin, dir}`, or `{face: [x,y,z]}` / `{edge: [x,y,z]}` on a cylinder), `count` | `angle` default 360 deg. A full pattern keeps the COM on the axis: check its radius with a top-view picture. |
| `solid.mirror` | `features:[names]` or `bodies:[names]`, `plane` (`XY`/`XZ`/`YZ`, a construction plane, or `{origin, normal}`) | Follows parameters. Up to 0.57 a mirror or pattern feature cannot go in `features` of another; on 0.77 it can, up to 8 deep, listed with the feature it repeats. `bodies` can mirror the body it made. New body name: read `created_bodies`; rename with `body.rename`. `features` copies only the listed features (a later cut is left out); `bodies` copies the finished body. `combine:true` joins an overlapping mirror. |

- **Names:** name every feature (`"name":"Standoff"`), unique across sketches and features. A name shared by a sketch and a feature is refused on 0.77 (`ambiguous feature`; older releases took the first match): give the numeric id.
- **Angles and lines:** a positive `solid.revolve` angle turns the profile toward the sketch plane's normal, not by the right-hand rule. `sketch.line` takes `points`; `sketch.constraint.fix` takes `entity`.
- **Edit in place:** `timeline.inspect {feature}` shows the stored field names (Cylinder `radius`, Extrude `extent.distance`), then `timeline.edit {feature, set}`. `parameters.change` is for parameters only.
- **Counts as parameters:** `parameters.add {"name":"n","expression":"6","unit":""}` makes a unitless parameter; `"count":"n"` uses it.
- **Holes on a parametric bolt circle:** cut one hole with `solid.cylinder {"diameter":6.6,"height":"T + 2","base":["bcd/2",0,-1],"operation":"cut","name":"BoltHole"}`, then `solid.pattern.circular {"features":["BoltHole"],"axis":"Z","count":"n"}`. Radius and count follow their parameters.
- **Parameter changes:** one change: `call_command parameters.change {"name":"L","expression":"120 mm"}`. Several: one `batch` of `parameters.change` steps (`coalesce_parameters: true` for one rebuild).
- **Primitive booleans:** a `solid.box` or `solid.cylinder` cut touching curved faces can fail with `the exact fallback ... takes planar faces only`. Use a sketch profile and an extrude cut (a slot sketch, not a box plus 2 cylinders).

## Read when needed

| File | Read when |
|---|---|
| `reference/sketch.md` | counting sketch ids, constraining a slot, dimensioning circles and arcs |
| `reference/worked-example.md` | a complete one-batch build to copy (plate with counterbored holes) |
| `reference/measure-and-errors.md` | reading a `measure` reply or boolean warning, an error, a large reply, setting the camera |
| `reference/fillets-at-corners.md` | fillets or chamfers on edges meeting at a corner, or near the radius limit |
| `reference/code-mode.md` | `run_script` is in your tool list and the part has loops, computed positions or many steps |
| `reference/command-scripts.md` | no MCP session: commands from a shell with `solidcraft-cli` (`eval`, `run`, `--param`) |
| `reference/more-features.md` | full feature rows, finger joint, path pattern, loft connectors, skip copies, copy names, hole start in the air (`measure_from`), angled cylinder, cell grids, print faces |
