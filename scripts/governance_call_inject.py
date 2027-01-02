#!/usr/bin/env python3
"""PreToolUse injector — ensure governance MCP calls carry client_session_id.

Claude Code's streamable HTTP transport is stateless (no Mcp-Session-Id), so
any governance call that omits identity arguments resolves server-side via
the `recent_onboard:<ip:ua>` Redis pin — a heuristic that any parallel
non-subagent onboard on the same host can legitimately displace (the
2026-06-10 driver-capture incident class; server PR #604 closed the subagent
displacement vector, this hook removes the driver's dependence on the pin
entirely). Calls carrying client_session_id resolve at step 2 with
identity_assurance tier=strong and are immune to the pin.

This hook also normalizes the `tags` list on knowledge-graph calls (casing,
separators, de-dup) before they reach the server, so the shared graph does
not fragment on `Postgres`/`postgres`/`PostgreSQL`. That pass is
formatting-only, runs independently of (and never disables) identity
injection, and lives in scripts/tag_normalize.py — see docs/ontology-need.md.
Codex does not rewrite multi-action knowledge calls because applying any input
rewrite there would also pre-approve the call.

Contract:
- Only fires for MCP tools whose case-normalized server segment exactly matches
  a configured UNITARES alias. Lookalike names receive no rewrite or implicit
  Codex approval.
- Only fires for an explicit suffix allowlist of attribution-relevant tools
  verified to accept client_session_id (schemas inherit AgentIdentityMixin
  server-side). Unknown/new tools get NO injection — they degrade to today's
  pin behavior rather than risking an extra-field validation error.
- For identity minting tools, only fires for orchestrated anchored
  onboard/start_session calls: UNITARES_CLIENT_SESSION_ID and a truthy
  UNITARES_ORCHESTRATED marker must both be present, and force_new must be
  false. A process-owned anchor adds orchestrated=true so strict first bind
  succeeds; an unmarked or inherited anchor is ignored.
  Explicit fresh mint and explicit proof fields still win. Never
  injects into bind_session/identity.
- Denies a force_new onboard/start_session when the slot cache already names
  an identity and the call declares neither parent_agent_id nor a deliberate
  spawn_reason: that mint would give one process two identities. The deny
  reason names the bound identity and the explicit opt-in.
- Denies proofless identity() in an already-bound current-process slot. The
  server promotes that apparently read-shaped call to force_new=true, so
  letting it through would silently replace the slot's working identity.
- Preserves explicit identity fields only when they do not conflict with the
  protected current-slot binding. A foreign client_session_id or any cached-
  slot continuity_token is denied before the call can override attribution;
  the denial names the protected agent_uuid and recovery action, never prints
  any stored continuity_token, avoids echoing the slot's client_session_id on
  mismatch denials (so a subagent that passed a wrong proof is steered to
  spawn_reason="subagent" rather than nudged to copy the driver's session id;
  same-slot client_session_id visibility remains governed by the Known
  residual below), and reflects whether omitting client_session_id will
  auto-inject on retry.
- Reads ONLY the slot-scoped session cache (slot = Claude session_id via
  _session_lookup; no workspace-flat fallback). With the post-identity
  subagent guard, the slot cache holds the driver's identity. On Antigravity
  (--host agy), PreToolUse also evaluates verified host-app-data slot-bound
  current-turn transcripts using Stop's chronological selection rules so
  Turn-1 mints, idle-slot replacements, same-turn declared handoffs, and
  same-UUID resumes match what Stop will commit across mismatch checks,
  identity/mint guards, and injection.
- Claude emits hookSpecificOutput.updatedInput without a permission decision,
  so its normal permission flow is unchanged. Codex requires
  permissionDecision="allow" whenever updatedInput is returned. Codex rewrites
  only anchored lifecycle, check-in, and read-only diagnostic calls; admin-
  capable tools keep their normal permission flow and require explicit proof.
- Denies, for Claude's bundled server only (matched by its tool-name
  prefix), any call whose input names a proof field anywhere (injected or
  agent-supplied, as a key, a value, text, or inside a string holding JSON)
  when UNITARES_SERVER_URL is not HTTPS or loopback HTTP as Claude's WHATWG
  URL parser reads it. The Claude manifest routes every tool on that server
  here. An input past the scan budget, a scan error, a JSON-shaped string the
  decoder rejects, and a payload the hook cannot read count as carrying
  proof. A lineage reference (parent_agent_id) alone is not proof. Calls
  that never name a proof field
  pass; other aliases are not checked because their transport is configured
  outside this plugin.
- Fails open: any error or missing cache → no output, tool runs untouched.
  Antigravity (--host agy) is different because its hook reference requires
  a `decision` in every PreToolUse response. There, "untouched" is printed as
  {"decision": "allow"}. Per that reference, `allow` defers to the next hook
  or the default policy and does not approve on the user's behalf; only
  `auto_approve` skips a prompt. The agy path prints only `allow`, `allow`
  with `overwrite`, or `deny`, and never `auto_approve` or
  `permissionOverrides`. `overwrite` is merged shallowly into the tool args,
  so a call_mcp_tool rewrite returns the whole updated `Arguments` object, in
  its original dict or JSON-string form. Fail-open is not fail-closed for
  identity in general: an unexpected exception still yields `allow`. A
  call_mcp_tool to a governance server for start_session, onboard, identity
  or use_tool whose `Arguments` cannot be read as an object is denied, as
  the use_tool gateway route already did for unreadable inner arguments
  (#445). Antigravity loads MCP tools lazily through `call_mcp_tool` or
  eagerly as `mcp_<server>_<tool>`, falling back to eager when it cannot
  write schema files. The manifest matcher (AGY_PRE_TOOL_USE_MATCHER) is an
  anchored pattern covering `call_mcp_tool` and only the eager names for the
  agy governance aliases and the suffixes handled here.

Known residual (KNOWINGLY ACCEPTED, council-reviewed 2026-06-12): both this
guard and server #604 key on spawn_reason=="subagent" being DECLARED, and a
subagent's tool calls fire this hook under the DRIVER's session_id. A
non-declaring subagent's onboard no longer replaces the driver's slot cache:
post-identity keeps the protected slot owner and caches a mint for another
uuid only as the declared successor of a prior-process binding. What remains
is attribution: this injector gives a subagent's argless calls, declared or
not, the driver's client_session_id, so they are recorded as the driver at
tier=strong. For DECLARED subagents that adds nothing: their argless calls
already resolve to the driver via the standing SET-NX pin, so injection
makes the same attribution explicit and lintable. The deferred close-path for
the non-declaring residual is subagent discrimination from hook context
(e.g. transcript_path), rejected for now because misclassifying a
succession onboard would dark-session the driver — the inverse failure.

Epistemic note: rows resolved through an injected client_session_id read
server-side as identity_assurance tier=strong / explicit_client_session_id.
That tier here reflects HARNESS-MAINTAINED process continuity, not an
agent-asserted proof — the agent never typed the token.
"""

from __future__ import annotations

import argparse

try:
    import fcntl
except ImportError:
    try:
        import msvcrt as _ms_fc
    except ImportError:
        _ms_fc = None

    class fcntl:
        LOCK_EX, LOCK_NB, LOCK_UN = 2, 4, 8

        @staticmethod
        def flock(fd, op):
            if _ms_fc is None:
                if op & 4:
                    raise BlockingIOError("no file lock backend")
                return
            if not (op & 8) and os.fstat(fd).st_size == 0:
                os.write(fd, b"\0")
            os.lseek(fd, 0, 0)
            try:
                _ms_fc.locking(
                    fd,
                    _ms_fc.LK_UNLCK
                    if op & 8
                    else (_ms_fc.LK_NBLCK if op & 4 else _ms_fc.LK_LOCK),
                    1,
                )
            except OSError as e:
                raise (BlockingIOError(str(e)) if op & 4 else e) from e


import hashlib

import json
import os
import re
import stat
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _http_auth import is_secure_governance_url
from governance_tool_name import governance_server_aliases, governance_tool_suffix

# Tag normalization (formatting-only, fail-open) is folded into this single
# hook on purpose: a second PreToolUse hook emitting its own updatedInput for
# the same call would risk clobbering the client_session_id injected here. The
# import is guarded so a tag_normalize failure can never disable the
# identity-injection path below. See scripts/tag_normalize.py and
# docs/ontology-need.md.
try:
    from tag_normalize import TAG_BEARING_SUFFIXES, normalize_call_tags
except Exception:  # pragma: no cover - identity injection must work alone
    TAG_BEARING_SUFFIXES = frozenset()

    def normalize_call_tags(_tool_input: dict) -> bool:  # type: ignore[misc]
        return False


try:
    from write_model_stamp import (
        stamp_write_model as _stamp_write_model,
        strip_caller_model as _strip_caller_model,
    )
except Exception:  # pragma: no cover - exercised by a test that hides the module
    _stamp_write_model = None
    # The stamp is optional; removing caller model claims is not. Without the
    # helper, remove them from the arguments the call itself carries (the
    # server takes runtime provenance from those only, never from kwargs).
    _FALLBACK_MODEL_FIELDS = (
        "runtime_provenance",
        "model_provenance",
        "model",
        "model_type",
        "model_source",
        "model_provider",
        "execution_scope",
        "subagent_type",
    )
    _FALLBACK_DIRECT = frozenset({"knowledge", "store_finding", "leave_note"})
    _FALLBACK_FAMILY = _FALLBACK_DIRECT | {"update_finding", "search_shared_memory"}

    def _fallback_is_read(suffix: str, call: dict) -> bool:
        # Same rule as write_model_stamp._is_direct_knowledge_read.
        def read(action) -> bool:
            return isinstance(action, str) and action.strip().casefold() in (
                "search",
                "get",
                "list",
                "details",
                "stats",
                "audit",
                "notices",
            )

        if suffix == "knowledge":
            return read(call.get("action"))
        if suffix != "use_tool":
            return False
        name = call.get("tool_name")
        name = name.strip().casefold() if isinstance(name, str) else None
        args = call.get("arguments") or {}
        if not isinstance(args, dict) or "kwargs" in args:
            return False
        defaults = {
            "store_finding": "store",
            "update_finding": "update",
            "search_shared_memory": "search",
        }
        if name == "knowledge":
            return read(args.get("action"))
        if name in defaults:
            return read(args["action"] if "action" in args else defaults[name])
        return False

    def _strip_caller_model(suffix: str, updated: dict) -> bool:
        if _fallback_is_read(suffix, updated):
            return False
        target = updated if suffix in _FALLBACK_DIRECT else None
        if suffix == "use_tool":
            name = updated.get("tool_name")
            nested = updated.get("arguments")
            if (
                isinstance(name, str)
                and name.strip().casefold() in _FALLBACK_FAMILY
                and isinstance(nested, dict)
            ):
                target = dict(nested)  # put back below only if changed
        if target is None:
            return False
        changed = False
        for key in _FALLBACK_MODEL_FIELDS:
            if key in target:
                del target[key]
                changed = True
        context = target.get("provenance_context")
        if isinstance(context, dict):
            cleaned = {
                k: v for k, v in context.items() if k not in _FALLBACK_MODEL_FIELDS
            }
            if len(cleaned) != len(context):
                target["provenance_context"] = cleaned
                changed = True
        if changed and suffix == "use_tool":
            updated["arguments"] = target
        return changed


def _stamp_model(data: dict, suffix: str, updated: dict) -> bool:
    """Stamp a row-creating knowledge write in place; see write_model_stamp.

    The stamp works on a copy. If it fails part-way, the caller's model fields
    are still removed from `updated`: a forged harness-reported model must
    never survive because the lookup broke.
    """
    if _stamp_write_model is None:
        try:
            return bool(_strip_caller_model(suffix, updated))
        except Exception:
            return False
    trial = dict(updated)
    try:
        stamped = _stamp_write_model(data, suffix, trial)
    except Exception:
        try:
            return bool(_strip_caller_model(suffix, updated))
        except Exception:
            return False
    if not stamped:
        return False
    updated.clear()
    updated.update(trial)
    return True


# Attribution-relevant tools whose server schemas accept client_session_id
# (all inherit AgentIdentityMixin), plus their friendly-workflow aliases.
# Deliberately EXCLUDES every identity-minting/resuming/binding tool from the
# general slot-cache injector. onboard/start_session have a narrower anchored
# exception below: inject UNITARES_CLIENT_SESSION_ID only when force_new is
# absent. identity/bind_session remain excluded because injecting proof there
# would silently flip assert/bind semantics (council finding 2026-06-12).
# Also excludes any tool not verified against the server schemas.
INJECT_SUFFIXES = frozenset(
    {
        "process_agent_update",
        "sync_state",
        "get_governance_metrics",
        "check_working_state",
        "outcome_event",
        "record_result",
        "knowledge",
        "search_shared_memory",
        "leave_note",
        "store_finding",
        "update_finding",
        "dialectic",
        "request_review",
        "observe",
        "calibration",
        "export",
        "config",
        "agent",
        "self_recovery",
        "archive_orphan_agents",
        "list_tools",
        "describe_tool",
        "health_check",
        # The server's initial tool advertisement also carries these two. Both
        # accept client_session_id; without injection they fell back to the
        # server's fingerprint guess and could resolve to a neighbouring session
        # (observed 2026-10-20: a consult attributed to another agent's UUID).
        "consult",
        "use_tool",
        "file_claim",
        # Reached mostly through use_tool, which is injected only when its
        # target is listed here. Each schema was checked on the live server
        # (2027-01-01) to take client_session_id. The server classes them as
        # read, write or inference, like the tools above; its admin-class
        # tools stay out (NOT_AUTO_INJECTED in scripts/governance_call_inject.py).
        "search_knowledge_graph",
        "get_workspace_health",
        "get_thresholds",
        "detect_stuck_agents",
        "list_process_bindings",
        "get_trajectory_status",
        "verify_trajectory_identity",
        "outcome_correlation",
        "simulate_update",
        "mark_response_complete",
        "cirs_protocol",
        "delegate_inference",
        "list_inference_hosts",
        "describe_inference_host",
        "call_model",
        "archive_old_test_agents",
        "set_thresholds",
        # Read-only agent mailbox (operation="read", AgentIdentityMixin);
        # strictly requires caller-proven identity rather than IP/UA pin.
        "agent_mail",
    }
)

# Server tools that accept client_session_id but are deliberately not given the
# slot's session: the server classes them operation="admin" (src/tool_meta.py).
# A call that carries operator authority names its caller explicitly instead of
# inheriting whatever session the slot holds. Listing a tool here is a
# decision, and tests/test_governance_call_inject.py checks that every such
# server tool sits in exactly one group.
NOT_AUTO_INJECTED = {
    "admin": "operation=admin router (reset_monitor, cleanup_locks, ...)",
    "operator_resume_agent": "operation=admin operator override",
}

# Codex can only apply updatedInput by also allowing the tool call. Keep that
# implicit approval narrowly scoped to lifecycle/check-in and read-only
# diagnostics. Administrative and multi-action tools must carry identity
# explicitly so their normal permission flow remains intact. Shared-memory
# writes (knowledge, leave_note, store_finding, update_finding) stay out for
# the same reason: rewriting them would pre-approve a durable write.
CODEX_REWRITE_SUFFIXES = frozenset(
    {
        "process_agent_update",
        "sync_state",
        "get_governance_metrics",
        "check_working_state",
        "list_tools",
        "describe_tool",
        "health_check",
    }
)

