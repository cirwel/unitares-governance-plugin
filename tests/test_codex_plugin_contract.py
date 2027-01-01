from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

import pytest


ROOT = Path(__file__).resolve().parents[1]


def _load(relative: str) -> dict:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def _handlers(config: dict):
    for event, groups in config["hooks"].items():
        for group in groups:
            for handler in group["hooks"]:
                yield event, group, handler


def _invokes(handler: dict, script: str, *, host: str | None = None) -> bool:
    suffix = f" {script}"
    if host:
        suffix += f" --host {host}"
    return handler["command"].endswith(suffix)


def test_codex_marketplace_loads_mcp_and_skills_without_hooks():
    manifest = _load(".codex-plugin/plugin.json")

    assert manifest["mcpServers"] == "./.codex-mcp.json"
    assert (ROOT / manifest["mcpServers"]).is_file()
    assert manifest["skills"] == "./skills/"
    assert (ROOT / manifest["skills"] / "governance-lifecycle/SKILL.md").is_file()
    assert "hooks" not in manifest
    # Codex also discovers this file when the manifest omits hooks.
    assert not (ROOT / "hooks/hooks.json").exists()
    assert (ROOT / "hooks/codex-hooks.json").is_file()  # explicit user install


# Codex turns commands/*.md into `source-command-<name>` skills at install
# time, and silently skips one whose generated SKILL.md is too large.
# `cirwel plugin-rollout` refuses a package unless these three migrate.
# Measured with codex-cli 0.171.0 preflights on padded copies of diagnose.md
# (2026-11-23): source 3,750 and 3,800 bytes migrated (generated 3,912 and
# 3,962); 3,850, 3,900 and 4,042 did not. The generated skill repeats the
# command name, so the budget charges each name 3 bytes per character over
# "diagnose". Raise CODEX_VERIFIED_DIAGNOSE_BYTES only after a preflight on an
# exported snapshot shows the larger size migrating.
CODEX_MIGRATED_COMMANDS = ("diagnose", "dialectic", "dialectic-respond")
CODEX_VERIFIED_DIAGNOSE_BYTES = 3800


def _codex_command_budget(name: str) -> int:
    return CODEX_VERIFIED_DIAGNOSE_BYTES - 3 * max(0, len(name) - len("diagnose"))


def test_codex_migrated_commands_stay_within_verified_size():
    for name in CODEX_MIGRATED_COMMANDS:
        raw = (ROOT / "commands" / f"{name}.md").read_bytes()
        # The measured budget assumes the usual frontmatter, which Codex copies
        # into the generated skill; a missing or reshaped description changes it.
        assert raw.startswith(b'---\ndescription: "'), f"commands/{name}.md frontmatter changed"
        assert b"\r" not in raw, f"commands/{name}.md must be LF only; .gitattributes pins it"
        budget = _codex_command_budget(name)
        assert len(raw) <= budget, (
            f"commands/{name}.md is {len(raw)} bytes, over its {budget}-byte budget "
            f"(measured for diagnose at {CODEX_VERIFIED_DIAGNOSE_BYTES}, adjusted for "
            "name length). Shorten it, or re-verify with a cirwel plugin-rollout "
            "preflight and raise the budget."
        )


def test_command_files_are_pinned_to_lf():
    attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8").splitlines()
    assert "commands/*.md text eol=lf" in attributes


def test_claude_marketplace_loads_tools_and_skills_without_hooks():
    manifest = _load(".claude-plugin/plugin.json")
    marketplace = _load(".claude-plugin/marketplace.json")
    entry = next(p for p in marketplace["plugins"] if p["name"] == manifest["name"])
    assert entry["source"] == "./"
    assert "hooks" not in manifest and "hooks" not in entry
    assert not (ROOT / "hooks/hooks.json").exists()
    assert (ROOT / "hooks/claude-hooks.json").is_file()
    assert (ROOT / "skills/governance-lifecycle/SKILL.md").is_file()
    assert "unitares" in _load(".mcp.json")["mcpServers"]
    for item in (manifest, marketplace, entry):
        assert "auto-checkin" not in item["description"]


def test_codex_mcp_file_uses_concrete_supported_transport():
    config = _load(".codex-mcp.json")

    assert set(config) == {"unitares"}
    server = config["unitares"]
    assert server["type"] == "http"
    assert server["url"] == "http://localhost:8767/mcp/"
    assert "${" not in server["url"]
    assert "bearer_token_env_var" not in server
    assert server["startup_timeout_sec"] == 10
    # Covers the server's longest default tool budgets (consult and
    # delegate_inference, 480 s each); Codex's 60 s default abandoned them.
    assert server["tool_timeout_sec"] == 600


