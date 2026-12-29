---
name: "solidcraft-mechanisms"
description: "Use when building, driving or animating an assembly or mechanism in SolidCraft through its MCP server - components, grounding, joints and joint origins, rigid groups, motion links, closed loops such as an actuator on a hinged panel or a linkage, contact sets, motion studies, degrees of freedom - or when a drive moves nothing, stops early or a part jumps when it is joined. To model the parts themselves, use solidcraft-modeling."
---

# SolidCraft mechanisms

Checked on SolidCraft 0.77 (synced with the official 0.77.0 skill; the worked example re-run on 0.77.0 gave every documented dof, stroke, centre of mass and stop).

> Modified copy of the official 0.77.0 skill (first copied from 0.24.0): notes added, tool names mapped for 0.53-0.77 (table in `solidcraft-modeling/reference.md`), text shortened, reference split into a core and `reference/` files read on demand.

## Overview
An assembly is components placed by joints. Work the mechanism out as world points and axes first: every pin, slide and hinge, the parts it joins, the value expected at each pose. Give every joint origin by those coordinates; check each step against your own number. A drive that reports success can still have moved nothing. `reference.md`: origins, types, command shapes. `reference/`: gears and cams, motion studies, worked example, traps, reply sizes, animation, linked subassemblies. Parts themselves: `solidcraft-modeling`.

Closed-loop dof are counted, motion links carry through chains made in any order, drives answer in degrees with `moved` (and a `reason` when nothing could move).

## Before the first call
1. Read `reference.md` next to this file. In SolidCraft's own chat call `skill_reference {"skill":"solidcraft-mechanisms"}` instead. Not both: the built-in copy may name tools removed in 0.53 (map with the tool table in `solidcraft-modeling/reference.md`).
2. **Open:** design not open? `doc.open {path}` (`new_tab: true` keeps the current one). Bridged and the current design is `dirty`: ask before opening anything.
3. **Map it:** `inspect_design {"measure":false,"sketches":false}`, then `call_command joint.list`: `fixed` (grounded occurrences, always the root, 0), `dof` per occurrence, `conflicts`, joints, links, named origins (about 0.5 KB per joint), `rigid_groups` (one row per imported assembly moving as one; `component.unlock {component}` releases it). Many joints: `joint.list {"moving_only":true, "dof_free_only":true, "summary":true}` and more filters in `reference/traps-and-reply-cost.md`. `call_command motion.list` lists motion studies.
4. **Existing design:** `edit.checkpoint` in its own call before moving bodies into components. `edit.restore_checkpoint {checkpoint}` goes back exactly, once: restoring uses it up, take a new one to go back again, or pass `keep: true`.
5. **Plan:** the components and which is grounded; each joint (type, two occurrences, world point and axis, limits); each motion link and ratio; for each loop the relation to check (actuator stroke against hinge angle) and where it stops; the pose to return to before saving.

## Build, in stages
1. **Components and grounding.**
   - Bodies in the root: `component.create {"name":..., "parent":"root", "activate":false}`, then `component.move_bodies {"bodies":[...], "component":...}`.
   - A part moving in two pieces (actuator barrel and rod) is two components.
   - A design saved in its own file: `component.insert_design {"path":..., "translate":[x,y,z]}` (`"reuse":true` places it again; `"structure":true` keeps its components as a linked subassembly, rigid until `component.link_mode ... flexible:true`): `reference/linked-subassemblies.md`.
   - A bought part: `file.insert_step {path}` (`component.insert_design` does not read STEP). Place it by faces with `occurrence.align {occurrence, from_face, to_face}`. Many equal fasteners: `parts.insert` with `placements`, one call.
   - Ground the base: `occurrence.ground {"occurrence":"Frame:1", "grounded":true}`. The first top-level part is grounded when made: check `joint.list` `fixed`, unground (`"grounded":false`) if it is not the base. A grounded part refuses `occurrence.move`. Occurrences are `<component>:<n>`. Joint commands also take a component name (its first occurrence); `occurrence.ground` does not.
2. **Open-chain joints in one batch.** Read `occurrence.properties` of each moving occurrence before and after. Something moved? Split the batch to find the joint.
3. **Each loop-closing joint in its own call.** Check `conflicts` in its reply.
4. **Motion links.**
5. **Contact sets and the motion study.**