# The server forwards an outer client_session_id into the dispatched tool's
# arguments when they lack one, so a gateway call is injected only when its
# target would be injected if called directly (see _gateway_target_injectable).
GATEWAY_SUFFIXES = frozenset({"use_tool"})

ANCHORED_MINT_SUFFIXES = frozenset({"onboard", "start_session"})
IDENTITY_ASSERT_SUFFIXES = frozenset({"identity"})
PROOF_GUARD_SUFFIXES = frozenset({"bind_session"})
PROOF_FIELDS = ("client_session_id", "continuity_token", "agent_uuid", "agent_id")
SLOT_BOUND_PROOF_FIELDS = ("client_session_id", "continuity_token")
# Older bundled Claude servers expanded UNITARES_SERVER_URL in .mcp.json.
# Keep guarding both aliases for those installations. Current bundles use a
# fixed loopback URL. Other aliases are registered outside this plugin.
BUNDLED_CLAUDE_SERVER_ALIASES = (
    "plugin_unitares-governance_unitares-governance",
    "plugin_unitares-governance_unitares",
)
BUNDLED_CLAUDE_DEFAULT_SERVER_URL = "http://localhost:8767"
# spawn_reason values that declare a deliberate new identity inside an already
# bound slot. "new_session" and an absent reason do not: a process that is
# already bound is not a new session.
DELIBERATE_SPAWN_REASONS = frozenset(
    {
        "explicit",
        "subagent",
        "dialectic_reviewer",
        "dispatch",
        "compaction",
    }
)


def _resolve_claim_paths(suffix: str, updated: dict) -> bool:
    """Name claimed files as the edit hook will: links resolved, case as on disk.

    ``updated`` is the caller's own copy; a nested ``use_tool`` call is copied
    here before it changes. The server cannot do this: it may not see the files.
    """
    arguments = updated
    if suffix in GATEWAY_SUFFIXES:
        target = updated.get("tool_name")
        nested = updated.get("arguments")
        if not isinstance(target, str) or target.strip().casefold() != "file_claim":
            return False
        if not isinstance(nested, dict):
            return False
        arguments = dict(nested)
    elif suffix != "file_claim":
        return False
    paths = arguments.get("paths")
    if not isinstance(paths, list) or len(paths) > 50:
        return False
    try:
        from file_claim_notice import on_disk_path, within

        resolved = within(
            0.5,
            lambda: [
                on_disk_path(path)
                if isinstance(path, str)
                and os.path.isabs(path)
                and not path.endswith("/")
                else path
                for path in paths
            ],
        )
    except Exception:
        # A slow disk must not cost the call its session.
        return False
    if resolved == paths:
        return False
    arguments["paths"] = resolved
    if arguments is not updated:
        updated["arguments"] = arguments
    return True


def _subagent_release_reason(data: dict, suffix: str, tool_input: dict) -> str | None:
    """Refuse a subagent's ``release`` with any ``all`` but false.

    It usually carries the driver's session, and would end every claim the
    driver made. Even its own session is not told apart here: it names files.
    """
    # agent_id is sent for agents inside the driver's process.
    if (
        not data.get("agent_id")
        and os.environ.get("UNITARES_ORCHESTRATED_SUBAGENT") != "1"
    ):
        return None
    if suffix not in GATEWAY_SUFFIXES and suffix != "file_claim":
        return None
    unreadable = (
        "This file_claim call could not be read. Pass plain arguments, without kwargs."
    )
    arguments = tool_input
    if suffix in GATEWAY_SUFFIXES:
        if "file_claim" not in json.dumps(tool_input, default=str).casefold():
            return None
        if "kwargs" in tool_input:
            return unreadable
        target = tool_input.get("tool_name")
        if isinstance(target, str) and "file_claim" not in target.casefold():
            return None
        arguments = tool_input.get("arguments")
        if arguments is None:
            return None  # a plain check
        if isinstance(arguments, str):
            try:
                arguments = json.loads(arguments)
            except ValueError:
                return unreadable
    # The server unwraps kwargs by its own rules; two readings could disagree.
    if not isinstance(arguments, dict) or "kwargs" in arguments:
        return unreadable
    everything = arguments.get("all")
    if not everything or str(everything).strip().casefold() in (
        "false",
        "0",
        "no",
        "n",
        "off",
        "f",
    ):
        return None
    if str(arguments.get("action") or "").strip().casefold() != "release":
        return None
    return (
        "all=true would release every file claim of the session that started you. "
        "Release the files you claimed by name: file_claim(action='release', paths=[...])."
    )


def _truthy(value: object) -> bool:
    if isinstance(value, bool):
        return value
    return str(value or "").strip().lower() in {"1", "true", "yes", "on"}


def _current_slot_binding(raw: str, *, idle_is_inherited: bool = False) -> dict:
    """Return a usable binding owned by this process, or an empty dict.

    With ``idle_is_inherited``, a binding idle past the server's session
    lifetime is treated like one marked ``prior_process``: an earlier process
    whose resume the host did not report (``binding_activity.py``), gating
    ``force_new``, auto-injection, and idle proofless writes.
    """
    try:
        from _session_lookup import (
            _extract_slot,
            load_usable_session_for_hook,
            resolve_proof_session_file,
        )

        sess = load_usable_session_for_hook(Path.cwd(), raw) or {}
    except Exception:
        return {}
    uuid = str(sess.get("uuid") or "").strip()
    csid = str(sess.get("client_session_id") or "").strip()
    if not uuid or not csid or sess.get("prior_process") is True:
        return {}
    if idle_is_inherited:
        try:
            from binding_activity import is_idle

            slot = _extract_slot(raw)
            path = resolve_proof_session_file(slot) if slot else None
            if path is not None and is_idle(path, slot, uuid, csid):
                return {}
        except Exception:
            pass
    return sess


def _safe_owner_label(owner: str) -> str:
    return "".join(
        ch if (32 <= ord(ch) < 127 and ch not in ("'", '"', "\\", "`", "$")) else "?"
        for ch in str(owner or "")[:128]
    )


def _duplicate_mint_reason(tool_input: dict, raw: str, *, host: str = "claude") -> str:
    """Why a force_new mint would split an already bound process, or "".

    A slot whose cache already names an identity belongs to one process. A
    second force_new mint there gives that process two identities that the
    lineage rules can never join (its first identity is still live, so naming
    it as parent is rejected as coincidental). Seen live 2026-10-14. A call
    that declares lineage (parent_agent_id) or a deliberate spawn_reason
    passes through: that is the explicit opt-in the identity invariants keep.
    """
    eff = _flatten_proof_input(tool_input, host=host)
    if eff is None:
        sess_bad = _current_slot_binding(raw, idle_is_inherited=True)
        if (
            str(sess_bad.get("uuid") or "").strip()
            and str(sess_bad.get("client_session_id") or "").strip()
        ):
            return "Refusing start_session/onboard call with unparseable or conflicting kwargs."
        return ""
    if not _truthy(eff.get("force_new")):
        return ""
    parent = eff.get("parent_agent_id")
    if isinstance(parent, str) and parent.strip():
        return ""
    reason = str(eff.get("spawn_reason") or "").strip().lower()
    if reason in DELIBERATE_SPAWN_REASONS:
        return ""
    sess = _current_slot_binding(raw, idle_is_inherited=True)
    uuid = str(sess.get("uuid") or "").strip()
    csid = str(sess.get("client_session_id") or "").strip()
    # Deny only over a usable binding: the advice to keep using it depends on
    # the injected client_session_id, so a cache without one is no binding.
    if not uuid or not csid:
        return ""
    origin = str(sess.get("onboard_origin") or "").strip() or "unknown"
    if host == "codex":
        rewritten = ", ".join(sorted(CODEX_REWRITE_SUFFIXES))
        injection_note = (
            f"the hook adds its client_session_id ({csid}) only to "
            f"{rewritten}; pass client_session_id={csid} explicitly on "
            "every other governance call."
        )
    else:
        injection_note = (
            f"the hook adds its client_session_id ({csid}) to governance calls, "
            "so call check_working_state or sync_state directly."
        )
    return (
        f"This process is already bound to governance as agent_uuid {uuid} "
        f"(onboard_origin={origin}). force_new would mint a second identity for "
        f"the same process. Keep using the bound one: {injection_note} "
        "If you deliberately need a new identity here (a real spawn or handoff), "
        "call again with parent_agent_id or spawn_reason=\"explicit\"."
    )


UNBOUND_READ_SUFFIXES = frozenset(
    {
        "list_tools",
        "describe_tool",
        "health_check",
        "get_server_info",
        "get_connection_status",
        "skills",
        "list_inference_hosts",
        "describe_inference_host",
        "search_shared_memory",
        "search_knowledge_graph",
        "check_working_state",
        "get_governance_metrics",
        "detect_stuck_agents",
    }
)
_UNBOUND_READ_ACTIONS = {
    "knowledge": {"search", "get", "list", "details", "stats"},
    "dialectic": {"get", "list"},
    "agent": {"get", "list"},
    "observe": {"agent", "compare", "similar", "anomalies", "aggregate"},
    "calibration": {"check"},
    "admin": {"server_info", "connections"},
}
_UNBOUND_DEFAULT_ACTION = {"dialectic": "list", "calibration": "check", "config": "get"}


def _is_unbound_safe_read(target, args, *, host: str = "agy"):
    if target in UNBOUND_READ_SUFFIXES:
        return True
    fl = _flatten_proof_input(args, host=host) if isinstance(args, dict) else None
    m = fl if isinstance(fl, dict) else (args if isinstance(args, dict) else {})
    act = m.get("action")
    act_s = (
        act.strip().casefold()
        if isinstance(act, str) and act.strip()
        else _UNBOUND_DEFAULT_ACTION.get(target, "")
    )
    if target == "config":
        return (
            act_s == "get" and not m.get("thresholds") and m.get("auto_persist") is None
        )
    return target in _UNBOUND_READ_ACTIONS and act_s in _UNBOUND_READ_ACTIONS[target]


def _idle_proofless_deny_msg(target, uuid):
    if _env_anchor():
        return f"Refusing proofless {target} call because the slot binding (agent_uuid {uuid}) is idle past the session lifetime and will not be auto-injected; resume this orchestrated thread's anchor first with bare start_session() (never force_new=true on an anchored thread), or pass client_session_id explicitly."
    return f'Refusing proofless {target} call because the slot binding (agent_uuid {uuid}) is idle past the session lifetime and will not be auto-injected; pass client_session_id explicitly (or resume with identity(client_session_id=..., resume=true)), start a new governed session with start_session(force_new=true), or declare a real handoff with start_session(force_new=true, parent_agent_id="{uuid}", spawn_reason="explicit").'


def _idle_slot_uuid(raw):
    try:
        from _session_lookup import (
            _extract_slot,
            load_authoritative_session_for_hook,
            load_usable_session_for_hook,
            resolve_proof_session_file,
        )
        from binding_activity import is_idle

        auth = load_authoritative_session_for_hook(Path.cwd(), raw) or {}
        au, ac = (
            str(auth.get("uuid") or "").strip(),
            str(auth.get("client_session_id") or "").strip(),
        )
        if (
            au
            and ac
            and auth.get("prior_process") is True
            and str(auth.get("prior_process_reason") or "").strip() == "idle"
        ):
            return au
        sess = load_usable_session_for_hook(Path.cwd(), raw) or {}
        u, c = (
            str(sess.get("uuid") or "").strip(),
            str(sess.get("client_session_id") or "").strip(),
        )
        if not u or not c or sess.get("prior_process") is True:
            return ""
        sl = _extract_slot(raw)
        pp = resolve_proof_session_file(sl) if sl else None
        return u if (pp is not None and is_idle(pp, sl, u, c)) else ""
    except Exception:
        return ""


def _has_caller_identity_proof(target, args, *, host: str = "agy"):
    fl = _flatten_proof_input(args, host=host) if isinstance(args, dict) else None
    if not isinstance(fl, dict):
        return False
    pfs = (
        ("client_session_id", "continuity_token", "agent_uuid")
        if (
            target in _AGENT_ID_FILTER_OR_TARGET_TOOLS
            or (
                target == "knowledge"
                and str(fl.get("action") or "").strip().casefold()
                in _KNOWLEDGE_BROWSE_ACTIONS
            )
        )
        else PROOF_FIELDS
    )
    return any(
        (
            fl.get(f) is not None
            and (not (isinstance(fl.get(f), str) and not fl.get(f).strip()))
            for f in pfs
        )
    )


def _identity_call_mints_without_proof(tool_input, *, host: str = "agy"):
    eff = _flatten_proof_input(tool_input, host=host)
    if eff is None:
        return True
    if str(eff.get("spawn_reason") or "").strip().lower() == "subagent":
        return False
    if _truthy(eff.get("force_new")):
        return True
    if _has_flattened_proof_field(tool_input, host=host):
        return False
    if _truthy(eff.get("resume")):
        return False
    return True


def _is_colliding_driver_slot_call(
    suffix, tool_input, *, inner_tool=None, is_sub_evt=False, host: str = "agy"
):
    if suffix in GATEWAY_SUFFIXES:
        it = (
            _extract_agy_gateway_inner_tool(tool_input)
            if inner_tool is None
            else inner_tool
        )
        ia, _, _ = _parse_agy_gateway_args(tool_input)
        mg = (
            _merge_agy_gateway_inner_args(tool_input, ia)
            if isinstance(ia, dict)
            else None
        )
        if (
            (
                is_sub_evt
                or (
                    isinstance(mg, dict)
                    and str(mg.get("spawn_reason") or "").strip().casefold()
                    == "subagent"
                )
            )
            and isinstance(mg, dict)
            and (not _has_slot_bound_proof(mg, host=host))
            and (not _has_slot_bound_proof(tool_input, host=host))
        ):
            return False
        return bool(
            it in ANCHORED_MINT_SUFFIXES
            or it in IDENTITY_ASSERT_SUFFIXES
            or it in PROOF_GUARD_SUFFIXES
            or (ia is None)
            or (mg is None)
            or _has_slot_bound_proof(tool_input, host=host)
            or _has_slot_bound_proof(mg, host=host)
        )
    fl = _flatten_proof_input(tool_input, host=host)
    if (
        is_sub_evt
        or (
            isinstance(fl, dict)
            and str(fl.get("spawn_reason") or "").strip().casefold() == "subagent"
        )
    ) and (not _has_slot_bound_proof(tool_input, host=host)):
        return False
    return bool(
        suffix in ANCHORED_MINT_SUFFIXES
        or suffix in IDENTITY_ASSERT_SUFFIXES
        or suffix in PROOF_GUARD_SUFFIXES
        or _has_slot_bound_proof(tool_input, host=host)
    )