def test_defaults_preserve_explicit_operator_environment():
    defaults = ROOT / "config" / "defaults.env"
    env = {
        **os.environ,
        "UNITARES_SERVER_URL": "https://governance.example.test",
        "UNITARES_CHECKINS": "off",
        "UNITARES_AUTO_CHECKIN_ENABLED": "0",
        "UNITARES_CODEX_LIVENESS": "off",
        "UNITARES_CODEX_HOST_HEARTBEATS": "on",
        "UNITARES_CODEX_RUNTIME_IDLE_EXIT_S": "7200",
        "UNITARES_FILE_LEASES_ENABLED": "0",
        "UNITARES_FILE_LEASES_REQUIRED": "1",
        "LEASE_PLANE_BASE_URL": "https://leases.example.test",
    }
    env.pop("UNITARES_FILE_LEASE_TTL_S", None)
    env.pop("UNITARES_AUTO_CHECKIN_CLAIM_TTL_S", None)
    env.pop("UNITARES_CODEX_ACTIVITY_LOCK_TIMEOUT_S", None)
    script = r"""
source "$1"
"$2" -c 'import json, os; print(json.dumps([
    os.environ["UNITARES_SERVER_URL"],
    os.environ["UNITARES_CHECKINS"],
    os.environ["UNITARES_AUTO_CHECKIN_ENABLED"],
    os.environ["UNITARES_CODEX_LIVENESS"],
    os.environ["UNITARES_CODEX_HOST_HEARTBEATS"],
    os.environ["UNITARES_CODEX_RUNTIME_IDLE_EXIT_S"],
    os.environ["UNITARES_CODEX_ACTIVITY_LOCK_TIMEOUT_S"],
    os.environ["UNITARES_FILE_LEASES_ENABLED"],
    os.environ["UNITARES_FILE_LEASES_REQUIRED"],
    os.environ["UNITARES_FILE_LEASE_TTL_S"],
    os.environ["UNITARES_AUTO_CHECKIN_CLAIM_TTL_S"],
    os.environ["LEASE_PLANE_BASE_URL"],
]))'
"""

    result = subprocess.run(
        ["bash", "-c", script, "bash", str(defaults), sys.executable],
        env=env,
        text=True,
        capture_output=True,
        timeout=5,
        check=True,
    )

    assert json.loads(result.stdout) == [
        "https://governance.example.test",
        "off",
        "0",
        "off",
        "on",
        "7200",
        "1.0",
        "0",
        "1",
        "30",
        "30",
        "https://leases.example.test",
    ]


def test_codex_host_evidence_defaults_are_conservative():
    defaults = ROOT / "config" / "defaults.env"
    env = {
        key: value
        for key, value in os.environ.items()
        if key
        not in {
            "UNITARES_CODEX_HOST_HEARTBEATS",
            "UNITARES_CODEX_RUNTIME_IDLE_EXIT_S",
        }
    }
    script = r"""
source "$1"
"$2" -c 'import json, os; print(json.dumps([
    os.environ["UNITARES_CODEX_HOST_HEARTBEATS"],
    os.environ["UNITARES_CODEX_RUNTIME_IDLE_EXIT_S"],
]))'
"""

    result = subprocess.run(
        ["bash", "-c", script, "bash", str(defaults), sys.executable],
        env=env,
        text=True,
        capture_output=True,
        timeout=5,
        check=True,
    )

    assert json.loads(result.stdout) == ["off", "3600"]


