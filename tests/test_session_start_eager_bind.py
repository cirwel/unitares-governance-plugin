"""SessionStart binds the process at startup when harness onboarding is on.

Live 2026-10-14: the Stop hook minted an identity after the first turn without
the agent knowing, and the agent's later start_session(force_new=true) minted a
second one for the same process. Binding at startup and naming the identity in
the context closes that blind spot.
"""

from __future__ import annotations

import json
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path

import pytest

PLUGIN_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PLUGIN_ROOT / "scripts"))

from _session_lookup import _slot_filename  # noqa: E402
from tests.test_post_stop_hook import LazyOnboardHandler  # noqa: E402
from tests.test_session_start_checkin import (  # noqa: E402
    _ReusableTCPServer,
    _context,
    _run_hook,
)

UUID = "11111111-2222-4333-8444-555555555555"
CSID = "agent-11111111-222"
SLOT = "eager-slot-1234"


def _seed_cache(path: Path, **overrides) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({
        "uuid": UUID,
        "client_session_id": CSID,
        "slot": SLOT,
        "schema_version": 2,
        **overrides,
    }))
    path.chmod(0o600)
    return path


def _serve(tmp_path, **kwargs):
    LazyOnboardHandler.calls = []
    srv = _ReusableTCPServer(("127.0.0.1", 0), LazyOnboardHandler)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        stdout, _ = _run_hook(tmp_path, f"http://127.0.0.1:{port}", **kwargs)
    finally:
        srv.shutdown()
        thread.join(timeout=2)
    onboards = [c for c in LazyOnboardHandler.calls if c.get("name") == "onboard"]
    return stdout, onboards


def test_startup_binds_and_names_the_identity(tmp_path):
    stdout, onboards = _serve(tmp_path, claude_session_id=SLOT)
    assert len(onboards) == 1
    args = onboards[0]["arguments"]
    assert args["onboard_origin"] == "harness_backstop"
    assert args["force_new"] is True
    assert "parent_agent_id" not in args

    cached = json.loads((tmp_path / ".unitares" / _slot_filename(SLOT)).read_text())
    assert cached["uuid"] == UUID

    context = _context(stdout)
    assert UUID in context and CSID in context
    assert "already bound" in context
    assert "Do NOT call\nstart_session(force_new=true)" in context
    assert "SessionStart has not created an identity yet" not in context


def test_bound_session_drops_the_onboard_fresh_lineage_hint(tmp_path):
    other = tmp_path / ".unitares" / "session-someone-else.json"
    other.parent.mkdir(parents=True)
    other.write_text(json.dumps({
        "uuid": "99999999-8888-4777-8666-555555555555",
        "slot": "someone-else",
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }))
    # Control: without the eager bind the hint names the other slot's uuid.
    # The scan-newest hint is opt-in (operator decision 2026-11-28).
    hint_on = {"UNITARES_HOOK_SCAN_NEWEST_HINT": "on"}
    unbound, _ = _serve(
        tmp_path, claude_session_id=SLOT,
        extra_env={"UNITARES_EAGER_BIND": "off", **hint_on})
    assert "99999999-8888-4777-8666-555555555555" in _context(unbound)
    stdout, onboards = _serve(tmp_path, claude_session_id=SLOT, extra_env=hint_on)
    assert len(onboards) == 1
    context = _context(stdout)
    assert "99999999-8888-4777-8666-555555555555" not in context
    # The control run left a nudge marker; it must not hide the new binding.
    assert UUID in context and "already bound" in context


def test_auto_onboard_off_mints_nothing(tmp_path):
    stdout, onboards = _serve(
        tmp_path, claude_session_id=SLOT, extra_env={"UNITARES_AUTO_ONBOARD": "off"})
    assert onboards == []
    assert "SessionStart has not created an identity yet" in _context(stdout)


def test_eager_bind_off_keeps_the_lazy_path(tmp_path):
    stdout, onboards = _serve(
        tmp_path, claude_session_id=SLOT, extra_env={"UNITARES_EAGER_BIND": "off"})
    assert onboards == []
    assert "Stop hook will lazily create" in _context(stdout)