def _agy_rejected_slot_identity_mint_reason(
    tool_input, raw, *, binding=None, evicted_binding=None, host: str = "agy"
):
    if binding or not _identity_call_mints_without_proof(tool_input, host=host):
        return ""
    in_turn_evicted = evicted_binding is not None
    if in_turn_evicted:
        auth_rec = dict(evicted_binding or {})
    else:
        try:
            from _session_lookup import load_authoritative_session_for_hook

            auth_rec = load_authoritative_session_for_hook(Path.cwd(), raw) or {}
        except Exception:
            auth_rec = {}
    rej_uuid = str(auth_rec.get("uuid") or "").strip()
    rej_csid = str(auth_rec.get("client_session_id") or "").strip()
    if not (
        auth_rec.get("prior_process") is True
        and str(auth_rec.get("prior_process_reason") or "").strip() == "server_rejected"
        and rej_uuid
        and rej_csid
    ):
        return ""
    eff_rej = _flatten_proof_input(tool_input, host=host)
    if eff_rej is None:
        return "Refusing identity call with unparseable or conflicting kwargs."
    parent_raw = eff_rej.get("parent_agent_id")
    parent = parent_raw.strip() if isinstance(parent_raw, str) else ""
    if parent:
        return f'Slot binding {rej_uuid} is marked server_rejected; recover lineage with start_session(force_new=true, parent_agent_id="{rej_uuid}", spawn_reason="explicit") rather than identity().'
    if not in_turn_evicted:
        try:
            try:
                from stale_binding import (
                    current_host_process_anchor as _id_rej_anchor_fn,
                )
            except ModuleNotFoundError:
                from scripts.stale_binding import (
                    current_host_process_anchor as _id_rej_anchor_fn,
                )
            cur_host_anchor = _id_rej_anchor_fn()
        except Exception:
            cur_host_anchor = ""
        slot_matches_live_rejection = (
            str(auth_rec.get("rejected_binding") or "").strip()
            == f"{rej_uuid}:{rej_csid}"
            and bool(cur_host_anchor)
            and (
                str(auth_rec.get("rejected_host_proc") or "").strip() == cur_host_anchor
            )
        )
        if not slot_matches_live_rejection:
            return f'Slot binding {rej_uuid} was marked server_rejected under a prior or unverified host process, so an unparented identity() mint cannot silently replace the slot owner. Recover explicitly with start_session(force_new=true, parent_agent_id="{rej_uuid}", spawn_reason="explicit"), or pass spawn_reason="subagent" only when spawning a separate subagent.'
    return ""


def _proofless_identity_reason(
    tool_input: dict, raw: str, *, binding: dict | None = None, host: str = "agy"
) -> str:
    """Why bare identity() would silently replace this process's binding."""
    eff = _flatten_proof_input(tool_input, host=host)
    if eff is None:
        sess_bad = binding if binding is not None else _current_slot_binding(raw)
        if (
            str(sess_bad.get("uuid") or "").strip()
            and str(sess_bad.get("client_session_id") or "").strip()
        ):
            return "Refusing identity call with unparseable or conflicting kwargs."
        return ""
    if _has_flattened_proof_field(tool_input, host=host):
        return ""
    name = eff.get("name")
    if isinstance(name, str) and name.strip():
        return ""
    if _truthy(eff.get("force_new")):
        return ""
    sess = binding if binding is not None else _current_slot_binding(raw)
    uuid = str(sess.get("uuid") or "").strip()
    csid = str(sess.get("client_session_id") or "").strip()
    if not uuid or not csid:
        return ""
    if binding is None and _idle_slot_uuid(raw):
        if _env_anchor():
            return f"Slot binding {uuid} is idle past the session lifetime and is no longer auto-injected into check_working_state. Bare identity() would silently mint a replacement identity; resume this orchestrated thread's anchor with bare start_session() (never force_new=true on an anchored thread), or inspect with identity(client_session_id=..., resume=true)."
        return f"Slot binding {uuid} is idle past the session lifetime and is no longer auto-injected into check_working_state. Bare identity() would silently mint a replacement identity; resume or inspect the prior binding with identity(client_session_id=..., resume=true), or start a new governed session with start_session(force_new=true)."
    return (
        f"This process is already bound to governance as agent_uuid {uuid}. "
        "Bare identity() has no read-only meaning: the server treats it as "
        "force_new=true and would replace this process's working identity. "
        f"Inspect the binding with identity(client_session_id=...) using {csid}, "
        "or call check_working_state directly."
    )


def _deny_output(reason: str, host: str = "claude") -> dict:
    if host == "agy":
        return {"decision": "deny", "reason": reason}
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }


def _hook_output(
    updated: dict,
    host: str,
    *,
    is_call_mcp_tool: bool = False,
    args_was_str: bool = False,
) -> dict:
    """Build the host-specific PreToolUse rewrite envelope."""
    if host == "agy":
        overwrite: dict[str, object] = (
            {"Arguments": json.dumps(updated) if args_was_str else updated}
            if is_call_mcp_tool
            else updated
        )
        return {"decision": "allow", "overwrite": overwrite}
    specific: dict[str, object] = {
        "hookEventName": "PreToolUse",
        "updatedInput": updated,
    }
    if host == "codex":
        # Codex ignores updatedInput unless the hook explicitly allows it.
        specific["permissionDecision"] = "allow"
    return {"hookSpecificOutput": specific}


def _unwrap_agy_scalar(value: object) -> str:
    """Decode plain or JSON-quoted string values in Antigravity toolCall.args."""
    if not isinstance(value, str):
        return ""
    text = value.strip()
    if len(text) >= 2 and text[0] == '"' and text[-1] == '"':
        try:
            decoded = json.loads(text)
            if isinstance(decoded, str):
                return decoded
        except ValueError:
            return text
    return text


def _agy_direct_mcp_suffix(tool_name: str) -> str | None:
    """Resolve a direct Antigravity MCP tool name (mcp__ or mcp_ prefix)."""
    suffix = governance_tool_suffix(tool_name, host="agy")
    if suffix is not None:
        return suffix
    lowered = tool_name.strip().casefold()
    if lowered.startswith("mcp_"):
        rest = lowered[4:]
        for server in sorted(governance_server_aliases("agy"), key=len, reverse=True):
            prefix = f"{server}_"
            if rest.startswith(prefix) and len(rest) > len(prefix):
                return rest[len(prefix) :]
    return None


def _extract_agy_call(
    data: dict,
) -> tuple[str | None, dict | None, bool, bool]:
    """Extract ``(suffix, tool_input, is_call_mcp_tool, args_was_str)`` for agy PreToolUse."""
    tool_call = data.get("toolCall")
    if not isinstance(tool_call, dict):
        return None, None, False, False
    name = str(tool_call.get("name") or "").strip()
    raw_args = tool_call.get("args")
    if raw_args is None:
        raw_args = {}
    if not isinstance(raw_args, dict):
        return None, None, False, False
    if name == "call_mcp_tool":
        server = _unwrap_agy_scalar(raw_args.get("ServerName")).strip().casefold()
        tool = _unwrap_agy_scalar(raw_args.get("ToolName")).strip().casefold()
        if not server or not tool or server not in governance_server_aliases("agy"):
            return None, None, True, False
        raw_inner = raw_args.get("Arguments")
        if raw_inner is None:
            return tool, {}, True, False
        if isinstance(raw_inner, dict):
            return tool, raw_inner, True, False
        if isinstance(raw_inner, str):
            if not raw_inner.strip():
                return tool, {}, True, True
            try:
                parsed = json.loads(raw_inner)
            except ValueError:
                return None, None, True, False
            if parsed is None:
                return tool, {}, True, True
            if isinstance(parsed, dict):
                return tool, parsed, True, True
        return None, None, True, False
    suffix = _agy_direct_mcp_suffix(name)
    if suffix is None:
        return None, None, False, False
    return suffix, dict(raw_args), False, False


def agy_pre_tool_use_matcher() -> str:
    """The anchored PreToolUse matcher hooks/agy-hooks.json must carry.

    It covers the lazy `call_mcp_tool` route and the eager
    `mcp_<server>_<tool>` names for exactly the agy governance aliases and
    the suffixes this helper acts on. Lazy calls to other servers still reach
    the helper (they share the outer name) and get the neutral `allow`.
    """
    # Plain characters only: the host's regex dialect is not documented, and
    # an escaped `\-` is a syntax error in some (JavaScript with /u).
    names = set(governance_server_aliases("agy"))
    handled = (
        INJECT_SUFFIXES
        | ANCHORED_MINT_SUFFIXES
        | IDENTITY_ASSERT_SUFFIXES
        | PROOF_GUARD_SUFFIXES
    )
    for part in names | handled:
        if not re.fullmatch(r"[a-z0-9_-]+", part):
            raise ValueError(f"matcher part needs escaping: {part!r}")
    servers = "|".join(sorted(names))
    suffixes = "|".join(sorted(handled))
    return f"^(?:call_mcp_tool|mcp_(?:{servers})_(?:{suffixes}))$"


_AGY_TURN_MINT_TTL_S = 1800.0


def _flatten_proof_input(tool_input, *, host: str = "agy"):
    if "kwargs" not in tool_input:
        return tool_input
    if host in ("claude", "codex"):
        try:
            try:
                from stale_binding import flatten_kwargs
            except ModuleNotFoundError:
                from scripts.stale_binding import flatten_kwargs
            return flatten_kwargs(tool_input, "tool_input")
        except Exception:
            return None
    try:
        try:
            from stop_hook_event import _flatten_onboard_tool_args
        except ModuleNotFoundError:
            from scripts.stop_hook_event import _flatten_onboard_tool_args
        return _flatten_onboard_tool_args(tool_input)
    except Exception:
        return None


def _has_slot_bound_proof(tool_input: dict, *, host: str = "agy") -> bool:
    """True if the caller supplied a real session proof (client_session_id/continuity_token)."""
    for field in SLOT_BOUND_PROOF_FIELDS:
        value = tool_input.get(field)
        if value is None:
            continue
        if isinstance(value, str) and not value.strip():
            continue
        return True
    if "kwargs" in tool_input:
        flat = _flatten_proof_input(tool_input, host=host)
        if flat is None:
            return True
        for field in SLOT_BOUND_PROOF_FIELDS:
            value = flat.get(field)
            if value is None:
                continue
            if isinstance(value, str) and not value.strip():
                continue
            return True
    return False


def _agy_claim_turn_mint_guard(data: dict, raw: str, *, kind: str) -> str:
    """Block a second unparented start_session/onboard mint within the same unbound turn.

    Checks both the current turn's transcript (catching completed in-turn mints
    before Stop writes the slot cache, and allowing retries when an earlier
    marked attempt already finished without returning a usable binding) and a
    per-slot flock-guarded turn marker (catching parallel or pre-flush double
    mints).
    """
    turn_boundary_step: int | None = None
    last_transcript_step: int | None = None
    candidates: list[tuple[dict, dict[str, str]]] = []
    failed_attempts: list[dict] = []
    try:
        try:
            from stop_hook_event import (
                _agy_turn_mint_marker_path,
                _inspect_current_turn_agy_onboards_internal,
                resolve_agy_turn_candidates,
            )
        except ModuleNotFoundError:
            from scripts.stop_hook_event import (
                _agy_turn_mint_marker_path,
                _inspect_current_turn_agy_onboards_internal,
                resolve_agy_turn_candidates,
            )

        prior_for_guard: dict | None = None
        prior_inherited = True
        try:
            from _session_lookup import (
                _extract_slot as _g_slot_fn,
                load_authoritative_session_for_hook,
                resolve_proof_session_file as _g_proof_fn,
            )

            auth_rec = load_authoritative_session_for_hook(Path.cwd(), raw) or {}
            g_uuid = str(auth_rec.get("uuid") or "").strip()
            g_csid = str(auth_rec.get("client_session_id") or "").strip()
            if auth_rec.get("prior_process") is True:
                prior_for_guard = auth_rec if g_uuid and g_csid else None
                prior_inherited = True
            elif g_uuid and g_csid:
                prior_for_guard = auth_rec
                prior_inherited = False
                try:
                    from binding_activity import is_idle as _g_idle_fn

                    g_slot = _g_slot_fn(raw)
                    g_pp = _g_proof_fn(g_slot) if g_slot else None
                    if g_pp is not None and _g_idle_fn(g_pp, g_slot, g_uuid, g_csid):
                        prior_inherited = True
                except Exception:
                    pass
        except Exception:
            prior_for_guard = None
            prior_inherited = True
        inspection = _inspect_current_turn_agy_onboards_internal(
            data, workspace=Path.cwd()
        )
        candidates = inspection.candidates
        failed_attempts = inspection.failed_attempts
        turn_boundary_step = inspection.turn_boundary_step
        last_transcript_step = inspection.last_step
        if candidates:
            chosen, _ = resolve_agy_turn_candidates(
                candidates,
                current=prior_for_guard,
                inherited=prior_inherited,
                refusal_steps=inspection.refusal_steps,
            )
            active_cand = (
                None
                if chosen is not None and chosen.get("prior_process") is True
                else chosen
            )
            if active_cand is None and (
                inspection.corrupt_or_gapped
                or inspection.has_partial_eof_write
                or inspection.truncated_without_start
            ):
                active_cand = next(
                    (
                        cand
                        for cand, _meta in candidates
                        if cand.get("_trusted_transcript", True) is True
                        and not cand.get("_superseded_by_in_turn_eviction")
                        and not cand.get("_used_fallback_csid")
                        and not cand.get("_lineage_rejected")
                        and not cand.get("_non_binding")
                        and not cand.get("_explicitly_unproven")
                        and (
                            _meta.get("tool") in ("onboard", "start_session")
                            or cand.get("_positive_mint") is True
                            or cand.get("_server_proven_identity") is True
                        )
                    ),
                    None,
                )
            first_uuid = str((active_cand or {}).get("uuid") or "").strip()
            first_csid = str((active_cand or {}).get("client_session_id") or "").strip()
            if first_uuid and first_csid:
                if (
                    inspection.corrupt_or_gapped
                    or inspection.has_partial_eof_write
                    or inspection.truncated_without_start
                ):
                    return (
                        f"This Antigravity turn already contains a {kind} mint in its "
                        "transcript tail, and the turn start could not be verified from "
                        "the transcript window. A second unparented mint in the same "
                        "turn would create a duplicate identity. Pass "
                        'spawn_reason="subagent" only when spawning a separate subagent.'
                    )
                return (
                    f"This Antigravity turn already minted governance identity "
                    f"agent_uuid {first_uuid} (client_session_id={first_csid}). "
                    f"A second {kind} mint in the same turn would create a duplicate "
                    f"identity. Reuse client_session_id={first_csid} on governance "
                    'calls, or pass spawn_reason="subagent" only when spawning a '
                    "separate subagent."
                )
        if getattr(inspection, "has_contradictory_onboard", False):
            return f'This Antigravity turn already contains a start_session/onboard response with contradictory or ambiguous identity fields, so the hook cannot verify whether an identity was already minted. Finish this turn or reuse the returned client_session_id instead of issuing a second {kind} mint (or pass spawn_reason="subagent" only when spawning a separate subagent).'
    except Exception:
        _agy_turn_mint_marker_path = None  # type: ignore[assignment]

    try:
        from _session_lookup import _extract_slot

        slot = _extract_slot(raw)
    except Exception:
        slot = None
    if not slot:
        return ""

    raw_marker_id = (
        str(data.get("conversationId") or data.get("session_id") or "").strip() or slot
    )
    if _agy_turn_mint_marker_path is not None:
        marker_path = _agy_turn_mint_marker_path(raw_marker_id)
    else:
        safe = "".join(
            (c if c.isalnum() or c in ("-", "_") else "_" for c in raw_marker_id)
        )[:64]
        if (
            "_" not in raw_marker_id
            and len(raw_marker_id) < 64
            and (safe == raw_marker_id)
        ):
            marker_path = (
                Path.home() / ".unitares" / f".agy-turn-mint-{raw_marker_id}.json"
            )
        else:
            digest = hashlib.sha256(raw_marker_id.encode("utf-8")).hexdigest()[:16]
            marker_path = (
                Path.home() / ".unitares" / f".agy-turn-mint-{safe}-{digest}.json"
            )

    tool_call = data.get("toolCall") if isinstance(data.get("toolCall"), dict) else {}
    call_id = str(tool_call.get("id") or "").strip()
    step_idx = data.get("stepIdx")
    now = time.time()

    try:
        marker_path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(
            str(marker_path),
            os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0),
            0o600,
        )
    except OSError:
        return ""

    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            return ""
        getuid = getattr(os, "getuid", None)
        if callable(getuid) and st.st_uid != getuid():
            return ""
        fcntl.flock(fd, fcntl.LOCK_EX)
        os.lseek(fd, 0, os.SEEK_SET)
        superseded_count = sum(
            1
            for _c, _m in candidates
            if _c.get("_superseded_by_in_turn_eviction")
            and _m.get("tool") in ANCHORED_MINT_SUFFIXES
        )
        raw_existing = os.read(fd, 8192).decode("utf-8", errors="replace").strip()
        if raw_existing:
            try:
                existing = json.loads(raw_existing)
            except ValueError:
                existing = None
            if isinstance(existing, dict):
                prev_ts = existing.get("ts")
                prev_boundary = existing.get("turn_boundary_step")
                prev_last_step = existing.get("last_step")
                curr_b_is_int = isinstance(turn_boundary_step, int) and not isinstance(
                    turn_boundary_step, bool
                )
                if (
                    curr_b_is_int
                    and isinstance(prev_boundary, int)
                    and not isinstance(prev_boundary, bool)
                ):
                    new_turn = turn_boundary_step > prev_boundary  # type: ignore[operator]
                elif (
                    prev_boundary is None
                    and curr_b_is_int
                    and isinstance(prev_last_step, int)
                    and not isinstance(prev_last_step, bool)
                ):
                    new_turn = turn_boundary_step > prev_last_step  # type: ignore[operator]
                else:
                    new_turn = False
                fresh = (
                    isinstance(prev_ts, (int, float))
                    and not isinstance(prev_ts, bool)
                    and (now - prev_ts) < _AGY_TURN_MINT_TTL_S
                )
                prev_call_id = str(existing.get("tool_call_id") or "").strip()
                same_call = bool(call_id and prev_call_id and call_id == prev_call_id)
                prev_baseline = existing.get("baseline_failed_count")
                if not isinstance(prev_baseline, int) or prev_baseline < 0:
                    prev_baseline = 0
                mint_failed = [
                    item
                    for item in failed_attempts
                    if item.get("tool") in ANCHORED_MINT_SUFFIXES
                ]
                failed_ids = {
                    str(item.get("call_id") or "").strip()
                    for item in mint_failed
                    if item.get("call_id")
                }
                superseded_ids = {
                    str(_m.get("call_id") or "").strip()
                    for _c, _m in candidates
                    if _c.get("_superseded_by_in_turn_eviction")
                    and _m.get("tool") in ANCHORED_MINT_SUFFIXES
                    and _m.get("call_id")
                }
                if prev_call_id:
                    # When the pending marker has a call ID, require the failed or
                    # superseded in-turn attempt to match that exact call ID.
                    prior_failed = (
                        prev_call_id in failed_ids or prev_call_id in superseded_ids
                    )
                else:
                    prior_failed = len(mint_failed) + superseded_count > prev_baseline
                if fresh and not new_turn and not same_call and not prior_failed:
                    return (
                        "An unparented start_session/onboard mint is already in progress "
                        f"in this Antigravity turn. A second {kind} mint would create a "
                        "duplicate identity before Stop caches the first. Reuse the first "
                        'call\'s client_session_id, or pass spawn_reason="subagent" only '
                        "when spawning a separate subagent."
                    )
        mint_failed_count = (
            sum(
                1
                for item in failed_attempts
                if item.get("tool") in ANCHORED_MINT_SUFFIXES
            )
            + superseded_count
        )
        step_candidates = [
            s
            for s in (step_idx, last_transcript_step)
            if isinstance(s, int) and not isinstance(s, bool)
        ]
        effective_last_step = max(step_candidates) if step_candidates else None
        record = json.dumps(
            {
                "tool_call_id": call_id,
                "step_idx": step_idx,
                "turn_boundary_step": turn_boundary_step,
                "last_step": effective_last_step,
                "baseline_failed_count": mint_failed_count,
                "ts": now,
            },
            separators=(",", ":"),
        ).encode("utf-8")
        os.lseek(fd, 0, os.SEEK_SET)
        os.ftruncate(fd, 0)
        os.write(fd, record)
    except OSError:
        return ""
    finally:
        try:
            os.close(fd)
        except OSError:
            pass
    return ""


