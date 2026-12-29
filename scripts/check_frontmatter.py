#!/usr/bin/env python3
"""Parse every skill's frontmatter with a strict YAML parser.

Installers such as the Skills CLI skip a skill whose frontmatter is not valid YAML.
Usage: python scripts/check_frontmatter.py   (needs PyYAML; exit 1 on any error)
Suggested by Geekfish in pull request #6.
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
errors = []
skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
for p in skills:
    m = re.match(r"---\n(.*?)\n---\n", p.read_text(encoding="utf-8"), re.S)
    try:
        data = yaml.safe_load(m.group(1)) if m else None
    except yaml.YAMLError as e:
        errors.append(f"{p.parent.name}: {' '.join(str(e).split())}")
        continue
    if not isinstance(data, dict):
        errors.append(f"{p.parent.name}: no frontmatter")
        continue
    if data.get("name") != p.parent.name:
        errors.append(f"{p.parent.name}: name is {data.get('name')!r}")
    if not isinstance(data.get("description"), str) or not data["description"].strip():
        errors.append(f"{p.parent.name}: description is missing or not text")
print("\n".join(errors) if errors else f"{len(skills)} skills have valid frontmatter")
sys.exit(1 if errors or not skills else 0)
