"""Regression tests for slot authority, sidecar idle proof, and hook hardening."""

from __future__ import annotations

import fcntl
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import _session_cache_io as cache_io  # noqa: E402
import _session_lookup as session_lookup  # noqa: E402
import binding_activity  # noqa: E402
import identity_sidecar  # noqa: E402
import stale_binding  # noqa: E402
from _session_lookup import _slot_filename  # noqa: E402

OLD_UUID = "11111111-1111-4111-8111-111111111111"
NEW_UUID = "22222222-2222-4222-8222-222222222222"
SUB_UUID = "33333333-3333-4333-8333-333333333333"
OLD_CSID = "agent-11111111-111"
NEW_CSID = "agent-22222222-222"
SUB_CSID = "agent-33333333-333"


def _home_slot_path(home: Path, slot: str) -> Path:
    return home / ".unitares" / _slot_filename(slot)


def _seed_slot(
    home: Path,
    slot: str,
    *,
    uuid: str = OLD_UUID,
    csid: str = OLD_CSID,
    prior_process: bool = False,
    prior_process_reason: str = "",
) -> Path:
    path = _home_slot_path(home, slot)
    record: dict[str, object] = {
        "uuid": uuid,
        "client_session_id": csid,
        "slot": slot,
        "host_session_id": slot,
        "schema_version": 2,
        "prior_process": prior_process,
    }
    if prior_process_reason:
        record["prior_process_reason"] = prior_process_reason
    cache_io.replace_session_cache(path, record, home_path=path)
    return path


def _run_hook(
    hook_name: str,
    payload: dict[str, object],
    *,
    home: Path,
    workspace: Path,
    host: str = "codex",
    extra_env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    env = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin:/usr/local/bin"),
        "HOME": str(home),
        "PWD": str(workspace),
        "UNITARES_TEST_OUTCOMES": "off",
    }
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        [str(REPO_ROOT / "hooks" / hook_name), "--host", host],
        input=json.dumps(payload),
        env=env,
        cwd=str(workspace),
        text=True,
        capture_output=True,
        timeout=15,
        check=True,
    )


@pytest.mark.parametrize("spawn_reason", ["explicit", "compaction"])
@pytest.mark.parametrize("lineage_state", ["rejected_coincidental", "rejected_cross_role"])
def test_prior_process_slot_caches_successor_when_lineage_edge_cleared(
    tmp_path: Path,
    spawn_reason: str,
    lineage_state: str,
) -> None:
    """Plain prior_process slots must cache positive successor mints even if lineage_state is rejected_*."""
    home = tmp_path / "home"
    workspace = tmp_path / "ws"
    home.mkdir()
    workspace.mkdir()
    slot = "slot-prior-lin-cleared"
    slot_path = _seed_slot(
        home,
        slot,
        prior_process=True,
        prior_process_reason="process_restart",
    )

    tool_input = {
        "force_new": True,
        "parent_agent_id": OLD_UUID,
        "spawn_reason": spawn_reason,
    }
    event = {
        "session_id": slot,
        "tool_use_id": f"call-{spawn_reason}-{lineage_state}",
        "tool_name": "mcp__unitares-governance__start_session",
        "tool_input": tool_input,
        "tool_response": {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(
                        {
                            "success": True,
                            "is_new": True,
                            "agent_uuid": NEW_UUID,
                            "client_session_id": NEW_CSID,
                            "state_summary": {"lineage_state": lineage_state},
                        }
                    ),
                }
            ]
        },
    }
    _run_hook("pre-governance-call", event, home=home, workspace=workspace)
    _run_hook("post-identity", event, home=home, workspace=workspace)

    cached = json.loads(slot_path.read_text(encoding="utf-8"))
    assert cached["uuid"] == NEW_UUID
    assert cached["client_session_id"] == NEW_CSID
    assert cached["prior_process"] is False


