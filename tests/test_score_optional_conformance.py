"""Multi-turn score-optional conformance matrix for Claude Code, Codex, and Antigravity.

Verifies ``scripts/checkin.py``, ``hooks/post-stop`` (``claude``, ``codex``, ``agy``),
and ``hooks/post-checkin`` (``claude``, ``codex``) across:
  - ``scores_on`` (``sync_state.receipt.v1`` with EISV verdict)
  - ``scores_off`` (``UNITARES_CHECKIN_ASSESSOR=none`` receipt and full envelopes, plus idempotent replay)
  - ``null`` (missing/null assessment with no success confirmation, and null assessment on scores-off)
  - ``error`` (``CHECKPOINT_FOLLOWUP_FAILED`` and HTTP 500)
  - ``timeout`` (server exceeding the check-in timeout)
  - session restarts (fresh host slot / fresh session cache after prior slot)
"""

from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from unittest.mock import patch

import pytest

PLUGIN_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PLUGIN_ROOT / "scripts"))

import checkin  # noqa: E402
from _session_lookup import _slot_filename  # noqa: E402
from tests.test_session_start_checkin import _ReusableTCPServer  # noqa: E402

POST_STOP = PLUGIN_ROOT / "hooks" / "post-stop"
POST_CHECKIN = PLUGIN_ROOT / "hooks" / "post-checkin"
PRE_GOVERNANCE_CALL = PLUGIN_ROOT / "hooks" / "pre-governance-call"
SESSION_CACHE = PLUGIN_ROOT / "scripts" / "session_cache.py"

CP_ID = "11111111-1111-4111-8111-111111111111"

ENVELOPES: dict[str, dict] = {
    "scores_on": {
        "success": True,
        "tool": "sync_state",
        "schema": "sync_state.receipt.v1",
        "action": "proceed",
        "risk_score": 0.14,
        "checkpoint": {"checkpoint_id": CP_ID, "seq": 1, "status": "accepted"},
    },
    "scores_off_receipt": {
        "success": True,
        "tool": "sync_state",
        "schema": "sync_state.receipt.v1",
        "assessor": "none",
        "next_action": (
            "Keep this checkpoint acknowledgement as evidence; "
            "no new assessment or policy decision is supplied."
        ),
        "checkpoint": {"checkpoint_id": CP_ID, "seq": 1, "status": "accepted"},
    },
    "scores_off_full": {
        "success": True,
        "tool": "sync_state",
        "assessor": "none",
        "next_action": (
            "Keep this checkpoint acknowledgement as evidence; "
            "no new assessment or policy decision is supplied."
        ),
        "checkpoint": {
            "schema": "unitares.checkpoint.v1",
            "status": "accepted",
            "acceptance_retry_idempotent": True,
            "checkpoint_id": CP_ID,
            "event_id": CP_ID,
            "identity_id": 42,
            "seq": 1,
            "recorded_at": "2026-12-28T15:00:00+00:00",
            "accepted_attempt_id": "44444444-4444-4444-8444-444444444444",
            "prev_checkpoint_id": None,
            "idempotent_replay": False,
            "assessment": {
                "assessor": "none",
                "status": "not_requested",
                "automatic_replay": False,
            },
        },
    },
    "idempotent_replay": {
        "success": True,
        "tool": "sync_state",
        "schema": "sync_state.receipt.v1",
        "next_action": (
            "Keep this checkpoint acknowledgement as evidence; "
            "no new assessment or policy decision is supplied."
        ),
        "checkpoint": {
            "checkpoint_id": CP_ID,
            "seq": 1,
            "status": "accepted",
            "idempotent_replay": True,
        },
    },
    "null_unconfirmed": {
        "tool": "sync_state",
        "assessment": None,
        "checkpoint": {"checkpoint_id": CP_ID, "seq": 1, "status": "accepted"},
    },
    "followup_failed": {
        "success": False,
        "tool": "sync_state",
        "schema": "sync_state.receipt.v1",
        "assessor": "none",
        "error": "Follow-up activity accounting failed after checkpoint acceptance.",
        "error_code": "CHECKPOINT_FOLLOWUP_FAILED",
        "checkpoint": {"checkpoint_id": CP_ID, "seq": 1, "status": "accepted"},
    },
}


class _HTTPResponse:
    def __init__(self, payload: object):
        self.body = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, size=-1):
        return self.body if size < 0 else self.body[:size]


