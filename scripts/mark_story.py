#!/usr/bin/env python3
"""Flip a story's status in its file and in docs/PROGRESS.md.

Usage: python scripts/mark_story.py 1.1 done [--check-all]
--check-all also ticks every checkbox in the story file (story fully done).
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    story_id, status = sys.argv[1], sys.argv[2]
    check_all = "--check-all" in sys.argv

    matches = list((ROOT / "docs/stories").glob(f"story-{story_id}-*.md"))
    if len(matches) != 1:
        sys.exit(f"expected one story file for {story_id}, found {matches}")
    f = matches[0]
    text = re.sub(r"^status: .*$", f"status: {status}", f.read_text(), count=1, flags=re.M)
    if check_all:
        text = text.replace("- [ ]", "- [x]")
    f.write_text(text)

    prog = ROOT / "docs/PROGRESS.md"
    lines = prog.read_text().splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.startswith(f"| {story_id} |"):
            parts = line.rsplit("|", 2)
            lines[i] = f"{parts[0]}| {status} |\n"
            break
    else:
        sys.exit(f"story {story_id} not found in PROGRESS.md")
    prog.write_text("".join(lines))
    print(f"story {story_id} -> {status}")


if __name__ == "__main__":
    main()