def test_live_slot_still_ignores_rejected_lineage_mint_and_explicit_lineage_rejected(
    tmp_path: Path,
) -> None:
    """Active live slots must not be overwritten by rejected_* mints, and explicit lineage_rejected stays refused."""
    home = tmp_path / "home"
    workspace = tmp_path / "ws"
    home.mkdir()
    workspace.mkdir()

    live_slot = "slot-live-protected"
    live_path = _seed_slot(home, live_slot, prior_process=False)
    binding_activity.touch(live_slot, OLD_UUID, OLD_CSID)
    live_event = {
        "session_id": live_slot,
        "tool_use_id": "call-live-rej",
        "tool_name": "mcp__unitares-governance__start_session",
        "tool_input": {
            "force_new": True,
            "parent_agent_id": OLD_UUID,
            "spawn_reason": "explicit",
        },
        "tool_response": {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(
                        {
                            "success": True,
                            "is_new": True,
                            "agent_uuid": NEW_UUID,
                            "client_session_id": NEW_CSID,
                            "state_summary": {"lineage_state": "rejected_coincidental"},
                        }
                    ),
                }
            ]
        },
    }
    _run_hook("pre-governance-call", live_event, home=home, workspace=workspace)
    _run_hook("post-identity", live_event, home=home, workspace=workspace)
    assert json.loads(live_path.read_text(encoding="utf-8"))["uuid"] == OLD_UUID

    prior_slot = "slot-prior-explicit-rej"
    prior_path = _seed_slot(home, prior_slot, prior_process=True)
    explicit_rej_event = {
        "session_id": prior_slot,
        "tool_use_id": "call-explicit-lin-rej",
        "tool_name": "mcp__unitares-governance__start_session",
        "tool_input": {
            "force_new": True,
            "parent_agent_id": OLD_UUID,
            "spawn_reason": "explicit",
        },
        "tool_response": {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(
                        {
                            "success": True,
                            "is_new": True,
                            "lineage_rejected": True,
                            "agent_uuid": NEW_UUID,
                            "client_session_id": NEW_CSID,
                        }
                    ),
                }
            ]
        },
    }
    _run_hook("pre-governance-call", explicit_rej_event, home=home, workspace=workspace)
    _run_hook("post-identity", explicit_rej_event, home=home, workspace=workspace)
    assert json.loads(prior_path.read_text(encoding="utf-8"))["uuid"] == OLD_UUID


