# Flat pack: assembly, checks and the report

Part of `solidcraft-sheet-metal-flatpack`, read once the sheets are built and are being placed, checked for clashes and reported.

## Assembly and checks
- Fasteners, feet and standoffs: one component with copies. Mirror side plates only if they are symmetric about their plane, otherwise use `solid.mirror`.
- `inspect.interference` is slow with about 70 bodies (a full run hit its 40 s budget with 113 pairs unchecked). Pass `bodies:[...]` with the few bodies you moved, sheet pieces last because they are the slowest (30-60 s each). A call can exceed the 60 s device limit and still finish in the app: call `pending`, then wait. Do not resend.
- Typical clashes: internals against stepped front or bottom, screw heads against lips, an I/O board against recesses. Fix placeholders by cutting (sketch plus extrude cut) or moving them, not by changing the plates.
- Old components of replaced parts stay in the Bodies list. Delete them with `component.delete` or `timeline.delete` of their sketches (this can take about 3 minutes: wait, do not resend).
- Save a checkpoint before risky operations. Export the design file, `.3mf` and `.stl`, and take screenshots from several views (`view.apply` with `view:"back"` or `camera:{target,distance,yaw,pitch}`, no `up`).

## Simplifications to declare in the report
Slit rows on bends, narrower sections and strip flaps, rounded plate corners, logo emboss, partial perforation, keyhole slots. Always list the differences from the real flat pattern and what was simplified.
