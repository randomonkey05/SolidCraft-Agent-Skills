---
name: "solidcraft-sheet-metal-flatpack"
description: "Use when modelling flat-pack sheet-metal enclosures in SolidCraft (laser-cut plates with ear tabs, bend slits, perforation, side plates), from real flat patterns, videos or photos, for example a CD-ROM player enclosure."
---

# SolidCraft flat-pack sheet metal (extends solidcraft-sheet-metal)

Checked on SolidCraft 0.77 (both CD-ROM example designs rebuild on 0.77.0 without errors after the slit fix in section 3; slit margins and hole counts measured on 0.77.0).

Load `solidcraft-sheet-metal` first for base commands. This skill adds the flat-pack method from a CD-ROM player enclosure (das_POD CD-ROM Player 01, second version of the model). Several screenshots from different views. Files and names: `solidcraft-delivery-gate`.

Background in `references/`:
- [`references/flat-pack-dfm-and-bend-formulas.md`](references/flat-pack-dfm-and-bend-formulas.md): slit, bridge and tab rules, bend formulas, K-factors.
- [`references/cdrom-player-das-pod-analysis.md`](references/cdrom-player-das-pod-analysis.md): architecture and dimensions from the maker's assembly video, and what the reference build did.
- [`references/assembly-checks-and-report.md`](references/assembly-checks-and-report.md): placing fasteners and plates, interference runs, clashes, cleanup, exports, simplifications to declare. Read when the sheets are built.
- [`examples/cdrom-player-flatpack/`](https://github.com/randomonkey05/SolidCraft-Agent-Skills/tree/main/examples/cdrom-player-flatpack): the two CD-ROM models (3MF and design files). v1 folds tall walls from the base; v2 uses large folded panels with round ear tabs at the screws.

## 1. Read the architecture first
- A flat pack is a few flat sheets: 2 main plates joined by a perforated or slit bend line, 2 separate side plates, hardware. Side plates are NOT folded from the base. Check real flat patterns or photos first: the first CD-ROM model was wrong because the walls were assumed, not read.
- Typical set: BASE sheet (rear plus bottom), LID sheet (top plus front), 2 side plates, rear panel, fasteners (M3/M4 plus nut), feet, placeholders for internals.
- Dimensions from video frames or photos carry about +-8-10 %: say so. Spoken numbers are unreliable. Scale from a known part (a 5.25" drive bezel is 148 mm wide).
- Real flat patterns arrive later? Diff them against the model: perforation, windows and grids, steps, ear count and positions, feet and fan holes, relief notches, part count.

## 2. Build recipe that works
Constants: t 1.5, R 1, K 0.4, BA 2.5133, outer setback 2.5, outer mould corner at b+1.2433, inner at b-0.2567.
1. Base flange from the full outline (relief notches at the lip corners).
2. Main folds first, from the fixed side outward (near to far). A fold whose moving side already has a bend is refused (`fold through a flange's bend`). `sheet.fold` is a half-plane fold: it bends everything beyond the line.
3. Edge flanges for lips and ears (height 30, 90 deg, `height_from` outer, `position` inside). Default direction: the sheet's BOTTOM-face normal; `flip:true` for the opposite; verify with the bbox. Overlapping lips at a corner give `sew: ambiguous edge contact`: notch the base outline.
4. Anything crossing bends or non-parallel panels: `sheet.unfold`, cut sketches in flat coordinates (plane at z = zoff-1, extrude through t), `sheet.refold`. Pass `fixed:[x,y,z]` on the main panel to `sheet.unfold`: 0.77 holds the largest panel by default, older releases the first. Cuts on folded bends were refused up to 0.57.
5. The fold line lies on a flat face; the bend zone is free of outline corners. On later folds the bottom-face offset from neutral is 0.9 if the previous bend was "+" and 0.6 if flipped.
6. Place sheets with `component.from_bodies` plus `occurrence.move`. In the reference build the world-space matrix of `occurrence.move` COMPOSED with the current transform instead of replacing it: test once and measure before trusting absolute positions. Colours: Aluminum - Satin for plates, Aluminum - Anodized Black for side plates.

## 3. Ear tabs (round, bolted) and bend slits
- Tab: about 34 long x 21 wide, fully round tip R10 (R10.5 in the CD-ROM model), hole 2.5-3.2 mm about 20 from the edge (M3 plus nut in the CD-ROM model).
- Flanges full length, unfold, cut the gap between ears with the round tip radius plus two bend slits (slot width = BA, e.g. 2.5133; slot centre-to-centre about 3.8 long; pitch about 9) plus the hole, refold.
- Bend-line slots are real cuts in the unfolded state (sketch on XY, extrude = t). Slot corner radius >= 0.2-0.5, bridge about 1-1.5 t, slot width about 1.2-1.5 t for hand bending (see [`references/flat-pack-dfm-and-bend-formulas.md`](references/flat-pack-dfm-and-bend-formulas.md)). Perforated bend lines run only part of the width (about 14 mm uncut at each end).
- **Slit sides against the bend lines (0.77).** The bend zone starts and ends at exact values (`bend_zones` in `sheet.flat_pattern`: 75 to 77.513274). A slit side rounded to 77.5133, or anything about 0.0001 mm off, is refused: `sew: ambiguous edge contact`, `sew: bodies touch only along an edge` or `a cut leaves a piece of bend N joined to neither of its panels`. Exactly on the line builds; so does 0.001 mm or more past or short of it. Rule: make slits at least 0.02 mm wider than BA on each side. Both CD-ROM examples (43 and 140 slits) failed on 0.77 with sides rounded to 4 decimals and rebuild cleanly with slits 2 % larger.
- Do NOT rely on slits alone: add tabs and slots that lock at the final angle.

## 4. Perforation and vents
- Cut real holes: on 0.24-0.30 `sheet.perforate` did not cut the B-rep; on 0.57 `sheet.perforate {..., cut:"model"}` does (flat panels clear of bends only). On 0.77 a pattern of about 1 200 dia 3 holes in one 300 x 200 sheet built in 18 s and 300 in 4 s (headless). Budget on 0.24-0.30: about 700 holes per sheet (flat plus folded cuts). Beyond it: `flat geometry exceeds the bounded processing budget` or `planar boolean sampled geometry exceeds its budget`. Chunk into <= about 480 holes per extrude. The last 224 failed after 476 plus 224. Accept a partial pattern and state it, or use a larger pitch.
- One sketch with all circles or slots, one extrude per chunk. Cut planes start 1 mm outside the sheet.

## 5. Related skills (fill gaps, do not duplicate)
- Rule, bend radius, relief, flat size, DXF: `solidcraft-sheet-metal`.
- Flat-pattern manufacturability, a DXF going to a shop: `solidcraft-dfm-review` (generic checks, SendCutSend per-SKU limits).
- Hole edge distance, web between holes, minimum wall for sheet panels (not given here): `solidcraft-hole-fastener-rules`, sheet-metal row. Use the stricter value when this skill, `solidcraft-dfm-review` and that one differ, and name them.
- Several sheets, fasteners, feet, interference: `solidcraft-assemblies`; real M3 or M4 hardware: `solidcraft-step-parts`.
- Flat-pattern or assembly drawing as a deliverable: `solidcraft-engineering-drawing`.
- Final check and report: `solidcraft-delivery-gate`, which reads this skill.
