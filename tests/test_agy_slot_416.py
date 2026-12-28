"""Regression tests for cirwel/unitares-governance-plugin#416 (Antigravity slot binding).

Covers:
1. hooks/post-stop --host agy --session-start emitting Antigravity injectSteps
   on resolved or newly minted valid bindings, and {} otherwise / in Stop mode.
2. scripts/governance_call_inject.py + hooks/pre-governance-call --host agy
   for Antigravity PreToolUse (call_mcp_tool dict & JSON-string Arguments,
   direct MCP tool names, bound-slot duplicate/bare mint deny, overwrite
   client_session_id injection, fast allow for non-unitares tools/servers).
3. recover_agy_identity_from_transcript protection against the dbd17d25 flip
   (unparented force_new, mismatched parent_agent_id, foreign identity, plus
   legitimate declared lineage switch and >24h idle-binding replacement).
4. hooks/agy-hooks.json manifest schema and commands.
5. scripts/dev/review.sh advisory CLI behavior.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

PLUGIN_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PLUGIN_ROOT / "scripts"))

from _session_lookup import _slot_filename, load_usable_session_for_hook  # noqa: E402
from binding_activity import touch as touch_binding_activity  # noqa: E402
from scripts import governance_call_inject, stop_hook_event  # noqa: E402
from tests.test_post_stop_hook import LazyOnboardHandler  # noqa: E402
from tests.test_session_start_checkin import _ReusableTCPServer  # noqa: E402


UUID_A = "d02948ef-1111-4222-8333-444444444444"
CSID_A = "agent-d02948ef-111-backstop"
UUID_B = "5d79c3c6-f417-4840-a426-259a99b60497"
CSID_B = "agent-5d79c3c6-f41-fe77lvjluv7f5xtlx2xn"
UUID_C = "5fc42e7e-2222-4333-8444-555555555555"
CSID_C = "agent-5fc42e7e-222-backstop2"
UUID_D = "9ca4805d-e873-4055-8d6e-75349afe15f2"
CSID_D = "agent-9ca4805d-e87-emxjfz5f7vhfrwca6xux"


def _write_slot_cache(
    home_dir: Path,
    slot: str,
    *,
    uuid: str = UUID_A,
    csid: str = CSID_A,
    onboard_origin: str = "harness_backstop",
    prior_process: bool = False,
    mtime: float | None = None,
) -> Path:
    cache_dir = home_dir / ".unitares"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache = cache_dir / _slot_filename(slot)
    cache.write_text(
        json.dumps(
            {
                "uuid": uuid,
                "client_session_id": csid,
                "host_session_id": slot,
                "onboard_origin": onboard_origin,
                "prior_process": prior_process,
                "schema_version": 2,
                "slot": slot,
            }
        ),
        encoding="utf-8",
    )
    cache.chmod(0o600)
    if mtime is not None:
        os.utime(cache, (mtime, mtime))
    return cache


def _write_transcript(path: Path, entries: list[dict]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(json.dumps(entry) for entry in entries) + "\n",
        encoding="utf-8",
    )
    return str(path)


def _slot_tx_path(h: Path, s: str) -> Path:
    p = (
        h
        / ".gemini"
        / "antigravity"
        / "brain"
        / s
        / ".system_generated"
        / "logs"
        / "transcript.jsonl"
    )
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def _agy_pre_tool_payload(
    conv_id: str,
    *,
    tool_name: str = "call_mcp_tool",
    args: dict | None = None,
    workspace: str = "/tmp/ws",
) -> dict:
    return {
        "conversationId": conv_id,
        "workspacePaths": [workspace],
        "hookEventName": "PreToolUse",
        "stepIdx": 5,
        "toolCall": {
            "id": "toolu_agy_01",
            "name": tool_name,
            "args": {} if args is None else args,
        },
    }


def _run_inject_agy(
    payload: dict | str,
    *,
    home_dir: Path,
    extra_env: dict[str, str] | None = None,
    via_hook: bool = False,
) -> dict:
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    env = {
        "PATH": "/usr/bin:/bin:/usr/local/bin",
        "HOME": str(home_dir),
        "PLUGIN_ROOT": str(PLUGIN_ROOT),
        **(extra_env or {}),
    }
    cmd = (
        [str(PLUGIN_ROOT / "hooks" / "pre-governance-call"), "--host", "agy"]
        if via_hook
        else [
            sys.executable,
            str(PLUGIN_ROOT / "scripts" / "governance_call_inject.py"),
            "--host",
            "agy",
        ]
    )
    res = subprocess.run(
        cmd,
        input=raw,
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert res.returncode == 0, f"stderr={res.stderr!r}"
    return json.loads(res.stdout)


# ---------------------------------------------------------------------------
# 1. hooks/post-stop --host agy --session-start
# ---------------------------------------------------------------------------


def test_agy_session_start_emits_inject_steps_on_resolved_and_minted_bindings(tmp_path):
    LazyOnboardHandler.calls = []
    srv = _ReusableTCPServer(("127.0.0.1", 0), LazyOnboardHandler)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()

    home_dir = tmp_path / "home"
    home_dir.mkdir()
    ws = tmp_path / "ws"
    ws.mkdir()

    base_env = {
        "PATH": "/usr/bin:/bin:/usr/local/bin",
        "HOME": str(home_dir),
        "UNITARES_SERVER_URL": f"http://127.0.0.1:{port}",
        "UNITARES_CHECKIN_LOG": str(tmp_path / "checkins.log"),
        "UNITARES_AUTO_ONBOARD": "on",
        "PLUGIN_ROOT": str(PLUGIN_ROOT),
        "PWD": str(ws),
    }

    try:
        # (a) Newly minted orchestrated SessionStart emits injectSteps only (no trailing {}).
        orch_cid = "11111111-aaaa-4bbb-8ccc-000000000001"
        orch_env = {
            **base_env,
            "UNITARES_CLIENT_SESSION_ID": "agent:/thread-416",
            "UNITARES_ORCHESTRATED": "1",
            "UNITARES_ORCHESTRATED_OWNER_PID": "91919",
            "UNITARES_HOOK_HOST_PID": "91919",
        }
        res_orch = subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "agy", "--session-start"],
            env=orch_env,
            cwd=str(ws),
            input=json.dumps({"conversationId": orch_cid, "workspacePaths": [str(ws)]}),
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        assert res_orch.returncode == 0
        assert len(res_orch.stdout.strip().splitlines()) == 1
        orch_json = json.loads(res_orch.stdout)
        msg = orch_json["injectSteps"][0]["systemMessage"]["systemMessage"]
        assert "11111111-2222-4333-8444-555555555555" in msg
        assert "agent-11111111-222" in msg
        assert "start_session(force_new=true)" in msg
        assert "parent_agent_id" in msg

        # (b) Already-bound interactive slot resolves existing binding without minting.
        LazyOnboardHandler.calls = []
        bound_cid = "22222222-aaaa-4bbb-8ccc-000000000002"
        _write_slot_cache(home_dir, bound_cid, uuid=UUID_A, csid=CSID_A)
        res_bound = subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "agy", "--session-start"],
            env=base_env,
            cwd=str(ws),
            input=json.dumps({"conversationId": bound_cid, "workspacePaths": [str(ws)]}),
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        assert res_bound.returncode == 0
        assert LazyOnboardHandler.calls == []
        bound_json = json.loads(res_bound.stdout)
        bound_msg = bound_json["injectSteps"][0]["systemMessage"]["systemMessage"]
        assert UUID_A in bound_msg
        assert CSID_A in bound_msg

        # (c) Unbound interactive slot (even when another slot's cache exists) stays {}.
        unbound_cid = "33333333-aaaa-4bbb-8ccc-000000000003"
        res_unbound = subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "agy", "--session-start"],
            env=base_env,
            cwd=str(ws),
            input=json.dumps({"conversationId": unbound_cid, "workspacePaths": [str(ws)]}),
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        assert res_unbound.returncode == 0
        assert res_unbound.stdout == "{}\n"
        assert LazyOnboardHandler.calls == []

        # (d) Malformed CSID in cache falls back to {} instead of breaking JSON.
        bad_cid = "44444444-aaaa-4bbb-8ccc-000000000004"
        _write_slot_cache(home_dir, bad_cid, uuid=UUID_A, csid='bad "quoted" csid')
        res_bad = subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "agy", "--session-start"],
            env=base_env,
            cwd=str(ws),
            input=json.dumps({"conversationId": bad_cid, "workspacePaths": [str(ws)]}),
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        assert res_bad.returncode == 0
        assert res_bad.stdout == "{}\n"

        # (e) Idle (>24h) slot at SessionStart is marked prior_process and emits {}.
        idle_cid = "55555555-aaaa-4bbb-8ccc-000000000005"
        old_mtime = time.time() - 30 * 3600
        _write_slot_cache(home_dir, idle_cid, uuid=UUID_A, csid=CSID_A, mtime=old_mtime)
        res_idle = subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "agy", "--session-start"],
            env=base_env,
            cwd=str(ws),
            input=json.dumps({"conversationId": idle_cid, "workspacePaths": [str(ws)]}),
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        assert res_idle.returncode == 0
        assert res_idle.stdout == "{}\n"

        # (f) Stop mode (no --session-start) ALWAYS emits {} even on a bound slot.
        res_stop = subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "agy"],
            env=base_env,
            cwd=str(ws),
            input=json.dumps(
                {
                    "conversationId": bound_cid,
                    "workspacePaths": [str(ws)],
                    "last_assistant_message": "Finished step.",
                }
            ),
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        assert res_stop.returncode == 0
        assert res_stop.stdout == "{}\n"
    finally:
        srv.shutdown()
        thread.join(timeout=2)


# ---------------------------------------------------------------------------
# 2. scripts/governance_call_inject.py + hooks/pre-governance-call --host agy
# ---------------------------------------------------------------------------


def test_agy_pre_tool_use_fast_allows_non_unitares_tools_and_servers(tmp_path):
    home_dir = tmp_path / "home"
    conv_id = "agy-conv-fast-allow"
    _write_slot_cache(home_dir, conv_id)

    for payload in (
        _agy_pre_tool_payload(conv_id, tool_name="run_command", args={"CommandLine": "ls"}),
        _agy_pre_tool_payload(
            conv_id,
            tool_name="call_mcp_tool",
            args={"ServerName": "anima", "ToolName": "get_state", "Arguments": {}},
        ),
        _agy_pre_tool_payload(
            conv_id,
            tool_name="call_mcp_tool",
            args={
                "ServerName": "unitares-governance-shadow",
                "ToolName": "start_session",
                "Arguments": {"force_new": True},
            },
        ),
    ):
        out = _run_inject_agy(payload, home_dir=home_dir, via_hook=True)
        assert out == {"decision": "allow"}


def test_agy_pre_tool_use_denies_duplicate_and_bare_mints_on_bound_slot(tmp_path):
    home_dir = tmp_path / "home"
    conv_id = "agy-conv-bound-deny"
    _write_slot_cache(home_dir, conv_id, uuid=UUID_A, csid=CSID_A)

    # force_new=true with dict Arguments -> deny
    out_dict = _run_inject_agy(
        _agy_pre_tool_payload(
            conv_id,
            args={
                "ServerName": "unitares-governance",
                "ToolName": "start_session",
                "Arguments": {"force_new": True, "model_type": "gemini-4-argon"},
            },
        ),
        home_dir=home_dir,
        via_hook=True,
    )
    assert out_dict["decision"] == "deny"
    assert UUID_A in out_dict["reason"]
    assert CSID_A in out_dict["reason"]

    # force_new=true with JSON-string Arguments -> deny
    out_str = _run_inject_agy(
        _agy_pre_tool_payload(
            conv_id,
            args={
                "ServerName": "unitares-governance",
                "ToolName": "onboard",
                "Arguments": json.dumps({"force_new": True}),
            },
        ),
        home_dir=home_dir,
    )
    assert out_str["decision"] == "deny"

    # Bare mint (no force_new, no proof) -> deny
    out_bare = _run_inject_agy(
        _agy_pre_tool_payload(
            conv_id,
            args={
                "ServerName": "unitares-governance",
                "ToolName": "start_session",
                "Arguments": {"client_hint": "antigravity"},
            },
        ),
        home_dir=home_dir,
    )
    assert out_bare["decision"] == "deny"

    # Partial lineage (only parent_agent_id OR only spawn_reason) -> deny
    for partial_args in (
        {"force_new": True, "parent_agent_id": UUID_A},
        {"force_new": True, "spawn_reason": "explicit"},
        {"force_new": True, "parent_agent_id": UUID_A, "spawn_reason": "new_session"},
    ):
        out_partial = _run_inject_agy(
            _agy_pre_tool_payload(
                conv_id,
                args={
                    "ServerName": "unitares-governance",
                    "ToolName": "start_session",
                    "Arguments": partial_args,
                },
            ),
            home_dir=home_dir,
        )
        assert out_partial["decision"] == "deny", f"expected deny for {partial_args}"

    # use_tool gateway wrapping start_session(force_new=true) -> deny
    out_gw = _run_inject_agy(
        _agy_pre_tool_payload(
            conv_id,
            args={
                "ServerName": "unitares-governance",
                "ToolName": "use_tool",
                "Arguments": {"tool_name": "start_session", "arguments": {"force_new": True}},
            },
        ),
        home_dir=home_dir,
    )
    assert out_gw["decision"] == "deny"

    # Explicit lineage with BOTH parent_agent_id and deliberate spawn_reason -> allow
    out_lineage = _run_inject_agy(
        _agy_pre_tool_payload(
            conv_id,
            args={
                "ServerName": "unitares-governance",
                "ToolName": "start_session",
                "Arguments": {
                    "force_new": True,
                    "parent_agent_id": UUID_A,
                    "spawn_reason": "explicit",
                },
            },
        ),
        home_dir=home_dir,
    )
    assert out_lineage == {"decision": "allow"}

    # Declared subagent mint -> allow
    out_sub = _run_inject_agy(
        _agy_pre_tool_payload(
            conv_id,
            args={
                "ServerName": "unitares-governance",
                "ToolName": "start_session",
                "Arguments": {"force_new": True, "spawn_reason": "subagent"},
            },
        ),
        home_dir=home_dir,
    )
    assert out_sub == {"decision": "allow"}


def test_agy_pre_tool_use_injects_csid_preserving_arguments_type_and_denies_foreign_proof(
    tmp_path,
):
    home_dir = tmp_path / "home"
    conv_id = "agy-conv-inject"
    _write_slot_cache(home_dir, conv_id, uuid=UUID_A, csid=CSID_A)

    # Dict Arguments -> overwrite.Arguments is dict with injected client_session_id
    out_dict = _run_inject_agy(
        _agy_pre_tool_payload(
            conv_id,
            args={
                "ServerName": "unitares-governance",
                "ToolName": "sync_state",
                "Arguments": {"response_text": "Milestone reached.", "complexity": 0.4},
            },
        ),
        home_dir=home_dir,
        via_hook=True,
    )
    assert out_dict["decision"] == "allow"
    assert isinstance(out_dict["overwrite"]["Arguments"], dict)
    assert out_dict["overwrite"]["Arguments"]["client_session_id"] == CSID_A
    assert out_dict["overwrite"]["Arguments"]["response_text"] == "Milestone reached."

    # JSON-string Arguments -> overwrite.Arguments stays a JSON string
    out_str = _run_inject_agy(
        _agy_pre_tool_payload(
            conv_id,
            args={
                "ServerName": "unitares-governance",
                "ToolName": "store_finding",
                "Arguments": json.dumps({"summary": "Bug fixed", "tags": ["Postgres"]}),
            },
        ),
        home_dir=home_dir,
    )
    assert out_str["decision"] == "allow"
    assert isinstance(out_str["overwrite"]["Arguments"], str)
    decoded = json.loads(out_str["overwrite"]["Arguments"])
    assert decoded["client_session_id"] == CSID_A
    assert decoded["summary"] == "Bug fixed"

    # Direct MCP tool name (mcp__unitares-governance__sync_state & mcp_unitares-governance_sync_state)
    for direct_name in (
        "mcp__unitares-governance__sync_state",
        "mcp_unitares-governance_sync_state",
    ):
        out_direct = _run_inject_agy(
            _agy_pre_tool_payload(
                conv_id,
                tool_name=direct_name,
                args={"response_text": "Direct call", "complexity": 0.3},
            ),
            home_dir=home_dir,
        )
        assert out_direct["decision"] == "allow"
        assert out_direct["overwrite"]["client_session_id"] == CSID_A
        assert out_direct["overwrite"]["response_text"] == "Direct call"

    # Foreign client_session_id conflicting with active slot -> deny
    out_foreign = _run_inject_agy(
        _agy_pre_tool_payload(
            conv_id,
            args={
                "ServerName": "unitares-governance",
                "ToolName": "sync_state",
                "Arguments": {"client_session_id": CSID_B, "response_text": "stale id"},
            },
        ),
        home_dir=home_dir,
    )
    assert out_foreign["decision"] == "deny"

    # Matching client_session_id -> plain allow (no overwrite needed)
    out_match = _run_inject_agy(
        _agy_pre_tool_payload(
            conv_id,
            args={
                "ServerName": "unitares-governance",
                "ToolName": "sync_state",
                "Arguments": {"client_session_id": CSID_A, "response_text": "ok"},
            },
        ),
        home_dir=home_dir,
    )
    assert out_match == {"decision": "allow"}


def test_agy_pre_tool_use_allows_mint_on_prior_process_idle_or_unbound_and_fails_open(tmp_path):
    home_dir = tmp_path / "home"
    home_dir.mkdir()

    # Unbound slot -> allow start_session(force_new=true)
    out_unbound = _run_inject_agy(
        _agy_pre_tool_payload(
            "slot-unbound",
            args={
                "ServerName": "unitares-governance",
                "ToolName": "start_session",
                "Arguments": {"force_new": True},
            },
        ),
        home_dir=home_dir,
    )
    assert out_unbound == {"decision": "allow"}

    # prior_process=True slot -> allow start_session(force_new=true) and do not inject CSID
    _write_slot_cache(home_dir, "slot-prior", prior_process=True)
    assert _run_inject_agy(
        _agy_pre_tool_payload(
            "slot-prior",
            args={
                "ServerName": "unitares-governance",
                "ToolName": "start_session",
                "Arguments": {"force_new": True},
            },
        ),
        home_dir=home_dir,
    ) == {"decision": "allow"}
    assert _run_inject_agy(
        _agy_pre_tool_payload(
            "slot-prior",
            args={
                "ServerName": "unitares-governance",
                "ToolName": "sync_state",
                "Arguments": {"response_text": "hi"},
            },
        ),
        home_dir=home_dir,
    ) == {"decision": "allow"}

    # Idle (>24h) slot -> allow start_session(force_new=true) and do not inject expired CSID
    _write_slot_cache(home_dir, "slot-idle", mtime=time.time() - 30 * 3600)
    assert _run_inject_agy(
        _agy_pre_tool_payload(
            "slot-idle",
            args={
                "ServerName": "unitares-governance",
                "ToolName": "start_session",
                "Arguments": {"force_new": True},
            },
        ),
        home_dir=home_dir,
    ) == {"decision": "allow"}
    assert _run_inject_agy(
        _agy_pre_tool_payload(
            "slot-idle",
            args={
                "ServerName": "unitares-governance",
                "ToolName": "sync_state",
                "Arguments": {"response_text": "after idle"},
            },
        ),
        home_dir=home_dir,
    ) == {"decision": "allow"}

    # Malformed / empty stdin through shell hook fails open with valid allow JSON
    for raw in ("", "not-json", "[]"):
        assert _run_inject_agy(raw, home_dir=home_dir, via_hook=True) == {"decision": "allow"}


# ---------------------------------------------------------------------------
# 3. dbd17d25 flip regression in recover_agy_identity_from_transcript
# ---------------------------------------------------------------------------


def test_dbd17d25_regression_live_slot_rejects_unparented_and_mismatched_switches(
    tmp_path, monkeypatch
):
    """Reproduces the dbd17d25 flip sequence from issue #416:
    - Switch 1: live backstop d02948ef must NOT be overwritten by unparented
      start_session(force_new=true) minting 5d79c3c6.
    - Switch 3: live backstop 5fc42e7e must NOT be overwritten by a compaction
      mint naming stale 5d79c3c6 as parent_agent_id instead of active 5fc42e7e.
    - Legitimate declared lineage switch naming the active UUID as parent DOES commit.
    - Idle (>24h) slot replacement in the resumed turn DOES commit and refresh activity.
    """
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    monkeypatch.setenv("HOME", str(fake_home))
    ws = tmp_path / "ws"
    ws.mkdir()

    slot = "dbd17d25-2800-46b3-a743-70f06358658b"
    transcript_path=_slot_tx_path(fake_home,slot)
    payload = {"conversationId": slot, "transcriptPath": str(transcript_path)}

    # Switch 1 scenario: live harness_backstop (UUID_A), turn has unparented start_session -> UUID_B.
    _write_slot_cache(fake_home, slot, uuid=UUID_A, csid=CSID_A, onboard_origin="harness_backstop")
    _write_transcript(
        transcript_path,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "turn 3"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "status": "DONE",
                "tool_calls": [
                    {
                        "name": "call_mcp_tool",
                        "args": {
                            "ServerName": '"unitares-governance"',
                            "ToolName": '"start_session"',
                            "Arguments": json.dumps(
                                {"force_new": True, "name": "antigravity-crux-brief"}
                            ),
                        },
                    }
                ],
            },
            {
                "step_index": 2,
                "type": "GENERIC",
                "status": "DONE",
                "content": json.dumps(
                    {
                        "success": True,
                        "tool": "start_session",
                        "agent_uuid": UUID_B,
                        "client_session_id": CSID_B,
                        "is_new": True,
                    }
                ),
            },
        ],
    )
    assert (
        stop_hook_event.recover_agy_identity_from_transcript(payload, workspace=ws, slot=slot)
        is False
    )
    bound = load_usable_session_for_hook(ws, json.dumps(payload))
    assert bound["uuid"] == UUID_A
    assert bound["client_session_id"] == CSID_A

    # Switch 3 scenario: live backstop (UUID_C), compaction mint names stale UUID_B as parent -> UUID_D.
    _write_slot_cache(fake_home, slot, uuid=UUID_C, csid=CSID_C, onboard_origin="harness_backstop")
    _write_transcript(
        transcript_path,
        [
            {"step_index": 10, "type": "USER_INPUT", "content": "wrap up"},
            {
                "step_index": 11,
                "type": "PLANNER_RESPONSE",
                "status": "DONE",
                "tool_calls": [
                    {
                        "name": "call_mcp_tool",
                        "args": {
                            "ServerName": '"unitares-governance"',
                            "ToolName": '"start_session"',
                            "Arguments": json.dumps(
                                {
                                    "force_new": True,
                                    "parent_agent_id": UUID_B,
                                    "spawn_reason": "compaction",
                                }
                            ),
                        },
                    }
                ],
            },
            {
                "step_index": 12,
                "type": "GENERIC",
                "status": "DONE",
                "content": json.dumps(
                    {
                        "success": True,
                        "tool": "start_session",
                        "agent_uuid": UUID_D,
                        "client_session_id": CSID_D,
                        "is_new": True,
                    }
                ),
            },
        ],
    )
    assert (
        stop_hook_event.recover_agy_identity_from_transcript(payload, workspace=ws, slot=slot)
        is False
    )
    bound_after_mismatch = load_usable_session_for_hook(ws, json.dumps(payload))
    assert bound_after_mismatch["uuid"] == UUID_C
    assert bound_after_mismatch["client_session_id"] == CSID_C

    # Declared lineage switch naming the active slot UUID_C as parent_agent_id -> COMMITS UUID_D.
    _write_transcript(
        transcript_path,
        [
            {"step_index": 20, "type": "USER_INPUT", "content": "deliberate handoff"},
            {
                "step_index": 21,
                "type": "PLANNER_RESPONSE",
                "status": "DONE",
                "tool_calls": [
                    {
                        "name": "call_mcp_tool",
                        "args": {
                            "ServerName": '"unitares-governance"',
                            "ToolName": '"start_session"',
                            "Arguments": json.dumps(
                                {
                                    "force_new": True,
                                    "parent_agent_id": UUID_C,
                                    "spawn_reason": "explicit",
                                }
                            ),
                        },
                    }
                ],
            },
            {
                "step_index": 22,
                "type": "GENERIC",
                "status": "DONE",
                "content": json.dumps(
                    {
                        "success": True,
                        "tool": "start_session",
                        "agent_uuid": UUID_D,
                        "client_session_id": CSID_D,
                        "is_new": True,
                    }
                ),
            },
        ],
    )
    assert (
        stop_hook_event.recover_agy_identity_from_transcript(payload, workspace=ws, slot=slot)
        is True
    )
    bound_switched = load_usable_session_for_hook(ws, json.dumps(payload))
    assert bound_switched["uuid"] == UUID_D
    assert bound_switched["client_session_id"] == CSID_D

    # Idle (>24h) slot not yet marked prior_process=True -> new-turn start_session replaces it cleanly.
    old_ts = time.time() - 40 * 3600
    _write_slot_cache(fake_home, slot, uuid=UUID_B, csid=CSID_B, onboard_origin="agent", mtime=old_ts)
    touch_binding_activity(slot, UUID_B, CSID_B, at=old_ts)
    _write_transcript(
        transcript_path,
        [
            {"step_index": 30, "type": "USER_INPUT", "content": "resumed after 40h"},
            {
                "step_index": 31,
                "type": "PLANNER_RESPONSE",
                "status": "DONE",
                "tool_calls": [
                    {
                        "name": "call_mcp_tool",
                        "args": {
                            "ServerName": '"unitares-governance"',
                            "ToolName": '"start_session"',
                            "Arguments": json.dumps({"force_new": True}),
                        },
                    }
                ],
            },
            {
                "step_index": 32,
                "type": "GENERIC",
                "status": "DONE",
                "content": json.dumps(
                    {
                        "success": True,
                        "tool": "start_session",
                        "agent_uuid": UUID_D,
                        "client_session_id": CSID_D,
                        "is_new": True,
                    }
                ),
            },
        ],
    )
    assert (
        stop_hook_event.recover_agy_identity_from_transcript(payload, workspace=ws, slot=slot)
        is True
    )
    bound_after_idle = load_usable_session_for_hook(ws, json.dumps(payload))
    assert bound_after_idle["uuid"] == UUID_D
    assert bound_after_idle["client_session_id"] == CSID_D


# ---------------------------------------------------------------------------
# 4. hooks/agy-hooks.json contract
# ---------------------------------------------------------------------------


def test_agy_hooks_manifest_matches_antigravity_schema_and_avoids_local_paths():
    manifest_path = PLUGIN_ROOT / "hooks" / "agy-hooks.json"
    raw = manifest_path.read_text(encoding="utf-8")
    assert "/Users/" not in raw

    data = json.loads(raw)
    assert "unitares-governance" in data
    entry = data["unitares-governance"]

    # SessionStart is flat list of handler objects
    assert isinstance(entry["SessionStart"], list) and len(entry["SessionStart"]) == 1
    assert "post-stop --host agy --session-start" in entry["SessionStart"][0]["command"]

    # PreInvocation is flat list of handler objects
    assert isinstance(entry["PreInvocation"], list) and len(entry["PreInvocation"]) == 1
    assert "pre-invocation --host agy" in entry["PreInvocation"][0]["command"]

    # PreToolUse[0] is pre-governance-call under the derived matcher;
    # PreToolUse[1] is pre-edit for Antigravity file-edit tools.
    assert isinstance(entry["PreToolUse"], list) and len(entry["PreToolUse"]) == 2
    pre = entry["PreToolUse"][0]
    from governance_call_inject import agy_pre_tool_use_matcher

    assert pre["matcher"] == agy_pre_tool_use_matcher()
    assert "pre-governance-call --host agy" in pre["hooks"][0]["command"]

    pre_edit = entry["PreToolUse"][1]
    assert "edit_file" in pre_edit["matcher"] and "write_file" in pre_edit["matcher"]
    assert "pre-edit --host agy" in pre_edit["hooks"][0]["command"]

    # PostToolUse releases the per-edit lease on completion.
    assert isinstance(entry["PostToolUse"], list) and len(entry["PostToolUse"]) == 1
    post_edit = entry["PostToolUse"][0]
    assert post_edit["matcher"] == pre_edit["matcher"]
    assert "post-edit-release --host agy" in post_edit["hooks"][0]["command"]

    # Stop is flat list of handler objects
    assert isinstance(entry["Stop"], list) and len(entry["Stop"]) == 1
    assert "post-stop --host agy" in entry["Stop"][0]["command"]
    assert "--session-start" not in entry["Stop"][0]["command"]


# ---------------------------------------------------------------------------
# 5. scripts/dev/review.sh advisory helper
# ---------------------------------------------------------------------------


def test_advisory_review_script_help_dry_run_and_cli_invocation(tmp_path):
    script = PLUGIN_ROOT / "scripts" / "dev" / "review.sh"
    assert script.is_file()
    assert os.access(script, os.X_OK)

    res_help = subprocess.run(
        [str(script), "--help"],
        cwd=str(PLUGIN_ROOT),
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert res_help.returncode == 0
    assert "--reviewer" in res_help.stdout

    res_dry = subprocess.run(
        [str(script), "--dry-run", "--base", "HEAD", "--reviewer", "claude"],
        cwd=str(PLUGIN_ROOT),
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert res_dry.returncode == 0
    assert "base: HEAD" in res_dry.stdout
    assert "reviewer: claude" in res_dry.stdout

    # Missing reviewer exits 2 without invoking any CLI
    res_no_rev = subprocess.run(
        [str(script), "--base", "HEAD"],
        cwd=str(PLUGIN_ROOT),
        env={"PATH": "/usr/bin:/bin", "HOME": str(tmp_path)},
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert res_no_rev.returncode == 2
    assert "no reviewer selected" in res_no_rev.stderr

    # Shim claude CLI in a tiny temp git repo with a real diff against master
    repo = tmp_path / "repo"
    (repo / "scripts" / "dev").mkdir(parents=True)
    (repo / "scripts" / "dev" / "review.sh").write_text(
        script.read_text(encoding="utf-8"), encoding="utf-8"
    )
    (repo / "scripts" / "dev" / "review.sh").chmod(0o755)
    for git_args in (
        ["init", "-b", "master"],
        ["config", "user.name", "Test"],
        ["config", "user.email", "test@example.com"],
    ):
        subprocess.run(["git", "-C", str(repo), *git_args], check=True, capture_output=True)
    (repo / "hello.txt").write_text("v1\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True, capture_output=True)
    subprocess.run(
        ["git", "-C", str(repo), "commit", "-m", "base"], check=True, capture_output=True
    )
    subprocess.run(
        ["git", "-C", str(repo), "checkout", "-b", "feat/test"], check=True, capture_output=True
    )
    (repo / "hello.txt").write_text("v2\n", encoding="utf-8")
    subprocess.run(
        ["git", "-C", str(repo), "commit", "-am", "change"], check=True, capture_output=True
    )

    shim_dir = tmp_path / "bin"
    shim_dir.mkdir()
    capture_file = tmp_path / "captured.txt"
    shim = shim_dir / "claude"
    argv_file = tmp_path / "argv.txt"
    shim.write_text(
        f"#!/usr/bin/env bash\nprintf '%s\\n' \"$@\" > {str(argv_file)!r}\ncat > {str(capture_file)!r}\necho 'CLEAN'\n",
        encoding="utf-8",
    )
    shim.chmod(0o755)

    res_run = subprocess.run(
        [str(repo / "scripts" / "dev" / "review.sh"), "--reviewer", "claude", "--base", "master"],
        cwd=str(repo),
        env={"PATH": f"{shim_dir}:/usr/bin:/bin", "HOME": str(tmp_path)},
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert res_run.returncode == 0
    assert "CLEAN" in res_run.stdout
    captured = capture_file.read_text(encoding="utf-8")
    assert "+v2" in captured
    claude_argv = argv_file.read_text(encoding="utf-8").splitlines()
    assert "--permission-mode" in claude_argv and "plan" in claude_argv
    assert "--tools" in claude_argv and "Read,Grep,Glob" in claude_argv
    assert "--strict-mcp-config" in claude_argv
    assert "--mcp-config" in claude_argv and '{"mcpServers":{}}' in claude_argv
    assert "--disallowedTools" in claude_argv and "mcp__*" in claude_argv

    # Verify codex and agy shims receive read-only enforcement flags
    codex_shim = shim_dir / "codex"
    codex_argv_file = tmp_path / "codex_argv.txt"
    codex_shim.write_text(
        f"#!/usr/bin/env bash\nprintf '%s\\n' \"$@\" > {str(codex_argv_file)!r}\ncat >/dev/null\necho 'CLEAN'\n",
        encoding="utf-8",
    )
    codex_shim.chmod(0o755)
    res_codex = subprocess.run(
        [str(repo / "scripts" / "dev" / "review.sh"), "--reviewer", "codex", "--base", "master"],
        cwd=str(repo),
        env={"PATH": f"{shim_dir}:/usr/bin:/bin", "HOME": str(tmp_path)},
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert res_codex.returncode == 0
    codex_argv = codex_argv_file.read_text(encoding="utf-8").splitlines()
    for tok in ("exec", "-s", "read-only"):
        assert tok in codex_argv

    # agy shim with --model + --sandbox (NO --mode!) must fail closed with exit 2
    agy_shim = shim_dir / "agy"
    agy_shim.write_text(
        "#!/usr/bin/env bash\nif [[ \"${1:-}\" == \"--help\" ]]; then echo 'flags: --model --sandbox'; exit 0; fi\necho 'SHOULD_NOT_RUN'\n",
        encoding="utf-8",
    )
    agy_shim.chmod(0o755)
    res_agy_unsafe = subprocess.run(
        [
            str(repo / "scripts" / "dev" / "review.sh"),
            "--reviewer",
            "antigravity",
            "--base",
            "master",
        ],
        cwd=str(repo),
        env={"PATH": f"{shim_dir}:/usr/bin:/bin", "HOME": str(tmp_path)},
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert res_agy_unsafe.returncode == 2
    assert "SHOULD_NOT_RUN" not in res_agy_unsafe.stdout

    # agy shim advertising --mode + --sandbox runs with full read-only flags
    agy_argv_file = tmp_path / "agy_argv.txt"
    agy_home_file = tmp_path / "agy_home.txt"
    agy_shim.write_text(
        f"#!/usr/bin/env bash\nif [[ \"${{1:-}}\" == \"--help\" ]]; then echo 'flags: --mode --sandbox'; exit 0; fi\nprintf '%s\\0' \"$@\" > {str(agy_argv_file)!r}\nprintf '%s' \"$HOME\" > {str(agy_home_file)!r}\ncat >/dev/null\necho 'CLEAN'\n",
        encoding="utf-8",
    )
    res_agy_safe = subprocess.run(
        [
            str(repo / "scripts" / "dev" / "review.sh"),
            "--reviewer",
            "antigravity",
            "--base",
            "master",
        ],
        cwd=str(repo),
        env={"PATH": f"{shim_dir}:/usr/bin:/bin", "HOME": str(tmp_path)},
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert res_agy_safe.returncode == 0
    agy_argv = agy_argv_file.read_text(encoding="utf-8").split("\0")[:-1]
    # The prompt rides on -p= itself: agy 1.5.16 reads a bare `-p --mode`
    # as the prompt "--mode" and ignores the real one.
    assert agy_argv[0].startswith("-p=Review this unitares-governance-plugin diff")
    assert "=== git diff" in agy_argv[0]
    # Headless agy ends the run with no output if the model asks for a shell
    # (#455), so the prompt says the diff is complete and there is no shell.
    assert "There is no shell" in agy_argv[0]
    assert "-p" not in agy_argv
    assert agy_argv[1:4] == ["--mode", "plan", "--sandbox"]
    # It turns plan mode off, so it must not come back.
    assert "--disable-slash-commands" not in agy_argv
    # The reviewer never sees the caller's HOME (its ~/.gemini grants and hooks).
    agy_home = agy_home_file.read_text(encoding="utf-8")
    assert agy_home and agy_home != str(tmp_path)
    assert not Path(agy_home).exists()  # temporary HOME is removed afterwards

    # gemini shim lacking read-only flags in --help fails closed with exit 2
    gem_unsafe = shim_dir / "gemini"
    gem_unsafe.write_text(
        "#!/usr/bin/env bash\nif [[ \"${1:-}\" == \"--help\" ]]; then echo 'usage: gemini -p PROMPT'; exit 0; fi\necho 'SHOULD_NOT_RUN'\n",
        encoding="utf-8",
    )
    gem_unsafe.chmod(0o755)
    res_gem_unsafe = subprocess.run(
        [str(repo / "scripts" / "dev" / "review.sh"), "--reviewer", "gemini", "--base", "master"],
        cwd=str(repo),
        env={"PATH": f"{shim_dir}:/usr/bin:/bin", "HOME": str(tmp_path)},
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert res_gem_unsafe.returncode == 2
    assert "SHOULD_NOT_RUN" not in res_gem_unsafe.stdout
    assert "read-only" in res_gem_unsafe.stderr

    # gemini shim advertising --approval-mode + --sandbox runs with both enforced
    gem_argv_file = tmp_path / "gemini_argv.txt"
    gem_unsafe.write_text(
        f"#!/usr/bin/env bash\nif [[ \"${{1:-}}\" == \"--help\" ]]; then echo 'flags: --approval-mode --sandbox'; exit 0; fi\nprintf '%s\\n' \"$@\" > {str(gem_argv_file)!r}\ncat >/dev/null\necho 'CLEAN'\n",
        encoding="utf-8",
    )
    res_gem_safe = subprocess.run(
        [str(repo / "scripts" / "dev" / "review.sh"), "--reviewer", "gemini", "--base", "master"],
        cwd=str(repo),
        env={"PATH": f"{shim_dir}:/usr/bin:/bin", "HOME": str(tmp_path)},
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert res_gem_safe.returncode == 0
    gem_argv = gem_argv_file.read_text(encoding="utf-8").splitlines()
    assert "--approval-mode" in gem_argv and "plan" in gem_argv and "--sandbox" in gem_argv


# ---------------------------------------------------------------------------
# 6. Codex review hardening regressions (PR #434)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("lineage_state", ["rejected_coincidental", "rejected_cross_role"])
def test_recover_refuses_live_slot_overwrite_when_lineage_disposition_rejected(
    tmp_path, monkeypatch, lineage_state
):
    """A server-rejected lineage switch must not clobber the active live slot binding."""
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    monkeypatch.setenv("HOME", str(fake_home))
    ws = tmp_path / "ws"
    ws.mkdir()

    slot = f"slot-rejected-{lineage_state}"
    _write_slot_cache(fake_home, slot, uuid=UUID_C, csid=CSID_C, onboard_origin="agent")
    transcript_path = tmp_path / f"{slot}.jsonl"
    _write_transcript(
        transcript_path,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "switch"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "status": "DONE",
                "tool_calls": [
                    {
                        "name": "call_mcp_tool",
                        "args": {
                            "ServerName": '"unitares-governance"',
                            "ToolName": '"start_session"',
                            "Arguments": json.dumps(
                                {
                                    "force_new": True,
                                    "parent_agent_id": UUID_C,
                                    "spawn_reason": "explicit",
                                }
                            ),
                        },
                    }
                ],
            },
            {
                "step_index": 2,
                "type": "GENERIC",
                "status": "DONE",
                "content": json.dumps(
                    {
                        "success": True,
                        "tool": "start_session",
                        "agent_uuid": UUID_D,
                        "client_session_id": CSID_D,
                        "lineage_state": lineage_state,
                        "is_new": True,
                    }
                ),
            },
        ],
    )
    payload = {"conversationId": slot, "transcriptPath": str(transcript_path)}
    assert (
        stop_hook_event.recover_agy_identity_from_transcript(payload, workspace=ws, slot=slot)
        is False
    )
    bound = load_usable_session_for_hook(ws, json.dumps(payload))
    assert bound["uuid"] == UUID_C
    assert bound["client_session_id"] == CSID_C


def test_same_turn_double_unparented_mint_blocked_in_pretooluse_and_first_wins_in_recovery(
    tmp_path, monkeypatch
):
    """On an initially unbound slot:
    - Second unparented start_session in the same turn is denied in PreToolUse
      (both via pending-turn marker before flush and via transcript inspection).
    - If two unparented mints appear in an unbound turn's transcript, recovery
      adopts the FIRST valid mint rather than letting the duplicate override it.
    """
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    monkeypatch.setenv("HOME", str(fake_home))
    ws = tmp_path / "ws"
    ws.mkdir()

    slot = "slot-double-mint-turn1"
    call1 = _agy_pre_tool_payload(
        slot,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    call1["toolCall"]["id"] = "toolu_first"
    call2 = _agy_pre_tool_payload(
        slot,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    call2["toolCall"]["id"] = "toolu_second"

    # First unparented mint on unbound slot passes; second in same turn is denied.
    assert _run_inject_agy(call1, home_dir=fake_home) == {"decision": "allow"}
    out2 = _run_inject_agy(call2, home_dir=fake_home)
    assert out2["decision"] == "deny"
    assert "already in progress" in out2["reason"]

    # Also test transcript-based detection on a fresh unbound slot when call 1 already flushed.
    slot_tx = "slot-double-mint-tx"
    tx_path=_slot_tx_path(fake_home,slot_tx)
    _write_transcript(
        tx_path,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "turn 1"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "status": "DONE",
                "tool_calls": [
                    {
                        "name": "call_mcp_tool",
                        "args": {
                            "ServerName": '"unitares-governance"',
                            "ToolName": '"start_session"',
                            "Arguments": json.dumps({"force_new": True}),
                        },
                    }
                ],
            },
            {
                "step_index": 2,
                "type": "GENERIC",
                "status": "DONE",
                "content": json.dumps(
                    {
                        "success": True,
                        "tool": "start_session",
                        "agent_uuid": UUID_A,
                        "client_session_id": CSID_A,
                        "is_new": True,
                    }
                ),
            },
        ],
    )
    call_after_tx = _agy_pre_tool_payload(
        slot_tx,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    call_after_tx["transcriptPath"] = str(tx_path)
    out_tx = _run_inject_agy(call_after_tx, home_dir=fake_home)
    assert out_tx["decision"] == "deny"
    assert UUID_A in out_tx["reason"]
    assert CSID_A in out_tx["reason"]

    # Recovery encountering two unparented mints on an unbound slot keeps the FIRST (UUID_A).
    tx_both=_slot_tx_path(fake_home,slot_tx)
    _write_transcript(
        tx_both,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "turn 1"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "status": "DONE",
                "tool_calls": [
                    {
                        "name": "call_mcp_tool",
                        "args": {
                            "ServerName": '"unitares-governance"',
                            "ToolName": '"start_session"',
                            "Arguments": json.dumps({"force_new": True}),
                        },
                    },
                    {
                        "name": "call_mcp_tool",
                        "args": {
                            "ServerName": '"unitares-governance"',
                            "ToolName": '"start_session"',
                            "Arguments": json.dumps({"force_new": True}),
                        },
                    },
                ],
            },
            {
                "step_index": 2,
                "type": "GENERIC",
                "status": "DONE",
                "content": json.dumps(
                    {
                        "success": True,
                        "tool": "start_session",
                        "agent_uuid": UUID_A,
                        "client_session_id": CSID_A,
                        "is_new": True,
                    }
                ),
            },
            {
                "step_index": 3,
                "type": "GENERIC",
                "status": "DONE",
                "content": json.dumps(
                    {
                        "success": True,
                        "tool": "start_session",
                        "agent_uuid": UUID_B,
                        "client_session_id": CSID_B,
                        "is_new": True,
                    }
                ),
            },
        ],
    )
    rec_payload = {"conversationId": slot_tx, "transcriptPath": str(tx_both)}
    assert (
        stop_hook_event.recover_agy_identity_from_transcript(
            rec_payload, workspace=ws, slot=slot_tx
        )
        is True
    )
    bound = load_usable_session_for_hook(ws, json.dumps(rec_payload))
    assert bound["uuid"] == UUID_A
    assert bound["client_session_id"] == CSID_A


def test_agy_use_tool_gateway_handles_orchestrated_anchor_and_bare_mint_guards(tmp_path):
    """use_tool(tool_name='start_session'|'onboard') must match direct mint rules."""
    home_dir = tmp_path / "home"
    home_dir.mkdir()

    # (a) Unbound orchestrated session calling bare start_session via use_tool gets anchor injected.
    orch_env = {
        "UNITARES_ORCHESTRATED": "1",
        "UNITARES_CLIENT_SESSION_ID": "agent:/thread-gw-416",
        "UNITARES_ORCHESTRATED_OWNER_PID": "77777",
        "UNITARES_HOOK_HOST_PID": "77777",
    }
    out_dict = _run_inject_agy(
        _agy_pre_tool_payload(
            "slot-gw-orch-dict",
            args={
                "ServerName": "unitares-governance",
                "ToolName": "use_tool",
                "Arguments": {"tool_name": "start_session", "arguments": {}},
            },
        ),
        home_dir=home_dir,
        extra_env=orch_env,
    )
    assert out_dict["decision"] == "allow"
    inner_out = out_dict["overwrite"]["Arguments"]["arguments"]
    assert inner_out["client_session_id"] == "agent:/thread-gw-416"
    assert inner_out["orchestrated"] is True

    # JSON-string nested arguments preserves string type on overwrite.
    out_str = _run_inject_agy(
        _agy_pre_tool_payload(
            "slot-gw-orch-str",
            args={
                "ServerName": "unitares-governance",
                "ToolName": "use_tool",
                "Arguments": {
                    "tool_name": "onboard",
                    "arguments": json.dumps({"model_type": "gemini-4-argon"}),
                },
            },
        ),
        home_dir=home_dir,
        extra_env=orch_env,
    )
    assert out_str["decision"] == "allow"
    assert isinstance(out_str["overwrite"]["Arguments"]["arguments"], str)
    decoded_inner = json.loads(out_str["overwrite"]["Arguments"]["arguments"])
    assert decoded_inner["client_session_id"] == "agent:/thread-gw-416"
    assert decoded_inner["orchestrated"] is True

    # (b) Bound slot denies bare use_tool(start_session) and unparseable arguments fail closed.
    _write_slot_cache(home_dir, "slot-gw-bound", uuid=UUID_A, csid=CSID_A)
    out_bare = _run_inject_agy(
        _agy_pre_tool_payload(
            "slot-gw-bound",
            args={
                "ServerName": "unitares-governance",
                "ToolName": "use_tool",
                "Arguments": {"tool_name": "start_session", "arguments": {}},
            },
        ),
        home_dir=home_dir,
    )
    assert out_bare["decision"] == "deny"

    out_bad = _run_inject_agy(
        _agy_pre_tool_payload(
            "slot-gw-bound",
            args={
                "ServerName": "unitares-governance",
                "ToolName": "use_tool",
                "Arguments": {"tool_name": "start_session", "arguments": "{not-json"},
            },
        ),
        home_dir=home_dir,
    )
    assert out_bad["decision"] == "deny"


def test_install_agy_hooks_merges_into_user_hooks_json_without_claude_collision(tmp_path):
    """scripts/install_agy_hooks.py syncs hooks/agy-hooks.json into target hooks.json."""
    assert not (PLUGIN_ROOT / "hooks" / "hooks.json").exists()
    installer = PLUGIN_ROOT / "scripts" / "install_agy_hooks.py"
    assert installer.is_file() and os.access(installer, os.X_OK)

    target = tmp_path / ".gemini" / "config" / "hooks.json"
    target.parent.mkdir(parents=True)
    target.write_text(
        json.dumps({"agent-presence": {"Stop": [{"type": "command", "command": "true"}]}}),
        encoding="utf-8",
    )

    # --check fails before install
    res_check_pre = subprocess.run(
        [sys.executable, str(installer), "--target", str(target), "--check"],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert res_check_pre.returncode == 1

    # Install merges unitares-governance and preserves sibling agent-presence
    res_install = subprocess.run(
        [sys.executable, str(installer), "--target", str(target)],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert res_install.returncode == 0
    merged = json.loads(target.read_text(encoding="utf-8"))
    assert "agent-presence" in merged
    ug = merged["unitares-governance"]
    resolved_root = str(PLUGIN_ROOT.resolve())
    assert resolved_root in ug["SessionStart"][0]["command"]
    assert "${PLUGIN_ROOT" not in ug["SessionStart"][0]["command"]
    assert ug["PreToolUse"][0]["matcher"] == pre_manifest_matcher()
    assert resolved_root in ug["PreToolUse"][0]["hooks"][0]["command"]
    assert resolved_root in ug["Stop"][0]["command"]
    assert "UNITARES_AUTO_ONBOARD=" not in ug["Stop"][0]["command"]

    # --check passes after install
    res_check_post = subprocess.run(
        [sys.executable, str(installer), "--target", str(target), "--check"],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert res_check_post.returncode == 0

    # --auto-onboard prefixes SessionStart and Stop only (never PreToolUse)
    res_auto = subprocess.run(
        [sys.executable, str(installer), "--target", str(target), "--auto-onboard"],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert res_auto.returncode == 0
    auto_ug = json.loads(target.read_text(encoding="utf-8"))["unitares-governance"]
    assert auto_ug["SessionStart"][0]["command"].startswith("UNITARES_AUTO_ONBOARD=on ")
    assert auto_ug["Stop"][0]["command"].startswith("UNITARES_AUTO_ONBOARD=on ")
    assert "UNITARES_AUTO_ONBOARD=" not in auto_ug["PreToolUse"][0]["hooks"][0]["command"]

    # Symlink target is preserved (updates referent in place) and file mode is preserved.
    real_file = tmp_path / "real-hooks.json"
    real_file.write_text("{}\n", encoding="utf-8")
    real_file.chmod(0o640)
    link_file = tmp_path / "link-hooks.json"
    link_file.symlink_to(real_file)
    res_link = subprocess.run(
        [sys.executable, str(installer), "--target", str(link_file)],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert res_link.returncode == 0
    assert link_file.is_symlink()
    assert (real_file.stat().st_mode & 0o777) == 0o640
    assert "unitares-governance" in json.loads(real_file.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# 7. Claude review hardening regressions (PR #434)
# ---------------------------------------------------------------------------


def test_failed_first_mint_allows_retry_in_same_turn_without_marker_lockout(
    tmp_path, monkeypatch
):
    """If the first start_session fails on the server, a retry with a new toolCall.id
    in the same turn must be allowed once the transcript records the failed attempt."""
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    monkeypatch.setenv("HOME", str(fake_home))

    slot = "slot-retry-after-fail"
    tx_path=_slot_tx_path(fake_home,slot)
    _write_transcript(tx_path, [{"step_index": 0, "type": "USER_INPUT", "content": "start"}])

    call1 = _agy_pre_tool_payload(
        slot,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    call1["toolCall"]["id"] = "toolu_attempt_1"
    call1["transcriptPath"] = str(tx_path)

    # First attempt passes and claims the turn marker.
    assert _run_inject_agy(call1, home_dir=fake_home) == {"decision": "allow"}

    # While call 1 is still in flight (no failure recorded yet), a parallel duplicate is denied.
    call_dup = _agy_pre_tool_payload(
        slot,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    call_dup["toolCall"]["id"] = "toolu_parallel_dup"
    call_dup["transcriptPath"] = str(tx_path)
    assert _run_inject_agy(call_dup, home_dir=fake_home)["decision"] == "deny"

    # Now record call 1 finishing with a server error (no valid uuid/csid).
    _write_transcript(
        tx_path,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "start"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "status": "DONE",
                "tool_calls": [
                    {
                        "id": "toolu_attempt_1",
                        "name": "call_mcp_tool",
                        "args": {
                            "ServerName": '"unitares-governance"',
                            "ToolName": '"start_session"',
                            "Arguments": json.dumps({"force_new": True}),
                        },
                    }
                ],
            },
            {
                "step_index": 2,
                "type": "GENERIC",
                "status": "ERROR",
                "content": json.dumps({"success": False, "error": "connection timeout"}),
            },
        ],
    )

    # Retry with a new toolCall.id is allowed because attempt 1 failed without binding.
    call_retry = _agy_pre_tool_payload(
        slot,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    call_retry["toolCall"]["id"] = "toolu_attempt_2"
    call_retry["transcriptPath"] = str(tx_path)
    assert _run_inject_agy(call_retry, home_dir=fake_home) == {"decision": "allow"}

    # A third call while attempt 2 is in flight is blocked again.
    call3 = _agy_pre_tool_payload(
        slot,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    call3["toolCall"]["id"] = "toolu_attempt_3"
    call3["transcriptPath"] = str(tx_path)
    assert _run_inject_agy(call3, home_dir=fake_home)["decision"] == "deny"


def test_prior_failed_identity_resume_does_not_allow_parallel_double_start_session(
    tmp_path, monkeypatch
):
    """An earlier failed identity(resume=true) in the same turn sets baseline_failed_count=1
    so parallel unparented start_session calls A and B allow A and deny B."""
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    monkeypatch.setenv("HOME", str(fake_home))

    slot = "slot-prior-failed-identity"
    tx_path = tmp_path / "prior_identity_fail.jsonl"
    _write_transcript(
        tx_path,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "resume then mint"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "status": "DONE",
                "tool_calls": [
                    {
                        "id": "toolu_resume_fail",
                        "name": "call_mcp_tool",
                        "args": {
                            "ServerName": '"unitares-governance"',
                            "ToolName": '"identity"',
                            "Arguments": json.dumps({"resume": True}),
                        },
                    }
                ],
            },
            {
                "step_index": 2,
                "type": "GENERIC",
                "status": "DONE",
                "content": json.dumps({"success": False, "error": "no matching identity"}),
            },
        ],
    )

    call_a = _agy_pre_tool_payload(
        slot,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    call_a["toolCall"]["id"] = "toolu_start_a"
    call_a["transcriptPath"] = str(tx_path)

    call_b = _agy_pre_tool_payload(
        slot,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    call_b["toolCall"]["id"] = "toolu_start_b"
    call_b["transcriptPath"] = str(tx_path)

    assert _run_inject_agy(call_a, home_dir=fake_home) == {"decision": "allow"}
    assert _run_inject_agy(call_b, home_dir=fake_home)["decision"] == "deny"


def test_unrelated_identity_failure_after_pending_mint_does_not_unlock_second_mint(
    tmp_path, monkeypatch
):
    """If an unrelated identity(resume=true) fails AFTER a start_session mint with a
    call_id is pending in the same turn, a second start_session must still be denied."""
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    monkeypatch.setenv("HOME", str(fake_home))

    slot = "slot-unrelated-fail-after-claim"
    tx_path = tmp_path / "unrelated_fail_after_claim.jsonl"
    _write_transcript(tx_path, [{"step_index": 0, "type": "USER_INPUT", "content": "start"}])

    # Call 1 claims the turn marker with call_id="toolu_start_pending".
    call1 = _agy_pre_tool_payload(
        slot,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    call1["toolCall"]["id"] = "toolu_start_pending"
    call1["transcriptPath"] = str(tx_path)
    assert _run_inject_agy(call1, home_dir=fake_home) == {"decision": "allow"}

    # While call 1 is still in flight, an unrelated identity(resume=true) fails
    # (and even a different start_session call id failing must not match call 1).
    _write_transcript(
        tx_path,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "start"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "status": "DONE",
                "tool_calls": [
                    {
                        "id": "toolu_unrelated_identity",
                        "name": "call_mcp_tool",
                        "args": {
                            "ServerName": '"unitares-governance"',
                            "ToolName": '"identity"',
                            "Arguments": json.dumps({"resume": True}),
                        },
                    },
                    {
                        "id": "toolu_other_start",
                        "name": "call_mcp_tool",
                        "args": {
                            "ServerName": '"unitares-governance"',
                            "ToolName": '"start_session"',
                            "Arguments": json.dumps({"force_new": True}),
                        },
                    },
                ],
            },
            {
                "step_index": 2,
                "type": "GENERIC",
                "status": "DONE",
                "content": json.dumps({"success": False, "error": "not found"}),
            },
            {
                "step_index": 3,
                "type": "GENERIC",
                "status": "ERROR",
                "content": json.dumps({"success": False, "error": "other failure"}),
            },
        ],
    )

    call2 = _agy_pre_tool_payload(
        slot,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    call2["toolCall"]["id"] = "toolu_start_dup"
    call2["transcriptPath"] = str(tx_path)
    assert _run_inject_agy(call2, home_dir=fake_home)["decision"] == "deny"


def test_live_slot_denies_mismatched_parent_agent_id_and_non_session_proof_and_longest_alias(
    tmp_path,
):
    """Verify P2-2, P3-4, and P3-6 hardenings on governance_call_inject --host agy."""
    home_dir = tmp_path / "home"
    conv_id = "slot-live-parent-check"
    _write_slot_cache(home_dir, conv_id, uuid=UUID_A, csid=CSID_A)

    # Mismatched parent_agent_id != active UUID_A is denied even with spawn_reason="explicit".
    out_mismatch = _run_inject_agy(
        _agy_pre_tool_payload(
            conv_id,
            args={
                "ServerName": "unitares-governance",
                "ToolName": "start_session",
                "Arguments": {
                    "force_new": True,
                    "parent_agent_id": UUID_B,
                    "spawn_reason": "explicit",
                },
            },
        ),
        home_dir=home_dir,
    )
    assert out_mismatch["decision"] == "deny"
    assert UUID_A in out_mismatch["reason"]
    assert CSID_A in out_mismatch["reason"]
    assert 'spawn_reason="explicit"' not in out_mismatch["reason"]
    assert 'spawn_reason="subagent"' in out_mismatch["reason"]

    # P3-6: agent_id / agent_uuid alone (without client_session_id/continuity_token)
    # does NOT bypass bare-mint denial on a live bound slot.
    for weak_args in (
        {"agent_id": "some-label"},
        {"agent_uuid": UUID_A},
    ):
        out_weak = _run_inject_agy(
            _agy_pre_tool_payload(
                conv_id,
                args={
                    "ServerName": "unitares-governance",
                    "ToolName": "start_session",
                    "Arguments": weak_args,
                },
            ),
            home_dir=home_dir,
        )
        assert out_weak["decision"] == "deny", f"expected deny for {weak_args}"
        assert 'spawn_reason="explicit"' not in out_weak["reason"]

    # P3-4: longest-first alias matching resolves mcp_unitares_governance_sync_state -> sync_state
    # (never shadowed by the shorter "unitares" alias returning "governance_sync_state").
    assert (
        governance_call_inject._agy_direct_mcp_suffix("mcp_unitares_governance_sync_state")
        == "sync_state"
    )
    out_direct = _run_inject_agy(
        _agy_pre_tool_payload(
            conv_id,
            tool_name="mcp_unitares_governance_sync_state",
            args={"response_text": "check", "complexity": 0.2},
        ),
        home_dir=home_dir,
    )
    assert out_direct["decision"] == "allow"
    assert out_direct["overwrite"]["client_session_id"] == CSID_A


# ---------------------------------------------------------------------------
# 6. Antigravity decision contract (#445)
# ---------------------------------------------------------------------------
#
# Antigravity's hook reference documents `allow` as deferring to the next hook
# or the default policy, and `auto_approve` as the value that skips a prompt.
# The agy path must only ever print `allow`, `allow` + `overwrite`, or `deny`.

_AGY_ALLOWED_DECISIONS = {"allow", "deny"}
_AGY_FORBIDDEN_KEYS = {"permissionOverrides", "permissionDecision", "hookSpecificOutput"}


def _assert_agy_contract(out: dict) -> None:
    assert isinstance(out, dict), out
    assert out.get("decision") in _AGY_ALLOWED_DECISIONS, out
    assert not (_AGY_FORBIDDEN_KEYS & set(out)), out
    if out["decision"] == "deny":
        assert set(out) == {"decision", "reason"}, out
        assert isinstance(out["reason"], str) and out["reason"], out
    else:
        assert set(out) <= {"decision", "overwrite"}, out
        if "overwrite" in out:
            assert isinstance(out["overwrite"], dict) and out["overwrite"], out


def test_agy_pre_tool_use_never_emits_auto_approve_or_permission_overrides(tmp_path):
    home_dir = tmp_path / "home"
    conv_id = "agy-conv-contract"
    _write_slot_cache(home_dir, conv_id, uuid=UUID_A, csid=CSID_A)

    def mcp(server: str, tool: str, arguments: object) -> dict:
        return _agy_pre_tool_payload(
            conv_id,
            args={"ServerName": server, "ToolName": tool, "Arguments": arguments},
        )

    payloads: list[dict | str] = [
        "",
        "not json",
        "[]",
        "{}",
        json.dumps({"toolCall": "not-a-dict"}),
        _agy_pre_tool_payload(conv_id, tool_name="run_command", args={"CommandLine": "ls"}),
        mcp("github", "create_issue", {"title": "x"}),
        mcp("unitares-governance-shadow", "start_session", {"force_new": True}),
        mcp("unitares-governance", "sync_state", {"response_text": "ok"}),
        mcp("unitares-governance", "sync_state", json.dumps({"response_text": "ok"})),
        mcp("unitares-governance", "sync_state", {"client_session_id": CSID_A}),
        mcp("unitares-governance", "sync_state", {"client_session_id": CSID_B}),
        mcp("unitares-governance", "start_session", {}),
        mcp("unitares-governance", "start_session", "{not json"),
        mcp("unitares-governance", "identity", {}),
        mcp("unitares-governance", "unknown_tool", {"x": 1}),
        mcp("unitares-governance", "use_tool", {"tool_name": "start_session", "arguments": {}}),
        mcp("unitares-governance", "use_tool", {"tool_name": "start_session", "arguments": "{bad"}),
        mcp("unitares-governance", "use_tool", {"tool_name": "sync_state", "arguments": {}}),
        _agy_pre_tool_payload(
            conv_id, tool_name="mcp_unitares-governance_sync_state", args={"response_text": "d"}
        ),
        _agy_pre_tool_payload(
            conv_id, tool_name="mcp_unitares-governance_start_session", args={}
        ),
    ]
    seen: set[str] = set()
    for payload in payloads:
        for via_hook in (False, True):
            out = _run_inject_agy(payload, home_dir=home_dir, via_hook=via_hook)
            _assert_agy_contract(out)
            seen.add("overwrite" if "overwrite" in out else out["decision"])
    # The sweep must reach every response shape, or it proves nothing.
    assert seen == {"allow", "overwrite", "deny"}, seen

    # The rewrite keeps every unrelated argument (overwrite is a shallow merge
    # into toolCall.args, so Arguments is replaced wholesale).
    rewrite = _run_inject_agy(
        mcp("unitares-governance", "sync_state", {"response_text": "r", "complexity": 0.2}),
        home_dir=home_dir,
    )
    assert rewrite["overwrite"]["Arguments"] == {
        "response_text": "r",
        "complexity": 0.2,
        "client_session_id": CSID_A,
    }


@pytest.mark.parametrize("helper", ["missing", "silent", "crash"])
def test_agy_wrapper_fallback_prints_plain_allow(tmp_path, helper):
    """The shell wrapper prints `allow` itself when the helper gives nothing."""
    root = tmp_path / "plugin"
    (root / "hooks").mkdir(parents=True)
    (root / "scripts").mkdir()
    wrapper = root / "hooks" / "pre-governance-call"
    wrapper.write_text(
        (PLUGIN_ROOT / "hooks" / "pre-governance-call").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    wrapper.chmod(0o755)
    helper_path = root / "scripts" / "governance_call_inject.py"
    if helper == "silent":
        helper_path.write_text("", encoding="utf-8")
    elif helper == "crash":
        helper_path.write_text("raise SystemExit(3)\n", encoding="utf-8")

    # On a bound slot the real helper denies a bare start_session, so plain
    # `allow` here can only come from the wrapper's own fallback.
    home_dir = tmp_path / "home"
    conv_id = "agy-conv-wrapper"
    _write_slot_cache(home_dir, conv_id, uuid=UUID_A, csid=CSID_A)
    payload = _agy_pre_tool_payload(
        conv_id,
        args={"ServerName": "unitares-governance", "ToolName": "start_session", "Arguments": {}},
    )
    real = _run_inject_agy(payload, home_dir=home_dir, via_hook=True)
    assert real["decision"] == "deny", real
    res = subprocess.run(
        [str(wrapper), "--host", "agy"],
        input=json.dumps(payload),
        env={"PATH": "/usr/bin:/bin:/usr/local/bin", "HOME": str(home_dir)},
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert res.returncode == 0, res.stderr
    out = json.loads(res.stdout)
    assert out == {"decision": "allow"}
    _assert_agy_contract(out)


def pre_manifest_matcher() -> str:
    manifest = json.loads((PLUGIN_ROOT / "hooks" / "agy-hooks.json").read_text(encoding="utf-8"))
    return manifest["unitares-governance"]["PreToolUse"][0]["matcher"]


# ---------------------------------------------------------------------------
# 7. Eager MCP dispatch coverage and unreadable identity Arguments (#445)
# ---------------------------------------------------------------------------


def test_agy_matcher_covers_eager_governance_names_and_rejects_lookalikes():
    import re

    from governance_call_inject import (
        ANCHORED_MINT_SUFFIXES,
        IDENTITY_ASSERT_SUFFIXES,
        INJECT_SUFFIXES,
        _agy_direct_mcp_suffix,
        agy_pre_tool_use_matcher,
    )
    from governance_tool_name import governance_server_aliases

    matcher = pre_manifest_matcher()
    assert matcher == agy_pre_tool_use_matcher()
    assert "\\" not in matcher  # plain characters only
    pattern = re.compile(matcher)
    handled = INJECT_SUFFIXES | ANCHORED_MINT_SUFFIXES | IDENTITY_ASSERT_SUFFIXES

    assert pattern.search("call_mcp_tool")
    # Every eager name the matcher admits resolves, in the helper, to the
    # same handled suffix: the manifest and the handler agree.
    for server in governance_server_aliases("agy"):
        for suffix in handled:
            name = f"mcp_{server}_{suffix}"
            assert pattern.search(name), name
            assert _agy_direct_mcp_suffix(name) == suffix, name

    for name in (
        "run_command",
        "xcall_mcp_tool",
        "call_mcp_tool_x",
        "mcp_github_create_issue",
        "mcp_anima_get_state",
        "mcp_unitares-governance-shadow_sync_state",
        "mcp_unitares-governance_sync_statex",
        "mcp_unitares-governance_delete_everything",
        "mcp__unitares-governance__sync_state",
        "xmcp_unitares-governance_sync_state",
    ):
        assert not pattern.search(name), name


def test_agy_eager_mint_on_bound_slot_is_denied(tmp_path):
    home_dir = tmp_path / "home"
    conv_id = "agy-conv-eager"
    _write_slot_cache(home_dir, conv_id, uuid=UUID_A, csid=CSID_A)
    out = _run_inject_agy(
        _agy_pre_tool_payload(
            conv_id, tool_name="mcp_unitares-governance_start_session", args={}
        ),
        home_dir=home_dir,
        via_hook=True,
    )
    assert out["decision"] == "deny", out


@pytest.mark.parametrize("tool", ["start_session", "onboard", "identity", "use_tool"])
@pytest.mark.parametrize("arguments", ["{not json", "[1, 2]", "42", ["list"]])
@pytest.mark.parametrize("bound", [True, False])
def test_agy_unreadable_identity_arguments_are_denied(tmp_path, tool, arguments, bound):
    home_dir = tmp_path / "home"
    conv_id = "agy-conv-unreadable"
    if bound:
        _write_slot_cache(home_dir, conv_id, uuid=UUID_A, csid=CSID_A)
    out = _run_inject_agy(
        _agy_pre_tool_payload(
            conv_id,
            args={"ServerName": "unitares-governance", "ToolName": tool, "Arguments": arguments},
        ),
        home_dir=home_dir,
        via_hook=True,
    )
    assert out["decision"] == "deny", out
    assert "unreadable Arguments" in out["reason"]
    _assert_agy_contract(out)


def test_agy_unreadable_arguments_keep_neutral_path_off_identity(tmp_path):
    home_dir = tmp_path / "home"
    conv_id = "agy-conv-unreadable-neutral"
    _write_slot_cache(home_dir, conv_id, uuid=UUID_A, csid=CSID_A)
    for server, tool in (
        ("unitares-governance", "sync_state"),
        ("unitares-governance", "unknown_tool"),
        ("github", "start_session"),
        ("unitares-governance-shadow", "start_session"),
    ):
        out = _run_inject_agy(
            _agy_pre_tool_payload(
                conv_id,
                args={"ServerName": server, "ToolName": tool, "Arguments": "{not json"},
            ),
            home_dir=home_dir,
        )
        assert out == {"decision": "allow"}, (server, tool, out)


def test_agy_json_null_arguments_behave_like_absent_arguments(tmp_path):
    home_dir = tmp_path / "home"
    conv_id = "agy-conv-null-args"
    unbound = _run_inject_agy(
        _agy_pre_tool_payload(
            conv_id,
            args={"ServerName": "unitares-governance", "ToolName": "start_session", "Arguments": "null"},
        ),
        home_dir=home_dir,
    )
    _assert_agy_contract(unbound)
    assert unbound["decision"] == "allow", unbound

    _write_slot_cache(home_dir, conv_id, uuid=UUID_A, csid=CSID_A)
    bound = _run_inject_agy(
        _agy_pre_tool_payload(
            conv_id,
            args={"ServerName": "unitares-governance", "ToolName": "start_session", "Arguments": "null"},
        ),
        home_dir=home_dir,
    )
    assert bound["decision"] == "deny", bound


def test_same_turn_mint_guard_blocks_duplicate_across_mid_turn_system_message(
    tmp_path, monkeypatch
):
    """Mid-turn Antigravity SYSTEM_MESSAGE entries (reminders, async [Message], preambles)
    must neither hide a completed earlier start_session nor advance turn_boundary_step to
    unlock a pending in-turn mint marker."""
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    monkeypatch.setenv("HOME", str(fake_home))

    # (a) First start_session already flushed in transcript, followed by mid-turn SYSTEM_MESSAGEs.
    slot_flushed = "slot-midturn-sysmsg-flushed"
    tx_flushed = _slot_tx_path(fake_home, slot_flushed)
    _write_transcript(
        tx_flushed,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "turn 1"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "status": "DONE",
                "tool_calls": [
                    {
                        "id": "toolu_mint_1",
                        "name": "call_mcp_tool",
                        "args": {
                            "ServerName": '"unitares-governance"',
                            "ToolName": '"start_session"',
                            "Arguments": json.dumps({"force_new": True}),
                        },
                    }
                ],
            },
            {
                "step_index": 2,
                "type": "GENERIC",
                "status": "DONE",
                "content": json.dumps(
                    {
                        "success": True,
                        "tool": "start_session",
                        "agent_uuid": UUID_A,
                        "client_session_id": CSID_A,
                        "is_new": True,
                    }
                ),
            },
            {
                "step_index": 3,
                "type": "SYSTEM_MESSAGE",
                "content": "Reminder: work efficiently...",
            },
            {
                "step_index": 4,
                "type": "SYSTEM_MESSAGE",
                "content": "[Message] async subagent update",
            },
            {
                "step_index": 5,
                "type": "PLANNER_RESPONSE",
                "status": "DONE",
                "tool_calls": [{"name": "read_file", "args": {"Path": '"a.py"'}}],
            },
            {"step_index": 6, "type": "GENERIC", "status": "DONE", "content": "contents"},
        ],
    )
    dup_after_flushed = _agy_pre_tool_payload(
        slot_flushed,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    dup_after_flushed["toolCall"]["id"] = "toolu_mint_2"
    dup_after_flushed["transcriptPath"] = str(tx_flushed)
    out_flushed = _run_inject_agy(dup_after_flushed, home_dir=fake_home)
    assert out_flushed["decision"] == "deny"
    assert UUID_A in out_flushed["reason"]
    assert CSID_A in out_flushed["reason"]

    # (b) Pending in-turn mint marker written before a mid-turn SYSTEM_MESSAGE arrives:
    # turn_boundary_step stays anchored to USER_INPUT (step 0), so Call 2 is still denied.
    slot_pending = "slot-midturn-sysmsg-pending"
    tx_pending = _slot_tx_path(fake_home, slot_pending)
    _write_transcript(
        tx_pending,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "turn 1"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "status": "DONE",
                "tool_calls": [{"name": "read_file", "args": {"Path": '"schema.json"'}}],
            },
            {"step_index": 2, "type": "GENERIC", "status": "DONE", "content": "{}"},
        ],
    )
    call1 = _agy_pre_tool_payload(
        slot_pending,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    call1["toolCall"]["id"] = "toolu_pending_1"
    call1["transcriptPath"] = str(tx_pending)
    assert _run_inject_agy(call1, home_dir=fake_home) == {"decision": "allow"}

    # Before call1's GENERIC result flushes, a mid-turn SYSTEM_MESSAGE lands in transcript.jsonl.
    _write_transcript(
        tx_pending,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "turn 1"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "status": "DONE",
                "tool_calls": [{"name": "read_file", "args": {"Path": '"schema.json"'}}],
            },
            {"step_index": 2, "type": "GENERIC", "status": "DONE", "content": "{}"},
            {
                "step_index": 3,
                "type": "SYSTEM_MESSAGE",
                "content": "Reminder: work efficiently...",
            },
        ],
    )
    call2 = _agy_pre_tool_payload(
        slot_pending,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    call2["toolCall"]["id"] = "toolu_pending_2"
    call2["transcriptPath"] = str(tx_pending)
    out_pending = _run_inject_agy(call2, home_dir=fake_home)
    assert out_pending["decision"] == "deny"
    assert "already in progress" in out_pending["reason"]

    # (c) PLANNER_RESPONSE(no tool_calls) -> host Stop-hook block SYSTEM_MESSAGE -> retry mint:
    # the blocked Stop did NOT end the turn, so a second unparented start_session is denied.
    slot_stop_blk = "slot-midturn-stop-hook-blocked"
    tx_stop_blk = _slot_tx_path(fake_home, slot_stop_blk)
    _write_transcript(
        tx_stop_blk,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "turn 1"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "status": "DONE",
                "tool_calls": [
                    {
                        "id": "toolu_blk_1",
                        "name": "call_mcp_tool",
                        "args": {
                            "ServerName": '"unitares-governance"',
                            "ToolName": '"start_session"',
                            "Arguments": json.dumps({"force_new": True}),
                        },
                    }
                ],
            },
            {
                "step_index": 2,
                "type": "GENERIC",
                "status": "DONE",
                "content": json.dumps(
                    {
                        "success": True,
                        "tool": "start_session",
                        "agent_uuid": UUID_A,
                        "client_session_id": CSID_A,
                        "is_new": True,
                    }
                ),
            },
            {
                "step_index": 3,
                "type": "PLANNER_RESPONSE",
                "status": "DONE",
                "content": "Trying to finish turn before reading board.",
            },
            {
                "step_index": 4,
                "type": "SYSTEM_MESSAGE",
                "content": (
                    "The following is a <SYSTEM_MESSAGE> not actually sent by the user. "
                    "It is provided by the system as important information to pay attention to.\n\n"
                    "<SYSTEM_MESSAGE>\n"
                    "Stop hook blocked termination: [board] new messages call on you; read_board before ending your turn\n"
                    "</SYSTEM_MESSAGE>"
                ),
            },
        ],
    )
    dup_after_blk = _agy_pre_tool_payload(
        slot_stop_blk,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    dup_after_blk["toolCall"]["id"] = "toolu_blk_2"
    dup_after_blk["transcriptPath"] = str(tx_stop_blk)
    out_blk = _run_inject_agy(dup_after_blk, home_dir=fake_home)
    assert out_blk["decision"] == "deny"
    assert UUID_A in out_blk["reason"]
    assert CSID_A in out_blk["reason"]

    # Monotonic '>' guard on pending-mint marker: a lower or equal turn_boundary_step
    # (e.g. marker has turn_boundary_step=5, transcript has boundary=0) must NOT unlock
    # a second concurrent mint, whereas strictly advancing boundary (6 > 5) unlocks.
    slot_mono = "conv-monotonic-marker"
    tx_mono = _slot_tx_path(fake_home, slot_mono)
    tx_mono.write_text(
        json.dumps({"step_index": 0, "type": "USER_INPUT", "content": "start"}) + "\n"
    )
    marker_file = fake_home / ".unitares" / f".agy-turn-mint-{slot_mono}.json"
    marker_file.parent.mkdir(parents=True, exist_ok=True)
    marker_file.write_text(
        json.dumps(
            {
                "ts": time.time(),
                "turn_boundary_step": 5,
                "tool_call_id": "toolu_first",
                "baseline_failed_count": 0,
            }
        )
    )
    marker_file.chmod(0o600)
    mono_payload = _agy_pre_tool_payload(
        slot_mono,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    mono_payload["toolCall"]["id"] = "toolu_second"
    mono_payload["transcriptPath"] = str(tx_mono)
    out_mono_deny = _run_inject_agy(mono_payload, home_dir=fake_home)
    assert out_mono_deny["decision"] == "deny"

    tx_mono.write_text(
        "\n".join(
            [
                json.dumps({"step_index": 0, "type": "USER_INPUT", "content": "t1"}),
                json.dumps({"step_index": 5, "type": "PLANNER_RESPONSE", "content": "done"}),
                json.dumps(
                    {"step_index": 6, "type": "SYSTEM_MESSAGE", "content": "[Message] wake"}
                ),
            ]
        )
        + "\n"
    )
    # Wakeup stops at step 6 (> 5), unlocking the prior turn's marker.
    out_mono_allow = _run_inject_agy(mono_payload, home_dir=fake_home)
    assert out_mono_allow["decision"] == "allow"

    # Marker written when prev_boundary is None (truncated >2 MB turn) records
    # max(step_idx, last_transcript_step) and unlocks once the next turn's USER_INPUT
    # has turn_boundary_step > last_step; >30m markers expire normally even on corrupt
    # turns; and unverified candidate denials omit recommending a potentially second-place UUID.
    slot_trunc_m = "conv-trunc-last-step"
    tx_trunc_m = _slot_tx_path(fake_home, slot_trunc_m)
    tx_trunc_m.write_text(
        json.dumps({"step_index": 40, "type": "GENERIC", "content": "tail"}) + "\n"
    )
    trunc_m_payload = _agy_pre_tool_payload(
        slot_trunc_m,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    trunc_m_payload["toolCall"]["id"] = "toolu_t1"
    trunc_m_payload["stepIdx"] = 42
    trunc_m_payload["transcriptPath"] = str(tx_trunc_m)
    assert _run_inject_agy(trunc_m_payload, home_dir=fake_home)["decision"] == "allow"
    marker_trunc_m = fake_home / ".unitares" / f".agy-turn-mint-{slot_trunc_m}.json"
    saved_marker = json.loads(marker_trunc_m.read_text())
    assert saved_marker["last_step"] == 42

    # Simulate truncated turn 1 marker (turn_boundary_step=None, last_step=42):
    # USER_INPUT(42) is not > 42 -> denied; USER_INPUT(43) is > 42 -> allowed.
    marker_trunc_m.write_text(json.dumps({**saved_marker, "turn_boundary_step": None}))
    trunc_m_payload["toolCall"]["id"] = "toolu_t2"
    tx_trunc_m.write_text(
        json.dumps({"step_index": 42, "type": "USER_INPUT", "content": "same"}) + "\n"
    )
    assert _run_inject_agy(trunc_m_payload, home_dir=fake_home)["decision"] == "deny"
    tx_trunc_m.write_text(
        json.dumps({"step_index": 43, "type": "USER_INPUT", "content": "next turn"}) + "\n"
    )
    assert _run_inject_agy(trunc_m_payload, home_dir=fake_home)["decision"] == "allow"

    slot_expired_corrupt = "conv-expired-corrupt-ttl"
    tx_exp_corrupt = _slot_tx_path(fake_home, slot_expired_corrupt)
    tx_exp_corrupt.write_bytes(
        b'{"step_index":0,"type":"USER_INPUT","content":"t1"}\n'
        b"{corrupt_line\n"
        b'{"step_index":2,"type":"PLANNER_RESPONSE","content":"turn 1"}\n'
    )
    marker_exp = fake_home / ".unitares" / f".agy-turn-mint-{slot_expired_corrupt}.json"
    marker_exp.write_text(
        json.dumps(
            {
                "ts": time.time() - 7200,
                "turn_boundary_step": 0,
                "last_step": 1,
                "tool_call_id": "toolu_old",
                "baseline_failed_count": 0,
            }
        )
    )
    marker_exp.chmod(0o600)
    exp_payload = _agy_pre_tool_payload(
        slot_expired_corrupt,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    exp_payload["toolCall"]["id"] = "toolu_retry_after_30m"
    exp_payload["transcriptPath"] = str(tx_exp_corrupt)
    assert _run_inject_agy(exp_payload, home_dir=fake_home)["decision"] == "allow"

    slot_unverified_cand = "conv-unverified-cand-deny"
    tx_unv_cand = _slot_tx_path(fake_home, slot_unverified_cand)
    tx_unv_cand.write_bytes(
        b'{"step_index":0,"type":"USER_INPUT","content":"t1"}\n'
        b"{corrupt_first_mint\n"
        + (
            json.dumps(
                {
                    "step_index": 2,
                    "type": "PLANNER_RESPONSE",
                    "tool_calls": [
                        {
                            "name": "call_mcp_tool",
                            "args": {
                                "ServerName": '"unitares-governance"',
                                "ToolName": '"start_session"',
                                "Arguments": '{"force_new":true}',
                            },
                        }
                    ],
                }
            )
            + "\n"
            + json.dumps(
                {
                    "step_index": 3,
                    "type": "GENERIC",
                    "status": "DONE",
                    "content": json.dumps(
                        {
                            "success": True,
                            "tool": "start_session",
                            "agent_uuid": UUID_B,
                            "client_session_id": CSID_B,
                        }
                    ),
                }
            )
            + "\n"
        ).encode("utf-8")
    )
    unv_payload = _agy_pre_tool_payload(
        slot_unverified_cand,
        args={
            "ServerName": "unitares-governance",
            "ToolName": "start_session",
            "Arguments": {"force_new": True},
        },
    )
    unv_payload["toolCall"]["id"] = "toolu_third"
    unv_payload["transcriptPath"] = str(tx_unv_cand)
    out_unv = _run_inject_agy(unv_payload, home_dir=fake_home)
    assert out_unv["decision"] == "deny"
    assert UUID_B not in out_unv["reason"]
    assert CSID_B not in out_unv["reason"]


def test_agy_edit_hook_event_normalizes_paths_and_requires_identity(tmp_path):
    from scripts import edit_hook_event

    ws = tmp_path / "repo"
    ws.mkdir()
    ev = edit_hook_event.normalize_edit_hook(
        {
            "conversationId": "agy-conv-1",
            "workspacePaths": [str(ws)],
            "toolCall": {
                "id": "call-edit-1",
                "name": "write_file",
                "args": {"Path": '"src/app.py"'},
            },
        },
        host="agy",
    )
    assert ev.host == "agy"
    assert ev.session_id == "agy-conv-1"
    assert ev.tool_name == "write_file"
    assert ev.tool_use_id == "call-edit-1"
    assert ev.paths == (str(ws / "src/app.py"),)

    ev_target = edit_hook_event.normalize_edit_hook(
        {
            "conversation_id": "agy-conv-2",
            "toolCall": {
                "id": "call-edit-2",
                "name": "edit_file",
                "args": {"TargetFile": str(ws / "other.py")},
            },
        },
        host="agy",
    )
    assert ev_target.paths == (str(ws / "other.py"),)

    with pytest.raises(edit_hook_event.EditHookPayloadError, match="conversationId"):
        edit_hook_event.normalize_edit_hook(
            {"toolCall": {"id": "c1", "name": "edit_file", "args": {"Path": "/tmp/x.py"}}},
            host="agy",
        )

    ev_step = edit_hook_event.normalize_edit_hook(
        {
            "conversationId": "agy-conv-step",
            "stepIdx": 7,
            "workspacePaths": [str(ws)],
            "toolCall": {
                "name": "write_to_file",
                "args": {"TargetFile": "new_file.py"},
            },
        },
        host="agy",
    )
    assert ev_step.tool_name == "write_to_file"
    assert ev_step.tool_use_id == "step:7"
    assert ev_step.paths == (str(ws / "new_file.py"),)

    hooks_manifest = json.loads((PLUGIN_ROOT / "hooks" / "agy-hooks.json").read_text(encoding="utf-8"))
    import re
    for tool in ("edit_file", "write_file", "write_to_file", "replace_file_content", "multi_replace_file_content"):
        assert re.search(hooks_manifest["unitares-governance"]["PreToolUse"][1]["matcher"], tool), tool
        assert re.search(hooks_manifest["unitares-governance"]["PostToolUse"][0]["matcher"], tool), tool

    # Trailing literal space in unquoted/quoted TargetFile is preserved, not trimmed
    ev_space = edit_hook_event.normalize_edit_hook(
        {
            "conversationId": "agy-conv-space",
            "stepIdx": 8,
            "workspacePaths": [str(ws)],
            "toolCall": {"name": "edit_file", "args": {"TargetFile": "space.py "}},
        },
        host="agy",
    )
    assert ev_space.paths == (str(ws / "space.py "),)

    # PreToolUse with both toolCall.id and stepIdx matches PostToolUse with only stepIdx
    ev_pre = edit_hook_event.normalize_edit_hook(
        {
            "conversationId": "agy-conv-key",
            "stepIdx": 12,
            "workspacePaths": [str(ws)],
            "toolCall": {"id": "call-xyz", "name": "edit_file", "args": {"Path": "tracked.py"}},
        },
        host="agy",
    )
    ev_post = edit_hook_event.normalize_edit_hook(
        {
            "conversationId": "agy-conv-key",
            "stepIdx": 12,
            "workspacePaths": [str(ws)],
            "toolCall": {"name": "edit_file", "args": {"Path": "tracked.py"}},
        },
        host="agy",
    )
    assert ev_pre.tool_use_id == ev_post.tool_use_id == "step:12"


def test_agy_pre_edit_and_post_edit_release_hooks(tmp_path):
    from http.server import BaseHTTPRequestHandler, HTTPServer
    import threading

    ws = tmp_path / "ws"
    ws.mkdir()
    gemini_cfg = tmp_path / "gemini-cfg"
    gemini_cfg.mkdir()
    home_dir = tmp_path / "home"
    home_dir.mkdir()
    target_file = ws / "tracked.py"
    target_file.write_text("x = 1\n")

    events: list[tuple[str, dict]] = []
    held_mode = {"contend": False}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
            events.append((self.path, body))
            if self.path == "/v1/lease/acquire" and held_mode["contend"]:
                resp = {
                    "ok": False,
                    "error": "held_by_other",
                    "surface_id": body.get("surface_id"),
                    "blocking_lease_id": "lease-other-99",
                    "held_by_uuid": "other-agent-uuid",
                    "expires_at": "2099-01-01T00:00:00Z",
                }
                raw = json.dumps(resp).encode("utf-8")
                self.send_response(409)
            elif self.path == "/v1/lease/acquire":
                resp = {
                    "ok": True,
                    "lease": {
                        "lease_id": "lease-agy-1",
                        "surface_id": body.get("surface_id"),
                        "expires_at": "2099-01-01T00:00:00Z",
                    },
                }
                raw = json.dumps(resp).encode("utf-8")
                self.send_response(200)
            elif self.path == "/v1/lease/release":
                raw = json.dumps({"ok": True}).encode("utf-8")
                self.send_response(200)
            else:
                raw = json.dumps({"ok": False}).encode("utf-8")
                self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base_url = f"http://127.0.0.1:{server.server_port}"
        env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": str(home_dir),
            "UNITARES_LEASE_PLANE_URL": base_url,
            "LEASE_PLANE_BEARER_TOKEN": "test-bearer",
            "UNITARES_ALLOW_INSECURE_LOOPBACK_LEASE_HTTP": "1",
            # Leases only: without a server URL a notice would ask the default one.
            "UNITARES_FILE_CLAIM_NOTICES": "off",
        }
        payload = {
            "conversationId": "agy-conv-live",
            "workspacePaths": [str(ws)],
            "toolCall": {
                "id": "call-agy-live-1",
                "name": "edit_file",
                "args": {"Path": "tracked.py"},
            },
        }
        pre_hook = str(PLUGIN_ROOT / "hooks" / "pre-edit")
        post_hook = str(PLUGIN_ROOT / "hooks" / "post-edit-release")

        # 1. Uncontended acquire -> JSON allow, exit 0
        res_allow = subprocess.run(
            [pre_hook, "--host", "agy"],
            input=json.dumps(payload),
            cwd=str(gemini_cfg),
            env=env,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        assert res_allow.returncode == 0, res_allow.stderr
        out_allow = json.loads(res_allow.stdout)
        assert out_allow == {"decision": "allow"}
        _assert_agy_contract(out_allow)
        assert any(p == "/v1/lease/acquire" for p, _ in events)

        # 2. Release on PostToolUse -> releases lease and prints {}
        res_rel = subprocess.run(
            [post_hook, "--host", "agy"],
            input=json.dumps(payload),
            cwd=str(gemini_cfg),
            env=env,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        assert res_rel.returncode == 0, res_rel.stderr
        assert json.loads(res_rel.stdout) == {}
        assert any(p == "/v1/lease/release" and b.get("lease_id") == "lease-agy-1" for p, b in events)

        # 3. Contended acquire (held_by_other) -> JSON deny (exit 0), no auto_approve
        held_mode["contend"] = True
        payload["toolCall"]["id"] = "call-agy-live-2"
        res_deny = subprocess.run(
            [pre_hook, "--host", "agy"],
            input=json.dumps(payload),
            cwd=str(gemini_cfg),
            env=env,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        assert res_deny.returncode == 0, res_deny.stderr
        out_deny = json.loads(res_deny.stdout)
        assert out_deny["decision"] == "deny"
        assert "held by another agent" in out_deny["reason"]
        _assert_agy_contract(out_deny)
        # Early deny rollback cleans up the agy-*.lock sidecar without leaving litter
        assert list((home_dir / ".unitares" / "file-lease-state").rglob("*.lock")) == []

        # 4. Corrupt stdin -> fail-open JSON allow, exit 0
        res_corrupt = subprocess.run(
            [pre_hook, "--host", "agy"],
            input="{not-json",
            cwd=str(gemini_cfg),
            env=env,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        assert res_corrupt.returncode == 0
        assert json.loads(res_corrupt.stdout) == {"decision": "allow"}

        # Required mode denies instead of failing open when payload/relative path is invalid
        req_env = {**env, "UNITARES_FILE_LEASES_REQUIRED": "1"}
        res_req_deny = subprocess.run(
            [pre_hook, "--host", "agy"],
            input=json.dumps(
                {
                    "conversationId": "agy-conv-rel",
                    "stepIdx": 9,
                    "toolCall": {"name": "edit_file", "args": {"Path": "rel_only.py"}},
                }
            ),
            cwd=str(gemini_cfg),
            env=req_env,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        assert res_req_deny.returncode == 0
        out_req = json.loads(res_req_deny.stdout)
        assert out_req["decision"] == "deny"
        assert "relative" in out_req["reason"].lower() or "absolute path" in out_req["reason"].lower()
        _assert_agy_contract(out_req)

        # 5. Documented stepIdx-only write_to_file + failed PostToolUse error still releases lease
        held_mode["contend"] = False
        events.clear()
        step_payload = {
            "conversationId": "agy-conv-step-live",
            "stepIdx": 42,
            "workspacePaths": [str(ws)],
            "toolCall": {
                "name": "write_to_file",
                "args": {"TargetFile": "tracked.py"},
            },
        }
        res_step_pre = subprocess.run(
            [pre_hook, "--host", "agy"],
            input=json.dumps(step_payload),
            cwd=str(gemini_cfg),
            env=env,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        assert res_step_pre.returncode == 0
        assert json.loads(res_step_pre.stdout) == {"decision": "allow"}
        assert any(p == "/v1/lease/acquire" for p, _ in events)

        step_fail_post = {**step_payload, "error": "edit conflict"}
        res_step_post = subprocess.run(
            [post_hook, "--host", "agy"],
            input=json.dumps(step_fail_post),
            cwd=str(gemini_cfg),
            env=env,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        assert res_step_post.returncode == 0
        assert json.loads(res_step_post.stdout) == {}
        assert any(p == "/v1/lease/release" and b.get("lease_id") == "lease-agy-1" for p, b in events)
    finally:
        server.shutdown()
        server.server_close()


def test_file_lease_state_is_isolated_across_hosts_when_ids_coincide(tmp_path):
    from scripts import edit_hook_event, file_lease_hook

    ws = tmp_path / "repo"
    ws.mkdir()
    claude_ev = edit_hook_event.EditHookEvent(
        host="claude", session_id="shared-slot", tool_name="Edit", tool_use_id="shared-id", paths=(str(ws / "a.py"),)
    )
    agy_ev = edit_hook_event.EditHookEvent(
        host="agy", session_id="shared-slot", tool_name="edit_file", tool_use_id="shared-id", paths=(str(ws / "a.py"),)
    )
    claude_holder = file_lease_hook._holder_uuid(ws, claude_ev, {})
    agy_holder = file_lease_hook._holder_uuid(ws, agy_ev, {})
    assert claude_holder != agy_holder
    state = {
        "version": file_lease_hook.STATE_VERSION,
        "slot": "shared-slot",
        "workspace": str(ws.resolve()),
        "tool_use_id": "shared-id",
        "holder_uuid": claude_holder,
        "leases": {},
        "pending_acquires": {},
    }
    assert file_lease_hook._state_is_bound(
        state, workspace=ws, slot="shared-slot", tool_use_id="shared-id", host="claude"
    )
    assert not file_lease_hook._state_is_bound(
        state, workspace=ws, slot="shared-slot", tool_use_id="shared-id", host="agy"
    )
    # Stored host field mismatch is also rejected even if holder_uuid were shared
    hosted_state = {**state, "host": "claude", "holder_uuid": "33333333-3333-4333-8333-333333333333"}
    assert file_lease_hook._state_is_bound(
        hosted_state, workspace=ws, slot="shared-slot", tool_use_id="shared-id", host="claude"
    )
    assert not file_lease_hook._state_is_bound(
        hosted_state, workspace=ws, slot="shared-slot", tool_use_id="shared-id", host="agy"
    )
    # Per-edit state path for agy is namespaced away from claude/codex
    assert (
        file_lease_hook._state_path(ws, "shared-slot", "shared-id", host="agy")
        != file_lease_hook._state_path(ws, "shared-slot", "shared-id", host="claude")
    )
    # Multi-root workspacePaths: second mount is resolved when target lies inside it
    non_git_mount = tmp_path / "notes"
    non_git_mount.mkdir()
    git_mount = tmp_path / "repo-mount"
    git_mount.mkdir()
    target_in_second = git_mount / "sub.py"
    target_in_second.write_text("y = 2\n", encoding="utf-8")
    multi_stdin = json.dumps(
        {
            "conversationId": "agy-multi",
            "stepIdx": 3,
            "workspacePaths": [str(non_git_mount), str(git_mount)],
            "toolCall": {"name": "edit_file", "args": {"Path": str(target_in_second)}},
        }
    )
    assert file_lease_hook._resolve_workspace(str(non_git_mount), "agy", multi_stdin) == git_mount.resolve()
