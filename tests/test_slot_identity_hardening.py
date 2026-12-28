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
import onboard_helper  # noqa: E402
import stale_binding  # noqa: E402
import stop_hook_event  # noqa: E402
from _session_lookup import _slot_filename  # noqa: E402


def _write_agy_tx(tx_path: Path, entries: list[dict[str, object]]) -> None:
    tx_path.parent.mkdir(parents=True, exist_ok=True)
    tx_path.write_text("\n".join(json.dumps(e) for e in entries) + "\n", encoding="utf-8")
    tx_path.chmod(0o600)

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

    assert elapsed < 4.5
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
    python_sentinel = tmp_path / "python3-was-invoked.sentinel"
    fake_py = no_python_bin / "python3"
    fake_py.write_text(
        f"#!/bin/sh\n: > '{python_sentinel}'\nexit 1\n",
        encoding="utf-8",
    )
    fake_py.chmod(0o755)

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
    assert not python_sentinel.exists()
    # Sanity-check the sentinel: when tool_use_id matches the recorded observation, python3 IS invoked.
    _run_hook(
        "post-stale-binding",
        {**healthy_event, "tool_use_id": "other-event-id"},
        home=home,
        workspace=workspace,
        extra_env={"PATH": str(no_python_bin)},
    )
    assert python_sentinel.exists()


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


