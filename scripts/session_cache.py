#!/usr/bin/env python3
"""Transport-neutral local cache helper for UNITARES client adapters.

Stores lightweight continuity state in:

    .unitares/session-<slot>.json
    .unitares/last-milestone.json

The flat `.unitares/session.json` path exists only as a legacy/shared cache
surface. New session writes must be slot-scoped unless the caller explicitly
opts into the substrate-earned single-tenant escape hatch.

This helper is intentionally small and dependency-free so Claude hooks, Codex
commands, and other thin clients can share one cache format.

Session-cache schema versions
-----------------------------

* v1 (pre-S11): ``continuity_token`` was written by ``hooks/post-identity``
  and treated by ``hooks/session-start`` as a resume credential. Under the
 identity ontology (````), this
  performatively claimed cross-process-instance continuity without earning
  it. v1 caches may still exist on disk; the token field is treated as
  read-only legacy — downstream readers must not promote it back into a
  resume suggestion.
* v2 (post-S11): ``hooks/post-identity`` writes
  ``schema_version: 2`` and empties ``continuity_token``. The cache's UUID
  is surfaced by the next session's ``session-start`` hook as a
  ``parent_agent_id`` *lineage candidate* — a predecessor the fresh
  process-instance declares it inherits from, not an identity it resumes.

This helper itself is schema-agnostic (it marshals any JSON dict). The
schema contract lives at the hook layer; this docstring records it for
readers who grep for ``schema_version`` or ``continuity_token`` here.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import time
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterator

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _session_cache_io import (  # noqa: E402
    _CACHE_IGNORE,
    clear_session_cache,
    ensure_cache_dir_ignored as _ensure_cache_dir_ignored,
    peek_session_cache_snapshot,
    reserve_session_cache_snapshot,
    run_under_owner_clear_guard,
    update_session_cache,
)
from _session_lookup import _slot_filename
from _slot_from_stdin import (
    canonical_vendor_owner_id,
    normalize_stored_owner_id,
    slot_key_for_canonical_owner_id,
    slot_key_for_vendor_id,
)

CACHE_DIR = ".unitares"
CACHE_FILES = {
    "session": "session.json",
    "milestone": "last-milestone.json",
}
DEFAULT_MILESTONE_LOCK_TIMEOUT_S = 2.0
DEFAULT_MILESTONE_DELIVERY_CLAIM_TTL_S = 30.0
MIN_MILESTONE_DELIVERY_CLAIM_TTL_S = 30.0
DEFAULT_MILESTONE_SNAPSHOT_MAX_AGE_S = 900.0
DEFAULT_SESSION_SNAPSHOT_MAX_AGE_S = 900.0

# Mirrors the post-sanitization shape produced by `_slot_suffix`. Used by
# `_parse_session_filename` to reject filenames that bypassed the writer
# (a same-UID actor can drop arbitrary `session-*.json` directly on disk;
# the parsed slot is later reflected into agent context, where backticks
# or whitespace would break the surrounding markdown code-span).
_SLOT_PATTERN = re.compile(r"[A-Za-z0-9_-]{1,64}")
_UUID_PATTERN = re.compile(
    r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
)


def _workspace_path(raw: str | None) -> Path:
    base = raw or os.getcwd()
    return Path(base).expanduser().resolve()


def _slot_suffix(slot: str | None) -> str:
    """Safe-filename slot suffix. Matches onboard_helper/_session_lookup."""
    if not slot or not slot.strip():
        return ""
    return slot_key_for_vendor_id(slot, sanitize=True)


def _slot_matches_owner_hsid(slot_str: str, hsid_str: str) -> bool:
    if not slot_str or not hsid_str:
        return False
    norm_hsid = normalize_stored_owner_id(hsid_str)
    if not norm_hsid:
        return False
    return slot_str == slot_key_for_canonical_owner_id(norm_hsid, sanitize=True)


def _cache_path(kind: str, workspace: Path, slot: str | None = None) -> Path:
    try:
        filename = CACHE_FILES[kind]
    except KeyError as exc:
        raise ValueError(f"unknown cache kind: {kind}") from exc
    # Only the session cache is slot-scoped — milestone accumulator is
    # workspace-level (per the auto-checkin design).
    safe_slot = _slot_suffix(slot) if kind == "session" else ""
    if kind == "session" and slot is not None and slot != "" and not safe_slot:
        raise ValueError("invalid --slot identifier")
    if safe_slot:
        stem, _, ext = filename.rpartition(".")
        filename = f"{stem}-{safe_slot}.{ext}"
    return workspace / CACHE_DIR / filename


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return data if isinstance(data, dict) else {}


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    """Atomic write with mode 0600.

    Legacy v1 session caches may contain continuity tokens; v2 cache writes
    intentionally do not. A world-readable legacy cache (the default when using
    Path.write_text, which inherits umask 022) lets any same-UID process
    impersonate the cached identity against the governance API. Inlined rather
    than imported from unitares_sdk because this helper is intentionally
    dependency-free — shared by thin plugin clients that don't pull in the SDK.

    On any write/chmod/replace failure, the temp file is unlinked rather
    than left as a turd in the cache directory.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    _ensure_cache_dir_ignored(path.parent)
    data = (json.dumps(payload, indent=2, sort_keys=True) + "\n").encode("utf-8")
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
    try:
        try:
            os.write(fd, data)
            os.fchmod(fd, 0o600)
        finally:
            os.close(fd)
        os.replace(tmp, str(path))
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _bounded_lock_timeout_s(env_name: str, default: float) -> float:
    raw = os.environ.get(env_name, str(default))
    try:
        return min(4.0, max(0.05, float(raw)))
    except ValueError:
        return default


def _milestone_lock_timeout_s() -> float:
    return _bounded_lock_timeout_s(
        "UNITARES_MILESTONE_LOCK_TIMEOUT_S",
        DEFAULT_MILESTONE_LOCK_TIMEOUT_S,
    )


