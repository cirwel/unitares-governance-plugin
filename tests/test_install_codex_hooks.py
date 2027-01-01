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


@pytest.fixture(autouse=True)
def _isolate_env(monkeypatch):
    monkeypatch.delenv("UNITARES_FILE_LEASES_REQUIRED", raising=False)
    monkeypatch.delenv("CODEX_HOME", raising=False)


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
    (tricky_root / "hooks" / "run-hook.cmd").write_text("#!/bin/sh\n# UNITARES_ORCHESTRATED_OWNER_PID\n", encoding="utf-8")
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
    assert any(
        c.startswith(f"UNITARES_HOOK_MANAGED=1 exec {expected_runner} post-activity --host codex")
        for c in full_cmds
    )

    # Profile off removes ONLY UNITARES hooks and keeps unrelated /opt/other/run-hook.cmd untouched.
    assert install_codex_hooks.main(["--target", str(link_target), "--plugin-root", str(tricky_root), "--profile", "off"]) == 0
    assert link_target.is_symlink()
    off_cmds = _all_commands(json.loads(real_target.read_text(encoding="utf-8")))
    assert off_cmds == [unrelated_cmd]
    assert install_codex_hooks.main(["--target", str(link_target), "--plugin-root", str(tricky_root), "--profile", "off", "--check"]) == 0


