# SolidCraft mechanism reference for agents

Command shapes an assembly needs, so `find_commands` is rarely needed. All run through `call_command` or a `batch` (SolidCraft 0.53+ MCP; older servers called it `execute`). The worked example runs in CI (`mechanisms_skill_example_moves_as_documented` in `crates/mcp/src/tests.rs`).

- Joint values, limits and study keys: degrees for angles, mm for distances. Expressions work: `"30 deg"`, `"stroke/2"`.
- Points and axes are world coordinates, as the model sits when the joint is made.

## Joint origins

Each of `a` and `b` in `joint.create` is one of:

| Form | Shape | Notes |
|---|---|---|
| Point | `{"occurrence":"Wing","point":[0,30,0],"z":[1,0,0]}` | For a place with no hole or face. `z` is the joint axis (default +Z). Fixed in the part: does not follow a hole or face a parameter moves, and nothing reports it. |
| Frame | `{"occurrence":"Wing","frame":{"origin":[0,30,0],"z":[1,0,0],"x":[0,1,0]}}` | `x` fixes where angle 0 is. |
| Face | `{"occurrence":"Wing","face":[0,20,3]}` | Centre of the planar face through that point, axis along its normal. Follows that centre, not a hole in the face: a plate 12 mm longer at one end moves it 6 mm. |
| Circle | `{"occurrence":"Actuator rod","circle":[0,32,0]}` | The form for a screw, pin or shaft in a hole. Centre of the round end there, axis out of it. Pick the rim, the wall or the centre. Follows the hole. Leave `z` out, or it may become a fixed point. |
| Edge | `{"occurrence":"Wing","edge":[0,40,3]}` | Middle of the straight edge there; follows it. On a round edge use `circle`. |
| Named | `"Hinge on frame"` | Made first with `joint.origin {"name":..., "occurrence":..., "point":[...], "z":[...]}`. |

- `occurrence`: an occurrence name (`Wing:1`), an id, or a component name (its first occurrence). Without it the body nearest the point is used: the wrong part where two touch.
- **Part in a sub-assembly placed more than once:** add `"path"`, occurrence ids from the root down to `occurrence` (`occurrence.properties` reports a placement's `path`). Without it, the first copy is meant; `joint.list` names that copy, and a joint there holds or moves the whole copy.
- **Same form on both sides.** `point` derives its x axis from z. A `frame` with `x` on one side and a `point` on the other turned a test panel 90 degrees when joined.
- **`flip`:** `false` (default) mates the origins as two faces meet: b's z points against a's. Two origins at one point with the same `z` then turn b 180 degrees, and a loop-closing joint reports a conflict ("off by 71 mm and 180 degrees" on SELENE). `true` lines b's z up with a's: parts stay put. Change later with `joint.edit {"joint":..., "flip":true}`.
- **Moving a side:** `joint.edit` takes `a` or `b` in joint.create's form, so a joint moves its attachment without delete and recreate; limits, values and expressions stay.

## Joint types

| `type` | Values, in order | Units |
|---|---|---|
| `rigid` | none | |
| `revolute` | angle | deg |
| `slider` | distance along z | mm |
| `cylindrical` | angle, distance | deg, mm |
| `pin_slot` | angle, slide | deg, mm |
| `planar` | x, y, angle | mm, mm, deg |
| `ball` | yaw, pitch, roll | deg |

A slider's value grows as b moves along +z of its origin. Give both origins the same point, so 0 is the modelled position.

## Commands

```json
{"command":"component.create","params":{"name":"Actuator rod","parent":"root","activate":false}}
{"command":"component.move_bodies","params":{"bodies":["Rod"],"component":"Actuator rod"}}
{"command":"occurrence.ground","params":{"occurrence":"Frame:1","grounded":true}}
{"command":"joint.create","params":{"type":"slider","name":"Stroke","flip":true,"limits":[[-5,10]],"a":{"occurrence":"Actuator barrel","point":[0,0,-40],"z":[0,0.6,0.8]},"b":{"occurrence":"Actuator rod","point":[0,0,-40],"z":[0,0.6,0.8]}}}
{"command":"joint.as_built","params":{"type":"revolute","a":"Frame","b":"Wing 2","at":{"occurrence":"Frame","point":[0,0,0],"z":[1,0,0]},"name":"Hinge 2","limits":[[-60,0]]}}
{"command":"joint.rigid_group","params":{"occurrences":["Frame:1","Lamp:1"]}}
{"command":"joint.motion_link","params":{"a":"Hinge","b":"Hinge 2","ratio":-1}}
{"command":"joint.drive","params":{"joint":"Hinge","value":20}}
{"command":"joint.drive","params":{"joint":"Spindle","values":[30,5]}}
{"command":"joint.reach","params":{"occurrence":"Gripper","at":[120,0,40],"point":[60,80,40],"z":[0,0,-1],"axis":[1,0,0],"quiet":true}}
{"command":"joint.limits","params":{"joint":"Hinge","min":0,"max":60}}
{"command":"joint.edit","params":{"joint":"Hinge","flip":true}}
{"command":"joint.delete","params":{"link":0}}
{"command":"occurrence.properties","params":{"occurrence":"Wing:1"}}
{"command":"component.insert_design","params":{"path":"parts/hinge.sc","translate":[0,0,50]}}
{"command":"component.link_mode","params":{"component":"hinge","occurrence":"hinge:2","flexible":true}}
```

- `joint.create` and `joint.as_built` start at `values` (default 0); outside the limits, at the nearer limit, and `warnings` say the part turned when joined.
- `joint.as_built` takes occurrences, not origins. `at` is the joint frame (default: b's component origin); as a `circle` it follows the hole.
- `joint.rigid_group` joins every occurrence to the first with a rigid as-built joint; its parts do not follow a hole that moves.
- `parts.insert {family, size, length, parent, placements:[{point, direction?}]}` puts one standard part at up to 1000 poses in one call, without joints; `at` seats parts in holes with a rigid joint each.
- `joint.motion_link`: b = ratio·a + offset, clamped to b's limits; `ia`/`ib` pick a value of a multi-value joint; `joint.delete {"link": n}` removes link n. Units and the pinion formula: `reference/gears-and-cams.md`.
- `joint.drive`: `values` drives the listed values in order (`Spindle` above is cylindrical: 30 degrees, then 5 mm); `value` the first; others keep theirs or follow in a closed loop. Clamped to limits. Reply: `values` as `joint.list` gives them (`{name, value, unit, limits}`), `moved`, and a `reason` when nothing can move.
- `joint.reach` (inverse kinematics): moves the chain so point `at` reaches `point`, within limits, through links, loops kept closed. Reply: `reached`, `error_mm`, `values`, `moved`, `stopped_by_limit` or `stopped_by_loop`. Contact sets are not checked. Full options (`z`, `axis`, `joints`, `from`): `reference/traps-and-reply-cost.md`.

## Read when needed

| File | Read when |
|---|---|
| `reference/gears-and-cams.md` | gears, racks, screws, cams, motion-link units |
| `reference/motion-studies.md` | contact sets, a motion study, a trace, a plot, interference, a sweep until contact |
| `reference/worked-example.md` | a complete closed-loop build to copy (panel on an actuator), the same at scale (SELENE), checking drives, stops and links |
| `reference/traps-and-reply-cost.md` | a joint, drive or link misbehaves, a reply is large, `joint.reach` options, big assemblies |
| `reference/animation.md` | showing the motion as a GIF or pictures |
| `reference/linked-subassemblies.md` | a saved design linked in with `component.insert_design` (`structure`, `reuse`, flexible occurrences, `path` to one placement), with a worked hinge example |
