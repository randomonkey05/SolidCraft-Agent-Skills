# Release-video items (0.25 - 0.29)

Part of `solidcraft-tutorial-recipes`, read when a request uses a GUI feature known only from the release videos.

These come from the SolidCraft release videos and notes. Treat them as GUI facts and test them before relying on them in a recipe.
- **Name = value in a dimension box (0.25):** typing `pocket diameter = 24 mm` in the size box creates a user parameter and links the dimension. Defining a name in one box and using that new name in the other box of the same operation is not supported; reuse it afterwards. Via MCP use `parameters.add` first.
- **Value box in extrude (0.26):** typing `plate T = 5 mm` in the distance box creates the parameter. Via MCP: `parameters.add`, then the name in `distance`.
- **Parameter expressions in rectangle coordinates (0.29):** the corner can be written as `length`, `width`. Not tested here.
- **Equation curve (0.27):** parametric form with X(t), Y(t), start, end, tolerance, e.g. X = body_width*t, Y = body_depth + wave_amp*sin(2*pi*t); close the profile with three lines and extrude.
- **Interface only:** toggle radius/diameter on a dimension, Shift+R (repeat last command, default shortcut), freehand lasso selection, settings profiles, status bar, view angles readout, CGA and one-bit themes, saved render shots (look / light / frame / output stages).
- **Point clouds (0.26):** insert a PLY as a reference display; it is not a scan-to-solid tool.
- **Copy and paste between designs (0.27, 0.28, 0.29):** the 0.27 video shows a component paste refused with an unknown parameter when it only appears inside an equation, and the workaround of creating that parameter in the empty destination first. My own attempt failed with "nothing copied" because `new_design` (now `file.new`) cleared the clipboard on 0.29; paste inside the same design works. Cross-design paste is NOT confirmed.
- **0.28:** flat pattern DXF organises cutting geometry, bend directions and bend notes; select several holes in one operation; infinite construction lines.
