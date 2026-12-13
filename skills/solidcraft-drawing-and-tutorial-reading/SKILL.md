---
name: solidcraft-drawing-and-tutorial-reading
description: "Use when a SolidCraft model must be built from a drawing, PDF, tutorial video or transcript: extract the geometry, plan numerically, build with checkpoints and verify with measure."
---

# Reading drawings, PDFs, videos and transcripts for SolidCraft

Checked on SolidCraft 0.57 (the SolidCraft notes below retested; the reading method is version independent).

Use with `solidcraft-modeling` (commands), `solidcraft-tutorial-recipes` (validated recipes and traps) and `solidcraft-sweep-and-boolean-hangs`.

## 1. Extract the source
- **PDF drawing:** rasterize the page (e.g. `pdftoppm -r 150`) and extract its text. Read every dimension, note, fillet callout, material or density. Anything missing (a density, an undimensioned fillet) goes in the notes as an assumption.
- **Video without a transcript:** an agent cannot hear audio. Transcribe first with any speech-to-text tool (e.g. `faster-whisper`, model `small`, runs on CPU). The machine holding the video cannot install it? Run it somewhere that can. Decoder in your `av` version fails? Load the audio as a 16 kHz wav with numpy. Always hand the `.txt` or `.srt` back to the user.
- **Use both sources:** the transcript gives the ORDER of operations and intent; frames give the NUMBERS (`ffmpeg -ss <time> -i file.mp4 -frames:v 1 -vf scale=1100:-1 out.png`, or a contact sheet). Spoken numbers are often wrong ("14 / 18 / 19" for 40 / 80 / 90); tutorials with similar names can have different dimensions.
- **Video plus a written transcript (.docx):** a .docx is a zip; the text is in `word/document.xml`. Machine translation mangles numbers.
- **Silent videos** give an empty transcript: read dimensions from frames, measure unlabeled positions in pixels against a known width.
- Work on copies. Keep scratch frames outside the folder holding your skills.

## 2. Plan in numbers before touching the app
- A parameter table and a coordinate list per profile. Origin at the drawing's datum.
- Fewest features: the whole side profile (concave fillets drawn in 2D) in one sketch, trimmed by one intersect from a plan sketch; holes as ONE clean cut after the solid exists.
- Expected volume or mass and bounding box, so every `measure` is checked.
- Mark risky steps (booleans between coincident or curved faces, fillets near thin features, ANY boolean on a swept body); isolate each in its own call.

## 3. Build safely
- Checkpoint before every risky step: the app can hang over 60 s and restart, losing the design with no crash report. Hang handling (`pending` once, no `sleep` polling, no queued commands, never repeat the same boolean after a restart): `solidcraft-robust-build-order` section 5.
- On 0.24-0.30 avoid coincident cylindrical faces (a ring of the same radius as a pre-cut hole) and coplanar booleans (overlap the tool, or make the solid longer and intersect afterwards). On 0.53 and 0.57 both build directly (0.57: a ring cut whose inner circle is the boss wall removed exactly 904.78 mm3); see `solidcraft-speed-modeling-lessons` section 0.
- Do every feature in the drawing, fillets included, rather than skipping them to save time. Pick the fillet regime first (`solidcraft-robust-build-order`), checkpoint first; before 0.40 one risky fillet per call (on 0.53 and 0.57 several fillets in one batch finished in well under a second each).
- `fit:"reduce"` only when the exact radius fails; record the reduced value.
- A failed batch rolls everything back: fix only the failing step, resend.

## 4. Verify and deliver
- `measure` volume, mass and bounding box against the plan; isometric picture (`view.isometric`, then `render.start {}` and `render.export {path, job}`; underside too if relevant). Fix problems before reporting.
- Timed tests: note the time at file creation and final save. Report time, feature count (sketches counted separately), crashes or restarts, missing items and assumptions in a notes file next to the model.
- Delivery convention: one folder per model with the design file, `.3mf`, `.stl` and a preview image. New versions in the same folder under a new name (`_v2`). Flag checkpoint files.

## 5. Tutorial builds versus timed tests
- Tutorial authors build step by step, pick whole regions, create a new body first, use one to three booleans. Blind builds for timed tests use many cuts and intersects: that is where hangs and wrong volumes come from. Copy the tutorial habit: new body first, few booleans, parameters for key distances.
- Either way, only the author's video or audio reveals what a blind build misses (a hemisphere instead of a dome, a toroid instead of a second arc). Watch or transcribe it before the final version; compare with `measure`.
