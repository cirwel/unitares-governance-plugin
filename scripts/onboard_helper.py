#!/usr/bin/env python3
"""Onboard helper for UNITARES client hooks.

Owns the flow:

1. Read the existing slot-scoped session cache (if any).
2. Call ``onboard(force_new=true, onboard_origin="harness_backstop")`` without
   inferring a parent from the cache. Deliberate lineage belongs in an explicit
   ``start_session``/``onboard`` call with ``parent_agent_id`` and ``spawn_reason``.
   Orchestrated anchor resumes instead report
   ``onboard_origin="orchestrated_resume"``.
3. If the server reports ``trajectory_required`` (identity exists but lacks
   a verifiable signal), return status=``trajectory_required`` with the
   server's recovery hint. We do NOT auto-retry with ``force_new=true``;
   that is an explicit operator decision, not an automatic one (see commit
   718ccd3 and the identity "never silently substitute" invariant).
4. ``force_new=true`` is sent on fresh startup. ``--force-new`` also overrides
   orchestrated anchor resume.
5. Only write the cache when onboard succeeded and produced a usable uuid.

Emits a JSON line on stdout with the resolved fields for the shell hook to
consume. Never raises — always returns a dict on stdout.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

from pathlib import Path
from typing import Any, Callable, Optional, Tuple

# Hooks start Python with -I, which leaves this directory off sys.path.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _http_auth import authorization_safe_urlopen, read_limited_response  # noqa: E402
from _session_cache_io import (  # noqa: E402
    home_session_mirror_is_valid,
    peek_session_cache_snapshot,
    replace_session_cache,
    reserve_session_cache_snapshot,
    update_session_cache,
)

DEFAULT_SERVER_URL = "http://localhost:8767"
DEFAULT_TIMEOUT = 10.0
CACHE_DIR = ".unitares"
CACHE_FILE = "session.json"
CacheGenerationToken = Tuple[int, Optional[int]]

# Genesis bootstrap — an OPTIONAL trajectory anchor (OFF by default).
#
# Passing ``initial_state`` makes the server write a synthetic
# ``source='bootstrap'`` state row immediately after identity creation. This is
# NOT a fix for the "uninitialized, 0 updates" symptom: bootstrap rows are
# excluded server-side from calibration, outcome correlation, trust-tier
# observation counts, and **real-check-in counts**, so an agent with only a
# genesis row still reads as uninitialized / 0 real updates. Only a genuine
# ``process_agent_update`` (``sync_state``) clears that — see the lazy-onboard
# guidance in skills/governance-lifecycle and the session-start hook.
#
# The seed's sole benefit is giving the agent's FIRST real check-in a baseline,
# so it registers as a trajectory *delta* instead of a lone point. That is a
# minor nicety, so it is opt-in: per-call ``bootstrap=True`` / ``--bootstrap``,
# or globally via ``UNITARES_ONBOARD_BOOTSTRAP=1``. An explicit caller-supplied
# ``initial_state`` is always honored regardless of the flag.
BOOTSTRAP_RESPONSE_TEXT = "Genesis: identity created via plugin onboard (trajectory seed)."
BOOTSTRAP_COMPLEXITY = 0.1
BOOTSTRAP_CONFIDENCE = 0.5
HARNESS_BACKSTOP_ORIGIN = "harness_backstop"
ORCHESTRATED_RESUME_ORIGIN = "orchestrated_resume"


def _env_truthy(value: str | None) -> bool:
    """Return True only for explicit affirmative env values."""
    return (value or "").strip().lower() in ("1", "true", "yes", "on")


def _default_bootstrap_state() -> dict:
    """Minimal genesis check-in payload for ``onboard(initial_state=...)``.

    Mirrors the canonical check-in fields (``response_text``/``complexity``/
    ``confidence``) so the server can persist it through the same path as a
    real ``process_agent_update`` — the server tags the row ``source='bootstrap'``
    itself, so we deliberately do not set a source key here.
    """
    return {
        "response_text": BOOTSTRAP_RESPONSE_TEXT,
        "complexity": BOOTSTRAP_COMPLEXITY,
        "confidence": BOOTSTRAP_CONFIDENCE,
    }


def _bootstrap_enabled() -> bool:
    """Global opt-in for genesis seeding (``UNITARES_ONBOARD_BOOTSTRAP=1``). Off by default."""
    return _env_truthy(os.environ.get("UNITARES_ONBOARD_BOOTSTRAP"))


def _slot_filename(slot: str | None) -> str:
    """Return the cache filename, optionally namespaced by a slot key.

    Without a slot, returns the legacy shared "session.json". With a slot
    (typically the Claude Code session_id from the hook input JSON), returns
    "session-<safe-slot>.json". This lets N parallel ``claude`` processes in
    the SAME workspace each maintain their own identity rather than racing
    on a single cache file. See KG note 2026-04-14: "multiple claude agents
    sharing UUID" — that was per-workspace cache + multiple processes.
    """
    if not slot:
        return CACHE_FILE
    safe = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in slot)
    safe = safe[:64]  # keep file names sane
    return f"session-{safe}.json"


def _scope_name_by_slot(agent_name: str, slot: str | None) -> str:
    """Append a short, stable slot fingerprint to the agent name.

    Why this exists: the server's onboard handler runs a name-claim lookup
    (``resolve_by_name_claim`` in src/mcp_handlers/identity/resolution.py)
    that matches an existing agent purely by label. Two parallel Claude
    processes in the same workspace would send the same ``name`` (the
    workspace basename) and both get bound to whichever agent already owns
    that label — even though each has its own slot-isolated cache.

    Scoping the name by slot defeats the name-claim at the client. Each
    conversation (slot) gets its own label, its own UUID, its own
    trajectory. Cached UUIDs are not causal evidence, so ``run_onboard`` does
    not turn them into parent declarations.

    Unslotted callers (Codex stdio, single-process flows) keep the legacy
    naming — this only scopes when a slot is actually provided.

    The architectural fix (remove name-claim, or seed trajectory at
    creation so the trajectory_required guard always fires) is tracked
    separately; see the project memory entry on name-claim ghosts.
    """
    if not slot:
        return agent_name
    # Hash the full slot so fingerprints collide only on a genuine hash
    # clash (~1 in 4 billion for 8 hex chars), not when two slots happen to
    # share a prefix. An earlier version used slot[:8] directly, which
    # broke for workloads where slots share a common prefix (e.g. tests
    # using "itest-slot-*" or CI runners that stamp a pipeline prefix on
    # every session id).
    fingerprint = hashlib.md5(slot.encode("utf-8")).hexdigest()[:8]
    return f"{agent_name}#{fingerprint}"


# --- IO primitives (separable for tests) -----------------------------------

def _failure_response(
    *,
    error: str,
    reason: str,
    hint: str = "",
    detail: str = "",
    status_code: int | None = None,
) -> dict[str, Any]:
    """Return a parsed-response-shaped failure for helper diagnostics."""
    response: dict[str, Any] = {
        "success": False,
        "error": error,
        "recovery": {
            "reason": reason,
            "hint": hint,
        },
    }
    if detail:
        response["detail"] = detail
    if status_code is not None:
        response["status_code"] = status_code
    return response


def _post_json(url: str, payload: dict, timeout: float, token: str | None) -> dict:
    """POST JSON to ``url`` and return the parsed response or a structured failure."""
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with authorization_safe_urlopen(req, timeout=timeout) as resp:
            raw = read_limited_response(resp).decode("utf-8")
    except urllib.error.HTTPError as exc:
        return _failure_response(
            error=f"onboard HTTP request failed: {exc}",
            reason="http_error",
            hint="check UNITARES server health and authentication",
            status_code=exc.code,
        )
    except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
        return _failure_response(
            error="onboard transport request failed",
            reason="transport_error",
            hint="check that the UNITARES server is reachable; sandboxed clients may need network permission",
            detail=str(exc),
        )
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        return _failure_response(
            error="onboard returned invalid JSON",
            reason="invalid_json_response",
            hint="check the UNITARES server endpoint and logs",
            detail=str(exc),
        )


def _cache_path(workspace: Path, slot: str | None = None) -> Path:
    return workspace / CACHE_DIR / _slot_filename(slot)


def _home_cache_path(slot: str | None) -> Path | None:
    if not slot:
        return None
    return Path.home() / CACHE_DIR / _slot_filename(slot)


def _read_cache(workspace: Path, slot: str | None = None) -> dict:
    """Read the cache for this slot. No cross-slot fallback.

    Each slot (Claude Code session) gets its own identity. When no slot is
    provided, reads the legacy unslotted file for backward compat.
    A slotted session that has no cache yet returns {} — fresh onboard,
    not inheritance from another session's identity.
    """
    path = _cache_path(workspace, slot)
    if not path.exists():
        return {}
    home_path = _home_cache_path(slot)
    if home_path is not None:
        normalized_path = path.parent.resolve() / path.name
        normalized_home = home_path.parent.resolve() / home_path.name
        if normalized_path == normalized_home and not home_session_mirror_is_valid(
            home_path
        ):
            return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return data if isinstance(data, dict) else {}


def _mirror_error(path: Path, exc: Exception) -> None:
    print(
        f"onboard_helper.py: home-mirror write failed ({exc!r}); "
        f"invalidated stale fallback at {path}",
        file=sys.stderr,
    )


def _peek_cache_snapshot(
    workspace: Path, slot: str | None = None
) -> tuple[dict[str, Any], CacheGenerationToken]:
    payload, generation, authority_generation, _c1, _c2 = peek_session_cache_snapshot(
        _cache_path(workspace, slot), home_path=_home_cache_path(slot)
    )
    return payload, (generation, authority_generation)


def _read_cache_snapshot(
    workspace: Path,
    slot: str | None = None,
) -> tuple[dict[str, Any], CacheGenerationToken]:
    """Read identity state while reserving this network call's commit order."""
    payload, generation, authority_generation = reserve_session_cache_snapshot(
        _cache_path(workspace, slot),
        home_path=_home_cache_path(slot),
    )
    return payload, (generation, authority_generation)


