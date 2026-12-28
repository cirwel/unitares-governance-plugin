"""Tests for scripts/install_codex_hooks.py and install_agy_hooks.py profiles."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import install_agy_hooks  # noqa: E402
import install_codex_hooks  # noqa: E402


def _all_commands(doc: dict) -> list[str]:
    cmds: list[str] = []
    for groups in (doc.get("hooks") or {}).values():
        if not isinstance(groups, list):
            continue
        for group in groups:
            if not isinstance(group, dict):
                continue
            for handler in group.get("hooks") or []:
                if isinstance(handler, dict) and isinstance(handler.get("command"), str):
                    cmds.append(handler["command"])
    return cmds


def test_codex_thin_profile_omits_high_tax_sync_hooks_and_keeps_continuity(tmp_path: Path):
    target = tmp_path / "hooks.json"
    existing = {
        "hooks": {
            "PreToolUse": [
                {
                    "matcher": "^Bash$",
                    "hooks": [{"type": "command", "command": "/usr/local/bin/custom-user-guard"}],
                }
            ]
        }
    }
    target.write_text(json.dumps(existing, indent=2) + "\n", encoding="utf-8")

    rc = install_codex_hooks.main(["--target", str(target), "--plugin-root", str(ROOT)])
    assert rc == 0

    data = json.loads(target.read_text(encoding="utf-8"))
    cmds = _all_commands(data)
    assert "/usr/local/bin/custom-user-guard" in cmds
    assert any("session-start --host codex" in c for c in cmds)
    assert any("pre-governance-call --host codex" in c for c in cmds)
    assert any("post-stop --host codex" in c for c in cmds)
    assert any("post-identity --host codex" in c for c in cmds)
    assert any("post-checkin --host codex" in c for c in cmds)
    assert not any("post-activity --host codex" in c for c in cmds)
    assert not any("watcher-context" in c for c in cmds)
    assert "UserPromptSubmit" not in data["hooks"]
    assert all("${PLUGIN_ROOT}" not in c for c in cmds)

    # --check passes for thin and detects drift against full.
    assert install_codex_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "thin", "--check"]) == 0
    assert install_codex_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "full", "--check"]) == 1


def test_codex_full_and_off_profiles_preserve_unrelated_user_hooks_and_symlinks(tmp_path: Path):
    real_target = tmp_path / "real-hooks.json"
    link_target = tmp_path / "hooks.json"
    real_target.write_text(
        json.dumps({"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo keep-me"}]}]}}),
        encoding="utf-8",
    )
    link_target.symlink_to(real_target)

    # Install full via symlink -> symlink preserved, includes post-activity & watcher-context.
    assert install_codex_hooks.main(["--target", str(link_target), "--plugin-root", str(ROOT), "--profile", "full"]) == 0
    assert link_target.is_symlink()
    full_cmds = _all_commands(json.loads(real_target.read_text(encoding="utf-8")))
    assert "echo keep-me" in full_cmds
    assert any("post-activity --host codex" in c for c in full_cmds)
    assert any("watcher-context --event user-prompt-submit --host codex" in c for c in full_cmds)

    # Profile off removes all UNITARES hooks while keeping user's Stop hook intact.
    assert install_codex_hooks.main(["--target", str(link_target), "--plugin-root", str(ROOT), "--profile", "off"]) == 0
    assert link_target.is_symlink()
    off_data = json.loads(real_target.read_text(encoding="utf-8"))
    off_cmds = _all_commands(off_data)
    assert off_cmds == ["echo keep-me"]
    assert install_codex_hooks.main(["--target", str(link_target), "--plugin-root", str(ROOT), "--profile", "off", "--check"]) == 0


def test_codex_dry_run_does_not_write_target(tmp_path: Path, capsys):
    target = tmp_path / "missing-hooks.json"
    rc = install_codex_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--dry-run"])
    assert rc == 0
    assert not target.exists()
    out = json.loads(capsys.readouterr().out)
    assert "hooks" in out


def test_agy_installer_thin_and_off_profiles(tmp_path: Path):
    target = tmp_path / "agy-hooks.json"
    target.write_text(json.dumps({"custom-group": {"Stop": [{"type": "command", "command": "echo ok"}]}}), encoding="utf-8")

    # thin profile drops pre-edit and post-edit-release while preserving SessionStart/PreInvocation/pre-governance-call/Stop.
    assert install_agy_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "thin"]) == 0
    data = json.loads(target.read_text(encoding="utf-8"))
    assert "custom-group" in data
    ug = data["unitares-governance"]
    assert "SessionStart" in ug and "PreInvocation" in ug and "Stop" in ug
    assert "PostToolUse" not in ug
    pre_cmds = [h["command"] for g in ug["PreToolUse"] for h in g["hooks"]]
    assert any("pre-governance-call --host agy" in c for c in pre_cmds)
    assert not any("pre-edit" in c for c in pre_cmds)
    assert install_agy_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "thin", "--check"]) == 0
    assert install_agy_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "full", "--check"]) == 1

    # off profile removes only unitares-governance and keeps custom-group.
    assert install_agy_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "off"]) == 0
    off_data = json.loads(target.read_text(encoding="utf-8"))
    assert "unitares-governance" not in off_data
    assert "custom-group" in off_data
    assert install_agy_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "off", "--check"]) == 0