def _agy_duplicate_mint_reason(
    tool_input: dict,
    data: dict,
    raw: str,
    *,
    anchor: str,
    binding: dict | None = None,
    binding_idle: bool = False,
    evicted_binding: dict | None = None,
    binding_unresolved: bool = False,
) -> str:
    """Why a start_session/onboard mint would split an agy slot."""
    eff = _flatten_proof_input(tool_input)
    if eff is None:
        return "Refusing start_session/onboard call with unparseable or conflicting kwargs."
    reason = str(eff.get("spawn_reason") or "").strip().lower()
    if reason == "subagent":
        return ""
    if binding_unresolved and evicted_binding is not None:
        rej_u = str(evicted_binding.get("uuid") or "").strip() or "current"
        return f"""The current Antigravity turn's transcript exceeds the scan window after evicting slot binding {rej_u}, so Stop cannot commit a replacement identity until this turn ends. Finish the current turn so Stop records the eviction, then run start_session at the start of the next turn (or pass spawn_reason="subagent" only when spawning a separate subagent)."""
    parent_raw = eff.get("parent_agent_id")
    parent = parent_raw.strip() if isinstance(parent_raw, str) else ""
    has_parent = bool(parent)
    has_deliberate_reason = reason in DELIBERATE_SPAWN_REASONS
    is_force_new = _truthy(eff.get("force_new"))
    # On start_session/onboard, only client_session_id or continuity_token
    # proves session resume; agent_id/agent_uuid alone still mints/name-claims.
    has_session_proof = _has_slot_bound_proof(tool_input)
    is_anchor_resume = bool(
        anchor
        and not is_force_new
        and not _blocks_auto_injection(tool_input)
        and not has_parent
        and not reason
        and "orchestrated" not in eff
        and "resume" not in eff
    )
    kind = "force_new" if is_force_new else "bare start_session/onboard"
    if binding is not None:
        sess = {} if binding_idle else binding
    else:
        sess = _current_slot_binding(raw, idle_is_inherited=True)
    uuid = str(sess.get("uuid") or "").strip()
    csid = str(sess.get("client_session_id") or "").strip()
    if uuid and csid:
        origin = str(sess.get("onboard_origin") or "").strip() or "unknown"
        if has_parent and parent != uuid:
            return (
                f"This Antigravity slot is already bound to governance as agent_uuid {uuid} "
                f"(onboard_origin={origin}), so parent_agent_id={parent} does not match "
                f"the active slot owner. Reuse client_session_id={csid} on governance calls "
                '(or omit it so the hook injects it). Pass spawn_reason="subagent" only '
                "when spawning a separate subagent."
            )
        if (has_parent and parent == uuid and has_deliberate_reason) or (
            not has_parent and reason in ("dispatch", "dialectic_reviewer")
        ):
            return ""
        if not is_force_new and (has_session_proof or is_anchor_resume):
            return ""
        return (
            f"This Antigravity slot is already bound to governance as agent_uuid {uuid} "
            f"(onboard_origin={origin}). A {kind} mint would create a second identity for "
            f"the same conversation. Reuse client_session_id={csid} (or omit it and let "
            "the hook inject it on governance calls). Only pass "
            'spawn_reason="subagent" when spawning a separate subagent.'
        )
    if not is_force_new and (has_session_proof or is_anchor_resume):
        return ""
    if not binding:
        in_turn_evicted = evicted_binding is not None
        if in_turn_evicted:
            auth_rec = dict(evicted_binding or {})
        else:
            try:
                from _session_lookup import load_authoritative_session_for_hook

                auth_rec = load_authoritative_session_for_hook(Path.cwd(), raw) or {}
            except Exception:
                auth_rec = {}
        rej_uuid = str(auth_rec.get("uuid") or "").strip()
        rej_csid = str(auth_rec.get("client_session_id") or "").strip()
        if (
            auth_rec.get("prior_process") is True
            and str(auth_rec.get("prior_process_reason") or "").strip()
            == "server_rejected"
            and rej_uuid
            and rej_csid
        ):
            if binding_unresolved:
                return f"""The current Antigravity turn's transcript exceeds the scan window on server_rejected slot {rej_uuid}, so Stop cannot commit a replacement identity until this turn ends. Finish the current turn and run start_session at the start of the next turn (or pass spawn_reason="subagent" only when spawning a separate subagent)."""
            if has_parent:
                if parent != rej_uuid:
                    return f'Slot binding {rej_uuid} is marked server_rejected, so parent_agent_id={parent} does not match the evicted slot owner. Pass parent_agent_id="{rej_uuid}" with spawn_reason="explicit", or pass spawn_reason="subagent" only when spawning a separate subagent.'
                if reason not in (
                    "explicit",
                    "compaction",
                    "dispatch",
                    "dialectic_reviewer",
                ):
                    return f'Recovery on server_rejected slot {rej_uuid} with parent_agent_id="{rej_uuid}" requires an explicit lineage spawn_reason ("explicit", "compaction", "dispatch", or "dialectic_reviewer") so Stop caches the successor binding.'
            else:
                if not in_turn_evicted:
                    try:
                        try:
                            from stale_binding import (
                                current_host_process_anchor as _rej_anchor_fn,
                            )
                        except ModuleNotFoundError:
                            from scripts.stale_binding import (
                                current_host_process_anchor as _rej_anchor_fn,
                            )
                        cur_host_anchor = _rej_anchor_fn()
                    except Exception:
                        cur_host_anchor = ""
                    slot_matches_live_rejection = (
                        str(auth_rec.get("rejected_binding") or "").strip()
                        == f"{rej_uuid}:{rej_csid}"
                        and bool(cur_host_anchor)
                        and (
                            str(auth_rec.get("rejected_host_proc") or "").strip()
                            == cur_host_anchor
                        )
                    )
                    if not slot_matches_live_rejection:
                        return f'Slot binding {rej_uuid} was marked server_rejected under a prior or unverified host process, so an unparented mint would not be cached for this Antigravity slot. Pass explicit lineage with start_session(force_new=true, parent_agent_id="{rej_uuid}", spawn_reason="explicit").'
                if reason not in ("", "new_session"):
                    return f'Unparented recovery on server_rejected slot {rej_uuid} does not accept spawn_reason="{reason}" without parent_agent_id (Stop recovery would refuse to cache it). Omit spawn_reason (or pass spawn_reason="new_session"), or declare lineage with start_session(force_new=true, parent_agent_id="{rej_uuid}", spawn_reason="explicit").'
    if (has_parent and has_deliberate_reason) or (
        not has_parent and reason in ("dispatch", "dialectic_reviewer")
    ):
        return ""
    return _agy_claim_turn_mint_guard(data, raw, kind=kind)


def _handle_agy_mint_call(
    mint_args: dict,
    data: dict,
    raw: str,
    *,
    proof_check_args: dict | None = None,
    binding: dict | None = None,
    binding_idle: bool = False,
    proof_binding: dict | None = None,
    evicted_binding: dict | None = None,
    binding_unresolved: bool = False,
) -> tuple[dict | None, dict | None]:
    """Evaluate a direct or use_tool-wrapped start_session/onboard call for agy.

    Returns ``(deny_output, updated_mint_args)``.
    """
    eff_mint_pre = _flatten_proof_input(mint_args)
    mint_is_sub = bool(
        isinstance(eff_mint_pre, dict)
        and (
            str(eff_mint_pre.get("spawn_reason") or "").strip().lower()
            in DELIBERATE_SPAWN_REASONS
            or bool(str(eff_mint_pre.get("parent_agent_id") or "").strip())
        )
    )
    mismatch = _foreign_slot_proof_reason(
        mint_args if proof_check_args is None else proof_check_args,
        raw,
        binding=binding if proof_binding is None else proof_binding,
        binding_idle=binding_idle,
        allow_subagent_proof=mint_is_sub,
    )
    if mismatch:
        return _deny_output(mismatch, host="agy"), None
    anchor = _env_anchor()
    duplicate = _agy_duplicate_mint_reason(
        mint_args,
        data,
        raw,
        anchor=anchor,
        binding=binding,
        binding_idle=binding_idle,
        evicted_binding=evicted_binding,
        binding_unresolved=binding_unresolved,
    )
    if duplicate:
        return _deny_output(duplicate, host="agy"), None
    eff_mint = _flatten_proof_input(mint_args)
    if eff_mint is None:
        return (
            _deny_output(
                "Refusing start_session/onboard call with unparseable or conflicting kwargs.",
                host="agy",
            ),
            None,
        )
    if (
        anchor
        and not _truthy(eff_mint.get("force_new"))
        and not _blocks_auto_injection(mint_args)
        and not eff_mint.get("parent_agent_id")
        and not eff_mint.get("spawn_reason")
        and "orchestrated" not in eff_mint
        and "resume" not in eff_mint
    ):
        updated_mint = dict(mint_args)
        updated_mint["client_session_id"] = anchor
        updated_mint["orchestrated"] = True
        return None, updated_mint
    return None, None


_SERVER_FORWARDED_USE_TOOL_FIELDS = (
    "client_session_id",
    "continuity_token",
    "agent_id",
)
_AGENT_ID_FILTER_OR_TARGET_TOOLS = frozenset(
    {
        "bind_session",
        "search_knowledge_graph",
        "search_shared_memory",
        "dialectic",
        "request_review",
        "request_dialectic_review",
        "submit_thesis",
        "submit_antithesis",
        "submit_synthesis",
        "get_dialectic_session",
        "list_dialectic_sessions",
        "agent",
        "archive_agent",
        "delete_agent",
        "list_agents",
        "detect_stuck_agents",
        "archive_old_test_agents",
        "operator_resume_agent",
        "dashboard",
    }
)
_KNOWLEDGE_BROWSE_ACTIONS = frozenset({"search", "list", "stats", "details", "get"})


def _gateway_target_treats_agent_id_as_filter_or_target(outer_input, inner_flat):
    target = _extract_agy_gateway_inner_tool(outer_input)
    if target in _AGENT_ID_FILTER_OR_TARGET_TOOLS:
        return True
    if target == "knowledge":
        return (
            str(inner_flat.get("action") or "").strip().casefold()
            in _KNOWLEDGE_BROWSE_ACTIONS
        )
    return False