def test_round3_sidecar_legacy_slots_agy_children_markers_and_hashed_caches(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Round 3: legacy custom sidecar slots, agy idle child mints, inconclusive Stop markers, and hashed cache CLI."""
    import stop_hook_event

    home = tmp_path / "home"
    workspace = tmp_path / "ws"
    home.mkdir(mode=0o700)
    workspace.mkdir(mode=0o700)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("ANTIGRAVITY_APP_DATA_DIR", raising=False)
    stale_ts = time.time() - 40.0 * 3600.0

    # 1. Claude Medium #1: legacy 0.4.96 sidecar custom slots with '_' or >=64 chars keep working and upgrade host_session_id
    for custom_slot in ("my_agent", "custom_daemon_slot_" + ("x" * 50)):
        legacy_path = home / ".unitares" / _slot_filename(custom_slot)
        cache_io.replace_session_cache(
            legacy_path,
            {
                "uuid": OLD_UUID,
                "client_session_id": OLD_CSID,
                "slot": custom_slot,
                "schema_version": 2,
                "prior_process": False,
            },
            home_path=legacy_path,
        )
        # Hook lookup still rejects host_session_id-less '_' / >=64-char records as ambiguous
        assert (
            session_lookup.load_authoritative_session_for_hook(
                workspace, json.dumps({"session_id": custom_slot})
            )
            == {}
        )
        sc_ws = tmp_path / f"ws-{custom_slot[:12]}"
        sc_ws.mkdir()
        sidecar = identity_sidecar.IdentitySidecar(
            server_url="http://127.0.0.1:8767",
            workspace=sc_ws,
            agent_name="ag",
            model_type="codex",
            default_slot=custom_slot,
        )
        assert sidecar.read_session(custom_slot)["uuid"] == OLD_UUID
        ens = sidecar.ensure_session(custom_slot)
        assert ens["status"] == "cached"
        assert ens["client_session_id"] == OLD_CSID
        monkeypatch.setattr(
            identity_sidecar,
            "_post_json",
            lambda _u, _pl, *_r: ({"result": {"success": True}}, 1, ""),
        )
        code, _ = sidecar.tool_call({"name": "sync_state", "arguments": {"response_text": "ok"}}, {})
        assert code == 200
        upgraded = json.loads(legacy_path.read_text(encoding="utf-8"))
        assert upgraded["host_session_id"] == custom_slot

    # 2. Codex P1 #1 & P2 #3: Antigravity Stop + PreToolUse preserve idle/inherited driver on unparented dispatch/dialectic_reviewer child mints, and child proof works while parent is idle
    for idx, child_reason in enumerate(("dispatch", "dialectic_reviewer")):
        cid = f"aaaa000{idx}-1111-4111-8111-111111111111"
        agy_path = _seed_slot(home, cid, prior_process=False)
        binding_activity.touch(cid, OLD_UUID, OLD_CSID, at=stale_ts)
        tx_file = (
            home
            / ".gemini"
            / "antigravity"
            / "brain"
            / cid
            / ".system_generated"
            / "logs"
            / "transcript.jsonl"
        )
        tx_file.parent.mkdir(parents=True, exist_ok=True)
        for ancestor in (
            home / ".gemini",
            home / ".gemini" / "antigravity",
            home / ".gemini" / "antigravity" / "brain",
            home / ".gemini" / "antigravity" / "brain" / cid,
            home / ".gemini" / "antigravity" / "brain" / cid / ".system_generated",
            tx_file.parent,
        ):
            os.chmod(ancestor, 0o700)
        child_csid = f"agent-agy-{child_reason[:4]}"
        entries = [
            {"step_index": 1, "type": "USER_INPUT", "content": "run worker"},
            {
                "step_index": 2,
                "type": "PLANNER_RESPONSE",
                "tool_calls": [
                    {
                        "id": f"tc-{idx}",
                        "name": "mcp_unitares-governance_start_session",
                        "args": {"force_new": True, "spawn_reason": child_reason},
                    }
                ],
            },
            {
                "step_index": 3,
                "type": "GENERIC",
                "tool_call_id": f"tc-{idx}",
                "status": "DONE",
                "content": json.dumps(
                    {
                        "success": True,
                        "is_new": True,
                        "agent_uuid": SUB_UUID,
                        "client_session_id": child_csid,
                    }
                ),
            },
        ]
        tx_file.write_text("\n".join(json.dumps(e) for e in entries) + "\n", encoding="utf-8")
        os.chmod(tx_file, 0o600)
        agy_payload = {
            "conversationId": cid,
            "transcriptPath": str(tx_file),
            "workspacePaths": [str(workspace)],
        }
        # In-turn PreToolUse while driver is idle allows child's explicit client_session_id
        pre_in_turn = _run_hook(
            "pre-governance-call",
            {
                **agy_payload,
                "toolCall": {
                    "id": f"tc-sync-{idx}",
                    "name": "mcp_unitares-governance_sync_state",
                    "args": {"client_session_id": child_csid, "response_text": "child ok"},
                },
            },
            home=home,
            workspace=workspace,
            host="agy",
        )
        assert json.loads(pre_in_turn.stdout)["decision"] == "allow"
        rec_status = stop_hook_event._recover_agy_identity_with_status(
            agy_payload,
            workspace=workspace,
            slot=cid,
        )
        assert rec_status == stop_hook_event._RECOVER_NONE
        assert json.loads(agy_path.read_text(encoding="utf-8"))["uuid"] == OLD_UUID
        # Subsequent turn PreToolUse while driver remains idle still accepts persisted child proof
        tx_file.write_text(
            json.dumps({"step_index": 10, "type": "USER_INPUT", "content": "next turn"}) + "\n",
            encoding="utf-8",
        )
        os.chmod(tx_file, 0o600)
        pre_next_turn = _run_hook(
            "pre-governance-call",
            {
                **agy_payload,
                "toolCall": {
                    "id": f"tc-sync2-{idx}",
                    "name": "mcp_unitares-governance_sync_state",
                    "args": {"client_session_id": child_csid, "response_text": "still ok"},
                },
            },
            home=home,
            workspace=workspace,
            host="agy",
        )
        assert json.loads(pre_next_turn.stdout)["decision"] == "allow"

    # Codex/Claude child minted while parent driver is idle can call sync_state, whereas pre-idle child stays denied
    codex_idle_slot = "slot-codex-idle-child-usable"
    codex_idle_path = _seed_slot(home, codex_idle_slot, prior_process=False)
    pre_idle_csid = "agent-pre-idle-child"
    assert session_lookup.record_subagent_session_proof(
        codex_idle_slot, pre_idle_csid, "44444444-4444-4444-8444-444444444444", owner_uuid=OLD_UUID
    )
    binding_activity.touch(codex_idle_slot, OLD_UUID, OLD_CSID, at=stale_ts)
    new_idle_child_csid = "agent-minted-during-idle"
    mint_ev = {
        "session_id": codex_idle_slot,
        "tool_use_id": "call-mint-while-idle",
        "tool_name": "mcp__unitares-governance__start_session",
        "tool_input": {"force_new": True, "spawn_reason": "dispatch"},
        "tool_response": {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(
                        {
                            "success": True,
                            "is_new": True,
                            "agent_uuid": SUB_UUID,
                            "client_session_id": new_idle_child_csid,
                        }
                    ),
                }
            ]
        },
    }
    _run_hook("pre-governance-call", mint_ev, home=home, workspace=workspace)
    _run_hook("post-identity", mint_ev, home=home, workspace=workspace)
    assert json.loads(codex_idle_path.read_text(encoding="utf-8"))["uuid"] == OLD_UUID
    allowed_child = _run_hook(
        "pre-governance-call",
        {
            "session_id": codex_idle_slot,
            "tool_use_id": "call-child-sync-idle",
            "tool_name": "mcp__unitares-governance__sync_state",
            "tool_input": {"client_session_id": new_idle_child_csid, "response_text": "child work"},
        },
        home=home,
        workspace=workspace,
    )
    assert "deny" not in allowed_child.stdout
    denied_pre_idle_child = _run_hook(
        "pre-governance-call",
        {
            "session_id": codex_idle_slot,
            "tool_use_id": "call-pre-idle-child-sync",
            "tool_name": "mcp__unitares-governance__sync_state",
            "tool_input": {"client_session_id": pre_idle_csid, "response_text": "stale child"},
        },
        home=home,
        workspace=workspace,
    )
    assert json.loads(denied_pre_idle_child.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"

    # 3. Codex P1 #2: inconclusive Antigravity Stop recovery keeps .agy-turn-mint-* across consecutive missing-transcript Stops
    missing_tx_cid = "bbbb0001-2222-4222-8222-222222222222"
    marker_file = stop_hook_event._agy_turn_mint_marker_path(missing_tx_cid)
    marker_file.parent.mkdir(parents=True, exist_ok=True)
    marker_file.write_text(json.dumps({"ts": time.time(), "tool_call_id": "tc-1"}), encoding="utf-8")
    missing_payload = {"conversationId": missing_tx_cid, "workspaceRoots": [str(workspace)]}
    for _ in range(2):
        st_rec = stop_hook_event._recover_agy_identity_with_status(
            missing_payload,
            workspace=workspace,
            slot=missing_tx_cid,
        )
        assert st_rec == stop_hook_event._RECOVER_INCONCLUSIVE
        assert marker_file.exists()

    # 4. Codex P2 #4 & P2 #5: direct set session + clear session owner guard for >256-char and sha256:<64 hex> IDs
    sc_cli = [sys.executable, str(REPO_ROOT / "scripts" / "session_cache.py")]
    cli_env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(home)}
    long_sid = "vendor-long-" + ("q" * 260)
    digest_owner_1 = "sha256:" + ("1234567890abcdef" * 4)
    digest_owner_2 = "sha256:" + "1234567890abcdef" + ("fedcba0987654321" * 3)
    for raw_vid in (long_sid, digest_owner_1):
        subprocess.run(
            [
                *sc_cli,
                "set",
                "session",
                "--workspace",
                str(workspace),
                "--slot",
                raw_vid,
                "--json",
                json.dumps({"uuid": NEW_UUID, "client_session_id": NEW_CSID}),
            ],
            env=cli_env,
            text=True,
            capture_output=True,
            check=True,
        )
        loaded = session_lookup.load_usable_session_for_hook(
            str(workspace), json.dumps({"session_id": raw_vid})
        )
        assert loaded["uuid"] == NEW_UUID
        assert loaded["client_session_id"] == NEW_CSID

    # Colliding digest_owner_2 (same first 16 hex chars -> same sid-1234567890abcdef filename) must be refused by clear!
    refused_clear = subprocess.run(
        [*sc_cli, "clear", "session", "--workspace", str(workspace), "--slot", digest_owner_2],
        env=cli_env,
        text=True,
        capture_output=True,
        check=False,
    )
    assert refused_clear.returncode == 1
    assert "refusing to clear" in refused_clear.stderr
    assert (
        session_lookup.load_usable_session_for_hook(
            str(workspace), json.dumps({"session_id": digest_owner_1})
        )["uuid"]
        == NEW_UUID
    )
    ok_clear = subprocess.run(
        [*sc_cli, "clear", "session", "--workspace", str(workspace), "--slot", digest_owner_1],
        env=cli_env,
        text=True,
        capture_output=True,
        check=False,
    )
    assert ok_clear.returncode == 0

    # 5. Codex P3 #6: discard-session-snapshot without --slot discards single-slot snapshots and exits 1 on multi-slot collision
    single_ev = "ev-single-slot-discard"
    subprocess.run(
        [*sc_cli, "snapshot-session", "--workspace", str(workspace), "--slot", "slot-one", "--event-id", single_ev],
        env=cli_env,
        text=True,
        capture_output=True,
        check=True,
    )
    snap_single_path = home / ".unitares" / "session-snapshots" / (
        __import__("hashlib").sha256(single_ev.encode("utf-8")).hexdigest()[:24] + ".json"
    )
    assert snap_single_path.exists()
    disc_single = subprocess.run(
        [*sc_cli, "discard-session-snapshot", "--workspace", str(workspace), "--event-id", single_ev],
        env=cli_env,
        text=True,
        capture_output=True,
        check=False,
    )
    assert disc_single.returncode == 0
    assert not snap_single_path.exists()

    multi_ev = "ev-multi-slot-discard"
    for s_name in ("slot-m1", "slot-m2"):
        subprocess.run(
            [*sc_cli, "snapshot-session", "--workspace", str(workspace), "--slot", s_name, "--event-id", multi_ev],
            env=cli_env,
            text=True,
            capture_output=True,
            check=True,
        )
    disc_multi = subprocess.run(
        [*sc_cli, "discard-session-snapshot", "--workspace", str(workspace), "--event-id", multi_ev],
        env=cli_env,
        text=True,
        capture_output=True,
        check=False,
    )
    assert disc_multi.returncode == 1
    assert "shared across multiple slots" in disc_multi.stderr


def test_round4_agy_out_of_order_call_ids_empty_slot_children_sidecar_gw_and_subagent_rebinds(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Round 4: out-of-order agy GENERIC tool_call_id, empty agy child mint parity, sidecar gateway idle proof, colliding digest child ledgers, host-subagent CSID rotation, Ok-wrapped failures, and uuid-only post-checkin."""
    import stop_hook_event

    home = tmp_path / "home"
    workspace = tmp_path / "ws"
    home.mkdir(mode=0o700)
    workspace.mkdir(mode=0o700)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("ANTIGRAVITY_APP_DATA_DIR", raising=False)
    stale_ts = time.time() - 40.0 * 3600.0

    def _mk_agy_tx(conv_id: str, rows: list[dict[str, object]]) -> Path:
        tx_p = (
            home
            / ".gemini"
            / "antigravity"
            / "brain"
            / conv_id
            / ".system_generated"
            / "logs"
            / "transcript.jsonl"
        )
        tx_p.parent.mkdir(parents=True, exist_ok=True)
        for anc in (
            home / ".gemini",
            home / ".gemini" / "antigravity",
            home / ".gemini" / "antigravity" / "brain",
            home / ".gemini" / "antigravity" / "brain" / conv_id,
            home / ".gemini" / "antigravity" / "brain" / conv_id / ".system_generated",
            tx_p.parent,
        ):
            os.chmod(anc, 0o700)
        tx_p.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
        os.chmod(tx_p, 0o600)
        return tx_p

    # 1. Codex P1 #1: out-of-order Antigravity GENERIC results match explicit tool_call_id instead of swapping driver & child
    ooo_cid = "cccc0001-1111-4111-8111-111111111111"
    ooo_tx = _mk_agy_tx(
        ooo_cid,
        [
            {"step_index": 1, "type": "USER_INPUT", "content": "parallel mints"},
            {
                "step_index": 2,
                "type": "PLANNER_RESPONSE",
                "tool_calls": [
                    {
                        "id": "call-driver",
                        "name": "mcp_unitares-governance_start_session",
                        "args": {"force_new": True},
                    },
                    {
                        "id": "call-child",
                        "name": "mcp_unitares-governance_start_session",
                        "args": {"force_new": True, "spawn_reason": "subagent"},
                    },
                ],
            },
            {
                "step_index": 3,
                "type": "GENERIC",
                "tool_call_id": "call-child",
                "status": "DONE",
                "content": json.dumps(
                    {
                        "success": True,
                        "is_new": True,
                        "agent_uuid": SUB_UUID,
                        "client_session_id": SUB_CSID,
                    }
                ),
            },
            {
                "step_index": 4,
                "type": "GENERIC",
                "tool_call_id": "call-driver",
                "status": "DONE",
                "content": json.dumps(
                    {
                        "success": True,
                        "is_new": True,
                        "agent_uuid": NEW_UUID,
                        "client_session_id": NEW_CSID,
                    }
                ),
            },
        ],
    )
    ooo_payload = {
        "conversationId": ooo_cid,
        "transcriptPath": str(ooo_tx),
        "workspacePaths": [str(workspace)],
    }
    rec_ooo = stop_hook_event._recover_agy_identity_with_status(
        ooo_payload, workspace=workspace, slot=ooo_cid
    )
    assert rec_ooo == stop_hook_event._RECOVER_COMMITTED
    assert json.loads(_home_slot_path(home, ooo_cid).read_text(encoding="utf-8"))["uuid"] == NEW_UUID
    assert (
        session_lookup.lookup_subagent_session_proof(
            json.dumps({"conversationId": ooo_cid}), SUB_CSID
        )
        == SUB_UUID
    )

    # 2. Codex P1 #2: child dispatch/dialectic_reviewer mints on an EMPTY Antigravity slot never claim driver slot; PreToolUse and Stop agree
    emp_cid = "dddd0001-2222-4222-8222-222222222222"
    emp_tx = _mk_agy_tx(
        emp_cid,
        [
            {"step_index": 1, "type": "USER_INPUT", "content": "child then driver"},
            {
                "step_index": 2,
                "type": "PLANNER_RESPONSE",
                "tool_calls": [
                    {
                        "id": "emp-child",
                        "name": "mcp_unitares-governance_start_session",
                        "args": {"force_new": True, "spawn_reason": "dispatch"},
                    }
                ],
            },
            {
                "step_index": 3,
                "type": "GENERIC",
                "tool_call_id": "emp-child",
                "status": "DONE",
                "content": json.dumps(
                    {
                        "success": True,
                        "is_new": True,
                        "agent_uuid": SUB_UUID,
                        "client_session_id": SUB_CSID,
                    }
                ),
            },
            {
                "step_index": 4,
                "type": "PLANNER_RESPONSE",
                "tool_calls": [
                    {
                        "id": "emp-drv",
                        "name": "mcp_unitares-governance_start_session",
                        "args": {"force_new": True},
                    }
                ],
            },
            {
                "step_index": 5,
                "type": "GENERIC",
                "tool_call_id": "emp-drv",
                "status": "DONE",
                "content": json.dumps(
                    {
                        "success": True,
                        "is_new": True,
                        "agent_uuid": NEW_UUID,
                        "client_session_id": NEW_CSID,
                    }
                ),
            },
        ],
    )
    emp_base = {
        "conversationId": emp_cid,
        "transcriptPath": str(emp_tx),
        "workspacePaths": [str(workspace)],
    }
    pre_emp = _run_hook(
        "pre-governance-call",
        {
            **emp_base,
            "toolCall": {
                "id": "emp-sync",
                "name": "mcp_unitares-governance_sync_state",
                "args": {"response_text": "driver call"},
            },
        },
        home=home,
        workspace=workspace,
        host="agy",
    )
    assert json.loads(pre_emp.stdout)["overwrite"]["client_session_id"] == NEW_CSID
    assert (
        stop_hook_event._recover_agy_identity_with_status(
            emp_base, workspace=workspace, slot=emp_cid
        )
        == stop_hook_event._RECOVER_COMMITTED
    )
    assert json.loads(_home_slot_path(home, emp_cid).read_text(encoding="utf-8"))["uuid"] == NEW_UUID

    # 3. Codex P1 #3 & P2 #6: sidecar gateway nested null/blank client_session_id on idle slot is refused, and Ok-wrapped failure does not touch idle binding
    sc_idle_slot = "slot-sc-gw-idle-r4"
    sc_idle_path = _seed_slot(home, sc_idle_slot, prior_process=False)
    binding_activity.touch(sc_idle_slot, OLD_UUID, OLD_CSID, at=stale_ts)
    sc_ws = tmp_path / "ws-sc-r4"
    sc_ws.mkdir()
    sidecar = identity_sidecar.IdentitySidecar(
        server_url="http://127.0.0.1:8767",
        workspace=sc_ws,
        agent_name="ag",
        model_type="codex",
        default_slot=sc_idle_slot,
    )
    monkeypatch.setattr(
        identity_sidecar,
        "_post_json",
        lambda _u, _pl, *_r: ({"result": {"Ok": {"success": False, "error": "bad"}}}, 1, ""),
    )
    for bad_inner_csid in ("", None):
        code_gw, _ = sidecar.tool_call(
            {
                "name": "use_tool",
                "arguments": {
                    "tool_name": "sync_state",
                    "client_session_id": OLD_CSID,
                    "arguments": {"client_session_id": bad_inner_csid, "response_text": "hi"},
                },
            },
            {},
        )
        assert code_gw == 409
    code_ok_fail, _ = sidecar.tool_call(
        {"name": "store_finding", "arguments": {"client_session_id": OLD_CSID, "summary": "x"}},
        {},
    )
    assert code_ok_fail == 200
    assert binding_activity.is_idle(sc_idle_path, sc_idle_slot, OLD_UUID, OLD_CSID)

    # 4. Codex P1 #4: colliding sha256:<64 hex> vendor IDs sharing first 16 hex chars keep isolated child-proof ledgers
    dig_a = "sha256:" + "abcdef0123456789" + ("1111" * 12)
    dig_b = "sha256:" + "abcdef0123456789" + ("2222" * 12)
    assert session_lookup.record_subagent_session_proof(
        dig_a, "agent-sub-dig-a", SUB_UUID, owner_uuid=""
    )
    assert (
        session_lookup.lookup_subagent_session_proof(
            json.dumps({"session_id": dig_b}), "agent-sub-dig-a", expected_owner_uuid=""
        )
        is None
    )
    session_lookup.adopt_unbound_subagent_proofs(dig_b, NEW_UUID)
    assert (
        session_lookup.lookup_subagent_session_proof(
            json.dumps({"session_id": dig_a}), "agent-sub-dig-a", expected_owner_uuid=""
        )
        == SUB_UUID
    )

    # 5. Codex P2 #5: host-marked subagent rebind rotates client_session_id in subagent proof ledger
    host_sub_slot = "slot-host-sub-rebind-r4"
    _seed_slot(home, host_sub_slot, prior_process=False)
    sub_mint_ev = {
        "session_id": host_sub_slot,
        "agent_id": "claude-sub-1",
        "tool_use_id": "call-sub-mint-r4",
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
    _run_hook("pre-governance-call", sub_mint_ev, home=home, workspace=workspace, host="claude")
    _run_hook("post-identity", sub_mint_ev, home=home, workspace=workspace, host="claude")
    rotated_sub_csid = "agent-33333333-rotated"
    sub_rebind_ev = {
        "session_id": host_sub_slot,
        "agent_id": "claude-sub-1",
        "tool_use_id": "call-sub-rebind-r4",
        "tool_name": "mcp__unitares-governance__bind_session",
        "tool_input": {"client_session_id": rotated_sub_csid, "resume": True},
        "tool_response": {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(
                        {
                            "success": True,
                            "bound": True,
                            "agent_uuid": SUB_UUID,
                        }
                    ),
                }
            ]
        },
    }
    _run_hook("pre-governance-call", sub_rebind_ev, home=home, workspace=workspace, host="claude")
    _run_hook("post-identity", sub_rebind_ev, home=home, workspace=workspace, host="claude")
    assert (
        session_lookup.lookup_subagent_session_proof(
            json.dumps({"session_id": host_sub_slot}), rotated_sub_csid
        )
        == SUB_UUID
    )
    pre_rot = _run_hook(
        "pre-governance-call",
        {
            "session_id": host_sub_slot,
            "agent_id": "claude-sub-1",
            "tool_use_id": "call-sub-rot-sync",
            "tool_name": "mcp__unitares-governance__sync_state",
            "tool_input": {"client_session_id": rotated_sub_csid, "response_text": "rotated ok"},
        },
        home=home,
        workspace=workspace,
        host="claude",
    )
    assert "deny" not in pre_rot.stdout

    # 6. Claude Medium #1 & Low #3: uuid-only post-checkin does not refresh idle activity without CSID proof, and corrupt .peek.json does not brick cache ops
    uonly_slot = "slot-uuid-only-checkin"
    uonly_path = _seed_slot(home, uonly_slot, prior_process=False)
    near_idle_ts = time.time() - 3600.0
    binding_activity.touch(uonly_slot, OLD_UUID, OLD_CSID, at=near_idle_ts)
    uonly_ev = {
        "session_id": uonly_slot,
        "tool_use_id": "call-uonly-chk",
        "tool_name": "mcp__unitares-governance__sync_state",
        "tool_input": {"agent_uuid": OLD_UUID, "response_text": "no csid"},
        "tool_response": {
            "content": [{"type": "text", "text": json.dumps({"success": True, "verdict": "proceed"})}]
        },
    }
    _run_hook("pre-governance-call", uonly_ev, home=home, workspace=workspace)
    _run_hook("post-checkin", uonly_ev, home=home, workspace=workspace)
    assert (binding_activity.last_active(uonly_path, uonly_slot, OLD_UUID, OLD_CSID) or 0.0) == pytest.approx(
        near_idle_ts, abs=2.0
    )

    peek_file = cache_io._peek_order_path(uonly_path)
    peek_file.write_text(json.dumps({"issued": "not-an-int", "committed_seq": "bad"}), encoding="utf-8")
    _cur_p, _g_p, _ag_p = cache_io.reserve_session_cache_snapshot(uonly_path, home_path=uonly_path)
    assert cache_io.clear_session_cache(uonly_path, home_path=uonly_path) is None


