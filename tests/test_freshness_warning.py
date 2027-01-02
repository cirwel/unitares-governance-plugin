"""Tests for scripts/_freshness_warning.py (issue #704)."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys

REPO_ROOT = Path(__file__).resolve().parent.parent
HELPER = REPO_ROOT / "scripts" / "_freshness_warning.py"
SKILLS_DIR = REPO_ROOT / "skills"

sys.path.insert(0, str(REPO_ROOT / "scripts"))
import _freshness_warning as fw  # noqa: E402


FIXED_NOW = datetime(2027, 1, 2, tzinfo=timezone.utc)


def test_top_level_stale_skill_emits_warning():
    content = (
        "---\n"
        "name: governance-fundamentals\n"
        "description: >\n"
        "  Nested text mentioning last_verified: 2099-01-01 should be ignored.\n"
        'last_verified: "2026-12-01"\n'
        "freshness_days: 21\n"
        "---\n\n"
        "# Body\n"
    )
    msg = fw.format_freshness_warning(content, now=FIXED_NOW)
    assert "32 days ago" in msg
    assert "threshold: 21 days" in msg


def test_top_level_fresh_skill_emits_nothing():
    content = (
        "---\n"
        "name: governance-fundamentals\n"
        'last_verified: "2026-12-30"\n'
        "freshness_days: 21\n"
        "---\n\n"
        "# Body\n"
    )
    assert fw.format_freshness_warning(content, now=FIXED_NOW) == ""


def test_legacy_metadata_block_still_supported():
    content = (
        "---\n"
        "name: legacy-skill\n"
        "metadata:\n"
        '  unitares.last_verified: "2020-01-01"\n'
        "  unitares.freshness_days: 14 # inline comment\n"
        "---\n\n"
        "# Body\n"
    )
    msg = fw.format_freshness_warning(content, now=FIXED_NOW)
    assert "2558 days ago" in msg
    assert "threshold: 14 days" in msg


def test_inline_json_legacy_metadata_from_fetch_skills_renderer():
    content = (
        "---\n"
        "name: legacy-fetched-skill\n"
        'metadata: {"unitares.last_verified": "2020-01-01", "unitares.freshness_days": 14}\n'
        "---\n\n"
        "# Body\n"
    )
    msg = fw.format_freshness_warning(content, now=FIXED_NOW)
    assert "2558 days ago" in msg
    assert "threshold: 14 days" in msg


def test_unquoted_single_quoted_and_crlf_frontmatter():
    content = (
        "---\r\n"
        "name: crlf-skill\r\n"
        "last_verified: '2026-11-01' # verified date\r\n"
        "freshness_days: 30 # days\r\n"
        "---\r\n\r\n"
        "# Body\r\n"
    )
    msg = fw.format_freshness_warning(content, now=FIXED_NOW)
    assert "62 days ago" in msg
    assert "threshold: 30 days" in msg


def test_ignores_indented_keys_outside_metadata_and_malformed_values():
    indented = (
        "---\n"
        "name: trick\n"
        "other:\n"
        '  last_verified: "2020-01-01"\n'
        "  freshness_days: 1\n"
        "---\n"
    )
    assert fw.format_freshness_warning(indented, now=FIXED_NOW) == ""

    malformed = (
        "---\n"
        "last_verified: not-a-date\n"
        "freshness_days: nope\n"
        "---\n"
    )
    assert fw.format_freshness_warning(malformed, now=FIXED_NOW) == ""

    non_positive = (
        "---\n"
        "last_verified: 2020-01-01\n"
        "freshness_days: 0\n"
        "---\n"
    )
    assert fw.format_freshness_warning(non_positive, now=FIXED_NOW) == ""


def test_runs_under_isolated_mode_without_pyyaml():
    skill_path = SKILLS_DIR / "governance-fundamentals" / "SKILL.md"
    raw = skill_path.read_text(encoding="utf-8")
    # Confirm parsing succeeds on the real shipped skill.
    last_verified, freshness_days = fw.parse_freshness_fields(raw)
    assert last_verified is not None
    assert freshness_days is not None

    # Replace last_verified with an old date and run under `-I` (isolated mode).
    stale = raw.replace(f'last_verified: "{last_verified}"', 'last_verified: "2020-01-01"', 1)
    assert 'last_verified: "2020-01-01"' in stale

    interpreters = [sys.executable]
    sys_py = Path("/usr/bin/python3")
    if sys_py.exists() and str(sys_py) != sys.executable:
        interpreters.append(str(sys_py))

    for py in interpreters:
        proc = subprocess.run(
            [py, "-I", str(HELPER), stale],
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0, f"{py} -I failed: {proc.stderr}"
        assert "WARNING: This skill was last verified" in proc.stdout, (
            f"{py} -I emitted no warning: stdout={proc.stdout!r} stderr={proc.stderr!r}"
        )
