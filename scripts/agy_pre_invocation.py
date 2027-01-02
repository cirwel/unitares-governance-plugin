#!/usr/bin/env python3
"""Antigravity PreInvocation binding-notice helper.

When ``hooks/post-stop --host agy`` lazily auto-onboards an unbound interactive
slot at the end of Turn 1 (``onboard_origin="harness_backstop"``), Antigravity's
``Stop`` hook cannot inject a ``systemMessage`` without forcing continuation.
Without a follow-up notice, Turn 2+ starts with the slot bound while the model
is unaware and may call ``start_session(force_new=true)`` only to be denied by
``pre-governance-call``.

Flow (pending-notice pattern):
1. ``hooks/post-stop --host agy`` pipes the raw Stop JSON payload to
   ``--write-pending --slot <slot> --stdin`` after a fresh ``harness_backstop``
   mint on a non-SessionStart turn. That extracts the unsanitized
   ``conversationId`` directly (never falling back to a sanitized slot when
   ``conversationId`` is absent or dropped by ``STOP_HOST_SESSION_ID``),
   verifies the authoritative HOME proof cache (matching
   ``load_authoritative_session_for_hook``'s ``slot`` and
   ``schema_version == 2`` checks plus liveness), sweeps stale notice and
   ``.claim.*``/``.tmp.*`` files, and atomically writes a per-conversation
   pending-notice file
   (``~/.unitares/.agy-pending-notice-<safe48>-<sha256_12>.json``) storing only
   the canonical UUID, origin, slot, and raw conversation ID (never
   ``client_session_id``).
2. ``hooks/pre-invocation --host agy`` checks in pure bash whether a notice
   matching the incoming ``conversationId`` prefix exists; on ordinary model
   calls (even if another conversation left an orphan notice), it returns ``{}``
   without spawning Python.
3. When a matching notice exists, this script refuses conflicting
   ``conversationId``/``session_id`` payloads, checks notice existence before
   opening any transcript, guards against subagents (``parentConversationId``,
   ``parent_conversation_id``, trusted ``brain/<id>`` session mismatch, or
   step-0 ``SYSTEM_MESSAGE`` transcript via ``transcriptPath``,
   ``transcript_path``, ``artifactDirectoryPath``, or
   ``artifact_directory_path`` — while allowing forked/resumed top-level
   sessions whose ``rootConversationId`` differs), derives ``slot`` from the
   original payload via ``_extract_slot`` for exact gate parity, atomically
   claims and deletes the notice file via rename, re-verifies the authoritative
   HOME proof binding, and emits a one-time Antigravity ``injectSteps``
   ``systemMessage`` naming the bound UUID and provenance.
4. ``hooks/post-stop --host agy --session-start`` pipes the SessionStart JSON
   payload to ``--session-start-guard --slot=<slot> --stdin`` before emitting
   its ``SessionStart`` ``injectSteps`` notice (which carries
   ``client_session_id``). That refuses subagents and mismatched brain
   directories so a child sharing a parent's ``conversationId`` never receives
   the parent's proof token, and atomically clears only that raw
   ``conversationId``'s pending notice when allowed (``--clear-pending`` remains
   available for direct CLI/test callers).
5. ``hooks/post-stop --host agy`` (Stop mode) checks ``--has-brain-mismatch
   --stdin`` when artifact/transcript paths are present so a child carrying its
   parent's ``conversationId`` alongside another conversation's ``brain/<id>``
   directory exits neutrally before recovery, lazy onboarding, or check-ins.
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
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

try:
    import fcntl as _fcntl
except ImportError:  # pragma: no cover - Windows fallback
    _fcntl = None  # type: ignore[assignment]

# Required under `python3 -I`, which drops the script's directory from sys.path.
_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

if _fcntl is None:
    try:
        from stop_hook_event import fcntl as _fcntl  # type: ignore[no-redef]
    except Exception:
        _fcntl = None  # type: ignore[assignment]

from _session_lookup import (  # noqa: E402
    _extract_slot,
    resolve_proof_session_file,
)
from binding_activity import idle_hours, is_idle  # noqa: E402

PENDING_PREFIX = ".agy-pending-notice-"
PENDING_LOCK_NAME = ".agy-pending-notice.lock"
HARNESS_BACKSTOP_ORIGIN = "harness_backstop"
_SAFE_PREFIX_RE = re.compile(r"[^A-Za-z0-9_-]")
_CSID_RE = re.compile(r"^[A-Za-z0-9:/._-]{1,200}$")
_MAX_NOTICE_BYTES = 16384
_MAX_PROOF_BYTES = 65536
_MAX_STEP0_LINE_BYTES = 2 * 1024 * 1024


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
    if not _is_owned_by_current_uid(info):
        return False
    if os.name == "nt":
        return True
    if info.st_mode & stat.S_IWOTH:
        return False
    try:
        from stop_hook_event import _mode_and_owner_safe

        return _mode_and_owner_safe(info, check_write_bits=True)
    except Exception:
        return not bool(info.st_mode & stat.S_IWGRP)


@contextmanager
def _pending_notice_lock(parent: Path, *, timeout_s: float = 2.0) -> Iterator[bool]:
    """Serialize notice staging, claiming, clearing, and sweeping under ``parent``."""
    if not _safe_dir_ok(parent):
        yield False
        return
    if _fcntl is None:
        yield False
        return
    lock_path = parent / PENDING_LOCK_NAME
    flags = (
        os.O_CREAT
        | os.O_RDWR
        | getattr(os, "O_BINARY", 0)
        | getattr(os, "O_NOFOLLOW", 0)
    )
    fd = -1
    locked = False
    try:
        fd = os.open(str(lock_path), flags, 0o600)
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or not _is_owned_by_current_uid(info):
            yield False
            return
        fchmod = getattr(os, "fchmod", None)
        if os.name != "nt" and callable(fchmod) and (info.st_mode & 0o077):
            fchmod(fd, 0o600)
        deadline = time.monotonic() + max(timeout_s, 0.05)
        while True:
            try:
                _fcntl.flock(fd, _fcntl.LOCK_EX | _fcntl.LOCK_NB)
                locked = True
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    break
                time.sleep(0.01)
            except OSError:
                break
        yield locked
    except OSError:
        yield False
    finally:
        if fd >= 0:
            if locked:
                try:
                    _fcntl.flock(fd, _fcntl.LOCK_UN)
                except OSError:
                    pass
            try:
                os.close(fd)
            except OSError:
                pass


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
        if os.name != "nt" and (info.st_mode & 0o077):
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


def _is_pending_notice_artifact_name(name: str) -> bool:
    """Match pending notice ``.json`` files and interrupted ``.claim.*``/``.tmp.*`` sidecars."""
    if not name.startswith(PENDING_PREFIX):
        return False
    return name.endswith(".json") or ".json.claim." in name or ".json.tmp." in name


def _sweep_stale_pending_notices_unlocked(
    base: Path, *, now: float | None = None
) -> int:
    cutoff = (time.time() if now is None else now) - max(idle_hours() * 3600.0, 60.0)
    removed = 0
    try:
        entries = list(base.iterdir())
    except OSError:
        return 0
    for entry in entries:
        if not _is_pending_notice_artifact_name(entry.name):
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


def sweep_stale_pending_notices(*, now: float | None = None) -> int:
    """Remove abandoned regular pending-notice files (and claim/tmp sidecars) older than ``idle_hours()``."""
    base = _unitares_home_dir()
    with _pending_notice_lock(base) as locked:
        if not locked:
            return 0
        return _sweep_stale_pending_notices_unlocked(base, now=now)


def _load_active_backstop_binding(
    slot: str,
    *,
    expected_conv_id: str = "",
) -> tuple[str, str, str] | None:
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
    cached_hsid = str(sess.get("host_session_id") or "").strip()
    if cached_hsid and expected_conv_id:
        from _slot_from_stdin import canonical_vendor_owner_id

        canon_exp_cid = canonical_vendor_owner_id(expected_conv_id)
        if not canon_exp_cid or cached_hsid != canon_exp_cid:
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
    return uuid_str, csid, cached_hsid


def _resolve_raw_conversation_id(
    *,
    conversation_id: str = "",
    raw_stdin: str | None = None,
    expected_slot: str = "",
) -> str:
    """Resolve raw Antigravity ``conversationId`` without ever falling back to a sanitized slot."""
    if isinstance(conversation_id, str) and conversation_id.strip():
        return conversation_id.strip()
    if raw_stdin is None or not raw_stdin.strip():
        return ""
    try:
        payload = json.loads(raw_stdin)
    except ValueError:
        return ""
    if not isinstance(payload, dict):
        return ""
    conv_raw = payload.get("conversationId")
    if not isinstance(conv_raw, str) or not conv_raw.strip():
        return ""
    conv_clean = conv_raw.strip()
    try:
        from stop_hook_event import _has_conflicting_agy_slot_ids

        if _has_conflicting_agy_slot_ids(payload):
            return ""
    except Exception:
        return ""
    if _payload_is_subagent(payload, conv_clean):
        return ""
    if expected_slot:
        derived_slot = _extract_slot(raw_stdin)
        if not derived_slot or derived_slot != expected_slot:
            return ""
    return conv_clean


def write_pending_notice(
    slot: str,
    *,
    conversation_id: str = "",
    raw_stdin: str | None = None,
    expected_uuid: str = "",
) -> bool:
    """Atomically stage a pending notice for a live ``harness_backstop`` slot."""
    if not isinstance(slot, str) or not slot.strip():
        return False
    slot_clean = slot.strip()
    conv_clean = _resolve_raw_conversation_id(
        conversation_id=conversation_id,
        raw_stdin=raw_stdin,
        expected_slot=slot_clean,
    )
    if not conv_clean:
        return False
    expected_uuid_clean = ""
    if isinstance(expected_uuid, str) and expected_uuid.strip():
        expected_uuid_clean = _canonical_uuid(expected_uuid)
        if not expected_uuid_clean:
            return False
    binding = _load_active_backstop_binding(slot_clean, expected_conv_id=conv_clean)
    if binding is None:
        return False
    uuid_str, _csid, _cached_hsid = binding
    if expected_uuid_clean and uuid_str.lower() != expected_uuid_clean.lower():
        return False
    try:
        target = pending_notice_path(conv_clean)
    except ValueError:
        return False

    payload = (
        json.dumps(
            {
                "uuid": uuid_str,
                "onboard_origin": HARNESS_BACKSTOP_ORIGIN,
                "slot": slot_clean,
                "conversation_id": conv_clean,
            },
            separators=(",", ":"),
        )
        + "\n"
    )
    if len(payload.encode("utf-8")) > _MAX_NOTICE_BYTES:
        return False

    parent = target.parent
    try:
        parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    except OSError:
        return False
    if not _safe_dir_ok(parent):
        return False

    with _pending_notice_lock(parent) as locked:
        if not locked:
            return False
        _sweep_stale_pending_notices_unlocked(parent)
        try:
            existing = os.lstat(target)
            if not stat.S_ISREG(existing.st_mode) or not _is_owned_by_current_uid(
                existing
            ):
                return False
        except FileNotFoundError:
            pass
        except OSError:
            return False

        tmp_path: str | None = None
        try:
            fd, tmp_path = tempfile.mkstemp(
                dir=str(parent),
                prefix=target.name + ".tmp.",
            )
            fchmod = getattr(os, "fchmod", None)
            if callable(fchmod):
                fchmod(fd, 0o600)
            elif tmp_path is not None:
                os.chmod(tmp_path, 0o600)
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


def _persist_legacy_agy_host_session_id_if_unique(
    parent: Path, slot_clean: str, conv_clean: str, expected_uuid: str
) -> None:
    if not slot_clean or not conv_clean or (not expected_uuid):
        return
    try:
        for entry in parent.iterdir():
            if not entry.name.startswith(PENDING_PREFIX) or not entry.name.endswith(
                ".json"
            ):
                continue
            rec = _open_read_regular_json(entry, max_bytes=_MAX_NOTICE_BYTES)
            if (
                isinstance(rec, dict)
                and str(rec.get("slot") or "").strip() == slot_clean
            ):
                return
    except OSError:
        return
    try:
        from _session_cache_io import update_session_cache
        from _session_lookup import _slot_filename
    except Exception:
        return
    home_cache = parent / _slot_filename(slot_clean)
    if not home_cache.is_file():
        return

    def _stamp_owner(cur: dict[str, Any]) -> dict[str, Any] | None:
        if (
            not isinstance(cur, dict)
            or cur.get("schema_version") != 2
            or cur.get("prior_process") is True
        ):
            return None
        if str(cur.get("host_session_id") or "").strip():
            return None
        if str(cur.get("slot") or "").strip() != slot_clean:
            return None
        if str(cur.get("uuid") or "").strip().lower() != expected_uuid.strip().lower():
            return None
        from _slot_from_stdin import canonical_vendor_owner_id

        canon_conv = canonical_vendor_owner_id(conv_clean)
        return {**cur, "host_session_id": canon_conv} if canon_conv else None

    try:
        update_session_cache(home_cache, _stamp_owner, home_path=home_cache)
    except Exception:
        pass


def clear_pending_notice(
    slot: str = "",
    *,
    conversation_id: str = "",
    raw_stdin: str | None = None,
) -> bool:
    """Remove any pending notice for the exact raw ``conversation_id`` (never by sanitized ``slot``)."""
    slot_clean = slot.strip() if isinstance(slot, str) else ""
    conv_clean = _resolve_raw_conversation_id(
        conversation_id=conversation_id,
        raw_stdin=raw_stdin,
        expected_slot=slot_clean,
    )
    if not conv_clean:
        return False
    try:
        target = pending_notice_path(conv_clean)
    except ValueError:
        return False
    parent = target.parent
    if not _safe_dir_ok(parent):
        return False
    notice_rec: dict[str, Any] | None = None
    with _pending_notice_lock(parent) as locked:
        if not locked:
            return False
        try:
            info = os.lstat(target)
        except OSError:
            return False
        if not stat.S_ISREG(info.st_mode) or not _is_owned_by_current_uid(info):
            return False
        notice_rec = _open_read_regular_json(target, max_bytes=_MAX_NOTICE_BYTES)
        try:
            os.unlink(target)
        except OSError:
            return False
        if isinstance(notice_rec, dict):
            n_slot = str(notice_rec.get("slot") or slot_clean).strip()
            n_uuid = str(notice_rec.get("uuid") or "").strip()
            _persist_legacy_agy_host_session_id_if_unique(
                parent, n_slot, conv_clean, n_uuid
            )
        return True


def _candidate_transcript_paths(payload: dict[str, Any]) -> list[str]:
    """Collect validated transcript candidates from transcriptPath and artifactDirectoryPath."""
    candidates: list[str] = []
    for key in ("transcriptPath", "transcript_path"):
        raw = payload.get(key)
        if isinstance(raw, str) and raw.strip():
            candidates.append(raw.strip())
    for art_key in ("artifactDirectoryPath", "artifact_directory_path"):
        artifact_dir = payload.get(art_key)
        if isinstance(artifact_dir, str) and artifact_dir.strip():
            art_clean = artifact_dir.strip().rstrip("/")
            if art_clean.startswith("/") and ".." not in Path(art_clean).parts:
                candidates.append(
                    f"{art_clean}/.system_generated/logs/transcript.jsonl"
                )
    validated: list[str] = []
    for cand in candidates:
        if not cand.startswith("/") or not cand.endswith(".jsonl"):
            continue
        if any(ord(ch) < 32 or ord(ch) == 127 for ch in cand):
            continue
        if ".." in Path(cand).parts:
            continue
        if cand not in validated:
            validated.append(cand)
    return validated


def _has_trusted_brain_session_mismatch(payload: dict[str, Any], conv_id: str) -> bool:
    """Return True if a transcript/artifact path sits under a trusted Antigravity brain root for a different conversation."""
    if not conv_id:
        return False
    try:
        from stop_hook_event import _trusted_agy_brain_roots

        roots = list(_trusted_agy_brain_roots())
    except Exception:
        roots = []
    ide_root = Path.home() / ".gemini" / "antigravity-ide" / "brain"
    if ide_root not in roots:
        roots.append(ide_root)
    if not roots:
        return False
    raw_paths: list[str] = []
    for key in (
        "transcriptPath",
        "transcript_path",
        "artifactDirectoryPath",
        "artifact_directory_path",
    ):
        val = payload.get(key)
        if isinstance(val, str) and val.strip():
            cleaned = val.strip().rstrip("/")
            if (
                cleaned.startswith("/")
                and ".." not in Path(cleaned).parts
                and not any(ord(ch) < 32 or ord(ch) == 127 for ch in cleaned)
            ):
                raw_paths.append(cleaned)
    if not raw_paths:
        return False
    root_prefixes: list[str] = []
    for brain_root in roots:
        for variant in (
            os.path.normpath(str(brain_root)),
            os.path.realpath(str(brain_root)),
        ):
            prefix = variant.rstrip("/") + "/"
            if prefix not in root_prefixes:
                root_prefixes.append(prefix)
    for raw_path in raw_paths:
        for cand in (os.path.normpath(raw_path), os.path.realpath(raw_path)):
            for prefix in root_prefixes:
                if not cand.startswith(prefix):
                    continue
                rel = cand[len(prefix) :]
                if not rel:
                    continue
                if rel != conv_id and not rel.startswith(f"{conv_id}/"):
                    return True
    return False


def _read_transcript_first_line(path: str) -> bytes | None:
    """Read up to 2 MiB of the first line of a UID-owned regular transcript without following symlinks."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = -1
    try:
        fd = os.open(path, flags)
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or not _is_owned_by_current_uid(info):
            return None
        with os.fdopen(fd, "rb") as handle:
            fd = -1
            return handle.readline(_MAX_STEP0_LINE_BYTES)
    except OSError:
        return None
    finally:
        if fd >= 0:
            try:
                os.close(fd)
            except OSError:
                pass


