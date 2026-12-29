# SolidCraft-Agent-Skills - the life of a change

The flow in one line: a lesson comes in, lands in the one skill it belongs to, gets a version stamp, the catalogs are regenerated, the checks pass, and a tag ships the zips.

Factory (stable): the skill shape in [skills/CONTEXT.md](skills/CONTEXT.md), the example shape in [examples/CONTEXT.md](examples/CONTEXT.md), `_templates/`, `scripts/`.
Product (each change): a commit or pull request; at release, one zip per skill in `dist/` (never committed).

## Steps

1. **Intake.** A lesson arrives (a "New lesson" issue, a session, a test) or material is adapted from another repo. Before copying anything from outside, note its licence and commit, and add the source to [NOTICE](NOTICE) (and the licence text to `licenses/` if it must travel with the file). No copyrighted drawings, videos, transcripts or solution files: describe what was learned.
2. **Place.** Put the lesson in the one skill whose topic it belongs to, following [skills/CONTEXT.md](skills/CONTEXT.md). An upstream sync of the official skills: diff upstream's old and new tags, then carry each change into the shortened copy by meaning, with the tool names mapped. New skill only when none fits: copy `_templates/skill/`, add a route or trigger in `skills/solidcraft-index/SKILL.md`, and an origin in `scripts/readme_table.py`.
3. **Stamp.** When a skill's SolidCraft-specific notes were tested on a release, set its `Checked on SolidCraft X.Y` line. A new collection version also changes the version line at the top of [README.md](README.md).
4. **Generate and check.** Run from the repo root:
   - `python scripts/readme_table.py` (rewrites the README skills table and the skill list in the issue form; never edit those by hand)
   - `python skills/solidcraft-index/scripts/check_router.py` (router vs real skills; warns on big routes and old stamps)
   - `python scripts/check_frontmatter.py` (frontmatter is strict YAML; needs PyYAML)
   - `python scripts/links.py` (every relative link resolves)
   - after shortening a skill: `python scripts/payload_diff.py OLD.md NEW.md` (no payload lost)
5. **Release.** Merge to `main`, then push a tag such as `v0.53.1`: CI builds the zips with `python scripts/build_zips.py` and attaches them to a GitHub release.

## Check

CI (`.github/workflows/checks.yml`) runs step 4 with `--check` on every push and pull request: a red run stops the change there. The author then reads the diff of each touched skill once, as a user's agent would: does the lesson say the command, the symptom, the workaround and a number to verify it?

Status is what exists: a skill's stamp says what it was last tested on, CI says whether the catalogs match, and open "lesson" issues are intake not yet placed.
