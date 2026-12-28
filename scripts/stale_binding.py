#!/usr/bin/env python3
"""PostToolUse self-eviction for server-rejected UNITARES session bindings.

When the UNITARES server restarts against a fresh database, rotates its
continuity secret, deletes an agent, or expires a non-keyed session under
``STRICT_IDENTITY_REQUIRED``, a live host process can still hold an unmarked
(``prior_process: false``) ``~/.unitares/session-<slot>.json`` cache. Without
self-eviction, ``PreToolUse`` keeps re-injecting the dead ``client_session_id``
on every governance call while simultaneously denying ``start_session(force_new=true)``
as a duplicate mint — wedging the session until manual cache surgery.

This helper avoids ``identity_sidecar`` (and its ``governance_call_inject``
import chain), relying only on the Python standard library plus
``_session_cache_io`` (which locks via ``fcntl`` on POSIX and ``msvcrt`` on
Windows). It inspects ``PostToolUse`` payloads for authoritative dead-binding
rejections on calls that:
1. carry a valid, unexpired slot-scoped pre-call observation record from
   ``hooks/pre-governance-call`` for ``(slot, tool_use_id)`` (fail-closed when
   missing, redelivered, slot-mismatched, or older than 3600s); and
2. are proven to have used the slot's cached ``client_session_id`` (via
   non-conflicting ``effective_args["client_session_id"] == cached_csid`` after
   2-level ``kwargs`` / ``use_tool.arguments`` unwrapping, via pre-call
   observation ``used_cached_csid == True`` when ``PostToolUse`` omits the
   rewritten ``client_session_id``, or via the server refusal payload
   explicitly echoing ``cached_csid``).

When matched, marks the slot cache ``prior_process: true`` with
``prior_process_reason: "server_rejected"``, scoped to both
``rejected_binding == f"{cached_uuid}:{cached_csid}"`` and
``rejected_host_proc == current_host_process_anchor()``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from _session_cache_io import update_session_cache  # noqa: E402
from _session_lookup import load_authoritative_session_for_hook  # noqa: E402
from governance_tool_name import (
    governance_server_aliases,
    governance_tool_suffix,
    parse_mcp_tool_name,
)
from session_cache import (  # noqa: E402
    CACHE_DIR,
    _cache_path,
    _read_json,
    _slot_suffix,
    _workspace_path,
    _write_json,
)

MAX_STDIN_BYTES = 1_048_576
# Matches unitares/src/services/tool_dispatch_service.py:64 (2 kwargs levels).
MAX_KWARGS_DEPTH = 2
UPSTREAM_NAME_PREFIX = "mcp_unitares_"
CALL_GENERATIONS_DIR = "call-generations"
CALL_GENERATION_MAX_AGE_S = 3600.0
PROOF_CONFLICT_KEYS = ("client_session_id", "continuity_token", "agent_uuid")

_APP_PAYLOAD_MARKERS = frozenset(
    {
        "success",
        "resume_failed",
        "error_code",
        "identity_status",
        "refused",
    }
)

DEAD_STABLE_SESSION_REASONS = frozenset(
    {
        "tag_mismatch",
        "no_such_agent",
        "agent_deleted",
        "legacy_session_id",
        "ambiguous_prefix",
    }
)

IDENTITY_REFUSAL_ERROR_CODES = frozenset(
    {
        "IDENTITY_REQUIRED",
        "UNBOUND_CALL",
        "SESSION_ID_NAMES_NO_IDENTITY",
        "SESSION_RESOLVE_MISS",
        "STABLE_SESSION_ID_REJECTED",
        "RESUME_FAILED",
    }
)

TRANSIENT_REASONS = frozenset(
    {
        "pg_lookup_exception",
        "lookup_unavailable",
        "transport_error",
        "timeout",
    }
)

NON_EVICTABLE_ERROR_CODES = frozenset(
    {
        "TIMEOUT",
        "SERVER_ERROR",
        "INTERNAL_ERROR",
        "DB_ERROR",
        "PATH2_DB_FAIL",
        "TRANSPORT_ERROR",
        "VALIDATION_ERROR",
    }
)

NON_EVICTABLE_ERRORS = frozenset(
    {
        "timeout",
        "server_error",
        "internal_error",
        "db_error",
        "path2_db_fail",
        "lookup_unavailable",
        "validation_error",
    }
)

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

# Exact server-authored terminal sentences from unitares identity/stable_session.py.
STABLE_SESSION_MESSAGE_TO_REASON = (
    ("no active agent owns this client_session_id", "no_such_agent"),
    ("this client_session_id is not valid for any agent", "tag_mismatch"),
    ("the agent this client_session_id names was deleted", "agent_deleted"),
    ("this server no longer accepts agent-", "legacy_session_id"),
    (
        "this client_session_id's uuid prefix matches more than one agent",
        "ambiguous_prefix",
    ),
)

# Exact sentence from unitares identity_bootstrap.SESSION_ID_NAMES_NO_IDENTITY
# emitted only when caller_sent_session_id=True and cause == "session_miss".
SESSION_ID_NAMES_NO_IDENTITY_SNIPPET = (
    "the client_session_id on this call names no identity on this server"
)


class InvalidCallArgumentsError(ValueError):
    """Raised when ``kwargs`` or ``use_tool`` arguments cannot be canonicalized
    or carry conflicting proof values across layers."""


def safe_int(value: Any, default: int = 0) -> int:
    """Coerce an integer cache field safely without raising on malformed values."""
    if isinstance(value, bool) or value is None:
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def canonical_inner_tool_name(value: object) -> str:
    """Normalize an inner ``use_tool`` ``tool_name`` without ``fcntl``/sidecar imports."""
    if not isinstance(value, str):
        raise InvalidCallArgumentsError("tool_name is not a string")
    stripped = value.strip()
    parsed = parse_mcp_tool_name(stripped)
    if parsed:
        name = parsed[1].casefold()
    else:
        lower_s = stripped.casefold()
        name = lower_s
        if lower_s.startswith("mcp_"):
            rest = lower_s[4:]
            for alias in sorted(
                governance_server_aliases("agy"), key=len, reverse=True
            ):
                prefix = f"{alias}_"
                if rest.startswith(prefix) and len(rest) > len(prefix):
                    name = rest[len(prefix) :]
                    break
    if name.startswith(UPSTREAM_NAME_PREFIX):
        name = name[len(UPSTREAM_NAME_PREFIX) :]
    if not name or name.startswith("mcp_") or name != name.strip() or len(name) > 100:
        raise InvalidCallArgumentsError(f"ambiguous tool_name: {value!r}")
    return name


def _non_empty_value(mapping: dict[str, Any], key: str) -> tuple[bool, Any]:
    """Return ``(present_non_empty, raw_value)`` for ``key`` in ``mapping``."""
    if key not in mapping:
        return False, None
    val = mapping.get(key)
    if val is None or (isinstance(val, str) and not val.strip()):
        return False, None
    return True, val


def _check_layer_proof_conflicts(
    existing: dict[str, Any],
    incoming: dict[str, Any],
) -> None:
    """Raise ``InvalidCallArgumentsError`` if two layers carry different proof."""
    for proof_key in PROOF_CONFLICT_KEYS:
        has_a, val_a = _non_empty_value(existing, proof_key)
        has_b, val_b = _non_empty_value(incoming, proof_key)
        if has_a and has_b:
            if (
                not isinstance(val_a, str)
                or not isinstance(val_b, str)
                or val_a.strip() != val_b.strip()
            ):
                raise InvalidCallArgumentsError(
                    f"conflicting {proof_key} across argument layers"
                )


def flatten_kwargs(
    arguments: dict[str, Any],
    where: str = "arguments",
    *,
    max_depth: int = MAX_KWARGS_DEPTH,
    reject_proof_conflicts: bool = True,
) -> dict[str, Any]:
    """Unwrap up to ``max_depth`` (default 2) ``kwargs`` dicts or JSON strings.

    When ``reject_proof_conflicts`` is True, raises ``InvalidCallArgumentsError``
    if an outer layer and an inner ``kwargs`` layer specify different non-empty
    values for ``client_session_id``, ``continuity_token``, or ``agent_uuid``.
    """
    if not isinstance(arguments, dict):
        raise InvalidCallArgumentsError(f"{where} must be a dict")
    flat = {key: value for key, value in arguments.items() if key != "kwargs"}
    layer: dict[str, Any] = arguments
    for _ in range(max_depth):
        if "kwargs" not in layer:
            return flat
        wrapped = layer["kwargs"]
        if wrapped is None or (isinstance(wrapped, str) and (not wrapped.strip())):
            return flat
        if isinstance(wrapped, str):
            stripped = wrapped.strip()
            if len(stripped) > MAX_STDIN_BYTES or not stripped.startswith("{"):
                wrapped = None
            else:
                try:
                    wrapped = json.loads(stripped)
                except (ValueError, RecursionError):
                    wrapped = None
        if not isinstance(wrapped, dict):
            raise InvalidCallArgumentsError(
                f"{where}.kwargs is not an object or JSON object string"
            )
        layer_items = {key: value for key, value in wrapped.items() if key != "kwargs"}
        if reject_proof_conflicts:
            _check_layer_proof_conflicts(flat, layer_items)
        flat.update(layer_items)
        layer = wrapped
    if "kwargs" in layer:
        raise InvalidCallArgumentsError(
            f"{where}.kwargs nested more than {max_depth} deep"
        )
    return flat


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


_USE_TOOL_FORWARDED_FIELDS = ("client_session_id", "continuity_token", "agent_id")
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


def _target_treats_agent_id_as_filter_or_target(
    target: str, inner_flat: dict[str, Any]
) -> bool:
    if target in _AGENT_ID_FILTER_OR_TARGET_TOOLS:
        return True
    if target == "knowledge":
        return (
            str(inner_flat.get("action") or "").strip().casefold()
            in _KNOWLEDGE_BROWSE_ACTIONS
        )
    return False


def unwrap_use_tool_arguments(
    outer_flat: dict[str, Any],
) -> tuple[str, dict[str, Any]]:
    """Validate and extract inner ``use_tool(tool_name=..., arguments=...)`` arguments.

    Matches ``merge_use_tool_outer_identity`` in ``unitares``: accepts
    ``arguments`` as ``None``, ``dict``, or JSON-object ``str``, unwraps up to
    2 ``kwargs`` levels, rejects cross-layer proof conflicts, and forwards
    outer ``client_session_id``, ``continuity_token``, and ``agent_id`` (except
    when the target tool treats ``agent_id`` as a filter or target parameter)
    when absent in inner ``arguments`` (never outer ``parent_agent_id``,
    ``spawn_reason``, or ``force_new``).
    """
    target = canonical_inner_tool_name(outer_flat.get("tool_name"))
    if target == "use_tool":
        raise InvalidCallArgumentsError("use_tool cannot invoke use_tool")

    raw_nested = outer_flat.get("arguments")
    if raw_nested is None:
        inner_raw: dict[str, Any] = {}
    elif isinstance(raw_nested, dict):
        inner_raw = raw_nested
    elif isinstance(raw_nested, str):
        if not raw_nested.strip():
            raise InvalidCallArgumentsError("empty string use_tool.arguments")
        parsed_nested, ok = _parse_dict_or_json_object(raw_nested)
        if not ok or parsed_nested is None:
            raise InvalidCallArgumentsError("invalid JSON string use_tool.arguments")
        inner_raw = parsed_nested
    else:
        raise InvalidCallArgumentsError("use_tool.arguments must be a JSON object")

    inner_flat = flatten_kwargs(inner_raw, "tool_input.arguments")
    _check_layer_proof_conflicts(outer_flat, inner_flat)
    skip_agent_id = _target_treats_agent_id_as_filter_or_target(target, inner_flat)
    if not skip_agent_id:
        has_oa, val_oa = _non_empty_value(outer_flat, "agent_id")
        has_ia, val_ia = _non_empty_value(inner_flat, "agent_id")
        if (
            has_oa
            and has_ia
            and (
                not isinstance(val_oa, str)
                or not isinstance(val_ia, str)
                or val_oa.strip() != val_ia.strip()
            )
        ):
            raise InvalidCallArgumentsError(
                "conflicting agent_id across argument layers"
            )

    merged = dict(inner_flat)
    for fwd_key in _USE_TOOL_FORWARDED_FIELDS:
        if fwd_key == "agent_id" and skip_agent_id:
            continue
        has_outer, outer_val = _non_empty_value(outer_flat, fwd_key)
        if fwd_key not in merged and has_outer:
            merged[fwd_key] = outer_val
    return target, merged


def current_host_process_anchor() -> str:
    """Return verified ``pid:<pid>:<lstart>`` from ``UNITARES_HOOK_HOST_PID``, else ``""``.

    Inspects ONLY ``UNITARES_HOOK_HOST_PID`` (exported fresh on every hook
    invocation by ``run-hook.cmd`` and the hook wrappers). Returns ``""`` when
    unset, invalid, dead, or unverifiable via ``ps -o lstart= -p <pid>``,
    causing ``pre-governance-call`` and ``post-identity`` to fail closed to
    strict S11 declared-lineage rules.
    """
    raw_pid = str(os.environ.get("UNITARES_HOOK_HOST_PID") or "").strip()
    if not raw_pid:
        return ""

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


def _call_generation_digest(slot: str, event_id: str) -> str:
    safe_slot = _slot_suffix(str(slot or "").strip())
    clean_event = str(event_id or "").strip()
    return hashlib.sha256(f"{safe_slot}\0{clean_event}".encode("utf-8")).hexdigest()[
        :24
    ]


def _call_generation_path(slot: str, event_id: str) -> Path:
    return (
        Path.home()
        / CACHE_DIR
        / CALL_GENERATIONS_DIR
        / f"{_call_generation_digest(slot, event_id)}.json"
    )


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
    """Hash ONLY identity-binding state (including random ``binding_incarnation``)."""
    if not record:
        return "empty"
    projection = {
        "uuid": str(record.get("uuid") or ""),
        "client_session_id": str(record.get("client_session_id") or ""),
        "prior_process": bool(record.get("prior_process") is True),
        "binding_incarnation": str(record.get("binding_incarnation") or ""),
        "eviction_seq": safe_int(record.get("eviction_seq")),
        "rebind_seq": safe_int(record.get("rebind_seq")),
    }
    return hashlib.sha256(
        json.dumps(projection, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def record_call_generation(
    workspace: str | Path,
    slot: str,
    event_id: str,
    *,
    used_cached_csid: bool = False,
    session_record: dict[str, Any] | None = None,
) -> bool:
    """Record a lock-free pre-call identity-binding observation for ``(slot, event_id)``."""
    raw_slot = str(slot or "").strip()
    safe_slot = _slot_suffix(raw_slot)
    clean_event = str(event_id or "").strip()
    if not safe_slot or not clean_event:
        return False

    home_unitares = Path.home() / CACHE_DIR
    if not home_unitares.is_dir():
        return False

    if session_record is not None:
        current = session_record
    else:
        current = (
            load_authoritative_session_for_hook(
                workspace,
                json.dumps({"session_id": raw_slot}),
            )
            or {}
        )

    digest = _call_generation_digest(safe_slot, clean_event)
    if digest[0] == "0":
        _prune_call_generations()

    record = {
        "schema_version": 1,
        "event_id": clean_event,
        "slot": safe_slot,
        "cache_digest": _identity_binding_digest(current),
        "eviction_seq": safe_int(current.get("eviction_seq")),
        "rebind_seq": safe_int(current.get("rebind_seq")),
        "used_cached_csid": bool(used_cached_csid),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    _write_json(
        Path.home() / CACHE_DIR / CALL_GENERATIONS_DIR / f"{digest}.json", record
    )
    return True


def discard_call_generation(slot: str, event_id: str) -> None:
    """Opportunistically remove a ``(slot, event_id)`` observation after a committed write."""
    safe_slot = _slot_suffix(str(slot or "").strip())
    clean_event = str(event_id or "").strip()
    if not safe_slot or not clean_event:
        return
    snap_path = _call_generation_path(safe_slot, clean_event)
    if not snap_path.is_file() or snap_path.is_symlink():
        return
    snap = _read_json(snap_path)
    stored_slot = _slot_suffix(str(snap.get("slot") or ""))
    if stored_slot and stored_slot != safe_slot:
        return
    try:
        snap_path.unlink(missing_ok=True)
    except OSError:
        pass


def _load_call_generation(
    slot: str,
    event_id: str,
) -> tuple[Path | None, str | None, int | None, int | None, bool, bool]:
    """Return ``(snap_path, expected_digest, expected_eviction_seq, expected_rebind_seq, obs_used_csid, can_unlink)``."""
    clean_event = str(event_id or "").strip()
    safe_slot = _slot_suffix(str(slot or "").strip())
    if not clean_event or not safe_slot:
        return None, None, None, None, False, False
    snap_path = _call_generation_path(safe_slot, clean_event)
    if snap_path.is_symlink():
        return None, None, None, None, False, False
    try:
        st = snap_path.stat()
    except OSError:
        return None, None, None, None, False, False
    snap = _read_json(snap_path)
    stored_slot = _slot_suffix(str(snap.get("slot") or ""))
    if stored_slot and stored_slot != safe_slot:
        return None, None, None, None, False, False
    if time.time() - st.st_mtime > CALL_GENERATION_MAX_AGE_S:
        return snap_path, None, None, None, False, True
    cache_digest = snap.get("cache_digest")
    eviction_seq = snap.get("eviction_seq")
    rebind_seq = snap.get("rebind_seq", 0)
    obs_used_csid = snap.get("used_cached_csid") is True
    if (
        snap.get("schema_version") != 1
        or snap.get("event_id") != clean_event
        or stored_slot != safe_slot
        or not isinstance(cache_digest, str)
        or not cache_digest
        or not isinstance(eviction_seq, int)
        or isinstance(eviction_seq, bool)
        or not isinstance(rebind_seq, int)
        or isinstance(rebind_seq, bool)
    ):
        return snap_path, None, None, None, False, True
    return snap_path, cache_digest, eviction_seq, rebind_seq, obs_used_csid, True


def _effective_call_arguments(
    suffix: str,
    tool_input: dict[str, Any],
) -> dict[str, Any] | None:
    """Flatten 2-level ``kwargs`` and ``use_tool.arguments`` fail-closed."""
    try:
        outer_effective = flatten_kwargs(tool_input, "tool_input")
    except (InvalidCallArgumentsError, ValueError, TypeError):
        return None

    if suffix == "use_tool":
        if "arguments" not in outer_effective and "tool_name" not in outer_effective:
            return outer_effective
        try:
            _target, merged = unwrap_use_tool_arguments(outer_effective)
        except (InvalidCallArgumentsError, ValueError, TypeError):
            return None
        return merged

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


def _unwrap_mcp_envelope(tool_response: Any, _depth: int = 0) -> dict[str, Any] | None:
    """Unwrap ONLY outer MCP / JSON-RPC transport wrappers into the application dict.

    Stops immediately once a dictionary carries any top-level application marker
    (``success``, ``resume_failed``, ``error_code``, ``identity_status``, or
    ``refused``) so domain payloads containing ``content`` or ``result`` fields
    are never descended into.
    """
    if tool_response is None or _depth > 3:
        return None

    if isinstance(tool_response, list):
        if not tool_response or not isinstance(tool_response[0], dict):
            return None
        text = tool_response[0].get("text")
        if not isinstance(text, str):
            return None
        parsed, ok = _parse_dict_or_json_object(text)
        return _unwrap_mcp_envelope(parsed, _depth + 1) if ok and parsed else None

    if isinstance(tool_response, str):
        parsed, ok = _parse_dict_or_json_object(tool_response)
        return _unwrap_mcp_envelope(parsed, _depth + 1) if ok and parsed else None

    if isinstance(tool_response, dict):
        if any(marker in tool_response for marker in _APP_PAYLOAD_MARKERS):
            return tool_response
        structured = tool_response.get("structuredContent")
        if isinstance(structured, dict):
            return _unwrap_mcp_envelope(structured, _depth + 1)
        if "content" in tool_response and isinstance(
            tool_response.get("content"), list
        ):
            parts = tool_response.get("content") or []
            if not parts or not isinstance(parts[0], dict):
                return None
            text = parts[0].get("text")
            if not isinstance(text, str):
                return None
            parsed, ok = _parse_dict_or_json_object(text)
            return _unwrap_mcp_envelope(parsed, _depth + 1) if ok and parsed else None
        if "result" in tool_response:
            unwrapped_result = _unwrap_mcp_envelope(
                tool_response.get("result"), _depth + 1
            )
            if unwrapped_result is not None:
                return unwrapped_result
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
        if (
            str(payload.get("error_code") or "").strip().upper()
            in IDENTITY_REFUSAL_ERROR_CODES
        ):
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
            if sub.get("identity_resolution") == "failed" or sub.get(
                "identity_resolution_failure"
            ):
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
    surface = (
        payload.get("surface_context")
        if isinstance(payload.get("surface_context"), dict)
        else {}
    )
    unbound_reason = (
        payload.get("unbound_reason")
        if isinstance(payload.get("unbound_reason"), dict)
        else {}
    )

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

    surface = (
        payload.get("surface_context")
        if isinstance(payload.get("surface_context"), dict)
        else {}
    )
    unbound_reason = (
        payload.get("unbound_reason")
        if isinstance(payload.get("unbound_reason"), dict)
        else {}
    )
    if payload.get("handler_invoked") is True or surface.get("handler_invoked") is True:
        return None

    # Explicit server evidence that no client_session_id was sent on the call
    # ALWAYS vetoes eviction before any terminal branch (including when a
    # pre-call observation recorded `used_cached_csid: True`).
    if (
        payload.get("caller_sent_session_id") is False
        or surface.get("caller_sent_session_id") is False
        or unbound_reason.get("caller_sent_session_id") is False
    ):
        return None
    if surface.get("continuity_token_invalid") is True:
        return None

    texts = _collect_envelope_texts(payload)
    lowered_texts = [t.lower() for t in texts]
    if any("you sent no client_session_id" in t for t in lowered_texts):
        return None

    recovery = (
        payload.get("recovery") if isinstance(payload.get("recovery"), dict) else {}
    )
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

    surface_rej = str(surface.get("resume_rejected_reason") or "").strip().lower()
    unbound_rej = (
        str(unbound_reason.get("resume_rejected_reason") or "").strip().lower()
    )
    detail_reason = str(details.get("reason") or "").strip().lower()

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
    if payload.get("success") is False and (
        rec_reason == "resume_failed" or err_code == "RESUME_FAILED"
    ):
        inferred = _infer_terminal_stable_session_reason(texts)
        if inferred:
            return f"stable_session_id_rejected:{inferred}"

    # 2. Structured identity-refusal & unbound metrics envelopes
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
        or (payload.get("resume_failed") is True and err_str == "session_resolve_miss")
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
        or str(unbound_reason.get("reason") or "").strip().lower()
        == "session_resolve_miss"
        or str(unbound_reason.get("error") or "").strip().lower()
        == "session_resolve_miss"
    )
    if has_explicit_miss:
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
    obs_used_cached_csid = False
    can_unlink = False
    if slot_for_cleanup:
        (
            snap_path,
            expected_cache_digest,
            expected_eviction_seq,
            expected_rebind_seq,
            obs_used_cached_csid,
            can_unlink,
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

        if suffix == "use_tool":
            try:
                outer_flat = flatten_kwargs(raw_input, "tool_input")
            except (InvalidCallArgumentsError, ValueError, TypeError):
                return "none"
            outer_ok, _ = _verify_effective_args_against_slot(
                effective_args=outer_flat,
                cached_uuid=cached_uuid,
                cached_csid=cached_csid,
                cached_token=cached_token,
            )
            if not outer_ok:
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

        # If PreToolUse recorded `used_cached_csid=True` (e.g. injected via
        # `updatedInput`) and PostToolUse carries the original un-rewritten
        # `tool_input` without conflicting proof fields, treat it as proven.
        used_cached_csid = input_matches_cached_csid or obs_used_cached_csid

        raw_response = data.get("tool_response")
        rejection = classify_dead_binding_response(
            raw_response,
            cached_csid=cached_csid,
            input_matches_cached_csid=used_cached_csid,
        )
        if not rejection:

            def _affirmative_ok(val: Any, depth: int = 0) -> bool | None:
                if depth > 8:
                    return None
                if isinstance(val, list):
                    verdicts = [_affirmative_ok(item, depth + 1) for item in val]
                    return (
                        False
                        if False in verdicts
                        else (True if True in verdicts else None)
                    )
                if not isinstance(val, dict):
                    return None
                surf = (
                    val.get("surface_context")
                    if isinstance(val.get("surface_context"), dict)
                    else {}
                )
                ubr = (
                    val.get("unbound_reason")
                    if isinstance(val.get("unbound_reason"), dict)
                    else {}
                )
                st_low = str(val.get("status") or "").strip().lower()
                sm_low = (
                    str(val["state_summary"].get("status") or "").strip().lower()
                    if isinstance(val.get("state_summary"), dict)
                    else ""
                )
                bi = (
                    val.get("bound_identity")
                    if isinstance(val.get("bound_identity"), dict)
                    else {}
                )
                resp_u = {
                    u.strip()
                    for u in (
                        val.get("agent_uuid"),
                        val.get("uuid"),
                        bi.get("agent_uuid"),
                        bi.get("uuid"),
                        surf.get("agent_uuid"),
                        surf.get("uuid"),
                        ubr.get("agent_uuid"),
                        ubr.get("uuid"),
                    )
                    if isinstance(u, str) and u.strip()
                }
                resp_c = {
                    c.strip()
                    for c in (
                        val.get("client_session_id"),
                        val.get("session_key"),
                        bi.get("client_session_id"),
                        bi.get("session_key"),
                    )
                    if isinstance(c, str) and c.strip()
                }
                _fail_st = {
                    "error",
                    "failed",
                    "refused",
                    "rejected",
                    "rebind_refused",
                    "duplicate_mint_refused",
                    "cancelled",
                    "canceled",
                    "timed_out",
                    "timeout",
                    "aborted",
                    "denied",
                }
                bad_flags = (
                    val.get("isError") is True
                    or val.get("is_error") is True
                    or "Err" in val
                    or val.get("success") is False
                    or val.get("refused") is True
                    or val.get("archived") is True
                    or val.get("resume_failed") is True
                    or val.get("cancelled") is True
                    or val.get("canceled") is True
                    or val.get("timed_out") is True
                    or val.get("bound") is False
                    or val.get("rebound") is False
                    or bool(val.get("rebind_refused"))
                    or bool(val.get("credentials_withheld"))
                    or bool(val.get("unbound_reason"))
                    or bool(str(surf.get("resume_rejected_reason") or "").strip())
                    or val.get("error") not in (None, False, "")
                    or bool(str(val.get("error_code") or "").strip())
                    or str(val.get("decision") or "").strip().lower()
                    in {"deny", "block", "reject"}
                    or str(val.get("identity_status") or "").strip().lower()
                    in {
                        "unbound",
                        "archived",
                        "cancelled",
                        "canceled",
                        "failed",
                        "error",
                    }
                    or st_low in _fail_st
                    or sm_low in _fail_st
                    or st_low.endswith("unbound")
                    or sm_low.endswith("unbound")
                    or _is_failure_or_unbound_envelope(val)
                    or _response_csid_check(val, cached_csid)[0]
                    or bool(resp_u - {cached_uuid})
                    or bool(resp_c - {cached_csid})
                )
                if bad_flags:
                    return False
                nested = [
                    _affirmative_ok(val[k], depth + 1)
                    for k in (
                        "structuredContent",
                        "result",
                        "content",
                        "raw_governance",
                        "Ok",
                    )
                    if k in val
                ]
                txt = val.get("text")
                if isinstance(txt, str) and txt.strip().startswith(("{", "[")):
                    try:
                        nested.append(_affirmative_ok(json.loads(txt), depth + 1))
                    except Exception:
                        pass
                return (
                    False
                    if False in nested
                    else (
                        True if (val.get("success") is True or True in nested) else None
                    )
                )

            inner_s = (
                unwrap_use_tool_arguments(outer_flat)[0]
                if suffix == "use_tool"
                else suffix
            )
            is_sub_evt = (
                bool(str(data.get("agent_id") or "").strip())
                or os.environ.get("UNITARES_ORCHESTRATED_SUBAGENT") == "1"
            )
            if (
                used_cached_csid
                and not is_sub_evt
                and inner_s
                not in {"onboard", "start_session", "identity", "bind_session"}
                and _identity_binding_digest(session) == expected_cache_digest
                and _affirmative_ok(raw_response) is True
            ):
                try:
                    from _session_cache_io import (
                        read_json_dict_unlocked,
                        session_cache_lock,
                    )
                    from binding_activity import is_idle, touch

                    home_slot_p = _cache_path("session", Path.home(), slot)
                    was_idle = False
                    did_touch = False
                    with session_cache_lock(home_slot_p):
                        cur_home = read_json_dict_unlocked(home_slot_p)
                        if (
                            cur_home.get("prior_process") is not True
                            and _identity_binding_digest(cur_home)
                            == expected_cache_digest
                        ):
                            was_idle = bool(
                                is_idle(home_slot_p, slot, cached_uuid, cached_csid)
                            )
                            touch(slot, cached_uuid, cached_csid)
                            did_touch = True
                    if did_touch and was_idle:
                        from _session_lookup import (
                            _raw_nonconflicting_hook_slot,
                            adopt_unbound_subagent_proofs,
                        )

                        raw_s = _raw_nonconflicting_hook_slot(stdin_payload) or slot
                        auth_hsid = str(session.get("host_session_id") or "").strip()
                        adopt_unbound_subagent_proofs(
                            raw_s,
                            cached_uuid,
                            canonical_owner_id=auth_hsid or None,
                        )
                except Exception:
                    pass
            return "none"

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
            if safe_int(current.get("eviction_seq")) != expected_eviction_seq:
                return None
            if safe_int(current.get("rebind_seq")) != expected_rebind_seq:
                return None
            if current.get("continuity_token"):
                current["continuity_token"] = ""
            current["eviction_seq"] = safe_int(current.get("eviction_seq")) + 1
            current["prior_process"] = True
            current["prior_process_reason"] = "server_rejected"
            current["rejected_binding"] = f"{cached_uuid}:{cached_csid}"
            current["rejected_host_proc"] = host_proc_anchor
            current["rejected_at"] = datetime.now(timezone.utc).isoformat()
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
        if snap_path is not None and can_unlink:
            try:
                snap_path.unlink(missing_ok=True)
            except OSError:
                pass


def main(argv: list[str] | None = None) -> int:
    real_scripts = os.path.realpath(_SCRIPTS_DIR)
    real_cwd = os.path.realpath(os.getcwd())
    sys.path[:] = [
        p
        for p in sys.path
        if p not in ("", ".")
        and (os.path.realpath(p) != real_cwd or real_cwd == real_scripts)
    ]
    if _SCRIPTS_DIR not in sys.path:
        sys.path.insert(0, _SCRIPTS_DIR)

    parser = argparse.ArgumentParser(
        description="Evict server-rejected UNITARES session bindings on PostToolUse."
    )
    parser.add_argument("--host", choices=("claude", "codex"), default="claude")
    parser.add_argument("--workspace", default=os.getcwd())
    parser.add_argument("--record-generation", action="store_true")
    parser.add_argument("--slot", default="")
    parser.add_argument("--event-id", default="")
    parser.add_argument("--used-cached-csid", action="store_true")
    args = parser.parse_args(argv)

    if args.record_generation:
        try:
            record_call_generation(
                args.workspace,
                args.slot,
                args.event_id,
                used_cached_csid=args.used_cached_csid,
            )
        except Exception:
            pass
        return 0

    os.environ.setdefault("UNITARES_HOOK_HOST_PID", str(os.getppid()))

    try:
        raw_bytes = sys.stdin.buffer.read(MAX_STDIN_BYTES + 1)
        if len(raw_bytes) <= MAX_STDIN_BYTES:
            raw = raw_bytes.decode("utf-8", errors="replace")
            evict_if_stale(args.workspace, raw, host=args.host)
        else:
            while sys.stdin.buffer.read(65536):
                pass
    except Exception:
        pass

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