def test_codex_does_not_delete_unrelated_plugin_root_placeholder_and_handles_moved_checkout(
    tmp_path: Path,
):
    # Neither checkout path contains "unitares-governance".
    root_a = tmp_path / "src" / "gov-a"
    root_b = tmp_path / "src" / "gov-b"
    manifest_text = (ROOT / "hooks" / "codex-hooks.json").read_text(encoding="utf-8")
    for r in (root_a, root_b):
        (r / "hooks").mkdir(parents=True)
        (r / "hooks" / "run-hook.cmd").write_text("#!/bin/sh\n# UNITARES_ORCHESTRATED_OWNER_PID\n", encoding="utf-8")
        (r / "hooks" / "codex-hooks.json").write_text(manifest_text, encoding="utf-8")

    # An unrelated plugin hook using generic ${PLUGIN_ROOT}, a path merely containing
    # "unitares-governance", an env -u mention, or a workspace-relative ./hooks/run-hook.cmd
    # must NEVER be treated as UNITARES.
    unrelated_placeholder = 'exec "${PLUGIN_ROOT}/hooks/run-hook.cmd" session-start --host codex'
    unrelated_substring = "/opt/unitares-governance-audit/run-hook.cmd post-stop --host codex"
    unrelated_env = "env -u UNITARES_ORCHESTRATED_OWNER_PID /opt/other/run-hook.cmd post-stop --host codex"
    unrelated_relative = "exec ./hooks/run-hook.cmd post-stop --host codex"
    target = tmp_path / "hooks.json"
    target.write_text(
        json.dumps(
            {
                "hooks": {
                    "SessionStart": [
                        {"matcher": "startup", "hooks": [{"type": "command", "command": unrelated_placeholder}]}
                    ],
                    "Stop": [
                        {"hooks": [{"type": "command", "command": unrelated_substring}]},
                        {"hooks": [{"type": "command", "command": unrelated_env}]},
                        {"hooks": [{"type": "command", "command": unrelated_relative}]},
                    ],
                }
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    # Install from root_a, then re-install from root_b (moved checkout): no duplicate Stop handlers!
    assert install_codex_hooks.main(["--target", str(target), "--plugin-root", str(root_a), "--profile", "thin"]) == 0
    assert install_codex_hooks.main(["--target", str(target), "--plugin-root", str(root_b), "--profile", "thin"]) == 0
    data = json.loads(target.read_text(encoding="utf-8"))
    stop_cmds = [h["command"] for g in data["hooks"]["Stop"] for h in g["hooks"]]
    assert stop_cmds[:3] == [unrelated_substring, unrelated_env, unrelated_relative]
    assert len(stop_cmds) == 4
    assert str(root_b.resolve()) in stop_cmds[3]
    assert str(root_a.resolve()) not in stop_cmds[3]
    assert unrelated_placeholder in _all_commands(data)

    # Add a retired UNITARES-marked handler with quoted --host "codex" AND an unmarked legacy
    # entry pointing at a real UNITARES checkout runner (simulating migration from an older checkout):
    # both must be recognized as drift and removed cleanly by --profile off.
    legacy_root = tmp_path / "legacy-checkout"
    (legacy_root / "hooks").mkdir(parents=True)
    legacy_runner = legacy_root / "hooks" / "run-hook.cmd"
    legacy_runner.write_text("#!/bin/sh\n# UNITARES_ORCHESTRATED_OWNER_PID\n", encoding="utf-8")
    data["hooks"]["Stop"].append(
        {
            "hooks": [
                {
                    "type": "command",
                    "command": 'UNITARES_HOOK_MANAGED=1 exec /old/checkout/hooks/run-hook.cmd runtime-start --host "codex"',
                }
            ]
        }
    )
    data["hooks"]["Stop"].append(
        {
            "hooks": [
                {
                    "type": "command",
                    "command": f'exec "{legacy_runner}" post-stop --host codex',
                }
            ]
        }
    )
    target.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    assert install_codex_hooks.main(["--target", str(target), "--plugin-root", str(root_b), "--profile", "thin", "--check"]) == 1

    # Re-installing thin replaces the unmarked legacy checkout entry rather than duplicating it.
    assert install_codex_hooks.main(["--target", str(target), "--plugin-root", str(root_b), "--profile", "thin"]) == 0
    deduped_stop = [h["command"] for g in json.loads(target.read_text(encoding="utf-8"))["hooks"]["Stop"] for h in g["hooks"]]
    assert len(deduped_stop) == 4
    assert str(legacy_runner) not in " ".join(deduped_stop)

    # Profile off from root_b removes root_b entries, keeping all 4 unrelated hooks.
    assert install_codex_hooks.main(["--target", str(target), "--plugin-root", str(root_b), "--profile", "off"]) == 0
    after_off = json.loads(target.read_text(encoding="utf-8"))
    assert _all_commands(after_off) == [
        unrelated_placeholder,
        unrelated_substring,
        unrelated_env,
        unrelated_relative,
    ]
    assert install_codex_hooks.main(["--target", str(target), "--plugin-root", str(root_b), "--profile", "off", "--check"]) == 0


def test_codex_preserves_user_indices_empty_entries_and_warns_on_shift(tmp_path: Path, capsys):
    target = tmp_path / "hooks.json"
    user_group = {"matcher": "^Bash$", "hooks": [{"type": "command", "command": "/usr/local/bin/user-a"}]}
    empty_user_group = {"matcher": "^Read$", "hooks": []}
    target.write_text(
        json.dumps(
            {
                "hooks": {
                    "PostToolUse": [user_group, empty_user_group],
                    "CustomEmptyEvent": [],
                }
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    # Fresh install appends UNITARES after existing user groups -> indices 0 & 1 unchanged.
    assert install_codex_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "thin"]) == 0
    d_thin = json.loads(target.read_text(encoding="utf-8"))
    assert d_thin["hooks"]["PostToolUse"][0] == user_group
    assert d_thin["hooks"]["PostToolUse"][1] == empty_user_group
    assert d_thin["hooks"]["CustomEmptyEvent"] == []

    # Switching thin -> full keeps existing slots in place and appends post-activity; --check passes!
    assert install_codex_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "full"]) == 0
    d_full = json.loads(target.read_text(encoding="utf-8"))
    assert d_full["hooks"]["PostToolUse"][0] == user_group
    assert d_full["hooks"]["PostToolUse"][1] == empty_user_group
    assert install_codex_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "full", "--check"]) == 0

    # If a user adds a group AFTER UNITARES and then removes UNITARES, warn about shifted index.
    trailing_user = {"matcher": "^Grep$", "hooks": [{"type": "command", "command": "/usr/local/bin/user-tail"}]}
    d_full["hooks"]["PostToolUse"].append(trailing_user)
    target.write_text(json.dumps(d_full, indent=2) + "\n", encoding="utf-8")
    capsys.readouterr()
    assert install_codex_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "off"]) == 0
    err = capsys.readouterr().err
    assert "PostToolUse" in err and "/hooks" in err
    d_off = json.loads(target.read_text(encoding="utf-8"))
    assert d_off["hooks"]["PostToolUse"] == [user_group, empty_user_group, trailing_user]
    assert d_off["hooks"]["CustomEmptyEvent"] == []

    # Mixed group with UNITARES handler BEFORE user handler: removing UNITARES shifts
    # handler index 1 -> 0 and must warn on stderr.
    mixed_target = tmp_path / "mixed-hooks.json"
    mixed_target.write_text(
        json.dumps(
            {
                "hooks": {
                    "PreToolUse": [
                        {
                            "matcher": "^apply_patch$",
                            "hooks": [
                                {
                                    "type": "command",
                                    "command": "UNITARES_HOOK_MANAGED=1 exec /old/hooks/run-hook.cmd pre-edit --host codex",
                                },
                                {"type": "command", "command": "/usr/local/bin/user-patch-guard"},
                            ],
                        }
                    ]
                }
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    capsys.readouterr()
    assert install_codex_hooks.main(["--target", str(mixed_target), "--plugin-root", str(ROOT), "--profile", "off"]) == 0
    assert "PreToolUse" in capsys.readouterr().err


def test_codex_required_leases_rejects_manifest_missing_pre_edit(tmp_path: Path, monkeypatch):
    # Empty manifest, missing runner, and wrong-matcher manifest must all be rejected.
    no_runner_root = tmp_path / "no-runner-plugin"
    (no_runner_root / "hooks").mkdir(parents=True)
    (no_runner_root / "hooks" / "codex-hooks.json").write_text(
        (ROOT / "hooks" / "codex-hooks.json").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    empty_root = tmp_path / "empty-plugin"
    (empty_root / "hooks").mkdir(parents=True)
    (empty_root / "hooks" / "run-hook.cmd").write_text("#!/bin/sh\n", encoding="utf-8")
    (empty_root / "hooks" / "codex-hooks.json").write_text('{"hooks": {}}\n', encoding="utf-8")
    wrong_matcher_root = tmp_path / "wrong-matcher-plugin"
    (wrong_matcher_root / "hooks").mkdir(parents=True)
    (wrong_matcher_root / "hooks" / "run-hook.cmd").write_text("#!/bin/sh\n", encoding="utf-8")
    (wrong_matcher_root / "hooks" / "codex-hooks.json").write_text(
        json.dumps(
            {
                "hooks": {
                    "PreToolUse": [
                        {
                            "matcher": "^Read$",
                            "hooks": [
                                {
                                    "type": "command",
                                    "command": 'exec "${PLUGIN_ROOT}/hooks/run-hook.cmd" pre-edit --host codex',
                                }
                            ],
                        }
                    ]
                }
            }
        )
        + "\n",
        encoding="utf-8",
    )
    target = tmp_path / "hooks.json"

    monkeypatch.setenv("UNITARES_FILE_LEASES_REQUIRED", "1")
    for bad_root in (no_runner_root, empty_root, wrong_matcher_root):
        assert install_codex_hooks.main(["--target", str(target), "--plugin-root", str(bad_root), "--profile", "thin"]) == 2
        assert install_codex_hooks.main(["--target", str(target), "--plugin-root", str(bad_root), "--profile", "thin", "--check"]) == 1
    assert not target.exists()

    # Antigravity full profile must also validate runner existence and all 5 edit tools under required leases.
    bad_agy_root = tmp_path / "bad-agy-plugin"
    (bad_agy_root / "hooks").mkdir(parents=True)
    (bad_agy_root / "hooks" / "run-hook.cmd").write_text("#!/bin/sh\n", encoding="utf-8")
    (bad_agy_root / "hooks" / "agy-hooks.json").write_text(
        json.dumps(
            {
                "unitares-governance": {
                    "PreToolUse": [
                        {
                            "matcher": "^(?:edit_file|write_file)$",
                            "hooks": [
                                {
                                    "type": "command",
                                    "command": 'exec "${PLUGIN_ROOT:-.}/hooks/run-hook.cmd" pre-edit --host agy',
                                }
                            ],
                        }
                    ]
                }
            }
        )
        + "\n",
        encoding="utf-8",
    )
    agy_target = tmp_path / "agy-hooks.json"
    assert install_agy_hooks.main(["--target", str(agy_target), "--plugin-root", str(bad_agy_root), "--profile", "full"]) == 2
    assert install_agy_hooks.main(["--target", str(agy_target), "--plugin-root", str(bad_agy_root), "--profile", "full", "--check"]) == 1


def test_codex_home_env_noop_off_and_lease_guard(tmp_path: Path, monkeypatch, capsys):
    custom_home = tmp_path / "custom-codex-home"
    monkeypatch.setenv("CODEX_HOME", str(custom_home))

    # --profile off on missing CODEX_HOME/hooks.json creates neither dir nor file nor lock.
    assert install_codex_hooks.main(["--plugin-root", str(ROOT), "--profile", "off"]) == 0
    assert not custom_home.exists()

    # Seed config.toml with enabled marketplace plugin and a user-only hooks.json.
    custom_home.mkdir(parents=True)
    (custom_home / "config.toml").write_text(
        '[plugins."unitares-governance@unitares-governance"]\nenabled = true\n',
        encoding="utf-8",
    )
    raw_user = '{\n  "hooks": { "Stop": [ { "hooks": [ { "type": "command", "command": "echo hi" } ] } ] }\n}\n'
    hooks_file = custom_home / "hooks.json"
    hooks_file.write_text(raw_user, encoding="utf-8")

    # --profile off with no UNITARES hooks leaves existing formatting untouched.
    assert install_codex_hooks.main(["--plugin-root", str(ROOT), "--profile", "off"]) == 0
    assert hooks_file.read_text(encoding="utf-8") == raw_user

    # An enabled marketplace plugin can coexist with user hooks. Older packages
    # may still register hooks, so point users to the actual source in /hooks.
    capsys.readouterr()
    assert install_codex_hooks.main(["--plugin-root", str(ROOT), "--profile", "thin"]) == 0
    err = capsys.readouterr().err
    assert str(custom_home / "config.toml") in err
    assert "older" in err and "/hooks" in err
    assert "disable the plugin" not in err
    assert install_codex_hooks.main(["--plugin-root", str(ROOT), "--profile", "off"]) == 0
    err = capsys.readouterr().err
    assert "older" in err and "/hooks" in err
    assert "still ships its own plugin hooks" not in err

    # With UNITARES_FILE_LEASES_REQUIRED=1, Codex thin still succeeds (keeps pre-edit),
    # while --profile off refuses unless --force is given.
    monkeypatch.setenv("UNITARES_FILE_LEASES_REQUIRED", "1")
    assert install_codex_hooks.main(["--plugin-root", str(ROOT), "--profile", "thin"]) == 0
    assert install_codex_hooks.main(["--plugin-root", str(ROOT), "--profile", "off"]) == 2
    assert install_codex_hooks.main(["--plugin-root", str(ROOT), "--profile", "off", "--force"]) == 0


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

    # UNITARES_FILE_LEASES_REQUIRED=1 must refuse --profile thin and --profile off (unless --force for off).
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

    # Drifted thin install should recommend --profile thin when leases are optional,
    # and FAIL when UNITARES_FILE_LEASES_REQUIRED=1.
    drifted = json.loads(target.read_text(encoding="utf-8"))
    drifted["unitares-governance"]["Stop"][0]["command"] += " --stale"
    drifted_target = tmp_path / "drifted-agy-hooks.json"
    drifted_target.write_text(json.dumps(drifted, indent=2) + "\n", encoding="utf-8")
    doc_drifted = doctor.check_agy_hooks(ROOT, host="agy", target_path=drifted_target)
    assert doc_drifted["status"] == "warn"
    assert "--profile thin" in doc_drifted["fix"]

    monkeypatch.setenv("UNITARES_FILE_LEASES_REQUIRED", "1")
    doc_drifted_req = doctor.check_agy_hooks(ROOT, host="agy", target_path=drifted_target)
    assert doc_drifted_req["status"] == "fail"
    monkeypatch.delenv("UNITARES_FILE_LEASES_REQUIRED", raising=False)

    # Malformed unitares-governance shapes (including overflow regex) must never crash doctor.
    for payload in (
        {"unitares-governance": []},
        {"unitares-governance": {"PreToolUse": 123}},
        {"unitares-governance": {"PreToolUse": [{"matcher": ".*", "hooks": True}]}},
        {"unitares-governance": {"PreToolUse": [{"matcher": "a{99999999999}", "hooks": []}]}},
    ):
        bad_file = tmp_path / "malformed-agy.json"
        bad_file.write_text(json.dumps(payload), encoding="utf-8")
        res = doctor.check_agy_hooks(ROOT, host="agy", target_path=bad_file)
        assert res["status"] in ("fail", "warn")

    # If UNITARES_FILE_LEASES_REQUIRED=1 is later enabled on an existing thin install,
    # both --check and doctor must fail.
    monkeypatch.setenv("UNITARES_FILE_LEASES_REQUIRED", "1")
    assert install_agy_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "thin", "--check"]) == 1
    doc_check_req = doctor.check_agy_hooks(ROOT, host="agy", target_path=target)
    assert doc_check_req["status"] == "fail"
    # --profile off --force still allows explicit uninstall.
    assert install_agy_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "off", "--force"]) == 0
    monkeypatch.delenv("UNITARES_FILE_LEASES_REQUIRED", raising=False)

    off_data = json.loads(target.read_text(encoding="utf-8"))
    assert "unitares-governance" not in off_data
    assert "custom-group" in off_data
    assert install_agy_hooks.main(["--target", str(target), "--plugin-root", str(ROOT), "--profile", "off", "--check"]) == 0

    # --profile off on missing target does not create dir or file.
    missing_agy = tmp_path / "missing-agy-dir" / "hooks.json"
    assert install_agy_hooks.main(["--target", str(missing_agy), "--plugin-root", str(ROOT), "--profile", "off"]) == 0
    assert not missing_agy.parent.exists()


