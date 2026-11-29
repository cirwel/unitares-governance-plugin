#!/usr/bin/env python3
"""PostToolUse self-eviction for server-rejected UNITARES session bindings.

When the UNITARES server restarts against a fresh database, rotates its
continuity secret, deletes an agent, or expires a non-keyed session under
``STRICT_IDENTITY_REQUIRED``, a live host process can still hold an unmarked
(``prior_process: false``) ``~/.unitares/session-<slot>.json`` cache. Without
self-eviction, ``PreToolUse`` keeps re-injecting the dead ``client_session_id``
on every governance call while simultaneously denying ``start_session(force_new=true)``
as a duplicate mint — wedging the session until manual cache surgery.

This helper inspects ``PostToolUse`` payloads for authoritative dead-binding
rejections on calls that used the slot's cached ``client_session_id``:
- ``stable_session_id_rejected`` / ``STABLE_SESSION_ID_REJECTED`` with terminal
  reasons (``tag_mismatch``, ``no_such_agent``, ``agent_deleted``,
  ``legacy_session_id``, ``ambiguous_prefix``), including its
  ``mcp_dispatch`` ``strict_identity_refusal_payload`` wrapper; and
- ``session_resolve_miss`` / ``unbound_call_refusal`` when a caller-sent
  ``client_session_id`` names no identity on the server.

Transient failures (``TIMEOUT``, ``server_error``, ``PATH2_DB_FAIL`` /
``pg_lookup_exception``, ``lookup_unavailable``, validation errors) and calls
carrying a foreign ``client_session_id`` leave the cache untouched.

When matched, the slot cache is atomically CAS-updated via
``update_session_cache`` to set ``prior_process: true`` (preserving ``uuid`` as
a lineage candidate while stopping ``PreToolUse`` from re-injecting the dead
``client_session_id`` and unblocking ``start_session(force_new=true)``).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _session_cache_io import (  # noqa: E402
    home_session_mirror_is_valid,
    read_json_dict_unlocked,
    update_session_cache,
)
from _session_lookup import (  # noqa: E402
    _extract_slot,
    load_authoritative_session_for_hook,
    resolve_proof_session_file,
)
from governance_tool_name import (  # noqa: E402
    governance_server_aliases,
    governance_tool_suffix,
)
from session_cache import _cache_path  # noqa: E402

try:
    from governance_call_inject import (  # noqa: E402
        CODEX_REWRITE_SUFFIXES,
        GATEWAY_SUFFIXES,
        INJECT_SUFFIXES,
        PROOF_FIELDS,
    )
except Exception:  # pragma: no cover - Windows fallback (governance_call_inject imports fcntl)
    INJECT_SUFFIXES = frozenset({
        "process_agent_update", "sync_state",
        "get_governance_metrics", "check_working_state",
        "outcome_event", "record_result",
        "knowledge", "search_shared_memory", "leave_note",
        "store_finding", "update_finding",
        "dialectic", "request_review",
        "observe", "calibration", "export", "config",
        "agent", "self_recovery", "archive_orphan_agents",
        "list_tools", "describe_tool", "health_check",
        "consult", "use_tool",
    })
    CODEX_REWRITE_SUFFIXES = frozenset({
        "process_agent_update", "sync_state",
        "get_governance_metrics", "check_working_state",
        "list_tools", "describe_tool", "health_check",
    })
    GATEWAY_SUFFIXES = frozenset({"use_tool"})
    PROOF_FIELDS = ("client_session_id", "continuity_token", "agent_uuid", "agent_id")

MAX_STDIN_BYTES = 1_048_576

DEAD_STABLE_SESSION_REASONS = frozenset({
    "tag_mismatch",
    "no_such_agent",
    "agent_deleted",
    "legacy_session_id",
    "ambiguous_prefix",
})

TRANSIENT_REASONS = frozenset({
    "pg_lookup_exception",
    "lookup_unavailable",
    "transport_error",
    "timeout",
})

TRANSIENT_ERROR_CODES = frozenset({
    "TIMEOUT",
    "SERVER_ERROR",
    "INTERNAL_ERROR",
    "DB_ERROR",
    "PATH2_DB_FAIL",
    "TRANSPORT_ERROR",
    "VALIDATION_ERROR",
})

TRANSIENT_ERRORS = frozenset({
    "timeout",
    "server_error",
    "internal_error",
    "db_error",
    "path2_db_fail",
    "lookup_unavailable",
    "validation_error",
})

TRANSIENT_TEXT_SNIPPETS = (
    "path2_db_fail",
    "postgresql session lookup failed",
    "identity resolution failed",
    "identity store is unavailable",
    "timed out",
)

# Exact terminal refusal prefixes from unitares identity/stable_session.py.
STABLE_SESSION_TERMINAL_MESSAGES = (
    "no active agent owns this client_session_id",
    "this client_session_id is not valid for any agent",
    "the agent this client_session_id names was deleted",
    "this server no longer accepts agent-",
    "this client_session_id's uuid prefix matches more than one agent",
)

# Exact sentence from unitares identity_bootstrap.SESSION_ID_NAMES_NO_IDENTITY
# emitted only when caller_sent_session_id=True and cause == "session_miss".
SESSION_ID_NAMES_NO_IDENTITY_SNIPPET = (
    "the client_session_id on this call names no identity on this server"
)


def _has_any_proof_field(tool_input: dict[str, Any]) -> bool:
    for field in PROOF_FIELDS:
        value = tool_input.get(field)
        if value is None:
            continue
        if isinstance(value, str) and not value.strip():
            continue
        return True
    return False


def _was_auto_injectable(host: str, suffix: str, tool_input: dict[str, Any]) -> bool:
    """Whether PreToolUse would have injected the cached client_session_id."""
    if _has_any_proof_field(tool_input):
        return False
    if host == "codex" and suffix not in CODEX_REWRITE_SUFFIXES:
        return False
    if suffix not in INJECT_SUFFIXES:
        return False
    if suffix in GATEWAY_SUFFIXES:
        target = tool_input.get("tool_name")
        if not isinstance(target, str):
            return False
        target_norm = target.strip().casefold()
        if target_norm not in INJECT_SUFFIXES or target_norm in GATEWAY_SUFFIXES:
            return False
        nested = tool_input.get("arguments")
        if nested is None:
            nested = {}
        if not isinstance(nested, dict) or _has_any_proof_field(nested):
            return False
    return True


def _resolve_tool_and_input(
    data: dict[str, Any],
    host: str,
) -> tuple[str | None, dict[str, Any] | None]:
    """Return ``(tool_suffix, tool_input_dict)`` for a UNITARES tool call."""
    if host == "agy":
        tool_call = data.get("toolCall")
        if isinstance(tool_call, dict):
            name = str(tool_call.get("name") or "").strip()
            raw_args = tool_call.get("args")
            if raw_args is None:
                raw_args = {}
            if not isinstance(raw_args, dict):
                return None, None
            if name == "call_mcp_tool":
                server = str(raw_args.get("ServerName") or "").strip().strip('"').casefold()
                tool = str(raw_args.get("ToolName") or "").strip().strip('"').casefold()
                if not server or not tool or server not in governance_server_aliases("agy"):
                    return None, None
                inner = raw_args.get("Arguments")
                if inner is None:
                    return tool, {}
                if isinstance(inner, dict):
                    return tool, inner
                if isinstance(inner, str):
                    if not inner.strip():
                        return tool, {}
                    try:
                        parsed = json.loads(inner)
                    except ValueError:
                        return None, None
                    return (tool, parsed) if isinstance(parsed, dict) else (None, None)
                return None, None
            lowered = name.casefold()
            if lowered.startswith("mcp_"):
                rest = lowered[4:]
                for server in sorted(governance_server_aliases("agy"), key=len, reverse=True):
                    prefix = f"{server}_"
                    if rest.startswith(prefix) and len(rest) > len(prefix):
                        return rest[len(prefix):], raw_args
        suffix = governance_tool_suffix(data.get("tool_name"), host="agy")
        if suffix is None:
            return None, None
        raw_input = data.get("tool_input")
        if raw_input is None:
            return suffix, {}
        return (suffix, raw_input) if isinstance(raw_input, dict) else (None, None)

    suffix = governance_tool_suffix(data.get("tool_name"), host=host)
    if suffix is None:
        return None, None
    raw_input = data.get("tool_input")
    if raw_input is None:
        return suffix, {}
    if not isinstance(raw_input, dict):
        return None, None
    return suffix, raw_input


def _verify_input_matches_slot_binding(
    *,
    host: str,
    suffix: str,
    tool_input: dict[str, Any],
    cached_uuid: str,
    cached_csid: str,
) -> tuple[bool, bool]:
    """Return ``(allowed, explicit_cached_csid)``.

    Never allows eviction if the caller explicitly passed a foreign
    ``client_session_id`` or conflicting proof field.
    """
    containers = [tool_input]
    if suffix in GATEWAY_SUFFIXES and isinstance(tool_input.get("arguments"), dict):
        containers.append(tool_input["arguments"])

    explicit_cached_csid = False
    for obj in containers:
        if "client_session_id" in obj:
            csid_val = obj.get("client_session_id")
            if csid_val is not None and not (isinstance(csid_val, str) and not csid_val.strip()):
                if not isinstance(csid_val, str) or csid_val.strip() != cached_csid:
                    return False, False
                explicit_cached_csid = True

        if "agent_uuid" in obj:
            uuid_val = obj.get("agent_uuid")
            if uuid_val is not None and not (isinstance(uuid_val, str) and not uuid_val.strip()):
                if not isinstance(uuid_val, str) or uuid_val.strip() != cached_uuid:
                    return False, False

    if explicit_cached_csid:
        return True, True

    # If client_session_id was omitted, any other explicit proof field means
    # PreToolUse skipped injection and the call did not test cached_csid.
    for obj in containers:
        for other_field in ("continuity_token", "agent_id"):
            val = obj.get(other_field)
            if val is not None and not (isinstance(val, str) and not val.strip()):
                return False, False

    if not _was_auto_injectable(host, suffix, tool_input):
        return False, False
    return True, False


def _extract_response_dicts(value: Any, *, max_depth: int = 5) -> list[dict[str, Any]]:
    """Safely unwrap MCP tool_response shapes into candidate JSON dicts."""
    found: list[dict[str, Any]] = []

    def _walk(node: Any, depth: int) -> None:
        if depth > max_depth or node is None or len(found) >= 16:
            return
        if isinstance(node, str):
            stripped = node.strip()
            if stripped.startswith(("{", "[")) and len(stripped) <= MAX_STDIN_BYTES:
                try:
                    parsed = json.loads(stripped)
                except Exception:
                    return
                _walk(parsed, depth + 1)
            return
        if isinstance(node, list):
            for item in node[:16]:
                _walk(item, depth + 1)
            return
        if isinstance(node, dict):
            # MCP content wrapper part: {"type": "text", "text": "<json>"}
            text = node.get("text")
            if isinstance(text, str):
                _walk(text, depth + 1)
            # Only record dicts that carry response semantics (not bare MCP wrapper envelopes)
            if any(
                k in node
                for k in (
                    "error",
                    "error_code",
                    "reason",
                    "status",
                    "refused",
                    "rollout_flag",
                    "recovery",
                    "surface_context",
                    "unbound_reason",
                    "success",
                    "next_action",
                    "state_summary",
                )
            ):
                found.append(node)
            for wrapper_key in ("content", "structuredContent", "result", "raw_governance", "data"):
                if wrapper_key in node:
                    _walk(node[wrapper_key], depth + 1)
            err_obj = node.get("error")
            if isinstance(err_obj, dict):
                _walk(err_obj, depth + 1)

    _walk(value, 0)
    return found


def _is_transient_or_non_identity_error(dicts: list[dict[str, Any]]) -> bool:
    """Return True if any dict indicates a transient, DB, timeout, or validation failure."""
    for d in dicts:
        err_val = d.get("error")
        err_str = err_val.strip().lower() if isinstance(err_val, str) else ""
        err_code = str(d.get("error_code") or "").strip().upper()
        err_cat = str(d.get("error_category") or "").strip().lower()

        if err_code in TRANSIENT_ERROR_CODES:
            return True
        if err_str in TRANSIENT_ERRORS:
            return True
        if err_cat in {"system_error", "validation_error"}:
            return True

        for sub_name in ("details", "recovery", "surface_context", "unbound_reason"):
            sub = d.get(sub_name)
            if isinstance(sub, dict):
                sub_reason = str(sub.get("reason") or "").strip().lower()
                if sub_reason in TRANSIENT_REASONS:
                    return True
                if sub.get("identity_resolution") == "failed" or sub.get("identity_resolution_failure"):
                    return True

        reason_str = str(d.get("reason") or "").strip().lower()
        if reason_str in TRANSIENT_REASONS:
            return True

        for text_field in ("error", "message", "hint", "detail"):
            raw_text = d.get(text_field)
            if isinstance(raw_text, str) and raw_text:
                lowered = raw_text.lower()
                if any(snippet in lowered for snippet in TRANSIENT_TEXT_SNIPPETS):
                    return True

    return False


def classify_dead_binding_response(
    tool_response: Any,
    *,
    cached_csid: str,
    explicit_cached_csid: bool,
) -> str | None:
    """Return the dead-binding classification reason, or ``None`` if not authoritative."""
    dicts = _extract_response_dicts(tool_response)
    if not dicts:
        return None

    if _is_transient_or_non_identity_error(dicts):
        return None

    for d in dicts:
        session_key = d.get("session_key")
        if isinstance(session_key, str) and session_key.strip() and session_key.strip() != cached_csid:
            return None

        err_val = d.get("error")
        err_str = err_val.strip().lower() if isinstance(err_val, str) else ""
        err_code = str(d.get("error_code") or "").strip().upper()
        reason_str = str(d.get("reason") or "").strip().lower()

        details = d.get("details") if isinstance(d.get("details"), dict) else {}
        recovery = d.get("recovery") if isinstance(d.get("recovery"), dict) else {}
        surface = d.get("surface_context") if isinstance(d.get("surface_context"), dict) else {}
        unbound_reason = d.get("unbound_reason") if isinstance(d.get("unbound_reason"), dict) else {}

        rec_reason = str(recovery.get("reason") or "").strip().lower()
        surface_rej = str(surface.get("resume_rejected_reason") or "").strip().lower()
        unbound_rej = str(unbound_reason.get("resume_rejected_reason") or "").strip().lower()
        detail_reason = str(details.get("reason") or "").strip().lower()

        # 1. stable_session_id_rejected (direct, error_code, or mcp_dispatch hard refusal)
        if (
            err_str == "stable_session_id_rejected"
            or err_code == "STABLE_SESSION_ID_REJECTED"
            or surface_rej == "stable_session_id_rejected"
            or unbound_rej == "stable_session_id_rejected"
            or rec_reason == "stable_session_id_rejected"
        ):
            specific_reason = reason_str or detail_reason
            if specific_reason:
                if specific_reason in DEAD_STABLE_SESSION_REASONS:
                    return f"stable_session_id_rejected:{specific_reason}"
                return None
            return "stable_session_id_rejected"

        # identity() / onboard() error_response wrapping stable_session.refusal
        if d.get("success") is False and rec_reason == "resume_failed":
            msg_lower = str(d.get("error") or d.get("message") or "").strip().lower()
            if any(msg_lower.startswith(prefix) for prefix in STABLE_SESSION_TERMINAL_MESSAGES):
                return "stable_session_id_rejected"

        # 2. session_resolve_miss / unbound_call_refusal for a caller-sent session id
        if (
            d.get("caller_sent_session_id") is False
            or surface.get("caller_sent_session_id") is False
            or unbound_reason.get("caller_sent_session_id") is False
        ):
            continue

        hint_lower = str(d.get("hint") or d.get("message") or "").lower()
        if "you sent no client_session_id" in hint_lower:
            continue

        next_action = d.get("next_action")
        if isinstance(next_action, dict):
            note_lower = str(next_action.get("note") or "").lower()
        elif isinstance(next_action, str):
            note_lower = next_action.lower()
        else:
            note_lower = ""

        has_wire_dead_csid = (
            SESSION_ID_NAMES_NO_IDENTITY_SNIPPET in hint_lower
            or SESSION_ID_NAMES_NO_IDENTITY_SNIPPET in note_lower
        )
        state_summary = d.get("state_summary") if isinstance(d.get("state_summary"), dict) else {}
        is_strict_or_unbound = (
            d.get("rollout_flag") == "STRICT_IDENTITY_REQUIRED"
            or d.get("refused") is True
            or d.get("status") in {"identity_required", "⚪ unbound", "unbound"}
            or state_summary.get("status") in {"⚪ unbound", "unbound"}
        )
        if is_strict_or_unbound and has_wire_dead_csid:
            if surface.get("continuity_token_invalid") is True and not explicit_cached_csid:
                continue
            return "session_resolve_miss"

        has_explicit_miss = (
            err_str == "session_resolve_miss"
            or err_code == "SESSION_RESOLVE_MISS"
            or reason_str == "session_resolve_miss"
            or detail_reason == "session_resolve_miss"
            or rec_reason == "session_resolve_miss"
            or surface_rej == "session_resolve_miss"
            or unbound_rej == "session_resolve_miss"
            or str(surface.get("reason") or "").strip().lower() == "session_resolve_miss"
            or str(unbound_reason.get("reason") or "").strip().lower() == "session_resolve_miss"
        )
        if has_explicit_miss:
            response_confirms_caller_csid = (
                has_wire_dead_csid
                or d.get("caller_sent_session_id") is True
                or surface.get("caller_sent_session_id") is True
                or unbound_reason.get("caller_sent_session_id") is True
                or (isinstance(session_key, str) and session_key.strip() == cached_csid)
            )
            if explicit_cached_csid or response_confirms_caller_csid:
                return "session_resolve_miss"

    return None


def evict_if_stale(
    workspace: str | Path,
    stdin_payload: str,
    *,
    host: str = "claude",
) -> str:
    """Inspect one PostToolUse payload and mark the slot cache ``prior_process`` if dead.

    Returns ``"marked_prior_process"`` when evicted, else ``"none"``.
    """
    if not stdin_payload or len(stdin_payload) > MAX_STDIN_BYTES:
        return "none"

    slot = _extract_slot(stdin_payload)
    if not slot or resolve_proof_session_file(slot) is None:
        return "none"

    session = load_authoritative_session_for_hook(workspace, stdin_payload)
    if not session or session.get("prior_process") is True:
        return "none"

    cached_uuid = str(session.get("uuid") or "").strip()
    cached_csid = str(session.get("client_session_id") or "").strip()
    if not cached_uuid or not cached_csid:
        return "none"

    try:
        data = json.loads(stdin_payload)
    except Exception:
        return "none"
    if not isinstance(data, dict):
        return "none"

    suffix, tool_input = _resolve_tool_and_input(data, host)
    if suffix is None or tool_input is None:
        return "none"

    input_ok, explicit_cached_csid = _verify_input_matches_slot_binding(
        host=host,
        suffix=suffix,
        tool_input=tool_input,
        cached_uuid=cached_uuid,
        cached_csid=cached_csid,
    )
    if not input_ok:
        return "none"

    raw_response = data.get("tool_response")
    if raw_response is None and "error" in data:
        raw_response = data.get("error")

    rejection = classify_dead_binding_response(
        raw_response,
        cached_csid=cached_csid,
        explicit_cached_csid=explicit_cached_csid,
    )
    if not rejection:
        return "none"

    home_cache = _cache_path("session", Path.home(), slot)
    workspace_cache = _cache_path("session", Path(workspace), slot)

    def same_binding(record: dict[str, Any]) -> bool:
        return (
            record.get("uuid") == cached_uuid
            and record.get("client_session_id") == cached_csid
        )

    def mark_stale(current: dict[str, Any]) -> dict[str, Any] | None:
        if not same_binding(current) or current.get("prior_process") is True:
            return None
        if home_session_mirror_is_valid(home_cache):
            mirror = read_json_dict_unlocked(home_cache)
            if mirror.get("uuid") and not same_binding(mirror):
                return None
        if current.get("continuity_token"):
            current["continuity_token"] = ""
        current["prior_process"] = True
        return current

    try:
        _, committed = update_session_cache(
            workspace_cache,
            mark_stale,
            home_path=home_cache,
        )
    except Exception:
        return "none"

    return "marked_prior_process" if committed else "none"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Evict server-rejected UNITARES session bindings on PostToolUse."
    )
    parser.add_argument("--host", choices=("claude", "codex", "agy"), default="claude")
    parser.add_argument("--workspace", default=os.getcwd())
    args = parser.parse_args(argv)

    try:
        raw = sys.stdin.read(MAX_STDIN_BYTES + 1)
        if len(raw) <= MAX_STDIN_BYTES:
            evict_if_stale(args.workspace, raw, host=args.host)
    except Exception:
        pass

    if args.host == "agy":
        print("{}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
