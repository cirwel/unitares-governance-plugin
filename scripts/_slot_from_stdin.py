"""Extract sanitized slot from hook stdin JSON.

Single sanitization site for slot derivation in hooks that need to know
which slot-scoped cache file to write under (S20.1a, 2026-04-26). Hooks
that pre-date this helper (post-identity, session-start) inline the same
logic; converging them is scoped as a follow-up — see plan.md S20.1a
resolution notes.

The sanitization rule mirrors session_cache.py:_slot_suffix and
_session_lookup.py:_slot_filename — alphanumeric, hyphen, underscore;
everything else replaced with underscore; truncated to 64 chars.

Usage:
    SLOT=$(printf '%s' "${HOOK_INPUT}" | python3 scripts/_slot_from_stdin.py)

Outputs the sanitized slot on stdout. Prefer ``session_id``. For clients such
as Codex that may not expose that field on every hook event, fall back to
stable conversation/transcript fields and hash them into safe slots. Emits
empty stdout when stdin is empty, non-JSON, not a JSON object, or lacks any
known stable session field — the caller decides what to do with empty
(typically: skip slot-scoped writes rather than collapsing onto flat
session.json).
"""

from __future__ import annotations

import hashlib
import json
import sys


def _safe_slot(raw: str) -> str:
    safe = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in raw)
    return safe[:64]


def _hash_slot(prefix: str, raw: str) -> str:
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]
    return f"{prefix}-{digest}"


def canonical_vendor_owner_id(raw: str) -> str:
    """Return injective canonical local ``host_session_id`` for raw vendor ID ``raw``."""
    clean = (raw or "").strip()
    if (
        not clean
        or len(clean) > 16384
        or any(ord(ch) < 32 or ord(ch) == 127 for ch in clean)
    ):
        return ""
    if len(clean) > 256:
        digest = hashlib.sha256(b"long:" + clean.encode("utf-8")).hexdigest()
        return f"long-sha256:{digest}"
    if clean.startswith(("long-sha256:", "lit:")):
        return f"lit:{clean}"
    return clean


def normalize_stored_owner_id(stored: str) -> str:
    """Normalize an already-stored ``host_session_id`` without re-wrapping canonical tags."""
    clean = (stored or "").strip()
    if (
        not clean
        or len(clean) > 16384
        or any(ord(ch) < 32 or ord(ch) == 127 for ch in clean)
    ):
        return ""
    if (
        len(clean) == 76
        and clean.startswith("long-sha256:")
        and all(c in "0123456789abcdef" for c in clean[12:])
    ) or clean.startswith("lit:"):
        return clean
    if len(clean) > 256:
        return canonical_vendor_owner_id(clean)
    return clean


def slot_key_for_vendor_id(raw: str, *, sanitize: bool = True) -> str:
    """Derive slot key for raw vendor ID ``raw``, hashing IDs >256 chars and rejecting invalid ones."""
    clean = (raw or "").strip()
    if (
        not clean
        or len(clean) > 16384
        or any(ord(ch) < 32 or ord(ch) == 127 for ch in clean)
    ):
        return ""
    if len(clean) > 256:
        digest = hashlib.sha256(b"long:" + clean.encode("utf-8")).hexdigest()[:16]
        return f"sid-{digest}"
    if (
        len(clean) == 71
        and clean.startswith("sha256:")
        and all(c in "0123456789abcdef" for c in clean[7:])
    ):
        return f"sid-{clean[7:23]}"
    return _safe_slot(clean) if sanitize else clean


def slot_key_for_canonical_owner_id(owner_id: str, *, sanitize: bool = True) -> str:
    """Derive slot key corresponding to a stored canonical ``host_session_id``."""
    clean = (owner_id or "").strip()
    if not clean:
        return ""
    if (
        len(clean) == 76
        and clean.startswith("long-sha256:")
        and all(c in "0123456789abcdef" for c in clean[12:])
    ):
        return f"sid-{clean[12:28]}"
    if clean.startswith("lit:"):
        return slot_key_for_vendor_id(clean[4:], sanitize=sanitize)
    return slot_key_for_vendor_id(clean, sanitize=sanitize)


def slot_from_payload(payload: str) -> str:
    """Pure function — exposed for unit tests."""
    if not payload:
        return ""
    try:
        data = json.loads(payload)
    except Exception:
        return ""
    if not isinstance(data, dict):
        return ""
    raw_sid = data.get("session_id")
    raw_cid = data.get("conversationId")
    sid = raw_sid.strip() if isinstance(raw_sid, str) and raw_sid.strip() else ""
    cid = raw_cid.strip() if isinstance(raw_cid, str) and raw_cid.strip() else ""
    if sid and cid and sid != cid:
        return ""
    if sid or cid:
        return slot_key_for_vendor_id(sid or cid, sanitize=True)

    for field in ("thread_id", "conversation_id", "transcript_path"):
        value = data.get(field)
        if isinstance(value, str) and value.strip():
            return _hash_slot(f"codex-{field}", value.strip())

    return ""


_HOST_SESSION_ID_CHARS = frozenset(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._:-"
)


def raw_vendor_session_id_from_payload(payload: str) -> str:
    """Return validated raw ``session_id`` or ``conversationId`` for local slot-collision checks."""
    try:
        data = json.loads(payload) if payload else None
    except Exception:
        return ""
    if not isinstance(data, dict):
        return ""
    raw_sid = data.get("session_id")
    raw_cid = data.get("conversationId")
    sid = raw_sid.strip() if isinstance(raw_sid, str) and raw_sid.strip() else ""
    cid = raw_cid.strip() if isinstance(raw_cid, str) and raw_cid.strip() else ""
    if sid and cid and sid != cid:
        return ""
    chosen = sid or cid
    if (
        not chosen
        or len(chosen) > 16384
        or any(ord(ch) < 32 or ord(ch) == 127 for ch in chosen)
    ):
        return ""
    return chosen


def host_session_id_from_payload(payload: str) -> str:
    """The host's own session id, unsanitized, or "" when there is none.

    Unlike the slot, this is never hashed, truncated or rewritten: it is the
    id the vendor resumes by. Only an explicit ``session_id`` (or
    Antigravity's ``conversationId``) counts; the hashed fallback slots name
    a cache file, not a resumable session. Ids outside a conservative
    character set are dropped rather than rewritten.
    """
    try:
        data = json.loads(payload) if payload else None
    except Exception:
        return ""
    if not isinstance(data, dict):
        return ""
    raw_sid = data.get("session_id")
    raw_cid = data.get("conversationId")
    sid = raw_sid.strip() if isinstance(raw_sid, str) and raw_sid.strip() else ""
    cid = raw_cid.strip() if isinstance(raw_cid, str) and raw_cid.strip() else ""
    if sid and cid and sid != cid:
        return ""
    value = sid or cid
    if value:
        if (
            len(value) <= 128
            and value[0].isalnum()
            and set(value) <= _HOST_SESSION_ID_CHARS
        ):
            return value
        return ""
    return ""


def main() -> int:
    payload = sys.stdin.read()
    if sys.argv[1:] == ["--host-session-id"]:
        print(host_session_id_from_payload(payload))
    elif sys.argv[1:] == ["--raw-host-session-id"]:
        print(raw_vendor_session_id_from_payload(payload))
    else:
        print(slot_from_payload(payload))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
