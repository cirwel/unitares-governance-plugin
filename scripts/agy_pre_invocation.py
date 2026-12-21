#!/usr/bin/env python3
"""Antigravity PreInvocation binding-notice helper.

When ``hooks/post-stop --host agy`` lazily auto-onboards an unbound interactive
slot at the end of Turn 1 (``onboard_origin="harness_backstop"``), Antigravity's
``Stop`` hook cannot inject a ``systemMessage`` without forcing continuation.
Without a follow-up notice, Turn 2+ starts with the slot bound while the model
is unaware and may call ``start_session(force_new=true)`` only to be denied by
``pre-governance-call``.

Flow (pending-notice pattern):
1. ``hooks/post-stop --host agy`` calls ``--write-pending --slot <slot>
   --conversation-id <cid>`` after a fresh ``harness_backstop`` mint on a
   non-SessionStart turn. That verifies the authoritative HOME proof cache
   (matching ``load_authoritative_session_for_hook``'s ``slot`` and
   ``schema_version == 2`` checks plus liveness), sweeps stale notices, and
   atomically writes a per-conversation pending-notice file
   (``~/.unitares/.agy-pending-notice-<safe48>-<sha256_12>.json``) storing only
   the canonical UUID, origin, slot, and conversation ID (never
   ``client_session_id``).
2. ``hooks/pre-invocation --host agy`` checks in pure bash whether a notice
   matching the incoming ``conversationId`` prefix exists; on ordinary model
   calls (even if another conversation left an orphan notice), it returns ``{}``
   without spawning Python.
3. When a matching notice exists, this script refuses conflicting
   ``conversationId``/``session_id`` payloads, checks notice existence before
   opening any transcript, guards against subagents (``parentConversationId``,
   ``parent_conversation_id``, differing ``rootConversationId`` /
   ``root_conversation_id``, or step-0 ``SYSTEM_MESSAGE`` transcript),
   atomically claims and deletes the notice file via rename, re-verifies the
   authoritative HOME proof binding against the same predicate used by
   ``pre-governance-call``, and emits a one-time Antigravity ``injectSteps``
   ``systemMessage`` naming the bound UUID and provenance.
4. ``hooks/post-stop --host agy --session-start`` calls ``--clear-pending``
   before emitting its own ``SessionStart`` ``injectSteps`` notice so a resumed
   conversation never receives duplicate notices.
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
import uuid as uuid_mod
from pathlib import Path
from typing import Any

# Required under `python3 -I`, which drops the script's directory from sys.path.
_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from _session_lookup import (  # noqa: E402
    _extract_slot,
    resolve_proof_session_file,
)
from binding_activity import idle_hours, is_idle  # noqa: E402

PENDING_PREFIX = ".agy-pending-notice-"
HARNESS_BACKSTOP_ORIGIN = "harness_backstop"
_SAFE_PREFIX_RE = re.compile(r"[^A-Za-z0-9_-]")
_CSID_RE = re.compile(r"^[A-Za-z0-9:/._-]{1,200}$")
_MAX_NOTICE_BYTES = 4096
_MAX_PROOF_BYTES = 65536


def _unitares_home_dir() -> Path:
    return Path.home() / ".unitares"


def _is_owned_by_current_uid(info: os.stat_result) -> bool:
    getuid = getattr(os, "getuid", None)
    return not callable(getuid) or info.st_uid == getuid()


def _safe_dir_ok(directory: Path) -> bool:
    try:
        info = os.lstat(directory)
    except OSError:
        return False
    if not stat.S_ISDIR(info.st_mode):
        return False
    return _is_owned_by_current_uid(info)


def _canonical_uuid(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    raw = value.strip()
    if not raw or "\n" in raw or "\r" in raw:
        return ""
    try:
        parsed = uuid_mod.UUID(raw)
    except ValueError:
        return ""
    # Require standard hyphenated 36-char UUID text (rejects 32-hex / urn forms).
    if str(parsed) != raw.lower():
        return ""
    return raw


def _valid_csid(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    raw = value.strip()
    if not _CSID_RE.fullmatch(raw):
        return ""
    return raw


def _open_read_regular_json(path: Path, *, max_bytes: int) -> dict[str, Any] | None:
    """Open a regular, private, uid-owned file without following symlinks."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        fd = os.open(str(path), flags)
    except OSError:
        return None
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            return None
        if info.st_mode & 0o077:
            return None
        if not _is_owned_by_current_uid(info):
            return None
        if info.st_size > max_bytes:
            return None
        with os.fdopen(fd, "rb") as handle:
            fd = -1
            raw = handle.read(max_bytes + 1)
    except OSError:
        return None
    finally:
        if fd >= 0:
            try:
                os.close(fd)
            except OSError:
                pass
    if len(raw) > max_bytes:
        return None
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def pending_notice_path(identifier: str) -> Path:
    """Collision-safe per-conversation pending notice path under ``~/.unitares/``.

    The ASCII prefix (first 48 sanitized chars) matches the bash fast-path
    glob in ``hooks/pre-invocation``; the 12-hex SHA-256 digest of the raw
    identifier prevents lossy collisions such as ``team:1`` vs ``team_1`` or
    identifiers longer than 48 characters.
    """
    raw = identifier.strip() if isinstance(identifier, str) else ""
    if not raw:
        raise ValueError(f"invalid identifier for pending notice: {identifier!r}")
    safe_prefix = _SAFE_PREFIX_RE.sub("_", raw)[:48]
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]
    return _unitares_home_dir() / f"{PENDING_PREFIX}{safe_prefix}-{digest}.json"


