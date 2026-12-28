"""Tests for scripts/install_codex_hooks.py and install_agy_hooks.py profiles."""

from __future__ import annotations

import json
from pathlib import Path
import shlex
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import doctor  # noqa: E402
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


def test_codex_thin_profile_omits_high_tax_sync_hooks_and_pins_checkout(tmp_path: Path):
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
    # Rendered commands must never depend on PLUGIN_ROOT or fallback directory globs.
    assert all("PLUGIN_ROOT" not in c for c in cmds)

    # --check passes for thin and detects drift against full.
    assert install_codex_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "thin", "--check"]) == 0
    assert install_codex_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "full", "--check"]) == 1

    # Adding a user hook AFTER UNITARES groups must NOT cause --check false drift.
    data["hooks"]["Stop"].append(
        {"hooks": [{"type": "command", "command": "/opt/other/run-hook.cmd audit --host codex"}]}
    )
    target.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    assert install_codex_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "thin", "--check"]) == 0


def test_codex_preserves_unrelated_run_hook_and_quotes_metacharacter_paths(tmp_path: Path):
    # Create a mini plugin root whose directory name contains spaces and shell metacharacters.
    tricky_root = tmp_path / "plugin $HOME; echo pwned's"
    (tricky_root / "hooks").mkdir(parents=True)
    (tricky_root / "hooks" / "codex-hooks.json").write_text(
        (ROOT / "hooks" / "codex-hooks.json").read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    real_target = tmp_path / "real-hooks.json"
    link_target = tmp_path / "hooks.json"
    unrelated_cmd = "/opt/other/run-hook.cmd audit --host codex"
    real_target.write_text(
        json.dumps({"hooks": {"Stop": [{"hooks": [{"type": "command", "command": unrelated_cmd}]}]}}),
        encoding="utf-8",
    )
    link_target.symlink_to(real_target)

    # Install full via symlink -> symlink preserved, metacharacter path safely quoted, unrelated hook kept.
    assert install_codex_hooks.main(["--target", str(link_target), "--plugin-root", str(tricky_root), "--profile", "full"]) == 0
    assert link_target.is_symlink()
    full_cmds = _all_commands(json.loads(real_target.read_text(encoding="utf-8")))
    assert unrelated_cmd in full_cmds
    expected_runner = shlex.quote(str((tricky_root.resolve() / "hooks" / "run-hook.cmd")))
    assert any(c.startswith(f"exec {expected_runner} post-activity --host codex") for c in full_cmds)

    # Profile off removes ONLY UNITARES hooks and keeps unrelated /opt/other/run-hook.cmd untouched.
    assert install_codex_hooks.main(["--target", str(link_target), "--plugin-root", str(tricky_root), "--profile", "off"]) == 0
    assert link_target.is_symlink()
    off_cmds = _all_commands(json.loads(real_target.read_text(encoding="utf-8")))
    assert off_cmds == [unrelated_cmd]
    assert install_codex_hooks.main(["--target", str(link_target), "--plugin-root", str(tricky_root), "--profile", "off", "--check"]) == 0


def test_codex_off_check_on_missing_or_empty_and_malformed_rejection(tmp_path: Path, capsys):
    missing = tmp_path / "missing-hooks.json"
    assert install_codex_hooks.main(["--target", str(missing), "--plugin-root", str(ROOT), "--profile", "off", "--check"]) == 0
    assert not missing.exists()

    empty_obj = tmp_path / "empty.json"
    empty_obj.write_text("{}\n", encoding="utf-8")
    assert install_codex_hooks.main(["--target", str(empty_obj), "--plugin-root", str(ROOT), "--profile", "off", "--check"]) == 0

    # Dry-run does not create missing file.
    capsys.readouterr()
    assert install_codex_hooks.main(["--target", str(missing), "--plugin-root", str(ROOT), "--dry-run"]) == 0
    assert not missing.exists()
    assert "hooks" in json.loads(capsys.readouterr().out)

    # Malformed non-object hooks field fails with exit 2 without overwriting file.
    malformed = tmp_path / "bad.json"
    malformed.write_text('{"hooks": ["not-a-dict"]}\n', encoding="utf-8")
    assert install_codex_hooks.main(["--target", str(malformed), "--plugin-root", str(ROOT)]) == 2
    assert malformed.read_text(encoding="utf-8") == '{"hooks": ["not-a-dict"]}\n'


def test_agy_installer_thin_off_lease_guard_and_doctor_compat(tmp_path: Path, monkeypatch):
    target = tmp_path / "agy-hooks.json"
    target.write_text(json.dumps({"custom-group": {"Stop": [{"type": "command", "command": "echo ok"}]}}), encoding="utf-8")

    # UNITARES_FILE_LEASES_REQUIRED=1 must refuse --profile thin and --profile off.
    monkeypatch.setenv("UNITARES_FILE_LEASES_REQUIRED", "1")
    assert install_agy_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "thin"]) == 2
    assert install_agy_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "off"]) == 2
    monkeypatch.delenv("UNITARES_FILE_LEASES_REQUIRED", raising=False)

    # Without required leases, thin installs cleanly and doctor recognizes it as OK.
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

    doc_check = doctor.check_agy_hooks(ROOT, host="agy", target_path=target)
    assert doc_check["status"] == "ok"
    assert doc_check["detail"]["profile"] == "thin"

    # off profile removes only unitares-governance and keeps custom-group.
    assert install_agy_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "off"]) == 0
    off_data = json.loads(target.read_text(encoding="utf-8"))
    assert "unitares-governance" not in off_data
    assert "custom-group" in off_data
    assert install_agy_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "off", "--check"]) == 0