@pytest.mark.parametrize("child_reason", ["subagent", "dispatch", "dialectic_reviewer"])
def test_child_mint_on_empty_slot_does_not_claim_driver(
    tmp_path: Path,
    child_reason: str,
) -> None:
    """Unparented child mints and subagent mints on an empty slot do not claim driver, while parented dispatch does."""
    home = tmp_path / "home"
    workspace = tmp_path / "ws"
    home.mkdir()
    workspace.mkdir()
    slot = f"empty-child-{child_reason}"
    ev = {
        "session_id": slot,
        "cwd": str(workspace),
        "tool_use_id": f"call-empty-{child_reason}",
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
                            "client_session_id": SUB_CSID,
                        }
                    ),
                }
            ]
        },
    }
    _run_hook("pre-governance-call", ev, home=home, workspace=workspace, host="codex")
    _run_hook("post-identity", ev, home=home, workspace=workspace, host="codex")
    assert not _home_slot_path(home, slot).exists()

    if child_reason == "dispatch":
        disp_slot = "empty-parented-dispatch-cli"
        disp_ev = {
            "session_id": disp_slot,
            "cwd": str(workspace),
            "tool_use_id": "call-parented-dispatch",
            "tool_name": "mcp__unitares-governance__start_session",
            "tool_input": {
                "force_new": True,
                "parent_agent_id": OLD_UUID,
                "spawn_reason": "dispatch",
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
                            }
                        ),
                    }
                ]
            },
        }
        _run_hook("pre-governance-call", disp_ev, home=home, workspace=workspace, host="codex")
        _run_hook("post-identity", disp_ev, home=home, workspace=workspace, host="codex")
        assert json.loads(_home_slot_path(home, disp_slot).read_text(encoding="utf-8"))["uuid"] == NEW_UUID