def test_codex_hooks_are_synchronous_and_cover_continuity_path():
    config = _load("hooks/codex-hooks.json")

    assert {
        "PreToolUse",
        "PostToolUse",
        "SessionStart",
        "SessionEnd",
        "Stop",
    } <= set(
        config["hooks"]
    )
    handlers = list(_handlers(config))
    assert handlers
    assert all("async" not in handler for _event, _group, handler in handlers)
    assert all(
        "${PLUGIN_ROOT}" in handler["command"] for _event, _group, handler in handlers
    )
    assert all(
        "${PLUGIN_ROOT%/*}" in handler["command"]
        for _event, _group, handler in handlers
    )
    assert all("commandWindows" in handler for _event, _group, handler in handlers)

    assert any(
        _invokes(handler, "post-stop", host="codex") for _, _, handler in handlers
    )
    assert any(
        _invokes(handler, "session-start", host="codex") for _, _, handler in handlers
    )
    assert not any(
        "watcher-context" in handler["command"] for _event, _, handler in handlers
    )
    assert not (ROOT / "hooks" / "watcher-context").exists()
    assert not (ROOT / "scripts" / "watcher_fanout.py").exists()
    assert not any(
        event == "SessionStart" and _invokes(handler, "runtime-start", host="codex")
        for event, _, handler in handlers
    )
    # Activity observations now start the bounded worker after completed tools.
    # Keeping the former SessionStart entrypoint executable in hooks/ makes it
    # look live even though no host dispatches it.
    assert not (ROOT / "hooks" / "runtime-start").exists()
    assert any(
        _invokes(handler, "session-end", host="codex") for _, _, handler in handlers
    )
    assert any(
        _invokes(handler, "post-identity", host="codex") for _, _, handler in handlers
    )
    assert any(
        _invokes(handler, "post-checkin", host="codex") for _, _, handler in handlers
    )
    assert any(
        _invokes(handler, "pre-governance-call", host="codex")
        for _, _, handler in handlers
    )

    edit_matchers = [
        group["matcher"]
        for event, group, handler in handlers
        if event == "PreToolUse" and _invokes(handler, "pre-edit", host="codex")
    ]
    assert any(re.fullmatch(matcher, "apply_patch") for matcher in edit_matchers)
    assert all(not re.fullmatch(matcher, "MultiEdit") for matcher in edit_matchers)

    edit_handlers = [
        handler
        for event, _group, handler in handlers
        if event == "PostToolUse" and _invokes(handler, "post-edit", host="codex")
    ]
    assert len(edit_handlers) == 1
    assert edit_handlers[0]["timeout"] <= 6

    edit_release_handlers = [
        handler
        for event, _group, handler in handlers
        if event == "PostToolUse"
        and _invokes(handler, "post-edit-release", host="codex")
    ]
    assert len(edit_release_handlers) == 1
    assert edit_release_handlers[0]["timeout"] <= 6
    assert "release-edit" not in (ROOT / "hooks" / "post-edit").read_text(
        encoding="utf-8"
    )

    activity_handlers = [
        (group, handler)
        for event, group, handler in handlers
        if event == "PostToolUse" and _invokes(handler, "post-activity", host="codex")
    ]
    assert len(activity_handlers) == 1
    activity_group, activity_handler = activity_handlers[0]
    assert re.fullmatch(activity_group["matcher"], "functions.exec")
    assert re.fullmatch(
        activity_group["matcher"],
        "mcp__unitares_governance__start_session",
    )
    assert activity_handler["timeout"] <= 4
    assert config["hooks"]["SessionEnd"][0]["matcher"] == "other"

    stop_handler = next(
        handler
        for handler in config["hooks"]["Stop"][0]["hooks"]
        if _invokes(handler, "post-stop", host="codex")
    )
    hook_text = (ROOT / "hooks" / "post-stop").read_text(encoding="utf-8")
    onboard_match = re.search(
        r'^CODEX_ONBOARD_TIMEOUT_CAP="(\d+)"$', hook_text, re.MULTILINE
    )
    checkin_match = re.search(
        r'^CODEX_CHECKIN_TIMEOUT_CAP="(\d+)"$', hook_text, re.MULTILINE
    )
    assert onboard_match and checkin_match
    assert 'TOOL_OUTCOMES_LOCK_TIMEOUT="$(_timeout_at_most "${TOOL_OUTCOMES_LOCK_TIMEOUT}" "0.5")"' in hook_text
    assert 'python3 -I "${PLUGIN_ROOT}/scripts/run_test_outcomes.py"' in hook_text
    import ast
    import hashlib
    import socket
    import tempfile
    import threading

    sys.path.insert(0, str(ROOT / "scripts"))
    import continuity_probe
    import stop_hook_event
    import test_outcomes

    launcher_tree = ast.parse(
        (ROOT / "scripts" / "run_test_outcomes.py").read_text(encoding="utf-8")
    )
    launcher_budgets = [
        float(node.value.value)
        for node in launcher_tree.body
        if isinstance(node, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "_TOTAL_BUDGET_S" for t in node.targets)
        and isinstance(node.value, ast.Constant)
        and isinstance(node.value.value, (int, float))
    ]
    assert launcher_budgets == [float(test_outcomes.TOTAL_HELPER_BUDGET_S)]
    assert 0 < test_outcomes.COOPERATIVE_DEADLINE_S < test_outcomes.TOTAL_HELPER_BUDGET_S

    tool_tree = ast.parse((ROOT / "scripts" / "tool_outcomes.py").read_text(encoding="utf-8"))
    codex_tool_http_timeouts = [
        float(node.value.body.value)
        for node in ast.walk(tool_tree)
        if isinstance(node, ast.keyword)
        and node.arg == "timeout"
        and isinstance(node.value, ast.IfExp)
        and isinstance(node.value.body, ast.Constant)
        and isinstance(node.value.body.value, (int, float))
    ]
    assert len(codex_tool_http_timeouts) == 1
    tool_http_budget_s = codex_tool_http_timeouts[0]

    p = subprocess.run(
        [
            "bash",
            "-c",
            'source config/defaults.env; UNITARES_CODEX_ACTIVITY_LOCK_TIMEOUT_S=4.0; '
            'eval "$(sed -n \'/_timeout_at_most()/,/^}/p\' hooks/post-stop)"; '
            '_timeout_at_most "${UNITARES_CODEX_ACTIVITY_LOCK_TIMEOUT_S}" "0.5"',
        ],
        cwd=str(ROOT),
        text=True,
        capture_output=True,
        check=True,
    )
    lk = float(p.stdout.strip())
    assert lk <= 0.5
    total_stop_budget = (
        int(onboard_match.group(1))
        + int(checkin_match.group(1))
        + float(continuity_probe.WALL_CLOCK_LIMIT_S)
        + (tool_http_budget_s + lk)
        + float(test_outcomes.TOTAL_HELPER_BUDGET_S)
    )
    assert total_stop_budget <= stop_handler["timeout"] - 4
    agy_config = _load("hooks/agy-hooks.json")
    agy_stop_handler = next(
        handler
        for handler in agy_config["unitares-governance"]["Stop"]
        if "post-stop" in handler.get("command", "")
    )
    assert (
        int(onboard_match.group(1))
        + int(checkin_match.group(1))
        + float(continuity_probe.WALL_CLOCK_LIMIT_S)
        + float(test_outcomes.TOTAL_HELPER_BUDGET_S)
        <= agy_stop_handler["timeout"] - 4
    )

    # End-to-end wall-clock bound across real transcript scan + hanging HTTP POST,
    # plus distinct cmd_clear diagnostics for Antigravity pretool vs outcome cursor locks.
    with tempfile.TemporaryDirectory() as td:
        thome = Path(td) / "home"
        thome.mkdir(mode=0o700)
        tws = thome / "ws"
        tws.mkdir(mode=0o700)
        slot_id = "019a0000-1111-7222-8333-444444444444"
        agent_u = "11111111-1111-4111-8111-111111111111"
        agent_c = "agent-11111111-111"
        hcache = thome / ".unitares"
        hcache.mkdir(mode=0o700)
        (hcache / f"session-{slot_id}.json").write_text(
            json.dumps(
                {
                    "uuid": agent_u,
                    "client_session_id": agent_c,
                    "slot": slot_id,
                    "host_session_id": slot_id,
                    "bound_at": "2026-12-28T00:00:00Z",
                    "schema_version": 2,
                }
            ),
            encoding="utf-8",
        )
        (hcache / f"session-{slot_id}.json").chmod(0o600)
        tx_dir = thome / ".codex" / "sessions" / "2026" / "12" / "28"
        tx_dir.mkdir(parents=True, mode=0o700)
        tx_file = tx_dir / f"rollout-2026-12-28T00-00-01-{slot_id}.jsonl"
        tx_file.write_text(
            "\n".join(
                [
                    json.dumps(
                        {
                            "timestamp": "2026-12-28T00:00:01Z",
                            "type": "session_meta",
                            "payload": {"id": slot_id, "cwd": str(ROOT)},
                        }
                    ),
                    json.dumps(
                        {
                            "timestamp": "2026-12-28T00:00:01Z",
                            "type": "event_msg",
                            "payload": {"type": "task_started"},
                        }
                    ),
                    json.dumps(
                        {
                            "timestamp": "2026-12-28T00:00:02Z",
                            "type": "event_msg",
                            "payload": {
                                "type": "item_completed",
                                "thread_id": slot_id,
                                "item": {
                                    "id": "call-1",
                                    "type": "CommandExecution",
                                    "status": "completed",
                                    "command": "pytest -q",
                                    "cwd": str(ROOT),
                                    "exit_code": 0,
                                    "aggregated_output": "1 passed in 0.01s\n",
                                },
                            },
                        }
                    ),
                ]
            )
            + "\n",
            encoding="utf-8",
        )
        tx_file.chmod(0o600)
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.bind(("127.0.0.1", 0))
        srv.listen(2)
        port = srv.getsockname()[1]
        accepted = threading.Event()
        release = threading.Event()

        def _hang_peer() -> None:
            try:
                conn, _ = srv.accept()
                accepted.set()
                release.wait(timeout=5.0)
                conn.close()
            except OSError:
                pass

        th = threading.Thread(target=_hang_peer, daemon=True)
        th.start()
        try:
            t0 = time.monotonic()
            lp = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    str(ROOT / "scripts" / "run_test_outcomes.py"),
                    "--host",
                    "codex",
                    "--uuid",
                    agent_u,
                    f"--client-session-id={agent_c}",
                    f"--slot={slot_id}",
                    "--server-url",
                    f"http://127.0.0.1:{port}",
                ],
                input=json.dumps(
                    {"session_id": slot_id, "cwd": str(ROOT), "transcript_path": str(tx_file)}
                ),
                env={
                    "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                    "HOME": str(thome),
                    "UNITARES_OUTCOME_TOKEN": "tok-budget-test",
                },
                text=True,
                capture_output=True,
                timeout=5,
                check=True,
            )
            elapsed = time.monotonic() - t0
            assert accepted.is_set(), f"helper never reached POST: {lp.stdout!r} {lp.stderr!r}"
            assert elapsed < float(test_outcomes.TOTAL_HELPER_BUDGET_S) + 1.0
        finally:
            release.set()
            srv.close()

        # Verify distinct error messages when Antigravity pretool lock vs outcome cursor lock is held
        inj_dir = hcache / "agy-pretool-inject"
        inj_dir.mkdir(mode=0o700, exist_ok=True)
        inj_dig = hashlib.sha256(slot_id.encode("utf-8")).hexdigest()[:16]
        inj_p = inj_dir / f"inj-{slot_id}-{inj_dig}.json"
        inj_p.write_text("{}", encoding="utf-8")
        held_fd = stop_hook_event._open_agy_pretool_lock_fd(inj_p, timeout_s=0.5)
        assert held_fd is not None
        try:
            res_inj = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    str(ROOT / "scripts" / "session_cache.py"),
                    "clear",
                    "session",
                    "--workspace",
                    str(tws),
                    f"--slot={slot_id}",
                ],
                env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(thome)},
                text=True,
                capture_output=True,
                check=False,
            )
            assert res_inj.returncode == 1
            assert "failed to clear Antigravity pretool state" in res_inj.stderr
            assert "outcome cursor" not in res_inj.stderr
        finally:
            stop_hook_event._close_agy_pretool_lock_fd(held_fd)

        # Check private 0700 mode on test-outcomes directory, symlinked default test-outcomes skip,
        # and outcome-cursor lock contention diagnostic ("failed to clear outcome cursor state").
        out_dir = hcache / "test-outcomes"
        if os.name != "nt":
            assert (os.lstat(out_dir).st_mode & 0o777) == 0o700
        (hcache / f"session-{slot_id}.json").write_text(
            json.dumps(
                {
                    "uuid": agent_u,
                    "client_session_id": agent_c,
                    "slot": slot_id,
                    "host_session_id": slot_id,
                    "schema_version": 2,
                }
            ),
            encoding="utf-8",
        )
        cur_p = test_outcomes.cursor_path(thome, slot_id, "codex")
        cur_p.write_text("{}", encoding="utf-8")
        cur_lck = test_outcomes._cursor_state_lock_path(cur_p)
        holder = subprocess.Popen(
            [
                sys.executable,
                "-c",
                "import fcntl, os, sys, time; "
                "fd = os.open(sys.argv[1], os.O_RDWR | os.O_CREAT, 0o600); "
                "fcntl.flock(fd, fcntl.LOCK_EX); "
                "sys.stdout.write('locked\\n'); sys.stdout.flush(); "
                "time.sleep(10)",
                str(cur_lck),
            ],
            stdout=subprocess.PIPE,
            text=True,
        )
        try:
            assert holder.stdout is not None and holder.stdout.readline().strip() == "locked"
            res_cur = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    str(ROOT / "scripts" / "session_cache.py"),
                    "clear",
                    "session",
                    "--workspace",
                    str(ROOT),
                    f"--slot={slot_id}",
                ],
                env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(thome)},
                text=True,
                capture_output=True,
                check=False,
            )
            assert res_cur.returncode == 1
            assert "failed to clear outcome cursor state" in res_cur.stderr
            assert "Antigravity pretool" not in res_cur.stderr
        finally:
            holder.terminate()
            holder.wait(timeout=5)

        # If ~/.unitares/test-outcomes is replaced by a symlink, neither test_outcomes nor clear traverses it,
        # and clearing a slot does not fail with a spurious cursor error.
        import shutil as _shutil

        _shutil.rmtree(out_dir)
        sym_target = Path(td) / "outside-outcomes"
        sym_target.mkdir(mode=0o700)
        os.symlink(sym_target, out_dir)
        (hcache / f"session-{slot_id}.json").write_text(
            json.dumps(
                {
                    "uuid": agent_u,
                    "client_session_id": agent_c,
                    "slot": slot_id,
                    "host_session_id": slot_id,
                    "schema_version": 2,
                }
            ),
            encoding="utf-8",
        )
        res_sym_clear = subprocess.run(
            [
                sys.executable,
                "-I",
                str(ROOT / "scripts" / "session_cache.py"),
                "clear",
                "session",
                "--workspace",
                str(ROOT),
                f"--slot={slot_id}",
            ],
            env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(thome)},
            text=True,
            capture_output=True,
            check=False,
        )
        assert res_sym_clear.returncode == 0
        assert not (hcache / f"session-{slot_id}.json").exists()


