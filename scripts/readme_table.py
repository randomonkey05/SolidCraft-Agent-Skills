#!/usr/bin/env python3
"""Regenerate the skills table in README.md from each skill's own files.

Usage: python scripts/readme_table.py          rewrite the table in README.md
       python scripts/readme_table.py --check  exit 1 if README.md is out of date

The table sits between <!-- skills-table:start --> and <!-- skills-table:end -->.
"When to load" is the skill's frontmatter description and "Checked on" is the
`Checked on SolidCraft X` line near the top of its SKILL.md, so neither is
written twice by hand. Only the origin of each skill lives here, because it is
about the repository, not about what the skill does. Standard library only.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START, END = "<!-- skills-table:start -->", "<!-- skills-table:end -->"
STAMP = re.compile(r"^Checked on SolidCraft (\d+\.\d+)", re.M)

OFFICIAL = "SolidCraft official"
TTC = "adapted from text-to-cad (MIT)"
MCS = "adapted from mechanical-cad-skills (MIT)"
ORIGIN = {
    "solidcraft-index": "this repo",
    "solidcraft-modeling": OFFICIAL,
    "solidcraft-editing": OFFICIAL,
    "solidcraft-checking": OFFICIAL,
    "solidcraft-mechanisms": OFFICIAL,
    "solidcraft-assemblies": "this repo",
    "solidcraft-robust-build-order": "this repo",
    "solidcraft-speed-modeling-lessons": "this repo",
    "solidcraft-drawing-and-tutorial-reading": "this repo",
    "solidcraft-tutorial-recipes": "this repo",
    "solidcraft-sheet-metal": "this repo",
    "solidcraft-sheet-metal-flatpack": "this repo",
    "solidcraft-shell-and-tangent-arcs": "this repo",
    "solidcraft-sweep-and-boolean-hangs": "this repo",
    "solidcraft-3d-print-dfm": "this repo",
    "solidcraft-dfm-review": TTC,
    "solidcraft-step-parts": TTC,
    "solidcraft-engineering-drawing": TTC,
    "solidcraft-requirements-and-sanity": MCS,
    "solidcraft-delivery-gate": MCS,
    "solidcraft-hole-fastener-rules": "adapted from solidworks-automation-skill (MIT)",
}


def frontmatter(text: str) -> dict:
    m = re.match(r"---\n(.*?)\n---", text.replace("\r", ""), re.S)
    out = {}
    for line in (m.group(1) if m else "").splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip().strip('"')
    return out


def table() -> str:
    order = list(ORIGIN)
    skills = sorted((ROOT / "skills").glob("*/SKILL.md"),
                    key=lambda p: (order.index(p.parent.name) if p.parent.name in order else 99, p.parent.name))
    rows = ["| Skill | When to load | Checked on | Origin |", "|---|---|---|---|"]
    missing = []
    for p in skills:
        name = p.parent.name
        text = p.read_text(encoding="utf-8")
        desc = frontmatter(text).get("description", "").replace("|", "\\|")
        stamp = STAMP.search(text)
        if name not in ORIGIN:
            missing.append(name)
        rows.append(f"| [`{name}`](skills/{name}/SKILL.md) | {desc} | "
                    f"{stamp.group(1) if stamp else 'not stamped'} | {ORIGIN.get(name, '?')} |")
    if missing:
        sys.exit(f"add an origin for: {', '.join(missing)} (scripts/readme_table.py, ORIGIN)")
    return "\n".join(rows)


def main() -> None:
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    if START not in text or END not in text:
        sys.exit(f"README.md needs {START} and {END} around the table")
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    new = f"{head}{START}\n{table()}\n{END}{tail}"
    if "--check" in sys.argv:
        if new != text:
            sys.exit("README.md skills table is out of date: run python scripts/readme_table.py")
        print("README.md skills table is up to date")
    else:
        readme.write_text(new, encoding="utf-8")
        print("README.md skills table rewritten")


if __name__ == "__main__":
    main()