def test_spawned_child_with_parent_candidate_declares_its_own_lineage(tmp_path):
    _, onboards = _serve(
        tmp_path, claude_session_id=SLOT,
        extra_env={"UNITARES_PARENT_AGENT_ID": "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee"})
    assert onboards == []


def test_existing_slot_cache_is_not_reminted(tmp_path):
    cache = tmp_path / ".unitares" / _slot_filename(SLOT)
    _seed_cache(cache)
    _, onboards = _serve(tmp_path, claude_session_id=SLOT)
    assert onboards == []


def test_unowned_orchestrated_anchor_does_not_resume(tmp_path):
    _, onboards = _serve(
        tmp_path, claude_session_id=SLOT,
        extra_env={"UNITARES_CLIENT_SESSION_ID": "agent:/thread-x",
                   "UNITARES_ORCHESTRATED": "1"})
    assert len(onboards) == 1
    assert onboards[0]["arguments"]["force_new"] is True
    assert "client_session_id" not in onboards[0]["arguments"]


def test_home_mirror_counts_as_bound(tmp_path):
    home = tmp_path
    workspace = tmp_path / "elsewhere"
    workspace.mkdir()
    mirror = home / ".unitares" / _slot_filename(SLOT)
    _seed_cache(mirror)
    _, onboards = _serve(tmp_path, claude_session_id=SLOT, cwd=workspace)
    assert onboards == []


@pytest.mark.parametrize("value", ["1", "true", "TRUE", "on", "yes"])
def test_every_disable_value_is_honoured(tmp_path, value):
    _, onboards = _serve(
        tmp_path, claude_session_id=SLOT,
        extra_env={"UNITARES_DISABLE_AUTO_ONBOARD": value})
    assert onboards == []


@pytest.mark.parametrize("source", ["resume", "compact"])
def test_resume_and_compact_leave_minting_to_the_stop_hook(tmp_path, source):
    _, onboards = _serve(
        tmp_path, hook_payload={"session_id": SLOT, "source": source})
    assert onboards == []


@pytest.mark.parametrize("source", ["startup", "clear"])
def test_new_host_sessions_bind(tmp_path, source):
    _, onboards = _serve(
        tmp_path, hook_payload={"session_id": SLOT, "source": source})
    assert len(onboards) == 1


def test_home_only_binding_is_shown_not_reminted(tmp_path):
    workspace = tmp_path / "elsewhere"
    workspace.mkdir()
    mirror = tmp_path / ".unitares" / _slot_filename(SLOT)
    _seed_cache(mirror)
    stdout, onboards = _serve(tmp_path, claude_session_id=SLOT, cwd=workspace)
    assert onboards == []
    context = _context(stdout)
    assert UUID in context and "already bound" in context
    assert "(raw fallback: `onboard(force_new=true)`)" not in context


def test_bind_overrides_compact_mode_for_an_unusable_recent_cache(tmp_path):
    cache = tmp_path / ".unitares" / _slot_filename(SLOT)
    _seed_cache(cache, client_session_id="")
    stdout, onboards = _serve(tmp_path, claude_session_id=SLOT)
    assert len(onboards) == 1
    context = _context(stdout)
    assert UUID in context and CSID in context and "already bound" in context


def test_resume_marks_the_inherited_cache(tmp_path):
    cache = tmp_path / ".unitares" / _slot_filename(SLOT)
    _seed_cache(cache)
    stdout, onboards = _serve(tmp_path, hook_payload={"session_id": SLOT, "source": "resume"})
    assert onboards == []
    data = json.loads(cache.read_text())
    assert data["prior_process"] is True
    assert data["uuid"] == UUID and data["client_session_id"] == CSID
    context = _context(stdout)
    # Regression (#453): resume marks the cache prior_process, so SessionStart
    # must NOT emit compact "Continue normally" prose or a contradictory bare
    # force_new co-location hint that post-identity would skip.
    assert "Continue normally" not in context
    assert "Slot-scoped governance state is present" not in context
    assert "Bind fresh instead with plain" not in context
    assert f'start_session(force_new=true, parent_agent_id="{UUID}", spawn_reason="explicit")' in context
    assert CSID not in context