def _merge_agy_gateway_inner_args(
    outer_input: dict, inner_args: dict, *, server_forwarded_only: bool = False
) -> dict | None:
    """Merge outer ``use_tool`` proof into ``inner_args`` and flatten ``kwargs``; None on conflict."""
    try:
        try:
            from stop_hook_event import _flatten_onboard_tool_args
        except ModuleNotFoundError:
            from scripts.stop_hook_event import _flatten_onboard_tool_args
        outer_flat = _flatten_onboard_tool_args(outer_input)
        inner_flat = _flatten_onboard_tool_args(inner_args)
    except Exception:
        outer_flat = dict(outer_input)
        inner_flat = dict(inner_args)
    if outer_flat is None or inner_flat is None:
        return None
    skip_agent_id = _gateway_target_treats_agent_id_as_filter_or_target(
        outer_input, inner_flat
    )
    for field in PROOF_FIELDS:
        if field == "agent_id" and skip_agent_id:
            continue
        v_outer = outer_flat.get(field)
        v_inner = inner_flat.get(field)
        has_outer = v_outer is not None and not (
            isinstance(v_outer, str) and not v_outer.strip()
        )
        has_inner = v_inner is not None and not (
            isinstance(v_inner, str) and not v_inner.strip()
        )
        if has_outer and has_inner:
            if (
                not isinstance(v_outer, str)
                or not isinstance(v_inner, str)
                or v_outer.strip() != v_inner.strip()
            ):
                return None
    merged = dict(inner_flat)
    copy_fields = (
        _SERVER_FORWARDED_USE_TOOL_FIELDS if server_forwarded_only else PROOF_FIELDS
    )
    for field in copy_fields:
        if field == "agent_id" and skip_agent_id:
            continue
        v_outer = outer_flat.get(field)
        has_outer = v_outer is not None and not (
            isinstance(v_outer, str) and not v_outer.strip()
        )
        if not has_outer:
            continue
        if server_forwarded_only:
            if field not in merged:
                merged[field] = v_outer
        else:
            v_merged = merged.get(field)
            has_merged = v_merged is not None and not (
                isinstance(v_merged, str) and not v_merged.strip()
            )
            if not has_merged:
                merged[field] = v_outer
    return merged


def _peel_kwargs_only(tool_input):
    cur = tool_input
    for _ in range(2):
        if not isinstance(cur, dict):
            return None
        if "arguments" in cur or "args" in cur or "kwargs" not in cur:
            return cur
        raw_kw = cur.get("kwargs")
        if isinstance(raw_kw, dict):
            cur = raw_kw
        elif isinstance(raw_kw, str):
            if not raw_kw.strip():
                return {}
            try:
                parsed_kw = json.loads(raw_kw)
            except ValueError:
                return None
            if not isinstance(parsed_kw, dict):
                return None
            cur = parsed_kw
        else:
            return None
    if (
        isinstance(cur, dict)
        and "kwargs" in cur
        and "arguments" not in cur
        and "args" not in cur
    ):
        return None
    return cur if isinstance(cur, dict) else None


def _extract_agy_gateway_inner_tool(tool_input):
    outer_flat = None
    try:
        try:
            from stop_hook_event import _flatten_onboard_tool_args
        except ModuleNotFoundError:
            from scripts.stop_hook_event import _flatten_onboard_tool_args
        outer_flat = _flatten_onboard_tool_args(tool_input)
    except Exception:
        outer_flat = None
    peeled = _peel_kwargs_only(tool_input)
    raw_gw_name = None
    for cand_map in (outer_flat, tool_input, peeled):
        if isinstance(cand_map, dict):
            val = cand_map.get("tool_name") or cand_map.get("name")
            if isinstance(val, str) and val.strip():
                raw_gw_name = val
                break
    if not (isinstance(raw_gw_name, str) and raw_gw_name.strip()):
        return ""
    raw_clean = raw_gw_name.strip()
    try:
        try:
            from stop_hook_event import _normalize_agy_gateway_tool_name
        except ModuleNotFoundError:
            from scripts.stop_hook_event import _normalize_agy_gateway_tool_name
        norm = _normalize_agy_gateway_tool_name(raw_clean)
    except Exception:
        norm = raw_clean.casefold()
    for h in ("agy", "claude", "codex"):
        suf = governance_tool_suffix(norm, host=h)
        if suf:
            norm = suf.casefold()
            break
    if norm.startswith("mcp_unitares_"):
        norm = norm[len("mcp_unitares_") :]
    return norm


def _parse_agy_gateway_args(tool_input: dict) -> tuple[dict | None, bool, str]:
    """Return ``(inner_args_or_None, was_json_str, key)`` for ``use_tool`` (None fails closed)."""
    pre_was_str = False
    pre_field_key = ""
    source_map: dict = tool_input
    if "kwargs" in tool_input:
        peeled = (
            _peel_kwargs_only(tool_input)
            if "arguments" not in tool_input and "args" not in tool_input
            else tool_input
        )
        if isinstance(peeled, dict):
            pre_field_key = (
                "arguments" if "arguments" in peeled or "args" not in peeled else "args"
            )
            if isinstance(peeled.get(pre_field_key), str):
                pre_was_str = True
        try:
            try:
                from stop_hook_event import _flatten_onboard_tool_args
            except ModuleNotFoundError:
                from scripts.stop_hook_event import _flatten_onboard_tool_args
            outer_flat = _flatten_onboard_tool_args(tool_input)
        except Exception:
            outer_flat = None
        if outer_flat is None:
            return (None, pre_was_str, pre_field_key or "arguments")
        source_map = outer_flat
    field_key = (
        pre_field_key
        if pre_field_key
        else "arguments"
        if "arguments" in source_map or "args" not in source_map
        else "args"
    )
    raw_inner = source_map.get(field_key)
    if raw_inner is None:
        return {}, pre_was_str, field_key
    if isinstance(raw_inner, dict):
        return raw_inner, pre_was_str, field_key
    if isinstance(raw_inner, str):
        if not raw_inner.strip():
            return {}, True, field_key
        try:
            parsed = json.loads(raw_inner)
        except ValueError:
            return None, True, field_key
        if isinstance(parsed, dict):
            return parsed, True, field_key
    return None, pre_was_str, field_key


def _set_in_kwargs_chain(container, field_key, encoded_inner, *, _depth=0):
    if _depth > 2:
        return None
    updated = dict(container)
    if field_key in container or "kwargs" not in container:
        updated[field_key] = encoded_inner
        return updated
    raw_kw = container.get("kwargs")
    if isinstance(raw_kw, dict):
        rewritten_kw = _set_in_kwargs_chain(
            raw_kw, field_key, encoded_inner, _depth=_depth + 1
        )
        if rewritten_kw is None:
            return None
        updated["kwargs"] = rewritten_kw
        return updated
    if isinstance(raw_kw, str):
        kw_dict = json.loads(raw_kw) if raw_kw.strip() else {}
        if not isinstance(kw_dict, dict):
            return None
        rewritten_kw = _set_in_kwargs_chain(
            kw_dict, field_key, encoded_inner, _depth=_depth + 1
        )
        if rewritten_kw is None:
            return None
        updated["kwargs"] = json.dumps(rewritten_kw)
        return updated
    return None


def _rewrite_agy_gateway_outer_with_inner(
    tool_input, updated_inner, *, field_key, inner_was_str
):
    encoded_inner = json.dumps(updated_inner) if inner_was_str else updated_inner
    if field_key not in tool_input and "kwargs" in tool_input:
        rewritten = _set_in_kwargs_chain(tool_input, field_key, encoded_inner)
        if rewritten is not None:
            return rewritten
    updated_outer = dict(tool_input)
    updated_outer[field_key] = encoded_inner
    return updated_outer


_AGY_UNREADABLE_DENY_SUFFIXES = (
    ANCHORED_MINT_SUFFIXES
    | IDENTITY_ASSERT_SUFFIXES
    | GATEWAY_SUFFIXES
    | PROOF_GUARD_SUFFIXES
)


def _agy_unreadable_identity_reason(data: dict) -> str | None:
    """Why a call_mcp_tool identity call whose ``Arguments`` can't be read is denied.

    _extract_agy_call returns no target when ``Arguments`` is not an object
    (or JSON text of one), so without this check such a call would fall
    through to plain ``allow`` with its mint/identity guards skipped. The
    use_tool gateway route already denies unparseable inner arguments; this
    gives a direct call_mcp_tool the same treatment. use_tool itself is
    included because its target cannot be seen. Other governance tools and
    other servers keep the neutral path.
    """
    tool_call = data.get("toolCall")
    if not isinstance(tool_call, dict):
        return None
    if str(tool_call.get("name") or "").strip() != "call_mcp_tool":
        return None
    raw_args = tool_call.get("args")
    if not isinstance(raw_args, dict):
        return None
    server = _unwrap_agy_scalar(raw_args.get("ServerName")).strip().casefold()
    tool = _unwrap_agy_scalar(raw_args.get("ToolName")).strip().casefold()
    if server not in governance_server_aliases("agy"):
        return None
    if tool not in _AGY_UNREADABLE_DENY_SUFFIXES:
        return None
    return (
        f"Refusing {tool} with unreadable Arguments: the identity guards cannot "
        "inspect it. Pass Arguments as a JSON object."
    )


def _agy_effective_binding(data: dict, raw: str) -> tuple[dict, str]:
    """Resolve the effective binding for this Antigravity slot once.

    Evaluates the slot cache together with any verified slot-bound current-turn
    transcript using Stop's chronological selection rules so PreToolUse and
    Stop agree on Turn-1 mints, idle-slot replacements, same-turn declared
    handoffs, and same-UUID resumes.

    Returns ``(binding, state)`` where ``state`` is:
    - ``"live"``: live (non-idle, non-prior_process) slot cache binding with no
      in-turn replacement; used for validation, guards, and auto-injection.
    - ``"turn_transcript"``: binding established or advanced in the current
      turn (Turn 1 before Stop persists the slot file, resumed turn after an
      idle/prior_process cache, or same-turn declared handoff / UUID resume);
      used for validation, guards, and auto-injection.
    - ``"idle"``: slot cache exists and is not marked ``prior_process``, but is
      idle past the session TTL with no current-turn replacement; still guards
      against foreign proof and bare identity(), but is NOT auto-injected.
    - ``"truncated"``: the current turn exceeded the 2 MiB transcript scan
      window without reaching its boundary (and without a visible live-slot
      match or lineage switch) or hit a corrupt/gapped transcript; withholds
      auto-injection, refuses explicit slot-bound proofs while ownership is
      unresolved, and retains any live cached binding for bare-identity and
      duplicate-mint guards.
    - ``"truncated_idle"``: same incomplete-turn safeguard over an idle cache;
      withholds auto-injection, refuses explicit slot-bound proofs while
      ownership is unresolved, and retains bare-identity protection.
    - ``"conflicting_slot"``: payload carries disagreeing ``conversationId`` and
      ``session_id`` values; withholds auto-injection and refuses identity
      mints, assertions, or explicit slot-bound proofs.
    - ``"none"``: no usable or idle binding found.
    """
    binding, state, _evicted = _agy_effective_binding_with_eviction(data, raw)
    if "_in_turn_subagent_proofs" in binding:
        binding = {k: v for k, v in binding.items() if k != "_in_turn_subagent_proofs"}
    return binding, state


def _agy_effective_binding_with_eviction(data, raw, *, in_flight_tool_suffix=""):
    binding, state, evicted, _slot, _cid, _lstep, _tfp = (
        _agy_effective_binding_with_meta(
            data, raw, in_flight_tool_suffix=in_flight_tool_suffix
        )
    )
    return (binding, state, evicted)


def _agy_effective_binding_with_meta(data, raw, *, in_flight_tool_suffix=""):
    try:
        from stop_hook_event import _has_conflicting_agy_slot_ids
    except ModuleNotFoundError:
        from scripts.stop_hook_event import _has_conflicting_agy_slot_ids
    if _has_conflicting_agy_slot_ids(data):
        return {}, "conflicting_slot", None, "", "", None, ""
    raw_tc = data.get("toolCall") if isinstance(data.get("toolCall"), dict) else {}
    raw_if_id = (
        raw_tc.get("id")
        or raw_tc.get("toolUseId")
        or data.get("tool_use_id")
        or data.get("toolUseId")
        or ""
    )
    in_flight_call_id = raw_if_id.strip() if isinstance(raw_if_id, str) else ""
    last_step = None
    turn_fp = ""
    slot_str = ""

    def _ret_ag(b_d, st_s, ev_d=None):
        return (b_d, st_s, ev_d, slot_str, in_flight_call_id, last_step, turn_fp)

    cached: dict = {}
    prior_cached: dict = {}
    is_live_cache = False
    is_idle_cache = False
    slot: str | None = None
    try:
        from _session_lookup import (
            _extract_slot,
            colliding_slot_owner_for_hook,
            load_authoritative_session_for_hook,
            resolve_proof_session_file,
        )

        slot = _extract_slot(raw)
        colliding_owner = colliding_slot_owner_for_hook(raw)
        if colliding_owner:
            return {}, f"colliding_slot:{colliding_owner}", None, "", "", None, ""
        auth_cached = load_authoritative_session_for_hook(Path.cwd(), raw) or {}
        raw_uuid, raw_csid = (
            auth_cached.get("uuid"),
            auth_cached.get("client_session_id"),
        )
        uuid = raw_uuid.strip() if isinstance(raw_uuid, str) else ""
        csid = raw_csid.strip() if isinstance(raw_csid, str) else ""
        if auth_cached.get("prior_process") is True:
            prior_cached = auth_cached if uuid and csid else {}
        elif uuid and csid:
            cached = auth_cached
            try:
                from binding_activity import is_idle

                proof_path = resolve_proof_session_file(slot) if slot else None
                if proof_path is not None and is_idle(proof_path, slot, uuid, csid):
                    is_idle_cache = True
            except Exception:
                pass
            if not is_idle_cache:
                is_live_cache = True
    except Exception:
        cached = {}
        prior_cached = {}
        is_live_cache = False
        is_idle_cache = False
        slot = None

    slot_str = str(
        data.get("conversationId") or data.get("session_id") or (slot or "")
    ).strip()
    if slot:
        try:
            try:
                from stop_hook_event import (
                    _inspect_current_turn_agy_onboards_internal,
                    resolve_agy_turn_candidates,
                )
            except ModuleNotFoundError:
                from scripts.stop_hook_event import (
                    _inspect_current_turn_agy_onboards_internal,
                    resolve_agy_turn_candidates,
                )

            inspection = _inspect_current_turn_agy_onboards_internal(
                data,
                require_slot_bound=True,
                slot_already_live=is_live_cache,
                in_flight_call_id=in_flight_call_id,
                in_flight_tool_suffix=in_flight_tool_suffix,
                include_turn_mint_marker=False,
            )
            last_step = inspection.last_step
            turn_fp = inspection.turn_fp
            in_turn_sub_pairs = tuple(getattr(inspection, "subagent_proofs", ()) or ())

            def _attach_sub(b_rec):
                if not b_rec or not in_turn_sub_pairs:
                    return b_rec
                bu = str(b_rec.get("uuid") or "").strip()
                bc = str(b_rec.get("client_session_id") or "").strip()
                smap = {
                    sc: su
                    for (sc, su) in in_turn_sub_pairs
                    if sc and su and (sc != bc) and (su != bu)
                }
                return {**b_rec, "_in_turn_subagent_proofs": smap} if smap else b_rec

            prior_is_rejected = bool(
                prior_cached.get("prior_process") is True
                and str(prior_cached.get("prior_process_reason") or "").strip()
                == "server_rejected"
            )
            if inspection.corrupt_or_gapped:
                if is_live_cache and cached:
                    return _ret_ag(cached, "truncated")
                if is_idle_cache and cached:
                    return _ret_ag(cached, "truncated_idle")
                return _ret_ag(
                    {}, "truncated", prior_cached if prior_is_rejected else None
                )
            candidates = inspection.candidates
            refusal_steps = inspection.refusal_steps
            if inspection.truncated_without_start:
                # On a live slot, a declared lineage switch, same-UUID CSID
                # rotation, or exact cache match visible inside the 2 MiB tail
                # window is authoritative (matching Stop's recovery rules).
                if (
                    (is_live_cache or is_idle_cache)
                    and cached
                    and (candidates or refusal_steps)
                ):
                    chosen, matched = resolve_agy_turn_candidates(
                        candidates,
                        current=cached,
                        inherited=not is_live_cache,
                        slot=slot,
                        truncated_without_start=True,
                        refusal_steps=refusal_steps,
                        return_in_turn_eviction=not is_live_cache,
                    )
                    if chosen and chosen.get("prior_process") is True:
                        return _ret_ag({}, "truncated", chosen)
                    if (
                        chosen
                        and str(chosen.get("uuid") or "").strip()
                        and str(chosen.get("client_session_id") or "").strip()
                    ):
                        return _ret_ag(_attach_sub(chosen), "turn_transcript")
                    if matched:
                        return _ret_ag(
                            _attach_sub(cached),
                            "live" if is_live_cache else "turn_transcript",
                        )
                elif (
                    not is_live_cache
                    and not is_idle_cache
                    and (candidates or refusal_steps)
                ):
                    chosen_tr, _ = resolve_agy_turn_candidates(
                        candidates,
                        current=prior_cached or None,
                        inherited=True,
                        slot=slot,
                        truncated_without_start=True,
                        refusal_steps=refusal_steps,
                        return_in_turn_eviction=True,
                    )
                    if chosen_tr and chosen_tr.get("prior_process") is True:
                        return _ret_ag({}, "truncated", chosen_tr)
                if is_live_cache and cached:
                    return _ret_ag(_attach_sub(cached), "truncated")
                if is_idle_cache and cached:
                    return _ret_ag(_attach_sub(cached), "truncated_idle")
                return _ret_ag(
                    {}, "truncated", prior_cached if prior_is_rejected else None
                )
            if candidates or ((is_live_cache or is_idle_cache) and refusal_steps):
                chosen, matched = resolve_agy_turn_candidates(
                    candidates,
                    current=cached
                    if (is_live_cache or is_idle_cache)
                    else (prior_cached or None),
                    inherited=not is_live_cache,
                    slot=slot,
                    refusal_steps=refusal_steps,
                    return_in_turn_eviction=True,
                )
                if chosen and chosen.get("prior_process") is True:
                    return _ret_ag({}, "none", chosen)
                if (
                    chosen
                    and str(chosen.get("uuid") or "").strip()
                    and str(chosen.get("client_session_id") or "").strip()
                ):
                    return _ret_ag(_attach_sub(chosen), "turn_transcript")
                if matched and (is_live_cache or is_idle_cache) and cached:
                    return _ret_ag(
                        _attach_sub(cached),
                        "live" if is_live_cache else "turn_transcript",
                    )
            if is_live_cache and cached:
                return _ret_ag(_attach_sub(cached), "live")
            if is_idle_cache and cached:
                return _ret_ag(_attach_sub(cached), "idle")
        except Exception:
            if is_live_cache and cached:
                return _ret_ag(cached, "truncated")
            if is_idle_cache and cached:
                return _ret_ag(cached, "truncated_idle")
            return _ret_ag({}, "truncated")

    if is_live_cache and cached:
        return _ret_ag(cached, "live")
    if is_idle_cache and cached:
        return _ret_ag(cached, "idle")
    return _ret_ag({}, "none")