def test_agy_mixed_call_ids_do_not_swap_driver_and_child(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Mixed ID-less and explicit-ID GENERIC results in one Antigravity batch fail closed without swapping driver/child."""
    home = tmp_path / "home"
    workspace = tmp_path / "ws"
    home.mkdir()
    workspace.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("ANTIGRAVITY_APP_DATA_DIR", str(home / ".gemini" / "antigravity"))
    slot = "cccccccc-1111-4222-8333-444444444444"
    tx = (
        home
        / ".gemini"
        / "antigravity"
        / "brain"
        / slot
        / ".system_generated"
        / "logs"
        / "transcript.jsonl"
    )
    _write_agy_tx(
        tx,
        [
            {"step_index": 0, "type": "USER_INPUT", "user_input": "start"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "tool_calls": [
                    {
                        "id": "call-drv",
                        "name": "mcp_unitares-governance_start_session",
                        "args": {"force_new": True},
                    },
                    {
                        "id": "call-sub",
                        "name": "mcp_unitares-governance_start_session",
                        "args": {"force_new": True, "spawn_reason": "subagent"},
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
                        "is_new": True,
                        "agent_uuid": SUB_UUID,
                        "client_session_id": SUB_CSID,
                    }
                ),
            },
            {
                "step_index": 3,
                "type": "GENERIC",
                "status": "DONE",
                "tool_call_id": "call-drv",
                "content": json.dumps(
                    {
                        "success": True,
                        "is_new": True,
                        "agent_uuid": NEW_UUID,
                        "client_session_id": NEW_CSID,
                    }
                ),
            },
        ],
    )
    payload = {"conversationId": slot, "transcriptPath": str(tx), "workspacePaths": [str(workspace)]}
    assert (
        stop_hook_event._recover_agy_identity_with_status(payload, workspace=workspace, slot=slot)
        == stop_hook_event._RECOVER_INCONCLUSIVE
    )
    assert not _home_slot_path(home, slot).exists()


def test_sidecar_empty_nested_csid_and_result_ok_envelope(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Sidecar refuses empty nested use_tool client_session_id on active slots and caches result.Ok identity mints."""
    monkeypatch.setenv("HOME", str(tmp_path))
    ws = tmp_path / "ws"
    ws.mkdir()
    slot = "slot-sc-ok-and-nested"
    sidecar = identity_sidecar.IdentitySidecar(
        server_url="http://127.0.0.1:8767",
        workspace=ws,
        agent_name="ag",
        model_type="codex",
        default_slot=slot,
    )
    assert (
        sidecar.update_cache_from_identity_response(
            slot,
            {
                "jsonrpc": "2.0",
                "id": 1,
                "result": {
                    "Ok": {
                        "success": True,
                        "is_new": True,
                        "agent_uuid": OLD_UUID,
                        "client_session_id": OLD_CSID,
                    }
                },
            },
            tool_name="start_session",
        )
        == "updated"
    )
    assert sidecar.read_session(slot)["uuid"] == OLD_UUID

    forwarded: list[object] = []
    monkeypatch.setattr(
        identity_sidecar,
        "_post_json",
        lambda _u, pl, *_r: (forwarded.append(pl), ({"result": {"success": True}}, 1, ""))[1],
    )
    for bad_inner in ("", None):
        status, body = sidecar.tool_call(
            {
                "name": "use_tool",
                "arguments": {
                    "tool_name": "store_finding",
                    "arguments": {"client_session_id": bad_inner, "summary": "x"},
                },
            },
            {},
        )
        assert status == 409
        assert "empty nested client_session_id" in body["error"]
    assert forwarded == []


def test_subagent_rebind_rejects_conflicting_uuid_and_preserves_ttl(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Subagent rebind refuses associating an existing child CSID with a different UUID, and reads do not extend TTL."""
    home = tmp_path / "home"
    workspace = tmp_path / "ws"
    home.mkdir()
    workspace.mkdir()
    monkeypatch.setenv("HOME", str(home))
    slot = "slot-sub-rebind-conflict"
    _seed_slot(home, slot, prior_process=False)
    assert session_lookup.record_subagent_session_proof(
        slot, SUB_CSID, SUB_UUID, owner_uuid=OLD_UUID
    )
    ledger_p = session_lookup._subagent_proof_ledger_path(slot)
    assert ledger_p is not None
    before_bytes = ledger_p.read_bytes()
    assert (
        session_lookup.lookup_subagent_session_proof(
            json.dumps({"session_id": slot}), SUB_CSID
        )
        == SUB_UUID
    )
    assert ledger_p.read_bytes() == before_bytes

    bad_rebind = {
        "session_id": slot,
        "agent_id": "claude-sub-x",
        "tool_use_id": "call-sub-bad-rebind",
        "tool_name": "mcp__unitares-governance__bind_session",
        "tool_input": {"client_session_id": SUB_CSID, "resume": True},
        "tool_response": {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(
                        {
                            "success": True,
                            "bound": True,
                            "agent_uuid": NEW_UUID,
                        }
                    ),
                }
            ]
        },
    }
    _run_hook("pre-governance-call", bad_rebind, home=home, workspace=workspace, host="claude")
    _run_hook("post-identity", bad_rebind, home=home, workspace=workspace, host="claude")
    assert (
        session_lookup.lookup_subagent_session_proof(
            json.dumps({"session_id": slot}), SUB_CSID
        )
        == SUB_UUID
    )


def test_onboard_intermediate_refusal_and_unflushed_agy_mint_marker(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """onboard_helper preserves intermediate result refusal flags across Ok unwrap, and Stop keeps unflushed current-turn mint markers."""
    home = tmp_path / "home"
    workspace = tmp_path / "ws"
    home.mkdir()
    workspace.mkdir()
    monkeypatch.setenv("HOME", str(home))
    for idx_b, bad_flag in enumerate(
        ({"refused": True}, {"bound": False}, {"identity_status": "unbound"})
    ):
        wrapped = {
            "result": {
                **bad_flag,
                "Ok": {
                    "success": True,
                    "agent_uuid": NEW_UUID,
                    "client_session_id": NEW_CSID,
                },
            }
        }
        unwrapped = onboard_helper.unwrap_tool_response(wrapped)
        assert unwrapped.get("success") is False
        assert onboard_helper.is_successful_onboard(unwrapped) is False

    monkeypatch.setenv("ANTIGRAVITY_APP_DATA_DIR", str(home / ".gemini" / "antigravity"))
    slot = "dddddddd-1111-4222-8333-444444444444"
    tx = (
        home
        / ".gemini"
        / "antigravity"
        / "brain"
        / slot
        / ".system_generated"
        / "logs"
        / "transcript.jsonl"
    )
    _write_agy_tx(tx, [{"step_index": 0, "type": "USER_INPUT", "user_input": "hello"}])
    marker_p = stop_hook_event._agy_turn_mint_marker_path(slot)
    marker_p.parent.mkdir(parents=True, exist_ok=True)
    marker_p.write_text(
        json.dumps(
            {
                "ts": time.time(),
                "turn_boundary_step": 0,
                "last_step": 0,
                "tool_call_id": "call-pending-mint",
                "baseline_failed_count": 0,
            }
        ),
        encoding="utf-8",
    )
    marker_p.chmod(0o600)
    payload = {"conversationId": slot, "transcriptPath": str(tx), "workspacePaths": [str(workspace)]}
    assert (
        stop_hook_event._recover_agy_identity_with_status(payload, workspace=workspace, slot=slot)
        == stop_hook_event._RECOVER_INCONCLUSIVE
    )
    assert marker_p.exists()


def test_codex_idle_non_rewrite_passthrough_and_claude_driver_child_proof_guard(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Codex idle slots do not deny suffixes Codex never injects, and Claude driver events reject child subagent proofs."""
    home = tmp_path / "home"
    workspace = tmp_path / "ws"
    home.mkdir()
    workspace.mkdir()
    monkeypatch.setenv("HOME", str(home))
    idle_slot = "slot-codex-idle-nonrewrite"
    _seed_slot(home, idle_slot, prior_process=False)
    binding_activity.touch(idle_slot, OLD_UUID, OLD_CSID, at=time.time() - 100000.0)
    res_codex = _run_hook(
        "pre-governance-call",
        {
            "session_id": idle_slot,
            "cwd": str(workspace),
            "tool_use_id": "call-codex-idle-sf",
            "tool_name": "mcp__unitares-governance__store_finding",
            "tool_input": {"summary": "note"},
        },
        home=home,
        workspace=workspace,
        host="codex",
    )
    assert "deny" not in res_codex.stdout

    claude_slot = "slot-claude-driver-child-guard"
    _seed_slot(home, claude_slot, prior_process=False)
    binding_activity.touch(claude_slot, OLD_UUID, OLD_CSID)
    session_lookup.record_subagent_session_proof(
        claude_slot, SUB_CSID, SUB_UUID, owner_uuid=OLD_UUID, kind="child"
    )
    res_drv = _run_hook(
        "pre-governance-call",
        {
            "session_id": claude_slot,
            "cwd": str(workspace),
            "tool_use_id": "call-claude-drv-child-csid",
            "tool_name": "mcp__unitares-governance__sync_state",
            "tool_input": {"client_session_id": SUB_CSID, "response_text": "driver using child"},
        },
        home=home,
        workspace=workspace,
        host="claude",
    )
    assert "deny" in res_drv.stdout
    res_sub = _run_hook(
        "pre-governance-call",
        {
            "session_id": claude_slot,
            "agent_id": "claude-sub-ok",
            "cwd": str(workspace),
            "tool_use_id": "call-claude-sub-child-csid",
            "tool_name": "mcp__unitares-governance__sync_state",
            "tool_input": {"client_session_id": SUB_CSID, "response_text": "sub using child"},
        },
        home=home,
        workspace=workspace,
        host="claude",
    )
    assert "deny" not in res_sub.stdout


def test_round6_idle_checkin_mtime_sidecar_503_agy_children_and_digest_onboard(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Round-5 review fixes: .active-less idle post-checkin, sidecar 503/cancelled touch, agy child mints, and digest onboard."""
    home = tmp_path / "home"
    workspace = tmp_path / "ws"
    home.mkdir()
    workspace.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("ANTIGRAVITY_APP_DATA_DIR", str(home / ".gemini" / "antigravity"))
    stale_ts = time.time() - 100000.0

    # 1. Codex P1 #2 & Claude Medium #2: .active-less idle slot stays idle after uuid-only or proofless post-checkin
    no_act_slot = "slot-no-active-idle-chk"
    no_act_path = _seed_slot(home, no_act_slot, prior_process=False)
    os.utime(no_act_path, (stale_ts, stale_ts))
    assert not binding_activity.activity_path(no_act_slot).exists()
    assert binding_activity.is_idle(no_act_path, no_act_slot, OLD_UUID, OLD_CSID)
    uonly_chk = {
        "session_id": no_act_slot,
        "cwd": str(workspace),
        "tool_use_id": "call-no-act-uonly",
        "tool_name": "mcp__unitares-governance__sync_state",
        "tool_input": {"agent_uuid": OLD_UUID, "response_text": "uuid only"},
        "tool_response": {
            "content": [{"type": "text", "text": json.dumps({"success": True, "verdict": "proceed"})}]
        },
    }
    _run_hook("pre-governance-call", uonly_chk, home=home, workspace=workspace, host="codex")
    _run_hook("post-checkin", uonly_chk, home=home, workspace=workspace, host="codex")
    assert binding_activity.is_idle(no_act_path, no_act_slot, OLD_UUID, OLD_CSID)

    # 2. Codex P1 #3: sidecar MCP HTTP 503 or status='cancelled' does not refresh binding_activity
    sc_slot = "slot-sidecar-503-cancel"
    sc_path = _seed_slot(home, sc_slot, prior_process=False)
    binding_activity.touch(sc_slot, OLD_UUID, OLD_CSID, at=stale_ts)
    sidecar = identity_sidecar.IdentitySidecar(
        server_url="http://127.0.0.1:8767",
        workspace=workspace,
        agent_name="ag",
        model_type="codex",
        default_slot=sc_slot,
    )
    monkeypatch.setattr(
        identity_sidecar,
        "_post_json_any",
        lambda *_a, **_k: ({"id": 7, "detail": "Service Unavailable"}, 503, 1, ""),
    )
    st_503, _ = sidecar.mcp_proxy(
        {
            "jsonrpc": "2.0",
            "id": 7,
            "method": "tools/call",
            "params": {
                "name": "store_finding",
                "arguments": {"client_session_id": OLD_CSID, "summary": "x"},
            },
        },
        {},
        "/mcp",
    )
    assert st_503 == 503
    assert binding_activity.is_idle(sc_path, sc_slot, OLD_UUID, OLD_CSID)

    monkeypatch.setattr(
        identity_sidecar,
        "_post_json_any",
        lambda *_a, **_k: (
            {"jsonrpc": "2.0", "id": 8, "result": {"status": "cancelled"}},
            200,
            1,
            "",
        ),
    )
    st_canc, _ = sidecar.mcp_proxy(
        {
            "jsonrpc": "2.0",
            "id": 8,
            "method": "tools/call",
            "params": {
                "name": "store_finding",
                "arguments": {"client_session_id": OLD_CSID, "summary": "x"},
            },
        },
        {},
        "/mcp",
    )
    assert st_canc == 200
    assert binding_activity.is_idle(sc_path, sc_slot, OLD_UUID, OLD_CSID)

    # 3. Codex P1 #1, P2 #4, & P2 #5: Antigravity unflushed mint after refusal_steps stays inconclusive,
    # and unparented dispatch child neither blocks first driver mint nor loses its child proof when driver mints later
    ref_cid = "eeeeeeee-1111-4222-8333-444444444444"
    ref_slot_path = _seed_slot(home, ref_cid, prior_process=False)
    binding_activity.touch(ref_cid, OLD_UUID, OLD_CSID)
    ref_tx = (
        home
        / ".gemini"
        / "antigravity"
        / "brain"
        / ref_cid
        / ".system_generated"
        / "logs"
        / "transcript.jsonl"
    )
    _write_agy_tx(
        ref_tx,
        [
            {"step_index": 0, "type": "USER_INPUT", "user_input": "turn"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "tool_calls": [
                    {
                        "id": "c-ref",
                        "name": "mcp_unitares-governance_sync_state",
                        "args": {"client_session_id": OLD_CSID, "response_text": "stale"},
                    }
                ],
            },
            {
                "step_index": 2,
                "type": "GENERIC",
                "status": "DONE",
                "tool_call_id": "c-ref",
                "content": json.dumps(
                    {
                        "refused": True,
                        "reason": "no_such_agent",
                        "surface_context": {"resume_rejected_reason": "stable_session_id_rejected"},
                    }
                ),
            },
        ],
    )
    ref_marker = stop_hook_event._agy_turn_mint_marker_path(ref_cid)
    ref_marker.write_text(
        json.dumps(
            {
                "ts": time.time(),
                "turn_boundary_step": 0,
                "last_step": 2,
                "tool_call_id": "c-pending-mint",
                "baseline_failed_count": 0,
            }
        ),
        encoding="utf-8",
    )
    ref_marker.chmod(0o600)
    assert (
        stop_hook_event._recover_agy_identity_with_status(
            {"conversationId": ref_cid, "transcriptPath": str(ref_tx), "workspacePaths": [str(workspace)]},
            workspace=workspace,
            slot=ref_cid,
        )
        == stop_hook_event._RECOVER_INCONCLUSIVE
    )
    assert ref_marker.exists()
    assert ref_slot_path.exists()

    child_first_cid = "ffffffff-1111-4222-8333-444444444444"
    cf_tx = (
        home
        / ".gemini"
        / "antigravity"
        / "brain"
        / child_first_cid
        / ".system_generated"
        / "logs"
        / "transcript.jsonl"
    )
    _write_agy_tx(cf_tx, [{"step_index": 0, "type": "USER_INPUT", "user_input": "go"}])
    pre_child_disp = _run_hook(
        "pre-governance-call",
        {
            "conversationId": child_first_cid,
            "transcriptPath": str(cf_tx),
            "workspacePaths": [str(workspace)],
            "toolCall": {
                "id": "cf-disp",
                "name": "mcp_unitares-governance_start_session",
                "args": {"force_new": True, "spawn_reason": "dispatch"},
            },
        },
        home=home,
        workspace=workspace,
        host="agy",
    )
    assert json.loads(pre_child_disp.stdout)["decision"] == "allow"
    assert not stop_hook_event._agy_turn_mint_marker_path(child_first_cid).exists()

    _write_agy_tx(
        cf_tx,
        [
            {"step_index": 0, "type": "USER_INPUT", "user_input": "go"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "tool_calls": [
                    {
                        "id": "cf-disp",
                        "name": "mcp_unitares-governance_start_session",
                        "args": {"force_new": True, "spawn_reason": "dispatch"},
                    }
                ],
            },
            {
                "step_index": 2,
                "type": "GENERIC",
                "status": "DONE",
                "tool_call_id": "cf-disp",
                "content": json.dumps(
                    {
                        "success": True,
                        "is_new": True,
                        "agent_uuid": SUB_UUID,
                        "client_session_id": SUB_CSID,
                    }
                ),
            },
            {
                "step_index": 3,
                "type": "PLANNER_RESPONSE",
                "tool_calls": [
                    {
                        "id": "cf-drv",
                        "name": "mcp_unitares-governance_start_session",
                        "args": {"force_new": True},
                    }
                ],
            },
            {
                "step_index": 4,
                "type": "GENERIC",
                "status": "DONE",
                "tool_call_id": "cf-drv",
                "content": json.dumps(
                    {
                        "success": True,
                        "is_new": True,
                        "agent_uuid": NEW_UUID,
                        "client_session_id": NEW_CSID,
                    }
                ),
            },
        ],
    )
    cf_info = stop_hook_event._inspect_current_turn_agy_onboards_internal(
        {"conversationId": child_first_cid, "transcriptPath": str(cf_tx), "workspacePaths": [str(workspace)]},
        workspace=workspace,
        persist_subagent_proofs=False,
    )
    assert (SUB_CSID, SUB_UUID) in cf_info.subagent_proofs

    # 4. Codex P2 #6 & Claude Low #4: standalone onboard_helper normalizes sha256:<64 hex> slots, and corrupt subagent JSON self-heals
    sha_slot = "sha256:" + ("ab" * 32)
    ob_out = onboard_helper.run_onboard(
        server_url="http://127.0.0.1:8767",
        agent_name="ag",
        model_type="codex",
        workspace=workspace,
        slot=sha_slot,
        post_json=lambda *_a, **_k: {
            "result": {
                "success": True,
                "is_new": True,
                "agent_uuid": NEW_UUID,
                "client_session_id": NEW_CSID,
            }
        },
    )
    assert ob_out["status"] in ("ok", "onboarded", "cached") or ob_out.get("uuid") == NEW_UUID
    assert session_lookup.load_usable_session_for_hook(
        workspace, json.dumps({"session_id": sha_slot})
    )["uuid"] == NEW_UUID

    corrupt_ledger = session_lookup._subagent_proof_ledger_path(sha_slot)
    assert corrupt_ledger is not None
    corrupt_ledger.parent.mkdir(parents=True, exist_ok=True)
    corrupt_ledger.write_text("{corrupt-json", encoding="utf-8")
    corrupt_ledger.chmod(0o600)
    assert session_lookup.check_subagent_session_proof_entry(
        json.dumps({"session_id": sha_slot}), SUB_CSID
    )[0] == "absent"
    assert not corrupt_ledger.exists()


def test_round7_ambiguous_agy_refusal_rollback_parented_dispatch_and_proofless_idle(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Round-6 review fixes: ambiguous batch refusal rollback, agy empty-slot parented dispatch, .active-less post-identity/proofless post-checkin, and sidecar cancelled check-in."""
    home = tmp_path / "home"
    workspace = tmp_path / "ws"
    home.mkdir()
    workspace.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("ANTIGRAVITY_APP_DATA_DIR", str(home / ".gemini" / "antigravity"))
    stale_ts = time.time() - 100000.0

    # 1. Codex P1 #1: mixed ID-less and explicit-ID GENERIC batch rolls back refusal_steps and subagent proofs
    amb_cid = "aaaa7777-1111-4222-8333-444444444444"
    amb_slot_p = _seed_slot(home, amb_cid, prior_process=False)
    binding_activity.touch(amb_cid, OLD_UUID, OLD_CSID)
    amb_tx = (
        home
        / ".gemini"
        / "antigravity"
        / "brain"
        / amb_cid
        / ".system_generated"
        / "logs"
        / "transcript.jsonl"
    )
    _write_agy_tx(
        amb_tx,
        [
            {"step_index": 0, "type": "USER_INPUT", "user_input": "go"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "tool_calls": [
                    {
                        "id": "c-drv-sync",
                        "name": "mcp_unitares-governance_sync_state",
                        "args": {"client_session_id": OLD_CSID, "response_text": "ok"},
                    },
                    {
                        "id": "c-sub-bad",
                        "name": "mcp_unitares-governance_sync_state",
                        "args": {"client_session_id": SUB_CSID, "response_text": "sub"},
                    },
                ],
            },
            {
                "step_index": 2,
                "type": "GENERIC",
                "status": "DONE",
                "content": json.dumps(
                    {
                        "refused": True,
                        "reason": "no_such_agent",
                        "surface_context": {"resume_rejected_reason": "stable_session_id_rejected"},
                    }
                ),
            },
            {
                "step_index": 3,
                "type": "GENERIC",
                "status": "DONE",
                "tool_call_id": "c-drv-sync",
                "content": json.dumps({"success": True, "verdict": "proceed"}),
            },
        ],
    )
    amb_info = stop_hook_event._inspect_current_turn_agy_onboards_internal(
        {"conversationId": amb_cid, "transcriptPath": str(amb_tx), "workspacePaths": [str(workspace)]},
        workspace=workspace,
        slot_already_live=True,
        persist_subagent_proofs=False,
    )
    assert amb_info.refusal_steps == ()
    stop_hook_event._recover_agy_identity_with_status(
        {"conversationId": amb_cid, "transcriptPath": str(amb_tx), "workspacePaths": [str(workspace)]},
        workspace=workspace,
        slot=amb_cid,
    )
    assert json.loads(amb_slot_p.read_text(encoding="utf-8")).get("prior_process") is not True

    # 2. Codex P1 #2 & Claude #2: parented dispatch on empty Antigravity slot commits as driver; unparented dispatch allowed on live bound agy slot
    disp_cid = "bbbb7777-1111-4222-8333-444444444444"
    disp_tx = (
        home
        / ".gemini"
        / "antigravity"
        / "brain"
        / disp_cid
        / ".system_generated"
        / "logs"
        / "transcript.jsonl"
    )
    _write_agy_tx(
        disp_tx,
        [
            {"step_index": 0, "type": "USER_INPUT", "user_input": "dispatch"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "tool_calls": [
                    {
                        "id": "d-mint",
                        "name": "mcp_unitares-governance_start_session",
                        "args": {
                            "force_new": True,
                            "parent_agent_id": OLD_UUID,
                            "spawn_reason": "dispatch",
                        },
                    }
                ],
            },
            {
                "step_index": 2,
                "type": "GENERIC",
                "status": "DONE",
                "tool_call_id": "d-mint",
                "content": json.dumps(
                    {
                        "success": True,
                        "is_new": True,
                        "agent_uuid": NEW_UUID,
                        "client_session_id": NEW_CSID,
                    }
                ),
            },
        ],
    )
    assert (
        stop_hook_event._recover_agy_identity_with_status(
            {"conversationId": disp_cid, "transcriptPath": str(disp_tx), "workspacePaths": [str(workspace)]},
            workspace=workspace,
            slot=disp_cid,
        )
        == stop_hook_event._RECOVER_COMMITTED
    )
    assert json.loads(_home_slot_path(home, disp_cid).read_text(encoding="utf-8"))["uuid"] == NEW_UUID
    binding_activity.touch(disp_cid, NEW_UUID, NEW_CSID)
    pre_live_disp = _run_hook(
        "pre-governance-call",
        {
            "conversationId": disp_cid,
            "transcriptPath": str(disp_tx),
            "workspacePaths": [str(workspace)],
            "toolCall": {
                "id": "live-unp-disp",
                "name": "mcp_unitares-governance_start_session",
                "args": {"force_new": True, "spawn_reason": "dispatch"},
            },
        },
        home=home,
        workspace=workspace,
        host="agy",
    )
    assert json.loads(pre_live_disp.stdout)["decision"] == "allow"

    # 3. Codex P1 #3 & P2 #4 / Claude Medium #1: unproven post-identity and proofless post-checkin on .active-less idle slot keep it idle
    id_idle_slot = "slot-id-unproven-idle"
    id_idle_p = _seed_slot(home, id_idle_slot, prior_process=False)
    os.utime(id_idle_p, (stale_ts, stale_ts))
    unp_id_ev = {
        "session_id": id_idle_slot,
        "cwd": str(workspace),
        "tool_use_id": "call-id-unp",
        "tool_name": "mcp__unitares-governance__identity",
        "tool_input": {"agent_uuid": OLD_UUID, "resume": True},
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
                            "identity_assurance": {"caller_proven": False, "tier": "weak"},
                        }
                    ),
                }
            ]
        },
    }
    _run_hook("pre-governance-call", unp_id_ev, home=home, workspace=workspace, host="codex")
    _run_hook("post-identity", unp_id_ev, home=home, workspace=workspace, host="codex")
    assert binding_activity.is_idle(id_idle_p, id_idle_slot, OLD_UUID, OLD_CSID)

    pl_idle_slot = "slot-proofless-chk-idle"
    pl_idle_p = _seed_slot(home, pl_idle_slot, prior_process=False)
    binding_activity.touch(pl_idle_slot, OLD_UUID, OLD_CSID)
    pl_ev = {
        "session_id": pl_idle_slot,
        "cwd": str(workspace),
        "tool_use_id": "call-pl-chk",
        "tool_name": "mcp__unitares-governance__sync_state",
        "tool_input": {"response_text": "proofless"},
        "tool_response": {
            "content": [{"type": "text", "text": json.dumps({"success": True, "verdict": "proceed"})}]
        },
    }
    _run_hook("pre-governance-call", pl_ev, home=home, workspace=workspace, host="codex")
    binding_activity.activity_path(pl_idle_slot).unlink(missing_ok=True)
    os.utime(pl_idle_p, (stale_ts, stale_ts))
    _run_hook("post-checkin", pl_ev, home=home, workspace=workspace, host="codex")
    assert binding_activity.is_idle(pl_idle_p, pl_idle_slot, OLD_UUID, OLD_CSID)

    # 4. Codex P2 #5: cancelled sidecar check-in with metrics does not stamp last_checkin_ts or refresh idle activity
    sc_chk_slot = "slot-sc-cancelled-chk"
    sc_chk_p = _seed_slot(home, sc_chk_slot, prior_process=False)
    binding_activity.touch(sc_chk_slot, OLD_UUID, OLD_CSID, at=stale_ts)
    sidecar = identity_sidecar.IdentitySidecar(
        server_url="http://127.0.0.1:8767",
        workspace=workspace,
        agent_name="ag",
        model_type="codex",
        default_slot=sc_chk_slot,
    )
    monkeypatch.setattr(
        identity_sidecar,
        "_post_json",
        lambda *_a, **_k: ({"result": {"status": "cancelled", "metrics": {}}}, 1, ""),
    )
    st_cc, _ = sidecar.tool_call(
        {"name": "sync_state", "arguments": {"client_session_id": OLD_CSID, "response_text": "x"}},
        {},
    )
    assert st_cc == 200
    assert binding_activity.is_idle(sc_chk_p, sc_chk_slot, OLD_UUID, OLD_CSID)
    assert "last_checkin_ts" not in json.loads(sc_chk_p.read_text(encoding="utf-8"))


