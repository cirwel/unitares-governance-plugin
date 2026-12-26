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


def test_startup_then_resume_suppresses_nudge_marker_and_server_rejected_allows_bare_mint(tmp_path):
    # 1) Full startup -> resume flow (#453): startup writes both cache and nudge
    # state; immediate resume within COMPACT_TTL must still give successor guidance
    # rather than "Continue normally" or "Onboarding context was already shown".
    startup_out, startup_onboards = _serve(tmp_path, hook_payload={"session_id": SLOT, "source": "startup"})
    assert len(startup_onboards) == 1
    assert "already bound" in _context(startup_out)

    resume_out, resume_onboards = _serve(tmp_path, hook_payload={"session_id": SLOT, "source": "resume"})
    assert resume_onboards == []
    resume_ctx = _context(resume_out)
    assert "Continue normally" not in resume_ctx
    assert "Onboarding context was already shown" not in resume_ctx
    assert "Bind fresh instead with plain" not in resume_ctx
    assert f'start_session(force_new=true, parent_agent_id="{UUID}", spawn_reason="explicit")' in resume_ctx
    assert len(resume_ctx.encode("utf-8")) <= 4000

    # 2) A server_rejected prior_process cache (dead/deleted server identity) also
    # suppresses "Continue normally", and advises bare start_session(force_new=true)
    # matching post-identity's _evicted_owner_fresh_mint rule.
    rejected_slot = "rejected-slot-453"
    rejected_cache = tmp_path / ".unitares" / _slot_filename(rejected_slot)
    _seed_cache(
        rejected_cache,
        slot=rejected_slot,
        prior_process=True,
        prior_process_reason="server_rejected",
    )
    rej_out, rej_onboards = _serve(
        tmp_path,
        hook_payload={"session_id": rejected_slot, "source": "resume"},
    )
    assert rej_onboards == []
    rej_ctx = _context(rej_out)
    assert "Continue normally" not in rej_ctx
    assert "Slot-scoped governance state is present" not in rej_ctx
    assert "`start_session(force_new=true)` (raw fallback: `onboard(force_new=true)`)" in rej_ctx
    assert f'parent_agent_id="{UUID}"' not in rej_ctx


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
