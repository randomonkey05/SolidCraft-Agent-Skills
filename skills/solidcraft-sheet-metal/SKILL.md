---
name: solidcraft-sheet-metal
description: Use when modelling sheet-metal or bent-plate parts in SolidCraft (flanges, bends, hem, fold, path flange, convert, flat pattern, DXF, bend table), especially when a drawing or an expected flat pattern is given.
---

# SolidCraft sheet metal: complete reference

Checked on SolidCraft 0.57 (segmented edge flange, press-in hardware and model perforation tested; the recipes in `references/validated-recipes.md` were last run on 0.24-0.30).

SolidCraft also ships an official `solidcraft-sheetmetal` skill. What it adds to this one (edge-flange `segments`, `offset`/`setback`/`extension`, `sheet.hardware`, `cut:"model"` perforation, DXF layers, shop chart values, internal flanges in holes, request-to-parameters recipes and a worked example) is in [`references/official-057-reference.md`](references/official-057-reference.md).

Validated on an edge-flange bracket (75 and 45 deg flanges), a U-channel (contour flange), a box converted to sheet metal (convert plus edge flange), a C-clamp (contour R50 plus hem plus holes), a reference test plate (angles, then-bends, `height_from`, `position`, fold, path flange, perforate), a phone stand (contour plus flat-state cuts) and a chamfered block converted with a hole (convert). Commands go through the SolidCraft MCP server. `batch` takes the key `command` plus `params`, never `cmd`. If your client defers tool schemas, load them first. The two tutorial-based models (phone stand, converted block) are written up in [`references/elite-engineers-phone-stand-and-convert.md`](references/elite-engineers-phone-stand-and-convert.md), and their files (3MF, design, flat pattern, bend table) are in [`examples/sheet-metal-tutorials/`](../../examples/sheet-metal-tutorials/README.md).

Suggested habits: send a screenshot of the folded and the flat state, and keep one folder per model with `_v2` names for changes.

**Flat-pack enclosures** (laser-cut plates, ear tabs, bend slits, perforation, side plates; for example a CD-ROM player enclosure): use the separate skill [`solidcraft-sheet-metal-flatpack`](../solidcraft-sheet-metal-flatpack/SKILL.md) together with this one. Key limits found there: `sheet.fold` is a half-plane fold; a fold whose moving side already has a bend is refused (fold from the fixed side outward); the default direction of an edge flange is the bottom-face normal (`flip:true` for the opposite); about 700 real holes per sheet is the boolean budget.

## 1. Read the source first
- A bent part has TWO sets of dimensions, folded and flat. If no flat pattern is given, build the part, then state that the flat dimensions are assumed and ask for the expected flat pattern. (On the edge-flange bracket the first build gave 98.069 against 103.217 expected.)
- Tutorial videos: transcribe the audio first. A silent video (mean volume around -91 dB gives an empty transcript) needs its dimensions read from frames: make contact sheets with ffmpeg and timestamps, then take full-resolution frames of the dimensioned sketch and of the Create Flat Pattern dialog, and measure unlabeled positions in pixels against a known width, for example 50 mm = 260 px. The flat-pattern dialog lists the bend count, the angles and the flat size, so use them as a check (phone stand: 7 bends, matched).
- A drawing whose edges are not parallel to the base axes (an isometric view of an angled plate) hides the real bend line: say which interpretation you built (hinge parallel to x, rotated hinge, slanted outer face) and ask the user. In one angled-plate test the left plate's edges looked about 43 deg and 55 deg against 18 deg for the base; the model was built with the hinge parallel to x and flagged as unconfirmed.
- Spoken numbers are often wrong. The frames give the numbers.
- When real flat patterns are provided, compare them against the model feature by feature (perforation, windows, steps, ears, holes, relief notches) before rebuilding.

## 2. Rule first
`sheet.manage_rules {name, thickness, k_factor (0.44 default), bend_radius ("Thickness" or a number as a string), relief_width, relief_depth, corner_relief, corner_relief_shape notch|round|rectangular|tear, hem_gap, gap, angle_display, active:true}`. `sheet.rules` lists them.