def _write_cache(workspace: Path, payload: dict, slot: str | None = None) -> None:
    """Write one cache and its slotted HOME fallback transactionally."""
    path = _cache_path(workspace, slot)
    replace_session_cache(
        path,
        payload,
        home_path=_home_cache_path(slot),
        on_mirror_error=_mirror_error,
    )


def _update_cache_transaction(
    workspace: Path,
    mutator: Callable[[dict[str, Any]], dict[str, Any] | None],
    slot: str | None = None,
    *,
    expected_generation: int | CacheGenerationToken | None = None,
) -> tuple[dict[str, Any], bool]:
    expected_authority_generation: int | None = None
    if isinstance(expected_generation, tuple):
        expected_generation, expected_authority_generation = expected_generation
    return update_session_cache(
        _cache_path(workspace, slot),
        mutator,
        home_path=_home_cache_path(slot),
        expected_generation=expected_generation,
        expected_authority_generation=expected_authority_generation,
        on_mirror_error=_mirror_error,
    )


def _update_cache(
    workspace: Path,
    mutator: Callable[[dict[str, Any]], dict[str, Any] | None],
    slot: str | None = None,
) -> dict[str, Any]:
    """Apply one read-modify-write transaction under the shared slot lock.

    Returning ``None`` from ``mutator`` preserves the current cache without a
    rewrite. The returned dict is always the payload that remains authoritative.
    """
    authoritative, _committed = _update_cache_transaction(workspace, mutator, slot)
    return authoritative


# --- Response unwrap -------------------------------------------------------