# ---------------------------------------------------------------------------
# 1. scripts/checkin.py direct conformance across all 5 regimes
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "regime, expected_status",
    [
        ("scores_on", "sent"),
        ("scores_off_receipt", "sent"),
        ("scores_off_full", "sent"),
        ("idempotent_replay", "sent"),
        ("null_unconfirmed", "fail"),
        ("followup_failed", "fail"),
        ("timeout", "fail"),
    ],
)
def test_checkin_helper_conformance_matrix(
    monkeypatch,
    tmp_path: Path,
    regime: str,
    expected_status: str,
) -> None:
    log_path = tmp_path / "checkins.log"
    monkeypatch.setenv("UNITARES_CHECKIN_LOG", str(log_path))
    monkeypatch.delenv("UNITARES_CHECKINS", raising=False)

    if regime == "timeout":
        cm = patch(
            "checkin.authorization_safe_urlopen",
            side_effect=socket.timeout("timed out"),
        )
    else:
        outer = (
            {"name": "process_agent_update", "result": ENVELOPES[regime]}
            if regime == "null_unconfirmed"
            else {"success": True, "name": "process_agent_update", "result": ENVELOPES[regime]}
        )
        cm = patch(
            "checkin.authorization_safe_urlopen",
            return_value=_HTTPResponse(outer),
        )

    with cm:
        for turn in range(5):
            status = checkin.submit_checkin(
                event="turn_stop",
                response_text=f"turn {turn}",
                complexity=0.2,
                client_session_id="agent-conformance",
                slot="slot-helper",
                server_url="http://governance.test",
                timeout=1.0,
            )
            assert status == expected_status

    lines = log_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 5
    assert all(f"status={expected_status}" in line for line in lines)


# ---------------------------------------------------------------------------
# 2. hooks/post-stop across Claude Code, Codex, and Antigravity
# ---------------------------------------------------------------------------


def _make_mode_handler(mode_box: dict[str, object], calls: list[dict]):
    class ModeHandler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return

        def do_POST(self):
            length = int(self.headers.get("content-length", 0))
            body = self.rfile.read(length)
            try:
                data = json.loads(body)
            except Exception:
                data = {}
            calls.append(data)

            regime = str(mode_box["regime"])
            if data.get("name") == "onboard":
                payload = {
                    "result": {
                        "success": True,
                        "uuid": "11111111-2222-4333-8444-555555555555",
                        "agent_id": "Conformance_Agent",
                        "client_session_id": "agent-restarted",
                        "session_resolution_source": "force_new",
                    }
                }
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(payload).encode())
                return

            if regime == "timeout":
                time.sleep(float(mode_box.get("sleep_s", 1.5)))
                try:
                    self.send_response(200)
                    self.end_headers()
                except OSError:
                    pass
                return

            if regime == "http_error":
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"error":"internal server error"}')
                return

            payload = (
                {"name": data.get("name", "process_agent_update"), "result": ENVELOPES[regime]}
                if regime == "null_unconfirmed"
                else {
                    "success": True,
                    "name": data.get("name", "process_agent_update"),
                    "result": ENVELOPES[regime],
                }
            )
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(payload).encode())

    return ModeHandler


def _seed_slot_file(workspace: Path, slot: str, csid: str = "agent-slot-1") -> None:
    session_dir = workspace / ".unitares"
    session_dir.mkdir(exist_ok=True)
    cache = session_dir / _slot_filename(slot)
    cache.write_text(
        json.dumps(
            {
                "uuid": "86ae619f-87e0-4040-8f29-eacece0c7904",
                "client_session_id": csid,
                "schema_version": 2,
                "slot": slot,
            }
        ),
        encoding="utf-8",
    )
    cache.chmod(0o600)


@pytest.mark.parametrize("host", ["claude", "codex", "agy"])
@pytest.mark.parametrize(
    "regime, expected_log_status",
    [
        ("scores_on", "sent"),
        ("scores_off_receipt", "sent"),
        ("scores_off_full", "sent"),
        ("null_unconfirmed", "fail"),
        ("followup_failed", "fail"),
        ("http_error", "fail"),
        ("timeout", "fail"),
    ],
)
def test_post_stop_multi_turn_and_restart_across_hosts(
    tmp_path: Path,
    host: str,
    regime: str,
    expected_log_status: str,
) -> None:
    calls: list[dict] = []
    mode_box: dict[str, object] = {"regime": regime, "sleep_s": 0.6}
    srv = _ReusableTCPServer(("127.0.0.1", 0), _make_mode_handler(mode_box, calls))
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()

    slot_a = f"{host}-slot-a"
    slot_b = f"{host}-slot-b-restarted"
    _seed_slot_file(tmp_path, slot_a, csid=f"agent-{host}-a")
    _seed_slot_file(tmp_path, slot_b, csid=f"agent-{host}-b")
    log_path = tmp_path / f"checkins-{host}-{regime}.log"

    env = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin:/usr/local/bin"),
        "HOME": str(tmp_path),
        "UNITARES_SERVER_URL": f"http://127.0.0.1:{port}",
        "UNITARES_CHECKIN_LOG": str(log_path),
        "UNITARES_CHECKIN_TIMEOUT": "0.3",
        "CLAUDE_PLUGIN_ROOT": str(PLUGIN_ROOT),
        "PWD": str(tmp_path),
    }

    turns = 2 if regime == "timeout" else 3
    try:
        # Multi-turn sequence on slot A, then session restart on slot B.
        for idx, slot in [(i, slot_a) for i in range(turns)] + [(turns, slot_b)]:
            payload = json.dumps(
                {
                    "hook_event_name": "Stop",
                    "session_id": slot,
                    "stop_hook_active": False,
                    "last_assistant_message": f"Completed turn {idx}",
                    "model": "test-model",
                }
            )
            proc = subprocess.run(
                [str(POST_STOP), "--host", host],
                env=env,
                cwd=str(tmp_path),
                input=payload,
                text=True,
                capture_output=True,
                timeout=10,
                check=False,
            )
            assert proc.returncode == 0, proc.stderr
            if host in ("codex", "agy"):
                assert proc.stdout.strip() == "{}"
            else:
                assert proc.stdout == ""
    finally:
        srv.shutdown()
        thread.join(timeout=2)

    lines = log_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == turns + 1
    assert all(f"status={expected_log_status}" in line for line in lines)
    assert any(f"slot={slot_b}" in line for line in lines)