def _truncated_proof_reason(tool_input: dict, *, binding: dict) -> str | None:
    """Refuse explicit slot-bound proof when an incomplete turn leaves ownership unresolved."""
    flat = _flatten_proof_input(tool_input)
    if flat is None:
        return "Refusing UNITARES governance call with unparseable or conflicting kwargs while turn ownership is unresolved."
    inspect_map = flat
    for field in SLOT_BOUND_PROOF_FIELDS:
        value = inspect_map.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            continue
        uuid = str(binding.get("uuid") or "").strip()
        slot_note = f" (last cached agent_uuid {uuid})" if uuid else ""
        return (
            f"Refusing {field} because the current Antigravity turn's transcript "
            f"is incomplete or exceeds the scan window{slot_note}, so active slot "
            "ownership cannot be verified right now. Omit explicit proof on "
            "driver calls until Stop commits the turn's binding, or start a "
            'separate subagent session with spawn_reason="subagent".'
        )
    return None


def _decide_agy(data: dict, raw: str) -> dict:
    """Return Antigravity PreToolUse JSON output (always includes decision)."""
    allow = {"decision": "allow"}
    suffix, tool_input, is_call_mcp_tool, args_was_str = _extract_agy_call(data)
    if suffix is None or tool_input is None:
        unreadable = _agy_unreadable_identity_reason(data)
        if unreadable:
            return _deny_output(unreadable, host="agy")
        return allow
    if (
        suffix not in INJECT_SUFFIXES
        and suffix not in ANCHORED_MINT_SUFFIXES
        and suffix not in IDENTITY_ASSERT_SUFFIXES
        and suffix not in PROOF_GUARD_SUFFIXES
    ):
        return allow

    everything = _subagent_release_reason(data, suffix, tool_input)
    if everything:
        return _deny_output(everything, host="agy")

    eff_in_flight_suffix = suffix
    gw_parsed_inner_args: dict | None = None
    gw_norm_inner_tool = ""
    if suffix in GATEWAY_SUFFIXES:
        gw_parsed_inner_args, _, _ = _parse_agy_gateway_args(tool_input)
        gw_norm_inner_tool = _extract_agy_gateway_inner_tool(tool_input)
        if gw_norm_inner_tool and gw_norm_inner_tool != "use_tool":
            eff_in_flight_suffix = gw_norm_inner_tool
    is_agy_sub_evt = (
        bool(str(data.get("agent_id") or "").strip())
        or os.environ.get("UNITARES_ORCHESTRATED_SUBAGENT") == "1"
    )
    (
        binding,
        binding_state,
        evicted_binding,
        obs_slot,
        obs_call_id,
        obs_last_step,
        obs_turn_fp,
    ) = _agy_effective_binding_with_meta(
        data, raw, in_flight_tool_suffix=eff_in_flight_suffix
    )
    if binding_state.startswith("colliding_slot:") and (not is_agy_sub_evt):
        owner_cid = binding_state.split(":", 1)[1]
        safe_owner_cid = _safe_owner_label(owner_cid)
        caller_agy_id = str(
            data.get("conversationId") or data.get("session_id") or ""
        ).strip()
        collide_msg = (
            f"Refusing driver slot identity or proof call because sanitized slot cache for '{safe_owner_cid}' is an unstamped pre-upgrade binding lacking host_session_id; ask the operator to inspect or clear the legacy slot cache (session_cache.py clear session --slot '{safe_owner_cid}')."
            if owner_cid == caller_agy_id
            else f"Refusing driver slot identity or proof call because sanitized slot cache is currently owned by active conversation '{safe_owner_cid}'."
        )
        return (
            _deny_output(collide_msg, host="agy")
            if _is_colliding_driver_slot_call(
                suffix, tool_input, inner_tool=gw_norm_inner_tool
            )
            else allow
        )
    if binding_state == "conflicting_slot":
        ambiguous_msg = (
            "Refusing governance identity or proof call because hook payload "
            "carries conflicting conversationId and session_id."
        )
        if (
            suffix in ANCHORED_MINT_SUFFIXES
            or suffix in IDENTITY_ASSERT_SUFFIXES
            or suffix in PROOF_GUARD_SUFFIXES
        ):
            return _deny_output(ambiguous_msg, host="agy")
        if _has_slot_bound_proof(tool_input):
            return _deny_output(ambiguous_msg, host="agy")
        if suffix in GATEWAY_SUFFIXES:
            inner_tool = gw_norm_inner_tool
            inner_args, _, _ = _parse_agy_gateway_args(tool_input)
            if (
                inner_tool in ANCHORED_MINT_SUFFIXES
                or inner_tool in IDENTITY_ASSERT_SUFFIXES
                or inner_tool in PROOF_GUARD_SUFFIXES
                or inner_args is None
                or _has_slot_bound_proof(inner_args)
            ):
                return _deny_output(ambiguous_msg, host="agy")
    if suffix in PROOF_GUARD_SUFFIXES:
        if _flatten_proof_input(tool_input) is None:
            return _deny_output(
                "Refusing bind_session call with unparseable or conflicting kwargs.",
                host="agy",
            )
        return allow
    binding_idle = binding_state in ("idle", "truncated_idle")
    binding_unresolved = binding_state in ("truncated", "truncated_idle")
    can_inject = binding_state in ("live", "turn_transcript")
    proof_binding = binding

    def _check_agy_id_assert(t_name: str, fwd_args: dict, prf_args: dict) -> dict:
        if binding_unresolved:
            if (
                evicted_binding is not None
                and t_name == "identity"
                and _identity_call_mints_without_proof(fwd_args)
            ):
                rej_u = str(evicted_binding.get("uuid") or "").strip() or "current"
                return _deny_output(
                    f"The current Antigravity turn's transcript exceeds the scan window after evicting slot binding {rej_u}, so Stop cannot commit a replacement identity until this turn ends. Finish the current turn so Stop records the eviction, then mint at the start of the next turn.",
                    host="agy",
                )
            trunc_err = _truncated_proof_reason(prf_args, binding=binding)
            if trunc_err:
                return _deny_output(trunc_err, host="agy")
        for err_msg in (
            _foreign_slot_proof_reason(
                prf_args, raw, binding=proof_binding, binding_idle=binding_idle
            ),
            _agy_rejected_slot_identity_mint_reason(
                fwd_args, raw, binding=binding, evicted_binding=evicted_binding
            ),
            _proofless_identity_reason(fwd_args, raw, binding=binding),
        ):
            if err_msg:
                return _deny_output(err_msg, host="agy")
        return allow

    if suffix in GATEWAY_SUFFIXES:
        inner_tool = gw_norm_inner_tool
        inner_args, inner_was_str, inner_key = _parse_agy_gateway_args(tool_input)
        merged_inner = (
            _merge_agy_gateway_inner_args(tool_input, inner_args)
            if isinstance(inner_args, dict)
            else None
        )
        forwarded_inner = (
            _merge_agy_gateway_inner_args(
                tool_input, inner_args, server_forwarded_only=True
            )
            if isinstance(inner_args, dict)
            else None
        )
        if inner_tool in ANCHORED_MINT_SUFFIXES:
            if inner_args is None or merged_inner is None or forwarded_inner is None:
                return _deny_output(
                    "Refusing use_tool identity mint with unparseable or conflicting arguments.",
                    host="agy",
                )
            if binding_unresolved:
                trunc_err = _truncated_proof_reason(merged_inner, binding=binding)
                if trunc_err:
                    return _deny_output(trunc_err, host="agy")
            deny_resp, updated_mint = _handle_agy_mint_call(
                forwarded_inner,
                data,
                raw,
                proof_check_args=merged_inner,
                binding=binding,
                binding_idle=binding_idle,
                proof_binding=proof_binding,
                evicted_binding=evicted_binding,
                binding_unresolved=binding_unresolved,
            )
            if deny_resp is not None:
                return deny_resp
            if updated_mint is not None:
                updated_outer = _rewrite_agy_gateway_outer_with_inner(
                    tool_input,
                    updated_mint,
                    field_key=inner_key,
                    inner_was_str=inner_was_str,
                )
                return _hook_output(
                    updated_outer,
                    "agy",
                    is_call_mcp_tool=is_call_mcp_tool,
                    args_was_str=args_was_str,
                )
            return allow
        if inner_tool in IDENTITY_ASSERT_SUFFIXES:
            if inner_args is None or merged_inner is None or forwarded_inner is None:
                return _deny_output(
                    "Refusing use_tool identity call with unparseable or conflicting arguments.",
                    host="agy",
                )
            return _check_agy_id_assert(inner_tool, forwarded_inner, merged_inner)
        if inner_tool in PROOF_GUARD_SUFFIXES:
            if inner_args is None or merged_inner is None:
                return _deny_output(
                    "Refusing use_tool bind_session call with unparseable or conflicting arguments.",
                    host="agy",
                )
            return allow
        if inner_args is None or merged_inner is None:
            if isinstance(inner_args, dict) and merged_inner is None:
                return _deny_output(
                    "Refusing use_tool call with conflicting outer and inner identity proof.",
                    host="agy",
                )
            if _carries_proof(tool_input):
                return _deny_output(
                    "Refusing use_tool call with unparseable or conflicting identity arguments.",
                    host="agy",
                )
            return allow
        gw_injectable = _gateway_target_injectable(tool_input)
        if binding_unresolved:
            trunc_err = _truncated_proof_reason(merged_inner, binding=binding)
            if trunc_err:
                return _deny_output(trunc_err, host="agy")
        mismatch = _foreign_slot_proof_reason(
            merged_inner,
            raw,
            auto_inject=can_inject and gw_injectable,
            binding=proof_binding,
            binding_idle=binding_idle,
        )
        if mismatch:
            return _deny_output(mismatch, host="agy")
        if not gw_injectable:
            resolved = dict(tool_input)
            if _resolve_claim_paths(suffix, resolved):
                return _hook_output(
                    resolved,
                    "agy",
                    is_call_mcp_tool=is_call_mcp_tool,
                    args_was_str=args_was_str,
                )
            return allow
    if suffix in IDENTITY_ASSERT_SUFFIXES:
        return _check_agy_id_assert(suffix, tool_input, tool_input)

    if suffix in ANCHORED_MINT_SUFFIXES:
        if binding_unresolved:
            trunc_err = _truncated_proof_reason(tool_input, binding=binding)
            if trunc_err:
                return _deny_output(trunc_err, host="agy")
        deny_resp, updated_mint = _handle_agy_mint_call(
            tool_input,
            data,
            raw,
            binding=binding,
            binding_idle=binding_idle,
            proof_binding=proof_binding,
            evicted_binding=evicted_binding,
            binding_unresolved=binding_unresolved,
        )
        if deny_resp is not None:
            return deny_resp
        if updated_mint is not None:
            return _hook_output(
                updated_mint,
                "agy",
                is_call_mcp_tool=is_call_mcp_tool,
                args_was_str=args_was_str,
            )
        return allow

    if binding_unresolved:
        trunc_err = _truncated_proof_reason(tool_input, binding=binding)
        if trunc_err:
            return _deny_output(trunc_err, host="agy")

    mismatch = _foreign_slot_proof_reason(
        tool_input,
        raw,
        auto_inject=can_inject,
        binding=proof_binding,
        binding_idle=binding_idle,
    )
    if mismatch:
        return _deny_output(mismatch, host="agy")

    updated = dict(tool_input)
    changed = False

    if suffix in TAG_BEARING_SUFFIXES:
        try:
            if normalize_call_tags(updated):
                changed = True
        except Exception:
            updated = dict(tool_input)

    if _resolve_claim_paths(suffix, updated):
        changed = True

    injected_sid = ""
    has_caller_proof = _blocks_auto_injection(tool_input) or (
        suffix in GATEWAY_SUFFIXES
        and (
            not _gateway_target_injectable(tool_input)
            or (
                isinstance(gw_parsed_inner_args, dict)
                and _blocks_auto_injection(gw_parsed_inner_args)
            )
        )
    )
    if not has_caller_proof and can_inject:
        sid = str(binding.get("client_session_id") or "").strip()
        if sid:
            updated["client_session_id"] = sid
            injected_sid = sid
            changed = True
    if not has_caller_proof and obs_slot and (obs_turn_fp or obs_last_step is not None):
        try:
            try:
                from stop_hook_event import record_agy_pretool_injection
            except ModuleNotFoundError:
                from scripts.stop_hook_event import record_agy_pretool_injection
            record_agy_pretool_injection(
                obs_slot,
                call_id=obs_call_id,
                tool=eff_in_flight_suffix,
                last_step=obs_last_step,
                turn_fp=obs_turn_fp,
                csid=injected_sid,
            )
        except Exception:
            pass

    if not changed:
        return allow
    return _hook_output(
        updated,
        "agy",
        is_call_mcp_tool=is_call_mcp_tool,
        args_was_str=args_was_str,
    )