def _tool_layer_failed(d: dict[str, Any]) -> bool:
    surf = d.get("surface_context") if isinstance(d.get("surface_context"), dict) else {}
    st_l = str(d.get("status") or "").strip().lower()
    sm_l = (
        str(d["state_summary"].get("status") or "").strip().lower()
        if isinstance(d.get("state_summary"), dict)
        else ""
    )
    _fail_st = {
        "error",
        "failed",
        "refused",
        "rebind_refused",
        "duplicate_mint_refused",
        "rejected",
        "cancelled",
        "canceled",
        "timed_out",
        "timeout",
        "aborted",
        "denied",
    }
    return bool(
        d.get("success") is False
        or d.get("isError") is True
        or d.get("is_error") is True
        or "Err" in d
        or d.get("refused") is True
        or d.get("resume_failed") is True
        or d.get("cancelled") is True
        or d.get("canceled") is True
        or d.get("timed_out") is True
        or d.get("rebound") is False
        or d.get("bound") is False
        or d.get("rebind_refused")
        or d.get("credentials_withheld")
        or d.get("archived")
        or d.get("unbound_reason")
        or str(surf.get("resume_rejected_reason") or "").strip()
        or d.get("error") not in (None, False, "")
        or str(d.get("error_code") or "").strip()
        or str(d.get("identity_status") or "").strip().lower()
        in {"unbound", "archived", "cancelled", "canceled", "failed", "error"}
        or st_l in _fail_st
        or sm_l in _fail_st
        or st_l.endswith("unbound")
        or sm_l.endswith("unbound")
    )
def unwrap_tool_response(raw: dict) -> dict:
    """Unwrap the REST ``/v1/tools/call`` envelope.

    Handles two shapes:

    * Native MCP: ``{"result": {"content": [{"text": "<json>"}]}}``
    * REST-direct: ``{"result": {...fields...}}``

    Returns the inner dict, or ``{}`` if unrecognizable or contradictory.
    """
    if not isinstance(raw, dict):
        return {}
    result = (
        raw.get("Err")
        if "result" not in raw and isinstance(raw.get("Err"), dict)
        else raw.get("result", raw)
    )
    if not isinstance(result, dict):
        return {}
    env_failed = bool(
        raw.get("isError") is True
        or raw.get("is_error") is True
        or "Err" in raw
        or _tool_layer_failed(raw)
        or result.get("isError") is True
        or result.get("is_error") is True
        or "Err" in result
        or _tool_layer_failed(result)
    )
    env_d: list[dict[str, Any]] = [raw]
    if result is not raw:
        env_d.append(result)
    for _ in range(2):
        if (
            isinstance(result, dict)
            and "Ok" in result
            and "Err" not in result
            and "success" not in result
            and isinstance(result.get("Ok"), dict)
        ):
            result = result["Ok"]
            env_d.append(result)
            if (
                result.get("isError") is True
                or result.get("is_error") is True
                or "Err" in result
                or _tool_layer_failed(result)
            ):
                env_failed = True
        else:
            break
    has_sc = "structuredContent" in result and result.get("structuredContent") is not None
    has_cnt = "content" in result and result.get("content") is not None
    cands: list[dict[str, Any]] = []
    has_direct = any(
        k in result
        for k in (
            "uuid",
            "agent_uuid",
            "client_session_id",
            "bound_identity",
            "raw_governance",
            "verdict",
            "metrics",
            "recovery",
            "error",
        )
    ) or (
        "success" in result
        and (
            not has_cnt or not isinstance(result.get("content"), list) or not result.get("content")
        )
    )
    if has_sc or has_cnt:
        if has_sc:
            sc = result.get("structuredContent")
            if not isinstance(sc, dict):
                return {}
            cands.append(sc)
        if has_cnt:
            content = result.get("content")
            if not isinstance(content, list) or not content:
                if not cands and not has_direct:
                    return {}
            else:
                for item in content:
                    if not isinstance(item, dict):
                        if not has_direct:
                            return {}
                        continue
                    if item.get("isError") is True or item.get("is_error") is True:
                        env_failed = True
                    txt = item.get("text")
                    if isinstance(txt, str) and txt.strip():
                        s = txt.strip()
                        if s.startswith("{") and s.endswith("}"):
                            try:
                                dec = json.loads(s)
                            except (json.JSONDecodeError, TypeError):
                                return {}
                            if not isinstance(dec, dict):
                                return {}
                            cands.append(dec)
                        elif ("{" in s or not cands) and not has_direct:
                            return {}
        if not cands and not has_direct:
            return {}
    base_d = cands[0] if cands else result
    all_d: list[dict[str, Any]] = []
    id_layers: list[dict[str, Any]] = []
    chk_layers: list[dict[str, Any]] = []
    cand_groups: list[list[dict[str, Any]]] = []
    env_id_layers: list[dict[str, Any]] = []
    for idx_l, layer in enumerate((*env_d, *cands)):
        is_cand_l = idx_l >= len(env_d)
        rg = layer.get("raw_governance")
        if rg is not None and not isinstance(rg, dict):
            return {}
        bi = layer.get("bound_identity")
        rbi = rg.get("bound_identity") if isinstance(rg, dict) else None
        sf = layer.get("surface_context")
        rsf = rg.get("surface_context") if isinstance(rg, dict) else None
        if any(x is not None and not isinstance(x, dict) for x in (bi, rbi, sf, rsf)):
            return {}
        grp = [layer]
        all_d.append(layer)
        id_layers.append(layer)
        chk_layers.append(layer)
        if isinstance(bi, dict):
            id_layers.append(bi)
            chk_layers.append(bi)
            grp.append(bi)
        if isinstance(sf, dict):
            chk_layers.append(sf)
        if isinstance(rg, dict):
            all_d.append(rg)
            id_layers.append(rg)
            chk_layers.append(rg)
            grp.append(rg)
            if isinstance(rbi, dict):
                id_layers.append(rbi)
                chk_layers.append(rbi)
                grp.append(rbi)
            if isinstance(rsf, dict):
                chk_layers.append(rsf)
        if is_cand_l:
            cand_groups.append(grp)
        elif layer not in cands:
            env_id_layers.extend(grp)
    for id_d in chk_layers:
        for id_k in ("uuid", "agent_uuid", "client_session_id", "session_key"):
            if id_k in id_d and id_d[id_k] is not None and not isinstance(id_d[id_k], str):
                return {}
    u_set = {
        v.strip()
        for id_d in chk_layers
        for v in (id_d.get("uuid"), id_d.get("agent_uuid"))
        if isinstance(v, str) and v.strip()
    }
    c_set = {
        v.strip()
        for id_d in chk_layers
        for v in (id_d.get("client_session_id"),)
        if isinstance(v, str) and v.strip()
    }
    if len(u_set) > 1 or len(c_set) > 1:
        return {}
    if cand_groups:
        rep_u = {
            tuple(
                sorted(
                    {
                        v.strip()
                        for g_d in grp
                        for v in (g_d.get("uuid"), g_d.get("agent_uuid"))
                        if isinstance(v, str) and v.strip()
                    }
                )
            )
            for grp in cand_groups
        }
        rep_c = {
            tuple(
                sorted(
                    {
                        v.strip()
                        for g_d in grp
                        for v in (g_d.get("client_session_id"),)
                        if isinstance(v, str) and v.strip()
                    }
                )
            )
            for grp in cand_groups
        }
        if len(rep_u) > 1 or len(rep_c) > 1:
            return {}
        env_u = {
            v.strip()
            for g_d in env_id_layers
            for v in (g_d.get("uuid"), g_d.get("agent_uuid"))
            if isinstance(v, str) and v.strip()
        }
        env_c = {
            v.strip()
            for g_d in env_id_layers
            for v in (g_d.get("client_session_id"),)
            if isinstance(v, str) and v.strip()
        }
        if (env_u and not any(rep_u)) or (env_c and not any(rep_c)):
            return {}
    merged_d: dict[str, Any] = {}
    for cd in reversed(cands) if cands else (result,):
        merged_d.update(cd)
    rg_m = (
        merged_d.get("raw_governance") if isinstance(merged_d.get("raw_governance"), dict) else {}
    )
    for pk in (
        "agent_id",
        "resolved_agent_id",
        "session_resolution_source",
        "display_name",
        "continuity_token",
        "continuity_token_supported",
        "onboard_origin",
        "onboard_origin_basis",
        "is_new",
    ):
        if merged_d.get(pk) in (None, "") and pk in rg_m and rg_m.get(pk) not in (None, ""):
            merged_d[pk] = rg_m[pk]
    any_new = any(
        d.get("is_new") is True or str(d.get("identity_status") or "").strip().lower() == "created"
        for d in all_d
    )
    any_res = any(
        d.get("is_new") is False
        or d.get("resumed") is True
        or str(d.get("identity_status") or "").strip().lower() == "resumed"
        for d in all_d
    )
    exp_res = any(
        d.get("resumed") is True or str(d.get("identity_status") or "").strip().lower() == "resumed"
        for d in all_d
    )
    res_false = any(d.get("resumed") is False for d in all_d)
    if (any_new and any_res) or (exp_res and res_false) or (res_false and not any_new):
        return {}
    assur_l = [
        da
        for dl in all_d
        for da in (
            dl.get("identity_assurance"),
            (
                dl.get("identity_context") if isinstance(dl.get("identity_context"), dict) else {}
            ).get("identity_assurance"),
        )
        if isinstance(da, dict)
    ]
    weak_a = any(
        da.get("caller_proven") is False
        or str(da.get("proof_origin") or "").strip().lower() == "server_inferred"
        or str(da.get("tier") or "").strip().lower() == "weak"
        for da in assur_l
    )
    creates_new = bool(any_new and not any_res)
    pos_bind = any(
        d.get("is_new") is True
        or d.get("resumed") is True
        or d.get("rebound") is True
        or (d.get("bound") is True and not bool(d.get("rebind_refused")))
        or str(d.get("identity_status") or "").strip().lower() in ("created", "resumed")
        for d in all_d
    )
    norm_layers = id_layers if (pos_bind and not weak_a) else all_d
    norm_u = [
        v.strip()
        for ld in norm_layers
        for v in (ld.get("uuid"), ld.get("agent_uuid"))
        if isinstance(v, str) and v.strip()
    ]
    norm_c = [
        v.strip()
        for ld in norm_layers
        for v in (ld.get("client_session_id"),)
        if isinstance(v, str) and v.strip()
    ]
    if norm_u and not (isinstance(merged_d.get("uuid"), str) and merged_d["uuid"].strip()):
        merged_d["uuid"] = norm_u[0]
    if norm_c and not (
        isinstance(merged_d.get("client_session_id"), str) and merged_d["client_session_id"].strip()
    ):
        merged_d["client_session_id"] = norm_c[0]
    if weak_a and not creates_new:
        merged_d["_weak_non_mint"] = True
    if env_failed or any(_tool_layer_failed(d) for d in all_d):
        merged_err: dict[str, Any] = {}
        for d in (*all_d, merged_d):
            for ek in ("error", "error_code", "recovery", "status"):
                if d.get(ek) not in (None, False, ""):
                    merged_err[ek] = d[ek]
        return {**merged_d, **merged_err, "success": False}
    return merged_d