# ---------------------------------------------------------------------------
# 3. hooks/post-checkin across Claude Code and Codex
# ---------------------------------------------------------------------------


def _seed_session_via_cli(workspace: Path, home: Path, slot: str) -> None:
    env = {**os.environ, "HOME": str(home)}
    payload = {
        "uuid": "00000000-0000-0000-0000-000000000abc",
        "client_session_id": "sid-conformance",
        "schema_version": 2,
        "slot": slot,
        "prior_process": False,
    }
    subprocess.run(
        [
            sys.executable,
            str(SESSION_CACHE),
            "set",
            "session",
            "--workspace",
            str(workspace),
            "--slot",
            slot,
            "--stamp",
            "--json",
            json.dumps(payload),
        ],
        env=env,
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [
            sys.executable,
            str(SESSION_CACHE),
            "bump-edit",
            "--workspace",
            str(workspace),
            "--slot",
            slot,
            "--file-path",
            "/w/app.py",
        ],
        env=env,
        check=True,
        capture_output=True,
    )


def _read_milestone(workspace: Path, home: Path, slot: str) -> dict:
    env = {**os.environ, "HOME": str(home)}
    res = subprocess.run(
        [
            sys.executable,
            str(SESSION_CACHE),
            "get",
            "milestone",
            "--workspace",
            str(workspace),
            "--slot",
            slot,
        ],
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(res.stdout) if res.stdout.strip() else {}


@pytest.mark.parametrize("host", ["claude", "codex"])
@pytest.mark.parametrize(
    "regime, should_acknowledge",
    [
        ("scores_on", True),
        ("scores_off_receipt", True),
        ("scores_off_full", True),
        ("idempotent_replay", True),
        ("null_unconfirmed", False),
        ("followup_failed", False),
    ],
)
def test_post_checkin_acknowledges_only_confirmed_score_optional_replies(
    tmp_path: Path,
    host: str,
    regime: str,
    should_acknowledge: bool,
) -> None:
    workspace = tmp_path / "ws"
    workspace.mkdir()
    home = tmp_path / "home"
    home.mkdir()
    slot = f"{host}-post-checkin-{regime}"
    tool_use_id = f"toolu_{host}_{regime}"
    env = {**os.environ, "HOME": str(home)}

    _seed_session_via_cli(workspace, home, slot)

    tool_name = (
        "mcp__unitares-governance__sync_state"
        if host == "codex"
        else "mcp__unitares__sync_state"
    )
    pre = subprocess.run(
        ["bash", str(PRE_GOVERNANCE_CALL), "--host", host],
        input=json.dumps(
            {
                "session_id": slot,
                "tool_name": tool_name,
                "tool_use_id": tool_use_id,
                "tool_input": {"response_text": "milestone"},
            }
        ),
        env=env,
        cwd=str(workspace),
        text=True,
        capture_output=True,
        check=False,
    )
    assert pre.returncode == 0, pre.stderr

    post = subprocess.run(
        ["bash", str(POST_CHECKIN), "--host", host],
        input=json.dumps(
            {
                "session_id": slot,
                "tool_name": tool_name,
                "tool_use_id": tool_use_id,
                "tool_input": {"client_session_id": "sid-conformance"},
                "tool_response": {
                    "content": [{"type": "text", "text": json.dumps(ENVELOPES[regime])}]
                },
            }
        ),
        env=env,
        cwd=str(workspace),
        text=True,
        capture_output=True,
        check=False,
    )
    assert post.returncode == 0, post.stderr

    milestone = _read_milestone(workspace, home, slot)
    if should_acknowledge:
        assert milestone["edit_count"] == 0
    else:
        assert milestone["edit_count"] == 1