def test_anchored_resume_preserves_usable_cache_without_prior_process_marker(tmp_path):
    cache = tmp_path / ".unitares" / _slot_filename(SLOT)
    _seed_cache(cache, client_session_id="agent:/thread-123")
    stdout, onboards = _serve(
        tmp_path,
        hook_payload={"session_id": SLOT, "source": "resume"},
        extra_env={
            "UNITARES_CLIENT_SESSION_ID": "agent:/thread-123",
            "UNITARES_ORCHESTRATED": "1",
            "UNITARES_ORCHESTRATED_OWNER_PID": "12345",
            "UNITARES_HOOK_HOST_PID": "12345",
        },
    )
    assert onboards == []
    data = json.loads(cache.read_text())
    assert data.get("prior_process") is not True
    assert data["uuid"] == UUID and data["client_session_id"] == "agent:/thread-123"
    assert "anchored session" in _context(stdout)


def test_resume_with_home_only_binding_writes_a_complete_marked_cache(tmp_path):
    workspace = tmp_path / "elsewhere"
    workspace.mkdir()
    mirror = tmp_path / ".unitares" / _slot_filename(SLOT)
    _seed_cache(mirror)
    stdout, onboards = _serve(tmp_path, cwd=workspace,
                              hook_payload={"session_id": SLOT, "source": "resume"})
    assert onboards == []
    data = json.loads((workspace / ".unitares" / _slot_filename(SLOT)).read_text())
    assert data["prior_process"] is True
    assert data["uuid"] == UUID and data["client_session_id"] == CSID
    context = _context(stdout)
    assert "Continue normally" not in context
    assert f'start_session(force_new=true, parent_agent_id="{UUID}", spawn_reason="explicit")' in context
    assert CSID not in context