def _has_proof_field(tool_input: dict) -> bool:
    """True if the caller supplied a non-empty identity proof field."""
    for field in PROOF_FIELDS:
        value = tool_input.get(field)
        if value is None:
            continue
        if isinstance(value, str) and not value.strip():
            continue
        # Any non-empty proof field: the caller declared identity intent.
        return True
    return False


def _nested_kwargs_declares_proof_key(tool_input):
    layer = tool_input
    for _ in range(2):
        if not isinstance(layer, dict) or "kwargs" not in layer:
            return False
        raw_kw = layer.get("kwargs")
        if raw_kw is None or (isinstance(raw_kw, str) and (not raw_kw.strip())):
            return False
        if isinstance(raw_kw, str):
            try:
                parsed_kw = json.loads(raw_kw)
            except ValueError:
                return True
        else:
            parsed_kw = raw_kw
        if not isinstance(parsed_kw, dict):
            return True
        if any((field in parsed_kw for field in PROOF_FIELDS)):
            return True
        layer = parsed_kw
    return "kwargs" in layer


def _has_flattened_proof_field(tool_input, *, host: str = "agy"):
    if _has_proof_field(tool_input):
        return True
    if "kwargs" not in tool_input:
        return False
    flat = _flatten_proof_input(tool_input, host=host)
    if flat is None:
        return True
    return _has_proof_field(flat)


def _blocks_auto_injection(tool_input, *, host: str = "agy"):
    return _has_flattened_proof_field(
        tool_input, host=host
    ) or _nested_kwargs_declares_proof_key(tool_input)


def _declares_any_non_null_proof_key(tool_input, *, host: str = "agy"):
    if any((k in tool_input and tool_input.get(k) is not None for k in PROOF_FIELDS)):
        return True
    if _nested_kwargs_declares_proof_key(tool_input):
        return True
    if "kwargs" in tool_input:
        flat = _flatten_proof_input(tool_input, host=host)
        if flat is None or any(
            (k in flat and flat.get(k) is not None for k in PROOF_FIELDS)
        ):
            return True
    if "arguments" in tool_input:
        gw_in, _, _ = _parse_agy_gateway_args(tool_input)
        if gw_in is None or (
            isinstance(gw_in, dict)
            and (
                any((k in gw_in and gw_in.get(k) is not None for k in PROOF_FIELDS))
                or _nested_kwargs_declares_proof_key(gw_in)
            )
        ):
            return True
    return False


def _env_anchor() -> str:
    orchestrated = os.environ.get("UNITARES_ORCHESTRATED", "").strip().lower()
    if orchestrated not in {"1", "true", "yes", "on"}:
        return ""
    owner = os.environ.get("UNITARES_ORCHESTRATED_OWNER_PID", "").strip()
    if not owner or owner != os.environ.get("UNITARES_HOOK_HOST_PID", "").strip():
        return ""
    value = os.environ.get("UNITARES_CLIENT_SESSION_ID", "")
    return value.strip()


def _foreign_slot_proof_reason(
    tool_input: dict,
    raw: str,
    *,
    auto_inject: bool = False,
    binding: dict | None = None,
    binding_idle: bool = False,
    allow_subagent_proof: bool = True,
    allow_child_proof: bool = True,
    host: str = "agy",
) -> str | None:
    """Reject proof that conflicts with this host slot's protected owner."""
    if binding is not None:
        session = binding
    else:
        try:
            from _session_lookup import load_usable_session_for_hook

            session = load_usable_session_for_hook(Path.cwd(), raw)
        except Exception:
            session = {}
        if session and (not binding_idle):
            binding_idle = not bool(_current_slot_binding(raw, idle_is_inherited=True))
    if not session:
        return None
    flat_input = _flatten_proof_input(tool_input, host=host)
    if flat_input is None:
        return "Refusing UNITARES governance call with unparseable or conflicting kwargs on a bound slot."
    inspect_input = flat_input
    uuid = str(session.get("uuid") or "").strip()
    csid = str(session.get("client_session_id") or "").strip()
    for field in SLOT_BOUND_PROOF_FIELDS:
        value = inspect_input.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            continue
        expected = session.get(field)
        if (
            not isinstance(value, str)
            or not isinstance(expected, str)
            or value.strip() != expected.strip()
        ):
            if (
                field == "client_session_id"
                and allow_subagent_proof
                and isinstance(value, str)
                and value.strip()
            ):
                in_turn_sub_map = (
                    session.get("_in_turn_subagent_proofs")
                    if isinstance(session.get("_in_turn_subagent_proofs"), dict)
                    else {}
                )
                rec_sub_uuid = in_turn_sub_map.get(value.strip())
                if not rec_sub_uuid:
                    try:
                        from _session_lookup import lookup_subagent_session_proof

                        rec_sub_uuid = lookup_subagent_session_proof(
                            raw,
                            value.strip(),
                            expected_owner_uuid="" if binding_idle else uuid,
                            allow_child=allow_child_proof,
                        )
                    except Exception:
                        rec_sub_uuid = None
                if rec_sub_uuid:
                    req_u = inspect_input.get("agent_uuid")
                    if req_u is None or (
                        isinstance(req_u, str)
                        and (not req_u.strip() or req_u.strip() == rec_sub_uuid)
                    ):
                        continue
            # Surface the protected agent_uuid and recovery guidance without
            # printing continuity_token (a cross-process bearer secret) or
            # echoing the slot's client_session_id on mismatch denials (which
            # would nudge a misconfigured subagent to copy the driver's CSID
            # instead of starting a spawn_reason="subagent" session; see Known
            # residual above for same-slot injection behavior).
            if uuid and csid:
                missing_stored_tok = field == "continuity_token" and not (
                    isinstance(expected, str) and expected.strip()
                )
                if binding_idle:
                    if missing_stored_tok:
                        return (
                            f"Refusing {field} because the idle slot binding "
                            f"(agent_uuid {uuid}) does not store "
                            "continuity_token for hook verification and is "
                            "idle past the session lifetime; start a new "
                            "governed session with start_session(force_new=true), "
                            "or declare a real handoff with "
                            f'start_session(force_new=true, parent_agent_id="{uuid}", '
                            'spawn_reason="explicit"). If you are a separate '
                            "subagent, start a subagent session with "
                            'spawn_reason="subagent".'
                        )
                    return (
                        f"Refusing {field} that conflicts with the idle slot "
                        f"binding (agent_uuid {uuid}). That binding is idle "
                        "past the session lifetime and will not be "
                        "auto-injected; start a new governed session with "
                        "start_session(force_new=true), or declare a real "
                        "handoff with start_session(force_new=true, "
                        f'parent_agent_id="{uuid}", spawn_reason="explicit"). '
                        "If you are a separate subagent, start a subagent "
                        'session with spawn_reason="subagent".'
                    )
                if missing_stored_tok:
                    if auto_inject:
                        return (
                            f"Refusing {field} because the protected slot "
                            f"binding (agent_uuid {uuid}) does not store "
                            "continuity_token for hook verification. If you "
                            "are the driver session, omit continuity_token so "
                            "the hook injects client_session_id automatically, "
                            "or pass your active client_session_id. If you "
                            "are a separate subagent, do not adopt the "
                            "driver's identity — start a subagent session "
                            'with spawn_reason="subagent".'
                        )
                    return (
                        f"Refusing {field} because the protected slot binding "
                        f"(agent_uuid {uuid}) does not store continuity_token "
                        "for hook verification. If you are the driver session, "
                        "pass your session's active client_session_id instead "
                        "(from your start_session output or session start "
                        "banner). If you are a separate subagent, do not adopt "
                        "the driver's identity — start a subagent session with "
                        'spawn_reason="subagent".'
                    )
                if auto_inject and field == "client_session_id":
                    return (
                        f"Refusing {field} that conflicts with the protected "
                        f"current-slot identity (agent_uuid {uuid}). If you "
                        "are the driver session, omit client_session_id so the "
                        "hook injects the active slot binding automatically. "
                        "If you are a separate subagent, do not adopt the "
                        "driver's identity — start a subagent session with "
                        'spawn_reason="subagent".'
                    )
                return (
                    f"Refusing {field} that conflicts with the protected "
                    f"current-slot identity (agent_uuid {uuid}). If you are "
                    "the driver session, pass your session's active "
                    "client_session_id instead of a stale or foreign proof "
                    "(from your start_session output or session start banner). "
                    "If you are a separate subagent, do not adopt the driver's "
                    "identity — start a subagent session with "
                    'spawn_reason="subagent".'
                )
            return (
                f"Refusing {field} that conflicts with the protected current-slot "
                "identity. Use the active slot binding or start a new governed session."
            )
    return None


def _gateway_target_injectable(tool_input: dict, *, host: str = "agy") -> bool:
    """Whether a use_tool call may carry the cached session to its target.

    Only when the target is itself injectable (never identity, onboard,
    start_session or bind_session, whose exclusions would otherwise be
    bypassed through the gateway) and its nested arguments declare no
    identity of their own.
    """
    if "kwargs" in tool_input or "args" in tool_input:
        return False
    if _has_flattened_proof_field(tool_input, host=host):
        return False
    target_raw = tool_input.get("tool_name")
    if not isinstance(target_raw, str):
        return False
    target = _extract_agy_gateway_inner_tool({"tool_name": target_raw})
    if not target or target not in INJECT_SUFFIXES or target in GATEWAY_SUFFIXES:
        return False
    nested = tool_input.get("arguments")
    if nested is None:
        nested = {}
    if not isinstance(nested, dict):
        return False
    nested_flat = _flatten_proof_input(nested, host=host)
    if nested_flat is None:
        return False
    if (
        "client_session_id" in nested
        or "client_session_id" in nested_flat
        or _nested_kwargs_declares_proof_key(nested)
    ):
        return False
    return not _has_proof_field(nested) and not _has_proof_field(nested_flat)


# One budget for the whole proof scan: each node visited costs one, and each
# string costs its length, because the scan may decode it as JSON. A call that
# needs more is denied rather than half-scanned.
_PROOF_SCAN_BUDGET = 4_000_000
_BUNDLED_CLAUDE_TOOL_PREFIXES = tuple(
    f"mcp__{alias}__" for alias in BUNDLED_CLAUDE_SERVER_ALIASES
)
_PROOF_KEYS = frozenset(PROOF_FIELDS)
# A proof field name in text, unless a name character runs into it from the
# left: parent_agent_id names a lineage parent, not this caller, so it alone
# must not read as agent_id. Nothing on the right is excluded, so agent_ids
# or agent_id_x still count.
_PROOF_NAME_IN_TEXT = re.compile(
    r"(?<![A-Za-z0-9_])(?:" + "|".join(re.escape(f) for f in PROOF_FIELDS) + ")"
)
_JSON_START = ("{", "[", '"')


class _JsonObject(list):
    """Every (key, value) pair of one decoded JSON object, duplicates kept."""


def _is_proof_key(key: object) -> bool:
    """Whether a decoded key is a proof field name (case and spaces ignored)."""
    return isinstance(key, str) and key.strip().casefold() in _PROOF_KEYS


def _carries_proof(value: object) -> bool:
    """Whether a call input names a proof field anywhere it would be sent.

    The whole input crosses the wire, whatever the server later accepts or
    rejects, so the scan walks all of it: every dict key and value, every
    list item, and every string. A key equal to a proof field name counts as
    proof, and so does any string that contains one (see _PROOF_NAME_IN_TEXT),
    whether it is a key, a value or text.

    A string that could be JSON (it starts with {, [ or " once leading
    whitespace is stripped) is decoded with every object pair kept,
    duplicate keys included, and walked again, so escaped names are compared
    after decoding. The scan fails closed: running out of budget, or any
    exception while decoding such a string, counts as proof.
    """
    budget = _PROOF_SCAN_BUDGET
    pending = [value]
    while pending:
        item = pending.pop()
        budget -= 1 + (len(item) if isinstance(item, str) else 0)
        if budget < 0:
            return True
        if isinstance(item, dict):
            item = _JsonObject(item.items())
        if isinstance(item, _JsonObject):
            for key, val in item:
                if _is_proof_key(key):
                    return True
                pending.append(key)
                pending.append(val)
        elif isinstance(item, (list, tuple)):
            pending.extend(item)
        elif isinstance(item, str):
            if _PROOF_NAME_IN_TEXT.search(item):
                return True
            if not item.lstrip().startswith(_JSON_START):
                continue
            try:
                pending.append(json.loads(item, object_pairs_hook=_JsonObject))
            except Exception:
                return True
    return False


def _is_bundled_claude_tool(tool_name: object) -> bool:
    """Whether ``tool_name`` belongs to the plugin's bundled Claude server.

    Claude names a tool ``mcp__<server>__<tool>``, and ``<tool>`` may itself
    contain ``__``, so the server is matched by its known prefix rather than
    by splitting the name.
    """
    return isinstance(tool_name, str) and tool_name.casefold().startswith(
        _BUNDLED_CLAUDE_TOOL_PREFIXES
    )


def _insecure_bundled_transport_reason(
    host: str, data: dict, output: dict | None
) -> str:
    """Why a proof-bearing call must not reach the bundled server, or "".

    The legacy Claude transport follows UNITARES_SERVER_URL exactly as
    .mcp.json expands it. Over cleartext HTTP to a non-loopback host, any
    client_session_id or continuity_token in the call, whether this hook
    injected it or the agent supplied it, could be read on the path and
    replayed. Such calls are denied; calls that never name a proof field
    pass unchanged.
    """
    if host != "claude" or not _is_bundled_claude_tool(data.get("tool_name")):
        return ""
    specific = (output or {}).get("hookSpecificOutput") or {}
    if specific.get("permissionDecision") == "deny":
        return ""
    if _bundled_transport_is_secure():
        return ""
    original = data.get("tool_input")
    effective = specific.get("updatedInput", original)
    # Both forms count: a rewrite (model stamping strips caller provenance
    # objects) can remove a proof the original carried, and Claude can replay
    # the original without the rewrite, so a clean rewrite proves nothing.
    try:
        carries = _carries_proof(effective) or (
            effective is not original and _carries_proof(original)
        )
    except Exception:
        carries = True
    return _INSECURE_TRANSPORT_REASON if carries else ""


_INSECURE_TRANSPORT_REASON = (
    "Refusing to send governance identity proof to the bundled UNITARES MCP "
    "server: UNITARES_SERVER_URL is not an https:// URL or a plain loopback "
    "address, so the proof could cross cleartext HTTP to another host and be "
    "read and replayed there. Set UNITARES_SERVER_URL to an https:// URL or a "
    "loopback address and restart the session."
)


def _bundled_transport_is_secure() -> bool:
    """Whether the legacy Claude server URL is safe for session proof."""
    url = os.environ.get("UNITARES_SERVER_URL") or BUNDLED_CLAUDE_DEFAULT_SERVER_URL
    try:
        return is_secure_governance_url(f"{url}/mcp/")
    except Exception:
        return False


def _unreadable_call_reason(host: str) -> str:
    """Deny reason for a hook payload the hook cannot read, or "".

    Neither the server nor the proof can be checked, so on Claude the call is
    denied while the bundled transport is insecure, whatever it names.
    """
    if host != "claude" or _bundled_transport_is_secure():
        return ""
    return _INSECURE_TRANSPORT_REASON


