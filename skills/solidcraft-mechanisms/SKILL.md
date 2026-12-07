---
name: solidcraft-mechanisms
description: Use when building, driving or animating an assembly or mechanism in SolidCraft through its MCP server - components, grounding, joints and joint origins, rigid groups, motion links, closed loops such as an actuator on a hinged panel or a linkage, contact sets, motion studies, degrees of freedom - or when a drive moves nothing, stops early or a part jumps when it is joined. To model the parts themselves, use solidcraft-modeling.
---

# SolidCraft mechanisms

Checked on SolidCraft 0.57 (synced with the official 0.57.0 skill; a revolute join, `joint.drive` and `joint.find_limits` re-run on 0.57: a 30 mm arm turned 90 deg moved its centre from (15, 0) to (0, 15) about the pin, exactly).

> Modified copy: based on the SolidCraft 0.57.0 skill (first copied from 0.24.0), with notes added by SolidCraft-Agent-Skills, the MCP tool names updated for SolidCraft 0.53-0.57 (see the tool table in `solidcraft-modeling/reference.md`), and the reference split into a core read first and files in `reference/` read on demand.

## Overview
An assembly is components placed by joints. Work the mechanism out as world points and axes first: every pin, slide and hinge, which part each one joins, and the value you expect at each pose. Then give every joint origin by those coordinates, and check each step against a number you computed yourself. A drive that reports success can still have moved nothing. Joint origins, types and the common command shapes are in `reference.md` next to this file; gears and cams, motion studies, a worked example, the traps, reply sizes and animation are in `reference/`, read when needed. To build the parts themselves, use `solidcraft-modeling`.

Written against SolidCraft `main` after 0.11.1, which counts the degrees of freedom of closed loops, carries motion links through chains made in any order, and answers drives in degrees with `moved` (and a `reason` when nothing could move).

