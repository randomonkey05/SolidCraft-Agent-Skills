---
name: "solidcraft-3d-print-dfm"
description: "Use when designing any SolidCraft model meant for FDM 3D printing (written for a Bambu Lab A1 mini): wall, overhang and clearance rules, print-in-place hinges, orientation and pre-export checks."
---

# FDM design-for-print checklist (SolidCraft -> desktop FDM printer)

Checked on SolidCraft 0.77 (SolidCraft notes only; print values are separate and marked UNVERIFIED where untested).

Written for a 0.4 mm nozzle on a Bambu Lab A1 mini (180 x 180 x 180 mm bed). The rules come from a public DFM guide (Unionfab, 2026) plus lessons from real prints. Items marked (UNVERIFIED) are working values that no real print has confirmed yet. Adjust them to your own printer and tell the maintainers what you measured.

## Before modelling
- Decide the PRINT ORIENTATION first and model in that pose (flat face on Z=0). Layers are weakest along Z, so loads must not pull layers apart.
- Keep the part inside about 170 mm on the A1 mini bed. Avoid tall thin features.
- Prefer a self-supporting design over supports. Target: no support at all.

## Geometry rules (0.4 mm nozzle)
- Walls: 1.2 mm by default, in multiples of 0.4 (1.2, 1.6, 2.0, ...). 0.8 mm only for parts that carry no load. Structural plates >= 2 mm. Thin tall plates need ribs or gussets rather than more thickness.
- Overhangs: <= 45 deg from vertical. Use 45 deg chamfers or teardrop profiles under horizontal holes and lips.
- Bridges: unsupported spans <= about 5 mm.
- Horizontal holes print slightly oval and undersize: add about 0.2 mm radius or use a teardrop. Vertical holes are more accurate. (compensation value UNVERIFIED)
- Features smaller than the nozzle (< 0.4 mm) are dropped. Keep >= 0.4-0.5 mm between separate features unless it is an intentional clearance.
- Text and embossing: >= 0.5 mm deep or high.
- Fillet or chamfer the bottom edges of large flat bases to reduce warping and elephant foot.
- Use ribs for stiffness instead of thick walls, and keep thickness uniform.

## Clearances
- Sliding or mating parts: 0.2-0.5 mm gaps, never zero.
- Print-in-place hinges: radial and axial gap 0.4 mm (UNVERIFIED), layer height <= 0.20 mm (0.16 is better), supports OFF, pin/bore axis horizontal, 45 deg chamfer or teardrop on bores > 6 mm. Fuse the pins to ONE part and put the bore on the other.
- Bodies that must stay separate must not touch: keep them as separate bodies (no join) and check with `measure` that they do not overlap.

## SolidCraft build notes
- Build prisms from side profiles (sketch on the YZ or XZ plane) extruded symmetrically. Before SolidCraft 0.40, cones plus spheres (drafts and spherical faces) could hang the boolean kernel; on 0.53 a drafted cone plus a sphere joined in milliseconds, and on 0.57 a cone with a sphere joined on top took 64 ms and an R2 fillet at the sphere/cone edge 0.1 s (volume exactly cone plus hemisphere).
- Joins need real overlap. If a join reports that it cannot preserve the original faces, draw one combined profile instead of joining.
- Check polygon vertex order: a self-crossing polygon becomes two profiles.
- Files and names: `solidcraft-delivery-gate`. 3MF exports one object per body. Bambu Studio then asks whether to load it as one object with several parts: answer yes for assemblies.

## Slicer advice to hand over with the model (Bambu Studio)
- Print-in-place: 0.16-0.20 mm layers, supports OFF (or build-plate only and checked in the preview), 3-4 walls for thin plates.
- Avoid the 0.28 mm "Extra Draft" profile for parts with 0.4 mm gaps.
- After slicing, inspect the preview for support material inside gaps.

## Cross-check against published limits
`references/process-limits.md` tabulates published DfAM limits for FDM, SLS, SLA, metal PBF and MJF. Where it differs from the working values above (FDM: supported wall 1.2 mm against our 0.8 mm for parts that carry no load, unsupported wall 1.6 mm, hole 2.0 mm minimum, bridge 10 mm against our 5 mm):
- Treat our 0.8 mm wall, 5 mm bridge and 45 deg values as the floor for a printer you have tuned and for parts that carry no load. They come from a public DFM guide and early prints, and several are still (UNVERIFIED).
- For structural walls, thin tall plates, or a printer you have not tuned, use the published figure (1.2 mm wall) as the default.
- Tell the maintainers what you measured. When a real print confirms a value, update the line above and remove (UNVERIFIED).
- SolidCraft has no wall-thickness analysis. Measure the wall with `measure` on two parallel faces, and export an STL for any mesh-based overhang or support analysis.
- Powder processes (SLS, MJF) need powder-escape holes in hollow parts instead of support-angle limits.

## Final review before handing over the model
1. Minimum wall >= 1.2 mm (0.8 mm where the part carries no load), including at fillet and hole edges.
2. No overhang > 45 deg without a chamfer, and no bridge > 5 mm.
3. Gaps are present and not filled (check a section view).
4. The part fits the bed, has a flat first layer and no tiny floating bodies.
5. Send an isometric preview plus notes on orientation and slicer settings.

## Related skills (fill gaps, do not duplicate)
- Screw holes, edge distance, web between holes, pocket floors: `solidcraft-hole-fastener-rules`. It has no printed-part row, so the wall and clearance limits above (with the published cross-check) win for FDM; use its hole sizes and edge distances as starting values.
- Real screws, nuts, bearings and motors that sit in a print: `solidcraft-step-parts` for catalogue dimensions.
- Moving or multi-part prints: `solidcraft-assemblies` (clearance as one parameter, layer map) and `solidcraft-mechanisms` (joints, motion sweep, conflicts).
- Booleans or sweeps that hang: `solidcraft-sweep-and-boolean-hangs`; shells: `solidcraft-shell-and-tangent-arcs`.
- Final check and the Verified / Inferred / Unverified report: `solidcraft-delivery-gate`, which reads this skill.
