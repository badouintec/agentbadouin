#!/usr/bin/env python3
"""Dependency-free validation for the AGU 2026 workflow starter kit."""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
CANONICAL_SKILL = REPO_ROOT / ".agents" / "skills" / "workflow-postmortem" / "SKILL.md"
CLAUDE_SKILL = REPO_ROOT / ".claude" / "skills" / "workflow-postmortem" / "SKILL.md"

REQUIRED_FILES = [
    Path("AGENTS.md"),
    Path("CLAUDE.md"),
    Path("README.md"),
    Path(".gitattributes"),
    Path("docs/reports-repository.md"),
    Path(".agents/skills/workflow-postmortem/SKILL.md"),
    Path(".claude/skills/workflow-postmortem/SKILL.md"),
    Path("scripts/sync_skills.py"),
    Path("scripts/validate.py"),
]

SECRET_PATTERNS = [
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"gho_[A-Za-z0-9]{20,}"),
    re.compile(r"ghs_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
]


class Checker:
    def __init__(self) -> None:
        self.failures: list[str] = []

    def check(self, condition: bool, message: str) -> None:
        if condition:
            print(f"PASS: {message}")
        else:
            print(f"FAIL: {message}")
            self.failures.append(message)

    def contains(self, path: Path, needles: list[str], label: str) -> None:
        text = path.read_text(encoding="utf-8")
        lowered = text.lower()
        for needle in needles:
            self.check(needle.lower() in lowered, f"{label} mentions {needle!r}")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def is_git_ignored(relative: Path) -> bool | None:
    """Return whether a path is ignored, or None if git is unavailable."""
    try:
        result = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "check-ignore", "--quiet", str(relative)],
            capture_output=True,
            text=True,
        )
    except FileNotFoundError:
        return None
    if result.returncode == 0:
        return True
    if result.returncode == 1:
        return False
    return None


def validate() -> int:
    checker = Checker()

    for relative in REQUIRED_FILES:
        path = REPO_ROOT / relative
        checker.check(path.is_file(), f"required file exists: {relative}")

    for relative in REQUIRED_FILES:
        ignored = is_git_ignored(relative)
        if ignored is not None:
            checker.check(not ignored, f"{relative} is not ignored by git")

    checker.check(
        not (REPO_ROOT / "workflow.md").exists(),
        "no pre-populated workflow.md in the starter repository",
    )

    agents = REPO_ROOT / "AGENTS.md"
    if agents.is_file():
        checker.contains(
            agents,
            [
                "workflow.md",
                "workflow-postmortem",
                "earthaccess-agu26/reports",
                "explicit approval",
                "Never merge",
                "Pi",
                "Windows",
            ],
            "AGENTS.md",
        )

    claude = REPO_ROOT / "CLAUDE.md"
    if claude.is_file():
        checker.contains(claude, ["@AGENTS.md", "workflow-postmortem"], "CLAUDE.md")

    readme = REPO_ROOT / "README.md"
    if readme.is_file():
        checker.contains(
            readme,
            [
                "fork",
                "earthaccess-agu26/reports",
                "pull request",
                "approval",
                "workflow-postmortem",
                "Claude Code",
                "Codex",
                "OpenCode",
                "Pi",
                "@workflow-postmortem",
                "/skill:workflow-postmortem",
                "Windows",
                "PowerShell",
            ],
            "README.md",
        )

    docs = REPO_ROOT / "docs" / "reports-repository.md"
    if docs.is_file():
        checker.contains(
            docs,
            ["earthaccess-agu26/reports", "YYYY-MM-DD-<github-username>.md", "pull request"],
            "reports repository documentation",
        )

    if CANONICAL_SKILL.is_file() and CLAUDE_SKILL.is_file():
        checker.check(
            digest(CANONICAL_SKILL) == digest(CLAUDE_SKILL),
            "canonical and Claude Code skill copies are identical",
        )

    if CANONICAL_SKILL.is_file():
        text = CANONICAL_SKILL.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")
        checker.check(text.startswith("---\n"), "skill frontmatter starts with '---'")
        frontmatter = text.split("---", 2)[1] if text.startswith("---\n") else ""
        checker.check(
            "name: workflow-postmortem" in frontmatter,
            "skill frontmatter has the correct name",
        )
        checker.check(
            "description:" in frontmatter and len(frontmatter.split("description:", 1)[1].strip()) > 0,
            "skill frontmatter has a description",
        )
        checker.contains(
            CANONICAL_SKILL,
            [
                "workflow.md",
                "Unknown",
                "explicit approval",
                "Do not merge",
                "participant assessment",
                "PowerShell",
                ".agents/skills",
            ],
            "skill",
        )

    for path in REQUIRED_FILES:
        full_path = REPO_ROOT / path
        if not full_path.is_file() or path.suffix not in {".md", ".py"}:
            continue
        text = full_path.read_text(encoding="utf-8")
        found_secret = any(pattern.search(text) for pattern in SECRET_PATTERNS)
        checker.check(not found_secret, f"no token-like secret in {path}")

    print()
    if checker.failures:
        print(f"{len(checker.failures)} validation check(s) failed.")
        return 1
    print("All validation checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(validate())