def _payload_is_subagent(payload: dict[str, Any], conv_id: str) -> bool:
    for parent_key in ("parentConversationId", "parent_conversation_id"):
        parent_val = payload.get(parent_key)
        if (
            parent_val is not None
            and not isinstance(parent_val, bool)
            and str(parent_val).strip()
        ):
            return True
    if _has_trusted_brain_session_mismatch(payload, conv_id):
        return True

    norm_payload: dict[str, Any] = dict(payload)
    if not norm_payload.get("artifactDirectoryPath") and isinstance(
        norm_payload.get("artifact_directory_path"), str
    ):
        norm_payload["artifactDirectoryPath"] = norm_payload["artifact_directory_path"]

    try:
        from stop_hook_event import (
            _agy_transcript_candidates,
            _brain_session_mismatch,
            _is_subagent_first_line,
        )
    except Exception:
        return False

    # Share stop_hook_event's priority order (trusted app-data brain > brain-bound > other)
    # and stop at the first readable regular transcript so a secondary/stale
    # transcript (including a mismatched brain/<other_id> path) cannot suppress a
    # legitimate primary driver notice.
    for cand in _agy_transcript_candidates(norm_payload, conv_id):
        first_line = _read_transcript_first_line(cand)
        if first_line is not None:
            return bool(first_line and _is_subagent_first_line(first_line))

    # Only when no slot-compatible transcript is readable, inspect explicit
    # brain/<other_id> candidates (filtered out for the driver by
    # _agy_transcript_candidates when a child passes parent conv_id).
    for cand in _candidate_transcript_paths(norm_payload):
        parts = Path(cand).parts
        real_parts = Path(os.path.realpath(cand)).parts
        if _brain_session_mismatch(parts, conv_id) or _brain_session_mismatch(
            real_parts, conv_id
        ):
            first_line = _read_transcript_first_line(cand)
            if first_line and _is_subagent_first_line(first_line):
                return True
    return False