def is_successful_onboard(parsed: dict) -> bool:
    if not isinstance(parsed, dict) or parsed.get("_weak_non_mint") is True:
        return False
    rg = parsed.get("raw_governance")
    if rg is not None and not isinstance(rg, dict):
        return False
    layers = (parsed, rg) if isinstance(rg, dict) else (parsed,)
    p_new = any(
        d.get("is_new") is True or str(d.get("identity_status") or "").strip().lower() == "created"
        for d in layers
    )
    p_res = any(
        d.get("is_new") is False
        or d.get("resumed") is True
        or str(d.get("identity_status") or "").strip().lower() == "resumed"
        for d in layers
    )
    p_rf = any(d.get("resumed") is False for d in layers)
    if (p_new and p_res) or (p_rf and not p_new):
        return False
    p_assur = [
        da
        for dl in layers
        for da in (
            dl.get("identity_assurance"),
            (
                dl.get("identity_context") if isinstance(dl.get("identity_context"), dict) else {}
            ).get("identity_assurance"),
        )
        if isinstance(da, dict)
    ]
    if not (p_new and not p_res) and any(
        da.get("caller_proven") is False
        or str(da.get("proof_origin") or "").strip().lower() == "server_inferred"
        or str(da.get("tier") or "").strip().lower() == "weak"
        for da in p_assur
    ):
        return False
    if _tool_layer_failed(parsed) or (isinstance(rg, dict) and _tool_layer_failed(rg)):
        return False
    u_val = parsed.get("uuid")
    c_val = parsed.get("client_session_id")
    return (
        isinstance(u_val, str)
        and bool(u_val.strip())
        and isinstance(c_val, str)
        and bool(c_val.strip())
    )