## Joints
- **A pin, screw or shaft in a hole:** `{"occurrence":..., "circle":[x,y,z]}` on both parts: the joint follows the hole when a parameter moves it. A `point` does not, with no error: a hole moved 20 mm took its pin along with `circle` and left it behind with `point` (0.77). `circle` z points out of the round end, so a pin standing on the rim takes `flip: false`; `flip: true` turned it over.
- **Origins by world coordinates,** where there is no hole or face: `{"occurrence":..., "point":[x,y,z], "z":[ax,ay,az]}`. Always give `occurrence`; without it the nearest body is used. Same form on both sides; `frame`, `face`, `edge` and named origins: `reference.md`.
- **Pass `flip: true`** when both origins are the same world `point` and `z` (joining parts where they sit). Without it b's z mates against a's and b turns 180 degrees.
- **Parts already in place:** `joint.as_built {"type":..., "a":..., "b":..., "at":{origin}, "name":..., "limits":[[min,max]]}` keeps them where they are. Give `at` as a `circle` for a part in a hole; otherwise the joint does not follow the hole.
- **Values and limits:** degrees for angles, mm for distances. An angle turns right-handed about the joint's z. A drive past the limits is clamped to them: not a failure. A new joint starts at its `values` (default 0); outside the limits it starts at the nearer limit, so the part turns there when joined, and `warnings` say so. `value` drives the first value, `values` the listed ones; others keep theirs.
- **Every chain must reach something grounded.** An ungrounded, unjoined chain holds one of its parts where the design has it and places the rest on their joints; only a drive does nothing there: `moved: false`, a `reason`, the unjoined part as `unconnected`. `joint.list` lists such chains under `floating`. Fix with `joint.rigid_group {"occurrences":["Frame:1", ...]}` or a joint to the grounded structure.

## Linked and closed motion
- **Motion links:** `joint.motion_link {"a":..., "b":..., "ratio":r, "offset":o}` sets b = r·a + o, clamped to b's limits. `ratio` is b's units per a's: a pinion moving its rack 0.5 mm per degree takes `ratio: 0.5`. `offset` in b's units (degrees, mm, or an expression). A mirrored part takes `ratio: -1`, limits mirrored too. Chains (a drives b drives c) work in any creation order. Drive only the head.
- **Gears, racks, screws, cams:** ratio from sizes or a profile; drive the driver, never the follower: `reference/gears-and-cams.md`.
- **Closed loops:** an actuator on a hinged panel takes a revolute root pin, a slider (stroke as limits) and a revolute tip pin besides the hinge; a four-bar or slider-crank is the same pattern. Drive the hinge; the rest follows. Origins and axes: `reference/worked-example.md`, Closed loops.
- **Stops:** at the end of the stroke the drive stops with `stopped_by_loop: {joint, fraction}`. A loop that cannot close is listed under `conflicts`; nothing in it moves.
- **dof** counts the loop: panel, barrel and rod report 1 each, also where the actuator lies along its tip pin's path.

## Contact and motion studies
Contact sets stop a drive where two bodies would pass through each other; a motion study keys only the driving joints. `contact.*`, `motion.study`, `motion.play`, `motion.export`, traces, plots, interference, `joint.sweep`: `reference/motion-studies.md`.

## Verify
- **Each joint:** `call_command occurrence.properties {"occurrence":"Wing:1"}` (about 2 KB): world bbox, centre of mass, inertia of one occurrence. Joining must not move them.
- **Each drive, stop and link:** compute each follower's value and read it back from `joint.list`. Formulas and tolerances (closed loop to 1e-6 mm, stops within about 0.01 degrees): `reference/worked-example.md`, Checking drives, stops and links.

## Save
- Drive back to the planned pose (`motion.play` at step 0, or `joint.drive`), then `file.save` (or `file.save_as {path}`).
- `.urdf` export leaves out each loop-closing joint: URDF is a tree.

## Red flags

| Thought | Do instead |
|---|---|
| "The origins are at the same point, so `flip` doesn't matter" | Pass `flip: true`, or the part turns 180 degrees. |
| "The drive answered values, so it moved" | Read `moved`; a chain joined to nothing grounded answers `moved: false` and a `reason`. |
| "Drive the arm joint by joint until the gripper gets there" | `joint.reach {"occurrence":..., "at":..., "point":...}` solves the whole chain at once; read `reached` and `error_mm`. |
| "Key every joint of the loop in the study" | Key the driving joint only; the loop follows. |
| "Check the pose with `component.list`" | `occurrence.properties` on the one occurrence. `component.list` is 140 KB on a 36-part assembly. |
| "Open the design with `file.open`" | `doc.open`; there is no `file.open`. |