def test_codex_cleans_up_retired_watcher_context_while_preserving_unrelated_hooks(tmp_path: Path):
    """Regression test: unmarked legacy watcher-context hooks must be detected and removed."""
    legacy_root = tmp_path / "legacy-plugin"
    (legacy_root / "hooks").mkdir(parents=True)
    legacy_runner = legacy_root / "hooks" / "run-hook.cmd"
    legacy_runner.write_text("#!/bin/sh\n# UNITARES_ORCHESTRATED_OWNER_PID\n", encoding="utf-8")

    current_runner = (ROOT / "hooks" / "run-hook.cmd").resolve()
    unrelated_user_prompt = "/usr/local/bin/my-prompt-hook --host codex"
    unrelated_session = 'exec "/opt/third-party/hooks/run-hook.cmd" watcher-context --host codex'

    pinned_current_watcher = (
        f"exec {shlex.quote(str(current_runner))} watcher-context --event user-prompt-submit --host codex"
    )
    pinned_legacy_watcher = (
        f"exec {shlex.quote(str(legacy_runner))} watcher-context --event session-start --host codex"
    )
    template_legacy_watcher = (
        '_unitares_runner="${PLUGIN_ROOT}/hooks/run-hook.cmd"; '
        'if [ ! -f "$_unitares_runner" ]; then '
        'for _unitares_candidate in "${PLUGIN_ROOT%/*}"/*/hooks/run-hook.cmd; do '
        '[ -f "$_unitares_candidate" ] && _unitares_runner="$_unitares_candidate"; '
        'done; fi; '
        '"$_unitares_runner" watcher-context --event user-prompt-submit --host codex'
    )
    pinned_win_watcher = (
        f'"{ROOT.resolve()}\\hooks\\run-hook.cmd" watcher-context --event session-start --host codex'
    )

    seed = {
        "hooks": {
            "SessionStart": [
                {
                    "matcher": "startup",
                    "hooks": [
                        {"type": "command", "command": unrelated_session},
                        {"type": "command", "command": pinned_legacy_watcher},
                        {"type": "command", "commandWindows": pinned_win_watcher},
                    ],
                }
            ],
            "UserPromptSubmit": [
                {
                    "hooks": [
                        {"type": "command", "command": pinned_current_watcher},
                        {"type": "command", "command": unrelated_user_prompt},
                        {"type": "command", "command": template_legacy_watcher},
                    ]
                }
            ],
        }
    }

    # 1. --profile off --check must detect retired watcher-context hooks (exit 1),
    # and --profile off must strip all of them while preserving unrelated user hooks.
    off_target = tmp_path / "hooks-off.json"
    off_target.write_text(json.dumps(seed, indent=2) + "\n", encoding="utf-8")

    extracted = install_codex_hooks.extract_unitares_codex_hooks(seed, plugin_root=ROOT)
    assert "SessionStart" in extracted and "UserPromptSubmit" in extracted
    assert install_codex_hooks.main(
        ["--target", str(off_target), "--plugin-root", str(ROOT), "--profile", "off", "--check"]
    ) == 1

    assert install_codex_hooks.main(
        ["--target", str(off_target), "--plugin-root", str(ROOT), "--profile", "off"]
    ) == 0
    after_off = json.loads(off_target.read_text(encoding="utf-8"))
    assert _all_commands(after_off) == [unrelated_session, unrelated_user_prompt]
    assert not any(
        "watcher-context" in str(h.get("commandWindows", ""))
        for groups in after_off["hooks"].values()
        for g in groups
        for h in g.get("hooks", [])
    )
    assert install_codex_hooks.main(
        ["--target", str(off_target), "--plugin-root", str(ROOT), "--profile", "off", "--check"]
    ) == 0

    # 2. Upgrading directly to --profile thin or --profile full also removes retired
    # watcher-context invocations and preserves unrelated hooks intact.
    for profile in ("thin", "full"):
        up_target = tmp_path / f"hooks-{profile}.json"
        up_target.write_text(json.dumps(seed, indent=2) + "\n", encoding="utf-8")
        assert install_codex_hooks.main(
            ["--target", str(up_target), "--plugin-root", str(ROOT), "--profile", profile]
        ) == 0
        upgraded = json.loads(up_target.read_text(encoding="utf-8"))
        cmds = _all_commands(upgraded)
        assert unrelated_session in cmds
        assert unrelated_user_prompt in cmds
        assert not any(
            "watcher-context" in c and c != unrelated_session for c in cmds
        )
        assert install_codex_hooks.main(
            ["--target", str(up_target), "--plugin-root", str(ROOT), "--profile", profile, "--check"]
        ) == 0

