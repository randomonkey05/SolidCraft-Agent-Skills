# skills - the shelf of SolidCraft skills

One job: hold one folder per skill, every folder the same shape, so a user's agent can load one skill without the rest. This file is not shipped: zips and installs take only `skills/solidcraft-*/`.

## Inputs
- Reference (every change): `../_templates/skill/SKILL.md`
- Reference (every change): `solidcraft-index/SKILL.md` (which route or trigger reaches each skill)
- Working (this change): the one skill folder the lesson belongs to

Do NOT load: the other skills, `examples/`, the official skills' `reference.md` unless the change is in them.

## Shape of a skill

- Folder `solidcraft-<topic>/`, kebab-case, the same as the `name` in its frontmatter. Renaming one breaks every installed copy: add a note under "Updating" in the README if it ever happens.
- `SKILL.md` starts with frontmatter `name` and `description`. The description says WHEN to load it (it becomes the README table and the router's matching text). Keep it in double quotes: an unquoted `: ` is invalid YAML, and `readme_table.py` refuses it.
- First heading names the skill and its job. Under it, the status line `Checked on SolidCraft X.Y` (the last release its SolidCraft-specific notes were tested on). Adapted or modified skills add one line saying from where (the details live in NOTICE).
- A root `reference.md` is read before the first call, and `check_router.py` counts it in the start cost: keep it to what every build needs. Anything read only when a topic comes up goes in `references/`, named in a "read when" table.
- Optional subfolders: `references/` (read on demand), `scripts/` (standard-library Python, run with `-I`), `assets/` (files the skill hands over). The four official skills keep upstream's names (`reference.md`, `reference/`, `templates/`).
- No large binaries: models and drawings that illustrate a skill go to `examples/` and the skill links nowhere outside its own folder (installed copies would break).

## Shape of a lesson

The command and parameters, the symptom (exact error text, hang, crash or wrong volume), the workaround, the SolidCraft version, and a number to check against (volume, bounding box, face count). Mark it `(UNVERIFIED)` if not confirmed. Version-scoped rules say their range ("0.24 to 0.30").

## Writing style

Skills are read by agents that pay per token. Write terse: answer first, one idea per sentence (20 words max), imperative for instructions, articles optional. Keep every payload verbatim: commands, parameters, code, paths, numbers with units, quoted errors, negations. Detail read only when a topic comes up goes to `references/` behind a "read when" line. After shortening, `python scripts/payload_diff.py OLD.md NEW.md` (old file against new file plus its references) must report nothing missing, or every miss must have a home elsewhere that the new text names.

## Rules

- English. No personal data, machine paths or account details.
- One home per fact: a rule lives in one skill and others name that skill instead of repeating it.
- Keep a skill focused; when its `SKILL.md` passes about 12 KB, move detail into `references/` and point to it.
- The four official skills (`solidcraft-modeling`, `solidcraft-editing`, `solidcraft-checking`, `solidcraft-mechanisms`) are shortened copies of SolidCraft's: report a wrong fact upstream first, then fix the copy here and record the upstream commit in NOTICE.
- Adding, renaming or removing a skill means updating both tables in `solidcraft-index/SKILL.md` and the origin map in `scripts/readme_table.py`.

## Check

`python skills/solidcraft-index/scripts/check_router.py` and `python scripts/readme_table.py --check` pass (CI runs both). A person reads the changed lesson once and confirms it carries a version and a number to verify.