def has_brain_session_mismatch(raw_stdin: str) -> bool:
    """Return True when an Antigravity payload's brain/<id> paths belong to a different conversation.

    Used by ``hooks/post-stop --host agy`` in Stop mode so a child carrying its
    parent's ``conversationId`` alongside another conversation's ``brain/<id>``
    directory neither lazily auto-onboards the parent's slot without a notice
    nor checks in under the parent's bound identity. Self-bound children with
    their own ``conversationId`` and matching ``brain/<child_id>`` return False.
    """
    if not raw_stdin or not raw_stdin.strip():
        return False
    try:
        payload = json.loads(raw_stdin)
    except ValueError:
        return False
    if not isinstance(payload, dict):
        return False
    conv_id = str(
        payload.get("conversationId") or payload.get("session_id") or ""
    ).strip()
    if not conv_id:
        return False
    if _has_trusted_brain_session_mismatch(payload, conv_id):
        return True

    norm_payload: dict[str, Any] = dict(payload)
    if not norm_payload.get("artifactDirectoryPath") and isinstance(
        norm_payload.get("artifact_directory_path"), str
    ):
        norm_payload["artifactDirectoryPath"] = norm_payload["artifact_directory_path"]

    try:
        from stop_hook_event import (
            _agy_transcript_candidates,
            _brain_session_mismatch,
            _is_subagent_first_line,
        )
    except Exception:
        return False

    for cand in _agy_transcript_candidates(norm_payload, conv_id):
        if _read_transcript_first_line(cand) is not None:
            return False

    for cand in _candidate_transcript_paths(norm_payload):
        parts = Path(cand).parts
        real_parts = Path(os.path.realpath(cand)).parts
        if _brain_session_mismatch(parts, conv_id) or _brain_session_mismatch(
            real_parts, conv_id
        ):
            first_line = _read_transcript_first_line(cand)
            if first_line and _is_subagent_first_line(first_line):
                return True
    return False


