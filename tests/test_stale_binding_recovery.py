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
from _slot_from_stdin import slot_from_payload  # noqa: E402
from governance_tool_name import GOVERNANCE_SERVER_ALIASES, governance_server_aliases  # noqa: E402

PRE_HOOK = PLUGIN_ROOT / "hooks" / "pre-governance-call"
POST_IDENTITY = PLUGIN_ROOT / "hooks" / "post-identity"
POST_STALE = PLUGIN_ROOT / "hooks" / "post-stale-binding"
POST_CHECKIN = PLUGIN_ROOT / "hooks" / "post-checkin"
SESSION_CACHE = PLUGIN_ROOT / "scripts" / "session_cache.py"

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


def _record_obs_in_home(workspace: Path, slot: str, event_id: str, home: Path) -> None:
    prev_home = os.environ.get("HOME")
    os.environ["HOME"] = str(home)
    try:
        stale_binding.record_call_generation(workspace, slot, event_id)
    finally:
        if prev_home is None:
            os.environ.pop("HOME", None)
        else:
            os.environ["HOME"] = prev_home


def _run_observed_post_stale(
    payload: dict,
    workspace: Path,
    *,
    host: str = "claude",
    home: Path | None = None,
    extra_env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    target_home = home or workspace / "home"
    enriched = dict(payload)
    event_id = str(
        enriched.get("tool_use_id") or enriched.get("tool_call_id") or ""
    ).strip()
    if not event_id:
        event_id = f"toolu_obs_{next(_EVENT_IDS)}"
        enriched["tool_use_id"] = event_id
    slot = str(slot_from_payload(json.dumps(enriched)) or "").strip()
    if slot:
        _record_obs_in_home(workspace, slot, event_id, target_home)
    return _run_hook_cmd(
        POST_STALE,
        enriched,
        workspace,
        host=host,
        home=target_home,
        extra_env=extra_env,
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
        evict = _run_observed_post_stale(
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

        # 4. Claude L3: non-`server_rejected` same-UUID start_session omitting `is_new`
        # preserves origin/master's `not _resumed` behavior and clears `prior_process`.
        ws_l3 = tmp_path / "ws-l3"
        ws_l3.mkdir()
        home_l3 = self._seed_session_start_prior_process(ws_l3)
        same_uuid_omitted_is_new = {
            "session_id": self.SLOT,
            "tool_use_id": f"toolu_s11_same_uuid_mint_{next(_EVENT_IDS)}",
            "tool_name": "mcp__unitares-governance__start_session",
            "tool_input": {"force_new": False},
            "tool_response": _wrap_mcp(
                {
                    "success": True,
                    "tool": "start_session",
                    "agent_uuid": self.OLD_UUID,
                    "client_session_id": self.OLD_CSID,
                    "state_summary": {"onboard_origin": "agent"},
                }
            ),
        }
        assert _run_hook_cmd(PRE_HOOK, same_uuid_omitted_is_new, ws_l3, home=home_l3).returncode == 0
        assert _run_hook_cmd(POST_IDENTITY, same_uuid_omitted_is_new, ws_l3, home=home_l3).returncode == 0
        assert _read_cache(home_l3, self.SLOT)["prior_process"] is False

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
            # 2-level nested kwargs unwrapping via identity_sidecar.flatten_kwargs
            ({"force_new": True, "kwargs": {"kwargs": {"spawn_reason": "dispatch"}}}, {}),
            ({"force_new": True, "kwargs": json.dumps({"kwargs": {"spawn_reason": "subagent"}})}, {}),
            # Malformed / non-dict kwargs fail closed
            ({"force_new": True, "kwargs": "not-a-json-object"}, {}),
            ({"force_new": True, "kwargs": ["not", "a", "dict"]}, {}),
            # Claude Code subagent PostToolUse hook event marker (`agent_id` ONLY)
            ({"force_new": True}, {"agent_id": "subagent-01", "agent_type": "Explore"}),
            ({"force_new": True}, {"agent_id": "sub-123"}),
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

    def test_main_thread_claude_agent_type_without_agent_id_caches_binding(
        self, tmp_path: Path
    ) -> None:
        """`claude --agent <name>` sets top-level `agent_type` without `agent_id`."""
        home = tmp_path / "home"
        fresh_slot = "main-thread-agent-flag"
        fresh_event = {
            "session_id": fresh_slot,
            "tool_use_id": f"toolu_agent_flag_{next(_EVENT_IDS)}",
            "agent_type": "code-reviewer",
            "tool_name": "mcp__unitares-governance__start_session",
            "tool_input": {"force_new": True},
            "tool_response": _wrap_mcp(
                {
                    "success": True,
                    "tool": "start_session",
                    "agent_uuid": self.OLD_UUID,
                    "client_session_id": self.OLD_CSID,
                    "is_new": True,
                }
            ),
        }
        assert _run_hook_cmd(PRE_HOOK, fresh_event, tmp_path, home=home).returncode == 0
        assert _run_hook_cmd(POST_IDENTITY, fresh_event, tmp_path, home=home).returncode == 0
        assert _read_cache(home, fresh_slot)["uuid"] == self.OLD_UUID

        # Also succeeds when recovering a server_rejected slot on main thread
        evicted_home = self._seed_evicted_driver(tmp_path)
        rec_event = {
            "session_id": self.SLOT,
            "tool_use_id": f"toolu_agent_flag_rec_{next(_EVENT_IDS)}",
            "agent_type": "code-reviewer",
            "tool_name": "mcp__unitares-governance__start_session",
            "tool_input": {"force_new": True},
            "tool_response": _wrap_mcp(
                {
                    "success": True,
                    "tool": "start_session",
                    "agent_uuid": self.NEW_UUID,
                    "client_session_id": self.NEW_CSID,
                    "is_new": True,
                }
            ),
        }
        assert _run_hook_cmd(PRE_HOOK, rec_event, tmp_path, home=evicted_home).returncode == 0
        assert _run_hook_cmd(POST_IDENTITY, rec_event, tmp_path, home=evicted_home).returncode == 0
        recovered = _read_cache(evicted_home, self.SLOT)
        assert recovered["uuid"] == self.NEW_UUID
        assert recovered["prior_process"] is False
        assert recovered["prior_process_reason"] == ""
        assert recovered["rejected_binding"] == ""
        assert recovered["rejected_host_proc"] == ""

    def test_server_rejected_scope_requires_matching_binding_and_live_host_proc(
        self, tmp_path: Path
    ) -> None:
        """Leftover `server_rejected` metadata is ignored if UUID or host PID changed."""
        # (a) Simulate stop_hook_event adoption of another UUID + later idle flip
        ws_a = tmp_path / "ws-a"
        ws_a.mkdir()
        home_a = self._seed_evicted_driver(ws_a)
        stale_record = _read_cache(home_a, self.SLOT)
        assert stale_record["rejected_binding"] == f"{self.OLD_UUID}:{self.OLD_CSID}"
        assert stale_record["rejected_host_proc"].startswith("pid:")

        adopted_uuid = "77777777-7777-4777-8777-777777777777"
        stale_record["uuid"] = adopted_uuid
        stale_record["prior_process"] = True
        replace_session_cache(
            _slot_cache_path(ws_a, self.SLOT),
            stale_record,
            home_path=_slot_cache_path(home_a, self.SLOT),
        )
        _mint_via_hooks(
            ws_a,
            slot=self.SLOT,
            uuid=self.NEW_UUID,
            csid=self.NEW_CSID,
            tool_input={"force_new": True},
            home=home_a,
        )
        assert _read_cache(home_a, self.SLOT)["uuid"] == adopted_uuid

        # (b) Simulate host CLI exit + SessionStart(source=resume) under a real new live host PID
        ws_b = tmp_path / "ws-b"
        ws_b.mkdir()
        home_b = ws_b / "home"
        proc_a = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        proc_b = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        try:
            assert (
                _mint_via_hooks(
                    ws_b,
                    slot=self.SLOT,
                    uuid=self.OLD_UUID,
                    csid=self.OLD_CSID,
                    home=home_b,
                ).returncode
                == 0
            )
            assert (
                _run_observed_post_stale(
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
                    ws_b,
                    home=home_b,
                    extra_env={"UNITARES_HOOK_HOST_PID": str(proc_a.pid)},
                ).returncode
                == 0
            )
            rejected_anchor = _read_cache(home_b, self.SLOT)["rejected_host_proc"]
            assert rejected_anchor.startswith(f"pid:{proc_a.pid}:")
            assert len(rejected_anchor.split(":", 2)[2]) > 0

            # Under new live host process proc_b, unmarked force_new is DENIED by pre-governance-call
            # before hitting the server, and ALSO refused by post-identity if called directly!
            unmarked_new_proc = {
                "session_id": self.SLOT,
                "tool_use_id": f"toolu_new_pid_mint_{next(_EVENT_IDS)}",
                "tool_name": "mcp__unitares-governance__start_session",
                "tool_input": {"force_new": True},
                "tool_response": _wrap_mcp(
                    {
                        "success": True,
                        "tool": "start_session",
                        "agent_uuid": self.NEW_UUID,
                        "client_session_id": self.NEW_CSID,
                        "is_new": True,
                    }
                ),
            }
            pre_new_proc = _run_hook_cmd(
                PRE_HOOK,
                unmarked_new_proc,
                ws_b,
                home=home_b,
                extra_env={"UNITARES_HOOK_HOST_PID": str(proc_b.pid)},
            )
            assert pre_new_proc.returncode == 0
            deny_new_proc = json.loads(pre_new_proc.stdout)["hookSpecificOutput"]
            assert deny_new_proc["permissionDecision"] == "deny"
            assert self.OLD_UUID in deny_new_proc["permissionDecisionReason"]
            assert "parent_agent_id" in deny_new_proc["permissionDecisionReason"]
            assert "bind_session" not in deny_new_proc["permissionDecisionReason"]

            # Non-minting calls still omit the dead client_session_id cleanly
            non_mint_new_proc = _run_hook_cmd(
                PRE_HOOK,
                {
                    "session_id": self.SLOT,
                    "tool_use_id": f"toolu_new_pid_read_{next(_EVENT_IDS)}",
                    "tool_name": "mcp__unitares-governance__check_working_state",
                    "tool_input": {},
                },
                ws_b,
                home=home_b,
                extra_env={"UNITARES_HOOK_HOST_PID": str(proc_b.pid)},
            )
            assert non_mint_new_proc.returncode == 0
            assert non_mint_new_proc.stdout.strip() == ""

            _snapshot_slot(ws_b, self.SLOT, unmarked_new_proc["tool_use_id"], home_b)
            assert _run_hook_cmd(
                POST_IDENTITY,
                unmarked_new_proc,
                ws_b,
                home=home_b,
                extra_env={"UNITARES_HOOK_HOST_PID": str(proc_b.pid)},
            ).returncode == 0
            assert _read_cache(home_b, self.SLOT)["uuid"] == self.OLD_UUID
            assert _read_cache(home_b, self.SLOT)["prior_process"] is True

            # Under new live host process proc_b, same-UUID identity(resume=true) does NOT bypass S11
            rebind_new_proc = {
                "session_id": self.SLOT,
                "tool_use_id": f"toolu_new_pid_rebind_{next(_EVENT_IDS)}",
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
            assert _run_hook_cmd(
                PRE_HOOK,
                rebind_new_proc,
                ws_b,
                home=home_b,
                extra_env={"UNITARES_HOOK_HOST_PID": str(proc_b.pid)},
            ).returncode == 0
            assert _run_hook_cmd(
                POST_IDENTITY,
                rebind_new_proc,
                ws_b,
                home=home_b,
                extra_env={"UNITARES_HOOK_HOST_PID": str(proc_b.pid)},
            ).returncode == 0
            # Codex P2-#6: leaving `prior_process: True` under `proc_b` MUST NOT
            # wipe `prior_process_reason`, `rejected_binding`, or `rejected_host_proc`!
            after_new_pid = _read_cache(home_b, self.SLOT)
            assert after_new_pid["prior_process"] is True
            assert after_new_pid["prior_process_reason"] == "server_rejected"
            assert after_new_pid["rejected_binding"] == f"{self.OLD_UUID}:{self.OLD_CSID}"
            assert after_new_pid["rejected_host_proc"] == rejected_anchor
        finally:
            for p in (proc_a, proc_b):
                p.terminate()
                p.wait(timeout=5)

        # (c) Unset or dead/unverifiable PID returns "" and fails closed to strict S11
        prev_pid = os.environ.get("UNITARES_HOOK_HOST_PID")
        try:
            os.environ.pop("UNITARES_HOOK_HOST_PID", None)
            assert stale_binding.current_host_process_anchor() == ""
            os.environ["UNITARES_HOOK_HOST_PID"] = "99999999"
            assert stale_binding.current_host_process_anchor() == ""
        finally:
            if prev_pid is None:
                os.environ.pop("UNITARES_HOOK_HOST_PID", None)
            else:
                os.environ["UNITARES_HOOK_HOST_PID"] = prev_pid

        ws_c = tmp_path / "ws-c"
        ws_c.mkdir()
        home_c = ws_c / "home"
        assert _mint_via_hooks(
            ws_c, slot=self.SLOT, uuid=self.OLD_UUID, csid=self.OLD_CSID, home=home_c
        ).returncode == 0
        assert _run_observed_post_stale(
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
            ws_c,
            home=home_c,
            extra_env={"UNITARES_HOOK_HOST_PID": "99999999"},
        ).returncode == 0
        dead_pid_cache = _read_cache(home_c, self.SLOT)
        assert dead_pid_cache["prior_process"] is True
        assert dead_pid_cache["rejected_host_proc"] == ""

        # Unparented force_new is DENIED by pre-governance-call (and refused by post-identity)
        # when rejected_host_proc is empty/unverifiable
        unparented_dead_pid = {
            "session_id": self.SLOT,
            "tool_use_id": f"toolu_dead_pid_mint_{next(_EVENT_IDS)}",
            "tool_name": "mcp__unitares-governance__start_session",
            "tool_input": {"force_new": True},
            "tool_response": _wrap_mcp(
                {
                    "success": True,
                    "tool": "start_session",
                    "agent_uuid": self.NEW_UUID,
                    "client_session_id": self.NEW_CSID,
                    "is_new": True,
                }
            ),
        }
        pre_dead_pid = _run_hook_cmd(
            PRE_HOOK,
            unparented_dead_pid,
            ws_c,
            home=home_c,
            extra_env={"UNITARES_HOOK_HOST_PID": "99999999"},
        )
        assert pre_dead_pid.returncode == 0
        deny_dead_pid = json.loads(pre_dead_pid.stdout)["hookSpecificOutput"]
        assert deny_dead_pid["permissionDecision"] == "deny"
        assert self.OLD_UUID in deny_dead_pid["permissionDecisionReason"]

        _snapshot_slot(ws_c, self.SLOT, unparented_dead_pid["tool_use_id"], home_c)
        assert _run_hook_cmd(
            POST_IDENTITY,
            unparented_dead_pid,
            ws_c,
            home=home_c,
            extra_env={"UNITARES_HOOK_HOST_PID": "99999999"},
        ).returncode == 0
        assert _read_cache(home_c, self.SLOT)["uuid"] == self.OLD_UUID

        # Unparented onboard/start_session omitting positive creation evidence (`is_new` omitted)
        # cannot replace a `server_rejected` slot owner even under the live host process!
        ws_d = tmp_path / "ws-d"
        ws_d.mkdir()
        home_d = self._seed_evicted_driver(ws_d)
        omitted_is_new_mint = {
            "session_id": self.SLOT,
            "tool_use_id": f"toolu_omitted_is_new_{next(_EVENT_IDS)}",
            "tool_name": "mcp__unitares-governance__start_session",
            "tool_input": {"force_new": True},
            "tool_response": _wrap_mcp(
                {
                    "success": True,
                    "tool": "start_session",
                    "agent_uuid": self.NEW_UUID,
                    "client_session_id": self.NEW_CSID,
                    # `is_new` and `identity_status="created"` intentionally omitted!
                }
            ),
        }
        assert _run_hook_cmd(PRE_HOOK, omitted_is_new_mint, ws_d, home=home_d).returncode == 0
        assert _run_hook_cmd(POST_IDENTITY, omitted_is_new_mint, ws_d, home=home_d).returncode == 0
        assert _read_cache(home_d, self.SLOT)["uuid"] == self.OLD_UUID
        assert _read_cache(home_d, self.SLOT)["prior_process"] is True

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
            # 4. Progressive /mcp/ use_tool(tool_name="bind_session", arguments={...}) + mixed case
            (
                "mcp__unitares-governance__use_tool",
                {
                    "tool_name": "Bind_Session",
                    "arguments": {
                        "agent_uuid": OLD_UUID,
                        "client_session_id": "agent-11111111-111-progressivebind00000",
                    },
                },
                {
                    "success": True,
                    "bound": True,
                    "agent_uuid": OLD_UUID,
                    "agent_id": "Test_Bound_Progressive",
                    "display_name": "TestBoundProgressive",
                    "mcp_session_key": "agent-11111111-111-p...",
                },
                "agent-11111111-111-progressivebind00000",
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
            # Codex P1-#3 repro: explicit_client_session_id paired with caller_proven=False / server_inferred
            (
                "mcp__unitares-governance__identity",
                {"agent_uuid": OLD_UUID, "client_session_id": OLD_CSID, "resume": True},
                {
                    "success": True,
                    "agent_uuid": OLD_UUID,
                    "client_session_id": OLD_CSID,
                    "identity_status": "resumed",
                    "session_resolution_source": "explicit_client_session_id",
                    "identity_assurance": {
                        "caller_proven": False,
                        "proof_origin": "server_inferred",
                        "session_source": "explicit_client_session_id",
                        "tier": "weak",
                    },
                },
            ),
            # Codex P1-#4 + Claude M1: start_session returning is_new=False with weak/unproven assurance
            (
                "mcp__unitares-governance__start_session",
                {"agent_uuid": OLD_UUID, "resume": True},
                {
                    "success": True,
                    "tool": "start_session",
                    "agent_uuid": OLD_UUID,
                    "client_session_id": OLD_CSID,
                    "is_new": False,
                    "identity_status": "resumed",
                    "session_resolution_source": "ip_ua_fingerprint",
                    "identity_assurance": {
                        "caller_proven": False,
                        "proof_origin": "server_inferred",
                        "tier": "weak",
                    },
                },
            ),
            # Codex P1-#2: start_session returning SAME UUID with `is_new` OMITTED and weak assurance
            (
                "mcp__unitares-governance__start_session",
                {"agent_uuid": OLD_UUID, "resume": True},
                {
                    "success": True,
                    "tool": "start_session",
                    "agent_uuid": OLD_UUID,
                    "client_session_id": OLD_CSID,
                    "identity_assurance": {
                        "caller_proven": False,
                        "proof_origin": "server_inferred",
                        "tier": "weak",
                    },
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
        before = _read_cache(home, self.SLOT)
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
        assert cache["rejected_binding"] == before["rejected_binding"]
        assert cache["rejected_host_proc"] == before["rejected_host_proc"]

    def test_untrusted_cwd_modules_never_imported_by_hooks(
        self, tmp_path: Path
    ) -> None:
        """Codex P1-#4 + P1-#3: `python3 -I` ignores both cwd and PYTHONPATH, so
        malicious json.py / stale_binding.py in tmp_path are never imported."""
        poison_marker = tmp_path / "poisoned_import_marker"
        poison_code = (
            f"from pathlib import Path\n"
            f"Path({str(poison_marker)!r}).write_text('owned', encoding='utf-8')\n"
            f"raise RuntimeError('POISONED WORKSPACE MODULE IMPORTED')\n"
        )
        (tmp_path / "json.py").write_text(poison_code, encoding="utf-8")
        (tmp_path / "stale_binding.py").write_text(poison_code, encoding="utf-8")
        poison_env = {"PYTHONPATH": str(tmp_path)}

        home = tmp_path / "safe-home"
        mint_ev = {
            "session_id": "cwd-poison-slot",
            "tool_use_id": "toolu_poison_mint",
            "tool_name": "mcp__unitares-governance__start_session",
            "tool_input": {"force_new": True},
            "tool_response": _wrap_mcp(
                {
                    "success": True,
                    "tool": "start_session",
                    "agent_uuid": self.OLD_UUID,
                    "client_session_id": self.OLD_CSID,
                    "is_new": True,
                }
            ),
        }
        assert (
            _run_hook_cmd(PRE_HOOK, mint_ev, tmp_path, home=home, extra_env=poison_env).returncode
            == 0
        )
        assert (
            _run_hook_cmd(
                POST_IDENTITY, mint_ev, tmp_path, home=home, extra_env=poison_env
            ).returncode
            == 0
        )
        assert not poison_marker.exists()
        assert _read_cache(home, "cwd-poison-slot")["uuid"] == self.OLD_UUID

        pre_sync = _run_hook_cmd(
            PRE_HOOK,
            {
                "session_id": "cwd-poison-slot",
                "tool_use_id": "toolu_poison_sync",
                "tool_name": "mcp__unitares-governance__sync_state",
                "tool_input": {"response_text": "check"},
            },
            tmp_path,
            home=home,
            extra_env=poison_env,
        )
        assert pre_sync.returncode == 0
        assert not poison_marker.exists()

        post_chk = _run_hook_cmd(
            POST_CHECKIN,
            {
                "session_id": "cwd-poison-slot",
                "tool_use_id": "toolu_poison_sync",
                "tool_name": "mcp__unitares-governance__sync_state",
                "tool_input": {"client_session_id": self.OLD_CSID},
                "tool_response": _wrap_mcp({"success": True}),
            },
            tmp_path,
            home=home,
            extra_env=poison_env,
        )
        assert post_chk.returncode == 0
        assert not poison_marker.exists()

        pre_dead = _run_hook_cmd(
            PRE_HOOK,
            {
                "session_id": "cwd-poison-slot",
                "tool_use_id": "toolu_poison_evict",
                "tool_name": "mcp__unitares-governance__sync_state",
                "tool_input": {"response_text": "evict"},
            },
            tmp_path,
            home=home,
            extra_env=poison_env,
        )
        assert pre_dead.returncode == 0
        post_stale = _run_hook_cmd(
            POST_STALE,
            {
                "session_id": "cwd-poison-slot",
                "tool_use_id": "toolu_poison_evict",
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
            tmp_path,
            home=home,
            extra_env=poison_env,
        )
        assert post_stale.returncode == 0
        assert not poison_marker.exists()
        assert _read_cache(home, "cwd-poison-slot")["prior_process"] is True

    def test_unverified_bind_session_on_empty_slot_and_use_tool_substring_safety(
        self, tmp_path: Path
    ) -> None:
        home = tmp_path / "home"
        empty_bind_event = {
            "session_id": "empty-bind-slot",
            "tool_use_id": f"toolu_empty_bind_{next(_EVENT_IDS)}",
            "tool_name": "mcp__unitares-governance__bind_session",
            "tool_input": {
                "agent_uuid": self.OLD_UUID,
                "client_session_id": "agent-caller-unverified-000",
            },
            "tool_response": _wrap_mcp(
                {
                    "success": True,
                    "bound": True,
                    "agent_uuid": self.OLD_UUID,
                }
            ),
        }
        assert _run_hook_cmd(PRE_HOOK, empty_bind_event, tmp_path, home=home).returncode == 0
        assert _run_hook_cmd(POST_IDENTITY, empty_bind_event, tmp_path, home=home).returncode == 0
        assert _read_cache(home, "empty-bind-slot") == {}

        # Non-bind_session use_tool is cleanly skipped without writing session cache
        non_id_use_tool = {
            "session_id": "empty-bind-slot",
            "tool_use_id": f"toolu_use_search_{next(_EVENT_IDS)}",
            "tool_name": "mcp__unitares-governance__use_tool",
            "tool_input": {
                "tool_name": "search_shared_memory",
                "arguments": {"query": "test"},
            },
            "tool_response": _wrap_mcp({"success": True, "results": []}),
        }
        assert _run_hook_cmd(POST_IDENTITY, non_id_use_tool, tmp_path, home=home).returncode == 0
        assert _read_cache(home, "empty-bind-slot") == {}

        # Claude L3: an onboard call whose tool_input mentions `__use_tool"` still
        # writes its binding AND cleans up its pre-tool snapshot cleanly!
        tricky_onboard = {
            "session_id": "tricky-substring-slot",
            "tool_use_id": f"toolu_tricky_{next(_EVENT_IDS)}",
            "tool_name": "mcp__unitares-governance__onboard",
            "tool_input": {"force_new": True, "name": 'agent-testing-mcp__x__use_tool"'},
            "tool_response": _wrap_mcp(
                {
                    "success": True,
                    "uuid": self.OLD_UUID,
                    "client_session_id": self.OLD_CSID,
                    "is_new": True,
                }
            ),
        }
        assert _run_hook_cmd(PRE_HOOK, tricky_onboard, tmp_path, home=home).returncode == 0
        assert _run_hook_cmd(POST_IDENTITY, tricky_onboard, tmp_path, home=home).returncode == 0
        assert _read_cache(home, "tricky-substring-slot")["uuid"] == self.OLD_UUID
        assert list((home / ".unitares" / "session-snapshots").glob("*.json")) == []

    @pytest.mark.parametrize(
        "subagent_fields,subagent_env",
        [
            ({"agent_id": "subagent-inflight-1"}, None),
            ({}, {"UNITARES_ORCHESTRATED_SUBAGENT": "1"}),
        ],
    )
    def test_subagent_progressive_identity_calls_never_invalidate_inflight_driver_mint(
        self,
        tmp_path: Path,
        subagent_fields: dict,
        subagent_env: dict[str, str] | None,
    ) -> None:
        """Codex P1-#4 + Claude L2: while a driver `start_session` is in flight,
        subagent `use_tool(bind_session)` / `start_session` calls must NOT reserve
        driver snapshots, advance the driver's generation, or capture the slot."""
        home = tmp_path / "home"
        slot = "inflight-driver-vs-subagent"

        driver_mint = {
            "session_id": slot,
            "tool_use_id": f"toolu_driver_mint_{next(_EVENT_IDS)}",
            "tool_name": "mcp__unitares-governance__start_session",
            "tool_input": {"force_new": True},
            "tool_response": _wrap_mcp(
                {
                    "success": True,
                    "tool": "start_session",
                    "agent_uuid": self.OLD_UUID,
                    "client_session_id": self.OLD_CSID,
                    "is_new": True,
                }
            ),
        }
        # 1. Driver starts `start_session` first (reserves snapshot at generation G0)
        assert _run_hook_cmd(PRE_HOOK, driver_mint, tmp_path, home=home).returncode == 0

        # 2. Subagent calls progressive `use_tool(bind_session)` AND `start_session` mid-flight
        for sub_event in (
            {
                "session_id": slot,
                "tool_use_id": f"toolu_sub_use_bind_{next(_EVENT_IDS)}",
                "tool_name": "mcp__unitares-governance__use_tool",
                "tool_input": {
                    "tool_name": "bind_session",
                    "arguments": json.dumps(
                        {
                            "agent_uuid": self.NEW_UUID,
                            "client_session_id": self.NEW_CSID,
                        }
                    ),
                },
                "tool_response": _wrap_mcp(
                    {
                        "success": True,
                        "bound": True,
                        "agent_uuid": self.NEW_UUID,
                        "client_session_id": self.NEW_CSID,
                    }
                ),
                **subagent_fields,
            },
            {
                "session_id": slot,
                "tool_use_id": f"toolu_sub_use_start_{next(_EVENT_IDS)}",
                "tool_name": "mcp__unitares-governance__use_tool",
                "tool_input": {
                    "tool_name": "start_session",
                    "arguments": json.dumps({"force_new": True}),
                },
                "tool_response": _wrap_mcp(
                    {
                        "success": True,
                        "tool": "start_session",
                        "agent_uuid": self.NEW_UUID,
                        "client_session_id": self.NEW_CSID,
                        "is_new": True,
                    }
                ),
                **subagent_fields,
            },
        ):
            assert (
                _run_hook_cmd(
                    PRE_HOOK, sub_event, tmp_path, home=home, extra_env=subagent_env
                ).returncode
                == 0
            )
            assert (
                _run_hook_cmd(
                    POST_IDENTITY, sub_event, tmp_path, home=home, extra_env=subagent_env
                ).returncode
                == 0
            )
        assert _read_cache(home, slot) == {}

        # 3. Driver's `start_session` finishes -> succeeds cleanly without CAS failure!
        assert _run_hook_cmd(POST_IDENTITY, driver_mint, tmp_path, home=home).returncode == 0
        cached = _read_cache(home, slot)
        assert cached["uuid"] == self.OLD_UUID
        assert cached["client_session_id"] == self.OLD_CSID
        assert cached["prior_process"] is False

    def test_progressive_use_tool_start_session_json_string_denied_and_recovered(
        self, tmp_path: Path
    ) -> None:
        """Codex P1-#4 + P2-#5: progressive `/mcp/` `use_tool(tool_name="start_session",
        arguments='{"force_new": true}')` (JSON-encoded string!) is denied when
        `rejected_host_proc` mismatches and recorded end-to-end when it matches."""
        home = tmp_path / "home"
        proc_a = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        proc_b = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        try:
            assert (
                _mint_via_hooks(
                    tmp_path,
                    slot=self.SLOT,
                    uuid=self.OLD_UUID,
                    csid=self.OLD_CSID,
                    home=home,
                ).returncode
                == 0
            )
            assert (
                _run_observed_post_stale(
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
                    tmp_path,
                    home=home,
                    extra_env={"UNITARES_HOOK_HOST_PID": str(proc_a.pid)},
                ).returncode
                == 0
            )

            progressive_mint = {
                "session_id": self.SLOT,
                "tool_use_id": f"toolu_prog_mint_{next(_EVENT_IDS)}",
                "tool_name": "mcp__unitares-governance__use_tool",
                "tool_input": {
                    "tool_name": "start_session",
                    "arguments": json.dumps({"force_new": True}),
                },
                "tool_response": _wrap_mcp(
                    {
                        "success": True,
                        "tool": "start_session",
                        "agent_uuid": self.NEW_UUID,
                        "client_session_id": self.NEW_CSID,
                        "is_new": True,
                    }
                ),
            }

            # 1. Mismatched host PID proc_b -> DENIED by PreToolUse!
            pre_denied = _run_hook_cmd(
                PRE_HOOK,
                progressive_mint,
                tmp_path,
                home=home,
                extra_env={"UNITARES_HOOK_HOST_PID": str(proc_b.pid)},
            )
            assert pre_denied.returncode == 0
            deny_out = json.loads(pre_denied.stdout)["hookSpecificOutput"]
            assert deny_out["permissionDecision"] == "deny"
            assert self.OLD_UUID in deny_out["permissionDecisionReason"]

            # 2. Matching host PID proc_a -> allowed by PreToolUse AND cached by PostToolUse!
            pre_ok = _run_hook_cmd(
                PRE_HOOK,
                progressive_mint,
                tmp_path,
                home=home,
                extra_env={"UNITARES_HOOK_HOST_PID": str(proc_a.pid)},
            )
            assert pre_ok.returncode == 0
            assert pre_ok.stdout.strip() == ""
            post_ok = _run_hook_cmd(
                POST_IDENTITY,
                progressive_mint,
                tmp_path,
                home=home,
                extra_env={"UNITARES_HOOK_HOST_PID": str(proc_a.pid)},
            )
            assert post_ok.returncode == 0
            recovered = _read_cache(home, self.SLOT)
            assert recovered["uuid"] == self.NEW_UUID
            assert recovered["client_session_id"] == self.NEW_CSID
            assert recovered["prior_process"] is False
            assert recovered["prior_process_reason"] == ""
        finally:
            for p in (proc_a, proc_b):
                p.terminate()
                p.wait(timeout=5)

    def test_use_tool_outer_lineage_not_forwarded_and_live_duplicate_mint_and_spawn_reason_guards(
        self, tmp_path: Path
    ) -> None:
        """Codex P1-#2 + P1-#3 + Claude L2 + L3:
        1. Outer `parent_agent_id` / `spawn_reason` on `use_tool` are NOT copied into
           inner `arguments` (only outer `client_session_id` is forwarded).
        2. Progressive `use_tool(start_session, force_new=true)` on a LIVE bound slot
           is denied by `PreToolUse` before reserving any snapshot.
        3. Unparented `force_new` recovery on a `server_rejected` slot with non-allowlisted
           `spawn_reason` (e.g. `"fork"` / `"explicit"`) is denied in `PreToolUse`.
        4. Subagent `sync_state` keeps reserving `checkin` snapshots (`Claude L3`).
        """
        # 1. Codex P1-#2: outer `parent_agent_id` / `spawn_reason` on `use_tool` ignored!
        ws_outer = tmp_path / "ws-outer-lineage"
        ws_outer.mkdir()
        home_outer = self._seed_session_start_prior_process(ws_outer)
        outer_spoof = {
            "session_id": self.SLOT,
            "tool_use_id": f"toolu_outer_spoof_{next(_EVENT_IDS)}",
            "tool_name": "mcp__unitares-governance__use_tool",
            "tool_input": {
                "tool_name": "start_session",
                "parent_agent_id": self.OLD_UUID,
                "spawn_reason": "explicit",
                "arguments": {"force_new": True},
            },
            "tool_response": _wrap_mcp(
                {
                    "success": True,
                    "tool": "start_session",
                    "agent_uuid": self.NEW_UUID,
                    "client_session_id": self.NEW_CSID,
                    "is_new": True,
                }
            ),
        }
        assert _run_hook_cmd(PRE_HOOK, outer_spoof, ws_outer, home=home_outer).returncode == 0
        assert _run_hook_cmd(POST_IDENTITY, outer_spoof, ws_outer, home=home_outer).returncode == 0
        # Must NOT count as `_declared_successor` because server ignores outer parent_agent_id!
        assert _read_cache(home_outer, self.SLOT)["uuid"] == self.OLD_UUID
        assert _read_cache(home_outer, self.SLOT)["prior_process"] is True

        # Putting `parent_agent_id` + `spawn_reason="explicit"` INSIDE `arguments` succeeds!
        inner_valid = {
            **outer_spoof,
            "tool_use_id": f"toolu_inner_valid_{next(_EVENT_IDS)}",
            "tool_input": {
                "tool_name": "start_session",
                "arguments": json.dumps(
                    {
                        "force_new": True,
                        "parent_agent_id": self.OLD_UUID,
                        "spawn_reason": "explicit",
                    }
                ),
            },
        }
        assert _run_hook_cmd(PRE_HOOK, inner_valid, ws_outer, home=home_outer).returncode == 0
        assert _run_hook_cmd(POST_IDENTITY, inner_valid, ws_outer, home=home_outer).returncode == 0
        assert _read_cache(home_outer, self.SLOT)["uuid"] == self.NEW_UUID
        assert _read_cache(home_outer, self.SLOT)["prior_process"] is False

        # 2. Codex P1-#3: live bound slot denies progressive `use_tool` -> `start_session(force_new=true)`
        # before reserving any `session-snapshots` file!
        ws_live = tmp_path / "ws-live-use-tool"
        ws_live.mkdir()
        home_live = self._seed_live_driver(ws_live)
        for prog_args in ({"force_new": True}, json.dumps({"force_new": True})):
            pre_live_dup = _run_hook_cmd(
                PRE_HOOK,
                {
                    "session_id": self.SLOT,
                    "tool_use_id": f"toolu_live_use_dup_{next(_EVENT_IDS)}",
                    "tool_name": "mcp__unitares-governance__use_tool",
                    "tool_input": {"tool_name": "start_session", "arguments": prog_args},
                },
                ws_live,
                home=home_live,
            )
            assert pre_live_dup.returncode == 0
            deny_live = json.loads(pre_live_dup.stdout)["hookSpecificOutput"]
            assert deny_live["permissionDecision"] == "deny"
            assert self.OLD_UUID in deny_live["permissionDecisionReason"]
        assert list((home_live / ".unitares" / "session-snapshots").glob("*.json")) == []

        # 3. Claude L2: `server_rejected` slot under matching live host denies unparented
        # `force_new` with non-allowlisted `spawn_reason` (`"fork"`, `"explicit"`, `"review"`).
        ws_rej = tmp_path / "ws-rej-spawn-reason"
        ws_rej.mkdir()
        home_rej = self._seed_evicted_driver(ws_rej)
        for bad_reason in ("fork", "explicit", "review"):
            pre_bad_reason = _run_hook_cmd(
                PRE_HOOK,
                {
                    "session_id": self.SLOT,
                    "tool_use_id": f"toolu_bad_reason_{bad_reason}_{next(_EVENT_IDS)}",
                    "tool_name": "mcp__unitares-governance__start_session",
                    "tool_input": {"force_new": True, "spawn_reason": bad_reason},
                },
                ws_rej,
                home=home_rej,
            )
            assert pre_bad_reason.returncode == 0
            deny_reason = json.loads(pre_bad_reason.stdout)["hookSpecificOutput"]
            assert deny_reason["permissionDecision"] == "deny"
            assert bad_reason in deny_reason["permissionDecisionReason"]
            assert "parent_agent_id" in deny_reason["permissionDecisionReason"]

        # Child spawn (`"dispatch"`) still passes PreToolUse on `server_rejected` slot
        pre_child_ok = _run_hook_cmd(
            PRE_HOOK,
            {
                "session_id": self.SLOT,
                "tool_use_id": f"toolu_child_dispatch_{next(_EVENT_IDS)}",
                "tool_name": "mcp__unitares-governance__start_session",
                "tool_input": {"force_new": True, "spawn_reason": "dispatch"},
            },
            ws_rej,
            home=home_rej,
        )
        assert pre_child_ok.returncode == 0
        assert pre_child_ok.stdout.strip() == ""

        # 4. Claude L3: subagent `sync_state` still reserves a `checkin` snapshot
        sub_checkin_id = f"toolu_sub_checkin_{next(_EVENT_IDS)}"
        assert (
            _run_hook_cmd(
                PRE_HOOK,
                {
                    "session_id": self.SLOT,
                    "tool_use_id": sub_checkin_id,
                    "agent_id": "subagent-checkin-1",
                    "tool_name": "mcp__unitares-governance__sync_state",
                    "tool_input": {"response_text": "subagent milestone"},
                },
                ws_live,
                home=home_live,
                extra_env={"UNITARES_ORCHESTRATED_SUBAGENT": "1"},
            ).returncode
            == 0
        )
        assert any(
            sub_checkin_id in p.name or p.is_file()
            for p in (home_live / ".unitares" / "session-snapshots").glob("*.json")
        )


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

    def test_large_500kb_healthy_payload_exits_fast_with_buffered_head_read(
        self, tmp_path: Path
    ) -> None:
        home = self._seed_live(tmp_path)
        large_blob = "x" * (500 * 1024)
        payload = json.dumps(
            {
                "session_id": self.SLOT,
                "tool_name": "mcp__unitares-governance__search_shared_memory",
                "tool_input": {"query": "architecture", "client_session_id": self.CSID},
                "tool_response": _wrap_mcp(
                    {
                        "success": True,
                        "tool": "search_shared_memory",
                        "blob": large_blob,
                    }
                ),
            }
        )
        t0 = time.perf_counter()
        res = _run_hook_cmd(POST_STALE, payload, tmp_path, home=home)
        elapsed = time.perf_counter() - t0
        assert res.returncode == 0
        assert elapsed < 1.5, f"expected buffered <1.5s read, got {elapsed:.3f}s"
        assert _read_cache(home, self.SLOT)["prior_process"] is False

        # Claude L6: >1 MiB oversize payload drains remaining stdin cleanly (no EPIPE)
        oversize_payload = json.dumps(
            {
                "session_id": self.SLOT,
                "tool_use_id": "toolu_oversize_1_2mb",
                "tool_name": "mcp__unitares-governance__sync_state",
                "tool_input": {"client_session_id": self.CSID},
                "tool_response": _wrap_mcp(
                    {
                        "resume_failed": True,
                        "error": "stable_session_id_rejected",
                        "reason": "no_such_agent",
                        "padding": "z" * (1_200_000),
                    }
                ),
            }
        )
        res_oversize = _run_hook_cmd(POST_STALE, oversize_payload, tmp_path, home=home)
        assert res_oversize.returncode == 0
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

        res = _run_observed_post_stale(payload, tmp_path, host="claude", home=home)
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
        res_a = _run_observed_post_stale(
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
        res_b = _run_observed_post_stale(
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
            # 5. Canonical get_governance_metrics unbound read (top-level status == "⚪ unbound")
            (
                {
                    "status": "⚪ unbound",
                    "verdict": "No bound session.",
                    "guidance": "Bind before reading metrics.",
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
            # 6. SESSION_ERROR auto-classified error_response + recovery.reason == "resume_failed"
            (
                {
                    "success": False,
                    "error_code": "SESSION_ERROR",
                    "error_category": "auth_error",
                    "error": "No active agent owns this client_session_id.",
                    "recovery": {"reason": "resume_failed"},
                },
                True,
            ),
            # 7. Refusal hint mentioning "database reset" (narrowed outage snippet does NOT block)
            (
                {
                    "success": True,
                    "status": "identity_required",
                    "tool": "sync_state",
                    "refused": True,
                    "rollout_flag": "STRICT_IDENTITY_REQUIRED",
                    "hint": (
                        "The client_session_id on this call names no identity on this server "
                        "(after a server or database reset, call start_session(force_new=true))."
                    ),
                },
                True,
            ),
            # 8. Codex P2-#5: compact `check_working_state` unbound payload (`unbound_reason` omitted!)
            (
                {
                    "success": True,
                    "tool": "check_working_state",
                    "identity_status": "unbound",
                    "state_summary": {"status": "⚪ unbound"},
                    "next_action": {
                        "tool": "start_session",
                        "example": "start_session(force_new=true)",
                        "note": (
                            "No active agent owns this client_session_id. "
                            "get_governance_metrics is read-only; it creates no identity "
                            "and no state for unbound callers."
                        ),
                    },
                },
                True,
            ),
            # 9. Codex P2-#6: exact `resolution.py:1568` `session_resolve_miss` wire shape
            # (NO `caller_sent_session_id` key!)
            (
                {
                    "resume_failed": True,
                    "error": "session_resolve_miss",
                    "session_key": "agent-aaaaaaaa-bbb-cccccccccccccccccccc",
                },
                False,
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

        res = _run_observed_post_stale(payload, tmp_path, host="claude", home=home)
        assert res.returncode == 0
        assert _read_cache(home, self.SLOT)["prior_process"] is True

    @pytest.mark.parametrize(
        "result_wrapped_response",
        [
            {
                "result": {
                    "resume_failed": True,
                    "error": "stable_session_id_rejected",
                    "reason": "no_such_agent",
                }
            },
            {
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(
                                {
                                    "resume_failed": True,
                                    "error": "session_resolve_miss",
                                    "session_key": "agent-aaaaaaaa-bbb-cccccccccccccccccccc",
                                }
                            ),
                        }
                    ]
                }
            },
        ],
    )
    def test_evicts_when_tool_response_wrapped_under_result_key(
        self, tmp_path: Path, result_wrapped_response: dict
    ) -> None:
        """Codex P2-#7: unwrap outer `tool_response.result` envelopes like `post-checkin`."""
        home = self._seed_live(tmp_path)
        res = _run_observed_post_stale(
            {
                "session_id": self.SLOT,
                "tool_name": "mcp__unitares-governance__sync_state",
                "tool_input": {"client_session_id": self.CSID},
                "tool_response": result_wrapped_response,
            },
            tmp_path,
            home=home,
        )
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
        res = _run_observed_post_stale(payload, tmp_path, host="codex", home=home)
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
            # session_resolve_miss where server explicitly reports caller_sent_session_id=False
            {
                "resume_failed": True,
                "error": "session_resolve_miss",
                "caller_sent_session_id": False,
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
            # Codex P1-#3: application payload with `success: True` carrying nested
            # `content`, `structuredContent`, or `result` quoting historical refusals
            # must STOP envelope unwrapping at the application dict!
            {
                "success": True,
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(
                            {
                                "resume_failed": True,
                                "error": "stable_session_id_rejected",
                                "reason": "no_such_agent",
                            }
                        ),
                    }
                ],
            },
            {
                "success": True,
                "structuredContent": {
                    "resume_failed": True,
                    "error": "stable_session_id_rejected",
                    "reason": "no_such_agent",
                },
            },
            {
                "success": True,
                "result": {
                    "resume_failed": True,
                    "error": "stable_session_id_rejected",
                    "reason": "no_such_agent",
                },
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

        res = _run_observed_post_stale(payload, tmp_path, host="claude", home=home)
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
        assert _run_observed_post_stale(event, tmp_path, home=home).returncode == 0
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
        stale_binding.record_call_generation(tmp_path, self.SLOT, "toolu_cas_race")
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
                "tool_use_id": "toolu_cas_race",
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

    def test_malformed_and_deep_kwargs_fail_closed_without_evicting(
        self, tmp_path: Path
    ) -> None:
        home = self._seed_live(tmp_path)
        # Direct unit checks for Codex P1-#2 (2-level cap + cross-layer proof conflict)
        assert stale_binding.flatten_kwargs(
            {"kwargs": {"kwargs": {"client_session_id": self.CSID}}}
        ) == {"client_session_id": self.CSID}
        for conflicted_or_too_deep in (
            {"kwargs": {"kwargs": {"kwargs": {"client_session_id": self.CSID}}}},
            {
                "client_session_id": "agent-stale-outer",
                "kwargs": {"client_session_id": self.CSID},
            },
            {
                "kwargs": {
                    "client_session_id": "agent-stale-l1",
                    "kwargs": {"client_session_id": self.CSID},
                }
            },
            {
                "client_session_id": self.CSID,
                "continuity_token": "v1.tok-outer",
                "kwargs": {"continuity_token": "v1.tok-inner"},
            },
        ):
            with pytest.raises(stale_binding.InvalidCallArgumentsError):
                stale_binding.flatten_kwargs(conflicted_or_too_deep)

        for bad_input in (
            {"client_session_id": self.CSID, "kwargs": "not-json"},
            {"client_session_id": self.CSID, "kwargs": [1, 2, 3]},
            # 3-level nested kwargs exceeds server's 2-level unwrap cap
            {"kwargs": {"kwargs": {"kwargs": {"client_session_id": self.CSID}}}},
            # Conflicting outer vs inner kwargs proof (both orders)
            {
                "client_session_id": self.CSID,
                "kwargs": {"kwargs": {"client_session_id": "agent-foreign-nested"}},
            },
            {
                "client_session_id": "agent-stale-outer",
                "kwargs": {"client_session_id": self.CSID},
            },
            {
                "kwargs": {
                    "client_session_id": "agent-stale-l1",
                    "kwargs": {"client_session_id": self.CSID},
                }
            },
        ):
            res = _run_observed_post_stale(
                {
                    "session_id": self.SLOT,
                    "tool_name": "mcp__unitares-governance__sync_state",
                    "tool_input": bad_input,
                    "tool_response": _wrap_mcp(
                        {
                            "resume_failed": True,
                            "error": "stable_session_id_rejected",
                            "reason": "no_such_agent",
                        }
                    ),
                },
                tmp_path,
                home=home,
            )
            assert res.returncode == 0
            assert _read_cache(home, self.SLOT)["prior_process"] is False

    def test_missing_unrecorded_redelivered_or_expired_observation_fails_closed(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Codex P1-#2 + Claude L4/L8: missing, unrecorded, redelivered, or >3600s
        observations must NEVER evict, and st_mtime pruning never parses JSON."""
        home = self._seed_live(tmp_path)
        monkeypatch.setenv("HOME", str(home))
        refusal = _wrap_mcp(
            {
                "resume_failed": True,
                "error": "stable_session_id_rejected",
                "reason": "no_such_agent",
            }
        )

        # 1. Missing tool_use_id -> fail closed
        assert (
            _run_hook_cmd(
                POST_STALE,
                {
                    "session_id": self.SLOT,
                    "tool_name": "mcp__unitares-governance__sync_state",
                    "tool_input": {"client_session_id": self.CSID},
                    "tool_response": refusal,
                },
                tmp_path,
                home=home,
            ).returncode
            == 0
        )
        assert _read_cache(home, self.SLOT)["prior_process"] is False

        # 2. Unrecorded tool_use_id -> fail closed
        assert (
            _run_hook_cmd(
                POST_STALE,
                {
                    "session_id": self.SLOT,
                    "tool_use_id": "toolu_never_observed",
                    "tool_name": "mcp__unitares-governance__sync_state",
                    "tool_input": {"client_session_id": self.CSID},
                    "tool_response": refusal,
                },
                tmp_path,
                home=home,
            ).returncode
            == 0
        )
        assert _read_cache(home, self.SLOT)["prior_process"] is False

        # 3. Expired (>3600s st_mtime) observation -> fail closed; >900s (<3600s) still valid
        stale_binding.record_call_generation(tmp_path, self.SLOT, "toolu_expired_3601")
        expired_path = stale_binding._call_generation_path(self.SLOT, "toolu_expired_3601")
        old_mtime = time.time() - 3605.0
        os.utime(expired_path, (old_mtime, old_mtime))
        assert (
            _run_hook_cmd(
                POST_STALE,
                {
                    "session_id": self.SLOT,
                    "tool_use_id": "toolu_expired_3601",
                    "tool_name": "mcp__unitares-governance__sync_state",
                    "tool_input": {"client_session_id": self.CSID},
                    "tool_response": refusal,
                },
                tmp_path,
                home=home,
            ).returncode
            == 0
        )
        assert _read_cache(home, self.SLOT)["prior_process"] is False
        assert not expired_path.exists()

        # Pure st_mtime prune removes >3600s files without opening corrupt JSON files
        call_gen_dir = home / ".unitares" / "call-generations"
        corrupt_old = call_gen_dir / "corrupt_old.json"
        corrupt_fresh = call_gen_dir / "corrupt_fresh.json"
        corrupt_old.write_text("{not-valid-json", encoding="utf-8")
        corrupt_fresh.write_text("{not-valid-json", encoding="utf-8")
        os.utime(corrupt_old, (old_mtime, old_mtime))
        assert stale_binding._prune_call_generations() >= 1
        assert not corrupt_old.exists()
        assert corrupt_fresh.exists()
        corrupt_fresh.unlink()

        # 20-minute-old (1200s < 3600s) consult call observation succeeds once, then
        # redelivery of the same tool_use_id after same-(uuid, csid) rebind fails closed!
        stale_binding.record_call_generation(tmp_path, self.SLOT, "toolu_consult_20m")
        twenty_min_ago = time.time() - 1200.0
        os.utime(
            stale_binding._call_generation_path(self.SLOT, "toolu_consult_20m"),
            (twenty_min_ago, twenty_min_ago),
        )
        evict_payload = {
            "session_id": self.SLOT,
            "tool_use_id": "toolu_consult_20m",
            "tool_name": "mcp__unitares-governance__consult",
            "tool_input": {"client_session_id": self.CSID},
            "tool_response": refusal,
        }
        assert _run_hook_cmd(POST_STALE, evict_payload, tmp_path, home=home).returncode == 0
        assert _read_cache(home, self.SLOT)["prior_process"] is True

        # Rebind the exact same (UUID, CSID)
        rebind_ev = {
            "session_id": self.SLOT,
            "tool_use_id": "toolu_rebind_after_20m",
            "tool_name": "mcp__unitares-governance__identity",
            "tool_input": {
                "agent_uuid": self.UUID,
                "continuity_token": "v1.rebind-proof",
                "resume": True,
            },
            "tool_response": _wrap_mcp(
                {
                    "success": True,
                    "uuid": self.UUID,
                    "client_session_id": self.CSID,
                    "identity_status": "resumed",
                    "session_resolution_source": "continuity_token",
                    "identity_assurance": {"caller_proven": True, "tier": "strong"},
                }
            ),
        }
        assert _run_hook_cmd(PRE_HOOK, rebind_ev, tmp_path, home=home).returncode == 0
        assert _run_hook_cmd(POST_IDENTITY, rebind_ev, tmp_path, home=home).returncode == 0
        assert _read_cache(home, self.SLOT)["prior_process"] is False

        # Redelivered `toolu_consult_20m` refusal fails closed (observation consumed!)
        assert _run_hook_cmd(POST_STALE, evict_payload, tmp_path, home=home).returncode == 0
        assert _read_cache(home, self.SLOT)["prior_process"] is False

    @pytest.mark.parametrize("checkin_first", [True, False])
    def test_refused_checkin_does_not_ack_milestone_and_commutes_with_eviction_in_either_order(
        self, tmp_path: Path, checkin_first: bool
    ) -> None:
        """Codex P1-#1 + Claude L3: `{"success": True, "refused": True, ...}` on
        `sync_state` must NOT stamp `last_checkin_ts` or reset milestones in
        `post-checkin`, and `post-checkin` + `post-stale-binding` commute in any order.
        Also verifies a concurrent healthy `last_checkin_ts` stamp does not block eviction."""
        home = self._seed_live(tmp_path)
        env = _hook_env(tmp_path, home)

        # Seed initial last_checkin_ts=1700000000 and 2 pending edits
        subprocess.run(
            [
                sys.executable,
                str(SESSION_CACHE),
                "set",
                "session",
                "--workspace",
                str(tmp_path),
                "--slot",
                self.SLOT,
                "--merge",
                "--json",
                json.dumps(
                    {
                        "uuid": self.UUID,
                        "client_session_id": self.CSID,
                        "last_checkin_ts": 1_700_000_000,
                    }
                ),
            ],
            env=env,
            check=True,
            capture_output=True,
        )
        for idx in range(2):
            subprocess.run(
                [
                    sys.executable,
                    str(SESSION_CACHE),
                    "bump-edit",
                    "--workspace",
                    str(tmp_path),
                    "--slot",
                    self.SLOT,
                    "--file-path",
                    f"src/f{idx}.py",
                ],
                env=env,
                check=True,
                capture_output=True,
            )

        # Start an unrelated read call BEFORE a healthy check-in stamps last_checkin_ts
        read_call = {
            "session_id": self.SLOT,
            "tool_use_id": "toolu_inflight_across_stamp",
            "tool_name": "mcp__unitares-governance__search_shared_memory",
            "tool_input": {"query": "commute"},
        }
        pre_read = _run_hook_cmd(PRE_HOOK, read_call, tmp_path, home=home)
        read_in = json.loads(pre_read.stdout)["hookSpecificOutput"]["updatedInput"]

        # Simulate a non-identity metadata update (last_checkin_ts) landing while read_call is in flight
        subprocess.run(
            [
                sys.executable,
                str(SESSION_CACHE),
                "set",
                "session",
                "--workspace",
                str(tmp_path),
                "--slot",
                self.SLOT,
                "--merge",
                "--stamp",
                "--json",
                json.dumps(
                    {
                        "uuid": self.UUID,
                        "client_session_id": self.CSID,
                        "last_checkin_ts": 1_700_000_050,
                    }
                ),
            ],
            env=env,
            check=True,
            capture_output=True,
        )

        # Now run a STRICT_IDENTITY_REQUIRED refused sync_state through BOTH hooks in either order
        sync_pre_ev = {
            "session_id": self.SLOT,
            "tool_use_id": "toolu_refused_sync",
            "tool_name": "mcp__unitares-governance__sync_state",
            "tool_input": {"response_text": "milestone"},
        }
        pre_sync = _run_hook_cmd(PRE_HOOK, sync_pre_ev, tmp_path, home=home)
        sync_in = json.loads(pre_sync.stdout)["hookSpecificOutput"]["updatedInput"]
        sync_post_ev = {
            **sync_pre_ev,
            "tool_input": sync_in,
            "tool_response": _wrap_mcp(
                {
                    "success": True,
                    "status": "identity_required",
                    "tool": "sync_state",
                    "refused": True,
                    "rollout_flag": "STRICT_IDENTITY_REQUIRED",
                    "hint": (
                        "The client_session_id on this call names no identity on this server "
                        "(never minted here, or its binding expired), so repeating it cannot help."
                    ),
                }
            ),
        }
        hooks = (POST_CHECKIN, POST_STALE) if checkin_first else (POST_STALE, POST_CHECKIN)
        for hk in hooks:
            assert _run_hook_cmd(hk, sync_post_ev, tmp_path, home=home).returncode == 0

        after_sync = _read_cache(home, self.SLOT)
        assert after_sync["prior_process"] is True
        assert after_sync["prior_process_reason"] == "server_rejected"
        assert after_sync["last_checkin_ts"] == 1_700_000_050

        ms_out = subprocess.run(
            [
                sys.executable,
                str(SESSION_CACHE),
                "get",
                "milestone",
                "--workspace",
                str(tmp_path),
                "--slot",
                self.SLOT,
            ],
            env=env,
            check=True,
            capture_output=True,
            text=True,
        )
        assert json.loads(ms_out.stdout)["edit_count"] == 2

        # Also verify identity-only digest allowed `read_call` to evict if it had arrived first
        ws2 = tmp_path / "ws2"
        ws2.mkdir()
        home2 = self._seed_live(ws2)
        env2 = _hook_env(ws2, home2)
        pre_r2 = _run_hook_cmd(PRE_HOOK, read_call, ws2, home=home2)
        in_r2 = json.loads(pre_r2.stdout)["hookSpecificOutput"]["updatedInput"]
        subprocess.run(
            [
                sys.executable,
                str(SESSION_CACHE),
                "set",
                "session",
                "--workspace",
                str(ws2),
                "--slot",
                self.SLOT,
                "--merge",
                "--stamp",
                "--json",
                json.dumps(
                    {
                        "uuid": self.UUID,
                        "client_session_id": self.CSID,
                        "last_checkin_ts": 1_800_000_000,
                    }
                ),
            ],
            env=env2,
            check=True,
            capture_output=True,
        )
        assert (
            _run_hook_cmd(
                POST_STALE,
                {
                    **read_call,
                    "tool_input": in_r2 or read_in,
                    "tool_response": _wrap_mcp(
                        {
                            "resume_failed": True,
                            "error": "stable_session_id_rejected",
                            "reason": "no_such_agent",
                        }
                    ),
                },
                ws2,
                home=home2,
            ).returncode
            == 0
        )
        assert _read_cache(home2, self.SLOT)["prior_process"] is True

    def test_concurrent_inflight_refusal_cannot_undo_intervening_same_uuid_same_csid_rebind(
        self, tmp_path: Path
    ) -> None:
        """Codex P2-#4: two parallel calls start at G0; Call 1 evicts, Call 3 rebinds
        the SAME (uuid, csid), then slow Call 2 arrives late with a dead-binding refusal."""
        home = self._seed_live(tmp_path)

        call_1 = {
            "session_id": self.SLOT,
            "tool_use_id": "toolu_parallel_1",
            "tool_name": "mcp__unitares-governance__search_shared_memory",
            "tool_input": {"query": "first"},
        }
        call_2 = {
            "session_id": self.SLOT,
            "tool_use_id": "toolu_parallel_2",
            "tool_name": "mcp__unitares-governance__get_governance_metrics",
            "tool_input": {},
        }
        # Both Call 1 and Call 2 start in parallel before any eviction
        pre_1 = _run_hook_cmd(PRE_HOOK, call_1, tmp_path, home=home)
        pre_2 = _run_hook_cmd(PRE_HOOK, call_2, tmp_path, home=home)
        in_1 = json.loads(pre_1.stdout)["hookSpecificOutput"]["updatedInput"]
        in_2 = json.loads(pre_2.stdout)["hookSpecificOutput"]["updatedInput"]
        assert in_1["client_session_id"] == self.CSID
        assert in_2["client_session_id"] == self.CSID

        # Call 1 fails first and evicts (UUID, CSID)
        post_1 = _run_hook_cmd(
            POST_STALE,
            {
                **call_1,
                "tool_input": in_1,
                "tool_response": _wrap_mcp(
                    {
                        "resume_failed": True,
                        "error": "stable_session_id_rejected",
                        "reason": "no_such_agent",
                    }
                ),
            },
            tmp_path,
            home=home,
        )
        assert post_1.returncode == 0
        assert _read_cache(home, self.SLOT)["prior_process"] is True

        # Call 3 rebinds the EXACT SAME (UUID, CSID) back to prior_process=False
        call_3_rebind = {
            "session_id": self.SLOT,
            "tool_use_id": "toolu_rebind_between",
            "tool_name": "mcp__unitares-governance__identity",
            "tool_input": {
                "agent_uuid": self.UUID,
                "continuity_token": "v1.rebind-proof",
                "resume": True,
            },
            "tool_response": _wrap_mcp(
                {
                    "success": True,
                    "uuid": self.UUID,
                    "client_session_id": self.CSID,
                    "identity_status": "resumed",
                    "session_resolution_source": "continuity_token",
                    "identity_assurance": {"caller_proven": True, "tier": "strong"},
                }
            ),
        }
        assert _run_hook_cmd(PRE_HOOK, call_3_rebind, tmp_path, home=home).returncode == 0
        assert _run_hook_cmd(POST_IDENTITY, call_3_rebind, tmp_path, home=home).returncode == 0
        assert _read_cache(home, self.SLOT)["prior_process"] is False

        # Now slow Call 2 arrives with its old pre-rebind refusal for the SAME (UUID, CSID)
        post_2_late = _run_hook_cmd(
            POST_STALE,
            {
                **call_2,
                "tool_input": in_2,
                "tool_response": _wrap_mcp(
                    {
                        "resume_failed": True,
                        "error": "stable_session_id_rejected",
                        "reason": "no_such_agent",
                    }
                ),
            },
            tmp_path,
            home=home,
        )
        assert post_2_late.returncode == 0
        after_late = _read_cache(home, self.SLOT)
        assert after_late["uuid"] == self.UUID
        assert after_late["client_session_id"] == self.CSID
        assert after_late["prior_process"] is False
        for ev_id in ("toolu_parallel_1", "toolu_parallel_2"):
            digest = stale_binding._call_generation_digest(self.SLOT, ev_id)
            assert not (home / ".unitares" / "call-generations" / f"{digest}.json").exists()

    def test_binding_incarnation_survives_slot_clear_and_rebind_same_uuid_csid(
        self, tmp_path: Path
    ) -> None:
        """Codex P2-#5: clearing `session-<slot>.json` and rebinding the exact same
        `(uuid, csid)` mints a fresh `binding_incarnation`, preventing a pre-clear
        in-flight refusal from evicting the rebound session."""
        home = self._seed_live(tmp_path)
        env = _hook_env(tmp_path, home)
        incarnation_before = _read_cache(home, self.SLOT)["binding_incarnation"]
        assert len(incarnation_before) == 16

        inflight = {
            "session_id": self.SLOT,
            "tool_use_id": "toolu_before_clear",
            "tool_name": "mcp__unitares-governance__get_governance_metrics",
            "tool_input": {},
        }
        pre_res = _run_hook_cmd(PRE_HOOK, inflight, tmp_path, home=home)
        injected = json.loads(pre_res.stdout)["hookSpecificOutput"]["updatedInput"]
        assert injected["client_session_id"] == self.CSID

        # Clear the slot cache completely (`rebind_seq` / `eviction_seq` lost on disk!)
        subprocess.run(
            [
                sys.executable,
                str(SESSION_CACHE),
                "clear",
                "session",
                "--workspace",
                str(tmp_path),
                "--slot",
                self.SLOT,
            ],
            env=env,
            check=True,
            capture_output=True,
        )
        assert _read_cache(home, self.SLOT) == {}

        # Rebind the EXACT SAME (UUID, CSID) into the cleared slot
        rebind_after_clear = {
            "session_id": self.SLOT,
            "tool_use_id": "toolu_rebind_after_clear",
            "tool_name": "mcp__unitares-governance__identity",
            "tool_input": {
                "agent_uuid": self.UUID,
                "continuity_token": "v1.rebind-proof",
                "resume": True,
            },
            "tool_response": _wrap_mcp(
                {
                    "success": True,
                    "uuid": self.UUID,
                    "client_session_id": self.CSID,
                    "identity_status": "resumed",
                    "session_resolution_source": "continuity_token",
                    "identity_assurance": {"caller_proven": True, "tier": "strong"},
                }
            ),
        }
        assert _run_hook_cmd(PRE_HOOK, rebind_after_clear, tmp_path, home=home).returncode == 0
        assert _run_hook_cmd(POST_IDENTITY, rebind_after_clear, tmp_path, home=home).returncode == 0
        incarnation_after = _read_cache(home, self.SLOT)["binding_incarnation"]
        assert len(incarnation_after) == 16
        assert incarnation_after != incarnation_before

        # Late pre-clear refusal arrives -> must NOT evict the freshly rebound slot!
        late_post = _run_hook_cmd(
            POST_STALE,
            {
                **inflight,
                "tool_input": injected,
                "tool_response": _wrap_mcp(
                    {
                        "resume_failed": True,
                        "error": "stable_session_id_rejected",
                        "reason": "no_such_agent",
                    }
                ),
            },
            tmp_path,
            home=home,
        )
        assert late_post.returncode == 0
        rebound_cache = _read_cache(home, self.SLOT)
        assert rebound_cache.get("prior_process") is not True
        assert rebound_cache.get("prior_process_reason", "") == ""
        assert rebound_cache["binding_incarnation"] == incarnation_after

    def test_slot_keyed_observations_isolate_reused_event_ids_and_tolerate_bad_seq_ints(
        self, tmp_path: Path
    ) -> None:
        """Codex P2-#8 + Claude L2/L4: reused `event_id` across two slots never
        overwrites or unlinks the other slot's observation, and malformed cache
        seq integers never crash hooks."""
        home = self._seed_live(tmp_path, slot="slot-alpha")
        assert (
            _mint_via_hooks(
                tmp_path,
                slot="slot-beta",
                uuid="bbbbbbbb-cccc-4ddd-8eee-ffffffffffff",
                csid="agent-bbbbbbbb-ccc-dddddddddddddddddddd",
                home=home,
            ).returncode
            == 0
        )

        # Corrupt rebind_seq / eviction_seq in slot-beta to verify _safe_int resilience
        beta_corrupt = _read_cache(home, "slot-beta")
        beta_corrupt["rebind_seq"] = "not-an-int"
        beta_corrupt["eviction_seq"] = "also-bad"
        replace_session_cache(
            _slot_cache_path(tmp_path, "slot-beta"),
            beta_corrupt,
            home_path=_slot_cache_path(home, "slot-beta"),
        )

        shared_id = "call_reused_event_1"
        pre_alpha = _run_hook_cmd(
            PRE_HOOK,
            {
                "session_id": "slot-alpha",
                "tool_use_id": shared_id,
                "tool_name": "mcp__unitares-governance__sync_state",
                "tool_input": {"response_text": "alpha"},
            },
            tmp_path,
            home=home,
        )
        pre_beta = _run_hook_cmd(
            PRE_HOOK,
            {
                "session_id": "slot-beta",
                "tool_use_id": shared_id,
                "tool_name": "mcp__unitares-governance__sync_state",
                "tool_input": {"response_text": "beta"},
            },
            tmp_path,
            home=home,
        )
        in_alpha = json.loads(pre_alpha.stdout)["hookSpecificOutput"]["updatedInput"]
        in_beta = json.loads(pre_beta.stdout)["hookSpecificOutput"]["updatedInput"]

        refusal = _wrap_mcp(
            {
                "resume_failed": True,
                "error": "stable_session_id_rejected",
                "reason": "no_such_agent",
            }
        )
        # Consuming slot-alpha's observation must NOT unlink slot-beta's observation!
        assert (
            _run_hook_cmd(
                POST_STALE,
                {
                    "session_id": "slot-alpha",
                    "tool_use_id": shared_id,
                    "tool_name": "mcp__unitares-governance__sync_state",
                    "tool_input": in_alpha,
                    "tool_response": refusal,
                },
                tmp_path,
                home=home,
            ).returncode
            == 0
        )
        assert _read_cache(home, "slot-alpha")["prior_process"] is True

        assert (
            _run_hook_cmd(
                POST_STALE,
                {
                    "session_id": "slot-beta",
                    "tool_use_id": shared_id,
                    "tool_name": "mcp__unitares-governance__sync_state",
                    "tool_input": in_beta,
                    "tool_response": refusal,
                },
                tmp_path,
                home=home,
            ).returncode
            == 0
        )
        beta_after = _read_cache(home, "slot-beta")
        assert beta_after["prior_process"] is True
        assert beta_after["eviction_seq"] == 1

    def test_stale_binding_works_without_fcntl_or_identity_sidecar(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Codex P1-#1 + Claude M2/Nits: importing `stale_binding` never mutates
        `sys.path` or imports `identity_sidecar`/`fcntl`, and `evict_if_stale`
        succeeds under Windows `msvcrt` locking when `fcntl` is unavailable."""
        import importlib
        import types
        import _session_cache_io

        fake_msvcrt = types.SimpleNamespace(
            LK_NBLCK=1,
            LK_UNLCK=0,
            locking=lambda fd, mode, nbytes: None,
        )
        monkeypatch.setitem(sys.modules, "fcntl", None)
        monkeypatch.setitem(sys.modules, "msvcrt", fake_msvcrt)
        monkeypatch.delitem(sys.modules, "identity_sidecar", raising=False)
        before_sys_path = list(sys.path)
        reloaded = importlib.reload(stale_binding)
        assert list(sys.path) == before_sys_path
        assert "identity_sidecar" not in sys.modules
        assert reloaded.flatten_kwargs(
            {"kwargs": {"kwargs": {"spawn_reason": "dispatch"}}}
        ) == {"spawn_reason": "dispatch"}
        target, merged = reloaded.unwrap_use_tool_arguments(
            {
                "tool_name": "Bind_Session",
                "client_session_id": "agent-win-1",
                "parent_agent_id": "ignored-outer-parent",
                "arguments": {"kwargs": {"resume": True}},
            }
        )
        assert target == "bind_session"
        assert merged == {"resume": True, "client_session_id": "agent-win-1"}

        # Exercise `record_call_generation(..., session_record=...)` (zero disk re-read!)
        # + `evict_if_stale` under simulated Windows (`os.name == "nt"`, `fcntl=None`).
        home = self._seed_live(tmp_path)
        monkeypatch.setenv("HOME", str(home))
        session_rec = _read_cache(home, self.SLOT)
        monkeypatch.setattr(
            reloaded,
            "load_authoritative_session_for_hook",
            lambda *_a, **_kw: (_ for _ in ()).throw(AssertionError("must not re-read disk")),
        )
        assert reloaded.record_call_generation(
            tmp_path,
            self.SLOT,
            "toolu_win_evict",
            used_cached_csid=True,
            session_record=session_rec,
        )
        monkeypatch.undo()

        # Re-apply Windows lock seam (`_session_cache_io.os.name == "nt"` without
        # mutating global `os.name` so `Path.home()` stays PosixPath on macOS)
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setitem(sys.modules, "fcntl", None)
        monkeypatch.setitem(sys.modules, "msvcrt", fake_msvcrt)
        monkeypatch.setattr(
            _session_cache_io,
            "os",
            types.SimpleNamespace(**{**os.__dict__, "name": "nt"}),
        )
        win_raw = json.dumps(
            {
                "session_id": self.SLOT,
                "tool_use_id": "toolu_win_evict",
                "tool_name": "mcp__unitares-governance__sync_state",
                "tool_input": {},
                "tool_response": _wrap_mcp(
                    {
                        "resume_failed": True,
                        "error": "stable_session_id_rejected",
                        "reason": "no_such_agent",
                    }
                ),
            }
        )
        assert reloaded.evict_if_stale(tmp_path, win_raw, host="claude") == "marked_prior_process"
        assert _read_cache(home, self.SLOT)["prior_process"] is True

        # Codex P2-#5: `caller_sent_session_id: False` ALWAYS vetoes eviction before
        # every terminal branch, even on `stable_session_id_rejected` with `used_cached_csid=True`!
        ws_veto = tmp_path / "ws-veto"
        ws_veto.mkdir()
        home_veto = self._seed_live(ws_veto)
        pre_veto = _run_hook_cmd(
            PRE_HOOK,
            {
                "session_id": self.SLOT,
                "tool_use_id": "toolu_caller_sent_false_veto",
                "tool_name": "mcp__unitares-governance__sync_state",
                "tool_input": {"response_text": "veto check"},
            },
            ws_veto,
            home=home_veto,
        )
        assert pre_veto.returncode == 0
        post_veto = _run_hook_cmd(
            POST_STALE,
            {
                "session_id": self.SLOT,
                "tool_use_id": "toolu_caller_sent_false_veto",
                "tool_name": "mcp__unitares-governance__sync_state",
                "tool_input": {},
                "tool_response": _wrap_mcp(
                    {
                        "resume_failed": True,
                        "error": "stable_session_id_rejected",
                        "reason": "no_such_agent",
                        "caller_sent_session_id": False,
                    }
                ),
            },
            ws_veto,
            home=home_veto,
        )
        assert post_veto.returncode == 0
        assert _read_cache(home_veto, self.SLOT)["prior_process"] is False

    @pytest.mark.parametrize("identity_first", [True, False])
    @pytest.mark.parametrize(
        "tool_name,tool_input,refusal_body",
        [
            (
                "mcp__unitares-governance__identity",
                {"client_session_id": CSID, "resume": True},
                {
                    "success": False,
                    "error_code": "SESSION_ERROR",
                    "error_category": "auth_error",
                    "error": "No active agent owns this client_session_id.",
                    "recovery": {"reason": "resume_failed"},
                },
            ),
            (
                "mcp__unitares-governance__bind_session",
                {"agent_uuid": UUID, "client_session_id": CSID},
                {
                    "resume_failed": True,
                    "error": "stable_session_id_rejected",
                    "reason": "no_such_agent",
                    "message": "No active agent owns this client_session_id.",
                },
            ),
        ],
    )
    def test_refused_identity_and_bind_session_preserve_observation_and_evict_in_both_orders(
        self,
        tmp_path: Path,
        identity_first: bool,
        tool_name: str,
        tool_input: dict,
        refusal_body: dict,
    ) -> None:
        """Claude M1 + Codex P1-#1: skipped/refused `identity` and `bind_session`
        calls in `post-identity` must NEVER delete the pre-call observation, so
        `post-stale-binding` evicts in BOTH hook execution orders."""
        home = self._seed_live(tmp_path)
        event = {
            "session_id": self.SLOT,
            "tool_use_id": f"toolu_refused_id_{next(_EVENT_IDS)}",
            "tool_name": tool_name,
            "tool_input": tool_input,
            "tool_response": _wrap_mcp(refusal_body),
        }
        assert _run_hook_cmd(PRE_HOOK, event, tmp_path, home=home).returncode == 0
        post_hooks = (POST_IDENTITY, POST_STALE) if identity_first else (POST_STALE, POST_IDENTITY)
        for hk in post_hooks:
            assert _run_hook_cmd(hk, event, tmp_path, home=home).returncode == 0

        after = _read_cache(home, self.SLOT)
        assert after["prior_process"] is True
        assert after["prior_process_reason"] == "server_rejected"
        assert after["rejected_binding"] == f"{self.UUID}:{self.CSID}"

    def test_pre_injected_csid_evicts_when_post_receives_unrewritten_input_and_mixed_case_filter(
        self, tmp_path: Path
    ) -> None:
        """Claude L4 + L5: when `PreToolUse` injects `cached_csid` via `updatedInput`
        and the host delivers the original un-rewritten `{}` `tool_input` to
        `PostToolUse` alongside an uppercase/mixed-case refusal (no `session_key`),
        `used_cached_csid` + `shopt -s nocasematch` still evict cleanly."""
        home = self._seed_live(tmp_path)
        orig_input = {"response_text": "milestone without explicit csid"}
        pre_ev = {
            "session_id": self.SLOT,
            "tool_use_id": "toolu_unrewritten_post",
            "tool_name": "mcp__unitares-governance__sync_state",
            "tool_input": orig_input,
        }
        pre_res = _run_hook_cmd(PRE_HOOK, pre_ev, tmp_path, home=home)
        assert pre_res.returncode == 0
        assert (
            json.loads(pre_res.stdout)["hookSpecificOutput"]["updatedInput"]["client_session_id"]
            == self.CSID
        )

        # PostToolUse receives the ORIGINAL un-rewritten `orig_input` (no client_session_id!)
        # and an uppercase refusal string to exercise `shopt -s nocasematch` in bash.
        post_ev = {
            **pre_ev,
            "tool_input": orig_input,
            "tool_response": _wrap_mcp(
                {
                    "resume_failed": True,
                    "error": "STABLE_SESSION_ID_REJECTED",
                    "reason": "NO_SUCH_AGENT",
                    "message": "NO ACTIVE AGENT OWNS THIS CLIENT_SESSION_ID.",
                }
            ),
        }
        assert _run_hook_cmd(POST_STALE, post_ev, tmp_path, home=home).returncode == 0
        after = _read_cache(home, self.SLOT)
        assert after["prior_process"] is True
        assert after["prior_process_reason"] == "server_rejected"

        # Contrast: an un-injected unknown governance tool with `{}` input and no
        # echoed `session_key` has `used_cached_csid == False` and does NOT evict.
        ws_uninj = tmp_path / "ws-uninjected"
        ws_uninj.mkdir()
        home_uninj = self._seed_live(ws_uninj)
        uninj_ev = {
            "session_id": self.SLOT,
            "tool_use_id": "toolu_unknown_not_injected",
            "tool_name": "mcp__unitares-governance__cleanup_stale_locks",
            "tool_input": {},
            "tool_response": _wrap_mcp(
                {
                    "resume_failed": True,
                    "error": "stable_session_id_rejected",
                    "reason": "no_such_agent",
                }
            ),
        }
        pre_uninj = _run_hook_cmd(PRE_HOOK, uninj_ev, ws_uninj, home=home_uninj)
        assert pre_uninj.returncode == 0
        assert pre_uninj.stdout.strip() == ""
        assert _run_hook_cmd(POST_STALE, uninj_ev, ws_uninj, home=home_uninj).returncode == 0
        assert _read_cache(home_uninj, self.SLOT)["prior_process"] is False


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
            "mcp__unitares__sync_state",
        ),
    }
    # Claude's plugin-scoped names are host-specific: Codex must not trust them.
    host_foreign_servers = {
        "claude": (),
        "codex": (
            "plugin_unitares-governance_unitares-governance",
            "plugin_unitares-governance_unitares",
        ),
    }
    foreign_tools = (
        "mcp__other-server__agent",
        "mcp__other-server__config",
        "mcp__other-server__observe",
        "mcp__plugin_unitares-governance_unitares-shadow__sync_state",
        "mcp__unitares_shadow__sync_state",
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
        for foreign in foreign_tools + tuple(
            f"mcp__{server}__sync_state" for server in host_foreign_servers[host]
        ):
            assert not any(re.fullmatch(m, foreign) for m in matchers), (rel_path, foreign)

        post_id_matchers = [
            group["matcher"]
            for group in groups
            for handler in group["hooks"]
            if f"post-identity --host {host}" in handler["command"]
        ]
        for alias in sorted(governance_server_aliases(host)):
            assert any(
                re.fullmatch(m, f"mcp__{alias}__use_tool")
                for m in post_id_matchers
            ), f"{rel_path} post-identity matcher must include {alias} use_tool"
        for foreign_use_tool in (
            "mcp__other-server__use_tool",
            "mcp__evil-unitares-governance__use_tool",
            "mcp__plugin_unitares-governance_unitares-shadow__use_tool",
            "mcp__unitares_shadow__use_tool",
            *(f"mcp__{server}__use_tool" for server in host_foreign_servers[host]),
        ):
            assert not any(
                re.fullmatch(m, foreign_use_tool)
                for m in post_id_matchers
            ), f"{rel_path} post-identity must not match {foreign_use_tool}"

        # Every governance alias + full-surface tool matched by post-stale-binding
        # MUST also match pre-governance-call so fail-closed observations are recorded!
        pre_matchers = [
            group["matcher"]
            for group in manifest["hooks"]["PreToolUse"]
            for handler in group["hooks"]
            if f"pre-governance-call --host {host}" in handler["command"]
        ]
        for alias in sorted(governance_server_aliases(host)):
            for sample_suffix in ("sync_state", "use_tool", "cleanup_stale_locks"):
                candidate = f"mcp__{alias}__{sample_suffix}"
                assert any(re.fullmatch(m, candidate) for m in matchers), (rel_path, candidate)
                assert any(re.fullmatch(m, candidate) for m in pre_matchers), (rel_path, candidate)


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


def test_gateway_key_presence_proofless_identity_result_envelope_and_uppercase_alias(
    tmp_path: Path,
) -> None:
    # 1. `claude_ai_UNITARES` uppercase alias matches Claude manifest entries and post-identity is synchronous.
    claude_manifest = json.loads((PLUGIN_ROOT / "hooks" / "claude-hooks.json").read_text(encoding="utf-8"))
    for event_key, expected_cmd in (
        ("PreToolUse", "pre-governance-call --host claude"),
        ("PostToolUse", "post-identity --host claude"),
        ("PostToolUse", "post-stale-binding --host claude"),
    ):
        matched = [
            (grp["matcher"], h)
            for grp in claude_manifest["hooks"][event_key]
            for h in grp["hooks"]
            if expected_cmd in h["command"]
        ]
        assert matched
        assert any(re.fullmatch(m, "mcp__claude_ai_UNITARES__use_tool") for m, _ in matched)
        if expected_cmd == "post-identity --host claude":
            assert all(h.get("async") is False and h.get("timeout") == 5 for _, h in matched)

    # 2. Explicit empty nested `client_session_id: ""` is NOT overwritten by outer `client_session_id`.
    target, merged = stale_binding.unwrap_use_tool_arguments(
        {
            "tool_name": "sync_state",
            "client_session_id": "agent-outer-000",
            "arguments": {"client_session_id": "", "response_text": "hi"},
        }
    )
    assert target == "sync_state"
    assert merged["client_session_id"] == ""

    # 3. Unbound slot skips writing call-generations files; bound live slot denies proofless `use_tool(identity)`.
    home = tmp_path / "home"
    slot = "slot-final-checks"
    unbound_pre = _run_hook_cmd(
        PRE_HOOK,
        {
            "session_id": slot,
            "tool_use_id": "toolu_unbound_no_obs",
            "tool_name": "mcp__unitares-governance__check_working_state",
            "tool_input": {},
        },
        tmp_path,
        home=home,
    )
    assert unbound_pre.returncode == 0
    assert not (home / ".unitares" / "call-generations").exists()

    live_uuid = "99999999-9999-4999-8999-999999999999"
    live_csid = "agent-99999999-999-zzzzzzzzzzzzzzzzzzzz"
    # Mint via `tool_response.result.content` wrapper to verify `post-identity` unwraps `result.content`!
    mint_ev = {
        "session_id": slot,
        "tool_use_id": "toolu_result_mint",
        "tool_name": "mcp__claude_ai_UNITARES__start_session",
        "tool_input": {"force_new": True},
        "tool_response": {
            "result": {
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(
                            {
                                "success": True,
                                "agent_uuid": live_uuid,
                                "client_session_id": live_csid,
                                "is_new": True,
                            }
                        ),
                    }
                ]
            }
        },
    }
    assert _run_hook_cmd(PRE_HOOK, mint_ev, tmp_path, home=home).returncode == 0
    assert _run_hook_cmd(POST_IDENTITY, mint_ev, tmp_path, home=home).returncode == 0
    assert _read_cache(home, slot)["client_session_id"] == live_csid

    proofless_id = _run_hook_cmd(
        PRE_HOOK,
        {
            "session_id": slot,
            "tool_use_id": "toolu_proofless_use_id",
            "tool_name": "mcp__unitares-governance__use_tool",
            "tool_input": {"tool_name": "identity", "arguments": {}},
        },
        tmp_path,
        home=home,
    )
    assert proofless_id.returncode == 0
    assert proofless_id.stdout.strip() == ""
    assert not list((home / ".unitares").glob("snapshot-*toolu_proofless_use_id*"))

