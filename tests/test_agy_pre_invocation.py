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
    """Subagents (parent/rootConversationId or step-0 SYSTEM_MESSAGE transcript) leave notice intact."""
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
        {"conversationId": conv_id, "rootConversationId": "conv-other-root"},
        {"conversationId": conv_id, "root_conversation_id": "conv-other-root"},
    ):
        res_sub = _run_pre_invocation(payload, home_dir=home_dir, ws=ws)
        assert res_sub.returncode == 0
        assert res_sub.stdout == "{}\n"
        assert notice_file.is_file()

    # 2) Subagent whose transcript step 0 is SYSTEM_MESSAGE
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

    # 3) Root invocation (even with matching rootConversationId == conversationId) receives notice.
    res_root = _run_pre_invocation(
        {"conversationId": conv_id, "rootConversationId": conv_id},
        home_dir=home_dir,
        ws=ws,
    )
    assert res_root.returncode == 0
    assert UUID_A in json.loads(res_root.stdout)["injectSteps"][0]["systemMessage"]["systemMessage"]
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