def trajectory_required(parsed: dict) -> bool:
    """Detect the ``trajectory_required`` recovery reason."""
    if not isinstance(parsed, dict):
        return False
    if parsed.get("success") is not False:
        return False
    recovery = parsed.get("recovery") or {}
    return isinstance(recovery, dict) and recovery.get("reason") == "trajectory_required"


def _identity_fingerprint(payload: dict[str, Any]) -> tuple[str, ...]:
    return tuple(
        str(payload.get(field) or "").strip()
        for field in ("uuid", "agent_uuid", "agent_id", "client_session_id")
    )


# --- Core flow -------------------------------------------------------------

_HOST_SESSION_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")


def _host_session(
    harness: str | None, session_id: str | None, session_dir: Path | None
) -> dict[str, str] | None:
    """The ``host_session`` declaration for a fresh mint, or None.

    Sent only with a harness and an id that looks like a vendor session id;
    the server validates again and ignores anything malformed.
    """
    harness = (harness or "").strip()
    session_id = (session_id or "").strip()
    if not harness or not session_id or not _HOST_SESSION_ID_RE.match(session_id):
        return None
    declared = {"harness": harness, "session_id": session_id}
    if session_dir is not None:
        declared["workspace"] = str(session_dir)
    return declared


def _optional_dir(value: str) -> Path | None:
    """Resolve an optional directory; any failure omits it, never raises."""
    if not value:
        return None
    try:
        return Path(value).expanduser().resolve()
    except (OSError, RuntimeError, ValueError):
        return None


