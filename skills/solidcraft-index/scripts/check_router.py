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
     ["R9"], ["T12"],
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

print(f"\n{len(routes)} routes, {len(triggers)} triggers, "
      f"{len(existing) - 1} skills, {len((reached & existing) - {"solidcraft-index"})} reachable")
print("\n".join(errors) if errors else "ALL CHECKS PASSED")
sys.exit(1 if errors else 0)
