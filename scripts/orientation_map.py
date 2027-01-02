#!/usr/bin/env python3
"""Canonical session-start capability orientation map for host hooks.

Mirrors ``SESSION_START_ORIENTATION_MAP`` from ``unitares/src/tool_descriptions.py``
(<=10 lines, zero private estimator vocabulary, naming only tools advertised on
the live progressive MCP surface).

Opt-in via ``UNITARES_HOOK_ORIENTATION_MAP=on`` (default ``off`` to preserve the
2026-11-28 "quiet everywhere" SessionStart banner). If the server's ``/health``
payload includes a bounded ``orientation_map`` string, that text is preferred;
otherwise the built-in canonical map is emitted.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Mapping, Optional

SESSION_START_ORIENTATION_MAP = (
    "UNITARES governance tools (progressive surface):\n"
    "- start_session(force_new=true) — bind once per process; keep client_session_id\n"
    "- identity(client_session_id=...) — inspect binding or set cosmetic display name\n"
    "- sync_state — record a milestone check-in; pass confidence only for graded forecasts\n"
    "- check_working_state — read current governance state without writing\n"
    "- record_result — grade a prior prediction_id or record an external outcome\n"
    "- search_shared_memory / store_finding — search shared memory before writing a finding\n"
    "- consult — ask 1-3 models about pasted text, or one listed project (advisory only)\n"
    "- request_review / self_recovery / file_claim — open an on-record review, recover if paused, or declare files you are changing\n"
    "- list_tools / describe_tool / use_tool — discover, inspect, and invoke the rest"
)

_TRUTHY = frozenset({"1", "on", "true", "yes"})
_MAX_LINES = 20
_MAX_CHARS = 2000


def enabled(env: Optional[Mapping[str, str]] = None) -> bool:
    """Return True only when UNITARES_HOOK_ORIENTATION_MAP is explicitly truthy."""
    source = os.environ if env is None else env
    raw = str(source.get("UNITARES_HOOK_ORIENTATION_MAP", "off") or "").strip().lower()
    return raw in _TRUTHY


def _sanitize_server_map(value: object) -> Optional[str]:
    """Accept a bounded, control-char-free orientation map string from /health."""
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text or len(text) > _MAX_CHARS:
        return None
    if len(text.splitlines()) > _MAX_LINES:
        return None
    if any(ord(ch) < 32 and ch not in ("\n", "\t") for ch in text):
        return None
    return text


def render(health_json: str = "") -> str:
    """Return the server-provided orientation map when valid, else the canonical map."""
    if health_json and health_json.strip():
        try:
            payload = json.loads(health_json)
        except (ValueError, TypeError):
            payload = None
        if isinstance(payload, dict):
            server_map = _sanitize_server_map(payload.get("orientation_map"))
            if server_map is not None:
                return server_map
    return SESSION_START_ORIENTATION_MAP


def build_agy_inject_payload(
    *,
    bound_uuid: str = "",
    bound_csid: str = "",
    include_map: bool = False,
    health_json: str = "",
) -> Optional[str]:
    """Build the Antigravity SessionStart injectSteps JSON line, or None if silent."""
    parts: list[str] = []
    if bound_uuid and bound_csid:
        parts.append(
            f"UNITARES governance session is already bound for this slot "
            f"(uuid={bound_uuid}, client_session_id={bound_csid}). "
            f"Reuse client_session_id={bound_csid} on governance calls and do NOT call "
            f"start_session(force_new=true) unless explicitly switching lineage with "
            f"parent_agent_id and spawn_reason."
        )
    if include_map:
        parts.append(render(health_json))
    if not parts:
        return None
    message = "\n\n".join(parts)
    return json.dumps(
        {"injectSteps": [{"systemMessage": {"systemMessage": message}}]},
        ensure_ascii=False,
        separators=(",", ":"),
    )


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("render", "agy-inject"))
    parser.add_argument("--bound-uuid", default="")
    parser.add_argument("--bound-csid", default="")
    args = parser.parse_args(argv)

    try:
        health_json = sys.stdin.read() if not sys.stdin.isatty() else ""
        if args.command == "render":
            if enabled():
                print(render(health_json))
        elif args.command == "agy-inject":
            payload = build_agy_inject_payload(
                bound_uuid=args.bound_uuid.strip(),
                bound_csid=args.bound_csid.strip(),
                include_map=enabled(),
                health_json=health_json,
            )
            if payload:
                print(payload)
    except Exception:
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