def run_onboard(
    *,
    server_url: str,
    agent_name: str,
    model_type: str,
    workspace: Path,
    slot: str | None = None,
    force_new: bool = False,
    client_session_id: str | None = None,
    orchestrated: bool = False,
    auth_token: str | None = None,
    timeout: float = DEFAULT_TIMEOUT,
    initial_state: dict | None = None,
    bootstrap: bool = False,
    host_harness: str | None = None,
    host_session_id: str | None = None,
    raw_host_session_id: str | None = None,
    host_session_dir: Path | None = None,
    post_json: Callable[[str, dict, float, str | None], dict] = _post_json,
    read_cache: Callable[..., dict] = _read_cache,
    write_cache: Callable[..., None] = _write_cache,
) -> dict:
    """Run the onboard flow. Returns a dict with status info.

    ``slot`` namespaces the cache file so multiple processes in the same
    workspace can each own their own identity (typically the Claude Code
    session_id from hook input). When omitted, falls back to the legacy
    shared session.json — preserves single-process behavior.

    ``client_session_id`` is a stable per-conversation **resume anchor**
    (typically ``UNITARES_CLIENT_SESSION_ID``, e.g. ``"agent:/thread-<id>"``).
    It is honored only when ``orchestrated`` is true. That fail-closed marker
    distinguishes headless orchestrated turn-children (the Discord bridge /
    dispatch_beam case, where each user turn is a fresh ``claude -p`` process)
    from normal interactive sessions. A leaked bare anchor on an interactive
    shell must be inert: it falls back to the default fresh-mint path, never
    silently resume-sharing multiple subjects onto one governance UUID.

    ``host_harness`` names the host (``claude-code``, ``codex``, ...). With
    ``host_session_id`` (the host's own, unsanitized session id, never the
    cache slot, which may be a hashed fallback) it declares, on a fresh mint
    only, which vendor session this identity lives in: ``host_session =
    {harness, session_id, workspace: host_session_dir}``. The server stores it as descriptive
    context so a reader can tell which session to resume and where; it is
    never identity proof, and an orchestrated resume never sends it.
    ``force_new`` still overrides the anchor as a deliberate break.
    """
    url = f"{server_url.rstrip('/')}/v1/tools/call"
    native_cache_io = read_cache is _read_cache and write_cache is _write_cache
    raw_req_candidate = (raw_host_session_id or host_session_id or "").strip()
    has_hook_harness = bool((host_harness or "").strip())
    raw_slot_str = (slot or "").strip()
    try:
        from _slot_from_stdin import (
            canonical_vendor_owner_id as _canon_owner_id,
            slot_key_for_vendor_id as _slot_key_vid,
        )

        clean_req_hsid = _canon_owner_id(raw_req_candidate)
        standalone_hsid = (
            _canon_owner_id(raw_slot_str)
            if (
                not has_hook_harness
                and not clean_req_hsid
                and raw_host_session_id is None
                and raw_slot_str
            )
            else ""
        )
        if not has_hook_harness and raw_slot_str:
            slot = _slot_key_vid(raw_slot_str, sanitize=False) or slot
    except Exception:
        clean_req_hsid = (
            ""
            if (
                len(raw_req_candidate) > 256
                or any((ord(ch) < 32 or ord(ch) == 127 for ch in raw_req_candidate))
            )
            else raw_req_candidate
        )
        standalone_hsid = (
            ""
            if (
                not raw_slot_str
                or has_hook_harness
                or clean_req_hsid
                or raw_host_session_id is not None
                or len(raw_slot_str) > 256
                or any((ord(ch) < 32 or ord(ch) == 127 for ch in raw_slot_str))
            )
            else raw_slot_str
        )
    eff_req_hsid = clean_req_hsid or standalone_hsid

    def _is_active_slot_collision(cur_cache: Any) -> str:
        if not isinstance(cur_cache, dict):
            return ""
        if (
            cur_cache.get("prior_process") is True
            or not str(cur_cache.get("uuid") or "").strip()
            or (not str(cur_cache.get('client_session_id') or "").strip())
        ):
            return ""
        cur_hsid = str(cur_cache.get('host_session_id') or "").strip()
        cur_slot = str(cur_cache.get("slot") or "").strip()
        req_slot = (slot or "").strip()
        is_agy_harness = (host_harness or "").strip().casefold() in ("antigravity", "agy")
        is_codex_fallback_slot = bool(
            re.fullmatch(
                "codex-(?:thread_id|conversation_id|transcript_path)-[0-9a-f]{16}", cur_slot
            )
        )
        agy_pending_notice_ok = False
        if is_agy_harness and clean_req_hsid and cur_slot:
            try:
                from _session_lookup import _has_matching_agy_pending_notice

                agy_pending_notice_ok = bool(
                    _has_matching_agy_pending_notice(
                        clean_req_hsid, cur_slot, str(cur_cache.get("uuid") or "").strip()
                    )
                )
            except Exception:
                agy_pending_notice_ok = False
        if cur_hsid:
            if eff_req_hsid:
                if cur_hsid == eff_req_hsid:
                    return ""
            elif not (has_hook_harness and (not force_new)) and req_slot == cur_hsid:
                return ""
            owner_id = cur_hsid
        elif (
            cur_slot
            and (not agy_pending_notice_ok)
            and (not req_slot or _slot_filename(cur_slot) == _slot_filename(req_slot))
            and (
                clean_req_hsid
                and cur_slot != clean_req_hsid
                or (
                    has_hook_harness
                    and (not is_codex_fallback_slot)
                    and ("_" in cur_slot or len(cur_slot) >= 64)
                )
                or (
                    not clean_req_hsid
                    and (not is_codex_fallback_slot)
                    and has_hook_harness
                    and (not force_new)
                )
                or (req_slot and cur_slot != req_slot)
            )
        ):
            owner_id = cur_slot
        else:
            return ""
        check_slot = cur_slot or req_slot
        if check_slot:
            try:
                from _session_lookup import resolve_proof_session_file
                from binding_activity import is_idle

                proof_p = resolve_proof_session_file(check_slot)
                if proof_p is not None and is_idle(
                    proof_p,
                    check_slot,
                    str(cur_cache.get("uuid") or "").strip(),
                    str(cur_cache.get('client_session_id') or "").strip(),
                ):
                    return ""
            except Exception:
                pass
        return owner_id

    if native_cache_io and (eff_req_hsid or (has_hook_harness and (not force_new))):
        peek_cache, _ = _update_cache_transaction(workspace, lambda _cur: None, slot)
        colliding_hsid = _is_active_slot_collision(peek_cache)
        if colliding_hsid:
            return {
                "status": "slot_collision",
                "error": f"sanitized slot {slot!r} is owned by active conversation {colliding_hsid!r}",
            }
    initial_generation: CacheGenerationToken | None = None
    if native_cache_io:
        cache, initial_generation = _read_cache_snapshot(workspace, slot)
    else:
        cache = read_cache(workspace, slot)

    colliding_hsid = _is_active_slot_collision(cache)
    if colliding_hsid:
        return {
            "status": "slot_collision",
            "error": f"sanitized slot {slot!r} is owned by active conversation {colliding_hsid!r}",
        }
    req_is_codex_fallback = bool(
        re.fullmatch(
            "codex-(?:thread_id|conversation_id|transcript_path)-[0-9a-f]{16}", (slot or "").strip()
        )
    )
    if (
        has_hook_harness
        and raw_host_session_id is not None
        and (not clean_req_hsid)
        and (not req_is_codex_fallback)
    ):
        return {
            "status": "invalid_host_session_id",
            "error": "hook onboarding requires a valid non-conflicting host session id",
        }
    # Resume-by-anchor vs. fresh-mint. Resume is continuity, NOT lineage: the
    # turns are the *same* agent resumed, so we send ``client_session_id``, OMIT
    # ``force_new``, and declare no parent. ``force_new`` (explicit operator
    # break) suppresses resume.
    anchor = (client_session_id or "").strip()
    resume = bool(anchor) and orchestrated and not force_new

    if resume:
        # Stable name (NOT slot-scoped): one identity per anchor across turns.
        # The server resolves by the anchor, so name-claim can't cross-bind.
        arguments: dict[str, Any] = {
            "name": agent_name,
            "model_type": model_type,
            "client_session_id": anchor,
            "orchestrated": True,
            "onboard_origin": ORCHESTRATED_RESUME_ORIGIN,
        }
    else:
        # Scope the name by slot so the server's name-claim lookup doesn't bind
        # this slot's onboard to an agent owned by another slot. This is also
        # the path for a bare anchor without the orchestration marker: mint, do
        # not resume-share.
        scoped_name = _scope_name_by_slot(agent_name, slot)
        arguments = {
            "name": scoped_name,
            "model_type": model_type,
            "force_new": True,
            "onboard_origin": HARNESS_BACKSTOP_ORIGIN,
        }

        # Optional genesis anchor (OFF by default — see BOOTSTRAP_* above; it is
        # NOT a fix for the "uninitialized" symptom). An explicit caller-supplied
        # ``initial_state`` always wins; otherwise a default seed is attached only
        # when opted in per-call (``bootstrap=True``) or globally
        # (``UNITARES_ONBOARD_BOOTSTRAP=1``). Genesis is for a fresh identity, so
        # it does not apply on resume.
        if initial_state is None and (bootstrap or _bootstrap_enabled()):
            initial_state = _default_bootstrap_state()
        if initial_state:
            arguments["initial_state"] = initial_state

        host_session = _host_session(host_harness, host_session_id, host_session_dir)
        if host_session:
            arguments["host_session"] = host_session

    raw = post_json(url, {"name": "onboard", "arguments": arguments}, timeout, auth_token)
    parsed = unwrap_tool_response(raw)

    if not is_successful_onboard(parsed):
        # Per 718ccd3: never auto-retry with a weaker/different identity
        # posture. Surface the error so the operator can decide.
        recovery = parsed.get("recovery") or {}
        return {
            "status": "trajectory_required" if trajectory_required(parsed) else "onboard_failed",
            "error": parsed.get("error")
            or (
                "onboard returned no uuid"
                if not str(parsed.get("uuid") or "").strip()
                else "onboard returned no client_session_id"
            ),
            "recovery_reason": recovery.get("reason", ""),
            "recovery_hint": recovery.get("hint", ""),
        }

    # Build fresh cache payload — never preserve stale fields.
    # continuity_token / continuity_token_supported are intentionally NOT
    # persisted: per identity.md v2 ontology and S1-a, lineage across
    # process-instances is declared via parent_agent_id, not resumed via
    # cached token. The fields stay in the in-process return value so a
    # caller can use them transiently within the same process if needed.
    # S20.3 — mirrors the v2 cache schema enforced by session_cache.py.
    reported_origin = parsed.get('onboard_origin')
    origin_str = reported_origin.strip() if isinstance(reported_origin, str) else ""
    effective_origin = origin_str or str(arguments.get('onboard_origin') or "").strip()
    new_cache = {
        "server_url": server_url,
        "agent_name": agent_name,
        "slot": slot or "",
        "schema_version": 2,
        "prior_process": False,
        "uuid": parsed.get("uuid"),
        "agent_id": parsed.get("agent_id") or parsed.get("resolved_agent_id") or "",
        "client_session_id": parsed.get("client_session_id", ""),
        "session_resolution_source": parsed.get("session_resolution_source", ""),
        "display_name": parsed.get("display_name", ""),
    }
    now_iso = datetime.now(timezone.utc).isoformat()
    new_cache["cache_bound_at"] = now_iso
    eff_cache_hsid = clean_req_hsid or standalone_hsid
    if eff_cache_hsid:
        new_cache['host_session_id'] = eff_cache_hsid
    if parsed.get("is_new") is not False and effective_origin not in {
        HARNESS_BACKSTOP_ORIGIN,
        ORCHESTRATED_RESUME_ORIGIN,
    }:
        new_cache["bound_at"] = now_iso
    if origin_str:
        # Cache only what the server reports, not what this helper requested.
        # The marker is descriptive observability, never an identity proof.
        new_cache['onboard_origin'] = origin_str
        reported_origin_basis = parsed.get("onboard_origin_basis")
        if isinstance(reported_origin_basis, str) and reported_origin_basis.strip():
            new_cache["onboard_origin_basis"] = reported_origin_basis.strip()

    committed_fresh_identity = True
    if native_cache_io:
        initial_identity = _identity_fingerprint(cache)

        def commit_if_unchanged(current: dict[str, Any]) -> dict[str, Any] | None:
            if _identity_fingerprint(current) != initial_identity:
                # Another host hook selected or cleared an identity while the
                # network request was in flight. That newer local decision wins.
                return None
            return new_cache

        authoritative, committed_fresh_identity = _update_cache_transaction(
            workspace,
            commit_if_unchanged,
            slot,
            expected_generation=initial_generation,
        )
        new_cache = authoritative
        if committed_fresh_identity:
            c_u, c_c, t_slot = (
                str(new_cache.get("uuid") or "").strip(),
                str(new_cache.get('client_session_id') or "").strip(),
                (slot or "").strip(),
            )
            if t_slot and c_u and c_c:
                try:
                    from binding_activity import touch

                    touch(t_slot, c_u, c_c)
                except Exception:
                    pass
        if committed_fresh_identity and (
            not str(cache.get("uuid") or "").strip() or cache.get("prior_process") is True
        ):
            try:
                from _session_lookup import adopt_unbound_subagent_proofs

                adopt_s = raw_req_candidate or (slot or "").strip()
                if adopt_s:
                    adopt_unbound_subagent_proofs(adopt_s, str(new_cache.get("uuid") or ""))
            except Exception:
                pass
    else:
        # Preserve the injectable IO contract used by tests and embedders.
        write_cache(workspace, new_cache, slot)

    if not any(_identity_fingerprint(new_cache)):
        return {
            "status": "onboard_superseded",
            "error": "session cache changed while onboarding; newer local state preserved",
        }
    if not committed_fresh_identity:
        post_tx_collision = _is_active_slot_collision(new_cache)
        if post_tx_collision:
            return {
                "status": "slot_collision",
                "error": f"sanitized slot {slot!r} is owned by active conversation {post_tx_collision!r}",
            }
        if new_cache.get("prior_process") is True:
            return {
                "status": 'onboard_superseded',
                "error": "session cache changed while onboarding; newer local state preserved",
            }
        sup_hsid = str(new_cache.get('host_session_id') or "").strip()
        sup_slot = str(new_cache.get("slot") or "").strip()
        req_slot_s = (slot or "").strip()
        if eff_req_hsid:
            lossless_req = (
                "_" not in eff_req_hsid
                and len(eff_req_hsid) < 64
                and (not eff_req_hsid.startswith(("sha256:", "long-sha256:", "lit:")))
                and (not req_slot_s or req_slot_s == eff_req_hsid)
            )
            same_owner = (
                sup_hsid == eff_req_hsid
                if sup_hsid
                else (lossless_req and (not sup_slot or sup_slot == eff_req_hsid))
            )
        else:
            lossless_slot = not req_slot_s or ("_" not in req_slot_s and len(req_slot_s) < 64)
            same_owner = (
                (
                    not sup_hsid
                    or (sup_hsid == req_slot_s and (not has_hook_harness or lossless_slot))
                )
                and (not sup_slot or not req_slot_s or sup_slot == req_slot_s)
                and (
                    not has_hook_harness
                    or req_is_codex_fallback
                    or (
                        lossless_slot
                        and (not sup_slot or ("_" not in sup_slot and len(sup_slot) < 64))
                    )
                )
            )
        if not same_owner:
            return {
                "status": 'onboard_superseded',
                "error": "session cache changed while onboarding; newer local state preserved",
            }
        sup_chk_slot = sup_slot or req_slot_s
        if has_hook_harness and sup_chk_slot:
            try:
                from _session_lookup import resolve_proof_session_file
                from binding_activity import is_idle

                sup_p = resolve_proof_session_file(sup_chk_slot)
                if sup_p is not None and is_idle(
                    sup_p,
                    sup_chk_slot,
                    str(new_cache.get("uuid") or "").strip(),
                    str(new_cache.get('client_session_id') or "").strip(),
                ):
                    return {
                        "status": 'onboard_superseded',
                        "error": "session cache changed while onboarding; newer local state preserved",
                    }
            except Exception:
                pass

    result = {
        "status": "ok",
        "uuid": new_cache.get("uuid", ""),
        "agent_id": new_cache.get("agent_id", ""),
        "client_session_id": new_cache.get("client_session_id", ""),
        "continuity_token": (
            parsed.get("continuity_token", "") if committed_fresh_identity else ""
        ),
        "session_resolution_source": new_cache.get("session_resolution_source", ""),
        "continuity_token_supported": (
            parsed.get("continuity_token_supported", False) if committed_fresh_identity else False
        ),
        "display_name": new_cache.get("display_name", ""),
    }
    # Whether the server created this identity or resumed it. Reported only
    # when the server said so and this call's identity is the one committed.
    if committed_fresh_identity and isinstance(parsed.get("is_new"), bool):
        result["is_new"] = parsed["is_new"]
    authoritative_origin = new_cache.get("onboard_origin")
    if isinstance(authoritative_origin, str) and authoritative_origin.strip():
        result["onboard_origin"] = authoritative_origin.strip()
        authoritative_origin_basis = new_cache.get("onboard_origin_basis")
        if isinstance(authoritative_origin_basis, str) and authoritative_origin_basis.strip():
            result["onboard_origin_basis"] = authoritative_origin_basis.strip()
    return result


