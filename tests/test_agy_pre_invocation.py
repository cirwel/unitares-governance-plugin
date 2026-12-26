"""Contract tests for the Antigravity PreInvocation binding-notice hook.

Verifies the pending-notice lifecycle (Turn-1 Stop harness_backstop auto-onboard
-> Turn-2 PreInvocation one-time injectSteps systemMessage -> Turn-3 bash
fast-path no-op), SessionStart deduplication, subagent protection, conflicting
slot IDs, authoritative slot/schema_version parity, collision-safe naming,
per-slot bash fast path with orphan notices, stale notice sweeping,
symlink/mode refusal, and concurrent-claim atomicity.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = PLUGIN_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from _session_lookup import _extract_slot, _slot_filename  # noqa: E402

PRE_INV_HOOK = PLUGIN_ROOT / "hooks" / "pre-invocation"
POST_STOP_HOOK = PLUGIN_ROOT / "hooks" / "post-stop"
HELPER = SCRIPTS_DIR / "agy_pre_invocation.py"

UUID_A = "11111111-2222-4333-8444-555555555555"
UUID_B = "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee"
CSID_A = "agent-11111111-222-secretproof123"
CSID_B = "agent-aaaaaaaa-bbb-secretproof456"


def _base_env(home_dir: Path, ws: Path, extra: dict[str, str] | None = None) -> dict[str, str]:
    env = {
        "PATH": "/usr/bin:/bin:/usr/local/bin",
        "HOME": str(home_dir),
        "PWD": str(ws),
        "CLAUDE_PLUGIN_ROOT": str(PLUGIN_ROOT),
        "PLUGIN_ROOT": str(PLUGIN_ROOT),
    }
    if extra:
        env.update(extra)
    return env


def _write_proof_cache(
    home_dir: Path,
    slot: str,
    *,
    uuid_str: str = UUID_A,
    csid: str = CSID_A,
    origin: str = "harness_backstop",
    prior_process: bool = False,
    embedded_slot: str | None = None,
    schema_version: int = 2,
    host_session_id: str | None = None,
) -> Path:
    cache_dir = home_dir / ".unitares"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_path = cache_dir / _slot_filename(slot)
    record = {
        "uuid": uuid_str,
        "client_session_id": csid,
        "agent_name": "agy-antigravity",
        "onboard_origin": origin,
        "prior_process": prior_process,
        "slot": slot if embedded_slot is None else embedded_slot,
        "schema_version": schema_version,
    }
    if host_session_id is not None:
        record["host_session_id"] = host_session_id
    cache_path.write_text(json.dumps(record), encoding="utf-8")
    cache_path.chmod(0o600)
    return cache_path


def _pending_path(home_dir: Path, identifier: str) -> Path:
    raw = identifier.strip()
    safe_prefix = re.sub(r"[^A-Za-z0-9_-]", "_", raw)[:48]
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]
    return home_dir / ".unitares" / f".agy-pending-notice-{safe_prefix}-{digest}.json"


def _run_pre_invocation(
    payload: dict | str,
    *,
    home_dir: Path,
    ws: Path,
    host: str = "agy",
    extra_env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    return subprocess.run(
        [str(PRE_INV_HOOK), "--host", host],
        input=raw,
        capture_output=True,
        text=True,
        cwd=str(ws),
        env=_base_env(home_dir, ws, extra_env),
        timeout=15,
        check=False,
    )


def test_stop_auto_onboard_stages_pending_notice_and_pre_invocation_emits_once(tmp_path):
    """End-to-end: Turn-1 Stop backstop mint -> Turn-2 PreInvocation notice -> Turn-3 {}."""
    home_dir = tmp_path / "home"
    ws = tmp_path / "ws"
    home_dir.mkdir()
    ws.mkdir()
    conv_id = "conv-e2e-turn1-backstop"

    class MockHandler(BaseHTTPRequestHandler):
        calls: list[dict] = []

        def log_message(self, fmt, *args):
            return

        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            MockHandler.calls.append(body)
            name = body.get("name", "")
            if name == "onboard":
                resp = {
                    "success": True,
                    "result": {
                        "uuid": UUID_A,
                        "client_session_id": CSID_A,
                        "agent_id": "Antigravity_test",
                        "onboard_origin": "harness_backstop",
                        "onboard_origin_basis": "explicit_argument",
                    },
                }
            else:
                resp = {"success": True, "result": {"ok": True}}
            raw = json.dumps(resp).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

    server = HTTPServer(("127.0.0.1", 0), MockHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        # Turn 1 PreInvocation before Stop: fast no-op.
        res_t1 = _run_pre_invocation(
            {"conversationId": conv_id, "invocationNum": 0, "workspacePaths": [str(ws)]},
            home_dir=home_dir,
            ws=ws,
        )
        assert res_t1.returncode == 0
        assert res_t1.stdout == "{}\n"
        assert res_t1.stderr == ""

        # Turn 1 Stop with UNITARES_AUTO_ONBOARD=on mints harness_backstop and stages notice.
        stop_env = _base_env(
            home_dir,
            ws,
            {
                "UNITARES_SERVER_URL": f"http://127.0.0.1:{port}",
                "UNITARES_AUTO_ONBOARD": "on",
                "UNITARES_CHECKIN_LOG": str(tmp_path / "checkins.log"),
            },
        )
        res_stop = subprocess.run(
            [str(POST_STOP_HOOK), "--host", "agy"],
            input=json.dumps(
                {
                    "conversationId": conv_id,
                    "workspacePaths": [str(ws)],
                    "last_assistant_message": "Answered Q&A without start_session.",
                }
            ),
            capture_output=True,
            text=True,
            cwd=str(ws),
            env=stop_env,
            timeout=15,
            check=False,
        )
        assert res_stop.returncode == 0
        assert res_stop.stdout == "{}\n"

        notice_file = _pending_path(home_dir, conv_id)
        assert notice_file.is_file()
        assert (notice_file.stat().st_mode & 0o077) == 0
        staged = json.loads(notice_file.read_text(encoding="utf-8"))
        assert staged == {
            "uuid": UUID_A,
            "onboard_origin": "harness_backstop",
            "slot": conv_id,
            "conversation_id": conv_id,
        }
        # Proof token must never be stored in the pending notice file.
        assert CSID_A not in notice_file.read_text(encoding="utf-8")

        # Turn 2 PreInvocation (through bash wrapper + python3 -I) delivers notice once.
        res_t2 = _run_pre_invocation(
            {"conversationId": conv_id, "invocationNum": 0, "workspacePaths": [str(ws)]},
            home_dir=home_dir,
            ws=ws,
        )
        assert res_t2.returncode == 0
        assert res_t2.stderr == ""
        out_t2 = json.loads(res_t2.stdout)
        assert "injectSteps" in out_t2
        msg = out_t2["injectSteps"][0]["systemMessage"]["systemMessage"]
        assert UUID_A in msg
        assert "created by the harness" in msg
        assert "start_session(force_new=true)" in msg
        # Proof token must never be leaked into the injected model prompt.
        assert CSID_A not in msg
        assert not notice_file.exists()

        # Turn 3 PreInvocation: notice already consumed -> pure-bash {}.
        res_t3 = _run_pre_invocation(
            {"conversationId": conv_id, "invocationNum": 0, "workspacePaths": [str(ws)]},
            home_dir=home_dir,
            ws=ws,
        )
        assert res_t3.returncode == 0
        assert res_t3.stdout == "{}\n"
    finally:
        server.shutdown()
        server.server_close()


def test_session_start_clears_pending_notice_preventing_duplicate(tmp_path):
    """If a conversation reopens after Stop staged a notice, SessionStart clears it."""
    home_dir = tmp_path / "home"
    ws = tmp_path / "ws"
    home_dir.mkdir()
    ws.mkdir()
    conv_id = "conv-reopen-dedup"

    _write_proof_cache(home_dir, conv_id, uuid_str=UUID_A, csid=CSID_A, origin="harness_backstop")
    res_stage = subprocess.run(
        [sys.executable, "-I", str(HELPER), "--write-pending", "--slot", conv_id, "--conversation-id", conv_id],
        env=_base_env(home_dir, ws),
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert res_stage.returncode == 0
    notice_file = _pending_path(home_dir, conv_id)
    assert notice_file.is_file()

    # SessionStart announces the existing binding and clears the pending notice.
    res_ss = subprocess.run(
        [str(POST_STOP_HOOK), "--host", "agy", "--session-start"],
        input=json.dumps({"conversationId": conv_id, "workspacePaths": [str(ws)]}),
        env=_base_env(home_dir, ws),
        cwd=str(ws),
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert res_ss.returncode == 0
    assert "injectSteps" in json.loads(res_ss.stdout)
    assert not notice_file.exists()

    # Subsequent PreInvocation emits {} (no duplicate).
    res_pre = _run_pre_invocation({"conversationId": conv_id}, home_dir=home_dir, ws=ws)
    assert res_pre.returncode == 0
    assert res_pre.stdout == "{}\n"


def test_subagent_invocations_do_not_consume_parent_pending_notice(tmp_path):
    """Subagents (parentConversationId, artifactDirectoryPath, or step-0 SYSTEM_MESSAGE) leave notice intact; forked top-level sessions receive theirs."""
    home_dir = tmp_path / "home"
    ws = tmp_path / "ws"
    home_dir.mkdir()
    ws.mkdir()
    conv_id = "conv-root-parent"

    _write_proof_cache(home_dir, conv_id, uuid_str=UUID_A, csid=CSID_A, origin="harness_backstop")
    subprocess.run(
        [sys.executable, "-I", str(HELPER), "--write-pending", "--slot", conv_id, "--conversation-id", conv_id],
        env=_base_env(home_dir, ws),
        check=True,
    )
    notice_file = _pending_path(home_dir, conv_id)
    assert notice_file.is_file()

    # 1) Subagent carrying parentConversationId or parent_conversation_id
    for payload in (
        {"conversationId": conv_id, "parentConversationId": "conv-grandparent"},
        {"conversationId": conv_id, "parent_conversation_id": "conv-grandparent"},
    ):
        res_sub = _run_pre_invocation(payload, home_dir=home_dir, ws=ws)
        assert res_sub.returncode == 0
        assert res_sub.stdout == "{}\n"
        assert notice_file.is_file()

    # 2) Subagent whose transcript step 0 is SYSTEM_MESSAGE via transcriptPath
    sub_transcript = home_dir / "sub-transcript.jsonl"
    sub_transcript.write_text(
        json.dumps({"step_index": 0, "type": "SYSTEM_MESSAGE", "text": "subagent"}) + "\n",
        encoding="utf-8",
    )
    res_sub2 = _run_pre_invocation(
        {"conversationId": conv_id, "transcriptPath": str(sub_transcript)},
        home_dir=home_dir,
        ws=ws,
    )
    assert res_sub2.returncode == 0
    assert res_sub2.stdout == "{}\n"
    assert notice_file.is_file()

    # 3) Subagent carrying ONLY artifactDirectoryPath (including under brain/<child-id>)
    sub_art_dir = tmp_path / "brain" / "child-subagent-conv"
    sub_art_logs = sub_art_dir / ".system_generated" / "logs"
    sub_art_logs.mkdir(parents=True)
    (sub_art_logs / "transcript.jsonl").write_text(
        json.dumps({"step_index": 0, "type": "SYSTEM_MESSAGE", "text": "subagent"}) + "\n",
        encoding="utf-8",
    )
    for art_key in ("artifactDirectoryPath", "artifact_directory_path"):
        res_sub3 = _run_pre_invocation(
            {"conversationId": conv_id, art_key: str(sub_art_dir)},
            home_dir=home_dir,
            ws=ws,
        )
        assert res_sub3.returncode == 0
        assert res_sub3.stdout == "{}\n"
        assert notice_file.is_file()

    # 4) Trusted app-data brain/<child-id> mismatch even before transcript.jsonl exists on disk
    trusted_child_art = home_dir / ".gemini" / "antigravity-cli" / "brain" / "child-no-transcript-yet"
    trusted_child_art.mkdir(parents=True)
    res_sub4 = _run_pre_invocation(
        {"conversationId": conv_id, "artifactDirectoryPath": str(trusted_child_art)},
        home_dir=home_dir,
        ws=ws,
    )
    assert res_sub4.returncode == 0
    assert res_sub4.stdout == "{}\n"
    assert notice_file.is_file()

    # 5) Forked/resumed top-level invocation (differing rootConversationId, no parentConversationId,
    # and matching trusted brain/<conv_id>) IS top-level and receives its notice.
    trusted_parent_art = home_dir / ".gemini" / "antigravity-cli" / "brain" / conv_id
    trusted_parent_art.mkdir(parents=True)
    res_forked_top = _run_pre_invocation(
        {
            "conversationId": conv_id,
            "rootConversationId": "conv-earlier-root",
            "artifactDirectoryPath": str(trusted_parent_art),
        },
        home_dir=home_dir,
        ws=ws,
    )
    assert res_forked_top.returncode == 0
    assert UUID_A in json.loads(res_forked_top.stdout)["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert not notice_file.exists()


def test_conflicting_slot_ids_and_collision_prone_ids_are_isolated(tmp_path):
    """Conflicting conversationId/session_id is refused; team:1 and team_1 cannot collide."""
    home_dir = tmp_path / "home"
    ws = tmp_path / "ws"
    home_dir.mkdir()
    ws.mkdir()

    # 1) Conflicting conversationId vs session_id -> refused without consuming notice.
    cid_a = "conv-conflict-a"
    _write_proof_cache(home_dir, cid_a, uuid_str=UUID_A, csid=CSID_A, origin="harness_backstop")
    subprocess.run(
        [sys.executable, "-I", str(HELPER), "--write-pending", "--slot", cid_a, "--conversation-id", cid_a],
        env=_base_env(home_dir, ws),
        check=True,
    )
    notice_a = _pending_path(home_dir, cid_a)
    assert notice_a.is_file()

    res_conflict = _run_pre_invocation(
        {"conversationId": cid_a, "session_id": "conv-conflict-b"},
        home_dir=home_dir,
        ws=ws,
    )
    assert res_conflict.returncode == 0
    assert res_conflict.stdout == "{}\n"
    assert notice_a.is_file()

    # Clean payload for cid_a still receives its notice.
    res_ok = _run_pre_invocation({"conversationId": cid_a}, home_dir=home_dir, ws=ws)
    assert UUID_A in json.loads(res_ok.stdout)["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert not notice_a.exists()

    # 2) Lossy-sanitized identifiers team:1 vs team_1 produce distinct notices and cannot cross-consume.
    cid_colon = "team:1"
    cid_under = "team_1"
    shared_slot = _extract_slot(json.dumps({"conversationId": cid_colon}))
    assert shared_slot == _extract_slot(json.dumps({"conversationId": cid_under})) == "team_1"
    _write_proof_cache(home_dir, shared_slot, uuid_str=UUID_A, csid=CSID_A, origin="harness_backstop")
    subprocess.run(
        [sys.executable, "-I", str(HELPER), "--write-pending", "--slot", shared_slot, "--conversation-id", cid_colon],
        env=_base_env(home_dir, ws),
        check=True,
    )
    assert _pending_path(home_dir, cid_colon).is_file()
    assert not _pending_path(home_dir, cid_under).exists()

    # team_1 must NOT consume team:1's notice.
    res_other = _run_pre_invocation({"conversationId": cid_under}, home_dir=home_dir, ws=ws)
    assert res_other.stdout == "{}\n"
    assert _pending_path(home_dir, cid_colon).is_file()

    # team:1 receives its own notice.
    res_colon = _run_pre_invocation({"conversationId": cid_colon}, home_dir=home_dir, ws=ws)
    assert UUID_A in json.loads(res_colon.stdout)["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert not _pending_path(home_dir, cid_colon).exists()


def test_orphan_notice_for_slot_a_does_not_spawn_python_for_slot_b_and_sweeps_stale(tmp_path):
    """Per-slot bash fast path skips Python when another slot left an orphan; stale notices sweep."""
    home_dir = tmp_path / "home"
    ws = tmp_path / "ws"
    home_dir.mkdir()
    ws.mkdir()

    # Stage an orphan notice for slot-A.
    _write_proof_cache(home_dir, "conv-orphan-a")
    subprocess.run(
        [sys.executable, "-I", str(HELPER), "--write-pending", "--slot", "conv-orphan-a", "--conversation-id", "conv-orphan-a"],
        env=_base_env(home_dir, ws),
        check=True,
    )
    orphan = _pending_path(home_dir, "conv-orphan-a")
    assert orphan.is_file()

    # Provide a poisoned PATH whose python3 records execution and fails if invoked.
    fake_bin = tmp_path / "fakebin"
    fake_bin.mkdir()
    sentinel = tmp_path / "python-invoked"
    fake_py = fake_bin / "python3"
    fake_py.write_text(f"#!/bin/sh\ntouch {sentinel}\nexit 99\n", encoding="utf-8")
    fake_py.chmod(0o755)

    res_b = _run_pre_invocation(
        {"conversationId": "conv-active-b", "invocationNum": 1},
        home_dir=home_dir,
        ws=ws,
        extra_env={"PATH": f"{fake_bin}:/usr/bin:/bin"},
    )
    assert res_b.returncode == 0
    assert res_b.stdout == "{}\n"
    assert not sentinel.exists(), "orphan notice for slot A must not spawn Python for slot B"

    # Back-date the orphan notice past idle_hours and verify write_pending_notice sweeps it.
    old_ts = time.time() - 7200
    os.utime(orphan, (old_ts, old_ts))
    _write_proof_cache(home_dir, "conv-fresh-c")
    subprocess.run(
        [sys.executable, "-I", str(HELPER), "--write-pending", "--slot", "conv-fresh-c", "--conversation-id", "conv-fresh-c"],
        env=_base_env(home_dir, ws, {"UNITARES_BINDING_IDLE_HOURS": "1"}),
        check=True,
    )
    assert not orphan.exists()
    assert _pending_path(home_dir, "conv-fresh-c").is_file()


def test_gate_predicate_parity_rejects_bad_slot_schema_idle_prior_explicit_mismatch_and_forged(tmp_path):
    """PreInvocation enforces exact load_authoritative_session_for_hook & security invariants."""
    home_dir = tmp_path / "home"
    ws = tmp_path / "ws"
    home_dir.mkdir()
    ws.mkdir()

    def stage_raw_notice(slot: str, data: dict, mode: int = 0o600) -> Path:
        p = _pending_path(home_dir, slot)
        p.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        p.write_text(json.dumps(data), encoding="utf-8")
        os.chmod(p, mode)
        return p

    def notice_for(slot: str, uuid_str: str = UUID_A) -> dict:
        return {
            "uuid": uuid_str,
            "onboard_origin": "harness_backstop",
            "slot": slot,
            "conversation_id": slot,
        }

    # 1) Embedded slot mismatch in proof cache -> rejected (matches _session_lookup.py:217).
    s_bad_slot = "conv-bad-embedded-slot"
    _write_proof_cache(home_dir, s_bad_slot, embedded_slot="other-slot")
    stage_raw_notice(s_bad_slot, notice_for(s_bad_slot))
    assert _run_pre_invocation({"conversationId": s_bad_slot}, home_dir=home_dir, ws=ws).stdout == "{}\n"

    # 2) Legacy schema_version != 2 in proof cache -> rejected.
    s_legacy = "conv-legacy-schema"
    _write_proof_cache(home_dir, s_legacy, schema_version=1)
    stage_raw_notice(s_legacy, notice_for(s_legacy))
    assert _run_pre_invocation({"conversationId": s_legacy}, home_dir=home_dir, ws=ws).stdout == "{}\n"

    # 3) Non-backstop origin (explicit start_session) -> neither staged nor emitted.
    s_exp = "conv-explicit"
    _write_proof_cache(home_dir, s_exp, origin="explicit")
    subprocess.run(
        [sys.executable, "-I", str(HELPER), "--write-pending", "--slot", s_exp, "--conversation-id", s_exp],
        env=_base_env(home_dir, ws),
        check=True,
    )
    assert not _pending_path(home_dir, s_exp).exists()
    stage_raw_notice(s_exp, notice_for(s_exp))
    assert _run_pre_invocation({"conversationId": s_exp}, home_dir=home_dir, ws=ws).stdout == "{}\n"

    # 4) prior_process=True -> discarded without injection.
    s_prior = "conv-prior"
    _write_proof_cache(home_dir, s_prior, prior_process=True)
    stage_raw_notice(s_prior, notice_for(s_prior))
    assert _run_pre_invocation({"conversationId": s_prior}, home_dir=home_dir, ws=ws).stdout == "{}\n"

    # 5) Idle binding past UNITARES_BINDING_IDLE_HOURS -> discarded without injection.
    s_idle = "conv-idle"
    cache_idle = _write_proof_cache(home_dir, s_idle)
    old_ts = time.time() - 7200
    os.utime(cache_idle, (old_ts, old_ts))
    stage_raw_notice(s_idle, notice_for(s_idle))
    res_idle = _run_pre_invocation(
        {"conversationId": s_idle},
        home_dir=home_dir,
        ws=ws,
        extra_env={"UNITARES_BINDING_IDLE_HOURS": "1"},
    )
    assert res_idle.stdout == "{}\n"

    # 6) UUID mismatch (stale notice from older incarnation) -> discarded.
    s_stale = "conv-stale-uuid"
    _write_proof_cache(home_dir, s_stale, uuid_str=UUID_B, csid=CSID_B)
    stage_raw_notice(s_stale, notice_for(s_stale, UUID_A))
    assert _run_pre_invocation({"conversationId": s_stale}, home_dir=home_dir, ws=ws).stdout == "{}\n"

    # 7) Workspace-only cache (no authoritative HOME proof cache) -> cannot inject.
    s_ws = "conv-ws-only"
    ws_cache = ws / ".unitares" / _slot_filename(s_ws)
    ws_cache.parent.mkdir(parents=True, exist_ok=True)
    ws_cache.write_text(
        json.dumps(
            {
                "uuid": UUID_A,
                "client_session_id": CSID_A,
                "onboard_origin": "harness_backstop",
                "slot": s_ws,
                "schema_version": 2,
            }
        ),
        encoding="utf-8",
    )
    stage_raw_notice(s_ws, notice_for(s_ws))
    assert _run_pre_invocation({"conversationId": s_ws}, home_dir=home_dir, ws=ws).stdout == "{}\n"

    # 8) Group/world-readable notice file (0o644) -> refused.
    s_mode = "conv-bad-mode"
    _write_proof_cache(home_dir, s_mode)
    stage_raw_notice(s_mode, notice_for(s_mode), mode=0o644)
    assert _run_pre_invocation({"conversationId": s_mode}, home_dir=home_dir, ws=ws).stdout == "{}\n"

    # 9) Symlink notice file -> refused.
    s_sym = "conv-symlink"
    _write_proof_cache(home_dir, s_sym)
    real_target = tmp_path / "real.json"
    real_target.write_text(json.dumps(notice_for(s_sym)), encoding="utf-8")
    os.chmod(real_target, 0o600)
    sym_path = _pending_path(home_dir, s_sym)
    sym_path.symlink_to(real_target)
    assert _run_pre_invocation({"conversationId": s_sym}, home_dir=home_dir, ws=ws).stdout == "{}\n"
    sym_path.unlink()

    # 10) Non-canonical UUID (36 hyphens) -> rejected.
    s_bad_uuid = "conv-36-hyphens"
    _write_proof_cache(home_dir, s_bad_uuid, uuid_str="-" * 36)
    stage_raw_notice(s_bad_uuid, notice_for(s_bad_uuid, "-" * 36))
    assert _run_pre_invocation({"conversationId": s_bad_uuid}, home_dir=home_dir, ws=ws).stdout == "{}\n"


def test_concurrent_pre_invocation_claims_emit_at_most_once(tmp_path):
    """Parallel PreInvocation calls race on atomic rename: exactly one emits injectSteps."""
    home_dir = tmp_path / "home"
    ws = tmp_path / "ws"
    home_dir.mkdir()
    ws.mkdir()
    conv_id = "conv-race-claim"

    _write_proof_cache(home_dir, conv_id, uuid_str=UUID_A, csid=CSID_A, origin="harness_backstop")
    subprocess.run(
        [sys.executable, "-I", str(HELPER), "--write-pending", "--slot", conv_id, "--conversation-id", conv_id],
        env=_base_env(home_dir, ws),
        check=True,
    )

    def invoke(_idx: int) -> dict:
        res = _run_pre_invocation({"conversationId": conv_id}, home_dir=home_dir, ws=ws)
        assert res.returncode == 0
        return json.loads(res.stdout)

    with ThreadPoolExecutor(max_workers=6) as pool:
        outputs = list(pool.map(invoke, range(6)))

    injected = [o for o in outputs if "injectSteps" in o]
    assert len(injected) == 1
    assert not _pending_path(home_dir, conv_id).exists()


def test_non_agy_host_and_malformed_stdin_fail_open(tmp_path):
    """Non-agy hosts exit silently; missing conversationId or bad JSON emits {}."""
    home_dir = tmp_path / "home"
    ws = tmp_path / "ws"
    home_dir.mkdir()
    ws.mkdir()

    for host in ("claude", "codex"):
        res = _run_pre_invocation({"conversationId": "c1"}, home_dir=home_dir, ws=ws, host=host)
        assert res.returncode == 0
        assert res.stdout == ""
        assert res.stderr == ""

    # Stage an unrelated notice so Python actually runs on malformed inputs.
    _write_proof_cache(home_dir, "conv-other")
    subprocess.run(
        [sys.executable, "-I", str(HELPER), "--write-pending", "--slot", "conv-other", "--conversation-id", "conv-other"],
        env=_base_env(home_dir, ws),
        check=True,
    )

    for bad in ("not-json", "{}", json.dumps({"session_id": "claude-only"})):
        res = _run_pre_invocation(bad, home_dir=home_dir, ws=ws, host="agy")
        assert res.returncode == 0
        assert res.stdout == "{}\n"
        assert res.stderr == ""


def test_raw_conversation_ids_rejected_by_stop_host_session_id_stay_isolated_e2e(tmp_path):
    """IDs with '/', '@', leading '-', or >128 chars (STOP_HOST_SESSION_ID=='') key on raw conversationId, never slot."""
    home_dir = tmp_path / "home"
    ws = tmp_path / "ws"
    home_dir.mkdir()
    ws.mkdir()

    class MockHandler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            return

        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            if body.get("name") == "onboard":
                resp = {
                    "success": True,
                    "result": {
                        "uuid": UUID_A,
                        "client_session_id": CSID_A,
                        "agent_id": "Antigravity_raw_cid",
                        "onboard_origin": "harness_backstop",
                        "onboard_origin_basis": "explicit_argument",
                    },
                }
            else:
                resp = {"success": True, "result": {"ok": True}}
            raw = json.dumps(resp).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

    server = HTTPServer(("127.0.0.1", 0), MockHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    stop_env = _base_env(
        home_dir,
        ws,
        {
            "UNITARES_SERVER_URL": f"http://127.0.0.1:{port}",
            "UNITARES_AUTO_ONBOARD": "on",
            "UNITARES_CHECKIN_LOG": str(tmp_path / "checkins.log"),
        },
    )

    try:
        for idx, conv_id in enumerate(
            (
                "team/1",
                "user@example.org",
                "-leading-dash-conv",
                "x" * 150,
            )
        ):
            # Ensure fresh unbound slot for each ID.
            slot = _extract_slot(json.dumps({"conversationId": conv_id}))
            assert slot
            proof_file = home_dir / ".unitares" / _slot_filename(slot)
            if proof_file.exists():
                proof_file.unlink()

            res_stop = subprocess.run(
                [str(POST_STOP_HOOK), "--host", "agy"],
                input=json.dumps(
                    {
                        "conversationId": conv_id,
                        "rootConversationId": f"fork-origin-{idx}",
                        "workspacePaths": [str(ws)],
                        "last_assistant_message": "Turn 1 complete.",
                    }
                ),
                capture_output=True,
                text=True,
                cwd=str(ws),
                env=stop_env,
                timeout=15,
                check=False,
            )
            assert res_stop.returncode == 0
            assert res_stop.stdout == "{}\n"

            raw_notice = _pending_path(home_dir, conv_id)
            assert raw_notice.is_file(), f"expected raw notice for {conv_id!r}"
            if slot != conv_id:
                assert not _pending_path(home_dir, slot).exists()
                # A sibling conversation named after the sanitized slot (e.g. "team_1") must NOT consume it.
                res_lookalike = _run_pre_invocation(
                    {"conversationId": slot, "workspacePaths": [str(ws)]},
                    home_dir=home_dir,
                    ws=ws,
                )
                assert res_lookalike.stdout == "{}\n"
                assert raw_notice.is_file()

            # The true owner (including forked rootConversationId) receives its notice once.
            res_owner = _run_pre_invocation(
                {
                    "conversationId": conv_id,
                    "rootConversationId": f"fork-origin-{idx}",
                    "workspacePaths": [str(ws)],
                },
                home_dir=home_dir,
                ws=ws,
            )
            out = json.loads(res_owner.stdout)
            assert "injectSteps" in out
            assert UUID_A in out["injectSteps"][0]["systemMessage"]["systemMessage"]
            assert not raw_notice.exists()
    finally:
        server.shutdown()
        server.server_close()

    # Without a raw conversationId, --write-pending skips staging rather than falling back to slot.
    _write_proof_cache(home_dir, "team_1", uuid_str=UUID_B, csid=CSID_B)
    subprocess.run(
        [sys.executable, "-I", str(HELPER), "--write-pending", "--slot", "team_1"],
        env=_base_env(home_dir, ws),
        check=True,
    )
    assert not _pending_path(home_dir, "team_1").exists()
    subprocess.run(
        [sys.executable, "-I", str(HELPER), "--write-pending", "--slot", "team_1", "--stdin"],
        input=json.dumps({"session_id": "team_1"}),
        text=True,
        env=_base_env(home_dir, ws),
        check=True,
    )
    assert not _pending_path(home_dir, "team_1").exists()


def test_matching_session_id_and_conversation_id_with_special_chars_delivers_notice(tmp_path):
    """When session_id and conversationId are both 'team:1', _extract_slot returns 'team:1' and PreInvocation matches."""
    home_dir = tmp_path / "home"
    ws = tmp_path / "ws"
    home_dir.mkdir()
    ws.mkdir()

    both_payload = {"conversationId": "team:1", "session_id": "team:1", "workspacePaths": [str(ws)]}
    derived_slot = _extract_slot(json.dumps(both_payload))
    assert derived_slot == "team:1"

    _write_proof_cache(home_dir, derived_slot, uuid_str=UUID_A, csid=CSID_A, origin="harness_backstop")
    subprocess.run(
        [sys.executable, "-I", str(HELPER), "--write-pending", "--slot", derived_slot, "--stdin"],
        input=json.dumps(both_payload),
        text=True,
        env=_base_env(home_dir, ws),
        check=True,
    )
    notice_file = _pending_path(home_dir, "team:1")
    assert notice_file.is_file()

    res = _run_pre_invocation(both_payload, home_dir=home_dir, ws=ws)
    assert res.returncode == 0
    out = json.loads(res.stdout)
    assert "injectSteps" in out
    assert UUID_A in out["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert not notice_file.exists()


def test_session_start_clears_only_exact_conversation_notice_not_sanitized_slot_sibling(tmp_path):
    """SessionStart for 'team:1' or 'team/1' clears only its own notice and leaves 'team_1' intact; subagents never clear."""
    home_dir = tmp_path / "home"
    ws = tmp_path / "ws"
    home_dir.mkdir()
    ws.mkdir()

    shared_slot = "team_1"
    _write_proof_cache(home_dir, shared_slot, uuid_str=UUID_A, csid=CSID_A, origin="harness_backstop")

    for cid in ("team:1", "team/1", "team_1"):
        subprocess.run(
            [sys.executable, "-I", str(HELPER), "--write-pending", "--slot", shared_slot, "--conversation-id", cid],
            env=_base_env(home_dir, ws),
            check=True,
        )
        assert _pending_path(home_dir, cid).is_file()

    # On a legacy cache without host_session_id, competing pending notices for the same
    # sanitized slot are ambiguous and must fail closed without leaking CSID_A or unlinking.
    for competing_cid in ("team:1", "team/1"):
        res_ambig_ss = subprocess.run(
            [str(POST_STOP_HOOK), "--host", "agy", "--session-start"],
            input=json.dumps({"conversationId": competing_cid, "workspacePaths": [str(ws)]}),
            env=_base_env(home_dir, ws),
            cwd=str(ws),
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        assert res_ambig_ss.returncode == 0
        assert res_ambig_ss.stdout == "{}\n"
        assert CSID_A not in res_ambig_ss.stdout
        assert _pending_path(home_dir, competing_cid).is_file()

    # Bind authoritative host_session_id="team:1" onto shared_slot while keeping all three
    # sibling notice files on disk to verify exact per-conversation notice unlinking.
    _write_proof_cache(
        home_dir,
        shared_slot,
        uuid_str=UUID_A,
        csid=CSID_A,
        origin="harness_backstop",
        host_session_id="team:1",
    )

    # Subagent SessionStart carrying team:1 + parentConversationId must NOT clear team:1's notice
    # AND must emit neutral {}\n (never leaking the parent's client_session_id proof token).
    res_sub_ss = subprocess.run(
        [str(POST_STOP_HOOK), "--host", "agy", "--session-start"],
        input=json.dumps(
            {
                "conversationId": "team:1",
                "parentConversationId": "parent-conv",
                "workspacePaths": [str(ws)],
            }
        ),
        env=_base_env(home_dir, ws),
        cwd=str(ws),
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert res_sub_ss.returncode == 0
    assert res_sub_ss.stdout == "{}\n"
    assert CSID_A not in res_sub_ss.stdout
    assert _pending_path(home_dir, "team:1").is_file()

    # Subagent SessionStart carrying team:1 + mismatched trusted brain/<child-id> (including
    # antigravity-ide/brain, and even alongside a matching parent transcriptPath) emits {}\n
    # and keeps notice intact.
    parent_trusted_tx = (
        home_dir
        / ".gemini"
        / "antigravity-cli"
        / "brain"
        / "team:1"
        / ".system_generated"
        / "logs"
        / "transcript.jsonl"
    )
    parent_trusted_tx.parent.mkdir(parents=True)
    parent_trusted_tx.write_text(
        json.dumps({"step_index": 0, "type": "USER_INPUT", "text": "parent"}) + "\n",
        encoding="utf-8",
    )
    for child_brain_dir in (
        home_dir / ".gemini" / "antigravity-cli" / "brain" / "child-only-hint",
        home_dir / ".gemini" / "antigravity-ide" / "brain" / "ide-child-no-tx",
    ):
        child_brain_dir.mkdir(parents=True, exist_ok=True)
        for extra_fields in ({}, {"transcriptPath": str(parent_trusted_tx)}):
            bad_payload = {
                "conversationId": "team:1",
                "artifactDirectoryPath": str(child_brain_dir),
                "workspacePaths": [str(ws)],
                **extra_fields,
            }
            res_sub_brain_ss = subprocess.run(
                [str(POST_STOP_HOOK), "--host", "agy", "--session-start"],
                input=json.dumps(bad_payload),
                env=_base_env(home_dir, ws),
                cwd=str(ws),
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
            assert res_sub_brain_ss.returncode == 0
            assert res_sub_brain_ss.stdout == "{}\n"
            assert CSID_A not in res_sub_brain_ss.stdout
            assert _pending_path(home_dir, "team:1").is_file()

            res_sub_brain_pre = _run_pre_invocation(bad_payload, home_dir=home_dir, ws=ws)
            assert res_sub_brain_pre.stdout == "{}\n"
            assert _pending_path(home_dir, "team:1").is_file()

    # Colliding conversation team/1 cannot read or clear team:1's slot while owned by team:1.
    res_other_owner_ss = subprocess.run(
        [str(POST_STOP_HOOK), "--host", "agy", "--session-start"],
        input=json.dumps({"conversationId": "team/1", "workspacePaths": [str(ws)]}),
        env=_base_env(home_dir, ws),
        cwd=str(ws),
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert res_other_owner_ss.returncode == 0
    assert res_other_owner_ss.stdout == "{}\n"
    assert CSID_A not in res_other_owner_ss.stdout
    assert _pending_path(home_dir, "team/1").is_file()

    # Top-level SessionStart for team:1 removes ONLY team:1's notice; team/1 and team_1 remain.
    res_colon_ss = subprocess.run(
        [str(POST_STOP_HOOK), "--host", "agy", "--session-start"],
        input=json.dumps({"conversationId": "team:1", "workspacePaths": [str(ws)]}),
        env=_base_env(home_dir, ws),
        cwd=str(ws),
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert res_colon_ss.returncode == 0
    assert "injectSteps" in json.loads(res_colon_ss.stdout)
    assert not _pending_path(home_dir, "team:1").exists()
    assert _pending_path(home_dir, "team/1").is_file()
    assert _pending_path(home_dir, "team_1").is_file()

    # Top-level SessionStart for team/1 (STOP_HOST_SESSION_ID=='') removes ONLY team/1's notice; team_1 remains.
    _write_proof_cache(
        home_dir,
        shared_slot,
        uuid_str=UUID_A,
        csid=CSID_A,
        origin="harness_backstop",
        host_session_id="team/1",
    )
    res_slash_ss = subprocess.run(
        [str(POST_STOP_HOOK), "--host", "agy", "--session-start"],
        input=json.dumps({"conversationId": "team/1", "workspacePaths": [str(ws)]}),
        env=_base_env(home_dir, ws),
        cwd=str(ws),
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert res_slash_ss.returncode == 0
    assert "injectSteps" in json.loads(res_slash_ss.stdout)
    assert not _pending_path(home_dir, "team/1").exists()
    assert _pending_path(home_dir, "team_1").is_file()


def test_sweep_removes_stale_claim_and_tmp_sidecars_while_preserving_fresh_ones(tmp_path):
    """Interrupted .json.claim.* and .json.tmp.* files older than idle_hours are swept alongside .json."""
    home_dir = tmp_path / "home"
    ws = tmp_path / "ws"
    unitares_dir = home_dir / ".unitares"
    unitares_dir.mkdir(parents=True)
    ws.mkdir()

    base_notice = _pending_path(home_dir, "conv-interrupted")
    stale_claim = unitares_dir / f"{base_notice.name}.claim.99999.deadbeef"
    stale_tmp = unitares_dir / f"{base_notice.name}.tmp.abc123"
    fresh_claim = unitares_dir / f"{base_notice.name}.claim.99999.cafebabe"
    unrelated = unitares_dir / "other-artifact.tmp"

    for f in (stale_claim, stale_tmp, fresh_claim, unrelated):
        f.write_text("{}", encoding="utf-8")
        f.chmod(0o600)

    old_ts = time.time() - 7200
    for f in (stale_claim, stale_tmp, unrelated):
        os.utime(f, (old_ts, old_ts))

    _write_proof_cache(home_dir, "conv-trigger-sweep")
    subprocess.run(
        [
            sys.executable,
            "-I",
            str(HELPER),
            "--write-pending",
            "--slot",
            "conv-trigger-sweep",
            "--conversation-id",
            "conv-trigger-sweep",
        ],
        env=_base_env(home_dir, ws, {"UNITARES_BINDING_IDLE_HOURS": "1"}),
        check=True,
    )

    assert not stale_claim.exists()
    assert not stale_tmp.exists()
    assert fresh_claim.is_file()
    assert unrelated.is_file()


def test_review_round2_symlink_dir_clear_oversized_step0_mixed_payloads_and_priority(tmp_path):
    """Covers symlinked/world-writable ~/.unitares on clear, >64KiB step-0 SYSTEM_MESSAGE,
    mixed session_id/conversationId payload preservation, trusted transcript priority,
    non-string parentConversationId, and expected_uuid mismatch refusal."""
    home_dir = tmp_path / "home"
    ws = tmp_path / "ws"
    home_dir.mkdir()
    ws.mkdir()

    # 1) Symlinked ~/.unitares directory: clear_pending_notice must refuse without unlinking target.
    sym_home = tmp_path / "sym_home"
    sym_home.mkdir()
    outside_dir = tmp_path / "outside_unitares"
    outside_dir.mkdir(mode=0o700)
    (sym_home / ".unitares").symlink_to(outside_dir)
    victim = _pending_path(Path(tmp_path / "dummy"), "conv-sym-dir")
    victim_in_outside = outside_dir / victim.name
    victim_in_outside.write_text("{}", encoding="utf-8")
    victim_in_outside.chmod(0o600)
    subprocess.run(
        [
            sys.executable,
            "-I",
            str(HELPER),
            "--clear-pending",
            "--slot=conv-sym-dir",
            "--conversation-id=conv-sym-dir",
        ],
        env=_base_env(sym_home, ws),
        check=True,
    )
    assert victim_in_outside.is_file(), "clear_pending_notice must not follow symlinked ~/.unitares"

    # World-writable ~/.unitares directory is also refused on clear.
    ww_home = tmp_path / "ww_home"
    ww_unitares = ww_home / ".unitares"
    ww_unitares.mkdir(parents=True)
    ww_notice = _pending_path(ww_home, "conv-ww")
    ww_notice.write_text("{}", encoding="utf-8")
    ww_notice.chmod(0o600)
    ww_unitares.chmod(0o777)
    try:
        subprocess.run(
            [
                sys.executable,
                "-I",
                str(HELPER),
                "--clear-pending",
                "--slot=conv-ww",
                "--conversation-id=conv-ww",
            ],
            env=_base_env(ww_home, ws),
            check=True,
        )
        assert ww_notice.is_file(), "clear_pending_notice must refuse world-writable ~/.unitares"
    finally:
        ww_unitares.chmod(0o700)

    # 2) Oversized (>64 KiB) step-0 SYSTEM_MESSAGE where "text" precedes "type": "SYSTEM_MESSAGE",
    # and non-string parentConversationId.
    conv_big = "conv-oversized-step0"
    _write_proof_cache(home_dir, conv_big, uuid_str=UUID_A, csid=CSID_A, origin="harness_backstop")
    subprocess.run(
        [sys.executable, "-I", str(HELPER), "--write-pending", f"--slot={conv_big}", f"--conversation-id={conv_big}"],
        env=_base_env(home_dir, ws),
        check=True,
    )
    notice_big = _pending_path(home_dir, conv_big)
    assert notice_big.is_file()

    big_sub_transcript = tmp_path / "big-sub.jsonl"
    big_line = json.dumps({"step_index": 0, "text": "a" * 70000, "type": "SYSTEM_MESSAGE"})
    assert len(big_line.encode("utf-8")) > 65536
    big_sub_transcript.write_text(big_line + "\n", encoding="utf-8")

    res_big_sub = _run_pre_invocation(
        {"conversationId": conv_big, "transcriptPath": str(big_sub_transcript)},
        home_dir=home_dir,
        ws=ws,
    )
    assert res_big_sub.stdout == "{}\n"
    assert notice_big.is_file(), ">64 KiB step-0 SYSTEM_MESSAGE must still classify as subagent"

    res_int_parent = _run_pre_invocation(
        {"conversationId": conv_big, "parentConversationId": 12345},
        home_dir=home_dir,
        ws=ws,
    )
    assert res_int_parent.stdout == "{}\n"
    assert notice_big.is_file()

    # Trusted primary driver transcript (step-0 USER_INPUT) takes priority over a stale secondary
    # transcriptPath — EVEN when that secondary path sits under a mismatched brain/<other-id> dir.
    trusted_logs = home_dir / ".gemini" / "antigravity-cli" / "brain" / conv_big / ".system_generated" / "logs"
    trusted_logs.mkdir(parents=True)
    (trusted_logs / "transcript.jsonl").write_text(
        json.dumps({"step_index": 0, "type": "USER_INPUT", "text": "driver"}) + "\n",
        encoding="utf-8",
    )
    stale_mismatched_brain_log = tmp_path / "brain" / "stale-other-conv" / "log.jsonl"
    stale_mismatched_brain_log.parent.mkdir(parents=True)
    stale_mismatched_brain_log.write_text(big_line + "\n", encoding="utf-8")
    res_driver = _run_pre_invocation(
        {
            "conversationId": conv_big,
            "artifactDirectoryPath": str(trusted_logs.parent.parent),
            "transcriptPath": str(stale_mismatched_brain_log),
        },
        home_dir=home_dir,
        ws=ws,
    )
    assert UUID_A in json.loads(res_driver.stdout)["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert not notice_big.exists()

    # 3) Mixed payload shape: notice staged for {"conversationId": "team:1"} (slot="team_1") is NOT
    # destroyed by an invocation carrying {"conversationId": "team:1", "session_id": "team:1"} (slot="team:1").
    _write_proof_cache(home_dir, "team_1", uuid_str=UUID_A, csid=CSID_A, origin="harness_backstop")
    subprocess.run(
        [sys.executable, "-I", str(HELPER), "--write-pending", "--slot=team_1", "--conversation-id=team:1"],
        env=_base_env(home_dir, ws),
        check=True,
    )
    mixed_notice = _pending_path(home_dir, "team:1")
    assert mixed_notice.is_file()

    res_mismatch_shape = _run_pre_invocation(
        {"conversationId": "team:1", "session_id": "team:1"},
        home_dir=home_dir,
        ws=ws,
    )
    assert res_mismatch_shape.stdout == "{}\n"
    assert mixed_notice.is_file(), "mismatched slot shape must not destroy pending notice"

    res_match_shape = _run_pre_invocation({"conversationId": "team:1"}, home_dir=home_dir, ws=ws)
    assert UUID_A in json.loads(res_match_shape.stdout)["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert not mixed_notice.exists()

    # 4) --expected-uuid mismatch skips staging (competing writer protection).
    subprocess.run(
        [
            sys.executable,
            "-I",
            str(HELPER),
            "--write-pending",
            "--slot=team_1",
            "--conversation-id=team:1",
            f"--expected-uuid={UUID_B}",
        ],
        env=_base_env(home_dir, ws),
        check=True,
    )
    assert not mixed_notice.exists()


def test_stop_with_mismatched_brain_directory_skips_auto_onboard_and_parent_checkin(tmp_path):
    """A child Stop carrying parent conversationId + mismatched brain/<child> neither binds the parent slot nor checks in under it."""
    home_dir = tmp_path / "home"
    ws = tmp_path / "ws"
    home_dir.mkdir()
    ws.mkdir()
    parent_cid = "conv-parent-stop-guard"

    class MockHandler(BaseHTTPRequestHandler):
        calls: list[dict] = []

        def log_message(self, fmt, *args):
            return

        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            MockHandler.calls.append(body)
            if body.get("name") == "onboard":
                resp = {
                    "success": True,
                    "result": {
                        "uuid": UUID_A,
                        "client_session_id": CSID_A,
                        "agent_id": "Antigravity_parent",
                        "onboard_origin": "harness_backstop",
                        "onboard_origin_basis": "explicit_argument",
                    },
                }
            else:
                resp = {"success": True, "result": {"ok": True}}
            raw = json.dumps(resp).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

    server = HTTPServer(("127.0.0.1", 0), MockHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    stop_env = _base_env(
        home_dir,
        ws,
        {
            "UNITARES_SERVER_URL": f"http://127.0.0.1:{port}",
            "UNITARES_AUTO_ONBOARD": "on",
            "UNITARES_CHECKIN_LOG": str(tmp_path / "checkins.log"),
        },
    )
    child_ide_art = home_dir / ".gemini" / "antigravity-ide" / "brain" / "child-subagent-id"
    child_ide_art.mkdir(parents=True)

    try:
        # 1) Unbound parent slot: child Stop with mismatched artifactDirectoryPath must NOT onboard or cache.
        res_child_unbound = subprocess.run(
            [str(POST_STOP_HOOK), "--host", "agy"],
            input=json.dumps(
                {
                    "conversationId": parent_cid,
                    "artifactDirectoryPath": str(child_ide_art),
                    "workspacePaths": [str(ws)],
                    "last_assistant_message": "Subagent finished.",
                }
            ),
            capture_output=True,
            text=True,
            cwd=str(ws),
            env=stop_env,
            timeout=15,
            check=False,
        )
        assert res_child_unbound.returncode == 0
        assert res_child_unbound.stdout == "{}\n"
        assert MockHandler.calls == []
        assert not (home_dir / ".unitares" / _slot_filename(parent_cid)).exists()
        assert not _pending_path(home_dir, parent_cid).exists()

        # 2) Parent's own Turn 1 Stop still auto-onboards and stages the parent's PreInvocation notice!
        parent_ide_art = home_dir / ".gemini" / "antigravity-ide" / "brain" / parent_cid
        parent_ide_art.mkdir(parents=True)
        res_parent_stop = subprocess.run(
            [str(POST_STOP_HOOK), "--host", "agy"],
            input=json.dumps(
                {
                    "conversationId": parent_cid,
                    "artifactDirectoryPath": str(parent_ide_art),
                    "workspacePaths": [str(ws)],
                    "last_assistant_message": "Parent Turn 1 complete.",
                }
            ),
            capture_output=True,
            text=True,
            cwd=str(ws),
            env=stop_env,
            timeout=15,
            check=False,
        )
        assert res_parent_stop.returncode == 0
        assert res_parent_stop.stdout == "{}\n"
        assert any(c.get("name") == "onboard" for c in MockHandler.calls)
        assert _pending_path(home_dir, parent_cid).is_file()

        # 3) Already-bound parent slot: child Stop with mismatched artifactDirectoryPath makes zero check-in calls.
        MockHandler.calls.clear()
        res_child_bound = subprocess.run(
            [str(POST_STOP_HOOK), "--host", "agy"],
            input=json.dumps(
                {
                    "conversationId": parent_cid,
                    "artifactDirectoryPath": str(child_ide_art),
                    "workspacePaths": [str(ws)],
                    "last_assistant_message": "Second subagent finished.",
                }
            ),
            capture_output=True,
            text=True,
            cwd=str(ws),
            env=stop_env,
            timeout=15,
            check=False,
        )
        assert res_child_bound.returncode == 0
        assert res_child_bound.stdout == "{}\n"
        assert MockHandler.calls == []
        assert _pending_path(home_dir, parent_cid).is_file()
    finally:
        server.shutdown()
        server.server_close()