Bend maths: BA = (R + K*t) * angle_rad. The outer setback at 90 deg = R + t. Flat length = sum of leg lengths (outer mould lines) - sum(2*setback - BA) per bend. U-channel check: t2, K0.44, R = t, legs 40+50+40 give a flat length of 123.05. Box check: t2.5 with 15 mm flanges gives 182.619 x 172.619 mm with 8 bends. The tool's setback for obtuse bends (a turn of more than 90 deg) does NOT follow (R+t)*tan(a/2), so do not predict the flat length of such profiles by hand (phone stand: hand formula 273.4, tool 282.2). Measure with `sheet.unfold` plus the flat pattern.

## 3. Flange types (which command for which curve)
| Need | Command |
|---|---|
| First plate from a closed profile | `sheet.flange {type:"base", sketch, body_name}` (only the first profile; inner circles are NOT cut; the sheet occupies z 0..t) |
| Open profile with several bends in one go (U, Z, hat, C, stands) | `sheet.flange {type:"contour", sketch, curves:[l1,l2,l3], distance (width), flip?, reverse?, body_name}`. The sketch lines are the OUTER mould lines. Draw the sketch on an upright plane (`{origin, x_dir:[1,0,0], y_dir:[0,0,1]}`); the strip extrudes by `distance` along the plane normal. Validated U: sketch [[-25,40],[-25,0],[25,0],[25,40]], distance 50, flip true. Validated 5-segment profile (4 bends, 100 and 140 deg one way, 90 and 75 deg the other) drawn as ONE `sketch.line` chain of points, curves l1..l5, distance 80, flip true: the strip went to -y |
| Big-radius bends (semicircle) | contour with a large `bend_radius` in the rule (R50, t5, legs 100 across gave a semicircular back, accepted even when 100 < 2*(R+t)); check the bbox |
| Single bend on an existing edge | `sheet.flange {type:"edge", edges:[[x,y,z] on the top or bottom edge], height, angle:"90 deg" (bend angle, default 90), radius?, height_from outer|inner|tangent, position inside|outside|middle|material_outside|tangent, flip, corner_relief_shape}`. 45, 75 and 120 deg all work |
| One edge, different bends along it (a stretch at 90 deg, the rest at 45 deg) | edge flange with `edges:[{point, segments:[{from:0,to:0.75,angle,height},{from:0.75,to:1,...}]}]`: fractions that tile the edge, one bend each; refused with `then`. Contract and refusals: `references/official-057-reference.md` |
| Joggle or several bends from one edge | edge flange with `then:[{angle,height,flip}]` (up to 16 further bends), for example {height:25,angle:"90 deg",then:[{angle:"90 deg",height:10,flip:true}]} |
| Flange following a path along the edge | `sheet.path_flange {edge:[x,y,z], sketch, curves:[l1,l2], radius?}`: the sketch is an open chain of lines on a plane across the edge, for example plane {origin:[0,30,0], x_dir:[1,0,0], y_dir:[0,0,1]} with lines [[0,1],[0,16],[-10,16]]. It starts at the edge and goes outward |
| Folded edge (teardrop, open, closed hem) | `sheet.hem {edges:[[x,y,z]], length (to the outer face), gap?, flip?}` |
| Bend a flat plate along a drawn line | `sheet.fold {sketch, curve, angle:"60 deg", radius, position centerline|start|end|mould, fixed:[x,y,z] on the side that stays, flip}` (sketch on the plate plane, line crossing the whole width). Half-plane semantics: it bends everything beyond the line |
| Turn a solid box, shell or prism into sheet metal | `sheet.convert {body, face:[x,y,z] (fixed face), bends:[[x,y,z] on each sharp edge], rule}`, then edge flanges for the lips. The fixed face is one face of the solid (for example the bottom) and the bend edges are its boundary edges. Selecting only some of them gives `not supported yet: converting bodies that are not a plate of even thickness without bend edges`, so select ALL bottom edges (4 for a prism) |
| Hole pattern | `sheet.perforate {diameter, pitch, margin, pattern staggered|square, cut?}`: by default only the flat pattern, DXF and volume; with `cut:"model"` (margin at least 0.01) real holes in the B-rep on flat panels clear of bends (0.57: 125 dia 3 holes, 1 767.15 mm3) |
| Press-in nut, stud or standoff hole | `sheet.hardware {kind:"nut"|"flush_nut"|"stud"|"standoff", thread:"M3", position:[x,y,z] (or sketch + points), length? (studs, standoffs)}`: a plain through hole sized from the hardware table (M3 nut: 4.25 mm), listed under `hardware` in the flat pattern. Edit it with `timeline.redefine`, never `solid.hole` |
| Back to flat or re-bend | `sheet.unfold`, `sheet.refold` |