def sweep_stale_pending_notices(*, now: float | None = None) -> int:
    """Remove abandoned regular pending-notice files older than ``idle_hours()``."""
    base = _unitares_home_dir()
    if not _safe_dir_ok(base):
        return 0
    cutoff = (time.time() if now is None else now) - max(idle_hours() * 3600.0, 60.0)
    removed = 0
    try:
        entries = list(base.iterdir())
    except OSError:
        return 0
    for entry in entries:
        if not (entry.name.startswith(PENDING_PREFIX) and entry.name.endswith(".json")):
            continue
        try:
            info = os.lstat(entry)
        except OSError:
            continue
        if not stat.S_ISREG(info.st_mode) or not _is_owned_by_current_uid(info):
            continue
        if info.st_mtime < cutoff:
            try:
                os.unlink(entry)
                removed += 1
            except OSError:
                pass
    return removed


def _load_active_backstop_binding(slot: str) -> tuple[str, str] | None:
    """Return ``(uuid, csid)`` iff ``slot`` holds a live, authoritative ``harness_backstop`` binding.

    Enforces the exact authority invariants of ``load_authoritative_session_for_hook``
    (protected HOME proof file, ``slot`` exact match, ``schema_version == 2``,
    ``prior_process`` false) plus ``onboard_origin == "harness_backstop"`` and
    ``binding_activity.is_idle`` liveness.
    """
    proof_path = resolve_proof_session_file(slot)
    if proof_path is None:
        return None
    sess = _open_read_regular_json(proof_path, max_bytes=_MAX_PROOF_BYTES)
    if not sess:
        return None
    if sess.get("slot") != slot or sess.get("schema_version") != 2:
        return None
    if sess.get("prior_process") is True:
        return None
    if str(sess.get("onboard_origin") or "").strip() != HARNESS_BACKSTOP_ORIGIN:
        return None
    uuid_str = _canonical_uuid(sess.get("uuid"))
    csid = _valid_csid(sess.get("client_session_id"))
    if not uuid_str or not csid:
        return None
    try:
        if is_idle(proof_path, slot, uuid_str, csid):
            return None
    except Exception:
        return None
    return uuid_str, csid


