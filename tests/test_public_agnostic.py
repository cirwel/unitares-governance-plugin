"""Guard against personal fleet/resident configs or retired Watcher hooks leaking into the public plugin."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SCANNED_DIRS = ("hooks", "scripts", "config", "docs")
SCANNED_FILES = ("README.md", "CODEX_START.md", ".github/dependabot.yml")

# Dev-only guard scripts whose own regexes name forbidden patterns to catch them.
EXEMPT_PATHS = {
    "scripts/dev/lint-changed-files.sh",
}

FORBIDDEN_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("retired Watcher hook/env", re.compile(r"\b(?:UNITARES_WATCHER_\w+|watcher-context|watcher_fanout)\b")),
    ("personal config path", re.compile(r"\.config/cirwel|/Users/cirwel\b|/home/cirwel\b", re.I)),
    ("private fleet repo", re.compile(r"\bfleet[-_]ops\b", re.I)),
    ("personal resident name", re.compile(r"\b(?:lumen|anima-mcp|anima)\b", re.I)),
)


def _iter_shipped_files() -> list[Path]:
    paths: list[Path] = []
    for rel_dir in SCANNED_DIRS:
        base = ROOT / rel_dir
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts:
                rel = p.relative_to(ROOT).as_posix()
                if rel not in EXEMPT_PATHS:
                    paths.append(p)
    for rel_file in SCANNED_FILES:
        p = ROOT / rel_file
        if p.is_file():
            paths.append(p)
    return paths


def test_no_watcher_or_personal_fleet_leaks_in_public_plugin() -> None:
    findings: list[str] = []
    for path in _iter_shipped_files():
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8", errors="ignore")
        for lineno, line in enumerate(text.splitlines(), start=1):
            for label, pattern in FORBIDDEN_PATTERNS:
                if pattern.search(line):
                    findings.append(f"{rel}:{lineno}: {label}: {line.strip()}")
    assert not findings, "Public plugin agnosticism violation(s):\n" + "\n".join(findings)