def test_round8_same_turn_child_resume_idle_unproven_vendor_domain_sep_and_sidecar(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Round-7 review fixes: same-turn child resume, idle unproven rebind, vendor ID domain separation, sidecar cancelled identity & matching agent_id, and session_key."""
    home = tmp_path / "home"
    workspace = tmp_path / "ws"
    home.mkdir()
    workspace.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("ANTIGRAVITY_APP_DATA_DIR", str(home / ".gemini" / "antigravity"))
    stale_ts = time.time() - (binding_activity.idle_hours() * 3600 + 600)

    # 1. Codex P1 #1: unparented dispatch / dialectic_reviewer mint followed by same-turn identity resume never becomes driver
    for idx_sr, sr_child in enumerate(("dispatch", "dialectic_reviewer")):
        child_cid = f"cccc888{idx_sr}-1111-4222-8333-444444444444"
        child_tx = (
            home
            / ".gemini"
            / "antigravity"
            / "brain"
            / child_cid
            / ".system_generated"
            / "logs"
            / "transcript.jsonl"
        )
        _write_agy_tx(
            child_tx,
            [
                {"step_index": 0, "type": "USER_INPUT", "user_input": "spawn child then resume"},
                {
                    "step_index": 1,
                    "type": "PLANNER_RESPONSE",
                    "tool_calls": [
                        {
                            "id": "c-mint",
                            "name": "mcp_unitares-governance_start_session",
                            "args": {"force_new": True, "spawn_reason": sr_child},
                        }
                    ],
                },
                {
                    "step_index": 2,
                    "type": "GENERIC",
                    "status": "DONE",
                    "tool_call_id": "c-mint",
                    "content": json.dumps(
                        {
                            "success": True,
                            "is_new": True,
                            "agent_uuid": SUB_UUID,
                            "client_session_id": SUB_CSID,
                        }
                    ),
                },
                {
                    "step_index": 3,
                    "type": "PLANNER_RESPONSE",
                    "tool_calls": [
                        {
                            "id": "c-res",
                            "name": "mcp_unitares-governance_identity",
                            "args": {"client_session_id": SUB_CSID, "resume": True},
                        }
                    ],
                },
                {
                    "step_index": 4,
                    "type": "GENERIC",
                    "status": "DONE",
                    "tool_call_id": "c-res",
                    "content": json.dumps(
                        {
                            "success": True,
                            "resumed": True,
                            "identity_status": "resumed",
                            "agent_uuid": SUB_UUID,
                            "client_session_id": SUB_CSID,
                            "session_resolution_source": "explicit_client_session_id",
                        }
                    ),
                },
            ],
        )
        rec_st = stop_hook_event._recover_agy_identity_with_status(
            {
                "conversationId": child_cid,
                "transcriptPath": str(child_tx),
                "workspacePaths": [str(workspace)],
            },
            workspace=workspace,
            slot=child_cid,
        )
        assert rec_st == stop_hook_event._RECOVER_NONE
        assert (
            session_lookup.load_usable_session_for_hook(
                workspace, json.dumps({"conversationId": child_cid})
            )
            == {}
        )
        assert (
            session_lookup.lookup_subagent_session_proof(
                json.dumps({"conversationId": child_cid}),
                SUB_CSID,
                expected_owner_uuid="",
            )
            == SUB_UUID
        )

    # 2. Codex P1 #2: unproven rebind with differing CSID on idle slot (even with recent cache file mtime or superseded snapshot) never revives idle binding
    idle_unp_slot = "slot-idle-unproven-diff-csid-r8"
    idle_unp_p = _seed_slot(home, idle_unp_slot, prior_process=False)
    binding_activity.touch(idle_unp_slot, OLD_UUID, OLD_CSID, at=stale_ts)
    # Cache file mtime is recent, while `.active` for (OLD_UUID, OLD_CSID) is stale/idle!
    now_recent = time.time()
    os.utime(idle_unp_p, (now_recent, now_recent))
    diff_csid_ev = {
        "session_id": idle_unp_slot,
        "cwd": str(workspace),
        "tool_use_id": "call-unp-diff-csid",
        "tool_name": "mcp__unitares-governance__identity",
        "tool_input": {"agent_uuid": OLD_UUID},
        "tool_response": {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(
                        {
                            "success": True,
                            "resumed": True,
                            "agent_uuid": OLD_UUID,
                            "client_session_id": "agent-unproven-rotated-csid",
                            "identity_assurance": {"caller_proven": False, "tier": "weak"},
                        }
                    ),
                }
            ]
        },
    }
    _run_hook("pre-governance-call", diff_csid_ev, home=home, workspace=workspace, host="codex")
    _run_hook("post-identity", diff_csid_ev, home=home, workspace=workspace, host="codex")
    assert binding_activity.is_idle(idle_unp_p, idle_unp_slot, OLD_UUID, OLD_CSID)
    assert json.loads(idle_unp_p.read_text(encoding="utf-8"))["client_session_id"] == OLD_CSID

    # 3. Codex P1 #3 & Claude Low #13: long >256-char vendor ID and literal sha256:/long-sha256: vendor IDs are strictly isolated
    import hashlib
    from _slot_from_stdin import canonical_vendor_owner_id, slot_key_for_vendor_id

    long_v = "vendor-r8-long-" + ("z" * 280)
    lit_sha_raw = f"sha256:{hashlib.sha256(long_v.encode('utf-8')).hexdigest()}"
    lit_sha_long = f"sha256:{hashlib.sha256(b'long:' + long_v.encode('utf-8')).hexdigest()}"
    lit_long_tag = f"long-sha256:{hashlib.sha256(b'long:' + long_v.encode('utf-8')).hexdigest()}"
    canon_ids = {
        canonical_vendor_owner_id(v)
        for v in (long_v, lit_sha_raw, lit_sha_long, lit_long_tag)
    }
    assert len(canon_ids) == 4
    long_ev = {
        "session_id": long_v,
        "cwd": str(workspace),
        "tool_use_id": "call-long-v-r8",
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
                            "state_summary": {"session_key": "mcp:transport-session-1"},
                        }
                    ),
                }
            ]
        },
    }
    _run_hook("pre-governance-call", long_ev, home=home, workspace=workspace, host="codex")
    _run_hook("post-identity", long_ev, home=home, workspace=workspace, host="codex")
    assert (
        session_lookup.load_usable_session_for_hook(
            workspace, json.dumps({"session_id": long_v})
        )["uuid"]
        == NEW_UUID
    )
    for other_vid in (lit_sha_raw, lit_sha_long, lit_long_tag):
        assert (
            session_lookup.load_usable_session_for_hook(
                workspace, json.dumps({"session_id": other_vid})
            )
            == {}
        )
        assert (
            session_lookup._subagent_proof_ledger_path(other_vid)
            != session_lookup._subagent_proof_ledger_path(long_v)
        )
    assert slot_key_for_vendor_id("bad\x07control") == ""

    # 4. Codex P2 #4 & P2 #5 + Claude Medium #2: sidecar cancelled identity rejected; matching agent_id succeeds on active bound slot; bind_session truncated session_key succeeds
    sc_r8_slot = "slot-sc-r8"
    sc_r8_p = _seed_slot(home, sc_r8_slot, prior_process=False)
    sc_rec = json.loads(sc_r8_p.read_text(encoding="utf-8"))
    sc_rec["agent_id"] = "Bound_Owner"
    sc_r8_p.write_text(json.dumps(sc_rec), encoding="utf-8")
    (workspace / ".unitares").mkdir(parents=True, exist_ok=True)
    (workspace / ".unitares" / f"session-{sc_r8_slot}.json").write_text(
        json.dumps(sc_rec), encoding="utf-8"
    )
    binding_activity.touch(sc_r8_slot, OLD_UUID, OLD_CSID, at=stale_ts)
    sc_r8 = identity_sidecar.IdentitySidecar(
        server_url="http://127.0.0.1:8767",
        workspace=workspace,
        agent_name="ag",
        model_type="codex",
        default_slot=sc_r8_slot,
    )
    monkeypatch.setattr(
        identity_sidecar,
        "_post_json",
        lambda *_a, **_k: ({"result": {"status": "cancelled", "agent_uuid": OLD_UUID}}, 1, ""),
    )
    st_cid, body_cid = sc_r8.tool_call(
        {"name": "identity", "arguments": {"client_session_id": OLD_CSID, "resume": True}},
        {},
    )
    assert st_cid == 200
    assert body_cid["sidecar"]["identity_cache_update"] == "refused_failed_response"
    assert binding_activity.is_idle(sc_r8_p, sc_r8_slot, OLD_UUID, OLD_CSID)

    # Now activate binding and test matching agent_id on sync_state & store_finding + bind_session with truncated session_key
    binding_activity.touch(sc_r8_slot, OLD_UUID, OLD_CSID)
    monkeypatch.setattr(
        identity_sidecar,
        "_post_json",
        lambda *_a, **_k: (
            {
                "result": {
                    "success": True,
                    "verdict": "proceed",
                    "session_key": OLD_CSID[:20] + "...",
                }
            },
            1,
            "",
        ),
    )
    for t_nm, t_args in (
        ("sync_state", {"agent_id": "Bound_Owner", "response_text": "ok"}),
        ("store_finding", {"agent_id": "Bound_Owner", "summary": "ok"}),
    ):
        st_aid, _ = sc_r8.tool_call({"name": t_nm, "arguments": dict(t_args)}, {})
        assert st_aid == 200

    # 5. Claude Low #4 & #5: unadopted owner_uuid="" subagent entries survive driver proof write, and co_resident kind survives host-subagent rebind
    unadopted_slot = "slot-unadopted-and-coresident-r8"
    assert session_lookup.record_subagent_session_proof(
        unadopted_slot, "agent-unadopted-1", SUB_UUID, kind="child", owner_uuid=""
    )
    _seed_slot(home, unadopted_slot, prior_process=False)
    binding_activity.touch(unadopted_slot, OLD_UUID, OLD_CSID)
    assert session_lookup.record_subagent_session_proof(
        unadopted_slot,
        "agent-coresident-1",
        NEW_UUID,
        kind="co_resident",
        owner_uuid=OLD_UUID,
    )
    session_lookup.adopt_unbound_subagent_proofs(unadopted_slot, OLD_UUID)
    entries_after = session_lookup.load_all_subagent_proof_entries(unadopted_slot)
    assert len(entries_after) == 2
    sub_rb_ev = {
        "session_id": unadopted_slot,
        "cwd": str(workspace),
        "agent_id": "claude-sub-r8",
        "tool_use_id": "call-sub-cores-rb",
        "tool_name": "mcp__unitares-governance__bind_session",
        "tool_input": {"client_session_id": "agent-coresident-2", "strict": True},
        "tool_response": {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(
                        {
                            "success": True,
                            "bound": True,
                            "agent_uuid": NEW_UUID,
                            "session_key": "agent-coresident-2..."[:23],
                        }
                    ),
                }
            ]
        },
    }
    _run_hook("pre-governance-call", sub_rb_ev, home=home, workspace=workspace, host="claude")
    _run_hook("post-identity", sub_rb_ev, home=home, workspace=workspace, host="claude")
    st_cr, u_cr, k_cr = session_lookup.check_subagent_session_proof_entry(
        json.dumps({"session_id": unadopted_slot}),
        "agent-coresident-2",
        expected_owner_uuid=OLD_UUID,
    )
    assert (st_cr, u_cr, k_cr) == ("present", NEW_UUID, "co_resident")


def test_round9_eviction_replacement_cancelled_envelopes_atomic_preserve_and_encoded_adoption(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Round-8 review fixes: in-turn rejection dispatch replacement, cancelled onboard/checkin envelopes, atomic preserve-activity, encoded child adoption, and csid redaction."""
    home = tmp_path / "home"
    workspace = tmp_path / "ws"
    home.mkdir()
    workspace.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("ANTIGRAVITY_APP_DATA_DIR", str(home / ".gemini" / "antigravity"))
    stale_ts = time.time() - (binding_activity.idle_hours() * 3600 + 600)

    # 1. Codex P1 #1: live-bound Antigravity slot suffers in-turn rejection and recovers with parented dispatch successor
    ev_rep_cid = "dddd9991-1111-4222-8333-444444444444"
    ev_rep_p = _seed_slot(home, ev_rep_cid, prior_process=False)
    binding_activity.touch(ev_rep_cid, OLD_UUID, OLD_CSID)
    ev_rep_tx = (
        home
        / ".gemini"
        / "antigravity"
        / "brain"
        / ev_rep_cid
        / ".system_generated"
        / "logs"
        / "transcript.jsonl"
    )
    _write_agy_tx(
        ev_rep_tx,
        [
            {"step_index": 0, "type": "USER_INPUT", "user_input": "evict then dispatch successor"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "tool_calls": [
                    {
                        "id": "call-evict",
                        "name": "mcp_unitares-governance_sync_state",
                        "args": {"client_session_id": OLD_CSID, "response_text": "ping"},
                    }
                ],
            },
            {
                "step_index": 2,
                "type": "GENERIC",
                "status": "DONE",
                "tool_call_id": "call-evict",
                "content": json.dumps(
                    {
                        "success": False,
                        "error_code": "STRICT_IDENTITY_REQUIRED",
                        "reason": "no_such_agent",
                        "client_session_id": OLD_CSID,
                        "surface_context": {"resume_rejected_reason": "stable_session_id_rejected"},
                    }
                ),
            },
            {
                "step_index": 3,
                "type": "PLANNER_RESPONSE",
                "tool_calls": [
                    {
                        "id": "call-succ-disp",
                        "name": "mcp_unitares-governance_start_session",
                        "args": {
                            "force_new": True,
                            "parent_agent_id": OLD_UUID,
                            "spawn_reason": "dispatch",
                        },
                    }
                ],
            },
            {
                "step_index": 4,
                "type": "GENERIC",
                "status": "DONE",
                "tool_call_id": "call-succ-disp",
                "content": json.dumps(
                    {
                        "success": True,
                        "is_new": True,
                        "agent_uuid": NEW_UUID,
                        "client_session_id": NEW_CSID,
                    }
                ),
            },
        ],
    )
    assert (
        stop_hook_event._recover_agy_identity_with_status(
            {
                "conversationId": ev_rep_cid,
                "transcriptPath": str(ev_rep_tx),
                "workspacePaths": [str(workspace)],
            },
            workspace=workspace,
            slot=ev_rep_cid,
        )
        == stop_hook_event._RECOVER_COMMITTED
    )
    ev_rep_after = json.loads(ev_rep_p.read_text(encoding="utf-8"))
    assert ev_rep_after["uuid"] == NEW_UUID
    assert ev_rep_after["client_session_id"] == NEW_CSID
    assert ev_rep_after.get("prior_process") is not True

    # 2. Codex P1 #2: CANCELLED Antigravity transcript step and cancelled result.Ok envelope rejected
    canc_cid = "dddd9992-1111-4222-8333-444444444444"
    canc_tx = (
        home
        / ".gemini"
        / "antigravity"
        / "brain"
        / canc_cid
        / ".system_generated"
        / "logs"
        / "transcript.jsonl"
    )
    _write_agy_tx(
        canc_tx,
        [
            {"step_index": 0, "type": "USER_INPUT", "user_input": "cancelled onboard"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "tool_calls": [
                    {
                        "id": "call-canc",
                        "name": "mcp_unitares-governance_start_session",
                        "args": {"force_new": True},
                    }
                ],
            },
            {
                "step_index": 2,
                "type": "GENERIC",
                "status": "CANCELLED",
                "tool_call_id": "call-canc",
                "content": json.dumps(
                    {
                        "success": True,
                        "is_new": True,
                        "agent_uuid": NEW_UUID,
                        "client_session_id": NEW_CSID,
                    }
                ),
            },
        ],
    )
    assert (
        stop_hook_event._recover_agy_identity_with_status(
            {
                "conversationId": canc_cid,
                "transcriptPath": str(canc_tx),
                "workspacePaths": [str(workspace)],
            },
            workspace=workspace,
            slot=canc_cid,
        )
        == stop_hook_event._RECOVER_NONE
    )
    canc_wrapped = {
        "result": {
            "status": "cancelled",
            "Ok": {
                "success": True,
                "is_new": True,
                "agent_uuid": NEW_UUID,
                "client_session_id": NEW_CSID,
            },
        }
    }
    unw_canc = onboard_helper.unwrap_tool_response(canc_wrapped)
    assert onboard_helper.is_successful_onboard(unw_canc) is False

    # 3. Codex P2 #4 & Claude Low #7: cancelled check-in envelope does not acknowledge edits; leading-dash slot works
    dash_slot = "-leading-dash-slot-r9"
    dash_p = _seed_slot(home, dash_slot, prior_process=False)
    binding_activity.touch(dash_slot, OLD_UUID, OLD_CSID)
    canc_chk_ev = {
        "session_id": dash_slot,
        "cwd": str(workspace),
        "tool_use_id": "call-canc-chk-r9",
        "tool_name": "mcp__unitares-governance__sync_state",
        "tool_input": {"client_session_id": OLD_CSID, "response_text": "cancelled"},
        "tool_response": {"status": "cancelled", "Ok": {"success": True}},
    }
    _run_hook("pre-governance-call", canc_chk_ev, home=home, workspace=workspace, host="codex")
    _run_hook("post-checkin", canc_chk_ev, home=home, workspace=workspace, host="codex")
    assert "last_checkin_ts" not in json.loads(dash_p.read_text(encoding="utf-8"))

    # 4. Codex P1 #3 & P2 #6 + Claude Medium #1: UUID-only metadata check-in on idle slot preserves idle activity AND leaves unbound child proofs unadopted; bare identity() redacts csid
    idle_meta_slot = "slot-idle-meta-unadopted-r9"
    idle_meta_p = _seed_slot(home, idle_meta_slot, prior_process=False)
    binding_activity.touch(idle_meta_slot, OLD_UUID, OLD_CSID, at=stale_ts)
    assert session_lookup.record_subagent_session_proof(
        idle_meta_slot, SUB_CSID, SUB_UUID, kind="child", owner_uuid=""
    )
    bare_id_res = _run_hook(
        "pre-governance-call",
        {
            "session_id": idle_meta_slot,
            "cwd": str(workspace),
            "tool_use_id": "call-idle-bare-id-r9",
            "tool_name": "mcp__unitares-governance__identity",
            "tool_input": {},
        },
        home=home,
        workspace=workspace,
        host="codex",
    )
    bare_id_deny = json.loads(bare_id_res.stdout)["hookSpecificOutput"]["permissionDecisionReason"]
    assert OLD_CSID not in bare_id_deny
    assert "identity(client_session_id=..., resume=true)" in bare_id_deny

    uuid_only_chk = {
        "session_id": idle_meta_slot,
        "cwd": str(workspace),
        "tool_use_id": "call-idle-uuid-only-chk-r9",
        "tool_name": "mcp__unitares-governance__sync_state",
        "tool_input": {"agent_uuid": OLD_UUID, "response_text": "lean uuid checkin"},
        "tool_response": {"content": [{"type": "text", "text": json.dumps({"success": True})}]},
    }
    _run_hook("pre-governance-call", uuid_only_chk, home=home, workspace=workspace, host="codex")
    _run_hook("post-checkin", uuid_only_chk, home=home, workspace=workspace, host="codex")
    assert binding_activity.is_idle(idle_meta_p, idle_meta_slot, OLD_UUID, OLD_CSID)
    assert (
        session_lookup.lookup_subagent_session_proof(
            json.dumps({"session_id": idle_meta_slot}), SUB_CSID
        )
        == SUB_UUID
    )

    # 5. Codex P2 #5: unbound child proofs under >256-char and lit:-encoded vendor IDs are adopted when driver binds
    for idx_enc, enc_vid in enumerate(
        ("vendor-long-adopt-" + ("w" * 280), "long-sha256:" + ("ab" * 32))
    ):
        enc_child_csid = f"agent-enc-child-{idx_enc}"
        assert session_lookup.record_subagent_session_proof(
            enc_vid, enc_child_csid, SUB_UUID, kind="child", owner_uuid=""
        )
        drv_bind_ev = {
            "session_id": enc_vid,
            "cwd": str(workspace),
            "tool_use_id": f"call-enc-drv-bind-{idx_enc}",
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
        _run_hook("pre-governance-call", drv_bind_ev, home=home, workspace=workspace, host="codex")
        _run_hook("post-identity", drv_bind_ev, home=home, workspace=workspace, host="codex")
        assert (
            session_lookup.lookup_subagent_session_proof(
                json.dumps({"session_id": enc_vid}), enc_child_csid
            )
            == SUB_UUID
        )

    # 6. Round-9 Codex P1: cancelled/failed post-stale-binding responses never reactivate an idle binding or adopt unbound child proofs
    sb_idle_slot = "slot-sb-cancelled-idle-r10"
    sb_idle_p = _seed_slot(home, sb_idle_slot, prior_process=False)
    binding_activity.touch(sb_idle_slot, OLD_UUID, OLD_CSID, at=stale_ts)
    assert session_lookup.record_subagent_session_proof(
        sb_idle_slot, SUB_CSID, SUB_UUID, kind="child", owner_uuid=""
    )
    for idx_sb, bad_sb_resp in enumerate(
        (
            {"status": "cancelled", "Ok": {"success": True}},
            {"cancelled": True, "success": True},
            {"state_summary": {"status": "timed_out"}, "success": True},
        )
    ):
        sb_ev = {
            "session_id": sb_idle_slot,
            "cwd": str(workspace),
            "tool_use_id": f"call-sb-canc-{idx_sb}",
            "tool_name": "mcp__unitares-governance__store_finding",
            "tool_input": {"client_session_id": OLD_CSID, "summary": "x"},
            "tool_response": bad_sb_resp,
        }
        _run_hook("pre-governance-call", sb_ev, home=home, workspace=workspace, host="codex")
        _run_hook("post-stale-binding", sb_ev, home=home, workspace=workspace, host="codex")
        assert binding_activity.is_idle(sb_idle_p, sb_idle_slot, OLD_UUID, OLD_CSID)
        assert (
            session_lookup.lookup_subagent_session_proof(
                json.dumps({"session_id": sb_idle_slot}), SUB_CSID
            )
            == SUB_UUID
        )

    # 7. Round-10 Anthropic review: refused clear session preserves .agy-turn-mint-* and agy-pretool-inject state
    import argparse
    import hashlib

    import agy_pre_invocation
    import session_cache

    leg_cache = home / ".unitares" / "session-a_b.json"
    leg_cache.write_text(
        json.dumps(
            {
                "uuid": OLD_UUID,
                "client_session_id": OLD_CSID,
                "slot": "a_b",
                "host_session_id": "a:b",
                "schema_version": 2,
            }
        ),
        encoding="utf-8",
    )
    leg_cache.chmod(0o600)
    other_raw = "a.b"
    other_dig = hashlib.sha256(other_raw.encode("utf-8")).hexdigest()[:16]
    mint_keep = home / ".unitares" / f".agy-turn-mint-a_b-{other_dig}.json"
    inj_keep_dir = home / ".unitares" / "agy-pretool-inject"
    inj_keep_dir.mkdir(parents=True, exist_ok=True)
    inj_keep = inj_keep_dir / f"inj-a_b-{other_dig}.json"
    mint_keep.write_text("{}", encoding="utf-8")
    inj_keep.write_text("{}", encoding="utf-8")
    rc_refused = session_cache.cmd_clear(
        argparse.Namespace(kind="session", workspace=str(workspace), slot=other_raw)
    )
    assert rc_refused == 1
    assert mint_keep.exists()
    assert inj_keep.exists()

    # And _claim_and_read_notice honors Windows os.name == "nt" mode exemption
    win_notice_dir = home / ".unitares"
    win_notice = win_notice_dir / ".agy-pending-notice-win-test.json"
    win_notice.write_text(json.dumps({"uuid": OLD_UUID}), encoding="utf-8")
    win_notice.chmod(0o666)
    monkeypatch.setattr(agy_pre_invocation.os, "name", "nt")
    assert agy_pre_invocation._claim_and_read_notice(win_notice) == {"uuid": OLD_UUID}