def test_pre_governance_call_skips_shell_snapshot_fallback_after_lock_timeout(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """When in-process snapshot hits lock contention TimeoutError, bash fallback must not re-wait on the lock."""
    home = tmp_path / "home"
    workspace = tmp_path / "ws"
    home.mkdir()
    workspace.mkdir()
    monkeypatch.setenv("HOME", str(home))
    slot = "slot-snap-timeout"
    _seed_slot(home, slot, prior_process=False)
    binding_activity.touch(slot, OLD_UUID, OLD_CSID)

    snap_lock_path = home / ".unitares" / ".session-snapshots.lock"
    snap_lock_path.parent.mkdir(parents=True, exist_ok=True)
    lock_fd = os.open(str(snap_lock_path), os.O_CREAT | os.O_RDWR, 0o600)
    try:
        fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        t0 = time.monotonic()
        res = _run_hook(
            "pre-governance-call",
            {
                "session_id": slot,
                "tool_use_id": "call-checkin-lock-busy",
                "tool_name": "mcp__unitares-governance__sync_state",
                "tool_input": {"response_text": "progress"},
            },
            home=home,
            workspace=workspace,
            extra_env={"UNITARES_CACHE_LOCK_TIMEOUT_S": "0.15"},
        )
        elapsed = time.monotonic() - t0
    finally:
        fcntl.flock(lock_fd, fcntl.LOCK_UN)
        os.close(lock_fd)

    assert elapsed < 3.2
    parsed = json.loads(res.stdout)
    injected = parsed["hookSpecificOutput"]["updatedInput"]
    assert injected["client_session_id"] == OLD_CSID


def test_idle_sidecar_proof_activity_touch_and_mirror_fault_isolation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Idle sidecar bindings block proofless writes, allow explicit CSID proof/resume, and isolate mirror errors."""
    monkeypatch.setenv("HOME", str(tmp_path))
    slot = "slot-sidecar-idle-113"
    _seed_slot(tmp_path, slot, prior_process=False)
    ws_dir = tmp_path / "ws-sidecar"
    ws_dir.mkdir()

    calls: list[object] = []
    sidecar = identity_sidecar.IdentitySidecar(
        server_url="http://127.0.0.1:8767",
        workspace=ws_dir,
        agent_name="ag",
        model_type="codex",
        default_slot=slot,
    )
    monkeypatch.setattr(
        identity_sidecar,
        "_post_json",
        lambda _url, payload, *_rest: (calls.append(payload), ({"result": {"success": True}}, 1, ""))[1],
    )
    monkeypatch.setattr(
        identity_sidecar,
        "_post_json_any",
        lambda _url, payload, *_rest: (
            calls.append(payload),
            ([{"jsonrpc": "2.0", "id": 1, "result": {"success": True}}], 200, 1, ""),
        )[1],
    )
    monkeypatch.setattr(
        identity_sidecar,
        "submit_checkin",
        lambda **kwargs: (calls.append(kwargs), "sent")[1],
    )

    recent_ts = time.time() - 3600.0
    binding_activity.touch(slot, OLD_UUID, OLD_CSID, at=recent_ts)
    status_active, _ = sidecar.tool_call({"name": "knowledge", "arguments": {"action": "search"}}, {})
    assert status_active == 200
    assert (binding_activity.last_active(_home_slot_path(tmp_path, slot), slot, OLD_UUID, OLD_CSID) or 0.0) > recent_ts + 1000.0

    idle_ts = time.time() - 90000.0
    binding_activity.touch(slot, OLD_UUID, OLD_CSID, at=idle_ts)
    calls.clear()
    status_write, _ = sidecar.tool_call({"name": "store_finding", "arguments": {"summary": "s"}}, {})
    assert status_write == 409
    status_mcp_write, _ = sidecar.mcp_proxy(
        {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "sync_state", "arguments": {"response_text": "ok"}}},
        {},
        "/mcp",
    )
    assert status_mcp_write == 409
    assert calls == []

    status_read, _ = sidecar.tool_call({"name": "search_shared_memory", "arguments": {"query": "q"}}, {})
    assert status_read == 200
    assert "client_session_id" not in calls[-1]["arguments"]  # type: ignore[index]

    status_explicit, _ = sidecar.tool_call(
        {"name": "store_finding", "arguments": {"summary": "s", "client_session_id": OLD_CSID}},
        {},
    )
    assert status_explicit == 200
    assert (binding_activity.last_active(_home_slot_path(tmp_path, slot), slot, OLD_UUID, OLD_CSID) or 0.0) > idle_ts + 1000.0

    binding_activity.touch(slot, OLD_UUID, OLD_CSID, at=idle_ts)
    monkeypatch.setattr(
        identity_sidecar,
        "_post_json",
        lambda _url, payload, *_rest: (
            calls.append(payload),
            (
                {
                    "result": {
                        "success": True,
                        "resumed": True,
                        "agent_uuid": OLD_UUID,
                        "client_session_id": OLD_CSID,
                    }
                },
                1,
                "",
            ),
        )[1],
    )
    status_resume, _ = sidecar.tool_call(
        {"name": "identity", "arguments": {"client_session_id": OLD_CSID, "resume": True}},
        {},
    )
    assert status_resume == 200
    assert sidecar.ensure_session(slot)["status"] == "cached"
    status_checkin, _ = sidecar.turn_checkin({"response_text": "ok"}, {})
    assert status_checkin == 200

    # Workspace mirror failure during stamp_session must not invalidate HOME mirror_valid
    ws_mirror = ws_dir / ".unitares" / _slot_filename(slot)
    ws_mirror.parent.mkdir(parents=True, exist_ok=True)
    ws_mirror.write_text(_home_slot_path(tmp_path, slot).read_text(encoding="utf-8"), encoding="utf-8")
    _, gen = identity_sidecar._peek_cache_snapshot(ws_dir, slot)
    orig_write = identity_sidecar.write_json_dict_unlocked
    orig_unlink = Path.unlink

    def fail_ws_write(path: Path, data: dict[str, object]) -> None:
        if path == ws_mirror:
            raise PermissionError("deny workspace mirror write")
        orig_write(path, data)

    def fail_ws_unlink(self_path: Path, *args: object, **kwargs: object) -> None:
        if self_path == ws_mirror:
            raise PermissionError("deny workspace mirror unlink")
        orig_unlink(self_path, *args, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(identity_sidecar, "write_json_dict_unlocked", fail_ws_write)
    monkeypatch.setattr(Path, "unlink", fail_ws_unlink)
    try:
        sidecar.stamp_session(slot, expected_generation=gen, response={"success": True})
    finally:
        monkeypatch.setattr(identity_sidecar, "write_json_dict_unlocked", orig_write)
        monkeypatch.setattr(Path, "unlink", orig_unlink)

    assert cache_io.home_session_mirror_is_valid(_home_slot_path(tmp_path, slot))
    assert "last_checkin_ts" in json.loads(_home_slot_path(tmp_path, slot).read_text(encoding="utf-8"))


def test_subagent_snapshot_clear_guard_cache_clear_authority_and_stale_binding_fast_path(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Delayed subagent mints obey clear-guard, failed unlink keeps mirror invalid, and post-stale-binding exits fast."""
    home = tmp_path / "home"
    workspace = tmp_path / "ws"
    home.mkdir()
    workspace.mkdir()
    monkeypatch.setenv("HOME", str(home))

    slot = "slot-subagent-clear-guard"
    _seed_slot(home, slot, prior_process=False)
    sub_event = {
        "session_id": slot,
        "agent_id": "sub-worker-1",
        "tool_use_id": "call-sub-delayed",
        "tool_name": "mcp__unitares-governance__start_session",
        "tool_input": {"force_new": True, "spawn_reason": "subagent"},
        "tool_response": {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(
                        {
                            "success": True,
                            "is_new": True,
                            "agent_uuid": SUB_UUID,
                            "client_session_id": SUB_CSID,
                        }
                    ),
                }
            ]
        },
    }
    _run_hook("pre-governance-call", sub_event, home=home, workspace=workspace, host="claude")
    _seed_slot(home, slot, uuid=NEW_UUID, csid=NEW_CSID, prior_process=False)
    _run_hook("post-identity", sub_event, home=home, workspace=workspace, host="claude")
    assert session_lookup.lookup_subagent_session_proof(json.dumps({"session_id": slot}), SUB_CSID) is None

    # Failed unlink on already-invalidated HOME cache must not restore mirror_valid=True
    clear_slot = "slot-clear-fail"
    clear_path = _seed_slot(home, clear_slot, prior_process=False)
    authority_path = cache_io.cache_authority_path(clear_path)
    cache_io._write_authority_unlocked(authority_path, generation=8, mirror_valid=False)
    orig_unlink = Path.unlink

    def deny_home_unlink(self_path: Path, *args: object, **kwargs: object) -> None:
        if self_path == clear_path:
            raise PermissionError("deny home cache unlink")
        orig_unlink(self_path, *args, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(Path, "unlink", deny_home_unlink)
    try:
        with pytest.raises(PermissionError):
            cache_io.clear_session_cache(clear_path, home_path=clear_path)
    finally:
        monkeypatch.setattr(Path, "unlink", orig_unlink)
    assert not cache_io.home_session_mirror_is_valid(clear_path)

    # post-stale-binding pure-bash fast path when pending observation belongs to another event_id
    fast_slot = "slot-fast-stale"
    _seed_slot(home, fast_slot, prior_process=False)
    stale_binding.record_call_generation(workspace, fast_slot, "other-event-id")
    no_python_bin = tmp_path / "no-python-bin"
    no_python_bin.mkdir()
    for tool_bin in ("bash", "head", "dirname"):
        found_bin = shutil.which(tool_bin)
        assert found_bin is not None
        os.symlink(found_bin, no_python_bin / tool_bin)

    healthy_event = {
        "session_id": fast_slot,
        "tool_use_id": "this-call-event-id",
        "tool_name": "mcp__unitares-governance__sync_state",
        "tool_input": {"client_session_id": OLD_CSID, "response_text": "ok"},
        "tool_response": {"content": [{"type": "text", "text": json.dumps({"success": True})}]},
    }
    res = _run_hook(
        "post-stale-binding",
        healthy_event,
        home=home,
        workspace=workspace,
        extra_env={"PATH": str(no_python_bin)},
    )
    assert res.returncode == 0
    assert res.stderr == ""


def test_round2_clear_active_stamp_nested_event_id_idle_child_sidecar_failures_and_digest_slot(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify all 6 Round-1 review fixes across slot clear, stale-binding, idle child, sidecar, and sha256: slot."""
    home = tmp_path / "home"
    workspace = tmp_path / "ws"
    home.mkdir()
    workspace.mkdir()
    monkeypatch.setenv("HOME", str(home))

    # 1. Claude Medium #1: clear removes .active stamp AND empty-cache resume refreshes stale .active stamp
    clear_slot = "slot-clear-resume"
    slot_path = _seed_slot(home, clear_slot, prior_process=False)
    stale_ts = time.time() - 172800.0
    binding_activity.touch(clear_slot, OLD_UUID, OLD_CSID, at=stale_ts)
    assert binding_activity.activity_path(clear_slot).is_file()
    clear_res = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts" / "session_cache.py"),
            "clear",
            "session",
            "--workspace",
            str(workspace),
            "--slot",
            clear_slot,
        ],
        env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(home)},
        text=True,
        capture_output=True,
        check=True,
    )
    assert clear_res.returncode == 0
    assert not binding_activity.activity_path(clear_slot).exists()

    # Even if an old .active stamp still existed on an empty cache, resuming refreshes it
    binding_activity.touch(clear_slot, OLD_UUID, OLD_CSID, at=stale_ts)
    resume_event = {
        "session_id": clear_slot,
        "tool_use_id": "call-empty-resume",
        "tool_name": "mcp__unitares-governance__identity",
        "tool_input": {"client_session_id": OLD_CSID, "resume": True},
        "tool_response": {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(
                        {
                            "success": True,
                            "resumed": True,
                            "agent_uuid": OLD_UUID,
                            "client_session_id": OLD_CSID,
                        }
                    ),
                }
            ]
        },
    }
    _run_hook("pre-governance-call", resume_event, home=home, workspace=workspace)
    _run_hook("post-identity", resume_event, home=home, workspace=workspace)
    assert not binding_activity.is_idle(slot_path, clear_slot, OLD_UUID, OLD_CSID)
    pre_sync = _run_hook(
        "pre-governance-call",
        {
            "session_id": clear_slot,
            "tool_use_id": "call-after-clear-resume",
            "tool_name": "mcp__unitares-governance__sync_state",
            "tool_input": {"response_text": "fresh"},
        },
        home=home,
        workspace=workspace,
    )
    assert json.loads(pre_sync.stdout)["hookSpecificOutput"]["updatedInput"]["client_session_id"] == OLD_CSID

    # 2. Claude Low #2: post-stale-binding matches envelope event_id even when tool_input has nested tool_use_id first
    nested_slot = "slot-nested-evid"
    nested_path = _seed_slot(home, nested_slot, prior_process=False)
    old_act = time.time() - 3600.0
    binding_activity.touch(nested_slot, OLD_UUID, OLD_CSID, at=old_act)
    stale_binding.record_call_generation(
        workspace,
        nested_slot,
        "real-outer-event",
        used_cached_csid=True,
        session_record={"uuid": OLD_UUID, "client_session_id": OLD_CSID, "prior_process": False},
    )
    nested_payload = {
        "session_id": nested_slot,
        "tool_input": {"tool_use_id": "nested-inner-id", "client_session_id": OLD_CSID},
        "tool_name": "mcp__unitares-governance__sync_state",
        "tool_response": {"content": [{"type": "text", "text": json.dumps({"success": True})}]},
        "tool_use_id": "real-outer-event",
    }
    _run_hook("post-stale-binding", nested_payload, home=home, workspace=workspace)
    assert (binding_activity.last_active(nested_path, nested_slot, OLD_UUID, OLD_CSID) or 0.0) > old_act + 1000.0

    # 3. Codex P1 #1: dispatch and dialectic_reviewer child mints never overwrite an idle driver
    for child_reason in ("dispatch", "dialectic_reviewer"):
        idle_slot = f"slot-idle-{child_reason[:4]}"
        idle_path = _seed_slot(home, idle_slot, prior_process=False)
        binding_activity.touch(idle_slot, OLD_UUID, OLD_CSID, at=stale_ts)
        child_csid = f"agent-child-{child_reason[:4]}"
        child_ev = {
            "session_id": idle_slot,
            "tool_use_id": f"call-idle-{child_reason}",
            "tool_name": "mcp__unitares-governance__start_session",
            "tool_input": {"force_new": True, "spawn_reason": child_reason},
            "tool_response": {
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(
                            {
                                "success": True,
                                "is_new": True,
                                "agent_uuid": SUB_UUID,
                                "client_session_id": child_csid,
                            }
                        ),
                    }
                ]
            },
        }
        _run_hook("pre-governance-call", child_ev, home=home, workspace=workspace)
        _run_hook("post-identity", child_ev, home=home, workspace=workspace)
        assert json.loads(idle_path.read_text(encoding="utf-8"))["uuid"] == OLD_UUID
        assert (
            session_lookup.lookup_subagent_session_proof(json.dumps({"session_id": idle_slot}), child_csid)
            == SUB_UUID
        )

    # 4. Codex P1 #2 & P2 #3: sidecar failed ensure_session blocks proofless writes, and failed response doesn't reactivate idle
    sc_slot = "slot-sidecar-fail-guards"
    sc_ws = tmp_path / "ws-sc-guards"
    sc_ws.mkdir()
    forwarded: list[object] = []
    sidecar = identity_sidecar.IdentitySidecar(
        server_url="http://127.0.0.1:8767",
        workspace=sc_ws,
        agent_name="ag",
        model_type="codex",
        default_slot=sc_slot,
    )
    monkeypatch.setattr(
        identity_sidecar,
        "_post_json",
        lambda _u, pl, *_r: (forwarded.append(pl), ({"result": {"success": True}}, 1, ""))[1],
    )
    for err_status, expected_http in (
        ("cache_lock_timeout", 503),
        ("onboard_in_progress", 503),
        ("slot_collision", 409),
        ("onboard_superseded", 409),
        ("onboard_failed", 409),
    ):
        monkeypatch.setattr(sidecar, "ensure_session", lambda _s, st=err_status: {"status": st})
        code, _ = sidecar.tool_call({"name": "sync_state", "arguments": {"response_text": "x"}}, {})
        assert code == expected_http
    assert forwarded == []

    # Failed response returning {} from unwrap_tool_response must not touch idle binding
    idle_sc_slot = "slot-sc-fail-resp"
    idle_sc_path = _seed_slot(home, idle_sc_slot, prior_process=False)
    binding_activity.touch(idle_sc_slot, OLD_UUID, OLD_CSID, at=stale_ts)
    sidecar_idle = identity_sidecar.IdentitySidecar(
        server_url="http://127.0.0.1:8767",
        workspace=sc_ws,
        agent_name="ag",
        model_type="codex",
        default_slot=idle_sc_slot,
    )
    monkeypatch.setattr(
        identity_sidecar,
        "_post_json",
        lambda _u, pl, *_r: (
            forwarded.append(pl),
            ({"result": {"success": False, "content": [{"type": "text", "text": "failed"}]}}, 1, ""),
        )[1],
    )
    code_fail, _ = sidecar_idle.tool_call(
        {"name": "store_finding", "arguments": {"summary": "s", "client_session_id": OLD_CSID}},
        {},
    )
    assert code_fail == 200
    assert binding_activity.is_idle(idle_sc_path, idle_sc_slot, OLD_UUID, OLD_CSID)

    # 5. Codex P2 #4: literal vendor session_id matching sha256:<64 lowercase hex> round-trips consistently
    digest_sid = "sha256:" + ("a1b2c3d4" * 8)
    digest_event = {
        "session_id": digest_sid,
        "tool_use_id": "call-digest-sid",
        "tool_name": "mcp__unitares-governance__start_session",
        "tool_input": {"force_new": True},
        "tool_response": {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(
                        {
                            "success": True,
                            "is_new": True,
                            "agent_uuid": NEW_UUID,
                            "client_session_id": NEW_CSID,
                        }
                    ),
                }
            ]
        },
    }
    _run_hook("pre-governance-call", digest_event, home=home, workspace=workspace)
    _run_hook("post-identity", digest_event, home=home, workspace=workspace)
    usable = session_lookup.load_usable_session_for_hook(
        str(workspace), json.dumps({"session_id": digest_sid})
    )
    assert usable["uuid"] == NEW_UUID
    assert usable["client_session_id"] == NEW_CSID
