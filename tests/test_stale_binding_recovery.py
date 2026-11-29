"""Tests for stale-binding self-eviction and live successor mint recovery.

Covers:
1. ``hooks/post-identity`` accepting valid declared successor mints on live
   (``prior_process: False``) slot caches while rejecting server-cleared /
   coincidental-rejected lineage claims and unparented subagent mints.
2. ``scripts/stale_binding.py`` and ``hooks/post-stale-binding`` atomically
   marking server-rejected bindings ``prior_process: True`` across
   ``stable_session_id_rejected`` and ``session_resolve_miss`` /
   ``unbound_call_refusal`` shapes while ignoring transient errors, foreign
   ``client_session_id`` calls, non-governance tools, and healthy responses.
3. End-to-end recovery chain: live cache -> dead-binding rejection ->
   ``post-stale-binding`` marks ``prior_process: True`` ->
   ``pre-governance-call`` stops injecting dead ``client_session_id`` and
   allows ``start_session(force_new=true)`` -> ``post-identity`` writes the
   new live binding.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PLUGIN_ROOT / "scripts"))

import stale_binding  # noqa: E402
from _session_cache_io import home_session_mirror_is_valid  # noqa: E402
from _session_lookup import load_usable_session_for_hook  # noqa: E402

PRE_HOOK = PLUGIN_ROOT / "hooks" / "pre-governance-call"
POST_IDENTITY = PLUGIN_ROOT / "hooks" / "post-identity"
POST_STALE = PLUGIN_ROOT / "hooks" / "post-stale-binding"

_EVENT_IDS = itertools.count(1)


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
) -> subprocess.CompletedProcess[str]:
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    return subprocess.run(
        [str(hook_path), "--host", host],
        input=raw,
        text=True,
        capture_output=True,
        timeout=10,
        cwd=str(workspace),
        env=_hook_env(workspace, home),
        check=False,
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
            "lineage_state": "provisional" if (tool_input or {}).get("parent_agent_id") else "no_lineage_declared",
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
# 1. post-identity: live declared successor mints vs rejected/unparented mints
# ---------------------------------------------------------------------------


class TestPostIdentityLiveSuccessorMints:
    SLOT = "live-successor-slot"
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

    @pytest.mark.parametrize(
        "spawn_reason",
        ["compaction", "explicit", "dispatch", "dialectic_reviewer"],
    )
    def test_live_slot_accepts_valid_declared_successor_mint(
        self, tmp_path: Path, spawn_reason: str
    ) -> None:
        home = self._seed_live_driver(tmp_path)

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
            extra_summary={"lineage_state": "provisional"},
            home=home,
        )
        assert res.returncode == 0

        for root in (home, tmp_path):
            cache = _read_cache(root, self.SLOT)
            assert cache["uuid"] == self.NEW_UUID
            assert cache["client_session_id"] == self.NEW_CSID
            assert cache["prior_process"] is False

    @pytest.mark.parametrize(
        "extra_resp,extra_summary,extra_raw",
        [
            ({"lineage_resolution": "lineage_coincidental_rejected"}, {}, {}),
            ({}, {"lineage_state": "rejected_coincidental"}, {}),
            ({}, {"lineage_state": "rejected_cross_role"}, {}),
            ({}, {"lineage_state": "no_lineage_declared"}, {}),
            ({}, {}, {"identity_resolution_outcome": "lineage_coincidental_rejected"}),
            ({"parent_agent_id": None}, {"lineage_state": "provisional"}, {}),
            (
                {
                    "next_action": (
                        "Save agent_uuid. The declared parent was not recorded as lineage "
                        "(lineage_state=rejected_coincidental); the full record says why."
                    )
                },
                {"lineage_state": "fresh"},
                {},
            ),
        ],
    )
    def test_live_slot_rejects_server_cleared_or_coincidental_lineage(
        self,
        tmp_path: Path,
        extra_resp: dict,
        extra_summary: dict,
        extra_raw: dict,
    ) -> None:
        home = self._seed_live_driver(tmp_path)

        res = _mint_via_hooks(
            tmp_path,
            slot=self.SLOT,
            uuid=self.NEW_UUID,
            csid=self.NEW_CSID,
            tool_input={
                "force_new": True,
                "parent_agent_id": self.OLD_UUID,
                "spawn_reason": "explicit",
            },
            extra_resp=extra_resp,
            extra_summary=extra_summary,
            extra_raw=extra_raw,
            home=home,
        )
        assert res.returncode == 0

        for root in (home, tmp_path):
            cache = _read_cache(root, self.SLOT)
            assert cache["uuid"] == self.OLD_UUID
            assert cache["client_session_id"] == self.OLD_CSID
            assert cache["prior_process"] is False

    @pytest.mark.parametrize(
        "bad_tool_input",
        [
            {"force_new": True},
            {"force_new": True, "spawn_reason": "subagent", "parent_agent_id": OLD_UUID},
            {"force_new": True, "spawn_reason": "new_session", "parent_agent_id": OLD_UUID},
            {"force_new": True, "parent_agent_id": OLD_UUID},
            {
                "force_new": True,
                "spawn_reason": "explicit",
                "parent_agent_id": "99999999-9999-4999-8999-999999999999",
            },
        ],
    )
    def test_live_slot_still_blocks_unparented_or_mismatched_subagent_mints(
        self, tmp_path: Path, bad_tool_input: dict
    ) -> None:
        home = self._seed_live_driver(tmp_path)

        # Call post-identity after pre-governance-call (for cases pre-hook allows,
        # or with an explicit snapshot when testing post-identity's own boundary).
        event = {
            "session_id": self.SLOT,
            "tool_use_id": f"toolu_sub_{next(_EVENT_IDS)}",
            "tool_name": "mcp__unitares-governance__start_session",
            "tool_input": bad_tool_input,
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
        subprocess.run(
            [
                sys.executable,
                str(PLUGIN_ROOT / "scripts" / "session_cache.py"),
                "snapshot-session",
                "--workspace",
                str(tmp_path),
                "--slot",
                self.SLOT,
                "--event-id",
                event["tool_use_id"],
            ],
            env=_hook_env(tmp_path, home),
            check=True,
            capture_output=True,
        )
        res = _run_hook_cmd(POST_IDENTITY, event, tmp_path, home=home)
        assert res.returncode == 0

        cache = _read_cache(home, self.SLOT)
        assert cache["uuid"] == self.OLD_UUID
        assert cache["client_session_id"] == self.OLD_CSID


# ---------------------------------------------------------------------------
# 2. post-stale-binding / stale_binding.py: dead-binding self-eviction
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

    @pytest.mark.parametrize(
        "reason",
        ["tag_mismatch", "no_such_agent", "agent_deleted", "legacy_session_id"],
    )
    @pytest.mark.parametrize("as_list", [True, False])
    def test_evicts_on_stable_session_id_rejected_reasons(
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
            assert cache["uuid"] == self.UUID
            assert cache["client_session_id"] == self.CSID
            assert cache["schema_version"] == 2
        assert home_session_mirror_is_valid(_slot_cache_path(home, self.SLOT))

    def test_evicts_on_error_code_and_mcp_dispatch_hard_refusal_wrapper(
        self, tmp_path: Path
    ) -> None:
        # Case A: error_code == STABLE_SESSION_ID_REJECTED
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

        # Case B: mcp_dispatch _hard_resume_refusal_response wire envelope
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
                "tool_input": {"response_text": "argless auto-injected"},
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
        "response_body,explicit_csid",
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
                False,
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
                False,
            ),
            # 3. Direct session_resolve_miss payload with explicit client_session_id
            (
                {
                    "resume_failed": True,
                    "error": "session_resolve_miss",
                    "session_key": "agent-aaaaaaaa-bbb-cccccccccccccccccccc",
                    "message": "No active session binding.",
                },
                True,
            ),
            # 4. Structured recovery.reason == session_resolve_miss + caller_sent_session_id
            (
                {
                    "success": False,
                    "error_code": "SESSION_RESOLVE_MISS",
                    "recovery": {"reason": "session_resolve_miss"},
                    "caller_sent_session_id": True,
                },
                False,
            ),
        ],
    )
    def test_evicts_on_session_resolve_miss_with_caller_sent_csid(
        self, tmp_path: Path, response_body: dict, explicit_csid: bool
    ) -> None:
        home = self._seed_live(tmp_path)
        tool_input = {"client_session_id": self.CSID} if explicit_csid else {}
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
            # Transient timeouts & server errors
            {"success": False, "error": "TIMEOUT", "error_code": "TIMEOUT"},
            {"success": False, "error": "Request timed out after 10s"},
            {"success": False, "error": "server_error", "error_category": "system_error"},
            # PATH2_DB_FAIL / pg_lookup_exception
            {
                "resume_failed": True,
                "error": "session_resolve_miss",
                "reason": "pg_lookup_exception",
                "message": "[PATH2_DB_FAIL] PostgreSQL session lookup failed: connection refused",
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
            # stable_session lookup_unavailable (store temporarily down)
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
            # Healthy response
            {
                "success": True,
                "tool": "sync_state",
                "agent_uuid": UUID,
                "state_summary": {"verdict": "proceed"},
            },
        ],
    )
    def test_transient_validation_uninjected_and_healthy_responses_keep_cache_live(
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

    def test_foreign_client_session_id_and_foreign_server_never_evict_slot(
        self, tmp_path: Path
    ) -> None:
        home = self._seed_live(tmp_path)

        # 1. Explicit foreign client_session_id rejected with no_such_agent
        foreign_csid = {
            "session_id": self.SLOT,
            "tool_name": "mcp__unitares-governance__sync_state",
            "tool_input": {"client_session_id": "agent-foreign-000-zzzzzzzzzzzzzzzzzzzz"},
            "tool_response": _wrap_mcp(
                {
                    "resume_failed": True,
                    "error": "stable_session_id_rejected",
                    "reason": "no_such_agent",
                }
            ),
        }
        assert _run_hook_cmd(POST_STALE, foreign_csid, tmp_path, home=home).returncode == 0
        assert _read_cache(home, self.SLOT)["prior_process"] is False

        # 2. Nested foreign client_session_id inside use_tool gateway
        foreign_gateway = {
            "session_id": self.SLOT,
            "tool_name": "mcp__unitares-governance__use_tool",
            "tool_input": {
                "tool_name": "sync_state",
                "arguments": {"client_session_id": "agent-foreign-nested"},
            },
            "tool_response": _wrap_mcp(
                {
                    "resume_failed": True,
                    "error": "stable_session_id_rejected",
                    "reason": "no_such_agent",
                }
            ),
        }
        assert _run_hook_cmd(POST_STALE, foreign_gateway, tmp_path, home=home).returncode == 0
        assert _read_cache(home, self.SLOT)["prior_process"] is False

        # 3. Lookalike foreign MCP server returning stable_session_id_rejected
        foreign_server = {
            "session_id": self.SLOT,
            "tool_name": "mcp__evil-unitares-governance__sync_state",
            "tool_input": {"client_session_id": self.CSID},
            "tool_response": _wrap_mcp(
                {
                    "resume_failed": True,
                    "error": "stable_session_id_rejected",
                    "reason": "no_such_agent",
                }
            ),
        }
        assert _run_hook_cmd(POST_STALE, foreign_server, tmp_path, home=home).returncode == 0
        assert _read_cache(home, self.SLOT)["prior_process"] is False

    def test_cas_guard_preserves_concurrent_mint_and_noop_when_unbound(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        # Unbound workspace/home: fast exit, no .unitares created
        empty_home = tmp_path / "empty-home"
        res_empty = _run_hook_cmd(
            POST_STALE,
            {"session_id": "no-such-slot", "tool_name": "mcp__unitares-governance__sync_state"},
            tmp_path,
            home=empty_home,
        )
        assert res_empty.returncode == 0
        assert not (empty_home / ".unitares").exists()

        # CAS race: if a concurrent mint updates HOME between read and lock,
        # stale_binding stands down without marking the new identity prior_process.
        home = self._seed_live(tmp_path)
        monkeypatch.setenv("HOME", str(home))
        real_classify = stale_binding.classify_dead_binding_response

        def classify_then_concurrent_mint(*args, **kwargs):
            verdict = real_classify(*args, **kwargs)
            _mint_via_hooks(
                tmp_path,
                slot=self.SLOT,
                uuid="33333333-3333-4333-8333-333333333333",
                csid="agent-33333333-333-dddddddddddddddddddd",
                tool_input={
                    "force_new": True,
                    "parent_agent_id": self.UUID,
                    "spawn_reason": "explicit",
                },
                home=home,
            )
            return verdict

        monkeypatch.setattr(
            stale_binding,
            "classify_dead_binding_response",
            classify_then_concurrent_mint,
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
# 3. Manifest contract & End-to-End recovery chain
# ---------------------------------------------------------------------------


def test_claude_and_codex_manifests_wire_post_stale_binding() -> None:
    for rel_path, host in (
        ("hooks/claude-hooks.json", "claude"),
        ("hooks/codex-hooks.json", "codex"),
    ):
        manifest = json.loads((PLUGIN_ROOT / rel_path).read_text(encoding="utf-8"))
        groups = manifest["hooks"]["PostToolUse"]
        matching = [
            group["matcher"]
            for group in groups
            for handler in group["hooks"]
            if f"post-stale-binding --host {host}" in handler["command"]
        ]
        assert matching, f"{rel_path} missing post-stale-binding under PostToolUse"
        for tool in (
            "mcp__unitares-governance__sync_state",
            "mcp__unitares-governance__check_working_state",
            "mcp__plugin_unitares-governance_unitares-governance__sync_state",
            "mcp__unitares_governance__sync_state",
        ):
            assert any(re.fullmatch(m, tool) for m in matching), (rel_path, tool)


@pytest.mark.parametrize("host", ["claude", "codex"])
def test_end_to_end_stale_binding_eviction_and_remint_chain(
    tmp_path: Path, host: str
) -> None:
    slot = f"e2e-recovery-{host}"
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

    # Step 1: Seed live slot cache via hooks.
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

    # Verify live cache injects dead_csid AND blocks bare force_new start_session.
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

    # Step 2: Server rejects sync_state with no_such_agent -> post-stale-binding evicts.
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
    assert evicted_cache["uuid"] == dead_uuid
    monkey_env_usable = subprocess.run(
        [
            sys.executable,
            "-c",
            (
                f"import sys; sys.path.insert(0, {str(PLUGIN_ROOT / 'scripts')!r}); "
                "from _session_lookup import load_usable_session_for_hook; "
                f"print(load_usable_session_for_hook({str(tmp_path)!r}, "
                f"{json.dumps({'session_id': slot})!r}))"
            ),
        ],
        env=_hook_env(tmp_path, home),
        text=True,
        capture_output=True,
        check=True,
    )
    assert monkey_env_usable.stdout.strip() == "{}"

    # Step 3: PreToolUse no longer injects dead_csid AND allows start_session(force_new=true).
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

    mint_event = {
        "session_id": slot,
        "tool_use_id": "toolu_mint_recover",
        "tool_name": f"{tool_prefix}start_session",
        "tool_input": {"force_new": True},
        "tool_response": _wrap_mcp(
            {
                "success": True,
                "tool": "start_session",
                "agent_uuid": live_uuid,
                "client_session_id": live_csid,
                "is_new": True,
                "state_summary": {"lineage_state": "no_lineage_declared", "onboard_origin": "agent"},
            }
        ),
    }
    pre_mint_allowed = _run_hook_cmd(PRE_HOOK, mint_event, tmp_path, host=host, home=home)
    assert pre_mint_allowed.returncode == 0
    assert pre_mint_allowed.stdout.strip() == ""

    # Step 4: post-identity writes the new live binding; subsequent calls inject live_csid.
    post_mint = _run_hook_cmd(POST_IDENTITY, mint_event, tmp_path, host=host, home=home)
    assert post_mint.returncode == 0

    recovered_cache = _read_cache(home, slot)
    assert recovered_cache["uuid"] == live_uuid
    assert recovered_cache["client_session_id"] == live_csid
    assert recovered_cache["prior_process"] is False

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