def write_pending_notice(slot: str, *, conversation_id: str = "") -> bool:
    """Atomically stage a pending notice for a live ``harness_backstop`` slot."""
    if not isinstance(slot, str) or not slot.strip():
        return False
    slot_clean = slot.strip()
    conv_clean = conversation_id.strip() if isinstance(conversation_id, str) and conversation_id.strip() else slot_clean
    binding = _load_active_backstop_binding(slot_clean)
    if binding is None:
        return False
    uuid_str, _csid = binding
    try:
        target = pending_notice_path(conv_clean)
    except ValueError:
        return False
    parent = target.parent
    try:
        parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    except OSError:
        return False
    if not _safe_dir_ok(parent):
        return False
    sweep_stale_pending_notices()
    try:
        existing = os.lstat(target)
        if not stat.S_ISREG(existing.st_mode) or not _is_owned_by_current_uid(existing):
            return False
    except FileNotFoundError:
        pass
    except OSError:
        return False

    payload = json.dumps(
        {
            "uuid": uuid_str,
            "onboard_origin": HARNESS_BACKSTOP_ORIGIN,
            "slot": slot_clean,
            "conversation_id": conv_clean,
        },
        separators=(",", ":"),
    ) + "\n"

    tmp_path: str | None = None
    try:
        fd, tmp_path = tempfile.mkstemp(
            dir=str(parent),
            prefix=target.name + ".tmp.",
        )
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(payload)
        os.replace(tmp_path, target)
        tmp_path = None
        return True
    except OSError:
        return False
    finally:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass


def clear_pending_notice(slot: str, *, conversation_id: str = "") -> bool:
    """Remove any pending notice for ``conversation_id`` / ``slot``."""
    candidates: list[str] = []
    if isinstance(conversation_id, str) and conversation_id.strip():
        candidates.append(conversation_id.strip())
    if isinstance(slot, str) and slot.strip() and slot.strip() not in candidates:
        candidates.append(slot.strip())
    removed = False
    for ident in candidates:
        try:
            target = pending_notice_path(ident)
        except ValueError:
            continue
        try:
            info = os.lstat(target)
        except OSError:
            continue
        if not stat.S_ISREG(info.st_mode) or not _is_owned_by_current_uid(info):
            continue
        try:
            os.unlink(target)
            removed = True
        except OSError:
            continue
    return removed


def _payload_is_subagent(payload: dict[str, Any], conv_id: str) -> bool:
    for parent_key in ("parentConversationId", "parent_conversation_id"):
        parent_cid = payload.get(parent_key)
        if isinstance(parent_cid, str) and parent_cid.strip():
            return True
    for root_key in ("rootConversationId", "root_conversation_id"):
        root_cid = payload.get(root_key)
        if isinstance(root_cid, str) and root_cid.strip() and root_cid.strip() != conv_id:
            return True
    transcript = payload.get("transcriptPath") or payload.get("transcript_path")
    if isinstance(transcript, str) and transcript.strip():
        try:
            from stop_hook_event import _is_subagent_first_line

            tpath = Path(transcript)
            flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
            fd = os.open(str(tpath), flags)
            try:
                info = os.fstat(fd)
                if stat.S_ISREG(info.st_mode) and _is_owned_by_current_uid(info):
                    with os.fdopen(fd, "rb") as handle:
                        fd = -1
                        first_line = handle.readline(65536)
                    if first_line and _is_subagent_first_line(first_line):
                        return True
            finally:
                if fd >= 0:
                    try:
                        os.close(fd)
                    except OSError:
                        pass
        except Exception:
            pass
    return False