def session_start_allows_injection(
    *, slot: str = "", raw_stdin: str = "", clear_pending: bool = True
) -> bool:
    """Return True iff an Antigravity SessionStart payload is a non-subagent driver invocation.

    When allowed and a raw ``conversationId`` is present, atomically clears any
    staged PreInvocation pending notice for that exact ``conversationId`` so
    SessionStart and PreInvocation never double-announce.
    """
    if not raw_stdin or not raw_stdin.strip():
        return False
    try:
        payload = json.loads(raw_stdin)
    except ValueError:
        return False
    if not isinstance(payload, dict):
        return False
    try:
        from stop_hook_event import _has_conflicting_agy_slot_ids

        if _has_conflicting_agy_slot_ids(payload):
            return False
    except Exception:
        return False

    conv_raw = payload.get("conversationId")
    conv_clean = (
        conv_raw.strip() if isinstance(conv_raw, str) and conv_raw.strip() else ""
    )
    effective_id = conv_clean or str(payload.get("session_id") or "").strip()
    if not effective_id:
        return False
    if _payload_is_subagent(payload, effective_id):
        return False
    if clear_pending and conv_clean:
        clear_pending_notice(slot, conversation_id=conv_clean)
    return True


def _claim_and_read_notice(target: Path) -> dict[str, Any] | None:
    """Atomically claim ``target`` via rename so concurrent invocations never double-emit."""
    parent = target.parent
    if not _safe_dir_ok(parent):
        return None
    try:
        info = os.lstat(target)
    except OSError:
        return None
    if (
        not stat.S_ISREG(info.st_mode)
        or (os.name != "nt" and (info.st_mode & 0o077) != 0)
        or not _is_owned_by_current_uid(info)
    ):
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

    slot = _extract_slot(raw_stdin)
    if not slot:
        return {}

    notice: dict[str, Any] | None = None
    with _pending_notice_lock(notice_path.parent) as locked:
        if not locked:
            return {}
        peeked = _open_read_regular_json(notice_path, max_bytes=_MAX_NOTICE_BYTES)
        if not peeked:
            return {}
        # Preserve valid notices across mixed payload shapes (e.g. session_id
        # added or omitted on one invocation changing _extract_slot).
        if peeked.get("conversation_id") != conv_id or peeked.get("slot") != slot:
            return {}
        pre_binding = _load_active_backstop_binding(slot, expected_conv_id=conv_id)
        if pre_binding is None:
            return {}
        pre_uuid, _pre_csid, pre_hsid = pre_binding
        if not pre_hsid:
            try:
                from _session_lookup import _has_matching_agy_pending_notice

                if not _has_matching_agy_pending_notice(conv_id, slot, pre_uuid):
                    return {}
            except Exception:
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
    binding = _load_active_backstop_binding(slot, expected_conv_id=conv_id)
    if binding is None:
        return {}
    live_uuid, _live_csid, _live_hsid = binding
    if live_uuid.lower() != notice_uuid.lower():
        return {}
    with _pending_notice_lock(notice_path.parent) as locked:
        if locked:
            _persist_legacy_agy_host_session_id_if_unique(
                notice_path.parent, slot, conv_id, live_uuid
            )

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
    mode.add_argument(
        "--session-start-guard",
        action="store_true",
        help="Exit 0 (and clear any pending notice) iff stdin is a non-subagent SessionStart payload.",
    )
    mode.add_argument(
        "--session-start-unbound-guard",
        action="store_true",
        help="Exit 0 iff stdin is a non-subagent SessionStart payload, without clearing pending notices.",
    )
    mode.add_argument(
        "--has-brain-mismatch",
        action="store_true",
        help="Exit 0 iff stdin carries a brain/<id> path mismatched with conversationId.",
    )
    parser.add_argument("--slot", default="", help="Sanitized slot identifier.")
    parser.add_argument(
        "--conversation-id", default="", help="Raw Antigravity conversationId."
    )
    parser.add_argument(
        "--expected-uuid",
        default="",
        help="Optional bound UUID verified by Stop before staging.",
    )
    parser.add_argument(
        "--stdin",
        action="store_true",
        help="Read the hook JSON payload from stdin to extract the raw conversationId.",
    )
    args = parser.parse_args(argv)

    if args.write_pending:
        stdin_text = sys.stdin.read() if args.stdin else None
        write_pending_notice(
            args.slot,
            conversation_id=args.conversation_id,
            raw_stdin=stdin_text,
            expected_uuid=args.expected_uuid,
        )
        return 0
    if args.clear_pending:
        stdin_text = sys.stdin.read() if args.stdin else None
        clear_pending_notice(
            args.slot,
            conversation_id=args.conversation_id,
            raw_stdin=stdin_text,
        )
        return 0
    if args.session_start_guard:
        stdin_text = sys.stdin.read() if args.stdin else ""
        return (
            0
            if session_start_allows_injection(slot=args.slot, raw_stdin=stdin_text)
            else 1
        )
    if args.session_start_unbound_guard:
        stdin_text = sys.stdin.read() if args.stdin else ""
        return (
            0
            if session_start_allows_injection(
                slot=args.slot, raw_stdin=stdin_text, clear_pending=False
            )
            else 1
        )
    if args.has_brain_mismatch:
        stdin_text = sys.stdin.read() if args.stdin else ""
        return 0 if has_brain_session_mismatch(stdin_text) else 1

    raw = sys.stdin.read()
    output = handle_pre_invocation(raw)
    sys.stdout.write(json.dumps(output, separators=(",", ":")) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
