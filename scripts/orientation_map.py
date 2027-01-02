#!/usr/bin/env python3
"""Canonical session-start capability orientation map for host hooks.

Mirrors ``SESSION_START_ORIENTATION_MAP`` from ``unitares/src/tool_descriptions.py``
(<=10 lines, zero private estimator vocabulary, naming only tools advertised on
the live progressive MCP surface).

Opt-in via ``UNITARES_HOOK_ORIENTATION_MAP=on`` (default ``off`` to preserve the
2026-11-28 "quiet everywhere" SessionStart banner). Always renders the audited
static map (never injects free-form text from unauthenticated ``/health``).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
import time
from pathlib import Path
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
_SAFE_PREFIX_RE = re.compile(r"[^A-Za-z0-9_-]")
_MARKER_PREFIX = ".orientation-shown-"


def enabled(env: Optional[Mapping[str, str]] = None) -> bool:
    """Return True only when UNITARES_HOOK_ORIENTATION_MAP is explicitly truthy."""
    source = os.environ if env is None else env
    raw = str(source.get("UNITARES_HOOK_ORIENTATION_MAP", "off") or "").strip().lower()
    return raw in _TRUTHY


def render() -> str:
    """Return the audited canonical <=10-line progressive-surface orientation map."""
    return SESSION_START_ORIENTATION_MAP


def _marker_path(
    slot: str,
    *,
    host: str = "agy",
    home_dir: Optional[Path] = None,
) -> Optional[Path]:
    raw = (slot or "").strip()
    if not raw:
        return None
    host_tag = _SAFE_PREFIX_RE.sub("_", (host or "agy").strip().lower())[:16] or "agy"
    base = (home_dir if home_dir is not None else Path.home()) / ".unitares"
    safe_prefix = _SAFE_PREFIX_RE.sub("_", raw)[:40]
    digest = hashlib.sha256(f"{host_tag}:{raw}".encode("utf-8")).hexdigest()[:12]
    return base / f"{_MARKER_PREFIX}{host_tag}-{safe_prefix}-{digest}.json"


def _safe_dir_ok(directory: Path) -> bool:
    try:
        info = os.lstat(directory)
    except OSError:
        return False
    if not stat.S_ISDIR(info.st_mode):
        return False
    getuid = getattr(os, "getuid", None)
    if callable(getuid) and info.st_uid != getuid():
        return False
    if os.name != "nt" and (info.st_mode & (stat.S_IWGRP | stat.S_IWOTH)):
        return False
    return True


def marker_exists(
    slot: str,
    *,
    host: str = "agy",
    home_dir: Optional[Path] = None,
) -> bool:
    """Return True if the orientation map was already emitted for ``slot``."""
    path = _marker_path(slot, host=host, home_dir=home_dir)
    if path is None:
        return False
    try:
        info = os.lstat(path)
    except OSError:
        return False
    return stat.S_ISREG(info.st_mode)


def write_marker(
    slot: str,
    *,
    host: str = "agy",
    home_dir: Optional[Path] = None,
) -> bool:
    """Atomically record that the orientation map was emitted for ``slot``."""
    path = _marker_path(slot, host=host, home_dir=home_dir)
    if path is None:
        return False
    parent = path.parent
    try:
        if not parent.exists():
            parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        if not _safe_dir_ok(parent):
            return False
        payload = json.dumps(
            {"shown_at": int(time.time())}, separators=(",", ":")
        ) + "\n"
        fd, tmp_name = tempfile.mkstemp(prefix=".agy-orient-tmp-", dir=str(parent))
        try:
            os.fchmod(fd, 0o600)
            os.write(fd, payload.encode("utf-8"))
            os.close(fd)
            fd = -1
            os.replace(tmp_name, path)
            return True
        finally:
            if fd >= 0:
                try:
                    os.close(fd)
                except OSError:
                    pass
            try:
                if os.path.exists(tmp_name):
                    os.unlink(tmp_name)
            except OSError:
                pass
    except OSError:
        return False


def build_agy_inject_payload(
    *,
    bound_uuid: str = "",
    bound_csid: str = "",
    include_map: bool = False,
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
        parts.append(render())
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
    parser.add_argument("command", choices=("render", "agy-inject", "mark-shown"))
    parser.add_argument("--bound-uuid", default="")
    parser.add_argument("--bound-csid", default="")
    parser.add_argument("--slot", default="")
    parser.add_argument("--host", default="agy")
    args = parser.parse_args(argv)

    try:
        slot = args.slot.strip()
        host = args.host.strip() or "agy"
        if args.command == "render":
            if enabled() and (not slot or not marker_exists(slot, host=host)):
                print(render())
        elif args.command == "mark-shown":
            if slot:
                write_marker(slot, host=host)
        elif args.command == "agy-inject":
            want_map = enabled() and bool(slot) and not marker_exists(slot, host="agy")
            payload = build_agy_inject_payload(
                bound_uuid=args.bound_uuid.strip(),
                bound_csid=args.bound_csid.strip(),
                include_map=want_map,
            )
            if payload:
                print(payload)
    except Exception:
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
