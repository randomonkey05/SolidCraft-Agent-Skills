# SolidCraft-Agent-Skills - entry file for agents maintaining this repo

A collection of Agent Skills for modelling in SolidCraft through its MCP server. What leaves the repo: one skill folder per skill (copied or zipped), plus worked examples. This file is for maintaining the collection. An agent that only *uses* the skills starts at `solidcraft-index` and never reads this file.

## Where things live

| Path | What it holds |
|---|---|
| [CONTEXT.md](CONTEXT.md) | the life of a change: lesson in, checks, release out |
| [skills/](skills/CONTEXT.md) | the shelf: one folder per skill, each with its status line |
| [examples/](examples/CONTEXT.md) | the second shelf: one folder per worked example |
| `skills/solidcraft-index/` | the router that users' agents read first (also a catalog) |
| `_templates/` | blank starters for a new skill or example: copy, never start from a blank page |
| `scripts/` | checks and generators, run from the repo root |
| `docs/images/` | pictures used by the README only |
| [NOTICE](NOTICE), `licenses/` | the only home for where adapted material comes from |
| `.github/` | CI (`checks.yml`) and the "New lesson" issue form |

## Route by task

| If you are asked to | Read | Stop at |
|---|---|---|
| add a lesson, fix or workaround | [skills/CONTEXT.md](skills/CONTEXT.md), then the one skill it belongs to | the checks in [CONTEXT.md](CONTEXT.md) |
| add a new skill | [skills/CONTEXT.md](skills/CONTEXT.md) and `_templates/skill/` | router updated, checks pass |
| retest on a new SolidCraft release | [CONTEXT.md](CONTEXT.md), step 3 | stamps updated, checks pass |
| add a worked example | [examples/CONTEXT.md](examples/CONTEXT.md) and `_templates/example/` | links pass, README list updated |
| adapt material from another repo | [CONTEXT.md](CONTEXT.md), step 1 (licence) | NOTICE entry written |
| release | [CONTEXT.md](CONTEXT.md), step 5 | tag pushed |
| report status | `python scripts/readme_table.py --check` and `python skills/solidcraft-index/scripts/check_router.py` | report their output |

Do not load the whole `skills/` folder: open only the skill the task names.

## Deliberate breaks from the ICM defaults

- `skills/` keeps its name and depth: install commands, upload zips and copies already installed by users depend on `skills/solidcraft-*`.
- `scripts/` instead of `_tools/`: CI, README and NOTICE name it.
- The four official skills keep SolidCraft's file names (`reference.md`, `reference/`). In `solidcraft-modeling` and `solidcraft-mechanisms` the reference is split into a core and on-demand files, so a diff against upstream compares the concatenation.
- The README is the GitHub front page, not a catalog for agents: its skills table is generated, the rest points here.
- Eight of the 13 routes in `solidcraft-index` still load 8,000-11,500 tokens at the start (`check_router.py` warns). The router's base + 2 skills plus the index already reach about 8,000; going lower means dropping to base + 1 at the start.
