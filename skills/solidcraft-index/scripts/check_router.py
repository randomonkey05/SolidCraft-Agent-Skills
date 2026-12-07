"""Check the solidcraft-index router against the real skill folder.

Usage: python check_router.py [router SKILL.md] [skills dir]
Defaults: ../SKILL.md and the folder that holds this skill.
"""
import re
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
router = Path(sys.argv[1] if len(sys.argv) > 1 else here.parent / "SKILL.md").read_text()
skills_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else here.parent.parent
existing = {p.parent.name for p in skills_dir.glob("solidcraft-*/SKILL.md")}
existing.add("solidcraft-index")

def full(name: str) -> str:
    return name if name.startswith("solidcraft-") else f"solidcraft-{name}"

def names(cell: str) -> list[str]:
    cell = re.sub(r"\(.*?\)", "", cell)
    return [full(n.strip()) for n in cell.split(",") if re.fullmatch(r"[a-z0-9-]+", n.strip())]

routes, triggers = {}, {}
for line in router.splitlines():
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if cells and re.fullmatch(r"R\d+", cells[0]):
        base = names(cells[2])
        routes[cells[0]] = {"start": base + names(cells[3]),
                            "triggers": re.findall(r"T\d+", cells[4])}
    elif cells and re.fullmatch(r"T\d+", cells[0]):
        triggers[cells[0]] = names(cells[2])

errors = []
# 1. every name in the router exists
for rid, r in routes.items():
    for n in r["start"]:
        if n not in existing:
            errors.append(f"{rid}: unknown skill {n}")
    for t in r["triggers"]:
        if t not in triggers:
            errors.append(f"{rid}: unknown trigger {t}")
for tid, ns in triggers.items():
    for n in ns:
        if n not in existing:
            errors.append(f"{tid}: unknown skill {n}")
# 2. at most 3 skills at start
for rid, r in routes.items():
    if len(r["start"]) > 3:
        errors.append(f"{rid}: {len(r['start'])} skills at start (max 3)")
# 3. every skill reachable
reached = {n for r in routes.values() for n in r["start"]}
reached |= {n for ns in triggers.values() for n in ns}
reached |= {"solidcraft-delivery-gate", "solidcraft-index"}  # Finish / self
for n in sorted(existing - reached):
    errors.append(f"unreachable skill: {n}")

# 4. scenarios: route(s) + triggers that fire -> must cover `need`;
#    `not_at_start` must not be loaded before a trigger fires.
S = [
    ("Bracket for a NEMA17 on a 45x45 profile, M5 screws, printed",
     ["R1"], ["T3", "T4"],
     {"modeling", "requirements-and-sanity", "3d-print-dfm", "hole-fastener-rules"},
     {"sheet-metal", "mechanisms"}),
    ("Model Mania 2003 phase 1 from the PDF drawing",
     ["R3"], [],
     {"modeling", "speed-modeling-lessons", "drawing-and-tutorial-reading"},
     {"shell-and-tangent-arcs", "sweep-and-boolean-hangs"}),
    ("Model Mania test hangs on a shell",
     ["R3"], ["T1"],
     {"modeling", "speed-modeling-lessons", "shell-and-tangent-arcs"}, set()),
    ("Make the counterbore on keyboard plate v2 deeper",
     ["R5"], ["T4"],
     {"editing", "hole-fastener-rules"}, {"modeling"}),
    ("Hexagonal sheet-metal cup, flat pattern to DXF for SendCutSend",
     ["R6"], ["T10", "T11"],
     {"modeling", "sheet-metal", "dfm-review"}, {"sheet-metal-flatpack"}),
    ("Gasket keyboard flat-pack case with ear tabs",
     ["R7"], ["T4"],
     {"modeling", "sheet-metal", "sheet-metal-flatpack", "hole-fastener-rules"}, set()),
    ("Rover with 4 identical wheels, static",
     ["R8"], [],
     {"modeling", "assemblies"}, {"mechanisms"}),
    ("Robot arm joint 2 with cycloidal reducer, animate the motion",
     ["R9"], ["T12", "T13"],
     {"modeling", "mechanisms", "assemblies", "step-parts"}, set()),
    ("Vase with twist sweep, then cut a drain hole",
     ["R10"], ["T2"],
     {"modeling", "3d-print-dfm", "sweep-and-boolean-hangs"}, set()),
    ("Can this steering bracket be laser-cut and bent?",
     ["R11"], [],
     {"editing", "dfm-review"}, {"modeling"}),
    ("Engineering drawing A2 of a steering arm",
     ["R12"], [],
     {"engineering-drawing"}, {"modeling", "editing"}),
    ("Follow the official revolve tutorial",
     ["R4"], [],
     {"modeling", "tutorial-recipes"}, set()),
    ("Port this CadQuery gearbox and check it against the STEP",
     ["R13"], ["T4"],
     {"modeling", "checking", "hole-fastener-rules"}, set()),
    ("Angled-tube bracket from a drawing, no time limit",
     ["R2"], ["T7"],
     {"modeling", "drawing-and-tutorial-reading", "speed-modeling-lessons"},
     set()),
]
for title, rids, fired, need, not_start in S:
    start = {n for r in rids for n in routes[r]["start"]}
    later = {n for t in fired for n in triggers[t]}
    allowed = {t for r in rids for t in routes[r]["triggers"]}
    loaded = start | later | {"solidcraft-delivery-gate"}
    missing = {full(n) for n in need} - loaded
    early = {full(n) for n in not_start} & start
    odd = set(fired) - allowed
    status = "OK " if not (missing or early) else "FAIL"
    note = f"  (trigger not listed on the row: {sorted(odd)})" if odd else ""
    print(f"{status} {title}: start={len(start)} total={len(loaded)}{note}")
    if missing:
        errors.append(f"'{title}': missing {sorted(missing)}")
    if early:
        errors.append(f"'{title}': loaded too early {sorted(early)}")

