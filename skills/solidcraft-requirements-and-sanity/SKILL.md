---
name: solidcraft-requirements-and-sanity
description: "Use when a SolidCraft part or assembly must be designed from a vague brief, a sketch or a few dimensions with no drawing to copy: asks the missing blocking questions in one round before building, then checks walls, hole edge distances, clearances, fasteners, material and process before the design is called finished."
---

# Clarify first, then build, then check plausibility

Checked on SolidCraft 0.77 (every command it names exists in the 0.77.0 command list; the method is version independent).

A part can build cleanly and still be wrong: units, interfaces or loads were guessed. Too little information costs a rebuild; one round of good questions costs seconds. Facts first, plausibility check at the end, every claim labelled.

(Idea source: the process gates of capwitf/mechanical-cad-skills, MIT. Rewritten for SolidCraft; no text copied.)

## 1. Clarify before the first build call

### 1.1 Fill the lock from what is already known
Read the message, attachments and any drawing first. Fill what you can; never ask for what you can read or measure.

| Field | Blocking when missing? |
|---|---|
| What it is and what it must do | always |
| Governing dimension(s): overall envelope, or the one size everything else follows | always |
| Process and material: printed, machined, sheet metal, laser cut, purchased stock | when it changes the geometry (wall, bend radius, tolerances) |
| Interfaces to real parts: mounting holes, shafts, bearings, fasteners, mating part sizes | when the part must fit something that exists |
| Loads | only when the part is structural; otherwise record `unknown` |
| Deliverables: .sc design, .step, .3mf/.stl, .dxf, screenshot | when it changes how the model is built or exported |
| Units | assume mm unless stated |
| Acceptance: the `measure` values or checks that prove it is done | derive it yourself from the answers |

Classify every unknown: **Blocking** (no correct result without it), **Assumable** (a conservative default exists; write it as an assumption), **Decorative** (looks only; choose and move on).

### 1.2 Is the request too vague to build?
Yes when a blocking field cannot come from the message or files: "make me a bracket", "a box for my electronics" with no board size, "a gear" with no ratio or module. No when every unknown is assumable.

Simple, cheap-to-redo part (a plate, a spacer, a single bracket with its governing size)? Skip questions, build now, state assumptions at the top of the reply.

### 1.3 Ask once, ask well
- **One round**: 1 to 4 questions together, never one at a time, never a second round.
- Use the interface's multiple-choice question tool if there is one (the user can still type an answer); else a short numbered list.
- Recommended or most conservative option first and marked, so "ok" is an answer.
- Concrete: a unit, a range, or labelled options. Not "what size?" but "Outer size? (A) 100 x 60 x 40 mm (recommended, fits a Raspberry Pi 4 board) (B) 80 x 50 x 30 mm (C) other".
- In the user's language.
- Blocking questions only; assumables go into the assumptions list.

### 1.4 Hard gate
No `file.new` or feature command until blocking answers arrive. Read-only preparation is fine: `inspect_design`, reading attachments, computing the plan and expected volume.

After the answers, remaining unknowns become written assumptions; related claims stay Inferred or Unverified. User says assume, or nobody can answer? Take the most reasonable reading, assumptions at the top, carry on. Exception: an irreversible decision that could go either way: prepare, set out the decision, stop.

Write the final lock (facts, assumptions, acceptance values) in the reply and the model notes before building.

## 2. Pre-build number check
Lock written, before the first feature call: check planned numbers on paper. Stop and fix the plan, or ask, when:
- a dimension is not a finite positive number;
- a hole, slot or pocket envelope (not only its centre) crosses the part edge or another feature (a locating hole running into a centre slot);
- a wall, web between holes, hole edge distance or remaining pocket or counterbore floor is below the process starting values (`solidcraft-hole-fastener-rules`);
- a counterbore is not wider than its through hole, or a tapped hole not smaller than its thread;
- a fillet or chamfer is larger than the narrowest wall or step next to it;
- a rectangular pocket has sharp inside corners (prefer slot ends or corner radii).

Record the smallest margin per category for the sanity table. Process unknown? The category stays `unknown`; do not invent a limit.

## 3. Before calling it finished
Fill the sanity table and give the gate result: `references/sanity-table.md`. Label claims as in `solidcraft-delivery-gate`. A good-looking model does not compensate for a failed row.
