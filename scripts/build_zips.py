#!/usr/bin/env python3
"""Build one upload zip per skill into dist/ (not committed).

Usage: python scripts/build_zips.py [--out dist]

Each zip has the skill folder as its root (solidcraft-x/SKILL.md, ...), the
layout the Claude apps expect when you upload a skill. Caches and stray zips
are left out. Standard library only.
"""
import argparse
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {"__pycache__", ".pytest_cache"}
SKIP_SUFFIXES = {".zip", ".pyc"}


def build(skill: Path, out: Path) -> Path:
    target = out / f"{skill.name}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(skill.rglob("*")):
            rel = f.relative_to(skill)
            if f.is_dir() or SKIP_DIRS & set(rel.parts) or f.suffix in SKIP_SUFFIXES:
                continue
            z.write(f, Path(skill.name) / rel)
    return target


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "dist"))
    out = Path(ap.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)
    skills = sorted(p.parent for p in (ROOT / "skills").glob("*/SKILL.md"))
    for s in skills:
        z = build(s, out)
        print(f"{z.stat().st_size / 1024:8.1f} KB  {z.name}")
    print(f"{len(skills)} zips in {out}")


if __name__ == "__main__":
    main()