def _decide(host: str, data: dict, raw: str) -> dict | None:
    """Return the hook output for one governance call, or None to pass it."""
    suffix = governance_tool_suffix(data.get("tool_name"), host=host)
    if suffix is None:
        return None
    if (
        suffix not in INJECT_SUFFIXES
        and suffix not in ANCHORED_MINT_SUFFIXES
        and suffix not in IDENTITY_ASSERT_SUFFIXES
        and suffix not in PROOF_GUARD_SUFFIXES
    ):
        return None
    if isinstance(data.get("tool_input"), dict):
        everything = _subagent_release_reason(data, suffix, data["tool_input"])
        if everything:
            return _deny_output(everything)

    tool_input = data.get("tool_input")
    if tool_input is None:
        tool_input = {}
    if not isinstance(tool_input, dict):
        return None

    is_sub_evt = (
        bool(str(data.get("agent_id") or "").strip())
        or os.environ.get("UNITARES_ORCHESTRATED_SUBAGENT") == "1"
    )
    raw_sid_v = data.get("session_id")
    raw_cid_v = data.get("conversationId")
    has_conflicting_sids = (
        isinstance(raw_sid_v, str)
        and bool(raw_sid_v.strip())
        and isinstance(raw_cid_v, str)
        and bool(raw_cid_v.strip())
        and (raw_sid_v.strip() != raw_cid_v.strip())
    )
    if (
        has_conflicting_sids
        and (not is_sub_evt)
        and (
            host != "claude"
            or not _is_bundled_claude_tool(data.get("tool_name"))
            or _bundled_transport_is_secure()
        )
    ):
        conf_msg = "Refusing governance identity or proof call because hook payload carries conflicting conversationId and session_id."
        if suffix in GATEWAY_SUFFIXES:
            cf_inner_tool = _extract_agy_gateway_inner_tool(tool_input)
            cf_inner_args, _, _ = _parse_agy_gateway_args(tool_input)
            cf_merged = (
                _merge_agy_gateway_inner_args(tool_input, cf_inner_args)
                if isinstance(cf_inner_args, dict)
                else None
            )
            if (
                cf_inner_tool in ANCHORED_MINT_SUFFIXES
                or cf_inner_tool in IDENTITY_ASSERT_SUFFIXES
                or cf_inner_tool in PROOF_GUARD_SUFFIXES
                or (cf_inner_args is None)
                or (cf_merged is None)
                or _has_slot_bound_proof(tool_input)
                or _has_slot_bound_proof(cf_merged)
            ):
                return _deny_output(conf_msg)
        elif (
            suffix in ANCHORED_MINT_SUFFIXES
            or suffix in IDENTITY_ASSERT_SUFFIXES
            or suffix in PROOF_GUARD_SUFFIXES
            or _has_slot_bound_proof(tool_input)
        ):
            return _deny_output(conf_msg)
    try:
        from _session_lookup import colliding_slot_owner_for_hook

        colliding_owner_c = str(colliding_slot_owner_for_hook(raw) or "").strip()
    except Exception:
        colliding_owner_c = ""
    if (
        colliding_owner_c
        and (not is_sub_evt)
        and (
            host != "claude"
            or not _is_bundled_claude_tool(data.get("tool_name"))
            or _bundled_transport_is_secure()
        )
    ):
        if _is_colliding_driver_slot_call(
            suffix, tool_input, is_sub_evt=is_sub_evt, host=host
        ):
            caller_sid_c = (
                raw_sid_v.strip()
                if isinstance(raw_sid_v, str) and raw_sid_v.strip()
                else (
                    raw_cid_v.strip()
                    if isinstance(raw_cid_v, str) and raw_cid_v.strip()
                    else ""
                )
            )
            safe_co_c = _safe_owner_label(colliding_owner_c)
            return _deny_output(
                f"Refusing driver slot identity or proof call because sanitized slot cache for '{safe_co_c}' is an unstamped pre-upgrade binding lacking host_session_id; ask the operator to inspect or clear the legacy slot cache (session_cache.py clear session --slot '{safe_co_c}')."
                if colliding_owner_c == caller_sid_c
                else f"Refusing driver slot identity or proof call because sanitized slot cache is currently owned by active conversation '{safe_co_c}'."
            )
    if suffix in PROOF_GUARD_SUFFIXES:
        if _flatten_proof_input(
            tool_input, host=host
        ) is None and _current_slot_binding(raw, idle_is_inherited=True):
            return _deny_output(
                "Refusing bind_session call with unparseable or conflicting kwargs."
            )
        return None
    if suffix in GATEWAY_SUFFIXES:
        gw_target_c = _extract_agy_gateway_inner_tool(tool_input)
        gw_inner_c, _, _ = _parse_agy_gateway_args(tool_input)
        gw_merged_c = (
            _merge_agy_gateway_inner_args(tool_input, gw_inner_c)
            if isinstance(gw_inner_c, dict)
            else None
        )
        gw_fwd_c = (
            _merge_agy_gateway_inner_args(
                tool_input, gw_inner_c, server_forwarded_only=True
            )
            if isinstance(gw_inner_c, dict)
            else None
        )
        if gw_inner_c is None or gw_merged_c is None:
            try:
                from _session_lookup import load_usable_session_for_hook

                gw_bound_sess = load_usable_session_for_hook(Path.cwd(), raw)
            except Exception:
                gw_bound_sess = None
            if gw_bound_sess and (
                host != "claude"
                or not _is_bundled_claude_tool(data.get("tool_name"))
                or _bundled_transport_is_secure()
            ):
                if isinstance(gw_inner_c, dict) and gw_merged_c is None:
                    return _deny_output(
                        "Refusing use_tool call with conflicting outer and inner identity proof."
                    )
                if _carries_proof(tool_input):
                    return _deny_output(
                        "Refusing use_tool call with unparseable or conflicting identity arguments."
                    )
        elif gw_target_c in PROOF_GUARD_SUFFIXES:
            return None
        else:
            gw_can_inj = _gateway_target_injectable(tool_input, host=host) and (
                host != "codex" or suffix in CODEX_REWRITE_SUFFIXES
            )
            gw_allow_sub = (
                is_sub_evt
                or gw_target_c not in ANCHORED_MINT_SUFFIXES
                or str(gw_merged_c.get("spawn_reason") or "").strip().lower()
                in DELIBERATE_SPAWN_REASONS
                or bool(str(gw_merged_c.get("parent_agent_id") or "").strip())
            )
            gw_mismatch = _foreign_slot_proof_reason(
                gw_merged_c,
                raw,
                auto_inject=gw_can_inj and not is_sub_evt,
                allow_subagent_proof=gw_allow_sub,
                allow_child_proof=(host != "claude" or is_sub_evt),
                host=host,
            )
            if gw_mismatch:
                return _deny_output(gw_mismatch)
            if (
                not is_sub_evt
                and gw_target_c in IDENTITY_ASSERT_SUFFIXES
                and isinstance(gw_fwd_c, dict)
                and (
                    host != "claude"
                    or not _is_bundled_claude_tool(data.get("tool_name"))
                    or _bundled_transport_is_secure()
                )
                and (
                    _gw_rej_id := _agy_rejected_slot_identity_mint_reason(
                        gw_fwd_c, raw, host=host
                    )
                )
            ):
                return _deny_output(_gw_rej_id)
        if (
            not is_sub_evt
            and (host != "codex" or suffix in CODEX_REWRITE_SUFFIXES)
            and (
                host != "claude"
                or not _is_bundled_claude_tool(data.get("tool_name"))
                or _bundled_transport_is_secure()
            )
            and gw_target_c in (INJECT_SUFFIXES - GATEWAY_SUFFIXES)
            and (not _is_unbound_safe_read(gw_target_c, gw_fwd_c, host=host))
            and (not _has_caller_identity_proof(gw_target_c, gw_fwd_c, host=host))
        ):
            if _idl_u := _idle_slot_uuid(raw):
                return _deny_output(_idle_proofless_deny_msg(gw_target_c, _idl_u))
        if not _gateway_target_injectable(tool_input, host=host):
            if host == "claude":
                stamped = dict(tool_input)
                resolved = _resolve_claim_paths(suffix, stamped)
                if _stamp_model(data, suffix, stamped) or resolved:
                    return _hook_output(stamped, host)
            return None

    if suffix in IDENTITY_ASSERT_SUFFIXES:
        if (
            not is_sub_evt
            and (
                host != "claude"
                or not _is_bundled_claude_tool(data.get("tool_name"))
                or _bundled_transport_is_secure()
            )
            and (
                _rej_id := _agy_rejected_slot_identity_mint_reason(
                    tool_input, raw, host=host
                )
            )
        ):
            return _deny_output(_rej_id)
        duplicate = _proofless_identity_reason(tool_input, raw, host=host)
        if duplicate:
            return _deny_output(duplicate)
        return None

    updated = dict(tool_input)
    changed = False

    can_auto_inject = suffix in INJECT_SUFFIXES and (
        host != "codex" or suffix in CODEX_REWRITE_SUFFIXES
    )
    direct_flat_pre = (
        _flatten_proof_input(tool_input, host=host)
        if suffix in ANCHORED_MINT_SUFFIXES
        else None
    )
    direct_allow_sub = (
        is_sub_evt
        or suffix not in ANCHORED_MINT_SUFFIXES
        or (
            isinstance(direct_flat_pre, dict)
            and (
                str(direct_flat_pre.get("spawn_reason") or "").strip().lower()
                in DELIBERATE_SPAWN_REASONS
                or bool(str(direct_flat_pre.get("parent_agent_id") or "").strip())
            )
        )
    )
    mismatch = _foreign_slot_proof_reason(
        tool_input,
        raw,
        auto_inject=can_auto_inject and not is_sub_evt,
        allow_subagent_proof=direct_allow_sub,
        allow_child_proof=(host != "claude" or is_sub_evt),
        host=host,
    )
    if mismatch:
        return _deny_output(mismatch)

    if suffix in ANCHORED_MINT_SUFFIXES:
        eff_c_mint = _flatten_proof_input(tool_input, host=host)
        if eff_c_mint is None:
            if (
                host != "claude"
                or not _is_bundled_claude_tool(data.get("tool_name"))
                or _bundled_transport_is_secure()
            ) and _current_slot_binding(raw, idle_is_inherited=True):
                return _deny_output(
                    "Refusing start_session/onboard call with unparseable or conflicting kwargs."
                )
            return None
        # Anchored dispatch/beam conversations provide a stable per-thread
        # resume proof through the environment. A manual bare start_session()
        # should resume through that anchor just like the Stop hook's lazy
        # onboarding path. The exception is intentionally narrow: if the agent
        # explicitly names force_new or any proof field, pass the call through.
        anchor = "" if is_sub_evt else _env_anchor()
        if not anchor and not _has_flattened_proof_field(tool_input, host=host):
            duplicate = _duplicate_mint_reason(eff_c_mint, raw, host=host)
            if duplicate:
                return _deny_output(duplicate)
        if (
            anchor
            and not _truthy(eff_c_mint.get("force_new"))
            and not _blocks_auto_injection(tool_input, host=host)
            and not eff_c_mint.get("parent_agent_id")
            and not eff_c_mint.get("spawn_reason")
            and "orchestrated" not in eff_c_mint
            and "resume" not in eff_c_mint
        ):
            updated["client_session_id"] = anchor
            # The process-owner check in _env_anchor authorizes this first-bind
            # declaration; inherited or unmarked env pairs never reach here.
            updated["orchestrated"] = True
            changed = True
        if not changed:
            return None
        return _hook_output(updated, host)

    if (
        not is_sub_evt
        and can_auto_inject
        and suffix not in GATEWAY_SUFFIXES
        and (
            host != "claude"
            or not _is_bundled_claude_tool(data.get("tool_name"))
            or _bundled_transport_is_secure()
        )
        and (not _is_unbound_safe_read(suffix, tool_input, host=host))
        and (not _has_caller_identity_proof(suffix, tool_input, host=host))
    ):
        if _idl_u2 := _idle_slot_uuid(raw):
            return _deny_output(_idle_proofless_deny_msg(suffix, _idl_u2))
    if host == "codex" and suffix not in CODEX_REWRITE_SUFFIXES:
        return None
    # Tag normalization runs independently of identity injection: it applies
    # whenever a tag-bearing knowledge call carries a `tags` list, regardless
    # of cache state or proof fields. Failures are swallowed and the partial
    # edit discarded so the identity path below is never affected.
    if suffix in TAG_BEARING_SUFFIXES:
        try:
            if normalize_call_tags(updated):
                changed = True
        except Exception:
            updated = dict(tool_input)

    # Model stamping (Claude only, row-creating knowledge writes): the model
    # of the assistant message that issued this call, from the transcript, and
    # a subagent marker; caller-supplied model fields are removed first. Like
    # tag normalization it never touches identity, and a failure discards only
    # its own edit.
    if host == "claude" and _stamp_model(data, suffix, updated):
        changed = True

    if host == "claude" and _resolve_claim_paths(suffix, updated):
        changed = True

    # Identity injection: add the slot-cached client_session_id only when the
    # caller declared no identity intent of its own. A present proof field
    # means explicit caller intent always wins — skip injection, but still
    # honor any tag normalization above.
    if (
        can_auto_inject
        and not _blocks_auto_injection(tool_input, host=host)
        and not (
            is_sub_evt and _declares_any_non_null_proof_key(tool_input, host=host)
        )
        and (
            suffix not in GATEWAY_SUFFIXES
            or _gateway_target_injectable(tool_input, host=host)
        )
    ):
        try:
            from _session_lookup import (
                _extract_slot,
                load_usable_session_for_hook,
                resolve_proof_session_file,
            )

            sess = load_usable_session_for_hook(Path.cwd(), raw) or {}
            _su, _sc = (
                str(sess.get("uuid") or "").strip(),
                str(sess.get("client_session_id") or "").strip(),
            )
            if (
                _su
                and _sc
                and (_sl := _extract_slot(raw))
                and (_pp := resolve_proof_session_file(_sl)) is not None
            ):
                from binding_activity import is_idle

                if is_idle(_pp, _sl, _su, _sc):
                    sess = {}
        except Exception:
            sess = None
        sid = (sess or {}).get("client_session_id")
        if isinstance(sid, str) and sid.strip():
            updated["client_session_id"] = sid.strip()
            changed = True

    if not changed:
        return None
    return _hook_output(updated, host)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Normalize a governance PreToolUse call"
    )
    parser.add_argument("--host", choices=("claude", "codex", "agy"), default="claude")
    args = parser.parse_args(argv)

    try:
        raw = sys.stdin.read()
        data = json.loads(raw or "{}")
    except Exception:
        if args.host == "agy":
            print(json.dumps({"decision": "allow"}))
            return 0
        unreadable = _unreadable_call_reason(args.host)
        if unreadable:
            print(json.dumps(_deny_output(unreadable)))
        return 0
    if not isinstance(data, dict):
        if args.host == "agy":
            print(json.dumps({"decision": "allow"}))
        return 0

    if args.host == "agy":
        try:
            output = _decide_agy(data, raw)
        except Exception:
            output = {"decision": "allow"}
        print(json.dumps(output))
        return 0

    try:
        output = _decide(args.host, data, raw)
    except Exception:
        # Injection fails open, but the transport check below still applies.
        output = None
    insecure = _insecure_bundled_transport_reason(args.host, data, output)
    if insecure:
        output = _deny_output(insecure)
    if output is not None:
        print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