def _claim_and_read_notice(target: Path) -> dict[str, Any] | None:
    """Atomically claim ``target`` via rename so concurrent invocations never double-emit."""
    parent = target.parent
    if not _safe_dir_ok(parent):
        return None
    try:
        info = os.lstat(target)
    except OSError:
        return None
    if not stat.S_ISREG(info.st_mode) or (info.st_mode & 0o077) or not _is_owned_by_current_uid(info):
        return None

    claim_name = f"{target.name}.claim.{os.getpid()}.{uuid_mod.uuid4().hex[:8]}"
    claimed = parent / claim_name
    try:
        os.replace(target, claimed)
    except OSError:
        return None
    try:
        return _open_read_regular_json(claimed, max_bytes=_MAX_NOTICE_BYTES)
    finally:
        try:
            os.unlink(claimed)
        except OSError:
            pass


def build_notice_message(uuid_str: str) -> str:
    return (
        f"UNITARES governance session is already bound for this slot "
        f"(uuid={uuid_str}, created by the harness at the end of a previous turn, "
        f"not by you). Omit client_session_id on auto-injected governance calls "
        f"(PreToolUse supplies it) and proceed directly without calling "
        f"start_session(force_new=true) unless explicitly switching lineage with "
        f"parent_agent_id and spawn_reason."
    )


def handle_pre_invocation(raw_stdin: str) -> dict[str, Any]:
    """Return Antigravity PreInvocation JSON output (``{}`` or ``injectSteps``)."""
    if not raw_stdin or not raw_stdin.strip():
        return {}
    try:
        payload = json.loads(raw_stdin)
    except ValueError:
        return {}
    if not isinstance(payload, dict):
        return {}

    # Require an explicit Antigravity conversationId; never fall back to shared slots.
    conv_raw = payload.get("conversationId")
    if not isinstance(conv_raw, str) or not conv_raw.strip():
        return {}
    conv_id = conv_raw.strip()

    # Check notice existence before importing stop_hook_event or opening transcripts.
    try:
        notice_path = pending_notice_path(conv_id)
    except ValueError:
        return {}
    if not notice_path.exists():
        return {}

    # Refuse payloads carrying disagreeing conversationId and session_id
    # (exact parity with hooks/post-stop and scripts/governance_call_inject.py).
    try:
        from stop_hook_event import _has_conflicting_agy_slot_ids

        if _has_conflicting_agy_slot_ids(payload):
            return {}
    except Exception:
        return {}

    if _payload_is_subagent(payload, conv_id):
        return {}

    slot = _extract_slot(json.dumps({"conversationId": conv_id}))
    if not slot:
        return {}

    notice = _claim_and_read_notice(notice_path)
    if not notice:
        return {}
    if str(notice.get("onboard_origin") or "").strip() != HARNESS_BACKSTOP_ORIGIN:
        return {}
    if notice.get("slot") != slot or notice.get("conversation_id") != conv_id:
        return {}
    notice_uuid = _canonical_uuid(notice.get("uuid"))
    if not notice_uuid:
        return {}

    # Re-verify authoritative HOME proof binding & idle expiry before injecting.
    binding = _load_active_backstop_binding(slot)
    if binding is None:
        return {}
    live_uuid, _live_csid = binding
    if live_uuid.lower() != notice_uuid.lower():
        return {}

    return {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": build_notice_message(live_uuid),
                }
            }
        ]
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--write-pending",
        action="store_true",
        help="Stage a pending notice for --slot/--conversation-id if it holds a live harness_backstop binding.",
    )
    mode.add_argument(
        "--clear-pending",
        action="store_true",
        help="Remove any pending notice for --slot/--conversation-id.",
    )
    parser.add_argument("--slot", default="", help="Sanitized slot identifier.")
    parser.add_argument("--conversation-id", default="", help="Raw Antigravity conversationId.")
    args = parser.parse_args(argv)

    if args.write_pending:
        write_pending_notice(args.slot, conversation_id=args.conversation_id)
        return 0
    if args.clear_pending:
        clear_pending_notice(args.slot, conversation_id=args.conversation_id)
        return 0

    raw = sys.stdin.read()
    output = handle_pre_invocation(raw)
    sys.stdout.write(json.dumps(output, separators=(",", ":")) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
