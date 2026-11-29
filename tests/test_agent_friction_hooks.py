"""Regression tests for agent-side hook and file-lease UX fixes."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from unittest.mock import patch

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import file_lease_hook  # noqa: E402
import governance_call_inject  # noqa: E402


def _write_slot_session(
    workspace: Path,
    slot: str,
    *,
    uuid: str,
    csid: str,
    continuity_token: str = "tok-secret-never-leak",
) -> None:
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


def test_foreign_csid_deny_names_active_binding_and_never_leaks_continuity_token(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    slot = "conv-agy-1"
    active_uuid = "0f4b42f4-6415-4ff5-bd84-b22533ecc96a"
    active_csid = "agent-0f4b42f4-641-active"
    secret_tok = "tok-super-secret-do-not-print"
    _write_slot_session(
        tmp_path,
        slot,
        uuid=active_uuid,
        csid=active_csid,
        continuity_token=secret_tok,
    )

    data = {
        "session_id": slot,
        "toolCall": {
            "name": "call_mcp_tool",
            "args": {
                "ServerName": "unitares-governance",
                "ToolName": "search_shared_memory",
                "Arguments": {"query": "test", "client_session_id": "agent-stale-old"},
            },
        },
    }
    raw = json.dumps(data)
    out = governance_call_inject._decide_agy(data, raw)
    assert out["decision"] == "deny"
    reason = out["reason"]
    assert "protected current-slot identity" in reason
    assert active_uuid in reason
    assert active_csid in reason
    assert "Omit client_session_id" in reason
    assert secret_tok not in reason

    # Passing a foreign continuity_token must also never leak the cached token.
    tok_data = {
        "session_id": slot,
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
    assert active_uuid in tok_out["reason"]
    assert active_csid in tok_out["reason"]
    assert secret_tok not in tok_out["reason"]


def test_agy_turn1_injects_csid_from_transcript_before_stop_writes_cache(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    data = {
        "session_id": "conv-turn1-fresh",
        "toolCall": {
            "name": "call_mcp_tool",
            "args": {
                "ServerName": "unitares-governance",
                "ToolName": "store_finding",
                "Arguments": {"summary": "Turn-1 finding"},
            },
        },
    }
    raw = json.dumps(data)
    fake_candidates = [
        ({"uuid": "11111111-1111-1111-1111-111111111111", "client_session_id": "agent-turn1-csid"}, 0)
    ]
    with patch(
        "stop_hook_event.inspect_current_turn_agy_onboards",
        return_value=(fake_candidates, [], 1),
    ):
        out = governance_call_inject._decide_agy(data, raw)

    assert out["decision"] == "allow"
    assert out["overwrite"]["Arguments"]["client_session_id"] == "agent-turn1-csid"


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
    assert "explicitly on shared-memory, outcome, review, and use_tool calls" in reason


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
                "expires_at": "2099-01-01T00:00:30Z",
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

    # End-to-end pre-edit block message must diagnose THIS session, not another agent.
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
            "expires_at": "2099-01-01T00:00:30Z",
        },
    ):
        rc = file_lease_hook._cmd_pre_edit_locked(args, retry_stdin)

    assert rc == 2
    err = capsys.readouterr().err
    assert "THIS session (not another agent)" in err
    assert prior_tid in err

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