# 5. warnings (do not fail): start-of-task load per route, version stamps.
BUDGET = 8000  # tokens; ICM guideline for one step's full context


def tokens(skill: str) -> int:
    d = skills_dir / skill
    files = [d / "SKILL.md", d / "reference.md"]  # a root reference.md is read up front
    return sum(f.stat().st_size for f in files if f.exists()) // 4


warnings = []
index_cost = tokens("solidcraft-index")
for rid, r in routes.items():
    cost = index_cost + sum(tokens(n) for n in r["start"] if n in existing)
    if cost > BUDGET:
        warnings.append(f"{rid}: about {cost} tokens loaded at start (guideline {BUDGET})")

# 6. on-demand files: every `reference/x.md` or `references/x.md` a skill names in
#    backticks must exist (links.py checks only markdown links), and every such file
#    must be named somewhere in its skill, or no agent will ever read it.
ref_path = re.compile(r"`(references?/[\w.-]+\.md)`")
for n in sorted(existing):
    d = skills_dir / n
    texts = {f: f.read_text(encoding="utf-8") for f in d.rglob("*.md")}
    named = set()
    for f, t in texts.items():
        for line in t.splitlines():
            for p in ref_path.findall(line):
                named.add(p)
                # a path may belong to another skill named on the same line
                owners = [d] + [skills_dir / o for o in existing
                                if o != n and (o in line or o.removeprefix("solidcraft-") in line)]
                if not any((o / p).exists() for o in owners):
                    errors.append(f"{n}: {f.relative_to(d)} names `{p}`, which does not exist")
    for sub in ("reference", "references"):
        for f in sorted((d / sub).glob("*.md")) if (d / sub).is_dir() else []:
            rel = f"{sub}/{f.name}"
            linked = any(f.name in t for g, t in texts.items() if g != f)
            if rel not in named and not linked:
                errors.append(f"{n}: {rel} is never named by its skill (orphan)")

readme = skills_dir.parent / "README.md"
m = re.search(r"\*\*Version (\d+\.\d+)", readme.read_text(encoding="utf-8")) if readme.exists() else None
current = tuple(map(int, m.group(1).split("."))) if m else None
stamp = re.compile(r"^Checked on SolidCraft (\d+)\.(\d+)", re.M)
for n in sorted(existing):
    s = stamp.search((skills_dir / n / "SKILL.md").read_text(encoding="utf-8"))
    if not s:
        warnings.append(f"{n}: no 'Checked on SolidCraft X.Y' line")
    elif current and (int(s.group(1)), int(s.group(2))) < current:
        warnings.append(f"{n}: checked on {s.group(1)}.{s.group(2)}, collection is at {current[0]}.{current[1]}")
if warnings:
    print("\nWARN " + "\nWARN ".join(warnings))

print(f"\n{len(routes)} routes, {len(triggers)} triggers, "
      f"{len(existing) - 1} skills, {len((reached & existing) - {"solidcraft-index"})} reachable")
print("\n".join(errors) if errors else "ALL CHECKS PASSED")
sys.exit(1 if errors else 0)