def test_windows_hook_wrapper_propagates_exit_codes_and_fails_required_edits_closed():
    wrapper = (ROOT / "hooks" / "run-hook.cmd").read_text(encoding="utf-8")

    assert "setlocal EnableDelayedExpansion" in wrapper
    assert "exit /b !ERRORLEVEL!" in wrapper
    assert "exit /b %ERRORLEVEL%" not in wrapper
    assert "Git Bash is required" in wrapper
    assert "where bash" not in wrapper
    for required in ("1", "true", "on", "yes"):
        assert f'"%UNITARES_FILE_LEASES_REQUIRED%"=="{required}"' in wrapper
    assert '"permissionDecision":"deny"' in wrapper


def test_codex_stop_hook_recovers_after_plugin_cache_rollover(tmp_path: Path):
    config = _load("hooks/codex-hooks.json")
    stop_handler = next(
        handler
        for handler in config["hooks"]["Stop"][0]["hooks"]
        if _invokes(handler, "post-stop", host="codex")
    )

    stale_version = tmp_path / "plugins" / "cache" / "market" / "plugin" / "old"
    current_runner = (
        stale_version.parent / "current" / "hooks" / "run-hook.cmd"
    )
    current_runner.parent.mkdir(parents=True)
    current_runner.write_text(
        '#!/bin/sh\n# UNITARES_ORCHESTRATED_OWNER_PID\nprintf \'%s\\n\' "$*"\n',
        encoding="utf-8",
    )
    current_runner.chmod(0o755)

    result = subprocess.run(
        ["/bin/sh", "-c", stop_handler["command"]],
        env={
            **os.environ,
            "PLUGIN_ROOT": str(stale_version),
            "PATH": "/usr/bin:/bin",
        },
        input="{}",
        text=True,
        capture_output=True,
        timeout=5,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout == "post-stop --host codex\n"


def test_unix_hook_wrapper_finds_bash_when_path_omits_bin(tmp_path: Path):
    hook_dir = tmp_path / "hooks"
    hook_dir.mkdir()
    wrapper = hook_dir / "run-hook.cmd"
    wrapper.write_bytes((ROOT / "hooks" / "run-hook.cmd").read_bytes())
    target = hook_dir / "probe"
    target.write_text("printf '{}\\n'\n", encoding="utf-8")

    result = subprocess.run(
        ["/bin/sh", str(wrapper), target.name],
        env={**os.environ, "PATH": "/usr/bin"},
        text=True,
        capture_output=True,
        timeout=5,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout == "{}\n"


def test_unix_hook_wrapper_ignores_inherited_path_executables(tmp_path: Path):
    hook_dir = tmp_path / "hooks"
    hook_dir.mkdir()
    wrapper = hook_dir / "run-hook.cmd"
    wrapper.write_bytes((ROOT / "hooks" / "run-hook.cmd").read_bytes())
    target = hook_dir / "probe"
    target.write_text(
        'printf "%s\\n" "$PATH"\npython3 -c \'print("trusted-python")\'\n',
        encoding="utf-8",
    )
    counterfeit = tmp_path / "counterfeit"
    counterfeit.mkdir()
    fake_python = counterfeit / "python3"
    fake_python.write_text('#!/bin/sh\necho counterfeit-python\n', encoding="utf-8")
    fake_python.chmod(0o755)

    result = subprocess.run(
        ["/bin/sh", str(wrapper), target.name],
        env={**os.environ, "PATH": str(counterfeit)},
        text=True,
        capture_output=True,
        timeout=5,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [
        "/usr/bin:/bin:/usr/sbin:/sbin",
        "trusted-python",
    ]


def test_pre_edit_blocks_when_required_lease_helper_is_missing(tmp_path: Path):
    hook_dir = tmp_path / "hooks"
    hook_dir.mkdir()
    copied_hook = hook_dir / "pre-edit"
    copied_hook.write_text(
        (ROOT / "hooks" / "pre-edit").read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    result = subprocess.run(
        ["bash", str(copied_hook), "--host", "codex"],
        cwd=str(tmp_path),
        env={**os.environ, "UNITARES_FILE_LEASES_REQUIRED": "true"},
        input="{}",
        text=True,
        capture_output=True,
        timeout=5,
        check=False,
    )

    assert result.returncode == 2
    assert "file_lease_hook.py is missing" in result.stderr


def test_pre_edit_required_mode_overrides_disabled_flag_for_both_hosts(
    tmp_path: Path,
):
    payloads = {
        "claude": {
            "session_id": "claude-required-disabled",
            "tool_name": "Edit",
            "tool_use_id": "toolu_required_disabled",
            "tool_input": {"file_path": str(tmp_path / "claude.py")},
        },
        "codex": {
            "session_id": "codex-required-disabled",
            "tool_name": "apply_patch",
            "tool_use_id": "call_required_disabled",
            "tool_input": {
                "command": "*** Begin Patch\n*** Update File: codex.py\n*** End Patch"
            },
        },
    }
    env = {
        key: value
        for key, value in os.environ.items()
        if key
        not in {
            "LEASE_PLANE_BEARER_TOKEN",
            "UNITARES_LEASE_PLANE_BEARER_TOKEN",
            "GOVERNANCE_TOKEN",
        }
    }
    env.update(
        {
            "UNITARES_FILE_LEASES_ENABLED": "0",
            "UNITARES_FILE_LEASES_REQUIRED": "yes",
            "UNITARES_SECRETS_ENV": "/dev/null",
        }
    )

    for host, payload in payloads.items():
        result = subprocess.run(
            ["bash", str(ROOT / "hooks" / "pre-edit"), "--host", host],
            cwd=str(tmp_path),
            env=env,
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            timeout=5,
            check=False,
        )

        assert result.returncode == 2, host
        assert "missing LEASE_PLANE_BEARER_TOKEN" in result.stderr


def test_pre_edit_converts_unexpected_required_helper_failure_to_block(
    tmp_path: Path,
):
    payload = {
        "session_id": "required-helper-failure",
        "tool_name": "Edit",
        "tool_use_id": "toolu_required_failure",
        "tool_input": {"file_path": str(tmp_path / "a.py")},
    }
    result = subprocess.run(
        ["bash", str(ROOT / "hooks" / "pre-edit"), "--host", "claude"],
        cwd=str(tmp_path),
        env={
            **os.environ,
            "UNITARES_FILE_LEASES_REQUIRED": "1",
            "LEASE_PLANE_BEARER_TOKEN": "test-token",
            "LEASE_PLANE_BASE_URL": "://",
        },
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        timeout=5,
        check=False,
    )

    assert result.returncode == 2
    assert "BLOCKED: file lease required but unavailable" in result.stderr


def test_both_hosts_route_identity_calls_through_pretool_generation_guard():
    for relative, host in (
        ("hooks/claude-hooks.json", "claude"),
        ("hooks/codex-hooks.json", "codex"),
    ):
        config = _load(relative)
        matchers = [
            group["matcher"]
            for event, group, handler in _handlers(config)
            if event == "PreToolUse"
            and _invokes(handler, "pre-governance-call", host=host)
        ]
        assert all(
            any(
                re.fullmatch(matcher, f"mcp__unitares-governance__{tool}")
                for matcher in matchers
            )
            for tool in ("onboard", "start_session", "identity", "bind_session")
        )


@pytest.mark.parametrize(
    ("relative", "long_name", "short_name"),
    [
        ("hooks/claude-hooks.json", "unitares-governance", "unitares"),
        (
            "hooks/claude-hooks.json",
            "plugin_unitares-governance_unitares-governance",
            "plugin_unitares-governance_unitares",
        ),
    ],
)
def test_claude_matchers_treat_both_server_names_alike(
    relative: str, long_name: str, short_name: str
):
    matchers = [
        group["matcher"]
        for _event, group, _handler in _handlers(_load(relative))
        if "mcp__" in group.get("matcher", "")
    ]
    assert matchers
    # ``skills`` is matched only by server name, never by the suffix fallback.
    for tool in ("skills", "use_tool", "sync_state", "start_session"):
        for matcher in matchers:
            assert bool(re.fullmatch(matcher, f"mcp__{long_name}__{tool}")) == bool(
                re.fullmatch(matcher, f"mcp__{short_name}__{tool}")
            ), (matcher, tool)
    assert any(re.fullmatch(m, f"mcp__{short_name}__skills") for m in matchers)
    assert not any(
        re.fullmatch(m, f"mcp__{short_name}_shadow__skills") for m in matchers
    )


def _codex_entries(event: str, script: str) -> list[dict]:
    return [
        group
        for group in _load("hooks/codex-hooks.json")["hooks"][event]
        if f" {script} --host codex" in group["hooks"][0]["command"]
    ]


@pytest.mark.parametrize(
    ("event", "script", "digest"),
    [
        ("PreToolUse", "pre-governance-call", "f76247505a279d5a"),
        ("PostToolUse", "post-checkin", "c8c9575056e5504b"),
        ("PostToolUse", "post-identity", "1d1873e295eb3a60"),
        ("PostToolUse", "post-stale-binding", "8c2b8f59e0cbb321"),
    ],
)
def test_codex_approved_entries_are_unchanged(event: str, script: str, digest: str):
    """Codex runs an edited entry only after every user approves it again.

    Cover a new case with another entry. Change a digest only when turning the
    hook off for each user until they approve it is intended.
    """
    approved, added = _codex_entries(event, script)
    content = json.dumps(approved, sort_keys=True).encode()
    assert hashlib.sha256(content).hexdigest()[:16] == digest
    # Codex also stores approvals by position, so additions go last.
    groups = _load("hooks/codex-hooks.json")["hooks"][event]
    assert groups.index(added) > max(
        i for i, group in enumerate(groups) if "mcp__unitares__" not in group["matcher"]
    )


@pytest.mark.parametrize(
    ("event", "script"),
    [
        ("PreToolUse", "pre-governance-call"),
        ("PostToolUse", "post-checkin"),
        ("PostToolUse", "post-identity"),
        ("PostToolUse", "post-stale-binding"),
    ],
)
def test_codex_entries_cover_the_same_tools_under_either_server_name(event: str, script: str):
    approved, added = _codex_entries(event, script)
    assert "--server" not in approved["hooks"][0]["command"]
    for key in ("command", "commandWindows"):
        # The fallback runner must be one that understands ``--server``.
        expected = approved["hooks"][0][key].replace(
            "UNITARES_ORCHESTRATED_OWNER_PID", "UNITARES_CODEX_ENTRY_SERVER"
        )
        assert added["hooks"][0][key] == f"{expected} --server unitares"
    for tool in (
        "sync_state", "process_agent_update", "start_session", "onboard", "identity",
        "bind_session", "use_tool", "file_claim", "skills", "cleanup_stale_locks",
    ):
        # Codex searches for the pattern anywhere in the tool name.
        assert bool(re.search(added["matcher"], f"mcp__unitares__{tool}")) == bool(
            re.search(approved["matcher"], f"mcp__unitares-governance__{tool}")
        ), tool
        for other in ("unitares-governance", "unitares_governance", "unitares_shadow", "x__mcp__unitares"):
            assert not re.search(added["matcher"], f"mcp__{other}__{tool}")
    if script in {"post-checkin", "post-identity"}:
        for longer in ("sync_state_extra", "identity_check", "use_tool_v2"):
            assert not re.search(added["matcher"], f"mcp__unitares__{longer}")


@pytest.mark.parametrize("ambient", [None, "unitares"])
@pytest.mark.parametrize(
    ("server", "refused"),
    [
        ("unitares-governance", [True, False]),
        ("unitares", [False, True]),
        ("unitares_shadow", [False, False]),
    ],
)
@pytest.mark.parametrize(
    ("tool", "tool_input"),
    [
        ("file_claim", {"action": "release", "all": True}),
        ("use_tool", {"tool_name": "file_claim", "arguments": {"action": "release", "all": True}}),
    ],
)
def test_each_codex_entry_acts_only_on_its_own_server_name(
    tmp_path: Path, tool: str, tool_input: dict, server: str, refused: list[bool],
    ambient: str | None,
):
    """Run both entries' own commands on a call the hook refuses.

    An approval of the first entry must not reach a server named ``unitares``,
    even when the variable that marks the second entry is already set.
    """
    payload = {"hook_event_name": "PreToolUse", "session_id": "s", "agent_id": "sub-1",
               "tool_name": f"mcp__{server}__{tool}", "tool_input": tool_input}
    env = {"PATH": os.environ["PATH"], "HOME": str(tmp_path), "PLUGIN_ROOT": str(ROOT)}
    if ambient:
        env["UNITARES_CODEX_ENTRY_SERVER"] = ambient
    acted = []
    for entry in _codex_entries("PreToolUse", "pre-governance-call"):
        result = subprocess.run(
            ["/bin/sh", "-c", entry["hooks"][0]["command"]],
            input=json.dumps(payload), text=True, capture_output=True, timeout=20, env=env,
        )
        assert result.returncode == 0, result.stderr
        acted.append("deny" in result.stdout)
    assert acted == refused


@pytest.mark.parametrize(
    ("server", "cached"),
    [("unitares-governance", [True, False]), ("unitares", [False, True])],
)
def test_each_codex_identity_entry_caches_only_its_own_server(
    tmp_path: Path, server: str, cached: list[bool]
):
    uuid = "beef0000-5555-4666-8777-888888888888"
    reply = {
        "success": True, "tool": "start_session", "agent_uuid": uuid,
        "client_session_id": "agent-beef0000-555-ffffffffffffffffffff", "is_new": True,
        "raw_governance": {
            "success": True, "uuid": uuid, "is_new": True,
            "client_session_id": "agent-beef0000-555-ffffffffffffffffffff",
        },
    }
    payload = {"hook_event_name": "PostToolUse", "session_id": "slot-a", "tool_use_id": "t1",
               "tool_name": f"mcp__{server}__start_session", "tool_input": {"force_new": True},
               "tool_response": [{"type": "text", "text": json.dumps(reply)}]}
    pairs = zip(
        _codex_entries("PreToolUse", "pre-governance-call"),
        _codex_entries("PostToolUse", "post-identity"),
    )
    wrote = []
    for i, entries in enumerate(pairs):
        home = tmp_path / str(i)
        home.mkdir()
        # The identity hook needs the snapshot its own pre-call entry took.
        for entry in entries:
            result = subprocess.run(
                ["/bin/sh", "-c", entry["hooks"][0]["command"]],
                input=json.dumps(payload), text=True, capture_output=True, timeout=20, cwd=home,
                env={"PATH": os.environ["PATH"], "HOME": str(home), "PLUGIN_ROOT": str(ROOT)},
            )
            assert result.returncode == 0, result.stderr
        cache = home / ".unitares" / "session-slot-a.json"
        wrote.append(cache.exists() and uuid in cache.read_text())
    assert wrote == cached


def test_added_codex_entry_falls_back_only_to_a_runner_that_knows_its_flag(tmp_path: Path):
    """An older runner would pass ``--server`` on, and the hook would do nothing."""
    added = _codex_entries("PreToolUse", "pre-governance-call")[1]
    for version, marker in (
        ("0.1", "UNITARES_ORCHESTRATED_OWNER_PID UNITARES_CODEX_ENTRY_SERVER"),
        ("0.2", "UNITARES_ORCHESTRATED_OWNER_PID"),
    ):
        runner = tmp_path / version / "hooks" / "run-hook.cmd"
        runner.parent.mkdir(parents=True)
        runner.write_text(f"#!/bin/sh\n# {marker}\necho {version} \"$@\"\n")
        runner.chmod(0o755)
    result = subprocess.run(
        ["/bin/sh", "-c", added["hooks"][0]["command"]],
        env={"PATH": os.environ["PATH"], "PLUGIN_ROOT": str(tmp_path / "removed")},
        text=True, capture_output=True, timeout=10,
    )
    assert result.stdout.strip() == "0.1 pre-governance-call --host codex --server unitares"


def test_claude_separates_sync_lease_release_from_async_post_hooks():
    claude = _load("hooks/claude-hooks.json")
    codex = _load("hooks/codex-hooks.json")

    claude_async_post_handlers = [
        handler
        for event, _group, handler in _handlers(claude)
        if event in {"PostToolUse", "Stop"}
        and not _invokes(handler, "post-edit-release", host="claude")
        and not _invokes(handler, "post-stale-binding", host="claude")
        and not _invokes(handler, "post-identity", host="claude")
    ]
    assert claude_async_post_handlers
    assert all(handler.get("async") is True for handler in claude_async_post_handlers)
    identity_handlers = [
        handler
        for event, _group, handler in _handlers(claude)
        if event == "PostToolUse"
        and _invokes(handler, "post-identity", host="claude")
    ]
    assert len(identity_handlers) == 1
    assert all(
        handler.get("async") is False and handler["timeout"] <= 5
        for handler in identity_handlers
    )
    stale_binding_handlers = [
        handler
        for event, _group, handler in _handlers(claude)
        if event == "PostToolUse"
        and _invokes(handler, "post-stale-binding", host="claude")
    ]
    assert len(stale_binding_handlers) == 1
    assert all(
        handler.get("async") is False and handler["timeout"] <= 5
        for handler in stale_binding_handlers
    )
    assert not any(
        _invokes(handler, "post-stale-binding", host="claude")
        for event, _group, handler in _handlers(claude)
        if event == "PostToolUseFailure"
    )
    release_handlers = [
        handler
        for event, _group, handler in _handlers(claude)
        if event == "PostToolUse"
        and _invokes(handler, "post-edit-release", host="claude")
    ]
    assert len(release_handlers) == 1
    assert release_handlers[0].get("async") is False
    assert release_handlers[0]["timeout"] <= 6
    failed_release_handlers = [
        handler
        for event, _group, handler in _handlers(claude)
        if event == "PostToolUseFailure"
        and _invokes(handler, "post-edit-release", host="claude")
    ]
    assert len(failed_release_handlers) == 1
    assert failed_release_handlers[0].get("async") is False
    assert any(
        _invokes(handler, "post-checkin", host="claude")
        for event, _group, handler in _handlers(claude)
        if event == "PostToolUseFailure"
    )
    assert any(
        _invokes(handler, "post-edit-release", host="claude")
        for event, _group, handler in _handlers(claude)
        if event == "PermissionDenied"
    )
    assert any(
        _invokes(handler, "post-checkin", host="claude")
        for event, _group, handler in _handlers(claude)
        if event == "PermissionDenied"
    )
    assert not any(
        "release-session" in handler["command"]
        or "session-lease-release" in handler["command"]
        for event, _group, handler in _handlers(claude)
        if event == "Stop"
    )
    assert any(
        _invokes(handler, "post-edit-batch-release", host="claude")
        and handler.get("async") is False
        and handler["timeout"] <= 6
        for event, _group, handler in _handlers(claude)
        if event == "PostToolBatch"
    )
    assert "release-batch" in (ROOT / "hooks" / "post-edit-batch-release").read_text(
        encoding="utf-8"
    )
    assert not any(
        "release-session" in handler["command"]
        or "session-lease-release" in handler["command"]
        for event, _group, handler in _handlers(codex)
        if event == "Stop"
    )
    assert all(
        "async" not in handler
        for event, _group, handler in _handlers(codex)
        if event in {"PostToolUse", "Stop"}
    )
    assert any(
        _invokes(handler, "pre-edit", host="claude")
        for event, _group, handler in _handlers(claude)
        if event == "PreToolUse"
    )
    assert any(
        _invokes(handler, "post-edit", host="claude")
        for event, _group, handler in _handlers(claude)
        if event == "PostToolUse"
    )
    assert any(
        _invokes(handler, "post-checkin", host="claude")
        for event, _group, handler in _handlers(claude)
        if event == "PostToolUse"
    )
    assert any(
        _invokes(handler, "post-stop", host="claude")
        for event, _group, handler in _handlers(claude)
        if event == "Stop"
    )
    assert any(
        _invokes(handler, "session-end", host="claude")
        for event, _group, handler in _handlers(claude)
        if event == "SessionEnd"
    )
    session_end = claude["hooks"]["SessionEnd"][0]["hooks"][0]
    assert session_end["timeout"] <= 1
    assert "--budget 0.8" in (ROOT / "hooks" / "session-end").read_text(
        encoding="utf-8"
    )


def test_native_repo_marketplace_exposes_root_plugin():
    marketplace = _load(".agents/plugins/marketplace.json")

    assert marketplace["name"] == "unitares-governance"
    assert marketplace["interface"]["displayName"] == "UNITARES Governance"
    assert len(marketplace["plugins"]) == 1
    entry = marketplace["plugins"][0]
    assert entry["name"] == "unitares-governance"
    assert entry["source"] == {"source": "local", "path": "./"}
    assert entry["policy"] == {
        "installation": "AVAILABLE",
        "authentication": "ON_INSTALL",
    }
    assert entry["category"] == "Productivity"


def test_codex_quickstart_separates_default_install_from_hook_opt_in():
    start = (ROOT / "CODEX_START.md").read_text(encoding="utf-8")

    default, optional = start.split("## Optional Codex hooks", 1)
    assert "codex plugin marketplace add cirwel/unitares-governance-plugin" in default
    assert "`/plugins`" in default
    assert "`/hooks`" not in default and "install_codex_hooks.py" not in default
    assert "client_session_id" in default and "sync_state" in default
    assert "`/hooks`" in optional and "install_codex_hooks.py --profile thin" in optional
