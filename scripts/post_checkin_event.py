#!/usr/bin/env python3
"""Single-process PostToolUse handler for manual UNITARES check-ins.

Consolidates the ``hooks/post-checkin`` pipeline into one isolated Python
invocation so each ``process_agent_update`` / ``sync_state`` PostToolUse event
pays a single interpreter startup instead of launching sequential helpers.

Responsibilities (in exact hook-contract order):
  1. Validate ``--host`` (``claude`` or ``codex``) and exact MCP server/tool
     ownership via ``governance_tool_name.is_governance_tool``.
  2. Derive the sanitized host session ``slot`` strictly from hook stdin JSON;
     emit the ``[SLOTLESS_SKIP]`` stderr breadcrumb and exit cleanly when
     ``session_id`` (and fallback host identifiers) are absent.
  3. Reject ``receipt_only`` lookups, malformed ``kwargs`` proof conflicts, and
     any response that is not an explicit non-refused success, discarding
     pre-tool milestone and session snapshots in-process.
  4. Verify caller proof against the authoritative protected HOME slot binding
     (including subagent response-echo requirements, response slot-conflict
     checks, and idle ``binding_activity`` preservation on UUID-only or
     proofless calls).
  5. Export ``UNITARES_HOOK_RAW_SLOT`` in-process, atomically CAS-stamp
     ``last_checkin_ts`` via ``session_cache`` ``set session --snapshot-id``,
     reset the milestone accumulator via ``reset-milestone --snapshot-id``, and
     opportunistically discard the ``stale_binding`` pre-call observation.
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

# Hooks invoke Python with -I, leaving scripts/ off sys.path until inserted.
sys.path.insert(0, str(Path(__file__).resolve().parent))

import session_cache  # noqa: E402
from _session_lookup import (  # noqa: E402
    _extract_slot,
    load_usable_session_for_hook,
    resolve_proof_session_file,
)
from _slot_from_stdin import (  # noqa: E402
    raw_vendor_session_id_from_payload,
    slot_from_payload,
)
from binding_activity import is_idle  # noqa: E402
from governance_tool_name import is_governance_tool  # noqa: E402
from stale_binding import (  # noqa: E402
    InvalidCallArgumentsError,
    discard_call_generation,
    flatten_kwargs,
)

SUPPORTED_HOSTS = ("claude", "codex")
CHECKIN_TOOL_SUFFIXES = frozenset({"process_agent_update", "sync_state"})
PROOF_FIELDS = ("client_session_id", "continuity_token", "agent_uuid", "agent_id")
SLOTLESS_SKIP_BREADCRUMB = (
    "[SLOTLESS_SKIP] post-checkin: no session_id on stdin; "
    "milestone reset and last_checkin_ts not written\n"
)

_FAIL_STATUSES = (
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
)
_FAIL_IDENTITY_STATUSES = (
    "unbound",
    "archived",
    "cancelled",
    "canceled",
    "failed",
    "error",
)
_EXPLICIT_SUCCESS_NESTED_KEYS = (
    "structuredContent",
    "result",
    "content",
    "raw_governance",
    "Ok",
)
_RESPONSE_IDENTITY_NESTED_KEYS = (
    "structuredContent",
    "result",
    "content",
    "text",
    "raw_governance",
    "Ok",
)


def explicit_success(value: Any, depth: int = 0) -> bool | None:
    """Return ``True`` only for an explicit non-refused successful response.

    Returns ``False`` when any envelope layer carries an error, refusal,
    cancellation, timeout, unbound status, or ``receipt_only`` marker, and
    ``None`` when neither success nor failure is confirmed.
    """
    if depth > 8:
        return None
    if isinstance(value, list):
        verdicts = [explicit_success(part, depth + 1) for part in value]
        if False in verdicts:
            return False
        return True if True in verdicts else None
    if not isinstance(value, dict):
        return None
    surf = (
        value.get("surface_context")
        if isinstance(value.get("surface_context"), dict)
        else {}
    )
    st_low = str(value.get("status") or "").strip().lower()
    sm_low = (
        str(value["state_summary"].get("status") or "").strip().lower()
        if isinstance(value.get("state_summary"), dict)
        else ""
    )
    if (
        value.get("isError") is True
        or value.get("is_error") is True
        or "Err" in value
        or value.get("refused") is True
        or value.get("receipt_only") is True
        or value.get("archived") is True
        or value.get("resume_failed") is True
        or value.get("cancelled") is True
        or value.get("canceled") is True
        or value.get("timed_out") is True
        or value.get("bound") is False
        or value.get("rebound") is False
        or bool(value.get("rebind_refused"))
        or bool(value.get("credentials_withheld"))
        or bool(value.get("unbound_reason"))
        or bool(str(surf.get("resume_rejected_reason") or "").strip())
        or value.get("error") not in (None, False, "")
        or bool(str(value.get("error_code") or "").strip())
        or str(value.get("identity_status") or "").strip().lower()
        in _FAIL_IDENTITY_STATUSES
        or st_low in _FAIL_STATUSES
        or sm_low in _FAIL_STATUSES
        or st_low.endswith("unbound")
        or sm_low.endswith("unbound")
    ):
        return False
    current = value.get("success")
    if current is False:
        return False
    nested = [
        explicit_success(value[key], depth + 1)
        for key in _EXPLICIT_SUCCESS_NESTED_KEYS
        if key in value
    ]
    text = value.get("text")
    if isinstance(text, str):
        try:
            nested.append(explicit_success(json.loads(text), depth + 1))
        except Exception:
            pass
    if False in nested:
        return False
    if current is True or True in nested:
        return True
    return None


def _request_allows_acknowledgement(tool_input: Any) -> bool:
    """Return ``False`` for ``receipt_only`` lookups or conflicting ``kwargs`` layers."""
    args = tool_input
    wrapped = args.get("kwargs") if isinstance(args, dict) else None
    if isinstance(wrapped, str):
        try:
            wrapped = json.loads(wrapped)
        except (ValueError, RecursionError):
            wrapped = None
    # Core ignores a non-object wrapper. Keep the top-level arguments in that
    # case, but never acknowledge conflicting proofs in an actual wrapper.
    if isinstance(wrapped, dict) and isinstance(args, dict):
        try:
            args = flatten_kwargs(dict(args, kwargs=wrapped), "tool_input")
        except InvalidCallArgumentsError:
            return False
    if isinstance(args, dict) and args.get("receipt_only") is True:
        return False
    return True


def _extract_tool_use_id(payload: dict[str, Any]) -> str:
    """Extract normalized ``tool_use_id`` or ``tool_call_id``.

    Strips whitespace per candidate before fallback so whitespace-only
    ``tool_use_id`` values fall back cleanly to ``tool_call_id`` (or empty
    ``""`` when both are blank, preventing whitespace ``--snapshot-id`` values
    from bypassing ``session_cache`` CAS guards), and rejects multiline IDs.
    """
    for field in ("tool_use_id", "tool_call_id"):
        raw = payload.get(field)
        if raw is None or isinstance(raw, bool):
            continue
        text = str(raw)
        if "\n" in text or "\r" in text:
            return ""
        cleaned = text.strip()
        if cleaned:
            return cleaned
    return ""


def _kwargs_layers_proof_valid(
    raw_input: dict[str, Any],
    *,
    is_subagent: bool = False,
) -> bool:
    """Validate proof fields across up to 2 nested ``kwargs`` layers.

    Rejects:
      - non-string (non-``None``) proof values in any layer,
      - blank/whitespace proof values on subagent calls in any layer,
      - cross-layer value conflicts for any ``PROOF_FIELDS`` key (including
        ``agent_id``), and
      - inner ``kwargs`` layers erasing or blanking (``None``, ``""``, or
        whitespace) a non-empty proof field supplied by an outer layer.
    """
    seen_non_empty: dict[str, str] = {}
    layer: Any = raw_input
    for depth in range(3):
        if not isinstance(layer, dict):
            return False
        for key in PROOF_FIELDS:
            if key not in layer:
                continue
            val = layer.get(key)
            if val is None:
                if key in seen_non_empty:
                    return False
                continue
            if not isinstance(val, str):
                return False
            stripped = val.strip()
            if not stripped:
                if is_subagent or key in seen_non_empty:
                    return False
                continue
            prev = seen_non_empty.get(key)
            if prev is not None and prev != stripped:
                return False
            seen_non_empty[key] = stripped

        if "kwargs" not in layer:
            break
        if depth == 2:
            return False
        wrapped = layer["kwargs"]
        if wrapped is None or (isinstance(wrapped, str) and not wrapped.strip()):
            break
        if isinstance(wrapped, str):
            s = wrapped.strip()
            if not s.startswith("{"):
                return False
            try:
                wrapped = json.loads(s)
            except (ValueError, RecursionError):
                return False
        if not isinstance(wrapped, dict):
            return False
        layer = wrapped
    return True


def _non_empty_pf(mapping: Any, key: str) -> tuple[bool, Any]:
    if not isinstance(mapping, dict) or key not in mapping:
        return False, None
    val = mapping.get(key)
    if val is None or (isinstance(val, str) and not val.strip()):
        return False, None
    return True, val


def _nested_kwargs_has_proof_key(mapping: Any) -> bool:
    if not isinstance(mapping, dict) or "kwargs" not in mapping:
        return False
    layer = mapping
    for _ in range(2):
        if "kwargs" not in layer:
            return False
        w = layer["kwargs"]
        if w is None or (isinstance(w, str) and not w.strip()):
            return False
        if isinstance(w, str):
            try:
                w = json.loads(w)
            except Exception:
                return True
        if not isinstance(w, dict):
            return True
        if any(pk in w for pk in PROOF_FIELDS):
            return True
        layer = w
    return "kwargs" in layer


def _response_conflicts_slot(
    val: Any,
    exp_uuid: str,
    exp_csid: str,
    depth: int = 0,
) -> bool:
    if depth > 12:
        return True
    if isinstance(val, list):
        return any(
            _response_conflicts_slot(item, exp_uuid, exp_csid, depth + 1)
            for item in val
        )
    if isinstance(val, str):
        s = val.strip()
        if (s.startswith("{") and s.endswith("}")) or (
            s.startswith("[") and s.endswith("]")
        ):
            try:
                return _response_conflicts_slot(
                    json.loads(s), exp_uuid, exp_csid, depth
                )
            except Exception:
                return False
        return False
    if not isinstance(val, dict):
        return False
    bi = (
        val.get("bound_identity")
        if isinstance(val.get("bound_identity"), dict)
        else {}
    )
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
    for u_cand in (
        val.get("agent_uuid"),
        val.get("uuid"),
        bi.get("agent_uuid"),
        bi.get("uuid"),
        surf.get("agent_uuid"),
        surf.get("uuid"),
        ubr.get("agent_uuid"),
        ubr.get("uuid"),
    ):
        if isinstance(u_cand, str) and u_cand.strip() and u_cand.strip() != exp_uuid:
            return True
    for c_cand in (
        val.get("client_session_id"),
        bi.get("client_session_id"),
        surf.get("client_session_id"),
        ubr.get("client_session_id"),
    ):
        if isinstance(c_cand, str) and c_cand.strip() and c_cand.strip() != exp_csid:
            return True
    for key in _RESPONSE_IDENTITY_NESTED_KEYS:
        if key in val and _response_conflicts_slot(
            val[key], exp_uuid, exp_csid, depth + 1
        ):
            return True
    return False


def _response_positively_matches_slot(
    val: Any,
    exp_uuid: str,
    exp_csid: str,
    depth: int = 0,
) -> bool:
    if depth > 12:
        return False
    if isinstance(val, list):
        return any(
            _response_positively_matches_slot(item, exp_uuid, exp_csid, depth + 1)
            for item in val
        )
    if isinstance(val, str):
        s = val.strip()
        if (s.startswith("{") and s.endswith("}")) or (
            s.startswith("[") and s.endswith("]")
        ):
            try:
                return _response_positively_matches_slot(
                    json.loads(s), exp_uuid, exp_csid, depth
                )
            except Exception:
                return False
        return False
    if not isinstance(val, dict):
        return False
    bi = (
        val.get("bound_identity")
        if isinstance(val.get("bound_identity"), dict)
        else {}
    )
    surf = (
        val.get("surface_context")
        if isinstance(val.get("surface_context"), dict)
        else {}
    )
    for u_cand in (
        val.get("agent_uuid"),
        val.get("uuid"),
        bi.get("agent_uuid"),
        bi.get("uuid"),
        surf.get("agent_uuid"),
        surf.get("uuid"),
    ):
        if isinstance(u_cand, str) and u_cand.strip() == exp_uuid:
            return True
    for c_cand in (
        val.get("client_session_id"),
        bi.get("client_session_id"),
        surf.get("client_session_id"),
    ):
        if isinstance(c_cand, str) and c_cand.strip() == exp_csid:
            return True
    return any(
        key in val
        and _response_positively_matches_slot(val[key], exp_uuid, exp_csid, depth + 1)
        for key in _RESPONSE_IDENTITY_NESTED_KEYS
    )


def _response_positively_matches_csid(
    val: Any,
    exp_csid: str,
    depth: int = 0,
) -> bool:
    if depth > 12:
        return False
    if isinstance(val, list):
        return any(
            _response_positively_matches_csid(item, exp_csid, depth + 1)
            for item in val
        )
    if isinstance(val, str):
        s = val.strip()
        if (s.startswith("{") and s.endswith("}")) or (
            s.startswith("[") and s.endswith("]")
        ):
            try:
                return _response_positively_matches_csid(
                    json.loads(s), exp_csid, depth
                )
            except Exception:
                return False
        return False
    if not isinstance(val, dict):
        return False
    bi = (
        val.get("bound_identity")
        if isinstance(val.get("bound_identity"), dict)
        else {}
    )
    surf = (
        val.get("surface_context")
        if isinstance(val.get("surface_context"), dict)
        else {}
    )
    for c_cand in (
        val.get("client_session_id"),
        bi.get("client_session_id"),
        surf.get("client_session_id"),
    ):
        if isinstance(c_cand, str) and c_cand.strip() == exp_csid:
            return True
    return any(
        key in val
        and _response_positively_matches_csid(val[key], exp_csid, depth + 1)
        for key in _RESPONSE_IDENTITY_NESTED_KEYS
    )


def evaluate_checkin_proof(
    hook: dict[str, Any],
    raw_stdin: str,
    *,
    workspace: str | Path | None = None,
    session: dict[str, Any] | None = None,
    orchestrated_subagent: bool | None = None,
) -> dict[str, Any]:
    """Verify check-in proof against the protected HOME binding for this slot.

    Returns ``{"uuid": ..., "client_session_id": ..., "touch_activity": bool}``
    when the check-in is authorized to acknowledge the slot's pending edits, or
    ``{}`` otherwise.
    """
    if session is None:
        resolved_ws = os.getcwd() if workspace is None else workspace
        session = load_usable_session_for_hook(resolved_ws, raw_stdin)
    subagent_env = (
        os.environ.get("UNITARES_ORCHESTRATED_SUBAGENT") == "1"
        if orchestrated_subagent is None
        else bool(orchestrated_subagent)
    )
    is_subagent = bool(
        (isinstance(hook, dict) and str(hook.get("agent_id") or "").strip())
        or subagent_env
    )
    raw_input = hook.get("tool_input") if isinstance(hook, dict) else None
    flat_ok = True
    flat_input: dict[str, Any] = {}
    if raw_input is not None:
        if not isinstance(raw_input, dict):
            flat_ok = False
        elif not _kwargs_layers_proof_valid(raw_input, is_subagent=is_subagent):
            flat_ok = False
        else:
            try:
                flat_input = flatten_kwargs(raw_input, "tool_input")
            except InvalidCallArgumentsError:
                flat_ok = False

    expected = session.get("client_session_id") if isinstance(session, dict) else None
    expected_uuid = session.get("uuid") if isinstance(session, dict) else None
    expected_tok = (
        str(session.get("continuity_token") or "").strip()
        if isinstance(session, dict)
        else ""
    )
    expected_aid = (
        str(session.get("agent_id") or "").strip()
        if isinstance(session, dict)
        else ""
    )
    proof_ok = bool(
        flat_ok
        and isinstance(expected, str)
        and expected.strip()
        and isinstance(expected_uuid, str)
        and expected_uuid.strip()
    )

    touch_activity = True
    if proof_ok:
        assert isinstance(expected, str) and isinstance(expected_uuid, str)
        exp_c = expected.strip()
        exp_u = expected_uuid.strip()
        if is_subagent:
            for pf_k in PROOF_FIELDS:
                if pf_k in flat_input and flat_input.get(pf_k) is not None:
                    pv_k = flat_input.get(pf_k)
                    if not isinstance(pv_k, str) or not pv_k.strip():
                        proof_ok = False
        hc, sup_c = _non_empty_pf(flat_input, "client_session_id")
        if hc and (not isinstance(sup_c, str) or sup_c.strip() != exp_c):
            proof_ok = False
        hu, sup_u = _non_empty_pf(flat_input, "agent_uuid")
        if hu and (not isinstance(sup_u, str) or sup_u.strip() != exp_u):
            proof_ok = False
        ht, sup_t = _non_empty_pf(flat_input, "continuity_token")
        if ht and (
            not expected_tok
            or is_subagent
            or not isinstance(sup_t, str)
            or sup_t.strip() != expected_tok
        ):
            proof_ok = False
        ha, sup_a = _non_empty_pf(flat_input, "agent_id")
        accepted_aids = {v for v in (expected_aid, exp_u) if v}
        if ha and (
            not accepted_aids
            or is_subagent
            or not isinstance(sup_a, str)
            or sup_a.strip() not in accepted_aids
        ):
            proof_ok = False
        if proof_ok and not hc:
            if is_subagent and not (
                isinstance(hook, dict)
                and _response_positively_matches_slot(
                    hook.get("tool_response"), exp_u, exp_c
                )
            ):
                proof_ok = False
            matched_tok_only = bool(
                not is_subagent
                and expected_tok
                and ht
                and isinstance(sup_t, str)
                and sup_t.strip() == expected_tok
            )
            matched_uuid_only = bool(
                not is_subagent
                and exp_u
                and (
                    (hu and isinstance(sup_u, str) and sup_u.strip() == exp_u)
                    or (
                        ha
                        and isinstance(sup_a, str)
                        and sup_a.strip() in accepted_aids
                    )
                )
            )
            if matched_uuid_only and not matched_tok_only:
                touch_activity = bool(
                    isinstance(hook, dict)
                    and _response_positively_matches_csid(
                        hook.get("tool_response"), exp_c
                    )
                )
            elif not matched_tok_only:
                try:
                    _chk_slot = _extract_slot(raw_stdin)
                    _chk_pp = (
                        resolve_proof_session_file(_chk_slot) if _chk_slot else None
                    )
                    if (
                        _chk_pp is not None
                        and _chk_slot
                        and is_idle(_chk_pp, _chk_slot, exp_u, exp_c)
                    ):
                        touch_activity = False
                except Exception:
                    pass
            if not (matched_tok_only or matched_uuid_only) and (
                any(_non_empty_pf(flat_input, k)[0] for k in PROOF_FIELDS)
                or (
                    isinstance(raw_input, dict)
                    and _nested_kwargs_has_proof_key(raw_input)
                )
            ):
                proof_ok = False
        if (
            proof_ok
            and isinstance(hook, dict)
            and _response_conflicts_slot(hook.get("tool_response"), exp_u, exp_c)
        ):
            proof_ok = False

    if not proof_ok or not isinstance(session, dict):
        return {}
    return {
        "uuid": session.get("uuid"),
        "client_session_id": session.get("client_session_id"),
        "touch_activity": touch_activity,
    }


def _run_session_cache(argv: list[str]) -> int:
    """Invoke ``session_cache`` in-process while silencing helper stdout/stderr."""
    sink = io.StringIO()
    try:
        with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
            parser = session_cache.build_parser()
            args = parser.parse_args(argv)
            return int(args.func(args))
    except SystemExit as exc:
        code = exc.code
        return int(code) if isinstance(code, int) else 1
    except Exception:
        return 1


def _discard_snapshots(
    workspace: str,
    slot: str,
    event_id: str,
    raw_stdin: str,
) -> None:
    """Discard pre-tool milestone and session snapshots for ``event_id``."""
    if not isinstance(event_id, str) or "\n" in event_id or "\r" in event_id:
        return
    clean_event_id = event_id.strip()
    if not clean_event_id:
        return
    raw_slot = raw_vendor_session_id_from_payload(raw_stdin) or os.environ.get(
        "UNITARES_HOOK_RAW_SLOT", ""
    )
    _run_session_cache(
        [
            "discard-milestone-snapshot",
            f"--workspace={workspace}",
            f"--slot={slot}",
            f"--event-id={clean_event_id}",
        ]
    )
    _run_session_cache(
        [
            "discard-session-snapshot",
            f"--workspace={workspace}",
            f"--slot={raw_slot or slot}",
            f"--event-id={clean_event_id}",
        ]
    )


def process_post_checkin_event(
    raw_stdin: str,
    *,
    host: str = "claude",
    workspace: str | Path | None = None,
) -> int:
    """Execute the complete ``hooks/post-checkin`` pipeline in one process."""
    if host not in SUPPORTED_HOSTS:
        return 0
    resolved_workspace = (
        os.fspath(workspace)
        if workspace is not None and str(workspace) != ""
        else os.getcwd()
    )

    try:
        parsed = json.loads(raw_stdin or "{}")
    except Exception:
        parsed = {}
    payload: dict[str, Any] = parsed if isinstance(parsed, dict) else {}

    # Enforce exact server ownership before any snapshot discard, milestone
    # reset, or session stamp so a same-named tool on another server is inert.
    if not is_governance_tool(
        payload.get("tool_name"),
        host=host,
        suffixes=CHECKIN_TOOL_SUFFIXES,
    ):
        return 0

    slot = slot_from_payload(raw_stdin).strip() if raw_stdin else ""
    if not slot:
        sys.stderr.write(SLOTLESS_SKIP_BREADCRUMB)
        return 0

    tool_use_id = _extract_tool_use_id(payload)

    if not _request_allows_acknowledgement(payload.get("tool_input")) or (
        explicit_success(payload.get("tool_response")) is not True
    ):
        _discard_snapshots(resolved_workspace, slot, tool_use_id, raw_stdin)
        return 0

    session_payload = evaluate_checkin_proof(
        payload,
        raw_stdin,
        workspace=resolved_workspace,
    )

    had_prev_raw_slot = "UNITARES_HOOK_RAW_SLOT" in os.environ
    prev_raw_slot = os.environ.get("UNITARES_HOOK_RAW_SLOT", "")
    raw_slot = raw_vendor_session_id_from_payload(raw_stdin)
    os.environ["UNITARES_HOOK_RAW_SLOT"] = raw_slot
    try:
        if not session_payload:
            _discard_snapshots(resolved_workspace, slot, tool_use_id, raw_stdin)
            return 0
        if not tool_use_id:
            return 0

        stamp_payload = json.dumps(
            {
                "uuid": session_payload.get("uuid"),
                "client_session_id": session_payload.get("client_session_id"),
                "schema_version": 2,
                "last_checkin_ts": int(time.time()),
            }
        )
        activity_flag = (
            "--preserve-activity"
            if session_payload.get("touch_activity") is False
            else "--touch-activity"
        )
        set_rc = _run_session_cache(
            [
                "set",
                "session",
                f"--workspace={resolved_workspace}",
                f"--slot={slot}",
                activity_flag,
                "--merge",
                "--stamp",
                f"--snapshot-id={tool_use_id}",
                f"--json={stamp_payload}",
            ]
        )
        if set_rc != 0:
            _run_session_cache(
                [
                    "discard-milestone-snapshot",
                    f"--workspace={resolved_workspace}",
                    f"--slot={slot}",
                    f"--event-id={tool_use_id}",
                ]
            )
            return 0

        _run_session_cache(
            [
                "reset-milestone",
                f"--workspace={resolved_workspace}",
                f"--slot={slot}",
                f"--snapshot-id={tool_use_id}",
            ]
        )
        try:
            discard_call_generation(slot, tool_use_id)
        except Exception:
            pass
        return 0
    finally:
        if had_prev_raw_slot:
            os.environ["UNITARES_HOOK_RAW_SLOT"] = prev_raw_slot
        else:
            os.environ.pop("UNITARES_HOOK_RAW_SLOT", None)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="claude")
    parser.add_argument("--workspace", default=None)
    return parser


def main(argv: list[str] | None = None, stdin_text: str | None = None) -> int:
    try:
        parser = build_parser()
        args, _unknown = parser.parse_known_args(argv)
        if args.host not in SUPPORTED_HOSTS:
            return 0
        if stdin_text is not None:
            raw_stdin = stdin_text
        elif sys.stdin.isatty():
            raw_stdin = ""
        else:
            raw_stdin = sys.stdin.read()
        return process_post_checkin_event(
            raw_stdin,
            host=args.host,
            workspace=args.workspace,
        )
    except Exception:
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
