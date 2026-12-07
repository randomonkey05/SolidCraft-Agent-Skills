# Speed-modeling failures recorded on SolidCraft 0.24-0.30

Sections 2-4 of `solidcraft-speed-modeling-lessons`, moved here to be read on demand. Section 0 of [`../SKILL.md`](../SKILL.md) says which of these still happen on 0.53: read it first.

## 2. Failures: the app (crash, timeout) [0.24-0.30; see section 0]
- A device call times out at about 60 s. Heavy batches and slow fillets exceed it, but the work may still finish. Check with `inspect_design` before resending.
- The app can restart or crash and lose the design when nothing was saved. Typical triggers: a fillet on an arm arc, joins with spherical faces, a shell on fillet faces.
- Any join between a body with a spherical face and a plateau (a sphere R170 or a flat prism) hung the app five times. Cones from 15 deg drafts plus the sphere were the cause. Without the drafts the union took 38 s.
- Native `solid.shell` crashes or fails with fillet faces. A cavity that ends flush with or crosses the back face crashed three times. Ending it 0.1 mm short and cutting the rest with a planar box worked.
- Reopening a checkpoint that already contains fillets does not reliably finish (a long rebuild). Save it, but reopen the version without fillets and reapply them.

## 3. Failures: booleans [0.24-0.30; see section 0]
- **Coplanar faces:** a tube end coplanar with the side of a plate made SolidCraft nudge the tool by 0.0002 mm and rotate it 2e-6 rad. That creates slivers and every later fillet fails (`rounds would leave openings`). Make the parts longer and trim at the end with an intersect.
- A cutter ring with the same radius as an eye or boss gives `boolean Cut: no result`. R+0.3 failed too, R+1 worked.
- An intersect of the side profile with a large hole returned a WRONG solid with no error (volume 357k instead of about 216k). Build the side profile as the base body, the plan view as an intersect, and the holes afterwards. Compare against an analytic volume every time.
- Intersect with a sphere: the sphere must be the TARGET (the reverse order blocks or gives `no result`). A rib that does not touch the lobe gives an empty intersect. Use Fill and confirm the body is 1 shell.
- Booleans after the sphere take 7-50 s each. Join the flat parts first, drill before the sphere, add the sphere last, and never repeat the same join more than twice.
- Sketch errors seen: an arc through 3 collinear points, and `sketch.create` takes `offset` next to `plane`.
- A join (loft, combine or cylinder) with an exactly coincident circular face or edge blocks the app and restarts it without a report. Workarounds: make the loft a new body (7 ms), start the first circle 0.05 mm smaller, make the cylinder taller and join (12 s), or start a prism 0.01 mm lower with the outline scaled x1.001 (40 s).
- A second crossing curved surface on the same top (an intersect with a cylinder R75 after R250, or an extrude cut of an R75 arc) blocked the app three times. One revolve cut (15 s) worked.
- Extrude with taper: `-3 deg` shrinks upward and `+3 deg` widens (for cut and join). The first prism with +3 came out the wrong way round (bbox x 38.01 instead of 37.54).
- Native `solid.draft` fails on a boss next to a loft (`neighbouring faces must be planes or cylinders`). Put the draft into the construction (extrude the boss circle with a taper, 35 s) instead of drafting later.
- A revolve cut of a thin triangular sliver around a boss (to create a draft) blocked the app twice. Do not use it.
- A cavity with a 3 deg draft worked as an extrude cut of the sketch (outline offset -4.214 mm plus the column circle R13.45, overlapping, profiles picked by point) with taper -3 deg: 99 s, no crash. Reopening that checkpoint takes 3-4 minutes because everything recomputes.

## 4. Failures: fillets [0.24-0.30; see section 0]
- Fillets that never came out: the top of a rib (`fillet larger than faces`), the flange of a tube (`degenerate rolling-ball spine`), a lower step R6 (reduced to 0.001 mm after 154 s), a pocket rim (175 s, 0.06 mm), an outer arc of an arm (`faces at the edge ends must be planar`), a plate bottom edge (`ball doesn't fit`), a block's lower arc (`only straight edges`).
- `blend ending in an earlier round`: fillet the vertical edge first, then the horizontal ones.
- Fillets on a body with a sphere take 35-100 s. On the flat part BEFORE joining the sphere or cavity they take 1-50 s and do not crash.
- A batch of 3 fillets exceeds the 60 s timeout. Send one fillet per call with a checkpoint first.
- A fillet picked by point propagates along the tangent chain (one point on the top perimeter rounded the whole outline). At R2 the fit reduced it to 1.999 mm.
- A 1 mm fillet on 6 edges of a cavity roof in one call ran for more than 20 minutes without an answer (probably blocked).
- Features not done for crash risk in some builds: 1 deg and 15 deg drafts, an R3 fillet, an internal spherical cavity. Say so in the notes rather than leaving it unmentioned.