## Before the first call
1. Read `reference.md` next to this file (in SolidCraft's own chat, where this file is not on disk, call `skill_reference {"skill":"solidcraft-mechanisms"}` instead). Do not read both: the built-in copy is the whole reference and may name tools removed in 0.53 (map them with the tool table in `solidcraft-modeling/reference.md`).
2. **Open:** if the design is not open yet, run `doc.open {path}` (add `new_tab: true` to keep the current design open). When the server is bridged to the app and the current design is `dirty`, ask before opening anything.
3. **Map it:** run `inspect_design {"measure":false,"sketches":false}`, then `call_command joint.list`. `joint.list` shows `fixed` (the grounded occurrences, always with the root, 0), `dof` per occurrence, `conflicts`, the joints, links and named origins, at about 0.5 KB per joint, and `rigid_groups`: one row per imported assembly whose parts move as one (`component.unlock {component}` releases them). On a design with many joints (or an assembly imported before rigid groups, with hundreds of rigid joints, one per placement) use `inspect_design {"joints":"summary"}`, and run `call_command joint.list {"moving_only":true, "dof_free_only":true, "summary":true}`: only the joints that move, the occurrences that can still move, every joint counted by type and `omitted` counting what was left out; `occurrences: [names]` keeps the joints at those parts and inside them, `kinds`, `exclude_rigid` and `exclude_rigid_groups` narrow further. `call_command motion.list` lists the motion studies.
4. **Existing design:** take `edit.checkpoint` in its own call before you move bodies into components. `edit.restore_checkpoint {checkpoint}` goes back exactly, once: restoring uses the checkpoint up, so take a new one to go back again.
5. **Write the plan:**
   - the components, and which one is grounded
   - each joint: type, the two occurrences, its world point and axis, limits
   - each motion link and its ratio
   - for each loop, the relation you will check, such as actuator stroke against hinge angle, and where it should stop
   - the pose to return to before saving

## Build, in stages
1. **Components and grounding.**
   - Bodies made in the root go into components with `component.create {"name":..., "parent":"root", "activate":false}`, then `component.move_bodies {"bodies":[...], "component":...}`.
   - A part that moves in two pieces, such as an actuator's barrel and rod, becomes two components.
   - A design saved in its own file comes in with `component.insert_design {"path":..., "translate":[x,y,z]}` (`"reuse":true` places it again; `"structure":true` keeps its components as a linked subassembly, rigid until `component.link_mode ... flexible:true`): `reference/linked-subassemblies.md`.
   - Ground the base: `occurrence.ground {"occurrence":"Frame:1", "grounded":true}`. The design's first top-level part is grounded when it is made; check `joint.list` `fixed`, and unground it (`"grounded":false`) if it is not the base. A grounded part refuses `occurrence.move`. Occurrences are named `<component>:<n>`. Joint commands also take a component name (its first occurrence); `occurrence.ground` does not.
2. **Open-chain joints in one batch.** Read `occurrence.properties` of each moving occurrence before the batch and after it. If something moved, split the batch to find the joint.
3. **Each joint that closes a loop, in a call of its own.** Then check `conflicts` in its reply.
4. **Motion links.**
5. **Contact sets and the motion study.**

## Joints
- **Origins by world coordinates:** `{"occurrence":..., "point":[x,y,z], "z":[ax,ay,az]}`. Always give `occurrence`; without it the nearest body is used. Use the same form on both sides; `frame`, `face`, `circle` and named origins are in `reference.md`.
- **Pass `flip: true`** when both origins are the same world point and axis, which is the case when you join parts where they sit. Without it, b's z mates against a's and part b turns 180 degrees.
- **Parts already in place:** `joint.as_built {"type":..., "a":..., "b":..., "at":{origin}, "name":..., "limits":[[min,max]]}` keeps them where they are.
- **Values and limits** are degrees for angles and mm for distances. An angle turns right-handed about the joint's z. A drive past a joint's own limits is clamped to them, which is not a failure. A new joint starts at its `values` (default 0); one outside the limits starts at the nearer limit, so the part turns there as it is joined, and the reply's `warnings` say so. `value` drives a joint's first value and `values` the ones it lists; the others keep theirs.
- **Every chain must reach something grounded.** A chain that is neither grounded nor joined to a grounded part holds one of its own parts where the design has it and places the rest, so its parts sit on their joints; only a drive moves nothing there, answering `moved: false` with a `reason` and the part joined to nothing as `unconnected`. `joint.list` lists such chains under `floating`. Fix it with `joint.rigid_group {"occurrences":["Frame:1", ...]}`, or with a joint to the grounded structure.

## Linked and closed motion
- **Motion links:** `joint.motion_link {"a":..., "b":..., "ratio":r, "offset":o}` sets b = r·a + o, clamped to b's own limits. `ratio` is b's units per a's: a pinion that moves its rack 0.5 mm per degree takes `ratio: 0.5`. `offset` is in b's units: degrees for an angle, mm for a distance, or an expression. A mirrored part takes `ratio: -1`, and limits mirrored too. Chains (a drives b, b drives c) work in any order of creation. Drive only the head of a chain.
- **Gears, racks, screws and cams:** links whose ratio comes from sizes or a profile; drive the driver, never the follower. Shapes and traps: `reference/gears-and-cams.md`.
- **Closed loops:** an actuator between a frame and a hinged panel takes three joints besides the hinge:
  - a revolute root pin (frame and barrel)
  - a slider (barrel and rod), with z along the actuator from root to tip on both origins, both at the root pin, and the stroke as its limits
  - a revolute tip pin (rod and panel), which closes the loop

  A four-bar or a slider-crank follows the same pattern. Drive the hinge; the pins and the slider follow.
- **Stops:** at the end of the stroke the drive stops, with `stopped_by_loop: {joint, fraction}` naming the joint that could not follow. A loop that cannot close at all is listed under `conflicts`, and nothing in it moves.
- **dof** counts the loop: here the panel, barrel and rod report 1 each, also at a pose where the actuator lies along its tip pin's path.

## Contact and motion studies
Contact sets stop a drive where two bodies would pass through each other; a motion study keys only the driving joints. For `contact.*`, `motion.study`, `motion.play`, `motion.export`, traces, plots, interference and `joint.sweep`, read `reference/motion-studies.md`.

## Verify
- **Each joint:** `call_command occurrence.properties {"occurrence":"Wing:1"}` (about 2 KB) gives the world bbox, centre of mass and inertia of one occurrence. Joining must not move them.
- **Each drive:** compute the expected value of every follower, and read it back from `joint.list` (degrees and mm, with `unit`). For an actuator from root R to tip T on a panel hinged at H: `L(θ) = |T(θ) - R|`, where `T(θ)` is T turned by θ about the hinge axis through H, and the stroke is `L(θ) - L(0)`. A closed loop matches to 1e-6 mm.
- **Each stop:** solve for where the limit is reached, and compare with the value the drive stopped at. Stops are found by bisection, so they land within about 0.01 degrees.
- **Links:** b must equal r·a + o exactly, unless that is outside b's limits; then b sits at the limit and the mirror stops following.
- **The whole motion:** `motion.play` at a few steps, or one `motion.export`, and compare the poses with the values you planned.
- **Look:** after `motion.play`, `render.start {}` then `render.export {path, job}` writes a picture of that step. `motion.export_animation {"study":..., "path":"tour.gif"}` (or `joint`, `from`, `to`) writes the whole motion as an animated GIF without changing the design.

## Save
- Drive the joints back to the pose you planned to keep (`motion.play` at step 0, or `joint.drive`), then `file.save` (or `file.save_as {path}`).
- An `.urdf` export leaves out each joint that closes a loop, because URDF is a tree.

## Red flags

| Thought | Do instead |
|---|---|
| "The origins are at the same point, so `flip` doesn't matter" | Pass `flip: true`, or the part turns 180 degrees. |
| "The drive answered values, so it moved" | Read `moved`; a chain joined to nothing grounded answers `moved: false` and a `reason`. |
| "Drive the arm joint by joint until the gripper gets there" | `joint.reach {"occurrence":..., "at":..., "point":...}` solves every joint on its chain at once; read `reached` and `error_mm`. |
| "Key every joint of the loop in the study" | Key the driving joint only; the loop follows. |
| "Check the pose with `component.list`" | `occurrence.properties` on the one occurrence. `component.list` is 140 KB on a 36-part assembly. |
| "Open the design with `file.open`" | `doc.open`; there is no `file.open`. |
