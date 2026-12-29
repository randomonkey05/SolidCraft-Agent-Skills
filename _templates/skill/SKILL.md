---
name: solidcraft-{topic}
description: "Use when {the situation in the user's words: the request, the command, or the failure that should load this skill}: {what the skill gives, in a few words}."
---

# {Title that names the skill and its job}

Checked on SolidCraft {X.Y}.

{One or two sentences: what this covers, and which neighbouring skill to use instead for the cases it does not cover. If adapted, one line naming the source; the details go in NOTICE.}

## 1. {First rule or recipe}

- Command: `{command} {parameters}`
- Symptom: {exact error text, hang, crash or wrong volume}
- Workaround: {what works instead}
- Check: {the number to compare against: volume, bounding box, face count}

## 2. {Next rule}

{Mark anything not confirmed with (UNVERIFIED). Scope version-specific rules: "0.24 to 0.30".}

## Before you finish

{The checks this skill adds before `solidcraft-delivery-gate`.}

<!-- After copying: add a route or trigger in skills/solidcraft-index/SKILL.md, an origin in
scripts/readme_table.py, then run the checks in CONTEXT.md (repo root). Delete this comment. -->
