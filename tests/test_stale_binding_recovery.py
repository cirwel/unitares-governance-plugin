"""Tests for stale-binding self-eviction, inherited replacement, and rebind recovery.

Covers:
1. ``hooks/post-identity`` keeping ``prior_process: True`` as a strict
   precondition for UUID replacement, preserving ``master``'s strict
   ``_declared_successor``-only rule on ``session-start`` / ``idle``
   ``prior_process`` slots while allowing ``server_rejected`` slots to recover
   via either declared handoff or main-thread fresh mint (blocking Claude Code
   subagent ``agent_id``/``agent_type`` events and non-allowlisted spawn reasons).
2. ``hooks/post-identity`` same-UUID rebind recovery on ``server_rejected``
   slots: requiring server-reported proof, rejecting declined ``archived``
   resumes and ``rebind_refused`` ``bind_session`` calls, preserving
   ``tool_input.client_session_id`` on ``bind_session(bound=true)`` responses,
   and refreshing ``binding_activity`` so old idle stamps cannot re-idle it.
3. ``scripts/stale_binding.py`` and synchronous ``hooks/post-stale-binding``:
   zero-fork bash fast-path on healthy calls, outer-envelope-only unwrapping,
   structured identity-refusal error-code gating (blocking ``TOOL_NOT_FOUND``),
   ``use_tool`` outer-vs-inner ``client_session_id`` mismatch guard, store-outage
   unbound-note rejection, and full Claude + Codex e2e recovery chains.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import pytest

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PLUGIN_ROOT / "scripts"))

import binding_activity  # noqa: E402
import stale_binding  # noqa: E402
from _session_cache_io import home_session_mirror_is_valid, replace_session_cache  # noqa: E402
from governance_tool_name import GOVERNANCE_SERVER_ALIASES  # noqa: E402

PRE_HOOK = PLUGIN_ROOT / "hooks" / "pre-governance-call"
POST_IDENTITY = PLUGIN_ROOT / "hooks" / "post-identity"
POST_STALE = PLUGIN_ROOT / "hooks" / "post-stale-binding"

_EVENT_IDS = itertools.count(1)
DAY = 24 * 3600


def _hook_env(workspace: Path, home: Path | None = None) -> dict[str, str]:
    return {
        **os.environ,
        "HOME": str(home or workspace / "home"),
        "PWD": str(workspace),
        "UNITARES_SERVER_URL": "http://127.0.0.1:8767",
    }


def _slot_cache_path(root: Path, slot: str) -> Path:
    safe = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in slot)[:64]
    return root / ".unitares" / f"session-{safe}.json"


def _read_cache(root: Path, slot: str) -> dict:
    path = _slot_cache_path(root, slot)
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _run_hook_cmd(
    hook_path: Path,
    payload: dict | str,
    workspace: Path,
    *,
    host: str = "claude",
    home: Path | None = None,
    extra_env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    env = _hook_env(workspace, home)
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        [str(hook_path), "--host", host],
        input=raw,
        text=True,
        capture_output=True,
        timeout=10,
        cwd=str(workspace),
        env=env,
        check=False,
    )


def _snapshot_slot(workspace: Path, slot: str, event_id: str, home: Path) -> None:
    subprocess.run(
        [
            sys.executable,
            str(PLUGIN_ROOT / "scripts" / "session_cache.py"),
            "snapshot-session",
            "--workspace",
            str(workspace),
            "--slot",
            slot,
            "--event-id",
            event_id,
        ],
        env=_hook_env(workspace, home),
        check=True,
        capture_output=True,
    )


def _mint_via_hooks(
    workspace: Path,
    *,
    slot: str,
    uuid: str,
    csid: str,
    tool_name: str = "mcp__unitares-governance__start_session",
    tool_input: dict | None = None,
    extra_resp: dict | None = None,
    extra_summary: dict | None = None,
    extra_raw: dict | None = None,
    host: str = "claude",
    home: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    inner: dict = {
        "success": True,
        "tool": "start_session",
        "agent_uuid": uuid,
        "client_session_id": csid,
        "is_new": True,
        "state_summary": {
            "lineage_state": (
                "provisional"
                if (tool_input or {}).get("parent_agent_id")
                else "no_lineage_declared"
            ),
            "onboard_origin": "agent",
            **(extra_summary or {}),
        },
        "raw_governance": {
            "success": True,
            "uuid": uuid,
            "agent_id": f"Test_{uuid[:8]}",
            "client_session_id": csid,
            "display_name": "TestAgent",
            "is_new": True,
            "session_resolution_source": "force_new",
            **(extra_raw or {}),
        },
        **(extra_resp or {}),
    }
    event = {
        "session_id": slot,
        "tool_use_id": f"toolu_mint_{next(_EVENT_IDS)}",
        "tool_name": tool_name,
        "tool_input": {"force_new": True} if tool_input is None else tool_input,
        "tool_response": [{"type": "text", "text": json.dumps(inner)}],
    }
    pre = _run_hook_cmd(PRE_HOOK, event, workspace, host=host, home=home)
    assert pre.returncode == 0, pre.stderr
    return _run_hook_cmd(POST_IDENTITY, event, workspace, host=host, home=home)


def _wrap_mcp(inner: dict, *, as_list: bool = True) -> list | dict:
    part = {"type": "text", "text": json.dumps(inner)}
    return [part] if as_list else {"content": [part]}


# ---------------------------------------------------------------------------
# 1. post-identity: live-slot guard, session-start vs server_rejected, rebinds
# ---------------------------------------------------------------------------


class TestPostIdentitySlotReplacementAndRebind:
    SLOT = "post-identity-slot"
    OLD_UUID = "11111111-1111-4111-8111-111111111111"
    OLD_CSID = "agent-11111111-111-aaaaaaaaaaaaaaaaaaaa"
    NEW_UUID = "22222222-2222-4222-8222-222222222222"
    NEW_CSID = "agent-22222222-222-bbbbbbbbbbbbbbbbbbbb"

    def _seed_live_driver(self, workspace: Path) -> Path:
        home = workspace / "home"
        res = _mint_via_hooks(
            workspace,
            slot=self.SLOT,
            uuid=self.OLD_UUID,
            csid=self.OLD_CSID,
            home=home,
        )
        assert res.returncode == 0
        home_cache = _read_cache(home, self.SLOT)
        assert home_cache["uuid"] == self.OLD_UUID
        assert home_cache["prior_process"] is False
        return home

    def _seed_evicted_driver(self, workspace: Path) -> Path:
        home = self._seed_live_driver(workspace)
        evict = _run_hook_cmd(
            POST_STALE,
            {
                "session_id": self.SLOT,
                "tool_name": "mcp__unitares-governance__sync_state",
                "tool_input": {"client_session_id": self.OLD_CSID},
                "tool_response": _wrap_mcp(
                    {
                        "resume_failed": True,
                        "error": "stable_session_id_rejected",
                        "reason": "no_such_agent",
                    }
                ),
            },
            workspace,
            home=home,
        )
        assert evict.returncode == 0
        cached = _read_cache(home, self.SLOT)
        assert cached["prior_process"] is True
        assert cached["prior_process_reason"] == "server_rejected"
        return home

    def _seed_session_start_prior_process(self, workspace: Path) -> Path:
        """Simulate a session-start / idle prior_process=True slot (no server_rejected)."""
        home = workspace / "home"
        record = {
            "uuid": self.OLD_UUID,
            "client_session_id": self.OLD_CSID,
            "prior_process": True,
            "slot": self.SLOT,
            "schema_version": 2,
        }
        replace_session_cache(
            _slot_cache_path(workspace, self.SLOT),
            record,
            home_path=_slot_cache_path(home, self.SLOT),
        )
        return home

    @pytest.mark.parametrize(
        "tool_input",
        [
            {"force_new": True, "parent_agent_id": OLD_UUID, "spawn_reason": "dispatch"},
            {"force_new": True, "parent_agent_id": OLD_UUID, "spawn_reason": "dialectic_reviewer"},
            {"force_new": True, "parent_agent_id": OLD_UUID, "spawn_reason": "subagent"},
            {"force_new": True, "parent_agent_id": OLD_UUID, "spawn_reason": "explicit"},
            {"force_new": True, "parent_agent_id": OLD_UUID, "spawn_reason": "compaction"},
            {"force_new": True},
        ],
    )
    def test_live_slot_blocks_all_uuid_replacements_including_spawned_children(
        self, tmp_path: Path, tool_input: dict
    ) -> None:
        home = self._seed_live_driver(tmp_path)
        event_id = f"toolu_live_block_{next(_EVENT_IDS)}"
        _snapshot_slot(tmp_path, self.SLOT, event_id, home)

        res = _run_hook_cmd(
            POST_IDENTITY,
            {
                "session_id": self.SLOT,
                "tool_use_id": event_id,
                "tool_name": "mcp__unitares-governance__start_session",
                "tool_input": tool_input,
                "tool_response": _wrap_mcp(
                    {
                        "success": True,
                        "tool": "start_session",
                        "agent_uuid": self.NEW_UUID,
                        "client_session_id": self.NEW_CSID,
                        "is_new": True,
                        "state_summary": {"lineage_state": "provisional"},
                    }
                ),
            },
            tmp_path,
            home=home,
        )
        assert res.returncode == 0
        for root in (home, tmp_path):
            cache = _read_cache(root, self.SLOT)
            assert cache["uuid"] == self.OLD_UUID
            assert cache["client_session_id"] == self.OLD_CSID
            assert cache["prior_process"] is False

    def test_session_start_prior_process_slot_refuses_unmarked_force_new_and_keeps_s11(
        self, tmp_path: Path
    ) -> None:
        """session-start / idle prior_process slots require explicit/compaction lineage."""
        home = self._seed_session_start_prior_process(tmp_path)

        # 1. Unmarked start_session(force_new=true) is REFUSED on session-start prior_process=True
        res_unmarked = _mint_via_hooks(
            tmp_path,
            slot=self.SLOT,
            uuid=self.NEW_UUID,
            csid=self.NEW_CSID,
            tool_input={"force_new": True},
            home=home,
        )
        assert res_unmarked.returncode == 0
        cache = _read_cache(home, self.SLOT)
        assert cache["uuid"] == self.OLD_UUID
        assert cache["prior_process"] is True

        # 2. Same-UUID identity(resume=true) on session-start prior_process=True preserves prior_process=True
        rebind_event = {
            "session_id": self.SLOT,
            "tool_use_id": f"toolu_s11_rebind_{next(_EVENT_IDS)}",
            "tool_name": "mcp__unitares-governance__identity",
            "tool_input": {"agent_uuid": self.OLD_UUID, "resume": True},
            "tool_response": _wrap_mcp(
                {
                    "success": True,
                    "uuid": self.OLD_UUID,
                    "client_session_id": self.OLD_CSID,
                    "identity_status": "resumed",
                    "identity_assurance": {"caller_proven": True, "tier": "strong"},
                }
            ),
        }
        assert _run_hook_cmd(PRE_HOOK, rebind_event, tmp_path, home=home).returncode == 0
        assert _run_hook_cmd(POST_IDENTITY, rebind_event, tmp_path, home=home).returncode == 0
        assert _read_cache(home, self.SLOT)["prior_process"] is True

        # 3. Declared successor (parent_agent_id == OLD_UUID, spawn_reason="explicit") succeeds
        res_declared = _mint_via_hooks(
            tmp_path,
            slot=self.SLOT,
            uuid=self.NEW_UUID,
            csid=self.NEW_CSID,
            tool_input={
                "force_new": True,
                "parent_agent_id": self.OLD_UUID,
                "spawn_reason": "explicit",
            },
            home=home,
        )
        assert res_declared.returncode == 0
        after = _read_cache(home, self.SLOT)
        assert after["uuid"] == self.NEW_UUID
        assert after["prior_process"] is False

    @pytest.mark.parametrize(
        "blocked_input,extra_hook_fields",
        [
            ({"force_new": True, "spawn_reason": "subagent"}, {}),
            ({"force_new": True, "spawn_reason": "dispatch"}, {}),
            ({"force_new": True, "spawn_reason": "dialectic_reviewer"}, {}),
            ({"force_new": True, "spawn_reason": "fork"}, {}),
            ({"force_new": True, "spawn_reason": "review"}, {}),
            ({"force_new": True, "spawn_reason": "explicit"}, {}),  # explicit without parent
            (
                {
                    "force_new": True,
                    "spawn_reason": "dispatch",
                    "parent_agent_id": OLD_UUID,
                },
                {},
            ),
            (
                {
                    "force_new": True,
                    "spawn_reason": "explicit",
                    "parent_agent_id": "99999999-9999-4999-8999-999999999999",
                },
                {},
            ),
            (
                {
                    "force_new": True,
                    "spawn_reason": "new_session",
                    "parent_agent_id": OLD_UUID,
                },
                {},
            ),
            # Claude Code subagent PostToolUse hook event markers on outer data
            ({"force_new": True}, {"agent_id": "subagent-01", "agent_type": "Explore"}),
            ({"force_new": True}, {"agent_type": "code-reviewer"}),
        ],
    )
    def test_evicted_slot_blocks_subagent_events_non_allowlisted_reasons_and_foreign_parents(
        self, tmp_path: Path, blocked_input: dict, extra_hook_fields: dict
    ) -> None:
        home = self._seed_evicted_driver(tmp_path)
        event_id = f"toolu_evict_block_{next(_EVENT_IDS)}"
        _snapshot_slot(tmp_path, self.SLOT, event_id, home)

        res = _run_hook_cmd(
            POST_IDENTITY,
            {
                "session_id": self.SLOT,
                "tool_use_id": event_id,
                "tool_name": "mcp__unitares-governance__start_session",
                "tool_input": blocked_input,
                "tool_response": _wrap_mcp(
                    {
                        "success": True,
                        "tool": "start_session",
                        "agent_uuid": self.NEW_UUID,
                        "client_session_id": self.NEW_CSID,
                        "is_new": True,
                    }
                ),
                **extra_hook_fields,
            },
            tmp_path,
            home=home,
        )
        assert res.returncode == 0
        cache = _read_cache(home, self.SLOT)
        assert cache["uuid"] == self.OLD_UUID
        assert cache["prior_process"] is True
        assert cache["prior_process_reason"] == "server_rejected"

    @pytest.mark.parametrize("spawn_reason", ["explicit", "compaction"])
    def test_evicted_slot_accepts_cached_parent_handoff_even_when_lineage_cleared(
        self, tmp_path: Path, spawn_reason: str
    ) -> None:
        home = self._seed_evicted_driver(tmp_path)

        res = _mint_via_hooks(
            tmp_path,
            slot=self.SLOT,
            uuid=self.NEW_UUID,
            csid=self.NEW_CSID,
            tool_input={
                "force_new": True,
                "parent_agent_id": self.OLD_UUID,
                "spawn_reason": spawn_reason,
            },
            extra_resp={
                "parent_agent_id": None,
                "lineage_resolution": "lineage_coincidental_rejected",
                "thread_context": {"parent_cleared": True},
            },
            extra_summary={"lineage_state": "rejected_coincidental"},
            home=home,
        )
        assert res.returncode == 0
        for root in (home, tmp_path):
            cache = _read_cache(root, self.SLOT)
            assert cache["uuid"] == self.NEW_UUID
            assert cache["client_session_id"] == self.NEW_CSID
            assert cache["prior_process"] is False
            assert cache["prior_process_reason"] == ""

    @pytest.mark.parametrize(
        "tool_name,tool_input,response_payload,expected_csid",
        [
            # 1. Server-proven PATH 0 continuity_token rebind on identity()
            (
                "mcp__unitares-governance__identity",
                {
                    "agent_uuid": OLD_UUID,
                    "continuity_token": "v1.rebind-proof",
                    "resume": True,
                },
                {
                    "success": True,
                    "uuid": OLD_UUID,
                    "agent_id": "Test_Rebound",
                    "client_session_id": OLD_CSID,
                    "identity_status": "resumed",
                    "session_resolution_source": "continuity_token",
                    "identity_assurance": {"caller_proven": True, "tier": "strong"},
                },
                OLD_CSID,
            ),
            # 2. Server-proven identity() returning refreshed client_session_id
            (
                "mcp__unitares-governance__identity",
                {"agent_uuid": OLD_UUID, "resume": True},
                {
                    "success": True,
                    "uuid": OLD_UUID,
                    "agent_id": "Test_Rebound",
                    "client_session_id": "agent-11111111-111-refreshedsessionid00",
                    "identity_status": "resumed",
                    "rebound": True,
                },
                "agent-11111111-111-refreshedsessionid00",
            ),
            # 3. Real unitares bind_session response (bound=True, NO client_session_id in response!)
            (
                "mcp__unitares-governance__bind_session",
                {
                    "agent_uuid": OLD_UUID,
                    "client_session_id": "agent-11111111-111-refreshedbind0000000",
                },
                {
                    "success": True,
                    "bound": True,
                    "agent_uuid": OLD_UUID,
                    "agent_id": "Test_Bound",
                    "display_name": "TestBound",
                    "mcp_session_key": "agent-11111111-111-r...",
                },
                "agent-11111111-111-refreshedbind0000000",
            ),
        ],
    )
    def test_server_proven_rebind_clears_server_rejected_and_refreshes_idle_activity(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        tool_name: str,
        tool_input: dict,
        response_payload: dict,
        expected_csid: str,
    ) -> None:
        home = self._seed_evicted_driver(tmp_path)
        monkeypatch.setenv("HOME", str(home))

        # Seed a stale (>24h) activity stamp for (OLD_UUID, expected_csid) to verify
        # post-identity refreshes binding_activity so it is not immediately idle again.
        binding_activity.touch(
            self.SLOT,
            self.OLD_UUID,
            expected_csid,
            at=time.time() - 2 * DAY,
        )
        assert binding_activity.is_idle(
            _slot_cache_path(home, self.SLOT),
            self.SLOT,
            self.OLD_UUID,
            expected_csid,
        )

        event = {
            "session_id": self.SLOT,
            "tool_use_id": f"toolu_rebind_{next(_EVENT_IDS)}",
            "tool_name": tool_name,
            "tool_input": tool_input,
            "tool_response": _wrap_mcp(response_payload),
        }
        assert _run_hook_cmd(PRE_HOOK, event, tmp_path, home=home).returncode == 0
        assert _run_hook_cmd(POST_IDENTITY, event, tmp_path, home=home).returncode == 0

        cache = _read_cache(home, self.SLOT)
        assert cache["uuid"] == self.OLD_UUID
        assert cache["client_session_id"] == expected_csid
        assert cache["prior_process"] is False
        assert cache["prior_process_reason"] == ""
        assert not binding_activity.is_idle(
            _slot_cache_path(home, self.SLOT),
            self.SLOT,
            self.OLD_UUID,
            expected_csid,
        )

        # PreToolUse both injects expected_csid AND blocks a duplicate force_new mint.
        pre_sync = _run_hook_cmd(
            PRE_HOOK,
            {
                "session_id": self.SLOT,
                "tool_use_id": f"toolu_sync_after_rebind_{next(_EVENT_IDS)}",
                "tool_name": "mcp__unitares-governance__sync_state",
                "tool_input": {"response_text": "rebound work"},
            },
            tmp_path,
            home=home,
        )
        updated = json.loads(pre_sync.stdout)["hookSpecificOutput"]["updatedInput"]
        assert updated["client_session_id"] == expected_csid

        pre_dup_mint = _run_hook_cmd(
            PRE_HOOK,
            {
                "session_id": self.SLOT,
                "tool_use_id": f"toolu_dup_after_rebind_{next(_EVENT_IDS)}",
                "tool_name": "mcp__unitares-governance__start_session",
                "tool_input": {"force_new": True},
            },
            tmp_path,
            home=home,
        )
        assert (
            json.loads(pre_dup_mint.stdout)["hookSpecificOutput"]["permissionDecision"]
            == "deny"
        )

    @pytest.mark.parametrize(
        "tool_name,tool_input,declined_response",
        [
            # Declined archived identity() warning (resumed=False, archived=True)
            (
                "mcp__unitares-governance__identity",
                {"agent_uuid": OLD_UUID, "resume": True},
                {
                    "success": True,
                    "archived": True,
                    "resumed": False,
                    "agent_uuid": OLD_UUID,
                    "client_session_id": OLD_CSID,
                    "identity_status": "archived",
                    "identity_assurance": {"caller_proven": True, "tier": "strong"},
                },
            ),
            # Unproven server-inferred identity() (caller_proven=False, tier="weak")
            (
                "mcp__unitares-governance__identity",
                {"agent_uuid": OLD_UUID, "resume": True},
                {
                    "success": True,
                    "agent_uuid": OLD_UUID,
                    "client_session_id": OLD_CSID,
                    "identity_status": "resumed",
                    "session_resolution_source": "ip_ua_fingerprint",
                    "identity_assurance": {"caller_proven": False, "tier": "weak"},
                },
            ),
            # Refused bind_session (bound=False, rebind_refused="ownership_unproven")
            (
                "mcp__unitares-governance__bind_session",
                {"agent_uuid": OLD_UUID, "client_session_id": OLD_CSID},
                {
                    "success": True,
                    "bound": False,
                    "rebind_refused": "ownership_unproven",
                    "agent_uuid": OLD_UUID,
                },
            ),
        ],
    )
    def test_archived_unproven_or_refused_rebind_does_not_clear_prior_process(
        self,
        tmp_path: Path,
        tool_name: str,
        tool_input: dict,
        declined_response: dict,
    ) -> None:
        home = self._seed_evicted_driver(tmp_path)
        event = {
            "session_id": self.SLOT,
            "tool_use_id": f"toolu_declined_{next(_EVENT_IDS)}",
            "tool_name": tool_name,
            "tool_input": tool_input,
            "tool_response": _wrap_mcp(declined_response),
        }
        assert _run_hook_cmd(PRE_HOOK, event, tmp_path, home=home).returncode == 0
        assert _run_hook_cmd(POST_IDENTITY, event, tmp_path, home=home).returncode == 0

        cache = _read_cache(home, self.SLOT)
        assert cache["prior_process"] is True
        assert cache["prior_process_reason"] == "server_rejected"


# ---------------------------------------------------------------------------
# 2. post-stale-binding / stale_binding.py: dead-binding self-eviction & guards
# ---------------------------------------------------------------------------


class TestStaleBindingSelfEviction:
    SLOT = "stale-evict-slot"
    UUID = "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee"
    CSID = "agent-aaaaaaaa-bbb-cccccccccccccccccccc"

    def _seed_live(self, workspace: Path, *, slot: str | None = None) -> Path:
        target_slot = slot or self.SLOT
        home = workspace / "home"
        res = _mint_via_hooks(
            workspace,
            slot=target_slot,
            uuid=self.UUID,
            csid=self.CSID,
            home=home,
        )
        assert res.returncode == 0
        assert _read_cache(home, target_slot)["prior_process"] is False
        return home

    def test_healthy_call_exits_in_pure_bash_without_spawning_python(
        self, tmp_path: Path
    ) -> None:
        home = self._seed_live(tmp_path)
        # Put a failing python3 shim first on PATH; healthy calls must exit 0
        # in bash before ever invoking python3!
        shim_dir = tmp_path / "broken-python-bin"
        shim_dir.mkdir()
        broken_py = shim_dir / "python3"
        broken_py.write_text("#!/bin/sh\necho SHOULD_NOT_RUN >&2\nexit 99\n", encoding="utf-8")
        broken_py.chmod(0o755)

        res = _run_hook_cmd(
            POST_STALE,
            {
                "session_id": self.SLOT,
                "tool_name": "mcp__unitares-governance__sync_state",
                "tool_input": {"client_session_id": self.CSID},
                "tool_response": _wrap_mcp(
                    {
                        "success": True,
                        "tool": "sync_state",
                        "agent_uuid": self.UUID,
                        "state_summary": {"verdict": "proceed"},
                    }
                ),
            },
            tmp_path,
            home=home,
            extra_env={"PATH": f"{shim_dir}:/usr/bin:/bin"},
        )
        assert res.returncode == 0
        assert res.stderr == ""
        assert _read_cache(home, self.SLOT)["prior_process"] is False

    @pytest.mark.parametrize(
        "reason",
        [
            "tag_mismatch",
            "no_such_agent",
            "agent_deleted",
            "legacy_session_id",
            "ambiguous_prefix",
        ],
    )
    @pytest.mark.parametrize("as_list", [True, False])
    def test_evicts_on_stable_session_id_rejected_terminal_reasons(
        self, tmp_path: Path, reason: str, as_list: bool
    ) -> None:
        home = self._seed_live(tmp_path)
        payload = {
            "session_id": self.SLOT,
            "tool_name": "mcp__unitares-governance__sync_state",
            "tool_input": {"response_text": "check-in", "client_session_id": self.CSID},
            "tool_response": _wrap_mcp(
                {
                    "resume_failed": True,
                    "error": "stable_session_id_rejected",
                    "reason": reason,
                    "message": f"Rejected: {reason}",
                },
                as_list=as_list,
            ),
        }

        res = _run_hook_cmd(POST_STALE, payload, tmp_path, host="claude", home=home)
        assert res.returncode == 0
        assert res.stdout == "" and res.stderr == ""

        for root in (home, tmp_path):
            cache = _read_cache(root, self.SLOT)
            assert cache["prior_process"] is True
            assert cache["prior_process_reason"] == "server_rejected"
            assert cache["uuid"] == self.UUID
            assert cache["client_session_id"] == self.CSID
            assert cache["schema_version"] == 2
        assert home_session_mirror_is_valid(_slot_cache_path(home, self.SLOT))

    def test_evicts_on_error_code_and_mcp_dispatch_hard_refusal_wrapper(
        self, tmp_path: Path
    ) -> None:
        home = self._seed_live(tmp_path, slot="slot-err-code")
        res_a = _run_hook_cmd(
            POST_STALE,
            {
                "session_id": "slot-err-code",
                "tool_name": "mcp__plugin_unitares-governance_unitares-governance__sync_state",
                "tool_input": {"client_session_id": self.CSID},
                "tool_response": _wrap_mcp(
                    {
                        "success": False,
                        "error_code": "STABLE_SESSION_ID_REJECTED",
                        "reason": "no_such_agent",
                    }
                ),
            },
            tmp_path,
            host="claude",
            home=home,
        )
        assert res_a.returncode == 0
        assert _read_cache(home, "slot-err-code")["prior_process"] is True

        _mint_via_hooks(
            tmp_path,
            slot="slot-hard-refusal",
            uuid=self.UUID,
            csid=self.CSID,
            home=home,
        )
        res_b = _run_hook_cmd(
            POST_STALE,
            {
                "session_id": "slot-hard-refusal",
                "tool_name": "mcp__unitares-governance__sync_state",
                "tool_input": {"response_text": "injected", "client_session_id": self.CSID},
                "tool_response": _wrap_mcp(
                    {
                        "success": True,
                        "status": "identity_required",
                        "tool": "sync_state",
                        "tool_class": "required",
                        "refused": True,
                        "rollout_flag": "STRICT_IDENTITY_REQUIRED",
                        "hint": "No active agent owns this client_session_id.",
                        "surface_context": {
                            "transport_surface": "mcp_dispatch",
                            "resume_rejected_reason": "stable_session_id_rejected",
                            "hard_refusal": True,
                            "handler_invoked": False,
                        },
                    }
                ),
            },
            tmp_path,
            host="claude",
            home=home,
        )
        assert res_b.returncode == 0
        assert _read_cache(home, "slot-hard-refusal")["prior_process"] is True

    @pytest.mark.parametrize(
        "response_body,include_input_csid",
        [
            # 1. Real STRICT_IDENTITY_REQUIRED unbound_call_refusal wire payload
            (
                {
                    "success": True,
                    "status": "identity_required",
                    "tool": "sync_state",
                    "tool_class": "required",
                    "refused": True,
                    "rollout_flag": "STRICT_IDENTITY_REQUIRED",
                    "hint": (
                        "The client_session_id on this call names no identity on this server "
                        "(never minted here, or its binding expired), so repeating it cannot help."
                    ),
                    "safe_options": [{"action": "rebind_then_retry"}],
                    "surface_context": {"transport_surface": "mcp_dispatch"},
                },
                True,
            ),
            # 2. Unbound check_working_state read with dead client_session_id
            (
                {
                    "success": True,
                    "tool": "check_working_state",
                    "state_summary": {"status": "unbound"},
                    "next_action": {
                        "tool": "identity",
                        "note": (
                            "The client_session_id on this call names no identity on this server "
                            "(never minted here, or its binding expired), so repeating it cannot help."
                        ),
                    },
                },
                True,
            ),
            # 3. Omitted tool_input csid, but server refusal explicitly echoes session_key == cached_csid
            (
                {
                    "resume_failed": True,
                    "error": "session_resolve_miss",
                    "session_key": "agent-aaaaaaaa-bbb-cccccccccccccccccccc",
                    "caller_sent_session_id": True,
                    "message": "No active session binding.",
                },
                False,
            ),
            # 4. Structured recovery.reason == session_resolve_miss + caller_sent_session_id=True
            (
                {
                    "success": False,
                    "error_code": "SESSION_RESOLVE_MISS",
                    "recovery": {"reason": "session_resolve_miss"},
                    "caller_sent_session_id": True,
                },
                True,
            ),
        ],
    )
    def test_evicts_on_session_resolve_miss_with_caller_sent_csid(
        self, tmp_path: Path, response_body: dict, include_input_csid: bool
    ) -> None:
        home = self._seed_live(tmp_path)
        tool_input = {"client_session_id": self.CSID} if include_input_csid else {}
        payload = {
            "session_id": self.SLOT,
            "tool_name": "mcp__unitares-governance__check_working_state",
            "tool_input": tool_input,
            "tool_response": _wrap_mcp(response_body),
        }

        res = _run_hook_cmd(POST_STALE, payload, tmp_path, host="claude", home=home)
        assert res.returncode == 0
        assert _read_cache(home, self.SLOT)["prior_process"] is True

    def test_codex_hashed_transcript_slot_evicts_cleanly(self, tmp_path: Path) -> None:
        transcript = "/tmp/codex-rollouts/2026-11-28/rollout-abc.jsonl"
        slot = "codex-transcript_path-" + hashlib.sha256(transcript.encode()).hexdigest()[:16]
        home = self._seed_live(tmp_path, slot=slot)

        payload = {
            "transcript_path": transcript,
            "tool_name": "mcp__unitares_governance__sync_state",
            "tool_input": {"response_text": "milestone", "client_session_id": self.CSID},
            "tool_response": _wrap_mcp(
                {
                    "resume_failed": True,
                    "error": "stable_session_id_rejected",
                    "reason": "tag_mismatch",
                }
            ),
        }
        res = _run_hook_cmd(POST_STALE, payload, tmp_path, host="codex", home=home)
        assert res.returncode == 0
        assert _read_cache(home, slot)["prior_process"] is True

    @pytest.mark.parametrize(
        "non_evicting_response",
        [
            # Codex P1-#2 repro: arbitrary tool error (TOOL_NOT_FOUND) echoing session-miss strings
            {
                "success": False,
                "error_code": "TOOL_NOT_FOUND",
                "error": "Tool 'session_resolve_miss: no identity bound to client_session_id' not found",
            },
            {
                "success": False,
                "error_code": "TOOL_NOT_FOUND",
                "error": (
                    "Tool 'The client_session_id on this call names no identity on this server' "
                    "not found"
                ),
            },
            # Handler already ran (post-bind handler error, not identity middleware refusal)
            {
                "success": True,
                "refused": True,
                "status": "identity_required",
                "rollout_flag": "STRICT_IDENTITY_REQUIRED",
                "hint": "The client_session_id on this call names no identity on this server.",
                "surface_context": {"handler_invoked": True},
            },
            # Codex P1-#4 repro: success: True with nested data / results containing rejection strings
            {
                "success": True,
                "data": {
                    "error": "stable_session_id_rejected",
                    "reason": "no_such_agent",
                },
            },
            {
                "success": True,
                "tool": "search_shared_memory",
                "results": [
                    {
                        "summary": "Fixed stable_session_id_rejected",
                        "error": "stable_session_id_rejected",
                        "reason": "no_such_agent",
                    }
                ],
            },
            # Codex P2-#6 repro: unbound store-outage note without terminal reason
            {
                "identity_status": "unbound",
                "unbound_reason": {
                    "resume_rejected_reason": "stable_session_id_rejected"
                },
                "next_action": {
                    "note": (
                        "The identity store is unavailable and this session has no "
                        "verified binding to fall back on; retry shortly."
                    )
                },
            },
            # Bare stable_session_id_rejected with no terminal reason
            {
                "resume_failed": True,
                "error": "stable_session_id_rejected",
            },
            # Bare session_resolve_miss without caller_sent_session_id=True or wire phrase
            {
                "resume_failed": True,
                "error": "session_resolve_miss",
            },
            # Store-outage keywords in next_action (database / redis / outage)
            {
                "identity_status": "unbound",
                "unbound_reason": {"reason": "session_resolve_miss", "caller_sent_session_id": True},
                "next_action": {"note": "Temporary Redis / database outage; retry."},
            },
            # Transient timeouts & server errors
            {"success": False, "error": "TIMEOUT", "error_code": "TIMEOUT"},
            {"success": False, "error": "Request timed out after 10s"},
            {"success": False, "error": "server_error", "error_category": "system_error"},
            # PATH2_DB_FAIL / pg_lookup_exception
            {
                "resume_failed": True,
                "error": "session_resolve_miss",
                "reason": "pg_lookup_exception",
                "caller_sent_session_id": True,
                "message": "[PATH2_DB_FAIL] PostgreSQL session lookup failed",
            },
            # Strict refusal for server-side resolution failure
            {
                "success": True,
                "status": "identity_required",
                "refused": True,
                "rollout_flag": "STRICT_IDENTITY_REQUIRED",
                "hint": "The server could not resolve an identity because identity resolution failed internally.",
                "surface_context": {
                    "identity_resolution": "failed",
                    "identity_resolution_failure": "pg_lookup_exception",
                },
            },
            # stable_session lookup_unavailable
            {
                "resume_failed": True,
                "error": "stable_session_id_rejected",
                "reason": "lookup_unavailable",
                "message": "The identity store is unavailable and this session has no verified binding to fall back on; retry shortly.",
            },
            # Validation error
            {
                "success": False,
                "error": "Missing required parameter: response_text",
                "error_category": "validation_error",
            },
            # Unbound call where NO client_session_id was sent by caller
            {
                "success": True,
                "status": "identity_required",
                "refused": True,
                "rollout_flag": "STRICT_IDENTITY_REQUIRED",
                "hint": "No identity resolved for this call: you sent no client_session_id.",
                "caller_sent_session_id": False,
            },
        ],
    )
    def test_nested_content_tool_errors_outages_and_transient_errors_never_evict(
        self, tmp_path: Path, non_evicting_response: dict
    ) -> None:
        home = self._seed_live(tmp_path)
        payload = {
            "session_id": self.SLOT,
            "tool_name": "mcp__unitares-governance__sync_state",
            "tool_input": {"client_session_id": self.CSID},
            "tool_response": _wrap_mcp(non_evicting_response),
        }

        res = _run_hook_cmd(POST_STALE, payload, tmp_path, host="claude", home=home)
        assert res.returncode == 0
        cache = _read_cache(home, self.SLOT)
        assert cache["prior_process"] is False
        assert cache["uuid"] == self.UUID
        assert cache["client_session_id"] == self.CSID

    @pytest.mark.parametrize(
        "tool_name,tool_input",
        [
            # 1. Explicit foreign client_session_id
            (
                "mcp__unitares-governance__sync_state",
                {"client_session_id": "agent-foreign-000-zzzzzzzzzzzzzzzzzzzz"},
            ),
            # 2. Outer cached_csid overridden by kwargs dict / JSON string with foreign csid
            (
                "mcp__unitares-governance__sync_state",
                {
                    "client_session_id": CSID,
                    "kwargs": {"client_session_id": "agent-foreign-kwargs-dict"},
                },
            ),
            (
                "mcp__unitares-governance__sync_state",
                {
                    "client_session_id": CSID,
                    "kwargs": json.dumps({"client_session_id": "agent-foreign-kwargs-str"}),
                },
            ),
            # 3. use_tool outer cached_csid overridden by inner arguments foreign csid
            (
                "mcp__unitares-governance__use_tool",
                {
                    "tool_name": "sync_state",
                    "client_session_id": CSID,
                    "arguments": {"client_session_id": "agent-foreign-inner-dict"},
                },
            ),
            (
                "mcp__unitares-governance__use_tool",
                {
                    "tool_name": "sync_state",
                    "client_session_id": CSID,
                    "arguments": json.dumps({"client_session_id": "agent-foreign-inner-str"}),
                },
            ),
            # 4. Codex P1-#3 repro: use_tool stale OUTER csid != healthy INNER cached_csid
            # (middleware rejects outer stale csid before handler runs — must NOT evict inner!)
            (
                "mcp__unitares-governance__use_tool",
                {
                    "tool_name": "sync_state",
                    "client_session_id": "agent-stale-outer-000-xxxxxxxxxxxxxxxxxxxx",
                    "arguments": {"client_session_id": CSID},
                },
            ),
            (
                "mcp__unitares-governance__use_tool",
                {
                    "tool_name": "sync_state",
                    "kwargs": json.dumps(
                        {"client_session_id": "agent-stale-outer-kwargs"}
                    ),
                    "arguments": json.dumps({"client_session_id": CSID}),
                },
            ),
            # 5. Foreign agent_uuid or explicit continuity_token
            (
                "mcp__unitares-governance__identity",
                {
                    "client_session_id": CSID,
                    "agent_uuid": "99999999-9999-4999-8999-999999999999",
                },
            ),
            (
                "mcp__unitares-governance__identity",
                {
                    "client_session_id": CSID,
                    "continuity_token": "v1.explicit-token",
                },
            ),
            # 6. Omitted client_session_id when refusal does NOT echo cached_csid
            (
                "mcp__unitares-governance__sync_state",
                {"response_text": "uninjected prior call"},
            ),
            # 7. Lookalike foreign MCP server
            (
                "mcp__evil-unitares-governance__sync_state",
                {"client_session_id": CSID},
            ),
        ],
    )
    def test_effective_arg_precedence_use_tool_mismatch_and_foreign_servers_never_evict(
        self, tmp_path: Path, tool_name: str, tool_input: dict
    ) -> None:
        home = self._seed_live(tmp_path)
        event = {
            "session_id": self.SLOT,
            "tool_name": tool_name,
            "tool_input": tool_input,
            "tool_response": _wrap_mcp(
                {
                    "resume_failed": True,
                    "error": "stable_session_id_rejected",
                    "reason": "no_such_agent",
                    "message": "No active agent owns this client_session_id.",
                }
            ),
        }
        assert _run_hook_cmd(POST_STALE, event, tmp_path, home=home).returncode == 0
        assert _read_cache(home, self.SLOT)["prior_process"] is False

    def test_cas_guard_preserves_concurrent_mint_and_noop_when_unbound(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        empty_home = tmp_path / "empty-home"
        res_empty = _run_hook_cmd(
            POST_STALE,
            {"session_id": "no-such-slot", "tool_name": "mcp__unitares-governance__sync_state"},
            tmp_path,
            home=empty_home,
        )
        assert res_empty.returncode == 0
        assert not (empty_home / ".unitares").exists()

        home = self._seed_live(tmp_path)
        monkeypatch.setenv("HOME", str(home))
        real_classify = stale_binding.classify_dead_binding_response

        def classify_then_concurrent_replace(*args, **kwargs):
            verdict = real_classify(*args, **kwargs)
            new_payload = {
                "uuid": "33333333-3333-4333-8333-333333333333",
                "client_session_id": "agent-33333333-333-dddddddddddddddddddd",
                "prior_process": False,
                "slot": self.SLOT,
                "schema_version": 2,
            }
            replace_session_cache(
                _slot_cache_path(tmp_path, self.SLOT),
                new_payload,
                home_path=_slot_cache_path(home, self.SLOT),
            )
            return verdict

        monkeypatch.setattr(
            stale_binding,
            "classify_dead_binding_response",
            classify_then_concurrent_replace,
        )
        raw = json.dumps(
            {
                "session_id": self.SLOT,
                "tool_name": "mcp__unitares-governance__sync_state",
                "tool_input": {"client_session_id": self.CSID},
                "tool_response": _wrap_mcp(
                    {
                        "resume_failed": True,
                        "error": "stable_session_id_rejected",
                        "reason": "no_such_agent",
                    }
                ),
            }
        )
        assert stale_binding.evict_if_stale(tmp_path, raw, host="claude") == "none"
        after = _read_cache(home, self.SLOT)
        assert after["uuid"] == "33333333-3333-4333-8333-333333333333"
        assert after["prior_process"] is False


# ---------------------------------------------------------------------------
# 3. Synchronous manifest matchers & End-to-End recovery chains
# ---------------------------------------------------------------------------


def test_claude_and_codex_manifests_use_aligned_synchronous_matchers() -> None:
    expected_positive = {
        "claude": tuple(
            f"mcp__{alias}__sync_state" for alias in sorted(GOVERNANCE_SERVER_ALIASES)
        ),
        "codex": (
            "mcp__unitares-governance__sync_state",
            "mcp__unitares-governance__check_working_state",
            "mcp__unitares_governance__sync_state",
        ),
    }
    foreign_tools = (
        "mcp__other-server__agent",
        "mcp__other-server__config",
        "mcp__other-server__observe",
        "mcp__plugin_unitares-governance_unitares__sync_state",
        "mcp__evil-unitares-governance__sync_state",
    )

    for rel_path, host in (
        ("hooks/claude-hooks.json", "claude"),
        ("hooks/codex-hooks.json", "codex"),
    ):
        manifest = json.loads((PLUGIN_ROOT / rel_path).read_text(encoding="utf-8"))
        groups = manifest["hooks"]["PostToolUse"]
        matching_entries = [
            (group["matcher"], handler)
            for group in groups
            for handler in group["hooks"]
            if f"post-stale-binding --host {host}" in handler["command"]
        ]
        assert matching_entries, f"{rel_path} missing post-stale-binding under PostToolUse"
        for _matcher, handler in matching_entries:
            assert handler.get("async") is not True
            assert handler["timeout"] == 5
        matchers = [m for m, _ in matching_entries]
        for tool in expected_positive[host]:
            assert any(re.fullmatch(m, tool) for m in matchers), (rel_path, tool)
        for foreign in foreign_tools:
            assert not any(re.fullmatch(m, foreign) for m in matchers), (rel_path, foreign)


@pytest.mark.parametrize("host", ["claude", "codex"])
@pytest.mark.parametrize("declare_dead_parent", [False, True])
def test_end_to_end_stale_binding_eviction_and_remint_chain(
    tmp_path: Path, host: str, declare_dead_parent: bool
) -> None:
    slot = f"e2e-recovery-{host}-{'parented' if declare_dead_parent else 'fresh'}"
    dead_uuid = "dead0000-1111-4222-8333-444444444444"
    dead_csid = "agent-dead0000-111-eeeeeeeeeeeeeeeeeeee"
    live_uuid = "beef0000-5555-4666-8777-888888888888"
    live_csid = "agent-beef0000-555-ffffffffffffffffffff"
    home = tmp_path / "home"
    tool_prefix = (
        "mcp__plugin_unitares-governance_unitares-governance__"
        if host == "claude"
        else "mcp__unitares-governance__"
    )

    assert (
        _mint_via_hooks(
            tmp_path,
            slot=slot,
            uuid=dead_uuid,
            csid=dead_csid,
            tool_name=f"{tool_prefix}start_session",
            host=host,
            home=home,
        ).returncode
        == 0
    )

    pre_sync_before = _run_hook_cmd(
        PRE_HOOK,
        {
            "session_id": slot,
            "tool_use_id": "toolu_sync_dead",
            "tool_name": f"{tool_prefix}sync_state",
            "tool_input": {"response_text": "before reset"},
        },
        tmp_path,
        host=host,
        home=home,
    )
    injected_before = json.loads(pre_sync_before.stdout)["hookSpecificOutput"]["updatedInput"]
    assert injected_before["client_session_id"] == dead_csid

    pre_mint_blocked = _run_hook_cmd(
        PRE_HOOK,
        {
            "session_id": slot,
            "tool_use_id": "toolu_mint_blocked",
            "tool_name": f"{tool_prefix}start_session",
            "tool_input": {"force_new": True},
        },
        tmp_path,
        host=host,
        home=home,
    )
    assert (
        json.loads(pre_mint_blocked.stdout)["hookSpecificOutput"]["permissionDecision"]
        == "deny"
    )

    post_rejected = _run_hook_cmd(
        POST_STALE,
        {
            "session_id": slot,
            "tool_use_id": "toolu_sync_dead",
            "tool_name": f"{tool_prefix}sync_state",
            "tool_input": injected_before,
            "tool_response": _wrap_mcp(
                {
                    "resume_failed": True,
                    "error": "stable_session_id_rejected",
                    "reason": "no_such_agent",
                    "message": "No active agent owns this client_session_id.",
                }
            ),
        },
        tmp_path,
        host=host,
        home=home,
    )
    assert post_rejected.returncode == 0
    evicted_cache = _read_cache(home, slot)
    assert evicted_cache["prior_process"] is True
    assert evicted_cache["prior_process_reason"] == "server_rejected"
    assert evicted_cache["uuid"] == dead_uuid

    pre_read_after_evict = _run_hook_cmd(
        PRE_HOOK,
        {
            "session_id": slot,
            "tool_use_id": "toolu_read_after_evict",
            "tool_name": f"{tool_prefix}check_working_state",
            "tool_input": {},
        },
        tmp_path,
        host=host,
        home=home,
    )
    assert pre_read_after_evict.stdout.strip() == ""

    mint_input = (
        {
            "force_new": True,
            "parent_agent_id": dead_uuid,
            "spawn_reason": "explicit",
        }
        if declare_dead_parent
        else {"force_new": True}
    )
    mint_resp = (
        {
            "success": True,
            "tool": "start_session",
            "agent_uuid": live_uuid,
            "client_session_id": live_csid,
            "is_new": True,
            "parent_agent_id": None,
            "lineage_resolution": "rejected",
            "thread_context": {"parent_cleared": True},
            "state_summary": {
                "lineage_state": "no_lineage_declared",
                "onboard_origin": "agent",
            },
        }
        if declare_dead_parent
        else {
            "success": True,
            "tool": "start_session",
            "agent_uuid": live_uuid,
            "client_session_id": live_csid,
            "is_new": True,
            "state_summary": {
                "lineage_state": "no_lineage_declared",
                "onboard_origin": "agent",
            },
        }
    )
    mint_event = {
        "session_id": slot,
        "tool_use_id": "toolu_mint_recover",
        "tool_name": f"{tool_prefix}start_session",
        "tool_input": mint_input,
        "tool_response": _wrap_mcp(mint_resp),
    }
    pre_mint_allowed = _run_hook_cmd(PRE_HOOK, mint_event, tmp_path, host=host, home=home)
    assert pre_mint_allowed.returncode == 0
    assert pre_mint_allowed.stdout.strip() == ""

    post_mint = _run_hook_cmd(POST_IDENTITY, mint_event, tmp_path, host=host, home=home)
    assert post_mint.returncode == 0

    recovered_cache = _read_cache(home, slot)
    assert recovered_cache["uuid"] == live_uuid
    assert recovered_cache["client_session_id"] == live_csid
    assert recovered_cache["prior_process"] is False
    assert recovered_cache["prior_process_reason"] == ""

    pre_sync_recovered = _run_hook_cmd(
        PRE_HOOK,
        {
            "session_id": slot,
            "tool_use_id": "toolu_sync_live",
            "tool_name": f"{tool_prefix}sync_state",
            "tool_input": {"response_text": "after recovery"},
        },
        tmp_path,
        host=host,
        home=home,
    )
    injected_recovered = json.loads(pre_sync_recovered.stdout)["hookSpecificOutput"]["updatedInput"]
    assert injected_recovered["client_session_id"] == live_csid