## 4. Validated recipes
Step-by-step recipes that were built and measured (parameters, order, expected values) are in `references/validated-recipes.md`. Read it once you know from section 3 which flange type you need.

## 5. Cuts and features
- Holes on flat panels parallel to the sketch plane can be cut folded (sketch plus `solid.extrude cut distance t`).
- Features on bends or on non-parallel panels: `sheet.unfold`, sketch on XY at z=0 in FLAT coordinates, extrude cut, then `sheet.refold`. Cutting folded is refused (`machining intersects a folded bend`). Shape changes of the whole strip (tapers, wide slots, U notches, rounded corners) are done this way, in one sketch.
- Use cut planes just outside the sheet (offset) with distance > thickness. Avoid tool faces coplanar with sheet faces (they hung the app on 0.24-0.30; not retested on 0.53, see `solidcraft-speed-modeling-lessons` section 0).
- Rounded corners: never `solid.fillet` on sheet metal (it is dropped after refold). Cut each corner in the unfolded state with a closed sketch (lines plus an arc, tangent to both edges). Slots: `sketch.slot.center_to_center`.
- A sketch plane's normal is x_dir x y_dir, and a cut with a positive distance goes along that normal. Use a negative distance (or flip the plane) when the cut changes no bodies. A new-body extrude may ignore `flip`: measure the bbox.

## 6. Fitting to a target flat pattern
Measure the flat size with `sheet.unfold` plus `measure` bbox (or `sheet.flat_pattern` `flat_size_mm`), then adjust the last flange by (current - target): flat length is linear in the flange heights. Details and the 8 mm straight-run rule: `references/validated-recipes.md`.

## 7. Export
`file.save_as {path}`, `sheet.export_dxf {body, path, bend_notes:true}`, `sheet.export_bend_table {body, format:"csv", path}`, `file.export` (or `file.save_mesh`) as 3mf or stl, and an isometric picture (`render.start`, `render.export`). The folder must exist before `file.save_as` or `file.export` (error `its folder does not exist`), so create it first.

DXF layers (official 0.57 skill): `OUTLINE`, `CUT`, `TEXT`/`ETCH`, `BEND_UP`/`BEND_DOWN`, `BEND_NOTES`, `POCKET_...`, `PERFORATION` and `HARDWARE` (with `hardware_notes:true`); `layers:"single"` puts everything on one, `bend_lines:false` leaves the bend lines out when the cutter would cut them.

Before sending a flat pattern to a shop, run the manufacturability review in `solidcraft-dfm-review` (generic checks in its `sheet-metal.md`; for SendCutSend, `sendcutsend.md` with per-SKU limits and a DXF measuring script). Build the rule with the shop's bend radius and K factor first, so the flat length matches what they will cut.

## 8. Traps
- Device calls time out at about 60 s. Save a checkpoint before risky operations. If a function fails or hangs, do not retry it: call `pending` once and tell the user. If every call says no SolidCraft app is listening on 127.0.0.1:7878, the app is closed: ask the user to open it.
- Name sketches uniquely. Reusing a name after `edit.undo` keeps the old geometry.
- The hem edge choice and `flip` decide the direction. Verify the bbox after each hem and `edit.undo` if it is wrong.
- Cylinder or counterbore tools starting coplanar with a face hung the app twice (0.24-0.30; not retested on 0.53): start 0.5-1 mm inside empty space.
- Perforate is not geometry by default. Use `cut:"model"`, or cut real holes, when the B-rep needs them (budget about 700 holes per sheet on 0.24-0.30, see `solidcraft-sheet-metal-flatpack`).
- The flat pattern is refused once a feature that is not sheet metal changed the body after its sheet metal features: suppress it or model that shape with sheet metal features.
- Use the counts as a sanity check: after contour, hem and holes the clamp had 10 cylinder faces (`face_types` in `measure`).
