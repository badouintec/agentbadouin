#!/usr/bin/env python3
"""Synchronize the canonical workflow-postmortem skill with its Claude Code copy.

The canonical definition lives at .agents/skills/workflow-postmortem/SKILL.md.
Claude Code discovers the identical copy at .claude/skills/workflow-postmortem/SKILL.md.

Usage:
    python scripts/sync_skills.py          # update the Claude Code copy
    python scripts/sync_skills.py --check  # verify the copies are identical
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
CANONICAL = REPO_ROOT / ".agents" / "skills" / "workflow-postmortem" / "SKILL.md"
CLAUDE_COPY = REPO_ROOT / ".claude" / "skills" / "workflow-postmortem" / "SKILL.md"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify the copies are identical instead of updating them",
    )
    args = parser.parse_args()

    if not CANONICAL.is_file():
        print(f"Missing canonical skill: {CANONICAL}", file=sys.stderr)
        return 1

    if args.check:
        if not CLAUDE_COPY.is_file():
            print(f"Missing Claude Code skill copy: {CLAUDE_COPY}", file=sys.stderr)
            return 1
        if digest(CANONICAL) != digest(CLAUDE_COPY):
            print("Skill copies differ. Run: python scripts/sync_skills.py", file=sys.stderr)
            return 1
        print("Skill copies are identical.")
        return 0

    CLAUDE_COPY.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(CANONICAL, CLAUDE_COPY)
    print(f"Updated {CLAUDE_COPY.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
