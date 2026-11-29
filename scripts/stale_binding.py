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
rejections on calls that:
1. carry a valid, unexpired pre-call observation record from
   ``hooks/pre-governance-call`` for ``(slot, tool_use_id)`` (fail-closed when
   missing, redelivered, or older than 3600s); and
2. are proven to have used the slot's cached ``client_session_id`` (via
   ``effective_args["client_session_id"] == cached_csid`` after flattening
   ``kwargs`` / ``use_tool.arguments``, or via the server refusal payload
   explicitly echoing ``cached_csid``).

When matched, marks the slot cache ``prior_process: true`` with
``prior_process_reason: "server_rejected"``, scoped to both
``rejected_binding == f"{cached_uuid}:{cached_csid}"`` and
``rejected_host_proc == current_host_process_anchor()``.
"""

from __future__ import annotations

import sys

# Strip untrusted cwd entries before any stdlib/plugin disk import.
sys.path[:] = [p for p in sys.path if p not in ("", ".")]

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import Any  # noqa: E402

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
_REAL_SCRIPTS_DIR = os.path.realpath(_SCRIPTS_DIR)
_REAL_CWD = os.path.realpath(os.getcwd())
sys.path[:] = [
    p
    for p in sys.path
    if p and (os.path.realpath(p) != _REAL_CWD or _REAL_CWD == _REAL_SCRIPTS_DIR)
]
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from _session_cache_io import (  # noqa: E402
    _read_transaction_current_unlocked,
    _session_cache_locks,
    _transaction_paths,
    update_session_cache,
)
from _session_lookup import load_authoritative_session_for_hook  # noqa: E402
from governance_tool_name import governance_tool_suffix  # noqa: E402
from identity_sidecar import ForeignSlotProofError, flatten_kwargs  # noqa: E402
from session_cache import (  # noqa: E402
    CACHE_DIR,
    _cache_path,
    _read_json,
    _slot_suffix,
    _workspace_path,
    _write_json,
)

MAX_STDIN_BYTES = 1_048_576
CALL_GENERATIONS_DIR = "call-generations"
CALL_GENERATION_MAX_AGE_S = 3600.0

DEAD_STABLE_SESSION_REASONS = frozenset({
    "tag_mismatch",
    "no_such_agent",
    "agent_deleted",
    "legacy_session_id",
    "ambiguous_prefix",
})

IDENTITY_REFUSAL_ERROR_CODES = frozenset({
    "IDENTITY_REQUIRED",
    "UNBOUND_CALL",
    "SESSION_ID_NAMES_NO_IDENTITY",
    "SESSION_RESOLVE_MISS",
    "STABLE_SESSION_ID_REJECTED",
    "RESUME_FAILED",
})

TRANSIENT_REASONS = frozenset({
    "pg_lookup_exception",
    "lookup_unavailable",
    "transport_error",
    "timeout",
})

NON_EVICTABLE_ERROR_CODES = frozenset({
    "TIMEOUT",
    "SERVER_ERROR",
    "INTERNAL_ERROR",
    "DB_ERROR",
    "PATH2_DB_FAIL",
    "TRANSPORT_ERROR",
    "VALIDATION_ERROR",
})

NON_EVICTABLE_ERRORS = frozenset({
    "timeout",
    "server_error",
    "internal_error",
    "db_error",
    "path2_db_fail",
    "lookup_unavailable",
    "validation_error",
})

NON_EVICTABLE_TEXT_SNIPPETS = (
    "unavailable",
    "outage",
    "retry shortly",
    "database unavailable",
    "database error",
    "database connection",
    "postgres unavailable",
    "postgresql unavailable",
    "postgres error",
    "identity store is unavailable",
    "redis unavailable",
    "redis error",
    "path2_db_fail",
    "identity resolution failed",
    "timed out",
    "timeout",
)

# Exact server-authored terminal sentences from unitares stable_session.py and
# unbound metrics recovery mapped to their terminal reason.
STABLE_SESSION_MESSAGE_TO_REASON = (
    ("no active agent owns this client_session_id", "no_such_agent"),
    ("this client_session_id is not valid for any agent", "tag_mismatch"),
    ("tag does not match", "tag_mismatch"),
    ("the agent this client_session_id names was deleted", "agent_deleted"),
    ("has been archived", "no_such_agent"),
    ("this server no longer accepts agent-", "legacy_session_id"),
    ("legacy unkeyed", "legacy_session_id"),
    ("this client_session_id's uuid prefix matches more than one agent", "ambiguous_prefix"),
)

# Exact sentence from unitares identity_bootstrap.SESSION_ID_NAMES_NO_IDENTITY
# emitted only when caller_sent_session_id=True and cause == "session_miss".
SESSION_ID_NAMES_NO_IDENTITY_SNIPPET = (
    "the client_session_id on this call names no identity on this server"
)


def current_host_process_anchor() -> str:
    """Return verified ``pid:<pid>:<lstart>`` for the live host CLI, else ``""``.

    Prefers ``UNITARES_HOOK_HOST_PID`` (set fresh on every hook invocation by
    ``run-hook.cmd`` and the hook wrappers). If ``ps -o lstart= -p <pid>`` fails,
    times out, or returns empty (dead or unverifiable PID), returns ``""`` so
    ``post-identity`` fails closed to strict S11 declared-lineage rules.
    """
    if os.environ.get("UNITARES_TEST_MODE") == "1" and "UNITARES_TEST_HOST_PROC_ANCHOR" in os.environ:
        return str(os.environ.get("UNITARES_TEST_HOST_PROC_ANCHOR") or "").strip()

    raw_pid = str(os.environ.get("UNITARES_HOOK_HOST_PID") or "").strip()
    if not raw_pid and os.environ.get("UNITARES_ANCHOR_IGNORED") != "1":
        raw_pid = str(os.environ.get("UNITARES_ORCHESTRATED_OWNER_PID") or "").strip()
    if not raw_pid:
        raw_pid = str(os.getpid())

    try:
        pid_val = int(raw_pid)
    except ValueError:
        return ""
    if pid_val <= 0:
        return ""

    lstart = ""
    for ps_bin in ("/bin/ps", "/usr/bin/ps", "ps"):
        try:
            proc = subprocess.run(
                [ps_bin, "-o", "lstart=", "-p", str(pid_val)],
                capture_output=True,
                text=True,
                timeout=1.0,
                check=False,
            )
        except OSError:
            continue
        except subprocess.SubprocessError:
            return ""
        if proc.returncode == 0:
            lstart = " ".join((proc.stdout or "").strip().split())
        break

    if not lstart:
        return ""
    return f"pid:{pid_val}:{lstart}"


def _call_generation_digest(event_id: str) -> str:
    return hashlib.sha256(event_id.encode("utf-8")).hexdigest()[:24]


def _call_generation_path(event_id: str) -> Path:
    return Path.home() / CACHE_DIR / CALL_GENERATIONS_DIR / f"{_call_generation_digest(event_id)}.json"


def _prune_call_generations(*, now: float | None = None) -> int:
    """Prune expired call-generation files using ``st_mtime`` only (never JSON parsing)."""
    directory = Path.home() / CACHE_DIR / CALL_GENERATIONS_DIR
    if not directory.is_dir():
        return 0
    cutoff = (time.time() if now is None else now) - CALL_GENERATION_MAX_AGE_S
    removed = 0
    try:
        with os.scandir(directory) as entries:
            for entry in entries:
                if not entry.name.endswith(".json"):
                    continue
                try:
                    st = entry.stat(follow_symlinks=False)
                except OSError:
                    continue
                if st.st_mtime >= cutoff:
                    continue
                try:
                    os.unlink(entry.path)
                    removed += 1
                except OSError:
                    pass
    except OSError:
        return removed
    return removed


def _identity_binding_digest(record: dict[str, Any]) -> str:
    """Hash ONLY identity-binding state so ``post-checkin`` metadata stamps commute."""
    if not record:
        return "empty"
    projection = {
        "uuid": str(record.get("uuid") or ""),
        "client_session_id": str(record.get("client_session_id") or ""),
        "prior_process": bool(record.get("prior_process") is True),
        "eviction_seq": int(record.get("eviction_seq") or 0),
        "rebind_seq": int(record.get("rebind_seq") or 0),
    }
    return hashlib.sha256(
        json.dumps(projection, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def record_call_generation(
    workspace: str | Path,
    slot: str,
    event_id: str,
) -> bool:
    """Record a non-mutating identity-binding observation for ``(slot, event_id)``."""
    safe_slot = _slot_suffix(str(slot or "").strip())
    clean_event = str(event_id or "").strip()
    if not safe_slot or not clean_event:
        return False

    home_unitares = Path.home() / CACHE_DIR
    if not home_unitares.is_dir():
        return False

    resolved_ws = _workspace_path(str(workspace))
    ws_cache = _cache_path("session", resolved_ws, safe_slot)
    home_cache = _cache_path("session", Path.home(), safe_slot)

    path, mirror_path, authority_path, home_is_primary = _transaction_paths(
        ws_cache,
        home_cache,
    )

    if not path.exists() and (authority_path is None or not authority_path.exists()):
        current: dict[str, Any] = {}
    else:
        with _session_cache_locks(
            path,
            mirror_path,
            authority_path=authority_path,
            lock_mirror=False,
        ):
            current = _read_transaction_current_unlocked(
                path,
                authority_path=authority_path,
                home_is_primary=home_is_primary,
            )

    digest = _call_generation_digest(clean_event)
    # Sampled ~1-in-16 st_mtime prune keeps PreToolUse fast even under heavy load.
    if digest[0] == "0":
        _prune_call_generations()

    record = {
        "schema_version": 1,
        "event_id": clean_event,
        "slot": safe_slot,
        "cache_digest": _identity_binding_digest(current),
        "eviction_seq": int(current.get("eviction_seq") or 0),
        "rebind_seq": int(current.get("rebind_seq") or 0),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    _write_json(Path.home() / CACHE_DIR / CALL_GENERATIONS_DIR / f"{digest}.json", record)
    return True


def _load_call_generation(
    slot: str,
    event_id: str,
) -> tuple[Path | None, str | None, int | None, int | None]:
    """Return ``(snap_path, expected_digest, expected_eviction_seq, expected_rebind_seq)``."""
    clean_event = str(event_id or "").strip()
    safe_slot = _slot_suffix(str(slot or "").strip())
    if not clean_event or not safe_slot:
        return None, None, None, None
    snap_path = _call_generation_path(clean_event)
    try:
        st = snap_path.stat()
    except OSError:
        return None, None, None, None
    if time.time() - st.st_mtime > CALL_GENERATION_MAX_AGE_S:
        return snap_path, None, None, None
    snap = _read_json(snap_path)
    cache_digest = snap.get("cache_digest")
    eviction_seq = snap.get("eviction_seq")
    rebind_seq = snap.get("rebind_seq", 0)
    if (
        snap.get("schema_version") != 1
        or snap.get("event_id") != clean_event
        or _slot_suffix(str(snap.get("slot") or "")) != safe_slot
        or not isinstance(cache_digest, str)
        or not cache_digest
        or not isinstance(eviction_seq, int)
        or not isinstance(rebind_seq, int)
    ):
        return snap_path, None, None, None
    return snap_path, cache_digest, eviction_seq, rebind_seq


def _parse_dict_or_json_object(value: Any) -> tuple[dict[str, Any] | None, bool]:
    """Decode an optional dict or JSON-object string; ``(None, False)`` if invalid."""
    if value is None:
        return {}, True
    if isinstance(value, dict):
        return value, True
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            return {}, True
        if len(stripped) > MAX_STDIN_BYTES or not stripped.startswith("{"):
            return None, False
        try:
            parsed = json.loads(stripped)
        except (ValueError, RecursionError):
            return None, False
        if isinstance(parsed, dict):
            return parsed, True
    return None, False


def _non_empty_value(mapping: dict[str, Any], key: str) -> tuple[bool, Any]:
    """Return ``(present_non_empty, raw_value)`` for ``key`` in ``mapping``."""
    if key not in mapping:
        return False, None
    val = mapping.get(key)
    if val is None or (isinstance(val, str) and not val.strip()):
        return False, None
    return True, val


def _effective_call_arguments(
    suffix: str,
    tool_input: dict[str, Any],
) -> dict[str, Any] | None:
    """Flatten ``kwargs`` and ``use_tool.arguments`` with ``identity_sidecar.flatten_kwargs``."""
    try:
        outer_effective = flatten_kwargs(tool_input, "tool_input")
    except (ForeignSlotProofError, ValueError, TypeError):
        return None

    if suffix == "use_tool" and "arguments" in outer_effective:
        raw_nested = outer_effective.get("arguments")
        if raw_nested is None:
            inner_raw: dict[str, Any] = {}
        elif isinstance(raw_nested, dict):
            inner_raw = raw_nested
        elif isinstance(raw_nested, str):
            parsed_nested, ok = _parse_dict_or_json_object(raw_nested)
            if not ok or parsed_nested is None or not raw_nested.strip():
                return None
            inner_raw = parsed_nested
        else:
            return None

        try:
            inner_effective = flatten_kwargs(inner_raw, "tool_input.arguments")
        except (ForeignSlotProofError, ValueError, TypeError):
            return None

        for proof_key in ("client_session_id", "agent_uuid", "continuity_token"):
            has_outer, outer_val = _non_empty_value(outer_effective, proof_key)
            has_inner, inner_val = _non_empty_value(inner_effective, proof_key)
            if has_outer and has_inner:
                if (
                    not isinstance(outer_val, str)
                    or not isinstance(inner_val, str)
                    or outer_val.strip() != inner_val.strip()
                ):
                    return None

        outer_effective.update(inner_effective)

    return outer_effective


def _verify_effective_args_against_slot(
    *,
    effective_args: dict[str, Any],
    cached_uuid: str,
    cached_csid: str,
    cached_token: str = "",
) -> tuple[bool, bool]:
    """Return ``(allowed, input_matches_cached_csid)``."""
    has_uuid, uuid_val = _non_empty_value(effective_args, "agent_uuid")
    if has_uuid and (not isinstance(uuid_val, str) or uuid_val.strip() != cached_uuid):
        return False, False

    has_tok, tok_val = _non_empty_value(effective_args, "continuity_token")
    if has_tok and (not isinstance(tok_val, str) or tok_val.strip() != cached_token):
        return False, False

    input_matches_cached_csid = False
    has_csid, csid_val = _non_empty_value(effective_args, "client_session_id")
    if has_csid:
        if not isinstance(csid_val, str) or csid_val.strip() != cached_csid:
            return False, False
        input_matches_cached_csid = True

    if not input_matches_cached_csid:
        has_aid, _ = _non_empty_value(effective_args, "agent_id")
        if has_aid:
            return False, False

    return True, input_matches_cached_csid


def _unwrap_mcp_envelope(tool_response: Any) -> dict[str, Any] | None:
    """Unwrap ONLY the outer MCP transport wrapper into the single top-level dict."""
    if tool_response is None:
        return None

    if isinstance(tool_response, list):
        if not tool_response or not isinstance(tool_response[0], dict):
            return None
        text = tool_response[0].get("text")
        if not isinstance(text, str):
            return None
        parsed, ok = _parse_dict_or_json_object(text)
        return parsed if ok and parsed else None

    if isinstance(tool_response, str):
        parsed, ok = _parse_dict_or_json_object(tool_response)
        return parsed if ok and parsed else None

    if isinstance(tool_response, dict):
        structured = tool_response.get("structuredContent")
        if isinstance(structured, dict):
            return structured
        if "content" in tool_response and isinstance(tool_response.get("content"), list):
            parts = tool_response.get("content") or []
            if not parts or not isinstance(parts[0], dict):
                return None
            text = parts[0].get("text")
            if not isinstance(text, str):
                return None
            parsed, ok = _parse_dict_or_json_object(text)
            return parsed if ok and parsed else None
        return tool_response

    return None


def _is_unbound_status(value: Any) -> bool:
    return isinstance(value, str) and (
        value == "unbound" or value.startswith("⚪ unbound")
    )


def _is_failure_or_unbound_envelope(payload: dict[str, Any]) -> bool:
    """Require a top-level failure, typed refusal, or unbound status payload."""
    if payload.get("success") is False:
        return True
    if payload.get("refused") is True:
        return True
    if payload.get("identity_status") == "unbound" and (
        isinstance(payload.get("unbound_reason"), dict)
        or isinstance(payload.get("next_action"), (dict, str))
    ):
        return True

    if payload.get("success") is not True:
        if payload.get("resume_failed") is True:
            return True
        if str(payload.get("error_code") or "").strip().upper() in IDENTITY_REFUSAL_ERROR_CODES:
            return True

    if _is_unbound_status(payload.get("status")) and (
        isinstance(payload.get("unbound_reason"), dict)
        or isinstance(payload.get("next_action"), (dict, str))
    ):
        return True

    state_summary = payload.get("state_summary")
    if (
        payload.get("tool") in {"check_working_state", "get_governance_metrics"}
        and isinstance(state_summary, dict)
        and _is_unbound_status(state_summary.get("status"))
    ):
        return True

    return False


def _collect_envelope_texts(payload: dict[str, Any]) -> list[str]:
    """Collect top-level diagnostic / recovery prose strings (including next_action)."""
    texts: list[str] = []
    for key in ("error", "message", "hint", "detail", "guidance", "next_step"):
        val = payload.get(key)
        if isinstance(val, str) and val:
            texts.append(val)

    next_action = payload.get("next_action")
    if isinstance(next_action, str) and next_action:
        texts.append(next_action)
    elif isinstance(next_action, dict):
        for key in ("note", "hint", "message", "reason", "action"):
            val = next_action.get(key)
            if isinstance(val, str) and val:
                texts.append(val)

    state_summary = payload.get("state_summary")
    if isinstance(state_summary, dict):
        for key in ("meaning", "note"):
            val = state_summary.get(key)
            if isinstance(val, str) and val:
                texts.append(val)

    return texts


def _has_transient_or_outage_signal(payload: dict[str, Any]) -> bool:
    """Return True if the top-level payload signals a transient, DB/Redis, or validation error."""
    err_val = payload.get("error")
    err_str = err_val.strip().lower() if isinstance(err_val, str) else ""
    err_code = str(payload.get("error_code") or "").strip().upper()
    err_cat = str(payload.get("error_category") or "").strip().lower()

    if err_code in NON_EVICTABLE_ERROR_CODES:
        return True
    if err_str in NON_EVICTABLE_ERRORS:
        return True
    if err_cat in {"system_error", "validation_error"}:
        return True

    reason_str = str(payload.get("reason") or "").strip().lower()
    if reason_str in TRANSIENT_REASONS:
        return True

    for sub_name in ("details", "recovery", "surface_context", "unbound_reason"):
        sub = payload.get(sub_name)
        if isinstance(sub, dict):
            for reason_key in ("reason", "resume_rejected_reason", "error"):
                sub_reason = str(sub.get(reason_key) or "").strip().lower()
                if sub_reason in TRANSIENT_REASONS:
                    return True
            if sub.get("identity_resolution") == "failed" or sub.get("identity_resolution_failure"):
                return True

    for raw_text in _collect_envelope_texts(payload):
        lowered = raw_text.lower()
        if any(snippet in lowered for snippet in NON_EVICTABLE_TEXT_SNIPPETS):
            return True

    return False


def _infer_terminal_stable_session_reason(texts: list[str]) -> str:
    """Match an exact terminal message from unitares stable_session.py, else ''."""
    for raw_text in texts:
        lowered = raw_text.strip().lower()
        for snippet, terminal_reason in STABLE_SESSION_MESSAGE_TO_REASON:
            if snippet in lowered:
                return terminal_reason
    return ""


def _response_csid_check(
    payload: dict[str, Any],
    cached_csid: str,
) -> tuple[bool, bool]:
    """Return ``(conflict_with_cached_csid, explicitly_echoed_cached_csid)``."""
    surface = payload.get("surface_context") if isinstance(payload.get("surface_context"), dict) else {}
    unbound_reason = payload.get("unbound_reason") if isinstance(payload.get("unbound_reason"), dict) else {}

    echoed_match = False
    for candidate in (
        payload.get("session_key"),
        payload.get("client_session_id"),
        surface.get("session_key"),
        surface.get("client_session_id"),
        unbound_reason.get("session_key"),
        unbound_reason.get("client_session_id"),
    ):
        if isinstance(candidate, str) and candidate.strip():
            if candidate.strip() != cached_csid:
                return True, False
            echoed_match = True
    return False, echoed_match


def classify_dead_binding_response(
    tool_response: Any,
    *,
    cached_csid: str,
    input_matches_cached_csid: bool,
) -> str | None:
    """Return the authoritative dead-binding reason, or ``None`` if not evictable."""
    payload = _unwrap_mcp_envelope(tool_response)
    if payload is None or not _is_failure_or_unbound_envelope(payload):
        return None

    surface = payload.get("surface_context") if isinstance(payload.get("surface_context"), dict) else {}
    if payload.get("handler_invoked") is True or surface.get("handler_invoked") is True:
        return None

    recovery = payload.get("recovery") if isinstance(payload.get("recovery"), dict) else {}
    rec_reason = str(recovery.get("reason") or "").strip().lower()
    err_code = str(payload.get("error_code") or "").strip().upper()
    is_session_error_resume_failed = (
        err_code == "SESSION_ERROR" and rec_reason == "resume_failed"
    )
    if (
        err_code
        and err_code not in IDENTITY_REFUSAL_ERROR_CODES
        and not is_session_error_resume_failed
    ):
        return None

    csid_conflict, echoed_cached_csid = _response_csid_check(payload, cached_csid)
    if csid_conflict:
        return None
    if not (input_matches_cached_csid or echoed_cached_csid):
        return None

    if _has_transient_or_outage_signal(payload):
        return None

    err_val = payload.get("error")
    err_str = err_val.strip().lower() if isinstance(err_val, str) else ""
    reason_str = str(payload.get("reason") or "").strip().lower()

    details = payload.get("details") if isinstance(payload.get("details"), dict) else {}
    unbound_reason = payload.get("unbound_reason") if isinstance(payload.get("unbound_reason"), dict) else {}

    surface_rej = str(surface.get("resume_rejected_reason") or "").strip().lower()
    unbound_rej = str(unbound_reason.get("resume_rejected_reason") or "").strip().lower()
    detail_reason = str(details.get("reason") or "").strip().lower()

    texts = _collect_envelope_texts(payload)

    # 1. stable_session_id_rejected — MUST carry an explicit terminal reason
    if (
        err_str == "stable_session_id_rejected"
        or err_code == "STABLE_SESSION_ID_REJECTED"
        or surface_rej == "stable_session_id_rejected"
        or unbound_rej == "stable_session_id_rejected"
        or rec_reason == "stable_session_id_rejected"
    ):
        specific_reason = (
            reason_str
            or detail_reason
            or str(unbound_reason.get("reason") or "").strip().lower()
            or str(surface.get("reason") or "").strip().lower()
            or str(recovery.get("subreason") or "").strip().lower()
        )
        if specific_reason:
            if specific_reason in DEAD_STABLE_SESSION_REASONS:
                return f"stable_session_id_rejected:{specific_reason}"
            return None
        inferred = _infer_terminal_stable_session_reason(texts)
        if inferred:
            return f"stable_session_id_rejected:{inferred}"
        return None

    # identity() / onboard() error_response wrapping stable_session.refusal
    # (error_response auto-classifies error_code="SESSION_ERROR" when omitted).
    if payload.get("success") is False and (
        rec_reason == "resume_failed" or err_code == "RESUME_FAILED"
    ):
        inferred = _infer_terminal_stable_session_reason(texts)
        if inferred:
            return f"stable_session_id_rejected:{inferred}"

    # 2. Structured identity-refusal & unbound metrics envelopes (including
    # compact `check_working_state` where `unbound_reason` is omitted and the
    # server's terminal sentence is surfaced in `next_action.note`).
    state_summary = payload.get("state_summary")
    is_structured_identity_refusal = (
        err_code in IDENTITY_REFUSAL_ERROR_CODES
        or isinstance(payload.get("unbound_reason"), dict)
        or (
            payload.get("identity_status") == "unbound"
            and isinstance(payload.get("next_action"), (dict, str))
        )
        or bool(surface_rej)
        or (
            payload.get("refused") is True
            and payload.get("rollout_flag") == "STRICT_IDENTITY_REQUIRED"
            and payload.get("status") == "identity_required"
        )
        or (
            payload.get("resume_failed") is True
            and err_str == "session_resolve_miss"
            and not err_code
        )
        or (
            _is_unbound_status(payload.get("status"))
            and isinstance(payload.get("next_action"), (dict, str))
        )
        or (
            payload.get("tool") in {"check_working_state", "get_governance_metrics"}
            and isinstance(state_summary, dict)
            and _is_unbound_status(state_summary.get("status"))
            and isinstance(payload.get("next_action"), (dict, str))
        )
    )
    if not is_structured_identity_refusal:
        return None

    if (
        payload.get("caller_sent_session_id") is False
        or surface.get("caller_sent_session_id") is False
        or unbound_reason.get("caller_sent_session_id") is False
    ):
        return None

    if surface.get("continuity_token_invalid") is True:
        return None

    lowered_texts = [t.lower() for t in texts]
    if any("you sent no client_session_id" in t for t in lowered_texts):
        return None

    next_action = payload.get("next_action")
    structured_miss_texts = [
        str(payload.get("hint") or "").lower(),
        str(next_action.get("note") or "").lower()
        if isinstance(next_action, dict)
        else (next_action.lower() if isinstance(next_action, str) else ""),
    ]
    if err_code in {
        "IDENTITY_REQUIRED",
        "UNBOUND_CALL",
        "SESSION_ID_NAMES_NO_IDENTITY",
        "SESSION_RESOLVE_MISS",
    }:
        structured_miss_texts.append(str(payload.get("message") or "").lower())

    inferred_terminal = _infer_terminal_stable_session_reason(structured_miss_texts)
    if inferred_terminal:
        return f"stable_session_id_rejected:{inferred_terminal}"

    if any(SESSION_ID_NAMES_NO_IDENTITY_SNIPPET in t for t in structured_miss_texts):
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
        or str(unbound_reason.get("error") or "").strip().lower() == "session_resolve_miss"
    )
    caller_sent_true = (
        payload.get("caller_sent_session_id") is True
        or surface.get("caller_sent_session_id") is True
        or unbound_reason.get("caller_sent_session_id") is True
    )
    if has_explicit_miss and caller_sent_true:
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
    if host not in {"claude", "codex"}:
        return "none"
    if not stdin_payload or len(stdin_payload) > MAX_STDIN_BYTES:
        return "none"

    try:
        data = json.loads(stdin_payload)
    except Exception:
        return "none"
    if not isinstance(data, dict):
        return "none"

    event_id = str(data.get("tool_use_id") or data.get("tool_call_id") or "").strip()
    if not event_id:
        return "none"

    session = load_authoritative_session_for_hook(workspace, stdin_payload)
    slot_for_cleanup = str((session or {}).get("slot") or "").strip()
    snap_path: Path | None = None
    expected_cache_digest: str | None = None
    expected_eviction_seq: int | None = None
    expected_rebind_seq: int | None = None
    if slot_for_cleanup:
        (
            snap_path,
            expected_cache_digest,
            expected_eviction_seq,
            expected_rebind_seq,
        ) = _load_call_generation(slot_for_cleanup, event_id)

    try:
        if not session or session.get("prior_process") is True:
            return "none"

        slot = str(session.get("slot") or "").strip()
        cached_uuid = str(session.get("uuid") or "").strip()
        cached_csid = str(session.get("client_session_id") or "").strip()
        cached_token = str(session.get("continuity_token") or "").strip()
        if not slot or not cached_uuid or not cached_csid:
            return "none"

        # Fail closed when pre-call observation is missing, malformed, expired,
        # or already consumed (prevents redelivered/untracked refusals from
        # evicting a restored binding with the same (uuid, csid)).
        if snap_path is None or expected_cache_digest is None:
            return "none"

        suffix = governance_tool_suffix(data.get("tool_name"), host=host)
        if suffix is None:
            return "none"

        raw_input = data.get("tool_input")
        if raw_input is None:
            raw_input = {}
        if not isinstance(raw_input, dict):
            return "none"

        effective_args = _effective_call_arguments(suffix, raw_input)
        if effective_args is None:
            return "none"

        input_ok, input_matches_cached_csid = _verify_effective_args_against_slot(
            effective_args=effective_args,
            cached_uuid=cached_uuid,
            cached_csid=cached_csid,
            cached_token=cached_token,
        )
        if not input_ok:
            return "none"

        raw_response = data.get("tool_response")
        rejection = classify_dead_binding_response(
            raw_response,
            cached_csid=cached_csid,
            input_matches_cached_csid=input_matches_cached_csid,
        )
        if not rejection:
            return "none"

        # If PID verification fails (""), still evict the dead binding so
        # PreToolUse stops re-injecting it, while post-identity's non-empty
        # anchor requirement fails closed to strict S11 declared-lineage rules.
        host_proc_anchor = current_host_process_anchor()

        home_cache = _cache_path("session", Path.home(), slot)
        workspace_cache = _cache_path("session", _workspace_path(str(workspace)), slot)

        def same_binding(record: dict[str, Any]) -> bool:
            return (
                record.get("uuid") == cached_uuid
                and record.get("client_session_id") == cached_csid
            )

        def mark_stale(current: dict[str, Any]) -> dict[str, Any] | None:
            if not same_binding(current) or current.get("prior_process") is True:
                return None
            if _identity_binding_digest(current) != expected_cache_digest:
                return None
            if int(current.get("eviction_seq") or 0) != expected_eviction_seq:
                return None
            if int(current.get("rebind_seq") or 0) != expected_rebind_seq:
                return None
            if current.get("continuity_token"):
                current["continuity_token"] = ""
            current["eviction_seq"] = int(current.get("eviction_seq") or 0) + 1
            current["prior_process"] = True
            current["prior_process_reason"] = "server_rejected"
            current["rejected_binding"] = f"{cached_uuid}:{cached_csid}"
            current["rejected_host_proc"] = host_proc_anchor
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
    finally:
        if snap_path is not None:
            try:
                snap_path.unlink(missing_ok=True)
            except OSError:
                pass


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Evict server-rejected UNITARES session bindings on PostToolUse."
    )
    parser.add_argument("--host", choices=("claude", "codex"), default="claude")
    parser.add_argument("--workspace", default=os.getcwd())
    parser.add_argument("--record-generation", action="store_true")
    parser.add_argument("--slot", default="")
    parser.add_argument("--event-id", default="")
    args = parser.parse_args(argv)

    if args.record_generation:
        try:
            record_call_generation(args.workspace, args.slot, args.event_id)
        except Exception:
            pass
        return 0

    os.environ.setdefault("UNITARES_HOOK_HOST_PID", str(os.getppid()))

    try:
        raw_bytes = sys.stdin.buffer.read(MAX_STDIN_BYTES + 1)
        if len(raw_bytes) <= MAX_STDIN_BYTES:
            raw = raw_bytes.decode("utf-8", errors="replace")
            evict_if_stale(args.workspace, raw, host=args.host)
    except Exception:
        pass

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
