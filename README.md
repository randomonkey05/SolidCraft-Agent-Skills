# SolidCraft-Agent-Skills

**Version 0.53.** The version number follows the SolidCraft release these skills were last checked against (first written for 0.24). The workaround skills were retested on 0.53 (solidcore kernel): most workarounds are no longer needed, see `solidcraft-speed-modeling-lessons` section 0, and the MCP tool names follow the 0.53 server (table in `solidcraft-modeling/reference.md`). This is an early, evolving collection, not a finished one. Expect gaps, and expect failures on complex geometry (see the lessons below).

Skills for AI agents (Claude and others that read the [Agent Skills](https://agentskills.io) format) that model in [SolidCraft](https://github.com/tangency-labs/solidcraft) through its MCP server. The repository is updated from time to time. For now the focus is on working around the limitations that come with SolidCraft still being in beta: crashes, app hangs, silently wrong booleans, fillets that fail. Almost every feature is covered by one of these skills.

Contributions are welcome. Found a failure or a workaround? [Open a "New lesson" issue](https://github.com/randomonkey05/SolidCraft-Agent-Skills/issues/new?template=new-lesson.yml), or see [CONTRIBUTING.md](CONTRIBUTING.md).

## Skills

<!-- skills-table:start -->
| Skill | When to load | Checked on | Origin |
|---|---|---|---|
| [`solidcraft-index`](skills/solidcraft-index/SKILL.md) | Use first on any SolidCraft task (new part, edit, assembly, mechanism, sheet metal, drawing, Model Mania, DFM, export) to pick which 2-3 solidcraft-* skills to load now and which to load only when a trigger fires. | 0.53 | this repo |
| [`solidcraft-modeling`](skills/solidcraft-modeling/SKILL.md) | Use when building a new part, enclosure, bracket, plate, flange or any other 3D solid in SolidCraft through its MCP server (tools such as batch, call_command, find_commands, measure), or when a SolidCraft session is using many tool calls or tokens. | 0.29 | SolidCraft official |
| [`solidcraft-editing`](skills/solidcraft-editing/SKILL.md) | Use when changing, fixing or extending an existing SolidCraft design through its MCP server - a .solidcraft file or the design open in the app. Typical requests: resize it, move a cut, change a hole or standoff, add a fillet or chamfer, make a fixed value parametric, or a feature shows an error after a change or after the app crashed. | 0.29 | SolidCraft official |
| [`solidcraft-checking`](skills/solidcraft-checking/SKILL.md) | Use alongside solidcraft-modeling and solidcraft-editing whenever you build, change or port a SolidCraft design. Checks for errors SolidCraft does not report (parameter ranges, every allowed value, exact STEP comparison), regression tests, designs kept in git, porting from build123d, CadQuery, OpenSCAD or STEP. | 0.29 | SolidCraft official |
| [`solidcraft-mechanisms`](skills/solidcraft-mechanisms/SKILL.md) | Use when building, driving or animating an assembly or mechanism in SolidCraft through its MCP server - components, grounding, joints and joint origins, rigid groups, motion links, closed loops such as an actuator on a hinged panel or a linkage, contact sets, motion studies, degrees of freedom - or when a drive moves nothing, stops early or a part jumps when it is joined. To model the parts themselves, use solidcraft-modeling. | 0.24 | SolidCraft official |
| [`solidcraft-assemblies`](skills/solidcraft-assemblies/SKILL.md) | Use when building multi-part assemblies in SolidCraft, static or moving (rovers, linkages, robots, enclosures): minimise distinct bodies, reuse and mirror instances, and keep moving parts collision-free. | not stamped | this repo |
| [`solidcraft-robust-build-order`](skills/solidcraft-robust-build-order/SKILL.md) | Use when modeling any part in SolidCraft (not only timed tests): reliable build order, boolean and fillet traps, verification against analytic values, and parametric configuration generators. | 0.53 | this repo |
| [`solidcraft-speed-modeling-lessons`](skills/solidcraft-speed-modeling-lessons/SKILL.md) | Use when modelling a part from a drawing under time pressure in SolidCraft (speed-modeling challenges such as SolidWorks Model Mania) or when a build crashes, hangs or returns a wrong volume: recorded failures, workarounds and bent-plate or angled-tube tactics. | 0.53 | this repo |
| [`solidcraft-drawing-and-tutorial-reading`](skills/solidcraft-drawing-and-tutorial-reading/SKILL.md) | Use when a SolidCraft model must be built from a drawing, PDF, tutorial video or transcript: extract the geometry, plan numerically, build with checkpoints and verify with measure. | 0.53 | this repo |
| [`solidcraft-tutorial-recipes`](skills/solidcraft-tutorial-recipes/SKILL.md) | Use when a SolidCraft task is described in GUI terms (sketch, constraint, dimension, extrude, revolve, hole, shell, fillet, offset plane, circular pattern) or follows the public tutorials, to translate it into validated MCP commands. | 0.29 | this repo |
| [`solidcraft-sheet-metal`](skills/solidcraft-sheet-metal/SKILL.md) | Use when modelling sheet-metal or bent-plate parts in SolidCraft (flanges, bends, hem, fold, path flange, convert, flat pattern, DXF, bend table), especially when a drawing or an expected flat pattern is given. | not stamped | this repo |
| [`solidcraft-sheet-metal-flatpack`](skills/solidcraft-sheet-metal-flatpack/SKILL.md) | Use when modelling flat-pack sheet-metal enclosures in SolidCraft (laser-cut plates with ear tabs, bend slits, perforation, side plates), from real flat patterns, videos or photos, for example a CD-ROM player enclosure. | not stamped | this repo |
| [`solidcraft-shell-and-tangent-arcs`](skills/solidcraft-shell-and-tangent-arcs/SKILL.md) | Use when applying solid.shell (hollowing, underside cavities, open face) in SolidCraft, or when a shell fails or hangs: causes, safe order, tangent-arc precision and the pocket-cut fallback. | 0.53 | this repo |
| [`solidcraft-sweep-and-boolean-hangs`](skills/solidcraft-sweep-and-boolean-hangs/SKILL.md) | Use when a SolidCraft model needs solid.sweep (twist, scale, vases, cups, pipes) or any cut or join on a swept or very-high-face-count body, to avoid hangs that need an app restart. | 0.53 | this repo |
| [`solidcraft-3d-print-dfm`](skills/solidcraft-3d-print-dfm/SKILL.md) | Use when designing any SolidCraft model meant for FDM 3D printing (written for a Bambu Lab A1 mini): wall, overhang and clearance rules, print-in-place hinges, orientation and pre-export checks. | 0.53 | this repo |
| [`solidcraft-dfm-review`](skills/solidcraft-dfm-review/SKILL.md) | Use when asked whether a SolidCraft part can be bent, laser-cut, machined or turned, for a design-for-manufacturing review or redesign of sheet-metal or CNC parts, or before ordering a flat pattern (DXF) from SendCutSend: evidence first, one result per feature, no blanket approval. | not stamped | adapted from text-to-cad (MIT) |
| [`solidcraft-step-parts`](skills/solidcraft-step-parts/SKILL.md) | Use when a SolidCraft assembly needs real purchasable parts (screws, nuts, washers, bearings, standoffs, motors, boards, profiles) instead of placeholder geometry: find them in the step.parts catalog, download the STEP with a checksum, insert it with file.insert_step and place it. | 0.25 | adapted from text-to-cad (MIT) |
| [`solidcraft-engineering-drawing`](skills/solidcraft-engineering-drawing/SKILL.md) | Use when asked for an engineering drawing, a dimensioned sheet, a shop drawing or "2D views" of a SolidCraft part: what a manufacturing drawing must contain, how to get views, dimensions and flat patterns out of SolidCraft, the classic SolidWorks A2 sheet template, which placeholder bodies to omit, and a read-back checklist. | 0.25 | adapted from text-to-cad (MIT) |
| [`solidcraft-requirements-and-sanity`](skills/solidcraft-requirements-and-sanity/SKILL.md) | Use when a SolidCraft part or assembly must be designed from a vague brief, a sketch or a few dimensions with no drawing to copy: asks the missing blocking questions in one round before building, then checks walls, hole edge distances, clearances, fasteners, material and process before the design is called finished. | not stamped | adapted from mechanical-cad-skills (MIT) |
| [`solidcraft-delivery-gate`](skills/solidcraft-delivery-gate/SKILL.md) | Use before telling the user that a SolidCraft model, export or drawing is finished, ready to print or ready to send: checks that final files are fresh, non-empty and match the last measured design, re-checks holes, pockets and gears against the reference values, and separates verified from unverified claims. | not stamped | adapted from mechanical-cad-skills (MIT) |
| [`solidcraft-hole-fastener-rules`](skills/solidcraft-hole-fastener-rules/SKILL.md) | Use when a SolidCraft part needs screw holes, tapped holes, counterbores, slots, pockets or spur gears and you need starting values: clearance and tap-drill sizes, hole edge distance, web and wall minimums by process, and spur gear formulas. Reference data for the requirements, sanity and delivery checks; confirm per process before relying on it. | not stamped | adapted from solidworks-automation-skill (MIT) |
<!-- skills-table:end -->

The four official skills are copied from SolidCraft 0.24.0, with the MCP tool names updated for 0.53 (see [NOTICE](NOTICE)). Three more are adapted from [earthtojake/text-to-cad](https://github.com/earthtojake/text-to-cad) (MIT, see [NOTICE](NOTICE)), and `solidcraft-3d-print-dfm` gained a cross-check against the published limits in the same project. Three more (`solidcraft-requirements-and-sanity`, `solidcraft-delivery-gate`, `solidcraft-hole-fastener-rules`) take ideas from two other MIT projects, rewritten for SolidCraft (see [NOTICE](NOTICE)). The other eleven are original to this repository (counting `solidcraft-3d-print-dfm` and the `solidcraft-index` router).

## Example: a dog-leg mechanism, before and after

A walking-leg mechanism driven by two shafts, modelled twice with the same agent. **v1** was built before the `solidcraft-assemblies` skill existed. **v2** was rebuilt from scratch following that skill. Each version is shown at home and with the crank turned to 120 degrees.

| | v1 (before the skill) | v2 (with the skill) |
|---|---|---|
| Home | ![v1 at home](docs/images/dog-leg/dog-leg-v1-home.png) | ![v2 at home](docs/images/dog-leg/dog-leg-v2-home.png) |
| Crank at 120 degrees | ![v1 with the crank at 120 degrees](docs/images/dog-leg/dog-leg-v1-crank120.png) | ![v2 with the crank at 120 degrees](docs/images/dog-leg/dog-leg-v2-crank120.png) |

| Counted from the design files | v1 | v2 |
|---|---|---|
| Distinct bodies (part types) | 5 | 7 |
| Instances placed | 15 | 18 |
| Joints | 20 revolute | 19 revolute, 4 rigid |

These counts are not a score. The skill does not aim for the fewest part types. It aims for one body per part type with every identical or mirrored part placed as an instance, a layer map along the rotation axis so moving links do not sweep through each other, and a check through the full range of motion before delivering.

## More examples

- [CD-ROM player flat-pack enclosure, two versions](examples/cdrom-player-flatpack/README.md): large folded panels and round ear tabs at the screw locations, with 3MF and SolidCraft design files.
- [6-DOF stepper robot arm from a single prompt](examples/robot-arm-6dof/README.md): a 1 m reach, 0.5 kg arm with printed cycloidal reducers, designed in one session from a vague brief using these skills. Includes the prompt, the build steps, what failed, what is and is not verified, and STEP, 3MF, design and animation files.
- [Printed NEMA 17 bracket for a 45x45 profile, routed by `solidcraft-index`](examples/nema17-bracket-45/README.md): a small part built to test the router on a real build. Four of the twenty-one skills loaded, both stages matched the computed volume exactly, interface values checked against sources first. Includes the routing, the checks, a rendering lesson for 0.53, and STEP, 3MF and design files.
- [Two sheet-metal tutorials rebuilt](examples/sheet-metal-tutorials/README.md): a phone stand with cuts made in the flat state, and a block converted to sheet metal, with 3MF, design, DXF and bend-table files.

## Install

Claude Code, for all projects:

```sh
git clone --depth 1 https://github.com/randomonkey05/SolidCraft-Agent-Skills
cp -r SolidCraft-Agent-Skills/skills/solidcraft-* ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone --depth 1 https://github.com/randomonkey05/SolidCraft-Agent-Skills
Copy-Item -Recurse SolidCraft-Agent-Skills\skills\solidcraft-* $HOME\.claude\skills\
```

- **One project only:** copy the folders into that project's `.claude/skills/` instead.
- **Other agents:** copy the folders into the skills directory your agent's documentation names.
- **Claude apps (claude.ai, desktop, mobile):** download the skill zips from the latest [release](https://github.com/randomonkey05/SolidCraft-Agent-Skills/releases) and upload each one as a skill, or build them yourself with `python scripts/build_zips.py` (they land in `dist/`). Each zip has the skill folder as its root.
- **Updating:** pull and copy the folders again (or upload the new zips). If you installed `solidcraft-bracket-lessons` from an older version, delete it: its content is now section 6 of `solidcraft-speed-modeling-lessons`.

## Maintenance

Each skill's `SKILL.md` carries a `Checked on SolidCraft X.Y` line under its title: the last version its SolidCraft-specific notes were tested on. The table above is generated from the skills, so do not edit it by hand. Run from the repository root:

```sh
python scripts/readme_table.py                       # rewrite the skills table from each skill's description and stamp
python skills/solidcraft-index/scripts/check_router.py   # router tables vs real skills; warns on big routes and old stamps
python scripts/links.py                              # every relative link resolves
python scripts/build_zips.py                         # one upload zip per skill in dist/
```

The `checks` workflow runs the first three on every push and pull request. Pushing a tag such as `v0.53.1` builds the zips and attaches them to a GitHub release.

## Known limits

- These skills reduce the failure rate on complex geometry, they do not remove it. On 0.53 booleans on swept or spherical bodies and shells no longer hung in the retests, but native drafts beside lofts and fillets on knife edges still fail. Save checkpoints.
- Values marked (UNVERIFIED), mostly in the 3D-printing skill, are working values that no real print has confirmed yet.
- Written for SolidCraft 0.24 and updated for 0.53. When a command or behaviour changes, the affected skill needs updating.

## Licence

Apache License 2.0, see [LICENSE](LICENSE). The four official skills come from SolidCraft, which is dual-licensed MIT or Apache-2.0, and are used here under Apache-2.0. Details in [NOTICE](NOTICE).

The repository contains no drawings, videos or solution files from public tutorials or speed-modeling challenges, only lessons learned from them.
