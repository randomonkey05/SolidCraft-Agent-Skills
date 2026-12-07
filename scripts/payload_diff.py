"""Check that a rewrite of a Markdown file kept its payload.

Payload: every `code span`, every number with its unit, every quoted
error text. Prints what the old file had and the new one lacks.
Usage: python scripts/payload_diff.py OLD.md NEW.md   (exit 1 on loss)
Run it after shortening a skill: wording may change, payload may not.
"""
import re
import sys
from pathlib import Path


def payload(text: str) -> set[str]:
    spans = set(re.findall(r"`([^`\n]+)`", text))
    prose = re.sub(r"`[^`\n]+`", " ", text)
    nums = set(re.findall(r"(?<![\w.])-?\d[\d ]*(?:[.,]\d+)?(?:\s?(?:mm3|mm2|mm|deg|ms|KB|%|tokens|s\b))?", prose))
    nums = {n.strip() for n in nums if len(n.strip()) > 1}
    quotes = set(re.findall(r'"([^"\n]{12,})"', prose))
    return spans | nums | quotes


def main() -> int:
    old, new = (Path(p).read_text(encoding="utf-8") for p in sys.argv[1:3])
    norm = lambda s: re.sub(r"\s+", " ", s)
    new_n = norm(new)
    missing = sorted(p for p in payload(old) if norm(p) not in new_n)
    for m in missing:
        print("MISSING:", m)
    print(f"{len(missing)} missing of {len(payload(old))}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
