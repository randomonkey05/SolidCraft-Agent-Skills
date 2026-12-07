# SolidWorks-classic sheet: assets inside the DXF

Part of `solidcraft-engineering-drawing`, read on demand. Taken from `references/playseat-wood.DXF` (a SolidWorks 2026 export); reusable as they are in `assets/sheet-template-a2.dxf`.

| Asset | Detail |
|---|---|
| Dimension arrow | block `_Closed`: closed triangle drawn with lines, 1 unit long, half-width 0.17, tip at the origin; `dimasz` 3.556 scales it |
| Leader end dot | block `_Dot`: tiny closed polyline plus a 0.5 stub, `dimasz` 0.762; used where a balloon leader ends on a face |
| Dimension style | text style `SLDTEXTSTYLE0` (font TXT), text height 3.5, gap 0.875, 2 decimals, text above the line (`dimtad` 1), horizontal text, extension offset 0 / extension 0, arrows `_Closed`, `dimlfac` = scale denominator (10 for 1:10) so the number shown is the model value |
| Leader styles | `SLDDIMSTYLE1` (default arrow, no text gap) for balloon leaders, `SLDDIMSTYLE2` (`_Dot`) for leaders that end inside the part |
| Balloon / note | `SW_NOTE_0_n` blocks: MTEXT height 1.5 (title block) or a circled item number (balloons) |
| View arrow | `SW_PROJECTIONARROW_0` (section/view arrows with a letter, 3.5 high) and `SW_SYMBOL_VIEW_CTRWISE` (circular direction symbol) |
| Dimension blocks | each DIMENSION points to a block `_D_n` made of the two extension lines, the dimension line cut into two segments around the text, and the text |
| Linetypes | HIDDEN (dashed), CENTER, PHANTOM, DOT2; layer `FORMAT` (frame and title block) and `0` for everything else |

## Placeholder candidates in the reference model

In the reference model `playseat-wood.STEP` (22 solids) the plain wood parts are the boxes (for example 1220 x 610 x 10 base, 1500 x 35 x 70 rails, 540 x 20 x 35 cross pieces). Candidate placeholders by geometry (not yet confirmed by the user): the 404-face body of about 54,000 cm3 (occupant/seat form), the two 65-face bodies of about 66 x 155 x 101 mm (pedals), the 57-face body of 16 cm3, the 43-face body 713 mm wide (monitor/wheel), and the small plates and post (3 mm thick 240 x 240, 120 x 120, 40 x 40 x 454). Ask the user to confirm this list when a drawing of this model is requested.
