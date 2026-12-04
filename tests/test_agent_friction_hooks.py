"""Regression tests for agent-side hook and file-lease UX fixes."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import file_lease_hook  # noqa: E402
import governance_call_inject  # noqa: E402
import stop_hook_event  # noqa: E402
from binding_activity import touch as touch_binding_activity  # noqa: E402


UUID_A = "0f4b42f4-6415-4ff5-bd84-b22533ecc96a"
CSID_A = "agent-0f4b42f4-641-active"
UUID_B = "5d79c3c6-f417-4840-a426-259a99b60497"
CSID_B = "agent-5d79c3c6-f41-handoff"
CSID_A2 = "agent-0f4b42f4-641-rebound"


def _write_slot_session(
    workspace: Path,
    slot: str,
    *,
    uuid: str,
    csid: str,
    continuity_token: str = "tok-secret-never-leak",
    mtime: float | None = None,
) -> Path:
    safe = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in slot)[:64]
    path = workspace / ".unitares" / f"session-{safe}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {
                "uuid": uuid,
                "client_session_id": csid,
                "continuity_token": continuity_token,
                "onboard_origin": "explicit",
                "schema_version": 2,
                "slot": slot,
                "bound_at": time.time(),
            }
        ),
        encoding="utf-8",
    )
    path.chmod(0o600)
    if mtime is not None:
        os.utime(path, (mtime, mtime))
    return path


def _write_transcript(path: Path, entries: list[dict]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(json.dumps(e) for e in entries) + "\n",
        encoding="utf-8",
    )
    return str(path)


def _turn_start_session_entries(
    *,
    step_base: int,
    tool: str,
    args: dict,
    resp_uuid: str,
    resp_csid: str,
    is_new: bool = True,
) -> list[dict]:
    return [
        {
            "step_index": step_base,
            "type": "PLANNER_RESPONSE",
            "status": "DONE",
            "tool_calls": [
                {
                    "id": f"call_{step_base}",
                    "name": "call_mcp_tool",
                    "args": {
                        "ServerName": '"unitares-governance"',
                        "ToolName": json.dumps(tool),
                        "Arguments": json.dumps(args),
                    },
                }
            ],
        },
        {
            "step_index": step_base + 1,
            "type": "GENERIC",
            "status": "DONE",
            "content": json.dumps(
                {
                    "success": True,
                    "tool": tool,
                    "agent_uuid": resp_uuid,
                    "client_session_id": resp_csid,
                    "is_new": is_new,
                }
            ),
        },
    ]


def test_foreign_csid_deny_names_uuid_and_recovery_without_leaking_proofs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    slot = "conv-agy-1"
    secret_tok = "tok-super-secret-do-not-print"
    _write_slot_session(
        tmp_path,
        slot,
        uuid=UUID_A,
        csid=CSID_A,
        continuity_token=secret_tok,
    )

    data = {
        "conversationId": slot,
        "toolCall": {
            "name": "call_mcp_tool",
            "args": {
                "ServerName": "unitares-governance",
                "ToolName": "search_shared_memory",
                "Arguments": {"query": "test", "client_session_id": "agent-stale-old"},
            },
        },
    }
    out = governance_call_inject._decide_agy(data, json.dumps(data))
    assert out["decision"] == "deny"
    reason = out["reason"]
    assert "protected current-slot identity" in reason
    assert UUID_A in reason
    assert "omit client_session_id so the hook injects" in reason
    assert 'spawn_reason="subagent"' in reason
    # Never disclose reusable proof values (csid or continuity_token) in denials.
    assert CSID_A not in reason
    assert secret_tok not in reason

    # Passing a continuity_token against a binding with empty stored token explains
    # honestly that continuity_token is not stored for hook verification (and never
    # leaks either proof value).
    tok_data = {
        "conversationId": slot,
        "toolCall": {
            "name": "call_mcp_tool",
            "args": {
                "ServerName": "unitares-governance",
                "ToolName": "identity",
                "Arguments": {"continuity_token": "tok-wrong"},
            },
        },
    }
    tok_out = governance_call_inject._decide_agy(tok_data, json.dumps(tok_data))
    assert tok_out["decision"] == "deny"
    assert UUID_A in tok_out["reason"]
    assert 'spawn_reason="subagent"' in tok_out["reason"]
    assert CSID_A not in tok_out["reason"]
    assert secret_tok not in tok_out["reason"]


def test_agy_idle_binding_deny_is_honest_and_defers_to_current_turn_mint(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    slot = "conv-agy-idle-1"
    old_ts = time.time() - 40 * 3600
    secret_tok = "tok-idle-secret-never-leak"
    _write_slot_session(
        tmp_path,
        slot,
        uuid=UUID_A,
        csid=CSID_A,
        continuity_token=secret_tok,
        mtime=old_ts,
    )
    touch_binding_activity(slot, UUID_A, CSID_A, at=old_ts)

    # Without a current-turn mint, foreign proof is denied without promising injection
    # and without printing the idle csid or inviting identity reuse without lineage.
    foreign_data = {
        "conversationId": slot,
        "toolCall": {
            "name": "call_mcp_tool",
            "args": {
                "ServerName": "unitares-governance",
                "ToolName": "sync_state",
                "Arguments": {"response_text": "hi", "client_session_id": "agent-other"},
            },
        },
    }
    deny_out = governance_call_inject._decide_agy(foreign_data, json.dumps(foreign_data))
    assert deny_out["decision"] == "deny"
    reason = deny_out["reason"]
    assert "idle slot binding" in reason
    assert "will not be auto-injected" in reason
    assert "omit client_session_id so the hook injects" not in reason
    assert "start_session(force_new=true)" in reason
    assert f'parent_agent_id="{UUID_A}"' in reason
    assert CSID_A not in reason
    assert secret_tok not in reason

    # Omitting proof on an idle slot with no current-turn mint does NOT inject the idle csid.
    omitted_data = {
        "conversationId": slot,
        "toolCall": {
            "name": "call_mcp_tool",
            "args": {
                "ServerName": "unitares-governance",
                "ToolName": "sync_state",
                "Arguments": {"response_text": "hi"},
            },
        },
    }
    assert governance_call_inject._decide_agy(omitted_data, json.dumps(omitted_data)) == {
        "decision": "allow"
    }

    # Once this resumed turn mints UUID_B in a verified slot-bound transcript, both
    # validation and injection resolve to UUID_B/CSID_B consistently.
    tx = (
        tmp_path
        / ".gemini"
        / "antigravity"
        / "brain"
        / slot
        / ".system_generated"
        / "logs"
        / "transcript.jsonl"
    )
    _write_transcript(
        tx,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "resume"},
            *_turn_start_session_entries(
                step_base=1,
                tool="start_session",
                args={"force_new": True},
                resp_uuid=UUID_B,
                resp_csid=CSID_B,
            ),
        ],
    )
    resumed_omitted = {
        "conversationId": slot,
        "transcriptPath": str(tx),
        "toolCall": {
            "name": "call_mcp_tool",
            "args": {
                "ServerName": "unitares-governance",
                "ToolName": "store_finding",
                "Arguments": {"summary": "resumed finding"},
            },
        },
    }
    out_inject = governance_call_inject._decide_agy(
        resumed_omitted, json.dumps(resumed_omitted)
    )
    assert out_inject["decision"] == "allow"
    assert out_inject["overwrite"]["Arguments"]["client_session_id"] == CSID_B

    # Explicit CSID_B is allowed (not wrongly rejected against the old idle cache).
    resumed_explicit_b = {
        **resumed_omitted,
        "toolCall": {
            "name": "call_mcp_tool",
            "args": {
                "ServerName": "unitares-governance",
                "ToolName": "store_finding",
                "Arguments": {"summary": "resumed finding", "client_session_id": CSID_B},
            },
        },
    }
    assert governance_call_inject._decide_agy(
        resumed_explicit_b, json.dumps(resumed_explicit_b)
    ) == {"decision": "allow"}

    # Stale old CSID_A is now denied in favor of active UUID_B (without leaking CSID_B).
    resumed_stale_a = {
        **resumed_omitted,
        "toolCall": {
            "name": "call_mcp_tool",
            "args": {
                "ServerName": "unitares-governance",
                "ToolName": "store_finding",
                "Arguments": {"summary": "resumed finding", "client_session_id": CSID_A},
            },
        },
    }
    out_stale = governance_call_inject._decide_agy(
        resumed_stale_a, json.dumps(resumed_stale_a)
    )
    assert out_stale["decision"] == "deny"
    assert UUID_B in out_stale["reason"]
    assert CSID_B not in out_stale["reason"]

    # Truncated idle turn (>2 MiB without boundary): withhold injection, keep
    # idle slot protection active against unverified conflicting proof, and
    # still deny bare identity().
    with patch.object(stop_hook_event, "_AGY_TRANSCRIPT_TAIL_BYTES", 512):
        _write_transcript(
            tx,
            [
                {"step_index": 10, "type": "USER_INPUT", "content": "resume long"},
                *_turn_start_session_entries(
                    step_base=11,
                    tool="start_session",
                    args={"force_new": True},
                    resp_uuid=UUID_B,
                    resp_csid=CSID_B,
                ),
                {"step_index": 13, "type": "GENERIC", "content": "z" * 1024},
            ],
        )
        assert governance_call_inject._decide_agy(
            resumed_omitted, json.dumps(resumed_omitted)
        ) == {"decision": "allow"}
        assert (
            governance_call_inject._decide_agy(
                resumed_explicit_b, json.dumps(resumed_explicit_b)
            )["decision"]
            == "deny"
        )
        idle_trunc_bare_id = {
            **resumed_omitted,
            "toolCall": {
                "name": "call_mcp_tool",
                "args": {
                    "ServerName": "unitares-governance",
                    "ToolName": "identity",
                    "Arguments": {},
                },
            },
        }
        assert governance_call_inject._decide_agy(
            idle_trunc_bare_id, json.dumps(idle_trunc_bare_id)
        )["decision"] == "deny"


def test_agy_live_cache_advances_on_same_turn_handoff_and_rebind(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    slot = "conv-agy-live-handoff"
    _write_slot_session(tmp_path, slot, uuid=UUID_A, csid=CSID_A)
    tx = (
        tmp_path
        / ".gemini"
        / "antigravity"
        / "brain"
        / slot
        / ".system_generated"
        / "logs"
        / "transcript.jsonl"
    )

    # (a) Live cache A + declared same-turn handoff A -> B: PreToolUse must inject B,
    # allow explicit B, and deny stale A (matching what Stop will commit).
    _write_transcript(
        tx,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "handoff"},
            *_turn_start_session_entries(
                step_base=1,
                tool="start_session",
                args={
                    "force_new": True,
                    "parent_agent_id": UUID_A,
                    "spawn_reason": "explicit",
                },
                resp_uuid=UUID_B,
                resp_csid=CSID_B,
            ),
        ],
    )

    def _call(tool: str, args: dict) -> dict:
        payload = {
            "conversationId": slot,
            "transcriptPath": str(tx),
            "toolCall": {
                "name": "call_mcp_tool",
                "args": {
                    "ServerName": "unitares-governance",
                    "ToolName": tool,
                    "Arguments": args,
                },
            },
        }
        return governance_call_inject._decide_agy(payload, json.dumps(payload))

    out_inject = _call("store_finding", {"summary": "post-handoff"})
    assert out_inject["decision"] == "allow"
    assert out_inject["overwrite"]["Arguments"]["client_session_id"] == CSID_B
    assert _call("store_finding", {"summary": "post-handoff", "client_session_id": CSID_B}) == {
        "decision": "allow"
    }
    deny_a = _call("store_finding", {"summary": "stale", "client_session_id": CSID_A})
    assert deny_a["decision"] == "deny"
    assert UUID_B in deny_a["reason"]

    # Subsequent duplicate force_new must name active successor B, not predecessor A.
    dup_mint = _call("start_session", {"force_new": True})
    assert dup_mint["decision"] == "deny"
    assert UUID_B in dup_mint["reason"]

    # (b) Live cache A + same-UUID identity resume rotating csid to CSID_A2.
    _write_transcript(
        tx,
        [
            {"step_index": 10, "type": "USER_INPUT", "content": "rebind"},
            *_turn_start_session_entries(
                step_base=11,
                tool="identity",
                args={"resume": True},
                resp_uuid=UUID_A,
                resp_csid=CSID_A2,
                is_new=False,
            ),
        ],
    )
    out_rebind = _call("store_finding", {"summary": "post-rebind"})
    assert out_rebind["overwrite"]["Arguments"]["client_session_id"] == CSID_A2

    # (c) Live cache A + truncated >2 MiB turn (handoff pushed out of window):
    # PreToolUse must withhold auto-injection rather than reverting to stale A,
    # while keeping live-slot protection active against unverified foreign proof.
    with patch.object(stop_hook_event, "_AGY_TRANSCRIPT_TAIL_BYTES", 512):
        _write_transcript(
            tx,
            [
                {"step_index": 20, "type": "USER_INPUT", "content": "long handoff"},
                *_turn_start_session_entries(
                    step_base=21,
                    tool="start_session",
                    args={
                        "force_new": True,
                        "parent_agent_id": UUID_A,
                        "spawn_reason": "explicit",
                    },
                    resp_uuid=UUID_B,
                    resp_csid=CSID_B,
                ),
                {"step_index": 23, "type": "GENERIC", "content": "y" * 1024},
            ],
        )
        # Omitted proof: withhold auto-injection rather than reverting to stale A.
        assert _call("store_finding", {"summary": "after long output"}) == {
            "decision": "allow"
        }
        # Both predecessor CSID_A and foreign proofs are refused while ownership
        # across the truncated boundary is unresolved.
        assert (
            _call(
                "store_finding",
                {"summary": "after long output", "client_session_id": CSID_A},
            )["decision"]
            == "deny"
        )
        assert (
            _call(
                "store_finding",
                {"summary": "after long output", "client_session_id": "agent-foreign-spoof"},
            )["decision"]
            == "deny"
        )
        # Bare identity() and unparented force_new mint MUST still be denied!
        assert _call("identity", {})["decision"] == "deny"
        assert _call("start_session", {"force_new": True})["decision"] == "deny"

    # (c2) Live cache A + truncated >2 MiB turn where visible candidate matches
    # cached (UUID_A, CSID_A): live auto-injection is preserved!
    with patch.object(stop_hook_event, "_AGY_TRANSCRIPT_TAIL_BYTES", 1024):
        _write_transcript(
            tx,
            [
                {"step_index": 25, "type": "USER_INPUT", "content": "u" * 900},
                {"step_index": 26, "type": "GENERIC", "content": "g" * 900},
                *_turn_start_session_entries(
                    step_base=27,
                    tool="identity",
                    args={"client_session_id": CSID_A},
                    resp_uuid=UUID_A,
                    resp_csid=CSID_A,
                    is_new=False,
                ),
            ],
        )
        out_matched = _call("store_finding", {"summary": "matched cache in tail"})
        assert out_matched["overwrite"]["Arguments"]["client_session_id"] == CSID_A

    # (d) Live cache A + truncated >2 MiB turn where declared switch A -> B IS
    # visible inside the tail window: PreToolUse resolves B just like Stop!
    with patch.object(stop_hook_event, "_AGY_TRANSCRIPT_TAIL_BYTES", 1024):
        _write_transcript(
            tx,
            [
                {"step_index": 30, "type": "USER_INPUT", "content": "u" * 900},
                {"step_index": 31, "type": "GENERIC", "content": "g" * 900},
                *_turn_start_session_entries(
                    step_base=32,
                    tool="start_session",
                    args={
                        "force_new": True,
                        "parent_agent_id": UUID_A,
                        "spawn_reason": "explicit",
                    },
                    resp_uuid=UUID_B,
                    resp_csid=CSID_B,
                ),
            ],
        )
        out_vis = _call("store_finding", {"summary": "visible switch in tail"})
        assert out_vis["overwrite"]["Arguments"]["client_session_id"] == CSID_B
        assert _call(
            "store_finding", {"summary": "explicit B", "client_session_id": CSID_B}
        ) == {"decision": "allow"}
        assert (
            _call(
                "store_finding", {"summary": "stale A", "client_session_id": CSID_A}
            )["decision"]
            == "deny"
        )

    # (e) Partial unterminated write at EOF during PreToolUse (host mid-flush)
    # must NOT disable live/turn-transcript injection or foreign-proof checks.
    valid_bytes = tx.parent / "partial_check.tmp"
    _write_transcript(
        valid_bytes,
        [
            {"step_index": 40, "type": "USER_INPUT", "content": "go"},
            *_turn_start_session_entries(
                step_base=41,
                tool="start_session",
                args={
                    "force_new": True,
                    "parent_agent_id": UUID_A,
                    "spawn_reason": "explicit",
                },
                resp_uuid=UUID_B,
                resp_csid=CSID_B,
            ),
        ],
    )
    tx.write_bytes(valid_bytes.read_bytes() + b'{"step_index":43,"type":"PLANNER_')
    out_partial = _call("store_finding", {"summary": "during partial flush"})
    assert out_partial["overwrite"]["Arguments"]["client_session_id"] == CSID_B
    assert (
        _call(
            "store_finding",
            {"summary": "during partial flush", "client_session_id": "agent-foreign"},
        )["decision"]
        == "deny"
    )

    # (f) Eager Antigravity gateway tool mcp_unitares_use_tool wrapping start_session
    # handoff A -> B (including nested kwargs) is recognized identically to call_mcp_tool.
    _write_transcript(
        tx,
        [
            {"step_index": 50, "type": "USER_INPUT", "content": "eager gw"},
            {
                "step_index": 51,
                "type": "PLANNER_RESPONSE",
                "status": "DONE",
                "tool_calls": [
                    {
                        "id": "call_eager_gw",
                        "name": "mcp_unitares_use_tool",
                        "args": {
                            "tool_name": "start_session",
                            "arguments": {
                                "force_new": True,
                                "kwargs": {
                                    "parent_agent_id": UUID_A,
                                    "spawn_reason": "explicit",
                                },
                            },
                        },
                    }
                ],
            },
            {
                "step_index": 52,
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
    out_eager_gw = _call("store_finding", {"summary": "after eager gateway handoff"})
    assert out_eager_gw["overwrite"]["Arguments"]["client_session_id"] == CSID_B


def test_agy_turn1_transcript_selection_security_guards_and_stop_parity(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    slot = "conv-turn1-bound"
    bound_tx = (
        tmp_path
        / ".gemini"
        / "antigravity"
        / "brain"
        / slot
        / ".system_generated"
        / "logs"
        / "transcript.jsonl"
    )

    def _call(
        tx_path: Path | str,
        *,
        conv_id: str | None = slot,
        session_id: str | None = None,
        tool: str = "store_finding",
        extra_args: dict | None = None,
    ) -> dict:
        args = (
            {"summary": "Turn-1 finding", **(extra_args or {})}
            if tool == "store_finding"
            else dict(extra_args or {})
        )
        payload: dict = {
            "transcriptPath": str(tx_path),
            "toolCall": {
                "name": "call_mcp_tool",
                "args": {
                    "ServerName": "unitares-governance",
                    "ToolName": tool,
                    "Arguments": args,
                },
            },
        }
        if conv_id is not None:
            payload["conversationId"] = conv_id
        if session_id is not None:
            payload["session_id"] = session_id
        return governance_call_inject._decide_agy(payload, json.dumps(payload))

    # (a) Unverified transcript outside brain/<slot> or other conversation MUST NOT inject.
    unbound_tx = tmp_path / "stray_transcript.jsonl"
    _write_transcript(
        unbound_tx,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "hi"},
            *_turn_start_session_entries(
                step_base=1,
                tool="start_session",
                args={"force_new": True},
                resp_uuid=UUID_A,
                resp_csid=CSID_A,
            ),
        ],
    )
    assert _call(unbound_tx) == {"decision": "allow"}

    other_conv_tx = (
        tmp_path
        / ".gemini"
        / "antigravity"
        / "brain"
        / "other-conv"
        / ".system_generated"
        / "logs"
        / "transcript.jsonl"
    )
    _write_transcript(
        other_conv_tx,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "hi"},
            *_turn_start_session_entries(
                step_base=1,
                tool="start_session",
                args={"force_new": True},
                resp_uuid=UUID_A,
                resp_csid=CSID_A,
            ),
        ],
    )
    assert _call(other_conv_tx) == {"decision": "allow"}

    # Workspace directory named brain/<slot> outside host app-data MUST NOT inject.
    workspace_lookalike_tx = (
        tmp_path / "workspace-repo" / "brain" / slot / ".system_generated" / "logs" / "transcript.jsonl"
    )
    _write_transcript(
        workspace_lookalike_tx,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "hi"},
            *_turn_start_session_entries(
                step_base=1,
                tool="start_session",
                args={"force_new": True},
                resp_uuid=UUID_A,
                resp_csid=CSID_A,
            ),
        ],
    )
    assert _call(workspace_lookalike_tx) == {"decision": "allow"}

    # (b) Symlink inside brain/<slot> pointing outside brain/<slot> MUST NOT inject.
    escape_dir = bound_tx.parent
    escape_dir.mkdir(parents=True, exist_ok=True)
    symlink_tx = escape_dir / "escaped.jsonl"
    symlink_tx.symlink_to(other_conv_tx)
    assert _call(symlink_tx) == {"decision": "allow"}

    # (c) Subagent-only mint in Turn 1 MUST NOT inject into driver calls.
    _write_transcript(
        bound_tx,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "spawn"},
            *_turn_start_session_entries(
                step_base=1,
                tool="start_session",
                args={"force_new": True, "spawn_reason": "subagent"},
                resp_uuid=UUID_A,
                resp_csid=CSID_A,
            ),
        ],
    )
    assert _call(bound_tx) == {"decision": "allow"}

    # (d) Single driver mint A in bound_tx:
    _write_transcript(
        bound_tx,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "start"},
            *_turn_start_session_entries(
                step_base=1,
                tool="start_session",
                args={"force_new": True},
                resp_uuid=UUID_A,
                resp_csid=CSID_A,
            ),
        ],
    )
    # Slotless payload against an EXISTING populated transcript MUST NOT inject.
    assert _call(bound_tx, conv_id=None) == {"decision": "allow"}
    # Disagreement between conversationId and session_id MUST NOT inject even when
    # session_id has its own live cached binding, MUST deny explicit proof, and
    # MUST fail Stop normalization before touching any slot cache.
    _write_slot_session(tmp_path, "different-slot", uuid=UUID_B, csid=CSID_B)
    assert _call(bound_tx, conv_id=slot, session_id="different-slot") == {
        "decision": "allow"
    }
    assert (
        _call(
            bound_tx,
            conv_id=slot,
            session_id="different-slot",
            extra_args={"client_session_id": CSID_B},
        )["decision"]
        == "deny"
    )
    with pytest.raises(stop_hook_event.StopHookPayloadError):
        stop_hook_event.normalize_stop_hook(
            {"conversationId": slot, "session_id": "different-slot"},
            host="agy",
        )

    # World-writable transcript MUST NOT be trusted.
    bound_tx.chmod(0o666)
    try:
        assert _call(bound_tx) == {"decision": "allow"}
    finally:
        bound_tx.chmod(0o644)

    # Stop candidate priority: trusted host app-data beats both stray transcriptPath
    # AND workspace brain/<slot> lookalikes; when the derived artifactDirectoryPath
    # transcript is absent, Stop falls back to transcriptPath.
    mixed_payload = {
        "conversationId": slot,
        "transcriptPath": str(workspace_lookalike_tx),
        "artifactDirectoryPath": str(
            tmp_path / ".gemini" / "antigravity" / "brain" / slot
        ),
    }
    assert stop_hook_event._agy_transcript_candidates(
        mixed_payload, slot, require_slot_bound=False
    ) == [str(bound_tx)]
    assert stop_hook_event._agy_transcript_candidates(
        mixed_payload, slot, require_slot_bound=True
    ) == [str(bound_tx)]
    missing_art_payload = {
        "conversationId": "slot-without-artifact-tx",
        "transcriptPath": str(unbound_tx),
        "artifactDirectoryPath": str(
            tmp_path / ".gemini" / "antigravity" / "brain" / "slot-without-artifact-tx"
        ),
    }
    assert stop_hook_event._agy_transcript_candidates(
        missing_art_payload, "slot-without-artifact-tx", require_slot_bound=False
    ) == [str(unbound_tx)]

    # Valid Turn-1 call injects A, denies foreign csid naming A (without leaking CSID_A),
    # and denies bare identity() (direct and via use_tool).
    out_a = _call(bound_tx)
    assert out_a["decision"] == "allow"
    assert out_a["overwrite"]["Arguments"]["client_session_id"] == CSID_A

    deny_foreign = _call(bound_tx, extra_args={"client_session_id": "agent-foreign-999"})
    assert deny_foreign["decision"] == "deny"
    assert UUID_A in deny_foreign["reason"]
    assert CSID_A not in deny_foreign["reason"]

    # Turn-1 continuity_token refusal must explain that hook bindings do not store
    # continuity_token rather than calling a genuine token stale or foreign.
    deny_tok = _call(bound_tx, extra_args={"continuity_token": "tok-genuine-turn1"})
    assert deny_tok["decision"] == "deny"
    assert UUID_A in deny_tok["reason"]
    assert "does not store continuity_token for hook verification" in deny_tok["reason"]
    assert "stale or foreign" not in deny_tok["reason"]
    assert CSID_A not in deny_tok["reason"]

    deny_bare_id = _call(bound_tx, tool="identity", extra_args={})
    assert deny_bare_id["decision"] == "deny"
    assert UUID_A in deny_bare_id["reason"]

    deny_gateway_bare_id = _call(
        bound_tx,
        tool="use_tool",
        extra_args={"tool_name": "identity", "arguments": {}},
    )
    assert deny_gateway_bare_id["decision"] == "deny"
    assert UUID_A in deny_gateway_bare_id["reason"]

    # Outer client_session_id on use_tool wrapping identity() is forwarded by
    # the server and must be accepted when matching CSID_A, denied when foreign.
    allow_gateway_outer_csid = _call(
        bound_tx,
        tool="use_tool",
        extra_args={
            "tool_name": "identity",
            "client_session_id": CSID_A,
            "arguments": {},
        },
    )
    assert allow_gateway_outer_csid == {"decision": "allow"}
    deny_gateway_outer_foreign = _call(
        bound_tx,
        tool="use_tool",
        extra_args={
            "tool_name": "identity",
            "client_session_id": "agent-foreign-outer",
            "arguments": {},
        },
    )
    assert deny_gateway_outer_foreign["decision"] == "deny"

    # (e) Same-turn unparented duplicate mint B after A keeps A (matches Stop).
    _write_transcript(
        bound_tx,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "dup"},
            *_turn_start_session_entries(
                step_base=1,
                tool="start_session",
                args={"force_new": True},
                resp_uuid=UUID_A,
                resp_csid=CSID_A,
            ),
            *_turn_start_session_entries(
                step_base=3,
                tool="start_session",
                args={"force_new": True},
                resp_uuid=UUID_B,
                resp_csid=CSID_B,
            ),
        ],
    )
    out_dup = _call(bound_tx)
    assert out_dup["overwrite"]["Arguments"]["client_session_id"] == CSID_A

    # (f) Same-turn declared handoff A -> B switches to B (matches Stop).
    _write_transcript(
        bound_tx,
        [
            {"step_index": 0, "type": "USER_INPUT", "content": "handoff"},
            *_turn_start_session_entries(
                step_base=1,
                tool="start_session",
                args={"force_new": True},
                resp_uuid=UUID_A,
                resp_csid=CSID_A,
            ),
            *_turn_start_session_entries(
                step_base=3,
                tool="start_session",
                args={
                    "force_new": True,
                    "parent_agent_id": UUID_A,
                    "spawn_reason": "explicit",
                },
                resp_uuid=UUID_B,
                resp_csid=CSID_B,
            ),
        ],
    )
    out_handoff = _call(bound_tx)
    assert out_handoff["overwrite"]["Arguments"]["client_session_id"] == CSID_B

    deny_predecessor = _call(bound_tx, extra_args={"client_session_id": CSID_A})
    assert deny_predecessor["decision"] == "deny"
    assert UUID_B in deny_predecessor["reason"]
    assert CSID_B not in deny_predecessor["reason"]

    # (g) Truncated turn exceeding tail window without USER_INPUT/SYSTEM_MESSAGE boundary
    # MUST NOT mistake a later visible unparented duplicate B for the first mint.
    with patch.object(stop_hook_event, "_AGY_TRANSCRIPT_TAIL_BYTES", 512):
        _write_transcript(
            bound_tx,
            [
                {"step_index": 0, "type": "USER_INPUT", "content": "start"},
                *_turn_start_session_entries(
                    step_base=1,
                    tool="start_session",
                    args={"force_new": True},
                    resp_uuid=UUID_A,
                    resp_csid=CSID_A,
                ),
                {"step_index": 3, "type": "GENERIC", "content": "x" * 1024},
                *_turn_start_session_entries(
                    step_base=4,
                    tool="start_session",
                    args={"force_new": True},
                    resp_uuid=UUID_B,
                    resp_csid=CSID_B,
                ),
            ],
        )
        assert _call(bound_tx) == {"decision": "allow"}
        assert (
            stop_hook_event.recover_agy_identity_from_transcript(
                {"conversationId": slot, "transcriptPath": str(bound_tx)},
                workspace=tmp_path,
                slot=slot,
            )
            is False
        )


def test_codex_duplicate_mint_reason_discloses_write_tool_explicit_csid_requirement(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    slot = "codex-slot-1"
    active_uuid = "22222222-2222-2222-2222-222222222222"
    active_csid = "agent-22222222-codex"
    _write_slot_session(tmp_path, slot, uuid=active_uuid, csid=active_csid)

    raw = json.dumps({"session_id": slot})
    reason = governance_call_inject._duplicate_mint_reason(
        {"force_new": True}, raw, host="codex"
    )
    assert active_uuid in reason
    assert active_csid in reason
    for suffix in governance_call_inject.CODEX_REWRITE_SUFFIXES:
        assert suffix in reason
    assert "explicitly on every other governance call" in reason

    # Progressive Codex use_tool -> start_session(force_new=True) in hooks/pre-governance-call
    # must emit the exact same Codex duplicate-mint wording.
    hook_script = Path(__file__).resolve().parents[1] / "hooks" / "pre-governance-call"
    gateway_payload = {
        "session_id": slot,
        "tool_name": "mcp__unitares-governance__use_tool",
        "tool_use_id": "call-codex-gw-dup-1",
        "tool_input": {
            "tool_name": "start_session",
            "arguments": {"force_new": True},
        },
    }
    env = dict(os.environ)
    env["HOME"] = str(tmp_path)
    proc = subprocess.run(
        [str(hook_script), "--host", "codex"],
        input=json.dumps(gateway_payload),
        text=True,
        capture_output=True,
        cwd=str(tmp_path),
        env=env,
        check=False,
    )
    assert proc.returncode == 0
    hook_out = json.loads(proc.stdout)
    assert hook_out["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert hook_out["hookSpecificOutput"]["permissionDecisionReason"] == reason


def test_file_lease_self_block_identifies_same_session_prior_edit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    monkeypatch.setenv("HOME", str(tmp_path))
    token = "test-lease-token-123"
    slot = "codex-session-42"
    prior_tid = "call-failed-patch-1"
    retry_tid = "call-retry-patch-2"
    target = tmp_path / "app.py"
    target.write_text("x = 1\n", encoding="utf-8")

    prior_event = file_lease_hook.EditHookEvent(
        host="codex",
        session_id=slot,
        tool_name="apply_patch",
        tool_use_id=prior_tid,
        paths=(str(target),),
    )
    prior_holder = file_lease_hook._holder_uuid(tmp_path, prior_event, {})
    prior_lease_id = "lease-own-prior-001"
    surface_id = file_lease_hook._surface_id(str(target), tmp_path)
    near_expiry = (
        datetime.now(timezone.utc) + timedelta(seconds=25)
    ).strftime("%Y-%m-%dT%H:%M:%SZ")

    prior_state = {
        "version": file_lease_hook.STATE_VERSION,
        "slot": slot,
        "workspace": str(tmp_path.resolve()),
        "tool_use_id": prior_tid,
        "holder_uuid": prior_holder,
        "leases": {
            surface_id: {
                "lease_id": prior_lease_id,
                "path": str(target),
                "surface_id": surface_id,
                "requested_surface_id": surface_id,
                "expires_at": near_expiry,
                "acquired_at": time.time(),
                "idempotent": False,
                "holder_uuid": prior_holder,
                "tool_use_id": prior_tid,
                "host": "codex",
            }
        },
    }
    file_lease_hook._save_state(tmp_path, slot, prior_state, prior_tid, token=token)

    found = file_lease_hook._find_own_session_blocking_lease(
        tmp_path,
        slot,
        blocking_lease_id=prior_lease_id,
        held_by_uuid=prior_holder,
        current_tool_use_id=retry_tid,
        token=token,
    )
    assert found is not None
    assert found["tool_use_id"] == prior_tid
    assert found["lease_id"] == prior_lease_id

    # End-to-end pre-edit block message must diagnose this session and include ETA.
    retry_stdin = json.dumps(
        {
            "session_id": slot,
            "tool_name": "apply_patch",
            "tool_use_id": retry_tid,
            "tool_input": {"patch": f"*** Begin Patch\n*** Update File: {target}\n*** End Patch"},
        }
    )
    retry_event = file_lease_hook.EditHookEvent(
        host="codex",
        session_id=slot,
        tool_name="apply_patch",
        tool_use_id=retry_tid,
        paths=(str(target),),
    )
    args = argparse.Namespace(workspace=str(tmp_path), host="codex")
    monkeypatch.setenv("UNITARES_FILE_LEASES", "1")
    with patch.object(
        file_lease_hook, "_bearer_token_with_source", return_value=(token, "env")
    ), patch.object(
        file_lease_hook, "normalize_edit_hook", return_value=retry_event
    ), patch.object(
        file_lease_hook,
        "_http_json",
        return_value={
            "ok": False,
            "error": "held_by_other",
            "surface_id": surface_id,
            "blocking_lease_id": prior_lease_id,
            "held_by_uuid": prior_holder,
            "expires_at": near_expiry,
        },
    ):
        rc = file_lease_hook._cmd_pre_edit_locked(args, retry_stdin)

    assert rc == 2
    err = capsys.readouterr().err
    assert "earlier uncompleted or concurrent edit in this session" in err
    assert prior_tid in err
    assert "(expiring now — should clear within a reaper cycle)" in err

    # A genuinely foreign lease must return None so it still reports another agent.
    foreign = file_lease_hook._find_own_session_blocking_lease(
        tmp_path,
        slot,
        blocking_lease_id="lease-someone-else-999",
        held_by_uuid="99999999-9999-9999-9999-999999999999",
        current_tool_use_id=retry_tid,
        token=token,
    )
    assert foreign is None


def test_file_lease_corrupt_integrity_oversized_record_and_expired_deadline_preserve_exit_2(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    monkeypatch.setenv("HOME", str(tmp_path))
    token = "test-lease-token-corrupt"
    slot = "codex-session-corrupt"
    prior_tid = "call-corrupt-1"
    huge_tid = "call-huge-1"
    retry_tid = "call-retry-2"
    target = tmp_path / "broken.py"
    target.write_text("y = 2\n", encoding="utf-8")
    surface_id = file_lease_hook._surface_id(str(target), tmp_path)

    # _state_has_valid_mac must return False cleanly (not TypeError) on non-ASCII integrity.
    corrupt_state = {
        "version": file_lease_hook.STATE_VERSION,
        "slot": slot,
        "workspace": str(tmp_path.resolve()),
        "tool_use_id": prior_tid,
        "holder_uuid": "holder-corrupt",
        "integrity": "é" * 64,
        "leases": {
            surface_id: {
                "lease_id": "lease-corrupt-001",
                "path": str(target),
                "surface_id": surface_id,
                "holder_uuid": "holder-corrupt",
                "tool_use_id": prior_tid,
            }
        },
    }
    assert file_lease_hook._state_has_valid_mac(corrupt_state, token) is False

    corrupt_path = file_lease_hook._state_path(tmp_path, slot, prior_tid)
    corrupt_path.parent.mkdir(parents=True, exist_ok=True)
    corrupt_path.write_text(json.dumps(corrupt_state), encoding="utf-8")
    corrupt_path.chmod(0o600)

    # Oversized record (> _MAX_DIAGNOSTIC_STATE_BYTES), symlink, and FIFO are skipped cleanly.
    huge_path = file_lease_hook._state_path(tmp_path, slot, huge_tid)
    huge_path.write_text(
        json.dumps({"slot": slot, "pad": "a" * (file_lease_hook._MAX_DIAGNOSTIC_STATE_BYTES + 1024)}),
        encoding="utf-8",
    )
    huge_path.chmod(0o600)
    symlink_path = file_lease_hook._state_path(tmp_path, slot, "call-symlink-1")
    symlink_path.symlink_to(huge_path)
    fifo_path = file_lease_hook._state_path(tmp_path, slot, "call-fifo-1")
    if hasattr(os, "mkfifo"):
        os.mkfifo(fifo_path, 0o600)
    discovered = file_lease_hook._state_paths(
        tmp_path, slot, max_bytes=file_lease_hook._MAX_DIAGNOSTIC_STATE_BYTES
    )
    assert huge_path not in discovered
    assert symlink_path not in discovered
    assert fifo_path not in discovered

    # Expired deadline must immediately return None.
    assert (
        file_lease_hook._find_own_session_blocking_lease(
            tmp_path,
            slot,
            blocking_lease_id="lease-corrupt-001",
            held_by_uuid="holder-corrupt",
            current_tool_use_id=retry_tid,
            token=token,
            deadline=time.monotonic() - 1.0,
        )
        is None
    )

    # Corrupt + oversized prior records must NOT replace confirmed contention exit code 2.
    retry_event = file_lease_hook.EditHookEvent(
        host="codex",
        session_id=slot,
        tool_name="apply_patch",
        tool_use_id=retry_tid,
        paths=(str(target),),
    )
    args = argparse.Namespace(workspace=str(tmp_path), host="codex")
    monkeypatch.setenv("UNITARES_FILE_LEASES", "1")
    with patch.object(
        file_lease_hook, "_bearer_token_with_source", return_value=(token, "env")
    ), patch.object(
        file_lease_hook, "normalize_edit_hook", return_value=retry_event
    ), patch.object(
        file_lease_hook,
        "_http_json",
        return_value={
            "ok": False,
            "error": "held_by_other",
            "surface_id": surface_id,
            "blocking_lease_id": "lease-corrupt-001",
            "held_by_uuid": "holder-corrupt",
            "expires_at": "2099-01-01T00:00:30Z",
        },
    ):
        rc = file_lease_hook._cmd_pre_edit_locked(args, "{}")

    assert rc == 2
    err = capsys.readouterr().err
    assert "BLOCKED: file lease held by another agent" in err


def test_file_lease_agy_host_and_pending_acquires_self_block_detection(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("UNITARES_FILE_LEASES", "1")
    token = "test-lease-token-agy-pending"
    target = tmp_path / "module.py"
    target.write_text("z = 3\n", encoding="utf-8")
    surface_id = file_lease_hook._surface_id(str(target), tmp_path)
    near_expiry = (
        datetime.now(timezone.utc) + timedelta(seconds=20)
    ).strftime("%Y-%m-%dT%H:%M:%SZ")

    # 1. Antigravity (host="agy") stores state under file-leases-agy-... (#511);
    #    _find_own_session_blocking_lease and _cmd_pre_edit_locked must locate it
    #    for host="agy" while isolating it from other hosts.
    agy_slot = "conv-agy-lease-1"
    agy_prior_tid = "agy-edit-1"
    agy_retry_tid = "agy-edit-2"
    agy_prior_event = file_lease_hook.EditHookEvent(
        host="agy",
        session_id=agy_slot,
        tool_name="edit_file",
        tool_use_id=agy_prior_tid,
        paths=(str(target),),
    )
    agy_holder = file_lease_hook._holder_uuid(tmp_path, agy_prior_event, {})
    agy_lease_id = "lease-agy-own-001"
    agy_state = {
        "version": file_lease_hook.STATE_VERSION,
        "slot": agy_slot,
        "workspace": str(tmp_path.resolve()),
        "tool_use_id": agy_prior_tid,
        "holder_uuid": agy_holder,
        "host": "agy",
        "leases": {
            surface_id: {
                "lease_id": agy_lease_id,
                "path": str(target),
                "surface_id": surface_id,
                "requested_surface_id": surface_id,
                "expires_at": near_expiry,
                "acquired_at": time.time(),
                "idempotent": False,
                "holder_uuid": agy_holder,
                "tool_use_id": agy_prior_tid,
                "host": "agy",
            }
        },
    }
    file_lease_hook._save_state(
        tmp_path, agy_slot, agy_state, agy_prior_tid, token=token, host="agy"
    )
    saved_agy_path = file_lease_hook._state_path(
        tmp_path, agy_slot, agy_prior_tid, host="agy"
    )
    assert saved_agy_path.name.startswith("file-leases-agy-")
    assert saved_agy_path.is_file()

    found_agy = file_lease_hook._find_own_session_blocking_lease(
        tmp_path,
        agy_slot,
        blocking_lease_id=agy_lease_id,
        held_by_uuid=agy_holder,
        current_tool_use_id=agy_retry_tid,
        token=token,
        host="agy",
    )
    assert found_agy is not None
    assert found_agy["tool_use_id"] == agy_prior_tid
    assert found_agy["lease_id"] == agy_lease_id
    assert found_agy["host"] == "agy"

    # Non-agy host with a colliding slot ID must NOT match agy's state file.
    assert (
        file_lease_hook._find_own_session_blocking_lease(
            tmp_path,
            agy_slot,
            blocking_lease_id=agy_lease_id,
            held_by_uuid=agy_holder,
            current_tool_use_id=agy_retry_tid,
            token=token,
            host="codex",
        )
        is None
    )

    agy_retry_event = file_lease_hook.EditHookEvent(
        host="agy",
        session_id=agy_slot,
        tool_name="edit_file",
        tool_use_id=agy_retry_tid,
        paths=(str(target),),
    )
    agy_args = argparse.Namespace(workspace=str(tmp_path), host="agy")
    with patch.object(
        file_lease_hook, "_bearer_token_with_source", return_value=(token, "env")
    ), patch.object(
        file_lease_hook, "normalize_edit_hook", return_value=agy_retry_event
    ), patch.object(
        file_lease_hook,
        "_http_json",
        return_value={
            "ok": False,
            "error": "held_by_other",
            "surface_id": surface_id,
            "blocking_lease_id": agy_lease_id,
            "held_by_uuid": agy_holder,
            "expires_at": near_expiry,
        },
    ):
        rc_agy = file_lease_hook._cmd_pre_edit_locked(agy_args, "{}")
    assert rc_agy == 2
    err_agy = capsys.readouterr().err
    assert "earlier uncompleted or concurrent edit in this session" in err_agy
    assert agy_prior_tid in err_agy

    # 2. Timed-out acquire recorded under pending_acquires (#501, leases == {})
    #    whose grant committed server-side must also be diagnosed as a self-block.
    pending_slot = "codex-session-pending-1"
    pending_prior_tid = "call-timeout-acquire-1"
    pending_retry_tid = "call-after-timeout-2"
    pending_prior_event = file_lease_hook.EditHookEvent(
        host="codex",
        session_id=pending_slot,
        tool_name="apply_patch",
        tool_use_id=pending_prior_tid,
        paths=(str(target),),
    )
    pending_holder = file_lease_hook._holder_uuid(tmp_path, pending_prior_event, {})
    late_lease_id = "lease-late-grant-501"
    pending_state = {
        "version": file_lease_hook.STATE_VERSION,
        "slot": pending_slot,
        "workspace": str(tmp_path.resolve()),
        "tool_use_id": pending_prior_tid,
        "holder_uuid": pending_holder,
        "host": "codex",
        "leases": {},
        "pending_acquires": {
            surface_id: {
                "surface_id": surface_id,
                "path": str(target),
                "holder_uuid": pending_holder,
                "tool_use_id": pending_prior_tid,
                "host": "codex",
                "requested_at": time.time(),
            }
        },
    }
    file_lease_hook._save_state(
        tmp_path,
        pending_slot,
        pending_state,
        pending_prior_tid,
        token=token,
        host="codex",
    )

    found_pending = file_lease_hook._find_own_session_blocking_lease(
        tmp_path,
        pending_slot,
        blocking_lease_id=late_lease_id,
        held_by_uuid=pending_holder,
        current_tool_use_id=pending_retry_tid,
        token=token,
        host="codex",
    )
    assert found_pending is not None
    assert found_pending["tool_use_id"] == pending_prior_tid
    assert found_pending["holder_uuid"] == pending_holder
    assert found_pending["lease_id"] == late_lease_id

    pending_retry_event = file_lease_hook.EditHookEvent(
        host="codex",
        session_id=pending_slot,
        tool_name="apply_patch",
        tool_use_id=pending_retry_tid,
        paths=(str(target),),
    )
    codex_args = argparse.Namespace(workspace=str(tmp_path), host="codex")
    with patch.object(
        file_lease_hook, "_bearer_token_with_source", return_value=(token, "env")
    ), patch.object(
        file_lease_hook, "normalize_edit_hook", return_value=pending_retry_event
    ), patch.object(
        file_lease_hook,
        "_http_json",
        return_value={
            "ok": False,
            "error": "held_by_other",
            "surface_id": surface_id,
            "blocking_lease_id": late_lease_id,
            "held_by_uuid": pending_holder,
            "expires_at": near_expiry,
        },
    ):
        rc_pending = file_lease_hook._cmd_pre_edit_locked(codex_args, "{}")
    assert rc_pending == 2
    err_pending = capsys.readouterr().err
    assert "earlier uncompleted or concurrent edit in this session" in err_pending
    assert pending_prior_tid in err_pending
    assert late_lease_id in err_pending