@contextmanager
def _cache_lock(
    path: Path,
    *,
    timeout_s: float,
    label: str,
) -> Iterator[None]:
    """Serialize read-modify-write cycles across client processes.

    The lock lives in a stable sidecar because ``_write_json`` atomically
    replaces the JSON inode. Locking the JSON file itself would let a second
    process lock the replacement while the first still holds the unlinked
    predecessor.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    _ensure_cache_dir_ignored(path.parent)
    lock_path = path.with_suffix(".lock")
    flags = os.O_CREAT | os.O_RDWR
    if hasattr(os, "O_BINARY"):
        flags |= os.O_BINARY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    fd = os.open(lock_path, flags, 0o600)
    acquired = False
    deadline = time.monotonic() + timeout_s
    try:
        if os.name == "nt":
            import msvcrt

            # msvcrt locks a byte range from the current offset. Keep one byte
            # in the sidecar so the same region exists for every process.
            if os.fstat(fd).st_size == 0:
                os.write(fd, b"\0")
            while not acquired:
                os.lseek(fd, 0, os.SEEK_SET)
                try:
                    msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                    acquired = True
                except OSError:
                    if time.monotonic() >= deadline:
                        raise TimeoutError(f"{label} lock timed out: {lock_path}")
                    time.sleep(min(0.005, max(0.0, deadline - time.monotonic())))
        else:
            import fcntl

            while not acquired:
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    acquired = True
                except BlockingIOError:
                    if time.monotonic() >= deadline:
                        raise TimeoutError(f"{label} lock timed out: {lock_path}")
                    time.sleep(min(0.005, max(0.0, deadline - time.monotonic())))
        yield
    finally:
        if acquired:
            if os.name == "nt":
                import msvcrt

                os.lseek(fd, 0, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
            else:
                import fcntl

                fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)


@contextmanager
def _milestone_lock(path: Path) -> Iterator[None]:
    with _cache_lock(
        path,
        timeout_s=_milestone_lock_timeout_s(),
        label="milestone",
    ):
        yield


def _load_payload(args: argparse.Namespace) -> dict[str, Any]:
    raw = args.json
    if raw is None and not sys.stdin.isatty():
        raw = sys.stdin.read()
    if raw is None:
        return {}
    raw = raw.strip()
    if not raw:
        return {}
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("payload must be a JSON object")
    return data


def cmd_path(args: argparse.Namespace) -> int:
    workspace = _workspace_path(args.workspace)
    if args.kind == "milestone":
        print(_milestone_path(workspace, getattr(args, "slot", None)))
    else:
        print(_cache_path(args.kind, workspace, getattr(args, "slot", None)))
    return 0


def cmd_get(args: argparse.Namespace) -> int:
    workspace = _workspace_path(args.workspace)
    if args.kind == "milestone":
        path = _milestone_path(workspace, getattr(args, "slot", None))
    else:
        path = _cache_path(args.kind, workspace, getattr(args, "slot", None))
    payload = _read_json(path)
    if args.key:
        value = payload.get(args.key)
        if value is None:
            return 0
        if isinstance(value, (dict, list)):
            print(json.dumps(value))
        else:
            print(value)
        return 0
    print(json.dumps(payload))
    return 0


_SESSION_IDENTITY_FIELDS = ("uuid", "client_session_id")


def cmd_set(args: argparse.Namespace) -> int:
    workspace = _workspace_path(args.workspace)
    slot = getattr(args, "slot", None)
    allow_shared = bool(getattr(args, "allow_shared", False))

    if args.kind == "session" and not slot and not allow_shared:
        # Slotless session writes produce flat `session.json`, the workspace-
        # shared "current owner" file every same-UID process can read. Hook
        # layer (PR #19) refuses to read it; helper now refuses to write it.
        # Convention-level: a determined caller can still write JSON directly
        # to the path (axiom #14). The earned defense lives in S1-A′ + S19.
        print(
            "session_cache.py: refusing slotless session write — pass --slot <id> "
            "(substrate-earned single-tenant: --allow-shared; convention-level — "
            "direct file writes still bypass)",
            file=sys.stderr,
        )
        return 2

    path = (
        _milestone_path(workspace, slot)
        if args.kind == "milestone"
        else _cache_path(args.kind, workspace, slot)
    )
    payload = _load_payload(args)
    if args.kind == "milestone":
        with _milestone_lock(path):
            if args.merge:
                existing = _read_json(path)
                existing.update(payload)
                payload = existing
            if args.stamp:
                payload["updated_at"] = datetime.now(timezone.utc).isoformat()
            _write_json(path, payload)
        if args.echo:
            print(json.dumps(payload))
        return 0

    result_code = 0
    expected_generation: int | None = None
    expected_authority_generation: int | None = None
    expected_peek_seq: int | None = None
    snapshot_path: Path | None = None
    snapshot_id = str(getattr(args, "snapshot_id", "") or "").strip()
    if snapshot_id:
        if not slot:
            print(
                "session_cache.py: --snapshot-id requires a slotted session write",
                file=sys.stderr,
            )
            return 2
        snapshot_path = _session_snapshot_path(workspace, snapshot_id)
        raw_env_val = os.environ.get("UNITARES_HOOK_RAW_SLOT", "").strip()
        raw_env_slot = canonical_vendor_owner_id(raw_env_val)
        if raw_env_slot and slot_key_for_canonical_owner_id(raw_env_slot) != _slot_suffix(slot):
            raw_env_slot = ""
        incoming_snap_hsid = (
            normalize_stored_owner_id(str(payload.get("host_session_id") or "").strip())
            or raw_env_slot
        )
        snap_lookup_slot = incoming_snap_hsid or _snap_slot_key(slot)
        snapshot = _read_session_snapshot_by_canonical_key(
            workspace, snapshot_id, snap_lookup_slot
        )
        snap_recorded_hsid = normalize_stored_owner_id(
            str(snapshot.get("host_session_id") or "").strip()
        )
        if (
            snapshot.get("schema_version") != 1
            or snapshot.get("event_id") != snapshot_id
            or snapshot.get("read_only") is True
            or _slot_suffix(str(snapshot.get("slot") or "")) != _slot_suffix(slot)
            or (
                incoming_snap_hsid
                and snap_recorded_hsid
                and incoming_snap_hsid != snap_recorded_hsid
            )
            or not isinstance(snapshot.get("generation"), int)
            or not isinstance(snapshot.get("authority_generation"), int)
        ):
            print(
                "session_cache.py: identity generation snapshot missing or invalid; "
                "session cache unchanged",
                file=sys.stderr,
            )
            return 3
        expected_generation = snapshot["generation"]
        expected_authority_generation = snapshot.get("authority_generation")
        raw_pseq = snapshot.get("peek_seq")
        if isinstance(raw_pseq, int) and (not isinstance(raw_pseq, bool)) and raw_pseq > 0:
            expected_peek_seq = raw_pseq

    was_unbound_slot = False
    preserve_activity_flag = bool(getattr(args, "preserve_activity", False))
    touch_activity_flag = bool(getattr(args, "touch_activity", False))
    safe_slot_for_act = _slot_suffix(slot) if slot else ""
    captured_prev_active: tuple[str, str, float | None] = ("", "", None)

    def update_session(existing: dict[str, Any]) -> dict[str, Any] | None:
        nonlocal payload, result_code, was_unbound_slot, captured_prev_active
        prev_uuid = str(existing.get("uuid") or "").strip()
        prev_csid = str(existing.get("client_session_id") or "").strip()
        prev_is_idle = False
        if prev_uuid and prev_csid and safe_slot_for_act:
            try:
                from binding_activity import (
                    is_idle as _prev_slot_is_idle,
                    last_active as _prev_last_active,
                )

                prev_home_p = _cache_path("session", Path.home(), slot)
                if preserve_activity_flag and prev_home_p.is_file():
                    captured_prev_active = (
                        prev_uuid,
                        prev_csid,
                        _prev_last_active(prev_home_p, safe_slot_for_act, prev_uuid, prev_csid),
                    )
                if existing.get("prior_process") is not True:
                    prev_is_idle = bool(
                        _prev_slot_is_idle(prev_home_p, safe_slot_for_act, prev_uuid, prev_csid)
                    )
            except Exception:
                prev_is_idle = False
        prev_inactive = bool(existing.get("prior_process") is True or prev_is_idle)
        was_unbound_slot = not prev_uuid or prev_inactive
        prev_bound_at = existing.get("bound_at")
        prev_hsid = str(existing.get("host_session_id") or "").strip()
        prev_slot = str(existing.get("slot") or "").strip()
        req_slot = (slot or "").strip()
        incoming_has_bound_at = "bound_at" in payload
        incoming_has_hsid = "host_session_id" in payload
        incoming_hsid = str(payload.get("host_session_id") or "").strip()
        new_u_probe = str(payload.get("uuid") or "").strip()
        new_c_probe = str(payload.get("client_session_id") or "").strip()
        changes_identity = bool(
            ("uuid" in payload and new_u_probe != prev_uuid)
            or ("client_session_id" in payload and new_c_probe != prev_csid)
            or (prev_inactive and payload.get("prior_process") is not True)
        )
        same_owner_sanitized_stamp = bool(
            args.merge
            and not incoming_has_hsid
            and prev_hsid
            and req_slot
            and _slot_matches_owner_hsid(req_slot, prev_hsid)
            and not changes_identity
        )
        raw_hook_val = os.environ.get("UNITARES_HOOK_RAW_SLOT", "").strip()
        raw_hook_owner = canonical_vendor_owner_id(raw_hook_val)
        if (
            raw_hook_owner
            and slot_key_for_canonical_owner_id(raw_hook_owner) != _slot_suffix(req_slot)
        ):
            raw_hook_owner = ""
        norm_incoming_hsid = normalize_stored_owner_id(incoming_hsid)
        eff_incoming_owner = (
            prev_hsid
            if same_owner_sanitized_stamp
            else norm_incoming_hsid
            or raw_hook_owner
            or (canonical_vendor_owner_id(req_slot) or req_slot)
        )
        same_identity_pre_sanitized_upgrade = bool(
            not changes_identity
            and prev_uuid
            and prev_csid
            and new_u_probe == prev_uuid
            and new_c_probe == prev_csid
            and _slot_matches_owner_hsid(prev_slot, incoming_hsid)
        )
        legacy_hsid_mismatch = False
        if (
            not prev_hsid
            and prev_slot
            and incoming_hsid
            and incoming_hsid != prev_slot
            and not same_identity_pre_sanitized_upgrade
        ):
            legacy_hsid_mismatch = True
            if prev_uuid:
                try:
                    from _session_lookup import _has_matching_agy_pending_notice

                    if _has_matching_agy_pending_notice(incoming_hsid, prev_slot, prev_uuid):
                        legacy_hsid_mismatch = False
                except Exception:
                    pass
        has_legacy_slot_collision = bool(
            not prev_hsid
            and prev_slot
            and (
                legacy_hsid_mismatch
                or (
                    not incoming_hsid
                    and req_slot
                    and prev_slot != req_slot
                    and not _slot_matches_owner_hsid(prev_slot, req_slot)
                    and _slot_filename(prev_slot) == _slot_filename(req_slot)
                    and (changes_identity or (args.merge and req_slot != _slot_suffix(prev_slot)))
                )
            )
        )
        has_owner_collision = bool(
            (prev_hsid and eff_incoming_owner and eff_incoming_owner != prev_hsid)
            or has_legacy_slot_collision
        )
        if has_owner_collision and not prev_inactive and prev_uuid and prev_csid:
            slot_is_idle = False
            check_slot = prev_slot or req_slot
            if check_slot:
                try:
                    from _session_lookup import resolve_proof_session_file
                    from binding_activity import is_idle

                    proof_p = resolve_proof_session_file(check_slot)
                    if proof_p is not None and is_idle(proof_p, check_slot, prev_uuid, prev_csid):
                        slot_is_idle = True
                except Exception:
                    slot_is_idle = False
            if not slot_is_idle:
                owner_label = prev_hsid or prev_slot
                op_label = "merge" if args.merge else "write"
                print(
                    f"session_cache.py: refusing {op_label} onto slot {slot!r} owned by active conversation {owner_label!r}",
                    file=sys.stderr,
                )
                result_code = 4
                return None
        if args.merge:
            if has_owner_collision:
                existing = {}
                prev_uuid = ""
                prev_csid = ""
                prev_bound_at = None
                prev_inactive = False
                prev_hsid = ""
                prev_slot = ""
            if (
                not incoming_has_hsid
                and prev_hsid
                and (not eff_incoming_owner)
                and (
                    new_u_probe
                    and new_u_probe != prev_uuid
                    or (new_c_probe and new_c_probe != prev_csid)
                )
            ):
                existing.pop("host_session_id", None)
            # Auto-migrate v1 legacy tokens during merge: a pre-existing
            # slot file from before S11/S20 may carry a real continuity_token
            # at rest. Without this strip, the token-rejection check below
            # would fire on every merge against such a cache and brick
            # callers like the post-edit auto-checkin stamp (errors swallowed
            # via `|| true`). The strip is one-way: we never re-introduce a
            # legacy token; we only let new writes (whose own continuity_token
            # is checked below) succeed. Stderr breadcrumb keeps the
            # migration legible per axiom #14.
            stale_token = existing.get("continuity_token")
            if isinstance(stale_token, str) and stale_token.strip():
                existing.pop("continuity_token", None)
                print(
                    f"session_cache.py: [V1_LEGACY_STRIP] dropped pre-existing "
                    f"continuity_token from {path} during merge",
                    file=sys.stderr,
                )
            existing.update(payload)
            payload = existing

        token = payload.get("continuity_token")
        # Literal empty string is the v2 hook erasure path (passes). Any
        # non-empty string is rejected — including whitespace-only values,
        # since `bool(" ")` is True in Python and downstream readers that
        # test `if continuity_token:` would treat it as a credential.
        if isinstance(token, str) and token:
            print(
                "session_cache.py: refusing session payload with non-empty "
                "continuity_token — v2 ontology stores lineage, not resume "
                "credentials (write empty string to erase, or omit the field; "
                "to recover a legacy slot file, run: clear session --slot <id>)",
                file=sys.stderr,
            )
            result_code = 2
            return None
        if not any(k in payload for k in _SESSION_IDENTITY_FIELDS):
            # A session cache with neither uuid nor client_session_id
            # is a stub: subsequent hooks read it, find no addressable identity,
            # and silently no-op. Refuse so the failure is visible (caller
            # ignores via `|| true`) instead of silently bricking the next
            # hook's identity lookup.
            print(
                "session_cache.py: refusing to write session cache without any identity field "
                f"(need at least one of {list(_SESSION_IDENTITY_FIELDS)})",
                file=sys.stderr,
            )
            result_code = 1
            return None

        if (
            not existing
            or not args.merge
            or has_owner_collision
            or payload.get("schema_version") == 2
        ) and payload.get("schema_version") in (None, 2):
            if req_slot:
                derived_slot = slot_key_for_vendor_id(req_slot, sanitize=False) or req_slot
                if not payload.get("slot") or payload.get("slot") == req_slot:
                    payload["slot"] = derived_slot
            payload.setdefault("schema_version", 2)
            if (
                not str(payload.get("host_session_id") or "").strip()
                and eff_incoming_owner
                and (
                    not args.merge
                    or not existing
                    or has_owner_collision
                    or bool(raw_hook_owner)
                    or changes_identity
                )
            ):
                payload["host_session_id"] = eff_incoming_owner
        if args.stamp:
            now_iso = datetime.now(timezone.utc).isoformat()
            payload["updated_at"] = now_iso
            new_uuid = str(payload.get("uuid") or "").strip()
            new_csid = str(payload.get("client_session_id") or "").strip()
            identity_changed = bool(
                new_uuid and new_uuid != prev_uuid or (new_csid and new_csid != prev_csid)
            )
            restored_from_inactive = bool(
                prev_inactive and payload.get("prior_process") is not True
            )
            if not incoming_has_bound_at:
                if identity_changed or restored_from_inactive:
                    payload["bound_at"] = now_iso
                elif isinstance(prev_bound_at, str) and prev_bound_at.strip():
                    payload["bound_at"] = prev_bound_at
        return payload

    def mirror_error(home_path: Path, exc: Exception) -> None:
        print(
            f"session_cache.py: home-mirror write failed ({exc!r}); "
            f"invalidated stale fallback at {home_path}",
            file=sys.stderr,
        )

    home_path = _cache_path("session", Path.home(), slot) if slot else None
    def _apply_activity_locked(committed_rec: dict[str, Any]) -> None:
        if not safe_slot_for_act or not (touch_activity_flag or preserve_activity_flag):
            return
        try:
            from binding_activity import touch as _locked_touch

            cu = str(committed_rec.get("uuid") or "").strip()
            cc = str(committed_rec.get("client_session_id") or "").strip()
            if not (cu and cc):
                return
            if touch_activity_flag and not preserve_activity_flag:
                if committed_rec.get("prior_process") is not True:
                    _locked_touch(safe_slot_for_act, cu, cc)
            elif preserve_activity_flag:
                pu, pc, pts = captured_prev_active
                if pts is not None and (cu, cc) == (pu, pc):
                    _locked_touch(safe_slot_for_act, cu, cc, at=pts)
        except Exception:
            pass

    try:
        authoritative, committed = update_session_cache(
            path,
            update_session,
            home_path=home_path,
            expected_generation=expected_generation,
            expected_authority_generation=expected_authority_generation,
            peek_seq=expected_peek_seq,
            on_mirror_error=mirror_error,
            on_committed_locked=_apply_activity_locked,
        )
    finally:
        if snapshot_path is not None:
            _discard_session_snapshot_file(
                snapshot_path,
                event_id=snapshot_id,
                generation=expected_generation,
                slot=slot,
                canonical_key=incoming_snap_hsid,
            )
    if result_code:
        return result_code
    if snapshot_id and not committed:
        print(
            "session_cache.py: identity generation changed while the tool call "
            "was in flight; stale response ignored",
            file=sys.stderr,
        )
        return 4
    if committed:
        payload = authoritative
        if (
            was_unbound_slot
            and slot
            and not preserve_activity_flag
            and authoritative.get("prior_process") is not True
        ):
            try:
                from _session_lookup import adopt_unbound_subagent_proofs
                from binding_activity import is_idle as _post_set_is_idle

                new_drv_u = str(authoritative.get("uuid") or "").strip()
                new_drv_c = str(authoritative.get("client_session_id") or "").strip()
                post_home_p = _cache_path("session", Path.home(), slot)
                still_idle = bool(
                    safe_slot_for_act
                    and new_drv_u
                    and new_drv_c
                    and _post_set_is_idle(post_home_p, safe_slot_for_act, new_drv_u, new_drv_c)
                )
                if not still_idle:
                    auth_hsid = str(authoritative.get("host_session_id") or "").strip()
                    adopt_unbound_subagent_proofs(
                        slot.strip(),
                        new_drv_u,
                        canonical_owner_id=auth_hsid or None,
                    )
            except Exception:
                pass

    if args.echo:
        print(json.dumps(payload))
    return 0


def cmd_clear(args: argparse.Namespace) -> int:
    workspace = _workspace_path(args.workspace)
    slot = getattr(args, "slot", None)
    path = _cache_path(args.kind, workspace, slot)

    if args.kind == "milestone":
        with _milestone_lock(path):
            path.unlink(missing_ok=True)
        return 0

    home_dir = Path.home()
    home_path = _cache_path("session", home_dir, slot) if slot else None
    raw_slot = slot.strip() if isinstance(slot, str) else ""
    safe_slot = _slot_suffix(raw_slot) if raw_slot else ""

    def _locked_owner_guard(locked_home: Path | None, locked_ws: Path) -> str | None:
        if not raw_slot or not safe_slot:
            return None
        auth_cand = (
            locked_home
            if locked_home is not None and locked_home.exists()
            else locked_ws
            if locked_ws.exists()
            else None
        )
        if auth_cand is None:
            return None
        rec = _read_json(auth_cand)
        rec_hsid = str(rec.get("host_session_id") or "").strip()
        rec_slot = str(rec.get("slot") or "").strip()
        if rec_hsid and _slot_matches_owner_hsid(safe_slot, rec_hsid):
            canon_raw = canonical_vendor_owner_id(raw_slot) or raw_slot
            if canon_raw != rec_hsid:
                return rec_hsid
            return None
        if rec_slot and _slot_suffix(rec_slot) == safe_slot and (rec_slot != raw_slot):
            return rec_slot
        return None

    sub_proofs_cleared = True
    outcomes_cleared = True

    def _clear_outcomes_cursors_locked() -> None:
        nonlocal outcomes_cleared
        if not (raw_slot and safe_slot):
            return
        cfg_outcomes = os.environ.get("UNITARES_TEST_OUTCOMES_DIR")
        if cfg_outcomes:
            outcomes_root = Path(cfg_outcomes).expanduser().resolve()
            if not os.path.lexists(outcomes_root):
                return
            if not os.path.isdir(outcomes_root):
                outcomes_cleared = False
                return
        else:
            raw_outcomes = home_dir / CACHE_DIR / "test-outcomes"
            if not os.path.lexists(raw_outcomes) or os.path.islink(raw_outcomes):
                return
            if not os.path.isdir(raw_outcomes):
                outcomes_cleared = False
                return
            outcomes_root = raw_outcomes
        try:
            from _slot_from_stdin import slot_key_for_vendor_id as _sk_vid

            cursor_keys = {k for k in (raw_slot, _sk_vid(raw_slot, sanitize=False)) if k}
            existing_pairs = []
            for host_tag in ("codex", "agy"):
                for ck_s in cursor_keys:
                    c_digest = hashlib.sha256(
                        f"{host_tag}:{ck_s}".encode("utf-8")
                    ).hexdigest()[:32]
                    c_path = outcomes_root / f"cursor-{c_digest}.json"
                    m_path = outcomes_root / f"cursor-{c_digest}.json.disabled"
                    if os.path.lexists(c_path) or os.path.lexists(m_path):
                        existing_pairs.append((ck_s, c_path, m_path))
            if existing_pairs:
                from test_outcomes import _disabled_sidecar_lock, _state_lock

                for ck_s, c_path, m_path in existing_pairs:
                    skipped_foreign = False
                    with _state_lock(c_path, timeout_s=2.5):
                        if ck_s != raw_slot and c_path.is_file():
                            rec_raw_sid = str(
                                _read_json(c_path).get("raw_session_id") or ""
                            ).strip()
                            if rec_raw_sid and rec_raw_sid != raw_slot:
                                skipped_foreign = True
                        if not skipped_foreign:
                            c_path.unlink(missing_ok=True)
                            with _disabled_sidecar_lock(m_path, timeout_s=2.5):
                                m_path.unlink(missing_ok=True)
                    if not skipped_foreign and (
                        os.path.lexists(c_path) or os.path.lexists(m_path)
                    ):
                        outcomes_cleared = False
        except Exception:
            outcomes_cleared = False

    def _clear_sub_proofs_locked() -> None:
        nonlocal sub_proofs_cleared
        if not (raw_slot and safe_slot):
            return
        try:
            from _session_lookup import clear_subagent_session_proofs

            sub_proofs_cleared = bool(clear_subagent_session_proofs(raw_slot, home=home_dir))
        except Exception:
            sub_proofs_cleared = False
        _clear_outcomes_cursors_locked()

    conflict_owner = clear_session_cache(
        path,
        home_path=home_path,
        owner_guard=_locked_owner_guard if raw_slot and safe_slot else None,
        on_cleared_locked=_clear_sub_proofs_locked if raw_slot and safe_slot else None,
    )
    agy_pretool_cleared = True
    if raw_slot and safe_slot and not conflict_owner:
        try:
            (home_dir / CACHE_DIR / f".agy-turn-mint-{safe_slot}.json").unlink(missing_ok=True)
        except OSError:
            pass
        try:
            (
                home_dir
                / CACHE_DIR
                / Path(_slot_filename(safe_slot)).with_suffix(".active").name
            ).unlink(missing_ok=True)
        except OSError:
            pass
        inj_digest = hashlib.sha256(raw_slot.encode("utf-8")).hexdigest()[:16]
        raw_safe64 = "".join((c if c.isalnum() or c in ("-", "_") else "_" for c in raw_slot))[:64]
        for agy_pfx in dict.fromkeys((p for p in (safe_slot, raw_safe64) if p)):
            try:
                (home_dir / CACHE_DIR / f".agy-turn-mint-{agy_pfx}-{inj_digest}.json").unlink(
                    missing_ok=True
                )
            except OSError:
                pass
            inj_path = (
                home_dir / CACHE_DIR / "agy-pretool-inject" / f"inj-{agy_pfx}-{inj_digest}.json"
            )
            if os.path.lexists(inj_path):
                try:
                    from stop_hook_event import (
                        _close_agy_pretool_lock_fd,
                        _open_agy_pretool_lock_fd,
                    )

                    inj_lfd = _open_agy_pretool_lock_fd(inj_path, timeout_s=0.5)
                    if inj_lfd is not None:
                        try:
                            inj_path.unlink(missing_ok=True)
                        finally:
                            _close_agy_pretool_lock_fd(inj_lfd)
                    else:
                        agy_pretool_cleared = False
                except Exception:
                    try:
                        inj_path.unlink(missing_ok=True)
                    except OSError:
                        agy_pretool_cleared = False
    if conflict_owner:
        safe_owner = "".join(
            (ch if 32 <= ord(ch) < 127 else "?" for ch in str(conflict_owner)[:128])
        )
        print(
            f"session_cache.py: refusing to clear session cache for slot '{raw_slot}': sanitized cache is owned by '{safe_owner}' (pass --slot '{safe_owner}')",
            file=sys.stderr,
        )
        return 1
    if not sub_proofs_cleared:
        print(
            f"session_cache.py: failed to clear subagent proof ledger for slot '{raw_slot}'",
            file=sys.stderr,
        )
        return 1
    if not outcomes_cleared:
        print(
            f"session_cache.py: failed to clear outcome cursor state for slot '{raw_slot}'",
            file=sys.stderr,
        )
        return 1
    if not agy_pretool_cleared:
        print(
            f"session_cache.py: failed to clear Antigravity pretool state for slot '{raw_slot}'",
            file=sys.stderr,
        )
        return 1
    return 0


def _parse_session_filename(name: str) -> str | None:
    """Recover the slot suffix from a session-*.json filename.

    Returns the slot string (the segment between ``session-`` and ``.json``),
    or ``None`` for the flat ``session.json`` (no slot) and for any name that
    does not match the pattern. Slot strings here are pre-sanitized (the
    writer ran them through ``_slot_suffix``) so callers receive the safe
    form already on disk — but a same-UID actor can write filenames
    directly, bypassing the writer, so the parsed slot is re-validated
    against ``_SLOT_PATTERN`` before being returned.
    """
    if not name.startswith("session-") or not name.endswith(".json"):
        return None
    raw = name[len("session-") : -len(".json")]
    if not raw or not _SLOT_PATTERN.fullmatch(raw):
        return None
    return raw


def list_session_slots(workspace: Path | str | None = None) -> list[dict[str, Any]]:
    """Return slot inventory for ``workspace``'s session cache, newest first.

    Pure read-only discovery returning ``{slot, parent_agent_id, updated_at, path}``
    entries. Deliberately omits ``client_session_id`` and ``continuity_token`` so
    listing workspace lineage hints never exposes a proof credential.
    """
    resolved_workspace = _workspace_path(os.fspath(workspace) if workspace is not None else None)
    cache_dir = resolved_workspace / CACHE_DIR
    entries: list[dict[str, Any]] = []
    if not cache_dir.is_symlink() and cache_dir.is_dir():
        for path in cache_dir.iterdir():
            if path.is_symlink() or not path.is_file():
                continue
            slot = _parse_session_filename(path.name)
            # path.name == "session.json" → slot is None (the flat fallback).
            # Surface legacy/--allow-shared files alongside slotted ones so
            # operators can see them; consumers decide whether to use them.
            if path.name != "session.json" and slot is None:
                continue
            data = _read_json(path)
            if not data:
                continue
            uuid = data.get("uuid") or data.get("agent_uuid")
            if not isinstance(uuid, str) or not _UUID_PATTERN.fullmatch(uuid):
                continue
            entries.append({
                "slot": slot,
                "parent_agent_id": uuid,
                "updated_at": data.get("updated_at"),
                "path": str(path),
            })
    # Sort by parsed UTC datetime, not raw ISO string. Mixed-offset
    # timestamps (e.g., +05:30 vs +00:00) sort incorrectly by string
    # comparison even though Python's `fromisoformat` normalizes them.
    # Entries that fail to parse or claim timestamps far in the future
    # fall back to _MIN_UTC under reverse=True so they don't displace real entries.
    _MIN_UTC = datetime.min.replace(tzinfo=timezone.utc)
    future_ceiling = datetime.now(timezone.utc) + timedelta(minutes=5)

    def _sort_ts(entry: dict[str, Any]) -> datetime:
        raw = entry.get("updated_at")
        if not isinstance(raw, str) or not raw:
            return _MIN_UTC
        try:
            parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        except Exception:
            return _MIN_UTC
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        else:
            parsed = parsed.astimezone(timezone.utc)
        if parsed > future_ceiling:
            return _MIN_UTC
        return parsed

    entries.sort(key=_sort_ts, reverse=True)
    return entries


def cmd_list(args: argparse.Namespace) -> int:
    """List slot inventory for the session cache, newest first.

    Emits a JSON array of ``{slot, parent_agent_id, updated_at, path}`` objects.
    The inventory deliberately omits ``client_session_id``: listing workspace
    lineage hints must never produce a proof value another slot can adopt.
    Field names are otherwise the v2
    declared-lineage parameters of ``onboard()`` so consumers naturally
    flow into ``onboard(force_new=true, parent_agent_id=entry["parent_agent_id"])``
    — declared lineage, not resume. The scan-newest fallback (S20 §2b) is
    a *lineage candidate surface*, never a resume credential.

    Entries without a shape-valid UUID are filtered: they have no actionable
    lineage hint and would silently mis-rank the scan-newest pick if sorted to
    the top by ``updated_at``. The UUID check is also a trust boundary: cache
    files live in the workspace, and their values may later be reflected into
    host-provided developer context. Malformed JSON is skipped silently — this
    is a discovery surface, not a validator.
    """
    print(json.dumps(list_session_slots(args.workspace)))
    return 0


# Per-workspace cap on how many distinct file paths we remember in the
# milestone accumulator. The accumulator exists so auto-checkin can report a
# concrete file list; beyond ~20 entries the summary becomes noise and the
# cache starts growing unbounded in long-running sessions.
MILESTONE_FILE_CAP = 20


def _milestone_scope(workspace: Path, slot: str) -> str:
    workspace_digest = hashlib.sha256(str(workspace).encode("utf-8")).hexdigest()[:16]
    slot_digest = hashlib.sha256(slot.encode("utf-8")).hexdigest()[:16]
    return f"{workspace_digest}-{slot_digest}"


def _milestone_path(workspace: Path, slot: str | None = None) -> Path:
    safe_slot = _slot_suffix(slot)
    if slot is not None and slot != "" and not safe_slot:
        raise ValueError("invalid --slot identifier")
    if not safe_slot:
        return _cache_path("milestone", workspace)
    return Path.home() / CACHE_DIR / f"milestone-{_milestone_scope(workspace, safe_slot)}.json"


def _milestone_snapshot_directory(workspace: Path, slot: str | None = None) -> Path:
    if _slot_suffix(slot):
        return Path.home() / CACHE_DIR / "milestone-snapshots"
    return workspace / CACHE_DIR / "milestone-snapshots"


def _milestone_snapshot_path(
    workspace: Path,
    event_id: str,
    slot: str | None = None,
) -> Path:
    digest = hashlib.sha256(event_id.encode("utf-8")).hexdigest()[:24]
    safe_slot = _slot_suffix(slot)
    if safe_slot:
        digest = f"{_milestone_scope(workspace, safe_slot)}-{digest}"
    return _milestone_snapshot_directory(workspace, slot) / f"{digest}.json"


def _session_snapshot_path(workspace: Path, event_id: str) -> Path:
    del workspace
    digest = hashlib.sha256(event_id.encode("utf-8")).hexdigest()[:24]
    return Path.home() / CACHE_DIR / "session-snapshots" / f"{digest}.json"


def _milestone_delivery_claim_path(
    workspace: Path,
    slot: str | None = None,
) -> Path:
    safe_slot = _slot_suffix(slot)
    if not safe_slot:
        return workspace / CACHE_DIR / "milestone-delivery-claim.json"
    return Path.home() / CACHE_DIR / (
        f"milestone-delivery-{_milestone_scope(workspace, safe_slot)}.json"
    )


def _snapshot_created_epoch(path: Path, payload: dict[str, Any]) -> float:
    raw = payload.get("created_at")
    if isinstance(raw, str) and raw:
        try:
            created = datetime.fromisoformat(raw.replace("Z", "+00:00"))
            if created.tzinfo is None:
                created = created.replace(tzinfo=timezone.utc)
            return created.timestamp()
        except (ValueError, OverflowError):
            pass
    try:
        return path.stat().st_mtime
    except OSError:
        return 0.0


def _prune_session_snapshots(
    workspace: Path,
    *,
    now: float | None = None,
) -> int:
    del workspace
    directory = Path.home() / CACHE_DIR / "session-snapshots"
    if not directory.is_dir():
        return 0
    cutoff = (time.time() if now is None else now) - DEFAULT_SESSION_SNAPSHOT_MAX_AGE_S
    removed = 0
    for path in directory.glob("*.json"):
        if _snapshot_created_epoch(path, _read_json(path)) >= cutoff:
            continue
        path.unlink(missing_ok=True)
        removed += 1
    return removed


def _snap_slot_key(raw_slot: str | None) -> str:
    clean = (raw_slot or "").strip()
    return canonical_vendor_owner_id(clean) or _slot_suffix(clean)


def _stored_snap_slot_key(stored_key: str | None) -> str:
    clean = (stored_key or "").strip()
    return normalize_stored_owner_id(clean) or _slot_suffix(clean)


def _session_snapshot_lock_target(path: Path) -> Path:
    return path.parent.parent / ".session-snapshots"


def _extract_snapshot_by_slot(doc: dict[str, Any], event_id: str) -> dict[str, dict[str, Any]]:
    if doc.get("event_id") != event_id:
        return {}
    raw_map = doc.get("by_slot")
    if isinstance(raw_map, dict):
        return {
            _stored_snap_slot_key(str(k)): dict(v)
            for k, v in raw_map.items()
            if _stored_snap_slot_key(str(k))
            and isinstance(v, dict)
            and v.get("event_id") == event_id
        }
    top_hsid = str(doc.get("host_session_id") or "").strip()
    top_key = (
        _stored_snap_slot_key(top_hsid)
        if top_hsid
        else _snap_slot_key(str(doc.get("slot") or ""))
    )
    return {top_key: {k: v for k, v in doc.items() if k != "by_slot"}} if top_key else {}


def _resolve_snapshot_slot_key(by_slot: dict[str, dict[str, Any]], slot: str) -> str | None:
    key = _snap_slot_key(slot)
    return key if (key and key in by_slot) else None


def _write_session_snapshot(
    workspace: Path, event_id: str, slot: str, snapshot: dict[str, Any]
) -> None:
    path = _session_snapshot_path(workspace, event_id)
    slot_key = _snap_slot_key(slot)
    with _cache_lock(
        _session_snapshot_lock_target(path),
        timeout_s=_milestone_lock_timeout_s(),
        label="session snapshot",
    ):
        by_slot = _extract_snapshot_by_slot(_read_json(path), event_id)
        clean = {k: v for k, v in snapshot.items() if k != "by_slot"}
        clean["host_session_id"] = slot_key
        by_slot[slot_key] = clean
        _write_json(path, {**clean, "by_slot": by_slot})


def _read_session_snapshot_by_canonical_key(
    workspace: Path, event_id: str, canonical_key: str | None = None
) -> dict[str, Any]:
    doc = _read_json(_session_snapshot_path(workspace, event_id))
    if doc.get("event_id") != event_id:
        return {}
    if canonical_key:
        by_slot = _extract_snapshot_by_slot(doc, event_id)
        hit = _stored_snap_slot_key(canonical_key)
        return dict(by_slot[hit]) if (hit and hit in by_slot) else {}
    return {k: v for k, v in doc.items() if k != "by_slot"}


def _read_session_snapshot(
    workspace: Path, event_id: str, slot: str | None = None
) -> dict[str, Any]:
    doc = _read_json(_session_snapshot_path(workspace, event_id))
    if doc.get("event_id") != event_id:
        return {}
    if slot:
        by_slot = _extract_snapshot_by_slot(doc, event_id)
        hit = _resolve_snapshot_slot_key(by_slot, slot)
        return dict(by_slot[hit]) if hit else {}
    return {k: v for k, v in doc.items() if k != "by_slot"}
def _discard_session_snapshot_file(
    path: Path,
    *,
    event_id: str,
    generation: int | None = None,
    slot: str | None = None,
    canonical_key: str | None = None,
) -> bool:
    if not path.parent.is_dir():
        return False
    with _cache_lock(
        _session_snapshot_lock_target(path),
        timeout_s=_milestone_lock_timeout_s(),
        label="session snapshot",
    ):
        doc = _read_json(path)
        if doc.get("event_id") != event_id:
            return False
        by_slot = _extract_snapshot_by_slot(doc, event_id)
        if canonical_key or slot:
            cand_k = _stored_snap_slot_key(canonical_key) if canonical_key else ""
            hit = (
                cand_k
                if (cand_k and cand_k in by_slot)
                else (_resolve_snapshot_slot_key(by_slot, slot) if slot else None)
            )
            entry = by_slot.get(hit) if hit else None
            if (
                not entry
                or not hit
                or (generation is not None and entry.get("generation") != generation)
            ):
                return False
            del by_slot[hit]
            if by_slot:
                rem_top = max(by_slot.values(), key=lambda v: _snapshot_created_epoch(path, v))
                _write_json(path, {**rem_top, "by_slot": by_slot})
                return True
            path.unlink(missing_ok=True)
            return True
        if len(by_slot) > 1:
            return False
        check_entry = next(iter(by_slot.values()), doc)
        if generation is not None and check_entry.get("generation") != generation:
            return False
        path.unlink(missing_ok=True)
        return True


def consume_snapshot_and_record_subagent_proof(
    workspace: Path | str | None,
    raw_slot: str | None,
    snapshot_id: str | None,
    client_session_id: str,
    agent_uuid: str,
    *,
    kind: str = "child",
) -> bool:
    snap_id = str(snapshot_id or "").strip()
    clean_raw_slot = str(raw_slot or "").strip()
    safe_slot = _slot_suffix(clean_raw_slot)
    raw_key = _snap_slot_key(clean_raw_slot)
    csid_clean = str(client_session_id or "").strip()
    uuid_clean = str(agent_uuid or "").strip()
    if not snap_id or not clean_raw_slot or (not safe_slot):
        return False
    ws_path = _workspace_path(os.fspath(workspace) if workspace is not None else None)
    snapshot_path = _session_snapshot_path(ws_path, snap_id)
    snapshot = _read_session_snapshot_by_canonical_key(ws_path, snap_id, raw_key)
    rec_hsid = _stored_snap_slot_key(str(snapshot.get("host_session_id") or ""))
    slot_matched = bool(
        snapshot.get("schema_version") == 1
        and snapshot.get("event_id") == snap_id
        and _slot_suffix(str(snapshot.get("slot") or "")) == safe_slot
        and (not rec_hsid or rec_hsid == raw_key)
    )
    if not slot_matched:
        return False
    try:
        if (
            (not isinstance(snapshot.get('clear_generation'), int))
            or isinstance(snapshot.get('clear_generation'), bool)
            or (not isinstance(snapshot.get('mirror_clear_generation'), int))
            or isinstance(snapshot.get('mirror_clear_generation'), bool)
            or (not csid_clean)
            or (not uuid_clean)
        ):
            return False
        exp_owner = str(snapshot.get("owner_uuid") or "").strip()
        path = _cache_path("session", ws_path, safe_slot)
        home_path = _cache_path("session", Path.home(), safe_slot)

        def _commit_proof(current: dict[str, Any]) -> bool:
            cur_u = str(current.get("uuid") or "").strip()
            cur_c = str(current.get('client_session_id') or "").strip()
            cur_idle = False
            if cur_u and cur_c and current.get('prior_process') is not True:
                try:
                    from binding_activity import is_idle as _prf_is_idle

                    cur_idle = bool(_prf_is_idle(home_path, safe_slot, cur_u, cur_c))
                except Exception:
                    cur_idle = False
            is_inact = bool(current.get('prior_process') is True or cur_idle)
            drv_c = "" if is_inact else cur_c
            drv_u = "" if is_inact else cur_u
            if (cur_c and csid_clean == cur_c) or (cur_u and uuid_clean == cur_u):
                return False
            from _session_lookup import record_subagent_session_proof

            return bool(
                record_subagent_session_proof(
                    clean_raw_slot, csid_clean, uuid_clean, kind=kind, owner_uuid=drv_u
                )
            )

        return run_under_owner_clear_guard(
            path,
            home_path=home_path,
            expected_clear_generation=snapshot['clear_generation'],
            expected_mirror_clear_generation=snapshot['mirror_clear_generation'],
            expected_owner_uuid=exp_owner,
            action=_commit_proof,
        )
    finally:
        _discard_session_snapshot_file(
            snapshot_path, event_id=snap_id, canonical_key=raw_key
        )
def cmd_snapshot_session(args: argparse.Namespace) -> int:
    """Capture a cache generation before an identity MCP call starts."""
    raw_slot_arg = args.slot.strip()
    slot = _slot_suffix(raw_slot_arg)
    if not slot:
        raise ValueError("snapshot-session requires a non-empty --slot")
    snap_key = _snap_slot_key(raw_slot_arg)
    workspace = _workspace_path(args.workspace)
    path = _cache_path("session", workspace, slot)
    home_path = _cache_path("session", Path.home(), slot)
    peek_seq: int | None = None
    if getattr(args, "read_only", False):
        current, generation, authority_generation, clear_gen, mirror_clear_gen = (
            peek_session_cache_snapshot(path, home_path=home_path)
        )
    elif getattr(args, "peek", False):
        current, generation, authority_generation, clear_gen, mirror_clear_gen, peek_seq = (
            peek_session_cache_snapshot(path, home_path=home_path, reserve_peek=True)
        )
    else:
        current, generation, authority_generation, clear_gen, mirror_clear_gen = (
            reserve_session_cache_snapshot(path, home_path=home_path, include_clear_counters=True)
        )
    owner_uuid = (
        str(current.get("uuid") or "").strip() if current.get('prior_process') is not True else ""
    )
    _prune_session_snapshots(workspace)
    snapshot = {
        "schema_version": 1,
        "event_id": args.event_id,
        "slot": slot,
        'host_session_id': snap_key,
        "read_only": bool(getattr(args, "read_only", False)),
        "generation": generation,
        "authority_generation": authority_generation,
        'clear_generation': clear_gen,
        'mirror_clear_generation': mirror_clear_gen,
        "owner_uuid": owner_uuid,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    if peek_seq is not None:
        snapshot["peek_seq"] = peek_seq
    _write_session_snapshot(workspace, args.event_id, raw_slot_arg, snapshot)
    if args.echo:
        print(json.dumps(snapshot))
    return 0


def cmd_discard_session_snapshot(args: argparse.Namespace) -> int:
    """Discard an identity-call snapshot after a non-cacheable response."""
    workspace = _workspace_path(args.workspace)
    slot_arg = getattr(args, "slot", None) or None
    snap_path = _session_snapshot_path(workspace, args.event_id)
    discarded = _discard_session_snapshot_file(
        snap_path,
        event_id=args.event_id,
        slot=slot_arg,
    )
    if not discarded and not slot_arg:
        doc = _read_json(snap_path)
        if len(_extract_snapshot_by_slot(doc, args.event_id)) > 1:
            print(
                f"session_cache.py: refusing slotless discard-session-snapshot for event_id "
                f"{args.event_id!r} shared across multiple slots; pass --slot",
                file=sys.stderr,
            )
            return 1
    return 0


def _prune_milestone_snapshots(
    workspace: Path,
    *,
    slot: str | None = None,
    now: float | None = None,
) -> int:
    """Remove stale tool snapshots without touching another live session."""
    directory = _milestone_snapshot_directory(workspace, slot)
    if not directory.is_dir():
        return 0
    cutoff = (time.time() if now is None else now) - DEFAULT_MILESTONE_SNAPSHOT_MAX_AGE_S
    removed = 0
    for path in directory.glob("*.json"):
        if _snapshot_created_epoch(path, _read_json(path)) >= cutoff:
            continue
        path.unlink(missing_ok=True)
        removed += 1
    return removed


def cmd_claim_milestone_delivery(args: argparse.Namespace) -> int:
    """Claim the single in-flight auto-checkin delivery slot for a workspace."""
    workspace = _workspace_path(args.workspace)
    slot = getattr(args, "slot", None)
    milestone_path = _milestone_path(workspace, slot)
    claim_path = _milestone_delivery_claim_path(workspace, slot)
    now = time.time()
    # checkin.py's edit delivery can use its full 20-second HTTP timeout. Keep
    # the claim alive beyond that transport budget so a slow accepted response
    # cannot overlap a replacement claimant.
    ttl = min(120.0, max(MIN_MILESTONE_DELIVERY_CLAIM_TTL_S, float(args.ttl)))

    with _milestone_lock(milestone_path):
        existing = _read_json(claim_path)
        try:
            expires_at = float(existing.get("expires_at") or 0)
        except (TypeError, ValueError):
            expires_at = 0
        existing_owner = existing.get("owner")
        active = isinstance(existing_owner, str) and bool(existing_owner) and expires_at > now

        if active and existing_owner != args.owner:
            result = {
                "claimed": False,
                "owner": args.owner,
                "held_revision": existing.get("revision"),
                "expires_at": expires_at,
            }
        else:
            result = {
                "schema_version": 1,
                "claimed": True,
                "owner": args.owner,
                "revision": args.revision,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "expires_at": now + ttl,
            }
            _write_json(claim_path, result)

    if args.echo:
        print(json.dumps(result))
    return 0


def cmd_release_milestone_delivery(args: argparse.Namespace) -> int:
    """Release an auto-checkin delivery claim only when its owner matches."""
    workspace = _workspace_path(args.workspace)
    slot = getattr(args, "slot", None)
    milestone_path = _milestone_path(workspace, slot)
    claim_path = _milestone_delivery_claim_path(workspace, slot)

    with _milestone_lock(milestone_path):
        existing = _read_json(claim_path)
        released = existing.get("owner") == args.owner
        if released:
            claim_path.unlink(missing_ok=True)

    if args.echo:
        print(json.dumps({"released": released}))
    return 0


def cmd_snapshot_milestone(args: argparse.Namespace) -> int:
    """Capture the pre-tool revision a later PostToolUse may acknowledge."""
    if not args.slot.strip():
        raise ValueError("snapshot-milestone requires a non-empty --slot")
    workspace = _workspace_path(args.workspace)
    milestone_path = _milestone_path(workspace, args.slot)
    snapshot_path = _milestone_snapshot_path(
        workspace,
        args.event_id,
        getattr(args, "slot", None),
    )
    with _milestone_lock(milestone_path):
        _prune_milestone_snapshots(workspace, slot=args.slot)
        existing = _read_json(milestone_path)
        snapshot = {
            "schema_version": 1,
            "event_id": args.event_id,
            "slot": args.slot,
            "revision": int(existing.get("revision") or 0),
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        _write_json(snapshot_path, snapshot)
    if args.echo:
        print(json.dumps(snapshot))
    return 0


def cmd_discard_milestone_snapshot(args: argparse.Namespace) -> int:
    """Discard a tool-scoped snapshot without acknowledging its edits."""
    workspace = _workspace_path(args.workspace)
    snapshot_path = _milestone_snapshot_path(workspace, args.event_id, args.slot)
    snapshot = _read_json(snapshot_path)
    if snapshot.get("event_id") == args.event_id:
        snapshot_path.unlink(missing_ok=True)
    return 0


def discard_milestone_snapshots(workspace: str | None, slot: str) -> int:
    """Discard snapshots for this workspace and host session slot."""
    root = _workspace_path(workspace)
    milestone_path = _milestone_path(root, slot)
    directory = _milestone_snapshot_directory(root, slot)
    removed = 0
    with _milestone_lock(milestone_path):
        if directory.is_dir():
            # Slotted snapshots share a HOME directory. Match the same
            # workspace and slot as the lock before examining their contents.
            safe_slot = _slot_suffix(slot)
            pattern = f"{_milestone_scope(root, safe_slot)}-*.json" if safe_slot else "*.json"
            for path in directory.glob(pattern):
                if _read_json(path).get("slot") != slot:
                    continue
                path.unlink(missing_ok=True)
                removed += 1
        _prune_milestone_snapshots(root, slot=slot)
    return removed


def cmd_discard_milestone_snapshots(args: argparse.Namespace) -> int:
    removed = discard_milestone_snapshots(args.workspace, args.slot)
    if args.echo:
        print(json.dumps({"removed": removed}))
    return 0


def cmd_bump_edit(args: argparse.Namespace) -> int:
    """Append an edit event to the milestone accumulator.

    Increments edit_count once, merges all event paths into files_touched (capped),
    stamps first_edit_ts on the first bump since reset, and always refreshes
    last_edit_ts + updated_at. Backwards-compatible keys (event, file_path,
    timestamp) are preserved so existing readers keep working.
    """
    workspace = _workspace_path(args.workspace)
    path = _milestone_path(workspace, getattr(args, "slot", None))
    with _milestone_lock(path):
        existing = _read_json(path)

        now_epoch = int(datetime.now(timezone.utc).timestamp())
        now_iso = datetime.now(timezone.utc).isoformat()

        existing["revision"] = int(existing.get("revision") or 0) + 1
        existing["edit_count"] = int(existing.get("edit_count") or 0) + 1
        if not existing.get("first_edit_ts"):
            existing["first_edit_ts"] = now_epoch
        existing["last_edit_ts"] = now_epoch
        existing["updated_at"] = now_iso

        files = existing.get("files_touched")
        if not isinstance(files, list):
            files = []
        raw_paths = args.file_path or []
        if isinstance(raw_paths, str):
            raw_paths = [raw_paths]
        if args.file_paths_json:
            decoded = json.loads(args.file_paths_json)
            if not isinstance(decoded, list) or not all(isinstance(item, str) for item in decoded):
                raise ValueError("--file-paths-json must be a JSON array of strings")
            raw_paths.extend(decoded)
        event_paths = list(dict.fromkeys(path.strip() for path in raw_paths if path.strip()))
        for file_path in event_paths:
            if file_path not in files:
                files.append(file_path)
        if len(files) > MILESTONE_FILE_CAP:
            files = files[-MILESTONE_FILE_CAP:]
        existing["files_touched"] = files

        # Legacy shape — keep for readers that predate the accumulator.
        existing.setdefault("event", "edit")
        if event_paths:
            existing["file_path"] = event_paths[-1]
        existing["timestamp"] = now_epoch

        _write_json(path, existing)
    if args.echo:
        print(json.dumps(existing))
    return 0


def cmd_reset_milestone(args: argparse.Namespace) -> int:
    """Reset edits acknowledged by a check-in unless a newer bump landed."""
    workspace = _workspace_path(args.workspace)
    slot = getattr(args, "slot", None)
    path = _milestone_path(workspace, slot)
    with _milestone_lock(path):
        existing = _read_json(path)
        expected_revision = getattr(args, "expected_revision", None)
        snapshot_id = getattr(args, "snapshot_id", None)
        if snapshot_id:
            snapshot_path = _milestone_snapshot_path(
                workspace,
                snapshot_id,
                slot,
            )
            snapshot = _read_json(snapshot_path)
            snapshot_path.unlink(missing_ok=True)
            if snapshot.get("event_id") == snapshot_id and isinstance(
                snapshot.get("revision"), int
            ):
                expected_revision = snapshot["revision"]
            else:
                if args.echo:
                    output = dict(existing)
                    output["reset_skipped"] = True
                    output["reset_skip_reason"] = "snapshot_missing"
                    print(json.dumps(output))
                return 0
        current_revision = int(existing.get("revision") or 0)
        if expected_revision is not None and current_revision != expected_revision:
            if args.echo:
                output = dict(existing)
                output["reset_skipped"] = True
                print(json.dumps(output))
            return 0
        existing["revision"] = current_revision + 1
        existing["edit_count"] = 0
        existing["files_touched"] = []
        existing["first_edit_ts"] = None
        existing["last_edit_ts"] = None
        existing["updated_at"] = datetime.now(timezone.utc).isoformat()
        _write_json(path, existing)
    if args.echo:
        print(json.dumps(existing))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_path = sub.add_parser("path", help="Print the absolute cache path")
    p_path.add_argument("kind", choices=sorted(CACHE_FILES))
    p_path.add_argument("--workspace")
    p_path.add_argument("--slot", help="Claude Code session_id for slotted cache")
    p_path.set_defaults(func=cmd_path)

    p_get = sub.add_parser("get", help="Read cached JSON")
    p_get.add_argument("kind", choices=sorted(CACHE_FILES))
    p_get.add_argument("--workspace")
    p_get.add_argument("--slot", help="Claude Code session_id for slotted cache")
    p_get.add_argument("--key")
    p_get.set_defaults(func=cmd_get)

    p_set = sub.add_parser("set", help="Write cached JSON")
    p_set.add_argument("kind", choices=sorted(CACHE_FILES))
    p_set.add_argument("--workspace")
    p_set.add_argument("--slot", help="Claude Code session_id for slotted cache")
    p_set.add_argument(
        "--allow-shared",
        action="store_true",
        help=(
            "Permit slotless session writes for substrate-earned single-tenant "
            "deployments (e.g., an embodied agent on dedicated hardware). "
            "Operator-asserted — no runtime substrate-claim attestation here; "
            "the principled gate lives with S19 substrate attestation (see §6)."
        ),
    )
    p_set.add_argument("--json")
    p_set.add_argument("--merge", action="store_true")
    p_set.add_argument("--stamp", action="store_true")
    p_set.add_argument(
        "--snapshot-id",
        default="",
        help="Commit a session write only if this pre-tool generation still matches.",
    )
    p_set.add_argument(
        "--touch-activity",
        action="store_true",
        help="Atomically refresh `.active` under the session cache lock on commit.",
    )
    p_set.add_argument(
        "--preserve-activity",
        action="store_true",
        help="Atomically preserve pre-write activity timestamp under lock on commit.",
    )
    p_set.add_argument("--echo", action="store_true")
    p_set.set_defaults(func=cmd_set)

    p_clear = sub.add_parser("clear", help="Delete a cache file")
    p_clear.add_argument("kind", choices=sorted(CACHE_FILES))
    p_clear.add_argument("--workspace")
    p_clear.add_argument("--slot", help="Claude Code session_id for slotted cache")
    p_clear.set_defaults(func=cmd_clear)

    p_list = sub.add_parser(
        "list",
        help="List session slot inventory (newest first) as JSON",
    )
    p_list.add_argument("--workspace")
    p_list.set_defaults(func=cmd_list)

    p_snapshot_session = sub.add_parser(
        "snapshot-session",
        help="Capture the current session generation before an identity tool call",
    )
    p_snapshot_session.add_argument("--workspace")
    p_snapshot_session.add_argument("--event-id", required=True)
    p_snapshot_session.add_argument("--slot", required=True)
    p_snapshot_session.add_argument("--read-only", action="store_true")
    p_snapshot_session.add_argument("--peek", action="store_true")
    p_snapshot_session.add_argument("--echo", action="store_true")
    p_snapshot_session.set_defaults(func=cmd_snapshot_session)

    p_discard_session_snapshot = sub.add_parser(
        "discard-session-snapshot",
        help="Discard one identity-call generation snapshot",
    )
    p_discard_session_snapshot.add_argument("--workspace")
    p_discard_session_snapshot.add_argument("--slot", default="")
    p_discard_session_snapshot.add_argument("--event-id", required=True)
    p_discard_session_snapshot.set_defaults(func=cmd_discard_session_snapshot)

    p_bump = sub.add_parser(
        "bump-edit",
        help="Append an edit event to the milestone accumulator",
    )
    p_bump.add_argument("--workspace")
    p_bump.add_argument("--slot")
    p_bump.add_argument("--file-path", action="append", default=[])
    p_bump.add_argument("--file-paths-json", default="")
    p_bump.add_argument("--echo", action="store_true")
    p_bump.set_defaults(func=cmd_bump_edit)

    p_claim_delivery = sub.add_parser(
        "claim-milestone-delivery",
        help="Claim the workspace auto-checkin delivery slot",
    )
    p_claim_delivery.add_argument("--workspace")
    p_claim_delivery.add_argument("--slot")
    p_claim_delivery.add_argument("--revision", type=int, required=True)
    p_claim_delivery.add_argument("--owner", required=True)
    p_claim_delivery.add_argument(
        "--ttl",
        type=float,
        default=DEFAULT_MILESTONE_DELIVERY_CLAIM_TTL_S,
    )
    p_claim_delivery.add_argument("--echo", action="store_true")
    p_claim_delivery.set_defaults(func=cmd_claim_milestone_delivery)

    p_release_delivery = sub.add_parser(
        "release-milestone-delivery",
        help="Release the matching workspace auto-checkin delivery claim",
    )
    p_release_delivery.add_argument("--workspace")
    p_release_delivery.add_argument("--slot")
    p_release_delivery.add_argument("--owner", required=True)
    p_release_delivery.add_argument("--echo", action="store_true")
    p_release_delivery.set_defaults(func=cmd_release_milestone_delivery)

    p_snapshot = sub.add_parser(
        "snapshot-milestone",
        help="Capture the current revision before a check-in tool call",
    )
    p_snapshot.add_argument("--workspace")
    p_snapshot.add_argument("--event-id", required=True)
    p_snapshot.add_argument("--slot", required=True)
    p_snapshot.add_argument("--echo", action="store_true")
    p_snapshot.set_defaults(func=cmd_snapshot_milestone)

    p_discard_snapshot = sub.add_parser(
        "discard-milestone-snapshot",
        help="Discard a failed check-in's revision snapshot without resetting edits",
    )
    p_discard_snapshot.add_argument("--workspace")
    p_discard_snapshot.add_argument("--slot")
    p_discard_snapshot.add_argument("--event-id", required=True)
    p_discard_snapshot.set_defaults(func=cmd_discard_milestone_snapshot)

    p_discard_snapshots = sub.add_parser(
        "discard-milestone-snapshots",
        help="Discard revision snapshots for this workspace and host session slot",
    )
    p_discard_snapshots.add_argument("--workspace")
    p_discard_snapshots.add_argument("--slot", required=True)
    p_discard_snapshots.add_argument("--echo", action="store_true")
    p_discard_snapshots.set_defaults(func=cmd_discard_milestone_snapshots)

    p_reset = sub.add_parser(
        "reset-milestone",
        help="Reset the milestone accumulator after a check-in",
    )
    p_reset.add_argument("--workspace")
    p_reset.add_argument("--slot")
    p_reset.add_argument(
        "--expected-revision",
        type=int,
        default=None,
        help="Reset only when no newer edit event has changed this revision.",
    )
    p_reset.add_argument(
        "--snapshot-id",
        default="",
        help="Consume a pre-tool revision snapshot keyed by tool_use_id.",
    )
    p_reset.add_argument("--echo", action="store_true")
    p_reset.set_defaults(func=cmd_reset_milestone)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return int(args.func(args))
    except Exception as exc:
        print(f"session_cache.py: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
