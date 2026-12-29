---
name: solidcraft-sheet-metal
description: Use when modelling sheet-metal or bent-plate parts in SolidCraft (flanges, bends, hem, fold, path flange, convert, flat pattern, DXF, bend table), especially when a drawing or an expected flat pattern is given.
---

# SolidCraft sheet metal: complete reference

Checked on SolidCraft 0.57 (segmented edge flange, press-in hardware and model perforation tested; the recipes in `references/validated-recipes.md` were last run on 0.24-0.30).

SolidCraft also ships an official `solidcraft-sheetmetal` skill. What it adds (edge-flange `segments`, `offset`/`setback`/`extension`, `sheet.hardware`, `cut:"model"` perforation, DXF layers, shop chart values, internal flanges in holes, request-to-parameters recipes, a worked example): [`references/official-057-reference.md`](references/official-057-reference.md).

Validated on seven parts (list in `references/validated-recipes.md`). `batch` takes the key `command` plus `params`, never `cmd`. Client defers tool schemas? Load them first. The two tutorial models (phone stand, converted block): [`references/elite-engineers-phone-stand-and-convert.md`](references/elite-engineers-phone-stand-and-convert.md); their files (3MF, design, flat pattern, bend table): [`examples/sheet-metal-tutorials/`](https://github.com/randomonkey05/SolidCraft-Agent-Skills/tree/main/examples/sheet-metal-tutorials).

Habits: screenshot the folded and the flat state; files and names: `solidcraft-delivery-gate`.

**Flat-pack enclosures** (laser-cut plates, ear tabs, bend slits, perforation, side plates; e.g. a CD-ROM player enclosure): add [`solidcraft-sheet-metal-flatpack`](../solidcraft-sheet-metal-flatpack/SKILL.md): fold order and half-plane folds, the edge-flange default direction, the hole budget.

## 1. Read the source first
A bent part has TWO dimension sets, folded and flat. No flat pattern given? Build, state the flat dimensions are assumed, ask for the expected flat pattern (edge-flange bracket: first build 98.069 against 103.217 expected). Silent videos, angled drawings, spoken numbers, comparing real flat patterns: `references/validated-recipes.md`, Reading the source.

## 2. Rule first
`sheet.manage_rules {name, thickness, k_factor (0.44 default), bend_radius ("Thickness" or a number as a string), relief_width, relief_depth, corner_relief, corner_relief_shape notch|round|rectangular|tear, hem_gap, gap, angle_display, active:true}`. `sheet.rules` lists them.

Bend maths: BA = (R + K*t) * angle_rad. Outer setback at 90 deg = R + t. Flat length = sum of leg lengths (outer mould lines) - sum(2*setback - BA) per bend. U-channel check: t2, K0.44, R = t, legs 40+50+40: flat 123.05. Box check: t2.5, 15 mm flanges: 182.619 x 172.619 mm, 8 bends. Obtuse bends (a turn over 90 deg): the tool's setback does NOT follow (R+t)*tan(a/2); do not predict their flat length by hand (phone stand: hand 273.4, tool 282.2). Measure with `sheet.unfold` plus the flat pattern.

## 3. Flange types (which command for which curve)
| Need | Command |
|---|---|
| First plate from a closed profile | `sheet.flange {type:"base", sketch, body_name}` (first profile only; inner circles NOT cut; sheet at z 0..t) |
| Open profile, several bends at once (U, Z, hat, C, stands) | `sheet.flange {type:"contour", sketch, curves:[l1,l2,l3], distance (width), flip?, reverse?, body_name}`. Sketch lines are the OUTER mould lines, on an upright plane (`{origin, x_dir:[1,0,0], y_dir:[0,0,1]}`); the strip extrudes `distance` along the plane normal. Validated U: sketch [[-25,40],[-25,0],[25,0],[25,40]], distance 50, flip true. Validated 5-segment profile (4 bends, 100 and 140 deg one way, 90 and 75 deg the other) as ONE `sketch.line` chain, curves l1..l5, distance 80, flip true: strip went to -y |
| Big-radius bends (semicircle) | contour with a large `bend_radius` in the rule (R50, t5, legs 100 across: semicircular back, accepted even with 100 < 2*(R+t)); check the bbox |
| Single bend on an existing edge | `sheet.flange {type:"edge", edges:[[x,y,z] on the top or bottom edge], height, angle:"90 deg" (bend angle, default 90), radius?, height_from outer|inner|tangent, position inside|outside|middle|material_outside|tangent, flip, corner_relief_shape}`. 45, 75, 120 deg all work |
| One edge, different bends along it (a stretch at 90 deg, the rest at 45 deg) | edge flange with `edges:[{point, segments:[{from:0,to:0.75,angle,height},{from:0.75,to:1,...}]}]`: fractions tiling the edge, one bend each; refused with `then`. Contract: `references/official-057-reference.md` |
| Joggle or several bends from one edge | edge flange with `then:[{angle,height,flip}]` (up to 16 more), e.g. {height:25,angle:"90 deg",then:[{angle:"90 deg",height:10,flip:true}]} |
| Flange following a path along the edge | `sheet.path_flange {edge:[x,y,z], sketch, curves:[l1,l2], radius?}`: open chain of lines on a plane across the edge, e.g. plane {origin:[0,30,0], x_dir:[1,0,0], y_dir:[0,0,1]} with lines [[0,1],[0,16],[-10,16]]. Starts at the edge, goes outward |
| Folded edge (teardrop, open, closed hem) | `sheet.hem {edges:[[x,y,z]], length (to the outer face), gap?, flip?}` |
| Bend a flat plate along a drawn line | `sheet.fold {sketch, curve, angle:"60 deg", radius, position centerline|start|end|mould, fixed:[x,y,z] on the side that stays, flip}` (sketch on the plate plane, line across the whole width). Half-plane: bends everything beyond the line |
| Solid box, shell or prism to sheet metal | `sheet.convert {body, face:[x,y,z] (fixed face), bends:[[x,y,z] on each sharp edge], rule}`, then edge flanges for lips. Fixed face = one face of the solid (the bottom); bend edges = its boundary edges. Only some selected gives `not supported yet: converting bodies that are not a plate of even thickness without bend edges`: select ALL bottom edges (4 for a prism) |
| Hole pattern | `sheet.perforate {diameter, pitch, margin, pattern staggered|square, cut?}`: default only flat pattern, DXF and volume; `cut:"model"` (margin at least 0.01) cuts real holes in flat panels clear of bends (0.57: 125 dia 3 holes, 1 767.15 mm3) |
| Press-in nut, stud or standoff hole | `sheet.hardware {kind:"nut"|"flush_nut"|"stud"|"standoff", thread:"M3", position:[x,y,z] (or sketch + points), length? (studs, standoffs)}`: plain through hole from the hardware table (M3 nut: 4.25 mm), listed under `hardware` in the flat pattern. Edit with `timeline.redefine`, never `solid.hole` |
| Back to flat or re-bend | `sheet.unfold`, `sheet.refold` |

## 4. Validated recipes
Built and measured recipes (parameters, order, expected values): `references/validated-recipes.md`. Read once section 3 tells you the flange type.

## 5. Cuts and features
- Holes on flat panels parallel to the sketch plane: cut folded (sketch plus `solid.extrude cut distance t`).
- On bends or non-parallel panels: `sheet.unfold`, sketch on XY at z=0 in FLAT coordinates, extrude cut, `sheet.refold`. Cutting folded is refused (`machining intersects a folded bend`). Whole-strip shape changes (tapers, wide slots, U notches, rounded corners) go this way, one sketch.
- Cut planes just outside the sheet (offset), distance > thickness. Avoid tool faces coplanar with sheet faces (hung the app on 0.24-0.30; not retested on 0.53, see `solidcraft-speed-modeling-lessons` section 0).
- Rounded corners: never `solid.fillet` on sheet metal (dropped after refold). Cut each corner unfolded with a closed sketch (lines plus an arc tangent to both edges). Slots: `sketch.slot.center_to_center`.
- Plane normal is x_dir x y_dir; a positive cut distance goes along it. Cut changes no bodies? Negative distance or flip the plane. A new-body extrude may ignore `flip`: measure the bbox.

## 6. Fitting to a target flat pattern
Flat size: `sheet.unfold` plus `measure` bbox (or `sheet.flat_pattern` `flat_size_mm`). Adjust the last flange by (current - target): flat length is linear in flange heights. Details and the 8 mm straight-run rule: `references/validated-recipes.md`.

## 7. Export
`file.save_as {path}`, `sheet.export_dxf {body, path, bend_notes:true}`, `sheet.export_bend_table {body, format:"csv", path}`, `file.export` (or `file.save_mesh`) as 3mf or stl, an isometric picture (`render.start`, `render.export`). Create the folder first: `file.save_as` and `file.export` fail with `its folder does not exist`.

DXF layers (official 0.57 skill): `OUTLINE`, `CUT`, `TEXT`/`ETCH`, `BEND_UP`/`BEND_DOWN`, `BEND_NOTES`, `POCKET_...`, `PERFORATION`, `HARDWARE` (with `hardware_notes:true`); `layers:"single"` puts all on one; `bend_lines:false` drops bend lines the cutter would cut.

Before a shop gets the flat pattern: `solidcraft-dfm-review` (generic checks in its `sheet-metal.md`; SendCutSend: `sendcutsend.md` with per-SKU limits and a DXF measuring script). Build the rule with the shop's bend radius and K factor first, so the flat length matches their cut.

## 8. Traps
- Device calls time out at about 60 s. Checkpoint before risky operations. A function fails or hangs: do not retry; call `pending` once, tell the user. Every call says no SolidCraft app is listening on 127.0.0.1:7878? The app is closed: ask the user to open it.
- Unique sketch names. Reusing a name after `edit.undo` keeps the old geometry.
- Hem edge choice and `flip` decide direction. Check the bbox after each hem; `edit.undo` if wrong.
- Cylinder or counterbore tools starting coplanar with a face hung the app twice (0.24-0.30; not retested on 0.53): start 0.5-1 mm inside empty space.
- Perforate is not geometry by default. Use `cut:"model"`, or real holes, when the B-rep needs them (about 700 holes per sheet on 0.24-0.30, see `solidcraft-sheet-metal-flatpack`).
- The flat pattern is refused once a non-sheet-metal feature changed the body after its sheet-metal features: suppress it or model that shape with sheet-metal features.
- Counts as a sanity check: after contour, hem and holes the clamp had 10 cylinder faces (`face_types` in `measure`).