def test_startup_then_resume_suppresses_nudge_marker_and_server_rejected_matches_pre_guard(tmp_path):
    import os
    import subprocess
    import stale_binding

    # 1) Marker-only suppression check: HOME-only authoritative binding + existing
    # workspace nudge marker (no workspace cache file, exercising line 363 directly)
    # on both Claude and Codex within Codex's 4,000-byte SessionStart budget.
    ws_marker = tmp_path / "ws_marker"
    (ws_marker / ".unitares").mkdir(parents=True)
    (ws_marker / ".unitares" / f"session-start-nudge-{SLOT}.json").write_text('{"shown_at":"2026-12-26T00:00:00Z"}\n')
    _seed_cache(tmp_path / ".unitares" / _slot_filename(SLOT))
    for host in ("claude", "codex"):
        resume_out, resume_onboards = _serve(
            tmp_path,
            cwd=ws_marker,
            host=host,
            hook_payload={"session_id": SLOT, "source": "resume"},
        )
        assert resume_onboards == []
        resume_ctx = _context(resume_out)
        assert "Continue normally" not in resume_ctx
        assert "Onboarding context was already shown" not in resume_ctx
        assert "Bind fresh instead with plain" not in resume_ctx
        assert f'start_session(force_new=true, parent_agent_id="{UUID}", spawn_reason="explicit")' in resume_ctx
        assert len(resume_ctx.encode("utf-8")) <= 4000
        # Reset workspace cache so the second host also starts marker-only.
        ws_slot = ws_marker / ".unitares" / _slot_filename(SLOT)
        if ws_slot.exists():
            ws_slot.unlink()

    # 2) Environment parent conflicts & malformed UNITARES_PARENT_AGENT_ID on an
    # authoritative prior_process slot: emit only ONE executable start_session call
    # matching post-identity's _declared_successor rule.
    other_env_parent = "99999999-8888-4777-8666-555555555555"
    conflict_out, _ = _serve(
        tmp_path,
        hook_payload={"session_id": SLOT, "source": "resume"},
        extra_env={
            "UNITARES_PARENT_AGENT_ID": other_env_parent,
            "UNITARES_SPAWN_REASON": "subagent",
        },
    )
    conflict_ctx = _context(conflict_out)
    assert f'start_session(force_new=true, parent_agent_id="{UUID}", spawn_reason="explicit")' in conflict_ctx
    assert f'parent_agent_id="{other_env_parent}"' not in conflict_ctx
    assert other_env_parent in conflict_ctx
    assert "Orchestrator-provisioned lineage candidate" not in conflict_ctx
    assert len(conflict_ctx.encode("utf-8")) <= 4000

    malformed_out, _ = _serve(
        tmp_path,
        hook_payload={"session_id": SLOT, "source": "resume"},
        extra_env={"UNITARES_PARENT_AGENT_ID": "not-a-valid-uuid"},
    )
    malformed_ctx = _context(malformed_out)
    assert f'start_session(force_new=true, parent_agent_id="{UUID}", spawn_reason="explicit")' in malformed_ctx
    assert "Bind fresh instead with plain" not in malformed_ctx

    # 3a) server_rejected from a prior/unverified host process (no matching
    # rejected_host_proc): must advise parented successor call, matching pre-governance-call.
    rejected_other_slot = "rejected-other-proc-453"
    _seed_cache(
        tmp_path / ".unitares" / _slot_filename(rejected_other_slot),
        slot=rejected_other_slot,
        prior_process=True,
        prior_process_reason="server_rejected",
        rejected_binding=f"{UUID}:{CSID}",
        rejected_host_proc="pid:99999999:Thu Jan  1 00:00:00 1970",
    )
    rej_other_out, _ = _serve(
        tmp_path,
        hook_payload={"session_id": rejected_other_slot, "source": "resume"},
        extra_env={"UNITARES_HOOK_HOST_PID": str(os.getpid())},
    )
    rej_other_ctx = _context(rej_other_out)
    assert "Continue normally" not in rej_other_ctx
    assert f'start_session(force_new=true, parent_agent_id="{UUID}", spawn_reason="explicit")' in rej_other_ctx

    pre_hook = PLUGIN_ROOT / "hooks" / "pre-governance-call"
    guard_env = {
        "PATH": "/usr/bin:/bin:/usr/local/bin",
        "HOME": str(tmp_path),
        "PWD": str(tmp_path),
        "UNITARES_HOOK_HOST_PID": str(os.getpid()),
    }
    # Verify pre-governance-call DENIES bare force_new=true here and ALLOWS the advised parented call.
    bare_res = subprocess.run(
        [str(pre_hook), "--host", "claude"],
        input=json.dumps({
            "session_id": rejected_other_slot,
            "tool_use_id": "tu-bare-other",
            "tool_name": "mcp__unitares-governance__start_session",
            "tool_input": {"force_new": True},
        }),
        env=guard_env,
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(bare_res.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"

    parented_res = subprocess.run(
        [str(pre_hook), "--host", "claude"],
        input=json.dumps({
            "session_id": rejected_other_slot,
            "tool_use_id": "tu-parented-other",
            "tool_name": "mcp__unitares-governance__start_session",
            "tool_input": {"force_new": True, "parent_agent_id": UUID, "spawn_reason": "explicit"},
        }),
        env=guard_env,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "deny" not in parented_res.stdout

    # 3b) server_rejected under the SAME live host process (matching rejected_binding
    # and rejected_host_proc == current_host_process_anchor()): advises bare force_new=true,
    # which pre-governance-call ALLOWS.
    prev_pid = os.environ.get("UNITARES_HOOK_HOST_PID")
    os.environ["UNITARES_HOOK_HOST_PID"] = str(os.getpid())
    try:
        live_anchor = stale_binding.current_host_process_anchor()
    finally:
        if prev_pid is None:
            os.environ.pop("UNITARES_HOOK_HOST_PID", None)
        else:
            os.environ["UNITARES_HOOK_HOST_PID"] = prev_pid
    assert live_anchor.startswith(f"pid:{os.getpid()}:")

    rejected_same_slot = "rejected-same-proc-453"
    _seed_cache(
        tmp_path / ".unitares" / _slot_filename(rejected_same_slot),
        slot=rejected_same_slot,
        prior_process=True,
        prior_process_reason="server_rejected",
        rejected_binding=f"{UUID}:{CSID}",
        rejected_host_proc=live_anchor,
    )
    rej_same_out, _ = _serve(
        tmp_path,
        hook_payload={"session_id": rejected_same_slot, "source": "resume"},
        extra_env={"UNITARES_HOOK_HOST_PID": str(os.getpid())},
    )
    rej_same_ctx = _context(rej_same_out)
    assert "Continue normally" not in rej_same_ctx
    assert "`start_session(force_new=true)` (raw fallback: `onboard(force_new=true)`)" in rej_same_ctx
    assert f'parent_agent_id="{UUID}"' not in rej_same_ctx

    same_bare_res = subprocess.run(
        [str(pre_hook), "--host", "claude"],
        input=json.dumps({
            "session_id": rejected_same_slot,
            "tool_use_id": "tu-bare-same",
            "tool_name": "mcp__unitares-governance__start_session",
            "tool_input": {"force_new": True},
        }),
        env=guard_env,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "deny" not in same_bare_res.stdout


def _exported_pointer(env_file):
    text = env_file.read_text()
    assert text.startswith("export UNITARES_SESSION_CACHE=") and text.count("\n") == 1
    return text.split("=", 1)[1].strip()


def test_pointer_names_the_home_mirror_even_from_another_workspace(tmp_path):
    workspace = tmp_path / "elsewhere"
    workspace.mkdir()
    env_file = tmp_path / "claude-env.sh"
    env_file.write_text("")
    _, onboards = _serve(tmp_path, claude_session_id=SLOT, cwd=workspace,
                         extra_env={"CLAUDE_ENV_FILE": str(env_file)})
    assert len(onboards) == 1
    pointer = Path(_exported_pointer(env_file))
    assert pointer == (tmp_path / ".unitares" / _slot_filename(SLOT)).resolve()
    # The bind writes the mirror the pointer names, not only the workspace cache.
    assert json.loads(pointer.read_text())["uuid"] == UUID


def test_unbound_session_still_exports_its_own_pointer(tmp_path):
    # A child process must not keep a parent's pointer just because it is not
    # bound yet: its own slot path replaces the inherited value.
    env_file = tmp_path / "claude-env.sh"
    env_file.write_text("")
    _serve(tmp_path, claude_session_id=SLOT,
           extra_env={"CLAUDE_ENV_FILE": str(env_file), "UNITARES_AUTO_ONBOARD": "off",
                      "UNITARES_SESSION_CACHE": "/parent/session-parent.json"})
    pointer = Path(_exported_pointer(env_file))
    assert pointer.name == _slot_filename(SLOT)


def test_no_slot_still_overrides_an_inherited_pointer(tmp_path):
    env_file = tmp_path / "claude-env.sh"
    env_file.write_text("")
    _serve(tmp_path, extra_env={"CLAUDE_ENV_FILE": str(env_file),
                                "UNITARES_SESSION_CACHE": "/parent/session-parent.json"})
    assert env_file.read_text() == "export UNITARES_SESSION_CACHE=''\n"


def test_fork_is_a_new_host_session(tmp_path):
    _, onboards = _serve(tmp_path, hook_payload={"session_id": SLOT, "source": "fork"})
    assert len(onboards) == 1


def test_codex_host_does_not_write_a_claude_env_file(tmp_path):
    env_file = tmp_path / "claude-env.sh"
    env_file.write_text("")
    _serve(tmp_path, claude_session_id=SLOT, host="codex",
           extra_env={"CLAUDE_ENV_FILE": str(env_file)})
    assert env_file.read_text() == ""


def test_startup_declares_the_host_session(tmp_path):
    _, onboards = _serve(tmp_path, claude_session_id=SLOT)
    declared = onboards[0]["arguments"]["host_session"]
    assert declared["harness"] == "claude-code"
    assert declared["session_id"] == SLOT
    assert declared["workspace"]


def test_hashed_fallback_slot_declares_no_host_session(tmp_path):
    """A Codex payload without session_id gets a hashed cache slot. That names
    a cache file, not a session the vendor can resume, so nothing is declared."""
    _, onboards = _serve(
        tmp_path, host="codex",
        hook_payload={"thread_id": "thr-1", "source": "startup"},
    )
    assert len(onboards) == 1
    assert "host_session" not in onboards[0]["arguments"]