# --- CLI -------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--server-url", default=os.environ.get("UNITARES_SERVER_URL", DEFAULT_SERVER_URL)
    )
    parser.add_argument("--name", required=True, help="Agent display name")
    # Required: every caller names its client. A silent default registered an
    # unnamed caller as Claude Code (operator, 2027-01-01: "registering as codex
    # by default isn't good"; the same holds for any default).
    parser.add_argument("--model-type", required=True)
    parser.add_argument("--workspace", default=os.getcwd())
    parser.add_argument(
        "--force-new",
        action="store_true",
        help="Create a fresh identity even with an orchestrated resume anchor",
    )
    parser.add_argument(
        "--bootstrap",
        action="store_true",
        help="Attach an optional trajectory genesis seed "
        "(initial_state) at onboard. OFF by default. This "
        "does NOT clear an 'uninitialized / 0 real updates' "
        "status — bootstrap rows are excluded from "
        "real-check-in counts; only a real sync_state does. "
        "Its only benefit is giving the first real check-in "
        "a trajectory baseline. UNITARES_ONBOARD_BOOTSTRAP=1 "
        "enables it globally.",
    )
    parser.add_argument(
        "--slot",
        default=os.environ.get("UNITARES_SESSION_SLOT", ""),
        help="Per-process slot key (typically Claude Code session_id) so "
        "parallel processes in the same workspace don't collide on "
        "the same cache file.",
    )
    parser.add_argument(
        "--client-session-id",
        default=os.environ.get("UNITARES_CLIENT_SESSION_ID", ""),
        help="Stable per-conversation resume anchor (e.g. 'agent:/thread-<id>'). "
        "Honored only with --orchestrated / UNITARES_ORCHESTRATED=1, so a "
        "leaked anchor in an interactive shell cannot resume-share. Empty "
        "= legacy fresh-mint; --force-new overrides (clean break).",
    )
    parser.add_argument(
        "--orchestrated",
        action="store_true",
        default=_env_truthy(os.environ.get("UNITARES_ORCHESTRATED")),
        help="Declare this process as an orchestrated headless turn-child. "
        "Required for --client-session-id to trigger resume; without it "
        "the anchor is ignored and onboarding mints normally.",
    )
    parser.add_argument(
        "--host-harness",
        default="",
        help="Host name to declare with the slot as this identity's vendor "
        "session (claude-code, codex, ...). Fresh mints only.",
    )
    parser.add_argument(
        "--host-session-id",
        default="",
        help="The host's own session id, unsanitized (not the cache slot). "
        "Declared with --host-harness.",
    )
    parser.add_argument(
        "--host-session-dir",
        default="",
        help="Directory the host session resumes from (the vendor's project "
        "directory). Declared with --host-harness.",
    )
    parser.add_argument(
        "--raw-host-session-id",
        default=None,
        help="Unsanitized raw vendor session ID for local slot-collision isolation.",
    )
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT)
    args = parser.parse_args(argv)

    auth_token = os.environ.get("UNITARES_HTTP_API_TOKEN") or None
    workspace = Path(args.workspace).expanduser().resolve()
    # required=True only checks that the flag is present: an empty or blank
    # value would still register a nameless client (review PR 705).
    model_type = (args.model_type or "").strip()
    if not model_type:
        parser.error("--model-type must name the client")
    slot = (args.slot or "").strip() or None
    client_session_id = (args.client_session_id or "").strip() or None
    # Hook launchers pass a PID owner marker for a dispatch thread anchor.
    # Scope the Stop fallback to that exact CLI even when onboard_helper is
    # called directly instead of through run-hook.cmd.
    if client_session_id and args.orchestrated:
        owner = os.environ.get("UNITARES_ORCHESTRATED_OWNER_PID", "").strip()
        host = os.environ.get("UNITARES_HOOK_HOST_PID", "").strip()
        if not owner or owner != host:
            client_session_id = None
            args.orchestrated = False
    result = run_onboard(
        server_url=args.server_url,
        agent_name=args.name,
        model_type=model_type,
        workspace=workspace,
        slot=slot,
        force_new=args.force_new,
        client_session_id=client_session_id,
        orchestrated=args.orchestrated,
        auth_token=auth_token,
        timeout=args.timeout,
        bootstrap=args.bootstrap,
        host_harness=(args.host_harness or "").strip() or None,
        host_session_id=(args.host_session_id or "").strip() or None,
        raw_host_session_id=args.raw_host_session_id.strip()
        if args.raw_host_session_id is not None
        else None,
        host_session_dir=_optional_dir(args.host_session_dir),
    )
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
