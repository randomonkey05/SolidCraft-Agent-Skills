---
name: "solidcraft-assemblies"
description: "Use when building multi-part assemblies in SolidCraft, static or moving (rovers, linkages, robots, enclosures): minimise distinct bodies, reuse and mirror instances, and keep moving parts collision-free."
---

# SolidCraft assemblies: repeatability first, no collisions in motion

Checked on SolidCraft 0.57 (the commands it names checked against the 0.57 server; the method is version independent).

Any assembly, static (enclosures, frames, fixtures) or moving (linkages, suspensions, legs, arms). Goal: easy to edit later. Change one body, every instance follows.

## 0. Housekeeping
- One folder per model, all its files inside. Changes: same folder, new name (`model_v2`); never overwrite earlier versions. Setup restricts where the app saves? Create the folder first.
- Always deliver a screenshot; moving assemblies also one in a non-home pose.
- Reply in the user's language.

## 1. Plan repeatability BEFORE modelling
Write a part table first: part type, instance count, how each instance is derived. Target: distinct bodies = part types, not physical parts. Look for, in order:
1. **Identical parts:** one component, N instances (wheels, fasteners, standoffs, identical links, brackets).
2. **Mirrored parts:** model one side; the other is a mirror instance (left/right arms, brackets). A separate body only if NOT a mirror image (different or handed features).
3. **Symmetric parts** about their own mid-plane: translate or rotate the instance; no mirror.
4. **Patterns:** rotational or linear repeats (3 or 4 legs, 6 wheels, bolt circles) are instances of one component placed by matrix.
5. **One rigid body spanning several places** (chassis, frame, rocker plate joining several joints) stays ONE body. Do not split it or replace it with lookalikes.
6. **Parametrise** shared sizes (wheel diameter, link length, track width) so one edit propagates.

Example, lunar rover: 1 wheel body x 6, 1 hub/motor body x 6, rocker arm A + mirror, bogie arm A + mirror, 1 chassis. Not 6 wheels, not 2 different arms for one function.

Check before building: would a user expect all copies to change when one body is edited? Then they must be instances.

## 2. Building instances
- Build the part once in its own component, in a handy local frame (origin at the joint axis or part centre). Then `occurrence.copy` + `occurrence.move` with a rigid row-major 3x4 matrix. Use `"tolerance": 1e-6` on `occurrence.move` to avoid 'matrix is not rigid'.
- Mirror instances: reflected matrix (determinant -1), e.g. about XZ: diag(1,-1,1). Move refuses reflections? Use the mirror feature or component mirror; never rebuild a second body by hand.
- Planar parts: model flat, thickness along the stack axis, offset instances along it; flip only parts not symmetric about their own plane.
- Custom-plane sketches: explicit `{origin, x_dir, y_dir}` when orientation matters (named planes can flip an axis).
- Meaningful names (`Wheel`, `RockerArm`, `RockerArm_mirror`): the browser tree reads like the part table.

## 3. Static assemblies
- Place with exact coordinates from the part table; verify with `measure` and bounding boxes, not by eye.
- Check interferences between touching parts: shared faces fine, overlapping volumes not. Fasteners and holes: same instance pattern, spacing from one parameter.
- One clearance parameter (e.g. 0.2-0.4 mm for printed parts).

## 4. Moving assemblies (mechanisms)
**Core rule: moving parts never collide with each other or fixed parts at any point of the motion.**

Design rules
- **Layer map:** planar linkages give each moving link its own layer along the rotation axis (own coordinate, >= 1 mm gap to neighbours). Make the layer table (part -> axial position) before building.
- **No pins in the middle of the working plane:** a part's pin or bar lies outside the layers of parts sweeping across it. One rigid body joining several joints is ONE body with pins extending axially outside the moving layers, not several bodies with mid-plane pins.
- Fixed parts (chassis, frame) sit outside the moving layer range, stubs and pins only where a joint needs them.
- Pin diameter < bore by the clearance parameter; shoulders or washers hold axial position.

Joints
- Parts in their start pose first, then `joint.as_built` (type `revolute`/`rigid`/`slider`, `a`/`b` occurrence ids, `at: {point, z: axis}`, `quiet: true`). Joint axis `z` = real rotation axis.
- Ground only the fixed part. Each moving occurrence ends with the expected dof (normally 1 in a single-DOF mechanism; check the `dof` list).
- Drives that must stay in sync: `joint.motion_link` with ratio/offset. Drive with `joint.drive {joint, value}`.

Verification (mandatory)
1. Drive the full range (rotary input: 0, 90, 180, 270, 360 deg and back to 0). Fine steps for tight mechanisms.
2. Every result: `conflicts: []`, `errors: []`, `stopped_by_contact: null`, `stopped_by_loop: null`.
3. Back at start, positions match the start pose (`occurrence.properties` bounding boxes).
4. Check clearance of moving parts against each other and fixed parts across the sweep, not only at home. Touching? Change layers, offsets or geometry, not the motion.
5. The result still has the minimum distinct bodies (count in the browser).

## 5. Finishing
- Colour by body (`appearance.assign` with `bodies: [names]`) so instances share a colour; fixed housings semi-transparent so the mechanism shows.
- Hide joint glyphs for screenshots (`browser.visibility` with the joint names, `visible: false`).
- Camera with `view.apply`, screenshot, return to home pose, save, export STEP.
- Final message: distinct bodies vs. total instances, which parts are mirrored or shared, how to animate, files, known limits.

## Pitfalls
- Do not model both sides separately 'to be safe'. Mirror or instance.
- Do not split one rigid part; do not merge parts that move relative to each other.
- One invalid command rolls back the whole batch; fix and resend.
- Do not kill processes by pattern in the shell (it can kill your own session).

## Related skills (fill gaps, do not duplicate)
- Joint and motion tooling (origins, rigid groups, links, loops, studies, a drive that moves nothing): `solidcraft-mechanisms`. The parts: `solidcraft-modeling`.
- Clearances per process: `solidcraft-3d-print-dfm` (printed), `solidcraft-hole-fastener-rules` (fastener holes). The 0.2-0.4 mm above is a generic start; the process skill wins, the stricter value applies.
- Real fasteners, bearings, standoffs, motors: `solidcraft-step-parts`. Flat-pack sheet assemblies: `solidcraft-sheet-metal-flatpack`. Exact comparison and regression: `solidcraft-checking`. Final check and report: `solidcraft-delivery-gate`, which reads this skill.
