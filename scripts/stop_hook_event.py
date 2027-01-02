#!/usr/bin/env python3
"""Normalize host-specific Stop hooks into one turn-summary contract."""

from __future__ import annotations

import argparse

try:
    import fcntl
except ImportError:
    try:
        import msvcrt as _ms_fc
    except ImportError:
        _ms_fc = None

    class fcntl:
        LOCK_EX, LOCK_NB, LOCK_UN = 2, 4, 8

        @staticmethod
        def flock(fd, op):
            if _ms_fc is None:
                if op & 4:
                    raise BlockingIOError("no file lock backend")
                return
            if not (op & 8) and os.fstat(fd).st_size == 0:
                os.write(fd, b"\0")
            os.lseek(fd, 0, 0)
            try:
                _ms_fc.locking(
                    fd,
                    _ms_fc.LK_UNLCK
                    if op & 8
                    else (_ms_fc.LK_NBLCK if op & 4 else _ms_fc.LK_LOCK),
                    1,
                )
            except OSError as e:
                raise (BlockingIOError(str(e)) if op & 4 else e) from e


import hashlib
import json
import math

import os
import re
import shlex
import signal
import stat
import subprocess
import sys
import tempfile
import time
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, NamedTuple

# Hooks start Python with -I, which leaves this directory off sys.path.
sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    from _redact import redact_secrets
    from _slot_from_stdin import (
        canonical_vendor_owner_id,
        host_session_id_from_payload,
        raw_vendor_session_id_from_payload,
        slot_from_payload,
    )
except ModuleNotFoundError:  # Imported as ``scripts.stop_hook_event`` in tests.
    from scripts._redact import redact_secrets
    from scripts._slot_from_stdin import (
        canonical_vendor_owner_id,
        host_session_id_from_payload,
        raw_vendor_session_id_from_payload,
        slot_from_payload,
    )


SUPPORTED_HOSTS = ("claude", "codex", "agy")


def _cur_uid_she():
    fn = getattr(os, "geteuid", None) or getattr(os, "getuid", None)
    return fn() if callable(fn) else None


_SAFE_IDENTIFIER_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/+@-]*$")
_UUID_RE = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)
_AGY_ONBOARD_TOOLS = frozenset({"onboard", "start_session", "identity", "bind_session"})
_AGY_GOVERNANCE_SERVERS = frozenset(
    {"unitares-governance", "unitares_governance", "governance", "unitares"}
)
_AGY_DELIBERATE_SWITCH_REASONS = frozenset(
    {"explicit", "compaction", "dispatch", "dialectic_reviewer"}
)
_AGY_AUTO_INJECT_TOOLS = frozenset(
    {
        "process_agent_update",
        "sync_state",
        "get_governance_metrics",
        "check_working_state",
        "outcome_event",
        "record_result",
        "knowledge",
        "search_shared_memory",
        "leave_note",
        "store_finding",
        "update_finding",
        "dialectic",
        "request_review",
        "observe",
        "calibration",
        "export",
        "config",
        "agent",
        "self_recovery",
        "archive_orphan_agents",
        "list_tools",
        "describe_tool",
        "health_check",
        "consult",
        "file_claim",
        "search_knowledge_graph",
        "get_workspace_health",
        "get_thresholds",
        "detect_stuck_agents",
        "list_process_bindings",
        "get_trajectory_status",
        "verify_trajectory_identity",
        "outcome_correlation",
        "simulate_update",
        "mark_response_complete",
        "cirs_protocol",
        "delegate_inference",
        "list_inference_hosts",
        "describe_inference_host",
        "call_model",
        "archive_old_test_agents",
        "set_thresholds",
        "agent_mail",
    }
)
_AGY_PROOF_FIELDS = ("client_session_id", "continuity_token", "agent_uuid", "agent_id")
_AGY_SPILL_META_PREFIX_RE = re.compile(
    r"^(?:[ \t\r\n]*(?:Created At|Completed At):[ \t]*[^\r\n]*(?:\r?\n|$))+[ \t\r\n]*"
)
_SPILLED_FILE_RE = re.compile(
    r"^\s*The tool's output was truncated(?: due to being too long)?\."
    r"(?:[ \t]+|\r?\n[ \t]*)You can find the full output in a file at file://(/[^\s\"'<>]+)"
)
_GIT_OVERRIDE_ENV_VARS = frozenset(
    {
        "GIT_DIR",
        "GIT_WORK_TREE",
        "GIT_INDEX_FILE",
        "GIT_COMMON_DIR",
        "GIT_OBJECT_DIRECTORY",
        "GIT_ALTERNATE_OBJECT_DIRECTORIES",
        "GIT_GRAFT_FILE",
        "GIT_REPLACE_REF_BASE",
        "GIT_CONFIG_PARAMETERS",
        "GIT_CONFIG_COUNT",
        "GIT_CONFIG",
    }
)


def _safe_truncate_redacted(text: str, max_chars: int) -> str:
    """Redact secrets before slicing so partial tokens or tags never leak."""
    redacted = redact_secrets(text)
    if max_chars <= 0:
        return ""
    if len(redacted) <= max_chars:
        return redacted
    cut = redacted[:max_chars]
    # Avoid chopping a "[REDACTED:...]" sentinel mid-tag across boundaries.
    last_open = cut.rfind("[REDACTED:")
    if last_open != -1 and cut.find("]", last_open) == -1:
        cut = cut[:last_open]
    return redact_secrets(cut.rstrip())


class StopHookPayloadError(ValueError):
    """The host payload does not satisfy the declared Stop-hook contract."""


@dataclass(frozen=True)
class StopHookEvent:
    host: str
    session_id: str
    response_text: str
    tool_count: int | None
    tool_names: tuple[str, ...]
    model: str = ""
    model_provider: str = ""
    model_source: str = "unavailable"
    harness_type: str = ""
    harness_version: str = ""
    harness_source: str = "harness_reported"
    workspace_dir: str = ""
    is_subagent: bool = False
    git_context: str = ""

    @property
    def summary(self) -> str:
        raw_clean = self.response_text.strip().replace("\n", " ")
        if self.tool_count is None:
            prefix = f"Turn summary ({self.host}; tool count unavailable); response excerpt: "
        else:
            top = ", ".join(self.tool_names[:3]) if self.tool_names else "no tools"
            prefix = f"Turn summary: {self.tool_count} tool calls ({top}); response excerpt: "
        if self.git_context:
            # Keep total summary safely inside checkin.py (512) and server excerpt (500) caps
            # so a long tool-name list never clips the git breadcrumb at the tail.
            suffix = f"; {self.git_context}"
            budget = 490 - len(prefix) - len(suffix)
            if budget < 0:
                max_prefix = max(0, 490 - len(suffix) - 3)
                prefix = redact_secrets(prefix)[:max_prefix] + "..."
                budget = 0
            excerpt = _safe_truncate_redacted(raw_clean, min(120, budget))
            combined = redact_secrets(f"{prefix}{excerpt}{suffix}")
            return combined[:490] if len(combined) > 490 else combined
        return _safe_truncate_redacted(
            f"{prefix}{_safe_truncate_redacted(raw_clean, 120)}", 490
        )

    @property
    def floor_summary(self) -> str:
        excerpt = _safe_truncate_redacted(
            self.response_text.strip().replace("\n", " "), 100
        )
        if self.tool_count is None:
            return (
                f"Floor (un-onboarded {self.host}): tool count unavailable; {excerpt}"
            )
        return f"Floor (un-onboarded): {self.tool_count} tool calls; {excerpt}"

    @property
    def complexity(self) -> float:
        if self.tool_count is None:
            return 0.3
        return min(self.tool_count / 10.0, 0.85)

    def to_json_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["tool_names"] = list(self.tool_names)
        payload["summary"] = self.summary
        payload["floor_summary"] = self.floor_summary
        # The floor transport predates nullable counts. Its summary retains the
        # distinction; zero is only the wire-compatible fallback value.
        payload["floor_tool_count"] = (
            self.tool_count if self.tool_count is not None else 0
        )
        payload["complexity"] = self.complexity
        return payload


def _decode_payload(raw: str | Mapping[str, Any]) -> dict[str, Any]:
    if isinstance(raw, Mapping):
        return dict(raw)
    try:
        decoded = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError as exc:
        raise StopHookPayloadError("hook input is not valid JSON") from exc
    if not isinstance(decoded, dict):
        raise StopHookPayloadError("hook input must be a JSON object")
    return decoded


def _safe_identifier_text(value: Any, maximum: int) -> str:
    """Return ``value`` if it is one retainable exact identifier, else empty."""
    if not isinstance(value, str) or not value.strip():
        return ""
    text = value.strip()
    if len(text) > maximum:
        return ""
    if any(ord(char) < 32 or ord(char) == 127 for char in text):
        return ""
    if "://" in text or redact_secrets(text) != text:
        return ""
    if not _SAFE_IDENTIFIER_RE.fullmatch(text):
        return ""
    return text


def _provenance_identifier(
    payload: Mapping[str, Any], *keys: str, maximum: int = 160
) -> str:
    """Return one safe exact identifier, or empty when it cannot be retained.

    Exact identifiers are rejected rather than truncated because truncation can
    silently merge distinct model cohorts. Sanitization happens before the
    value reaches a command-line argument in ``hooks/post-stop``.
    """
    for key in keys:
        value = payload.get(key)
        if not isinstance(value, str) or not value.strip():
            continue
        return _safe_identifier_text(value, maximum)
    return ""


# Claude Stop payloads carry no model field, but the host records the model on
# every assistant entry of its transcript. The newest entries are at the end, so
# only a bounded tail is read: this runs once per turn.
_TRANSCRIPT_TAIL_BYTES = 256 * 1024
# Antigravity transcripts record one GENERIC step (up to ~4.1 KB in compact
# transcript.jsonl) per tool call, so a 90-tool /pipeline turn reaches ~300 KB.
# Use a 2 MB window for agy so long turns are not truncated mid-turn.
_AGY_TRANSCRIPT_TAIL_BYTES = 2 * 1024 * 1024


def _model_from_transcript(payload: Mapping[str, Any], maximum: int = 160) -> str:
    """Return the newest usable assistant model in the host transcript tail.

    Empty on any problem (no path, relative path, not a ``.jsonl`` regular file,
    unreadable, no usable entry). Never raises: a turn summary must not fail
    because provenance could not be read. Entries whose model is not a safe
    identifier (for example ``<synthetic>``) are skipped, not retained.
    """
    path = payload.get("transcript_path")
    if (
        not isinstance(path, str)
        or not path.startswith("/")
        or not path.endswith(".jsonl")
    ):
        return ""
    try:
        # O_NONBLOCK so a FIFO named ``*.jsonl`` cannot hang the hook; fstat on
        # the opened descriptor (not a prior stat) so the check cannot race.
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                return ""
            size = os.lseek(fd, 0, os.SEEK_END)
            start = max(0, size - _TRANSCRIPT_TAIL_BYTES)
            os.lseek(fd, start, os.SEEK_SET)
            data = os.read(fd, _TRANSCRIPT_TAIL_BYTES)
        finally:
            os.close(fd)
    except (OSError, ValueError):  # ValueError: embedded NUL or lone surrogate
        return ""
    lines = data.split(b"\n")
    if start > 0:
        lines = lines[1:]  # first line is probably cut mid-record
    for line in reversed(lines):
        try:
            entry = json.loads(line)
        except (ValueError, RecursionError):
            continue
        if not isinstance(entry, dict) or entry.get("type") != "assistant":
            continue
        message = entry.get("message")
        if not isinstance(message, dict):
            continue
        model = _safe_identifier_text(message.get("model"), maximum)
        if model:
            return model
    return ""


def normalize_claude(payload: Mapping[str, Any]) -> StopHookEvent:
    """Normalize current Claude Stop input, with a legacy payload fallback."""
    if "last_assistant_message" in payload:
        message = payload.get("last_assistant_message") or ""
    else:
        message = payload.get("final_text") or ""
    if not isinstance(message, str):
        raise StopHookPayloadError(
            "Claude Stop payload last_assistant_message must be a string or null"
        )

    # Current Claude Stop events do not include tool calls. Older plugin
    # harnesses did, so preserve their observed count without claiming zero
    # when the field is absent.
    tool_calls = payload.get("tool_calls")
    if tool_calls is None:
        count = None
        names: tuple[str, ...] = ()
    elif isinstance(tool_calls, list):
        count = len(tool_calls)
        names = tuple(
            str(call["name"])
            for call in tool_calls
            if isinstance(call, dict) and call.get("name")
        )
    else:
        raise StopHookPayloadError("legacy Claude Stop tool_calls must be a list")
    model = _provenance_identifier(payload, "model") or _model_from_transcript(payload)
    return StopHookEvent(
        host="claude",
        session_id=str(payload.get("session_id") or "").strip(),
        response_text=_safe_truncate_redacted(message, 512),
        tool_count=count,
        tool_names=names,
        model=model,
        model_provider=_provenance_identifier(
            payload, "model_provider", "provider", maximum=80
        ),
        model_source="harness_reported" if model else "unavailable",
        harness_type="claude-code",
        harness_version=_provenance_identifier(
            payload, "harness_version", "client_version", "version", maximum=80
        ),
    )


def normalize_codex(payload: Mapping[str, Any]) -> StopHookEvent:
    if _has_conflicting_agy_slot_ids(payload):
        raise StopHookPayloadError(
            "Codex Stop payload carries conflicting session_id and conversationId"
        )
    message = payload.get("last_assistant_message") or ""
    if not isinstance(message, str):
        raise StopHookPayloadError(
            "Codex Stop payload last_assistant_message must be a string or null"
        )
    model = _provenance_identifier(payload, "model")
    return StopHookEvent(
        host="codex",
        session_id=str(payload.get("session_id") or "").strip(),
        response_text=_safe_truncate_redacted(message, 512),
        tool_count=None,
        tool_names=(),
        model=model,
        model_provider=_provenance_identifier(
            payload, "model_provider", "provider", maximum=80
        ),
        model_source="harness_reported" if model else "unavailable",
        harness_type="codex-cli",
        harness_version=_provenance_identifier(
            payload, "harness_version", "client_version", "version", maximum=80
        ),
    )


def _has_conflicting_agy_slot_ids(payload: Mapping[str, Any]) -> bool:
    """Return True when an Antigravity payload carries disagreeing slot IDs."""
    ids = {
        str(payload.get(key) or "").strip()
        for key in ("conversationId", "session_id")
        if isinstance(payload.get(key), str) and str(payload.get(key) or "").strip()
    }
    return len(ids) > 1


def _brain_session_mismatch(parts: tuple[str, ...], session_id: str) -> bool:
    """Return True if ``parts`` contains ``brain/<id>`` that does not match ``session_id``."""
    if not session_id or "brain" not in parts:
        return False
    idx = parts.index("brain")
    return idx + 1 < len(parts) and parts[idx + 1] != session_id


def _brain_session_bound(parts: tuple[str, ...], session_id: str) -> bool:
    """Return True only when ``parts`` explicitly contains ``brain/<session_id>``."""
    if not session_id or "brain" not in parts:
        return False
    idx = parts.index("brain")
    return idx + 1 < len(parts) and parts[idx + 1] == session_id


def _is_group_writable_to_others(st: os.stat_result) -> bool:
    """Return True when ``S_IWGRP`` exposes write access beyond the owner's exclusive UPG."""
    if not (st.st_mode & stat.S_IWGRP):
        return False
    if st.st_gid != st.st_uid:
        return True
    try:
        import grp
        import pwd

        owner_name = pwd.getpwuid(st.st_uid).pw_name
        members = [m for m in grp.getgrgid(st.st_gid).gr_mem if m and m != owner_name]
        if members:
            return True
        if any(
            entry.pw_uid != st.st_uid and entry.pw_gid == st.st_gid
            for entry in pwd.getpwall()
        ):
            return True
        return False
    except Exception:
        return True


def _mode_and_owner_safe(st: os.stat_result, *, check_write_bits: bool = True) -> bool:
    """Verify owner matches current UID and (when requested) no foreign write bits exist."""
    if os.name == "nt":
        return True
    getuid = getattr(os, "getuid", None)
    if callable(getuid) and st.st_uid != getuid():
        return False
    if check_write_bits:
        if st.st_mode & stat.S_IWOTH:
            return False
        if _is_group_writable_to_others(st):
            return False
    return True


def _trusted_agy_brain_roots() -> list[Path]:
    """Return trusted Antigravity ``brain`` root directories for the current user."""
    roots: list[Path] = []
    raw_app_dir = (os.environ.get("ANTIGRAVITY_APP_DATA_DIR") or "").strip()
    if raw_app_dir.startswith("/") and ".." not in Path(raw_app_dir).parts:
        roots.append(Path(raw_app_dir) / "brain")
    home = Path.home()
    roots.extend(
        (
            home / ".gemini" / "antigravity" / "brain",
            home / ".gemini" / "antigravity-cli" / "brain",
            home / ".antigravity" / "brain",
        )
    )
    return roots


def _dir_is_safe_owned(path: Path) -> bool:
    """Verify an existing directory is a real directory with safe owner/write bits."""
    try:
        st = os.lstat(path)
    except (FileNotFoundError, NotADirectoryError):
        return True
    except OSError:
        return False
    if not stat.S_ISDIR(st.st_mode):
        return False
    return _mode_and_owner_safe(st)


def _is_trusted_slot_bound_transcript(cand: str, session_id: str) -> bool:
    """Return True iff ``cand`` resolves to ``<trusted_brain>/<session_id>/.system_generated/logs/transcript.jsonl``."""
    if not session_id or "/" in session_id or session_id in (".", ".."):
        return False
    cand_norm = os.path.normpath(cand)
    cand_real = os.path.realpath(cand)
    rel_suffix = f"{session_id}/.system_generated/logs/transcript.jsonl"
    for brain_root in _trusted_agy_brain_roots():
        root_norm = os.path.normpath(str(brain_root))
        if cand_norm != f"{root_norm}/{rel_suffix}":
            continue
        root_real = os.path.realpath(root_norm)
        if cand_real != f"{root_real}/{rel_suffix}":
            continue
        session_root = Path(root_real) / session_id
        if not all(
            _dir_is_safe_owned(d)
            for d in (
                Path(root_real),
                session_root,
                session_root / ".system_generated",
                session_root / ".system_generated" / "logs",
            )
        ):
            return False
        return True
    return False


def _candidate_exists_or_inaccessible(path: str) -> bool:
    """Return True unless ``lstat(path)`` proves the path does not exist."""
    try:
        os.lstat(path)
        return True
    except (FileNotFoundError, NotADirectoryError):
        return False
    except OSError:
        return True


def _agy_transcript_candidates(
    payload: Mapping[str, Any],
    session_id: str,
    *,
    require_slot_bound: bool = False,
) -> list[str]:
    """Return validated candidate transcript paths for an Antigravity payload."""
    if _has_conflicting_agy_slot_ids(payload):
        return []
    if require_slot_bound and not session_id:
        return []
    candidates: list[str] = []
    for key in ("transcriptPath", "transcript_path"):
        raw = payload.get(key)
        if isinstance(raw, str) and raw.strip():
            candidates.append(raw.strip())

    artifact_dir = payload.get("artifactDirectoryPath")
    if isinstance(artifact_dir, str) and artifact_dir.strip():
        art_clean = artifact_dir.strip().rstrip("/")
        if art_clean.startswith("/") and ".." not in Path(art_clean).parts:
            candidates.append(f"{art_clean}/.system_generated/logs/transcript.jsonl")

    trusted_bound: list[str] = []
    brain_bound: list[str] = []
    other: list[str] = []
    for cand in candidates:
        if not cand.startswith("/") or not cand.endswith(".jsonl"):
            continue
        if any(ord(ch) < 32 or ord(ch) == 127 for ch in cand):
            continue
        parts = Path(cand).parts
        if ".." in parts:
            continue
        real_parts = Path(os.path.realpath(cand)).parts
        is_trusted = bool(session_id) and _is_trusted_slot_bound_transcript(
            cand, session_id
        )
        if require_slot_bound:
            if is_trusted and cand not in trusted_bound:
                trusted_bound.append(cand)
            continue
        if _brain_session_mismatch(parts, session_id) or _brain_session_mismatch(
            real_parts, session_id
        ):
            continue
        if is_trusted:
            if cand not in trusted_bound:
                trusted_bound.append(cand)
        elif (
            bool(session_id)
            and _brain_session_bound(parts, session_id)
            and _brain_session_bound(real_parts, session_id)
        ):
            if cand not in brain_bound:
                brain_bound.append(cand)
        elif cand not in other:
            other.append(cand)
    if require_slot_bound:
        return trusted_bound
    # Prefer trusted host app-data transcripts over workspace brain/<slot>
    # lookalikes so Stop and PreToolUse never disagree when both exist; fall
    # back to workspace brain/<slot> or ``other`` only when higher-priority
    # derived paths are genuinely absent on disk.
    present_trusted = [p for p in trusted_bound if _candidate_exists_or_inaccessible(p)]
    if present_trusted:
        return present_trusted
    present_brain = [p for p in brain_bound if _candidate_exists_or_inaccessible(p)]
    if present_brain:
        return present_brain
    if other:
        return other
    return trusted_bound if trusted_bound else brain_bound


def _open_regular_transcript_fd(
    path: str, *, check_write_bits: bool = False
) -> int | None:
    """Open ``path`` non-blocking without following a terminal symlink, verifying regular file and owner."""
    flags = (
        os.O_RDONLY
        | getattr(os, "O_NONBLOCK", 0)
        | getattr(os, "O_BINARY", 0)
        | getattr(os, "O_NOFOLLOW", 0)
    )
    try:
        fd = os.open(path, flags)
    except (OSError, ValueError):
        return None
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or not _mode_and_owner_safe(
            st, check_write_bits=check_write_bits
        ):
            os.close(fd)
            return None
        return fd
    except OSError:
        try:
            os.close(fd)
        except OSError:
            pass
        return None


_SUBAGENT_STEP0_RE = re.compile(
    rb'^\s*\{(?=[^\n]{0,512}"step_index"\s*:\s*0\b)(?=[^\n]{0,512}"type"\s*:\s*"SYSTEM_MESSAGE")'
)


def _is_subagent_first_line(first_line: bytes) -> bool:
    """Return True if step 0 of an agy transcript is a SYSTEM_MESSAGE (invoke_subagent)."""
    if not first_line.strip():
        return False
    try:
        entry = json.loads(first_line)
        return (
            isinstance(entry, dict)
            and entry.get("step_index") == 0
            and entry.get("type") == "SYSTEM_MESSAGE"
        )
    except (ValueError, RecursionError):
        return bool(_SUBAGENT_STEP0_RE.search(first_line[:512]))


def _decode_agy_transcript_line(raw_line: bytes) -> dict[str, Any] | None:
    """Parse one JSON object line, returning None on malformed or deeply nested input."""
    try:
        item = json.loads(raw_line)
    except (ValueError, RecursionError):
        return None
    return item if isinstance(item, dict) else None


def _read_agy_transcript_tail(
    payload: Mapping[str, Any],
    session_id: str,
    *,
    check_subagent: bool = True,
    require_slot_bound: bool = False,
    check_write_bits: bool | None = None,
) -> tuple[list[bytes], bool, bool, str, bool] | None:
    """Return ``(lines, truncated_at_start, is_subagent, transcript_path, has_partial_eof_write)``."""
    window = _AGY_TRANSCRIPT_TAIL_BYTES
    effective_check_write = (
        require_slot_bound if check_write_bits is None else check_write_bits
    )
    for path in _agy_transcript_candidates(
        payload, session_id, require_slot_bound=require_slot_bound
    ):
        fd = _open_regular_transcript_fd(path, check_write_bits=effective_check_write)
        if fd is None:
            continue
        try:
            size = os.lseek(fd, 0, os.SEEK_END)
            start = max(0, size - window)
            first_line = b""
            if check_subagent and start > 0:
                os.lseek(fd, 0, os.SEEK_SET)
                head_peek = os.read(fd, 65536)
                first_line = head_peek.split(b"\n", 1)[0]
            os.lseek(fd, start, os.SEEK_SET)
            data = os.read(fd, window)
        except OSError:
            continue
        finally:
            try:
                os.close(fd)
            except OSError:
                pass
        lines = data.split(b"\n")
        if check_subagent and start == 0:
            first_line = lines[0] if lines else b""
        has_partial_eof_write = False
        partial_eof_bytes = b""
        if data and not data.endswith(b"\n") and lines:
            if start > 0 and len(lines) == 1:
                has_partial_eof_write = True
                partial_eof_bytes = lines[-1]
            elif _decode_agy_transcript_line(lines[-1]) is None:
                # Strip an in-progress unterminated write at EOF (e.g. during PreToolUse);
                # newline-terminated corrupt lines remain in ``lines`` and fail closed.
                has_partial_eof_write = True
                partial_eof_bytes = lines[-1]
                lines = lines[:-1]
        if start > 0:
            lines = lines[1:]
        is_subagent = _is_subagent_first_line(first_line) if check_subagent else False
        if has_partial_eof_write and b'"GENERIC"' in partial_eof_bytes:
            has_partial_eof_write = "generic"
        return lines, start > 0, is_subagent, path, has_partial_eof_write
    return None


_AGY_TURN_MINT_MARKER_TTL_S = 1800.0


def _has_fresh_agy_turn_mint_marker(session_id):
    slot_clean = (session_id or "").strip()
    if not slot_clean:
        return False
    marker_path = _agy_turn_mint_marker_path(slot_clean)
    try:
        st = os.lstat(marker_path)
    except OSError:
        return False
    if not stat.S_ISREG(st.st_mode):
        return False
    now = time.time()
    ts_val = None
    try:
        raw_txt = marker_path.read_text(encoding="utf-8").strip()
        if raw_txt:
            parsed = json.loads(raw_txt)
            if isinstance(parsed, dict):
                raw_ts = parsed.get("ts")
                if isinstance(raw_ts, (int, float)) and (not isinstance(raw_ts, bool)):
                    ts_val = float(raw_ts)
    except (OSError, ValueError):
        ts_val = None
    ref_ts = ts_val if ts_val is not None else float(st.st_mtime)
    if now - ref_ts >= _AGY_TURN_MINT_MARKER_TTL_S:
        try:
            marker_path.unlink(missing_ok=True)
        except OSError:
            pass
        return False
    return True


def _has_unflushed_current_turn_mint_marker(
    session_id: str,
    *,
    turn_boundary_step: int | None = None,
    failed_attempts: Sequence[Mapping[str, Any]] = (),
) -> bool:
    slot_clean = (session_id or "").strip()
    if not slot_clean:
        return False
    marker_path = _agy_turn_mint_marker_path(slot_clean)
    try:
        st = os.lstat(marker_path)
    except OSError:
        return False
    if not stat.S_ISREG(st.st_mode):
        return False
    now = time.time()
    parsed: dict[str, Any] | None = None
    ts_val = None
    try:
        raw_txt = marker_path.read_text(encoding="utf-8").strip()
        if raw_txt:
            dec = json.loads(raw_txt)
            if isinstance(dec, dict):
                parsed = dec
                raw_ts = dec.get("ts")
                if isinstance(raw_ts, (int, float)) and (not isinstance(raw_ts, bool)):
                    ts_val = float(raw_ts)
    except (OSError, ValueError):
        parsed = None
        ts_val = None
    ref_ts = ts_val if ts_val is not None else float(st.st_mtime)
    if now - ref_ts >= _AGY_TURN_MINT_MARKER_TTL_S:
        try:
            marker_path.unlink(missing_ok=True)
        except OSError:
            pass
        return False
    if not isinstance(parsed, dict):
        return True
    prev_boundary = parsed.get("turn_boundary_step")
    prev_last_step = parsed.get("last_step")
    curr_b_is_int = isinstance(turn_boundary_step, int) and not isinstance(
        turn_boundary_step, bool
    )
    if (
        curr_b_is_int
        and isinstance(prev_boundary, int)
        and not isinstance(prev_boundary, bool)
    ):
        new_turn = turn_boundary_step > prev_boundary
    elif (
        prev_boundary is None
        and curr_b_is_int
        and isinstance(prev_last_step, int)
        and not isinstance(prev_last_step, bool)
    ):
        new_turn = turn_boundary_step > prev_last_step
    else:
        new_turn = False
    if new_turn:
        return False
    prev_call_id = str(parsed.get("tool_call_id") or "").strip()
    prev_baseline = parsed.get("baseline_failed_count")
    if (
        not isinstance(prev_baseline, int)
        or isinstance(prev_baseline, bool)
        or prev_baseline < 0
    ):
        prev_baseline = 0
    mint_failed = [
        it
        for it in failed_attempts
        if str(it.get("tool") or "").strip() in ("onboard", "start_session")
    ]
    if prev_call_id:
        failed_ids = {
            str(it.get("call_id") or "").strip()
            for it in mint_failed
            if it.get("call_id")
        }
        if prev_call_id in failed_ids:
            return False
    elif len(mint_failed) > prev_baseline:
        return False
    return True


def _tail_missing_is_inconclusive(
    payload: Mapping[str, Any],
    session_id: str,
    *,
    require_slot_bound: bool = False,
    workspace: str | Path | None = None,
    include_turn_mint_marker: bool = True,
) -> bool:
    """Return True when a validated candidate transcript exists or fails stat with non-ENOENT."""
    _ = workspace
    if include_turn_mint_marker and _has_fresh_agy_turn_mint_marker(session_id):
        return True
    for cand in _agy_transcript_candidates(
        payload, session_id, require_slot_bound=require_slot_bound
    ):
        try:
            st = os.lstat(cand)
        except (FileNotFoundError, NotADirectoryError):
            continue
        except OSError:
            return True
        if (
            include_turn_mint_marker
            and stat.S_ISREG(st.st_mode)
            and (not _mode_and_owner_safe(st, check_write_bits=True))
        ):
            mode_oct = oct(st.st_mode & 0o777)
            log_p = Path(
                os.environ.get("UNITARES_CHECKIN_LOG")
                or Path.home() / ".unitares" / "checkins.log"
            )
            should_log_unsafe = True
            stamp_dir = Path.home() / ".unitares"
            rate_stamp = (
                stamp_dir
                / f".agy-unsafe-tx-{hashlib.sha256(f'{session_id}:{mode_oct}:{log_p}'.encode('utf-8')).hexdigest()[:16]}.stamp"
            )
            now_ts = time.time()
            try:
                if now_ts - rate_stamp.stat().st_mtime < 3600.0:
                    should_log_unsafe = False
            except OSError:
                pass
            if should_log_unsafe:
                try:
                    stamp_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
                    for old_st in stamp_dir.glob(".agy-unsafe-tx-*.stamp"):
                        try:
                            if now_ts - old_st.lstat().st_mtime >= 3600.0:
                                old_st.unlink(missing_ok=True)
                        except OSError:
                            pass
                    rate_stamp.write_text(mode_oct, encoding="ascii")
                except OSError:
                    pass
                print(
                    f"stop_hook_event.py: refusing Antigravity transcript with unsafe permissions/owner (slot={session_id!r}, mode={mode_oct}); identity recovery inconclusive",
                    file=sys.stderr,
                )
                try:
                    from safe_append_log import append_bytes

                    line = f"[{datetime.now(timezone.utc).isoformat()}] [AGY_RECOVER_UNSAFE_TRANSCRIPT_MODE] slot={session_id} mode={mode_oct}\n".encode(
                        "utf-8"
                    )
                    append_bytes(log_p, line)
                except Exception:
                    pass
        return True
    return False


_AGY_SYSMSG_PREAMBLE_PREFIX = "The following is a <SYSTEM_MESSAGE>"
_AGY_SYSMSG_OPEN_TAG = "<SYSTEM_MESSAGE>"
_AGY_SYSMSG_CLOSE_TAG = "</SYSTEM_MESSAGE>"
_AGY_STOP_HOOK_BLOCK_PREFIX = "Stop hook blocked termination:"
_AGY_IN_TURN_NUDGE_PREFIXES = (
    "Reminder:",
    "Plan mode is ",
    "[plan review]",
    "[plan review due]",
    "<latest_browser_step_result",
    "[Browser Step ",
)


def _int_step_or_none(entry: Mapping[str, Any]) -> int | None:
    raw_step = entry.get("step_index")
    if isinstance(raw_step, int) and not isinstance(raw_step, bool):
        return raw_step
    return None


def _has_step_gap(earlier: Mapping[str, Any], later: Mapping[str, Any]) -> bool:
    """Return True when ``later`` does not immediately follow ``earlier`` by +1 step_index."""
    e_step = _int_step_or_none(earlier)
    l_step = _int_step_or_none(later)
    if e_step is None and l_step is None:
        return False
    if e_step is None or l_step is None:
        return True
    return l_step != e_step + 1


def _is_intra_batch_generic_gap(
    lines: list[bytes],
    earlier_line_idx: int,
    earlier: Mapping[str, Any],
    later: Mapping[str, Any],
    rightmost_generic_line_idx: int | None,
    decoded_cache: dict[int, tuple[dict[str, Any] | None, bool]],
    batch_cap_cache: dict[int, int | None],
) -> bool:
    """Return True iff a forward step gap sits within ``len(owning_planner.tool_calls)``."""
    if later.get("type") != "GENERIC":
        return False
    if earlier.get("type") not in ("GENERIC", "PLANNER_RESPONSE"):
        return False
    e_step = _int_step_or_none(earlier)
    l_step = _int_step_or_none(later)
    if e_step is None or l_step is None or l_step <= e_step:
        return False
    if rightmost_generic_line_idx is None:
        return False

    if rightmost_generic_line_idx not in batch_cap_cache:
        planner_idx: int | None = None
        _, last_g, last_skipped = _prev_valid_agy_entry(
            lines, rightmost_generic_line_idx, decoded_cache
        )
        last_g_step = (
            _int_step_or_none(last_g)
            if (last_g is not None and not last_skipped)
            else None
        )
        if (
            last_g is not None
            and last_g.get("type") == "GENERIC"
            and last_g_step is not None
        ):
            prev_s = last_g_step
            num_sys = 0
            scan_idx = rightmost_generic_line_idx - 1
            while scan_idx >= 0:
                scan_idx, cand, scan_skipped = _prev_valid_agy_entry(
                    lines, scan_idx, decoded_cache
                )
                if cand is None or scan_skipped:
                    break
                c_step = _int_step_or_none(cand)
                if c_step is None or c_step >= prev_s:
                    break
                prev_s = c_step
                c_type = cand.get("type")
                if c_type == "GENERIC":
                    scan_idx -= 1
                    continue
                if c_type == "SYSTEM_MESSAGE":
                    if _is_agy_stop_hook_block(cand):
                        break
                    num_sys += 1
                    scan_idx -= 1
                    continue
                if c_type == "PLANNER_RESPONSE":
                    raw_calls = cand.get("tool_calls")
                    expected_calls = (
                        len(raw_calls) if isinstance(raw_calls, list) else 0
                    )
                    if (
                        expected_calls > 0
                        and (last_g_step - c_step) - num_sys <= expected_calls
                    ):
                        planner_idx = scan_idx
                    break
                break
        batch_cap_cache[rightmost_generic_line_idx] = planner_idx

    valid_planner_idx = batch_cap_cache[rightmost_generic_line_idx]
    return valid_planner_idx is not None and earlier_line_idx >= valid_planner_idx


def _unwrap_agy_system_message_strict(content: str) -> str | None:
    """Return unwrapped body only when ``content`` carries Antigravity's ``<SYSTEM_MESSAGE>`` wrapper."""
    stripped = content.strip()
    if stripped.startswith(_AGY_SYSMSG_PREAMBLE_PREFIX):
        open_idx = stripped.find(_AGY_SYSMSG_OPEN_TAG, len(_AGY_SYSMSG_PREAMBLE_PREFIX))
        if open_idx != -1:
            inner = stripped[open_idx + len(_AGY_SYSMSG_OPEN_TAG) :]
            if inner.endswith(_AGY_SYSMSG_CLOSE_TAG):
                inner = inner[: -len(_AGY_SYSMSG_CLOSE_TAG)]
            return inner
        return None
    if stripped.startswith(_AGY_SYSMSG_OPEN_TAG):
        inner = stripped[len(_AGY_SYSMSG_OPEN_TAG) :]
        if inner.endswith(_AGY_SYSMSG_CLOSE_TAG):
            inner = inner[: -len(_AGY_SYSMSG_CLOSE_TAG)]
        return inner
    return None


def _unwrap_agy_system_message(content: str) -> str:
    """Strip Antigravity's outer ``<SYSTEM_MESSAGE>...</SYSTEM_MESSAGE>`` host wrapper if present."""
    unwrapped = _unwrap_agy_system_message_strict(content)
    return unwrapped if unwrapped is not None else content


def _is_agy_stop_hook_block(entry: Mapping[str, Any]) -> bool:
    """Return True only when a host-wrapped ``<SYSTEM_MESSAGE>`` body is a Stop-hook block."""
    content = entry.get("content")
    if not isinstance(content, str):
        return False
    inner = _unwrap_agy_system_message_strict(content)
    if inner is None:
        return False
    return inner.lstrip().startswith(_AGY_STOP_HOOK_BLOCK_PREFIX)


def _is_agy_in_turn_nudge(entry: Mapping[str, Any]) -> bool:
    """Return True when a SYSTEM_MESSAGE carries an explicit in-turn reminder or mode nudge."""
    content = entry.get("content")
    if not isinstance(content, str) or not content.strip():
        return False
    inner = _unwrap_agy_system_message(content).lstrip()
    if not inner:
        return False
    return inner.startswith(_AGY_IN_TURN_NUDGE_PREFIXES)


def _completed_swarm_wait(
    owning_planner: Mapping[str, Any],
    batch_generics: list[dict[str, Any]],
    prefix_count: int,
) -> bool:
    """Return True when ``owning_planner`` invoked ``swarm_wait`` and all batch calls finished.

    ``swarm_wait`` is the only verified turn-suspending tool in current Antigravity
    transcripts; extend this check if future host tools suspend a turn mid-call.
    """
    raw_calls = owning_planner.get("tool_calls")
    if not isinstance(raw_calls, list) or not raw_calls:
        return False
    expected_calls = len(raw_calls)
    if prefix_count < expected_calls or len(batch_generics) < expected_calls:
        return False
    if any(
        g.get("status") not in ("DONE", "ERROR")
        for g in batch_generics[:expected_calls]
    ):
        return False
    for call_idx, call in enumerate(raw_calls):
        if not (
            isinstance(call, dict)
            and isinstance(call.get("name"), str)
            and call["name"].strip() == "swarm_wait"
        ):
            continue
        matched = batch_generics[call_idx]
        if matched.get("status") == "DONE" and not matched.get("error"):
            return True
    return False


def _prev_valid_agy_entry(
    lines: list[bytes],
    start_line_idx: int,
    decoded_cache: dict[int, tuple[dict[str, Any] | None, bool]] | None = None,
) -> tuple[int, dict[str, Any] | None, bool]:
    """Scan backwards from ``start_line_idx`` for the newest valid JSON dict entry.

    Returns ``(line_idx, entry, skipped_invalid)``, where ``skipped_invalid`` is True
    when at least one non-blank line failed to parse as a JSON object before ``entry``.
    """
    skipped_invalid = False
    for idx in range(start_line_idx, -1, -1):
        if decoded_cache is not None and idx in decoded_cache:
            parsed, is_invalid = decoded_cache[idx]
        else:
            raw = lines[idx]
            if not raw.strip():
                if decoded_cache is not None:
                    decoded_cache[idx] = (None, False)
                continue
            parsed = _decode_agy_transcript_line(raw)
            is_invalid = parsed is None
            if decoded_cache is not None:
                decoded_cache[idx] = (parsed, is_invalid)
        if parsed is None:
            if is_invalid:
                skipped_invalid = True
            continue
        return idx, parsed, skipped_invalid
    return -1, None, skipped_invalid


def _resolve_owning_planner_for_generics(
    lines: list[bytes],
    last_generic_line_idx: int,
    last_generic_entry: dict[str, Any],
    *,
    decoded_cache: dict[int, tuple[dict[str, Any] | None, bool]] | None = None,
    owner_cache: dict[int, tuple[dict[str, Any] | None, list[dict[str, Any]], int]]
    | None = None,
) -> tuple[dict[str, Any] | None, list[dict[str, Any]], int]:
    """Locate ``(owning_planner, shared_batch_generics, prefix_count)`` in ``O(N)`` time.

    Skips any mid-turn ``SYSTEM_MESSAGE`` entries interleaved between the
    ``PLANNER_RESPONSE`` and its ``GENERIC`` outputs, aborts ``(None, [], 0)`` if any
    unreadable/corrupt line or ``step_index`` gap interrupted the batch, and memoizes
    every visited ``GENERIC`` line index onto one shared chronological list + 1-based
    prefix count (zero slice-copying, including negative ``None`` entries).
    """
    if owner_cache is not None and last_generic_line_idx in owner_cache:
        return owner_cache[last_generic_line_idx]

    visited_reversed: list[tuple[int, dict[str, Any]]] = [
        (last_generic_line_idx, last_generic_entry)
    ]
    later_entry: Mapping[str, Any] = last_generic_entry
    scan_idx = last_generic_line_idx - 1
    resolved_planner: dict[str, Any] | None = None
    shared_batch: list[dict[str, Any]] | None = None
    base_len = 0

    while scan_idx >= 0:
        scan_idx, cand, scan_skipped = _prev_valid_agy_entry(
            lines, scan_idx, decoded_cache
        )
        if cand is None or scan_skipped or _has_step_gap(cand, later_entry):
            resolved_planner = None
            break
        later_entry = cand
        cand_type = cand.get("type")
        if cand_type == "GENERIC":
            if owner_cache is not None and scan_idx in owner_cache:
                cached_p, cached_full, cached_len = owner_cache[scan_idx]
                resolved_planner = cached_p
                if cached_p is not None:
                    shared_batch = cached_full
                    base_len = cached_len
                break
            visited_reversed.append((scan_idx, cand))
            scan_idx -= 1
            continue
        if cand_type == "SYSTEM_MESSAGE":
            scan_idx -= 1
            continue
        if cand_type == "PLANNER_RESPONSE":
            resolved_planner = cand
            break
        resolved_planner = None
        break

    visited_chron = list(reversed(visited_reversed))
    if resolved_planner is None:
        empty: list[dict[str, Any]] = []
        if owner_cache is not None:
            for g_idx, _ in visited_chron:
                owner_cache[g_idx] = (None, empty, 0)
        return None, empty, 0

    if shared_batch is None:
        shared_batch = [g for _, g in visited_chron]
        base_len = 0
    elif base_len == len(shared_batch):
        shared_batch.extend(g for _, g in visited_chron)
    else:
        shared_batch = shared_batch[:base_len] + [g for _, g in visited_chron]

    if owner_cache is not None:
        for offset, (g_idx, _) in enumerate(visited_chron):
            owner_cache[g_idx] = (resolved_planner, shared_batch, base_len + offset + 1)
    return resolved_planner, shared_batch, base_len + len(visited_chron)


def _agy_system_run_boundary_entry(
    lines: list[bytes],
    sys_run: list[dict[str, Any]],
    prev_line_idx: int,
    prev_entry: dict[str, Any] | None,
    *,
    last_block_idx: int | None,
    after_sys_type: str | None,
    truncated_at_start: bool,
    decoded_cache: dict[int, tuple[dict[str, Any] | None, bool]] | None = None,
    owner_cache: dict[int, tuple[dict[str, Any] | None, list[dict[str, Any]], int]]
    | None = None,
) -> tuple[dict[str, Any] | None, bool]:
    """Classify a contiguous ``sys_run`` into 3 states via ``(boundary_entry, abort_scan)``:
    ``(entry, False)`` = proven turn boundary; ``(None, False)`` = proven in-turn;
    ``(None, True)`` = unprovable predecessor/gap, abort backward scan fail-closed.

    Verified Antigravity transcript invariants (93,000+ local transcript steps):
    - Subagent initial prompts start at ``step_index == 0`` with no prior entry
      (checked before ``after_sys_type == "GENERIC"`` so synthetic
      ``[SYS(0), GENERIC(1), PLANNER(2)]`` fixtures still anchor at step 0).
    - A ``SYSTEM_MESSAGE`` run followed directly by ``GENERIC`` is otherwise mid-turn
      when contiguous because ``GENERIC`` records tool output for an earlier
      ``PLANNER_RESPONSE`` (aborting if preceded by a tool-free closing ``PLANNER_RESPONSE``).
    - A ``PLANNER_RESPONSE`` with non-empty ``tool_calls`` never ends a turn directly;
      Antigravity emits ``GENERIC`` tool results and a closing ``PLANNER_RESPONSE``
      with no ``tool_calls`` before ``Stop`` fires (2,447/2,447 wakeups verified).
    - Parallel tool batches increment ``step_index`` by ``+1`` on 37,279/37,287
      (99.98%) transitions on disk; all 8 exceptions are genuinely omitted or
      out-of-order ``GENERIC`` lines. Every backward transition enforces ``+1``
      ``step_index`` continuity (allowing forward intra-batch ``GENERIC`` omissions
      bounded by ``len(owning_planner.tool_calls)`` during turn slicing while
      rejecting positional ambiguous matches).
    - ``ERROR_MESSAGE`` and ``CHECKPOINT`` stay in-turn when contiguous: ``ERROR_MESSAGE``
      precedes an in-turn retry ``PLANNER_RESPONSE``, compaction ``CHECKPOINT`` precedes
      ``PLANNER_RESPONSE``, and ``# Browser Session Checkpoint`` precedes a mid-turn
      ``SYSTEM_MESSAGE``.
    - Host Stop-hook blocks wrap ``Stop hook blocked termination: ...`` at the root
      of ``<SYSTEM_MESSAGE>`` (whereas subagent/worker messages wrap ``[Message] ...``)
      and keep the current turn alive when preceded only by in-turn nudges or blocks.
    - ``invoke_subagent`` returns its ``GENERIC`` creation ack synchronously in-turn;
      ``swarm_wait`` is the only verified turn-suspending tool (fires ``Stop`` per
      ``checkins.log`` when its positional ``GENERIC`` has ``status == "DONE"`` with
      no error and every sibling in the batch reached ``DONE``/``ERROR``).
    """
    first_step = _int_step_or_none(sys_run[0])

    if (
        prev_entry is None
        and not truncated_at_start
        and first_step == 0
        and last_block_idx is None
    ):
        return sys_run[0], False

    if prev_entry is None:
        return None, True

    if _has_step_gap(prev_entry, sys_run[0]):
        return None, True

    prev_type = prev_entry.get("type")
    if after_sys_type == "GENERIC":
        if last_block_idx is not None or (
            prev_type == "PLANNER_RESPONSE" and not prev_entry.get("tool_calls")
        ):
            return None, True
        if prev_type == "GENERIC":
            owning_planner, batch_generics, prefix_count = (
                _resolve_owning_planner_for_generics(
                    lines,
                    prev_line_idx,
                    prev_entry,
                    decoded_cache=decoded_cache,
                    owner_cache=owner_cache,
                )
            )
            if owning_planner is not None and _completed_swarm_wait(
                owning_planner, batch_generics, prefix_count
            ):
                return None, True
        return None, False

    if last_block_idx is not None:
        if any(
            not _is_agy_in_turn_nudge(sys_entry)
            and not _is_agy_stop_hook_block(sys_entry)
            for sys_entry in sys_run[:last_block_idx]
        ):
            return None, True
        return None, False

    if not all(_is_agy_in_turn_nudge(sys_entry) for sys_entry in sys_run):
        if prev_type == "PLANNER_RESPONSE" and not prev_entry.get("tool_calls"):
            return sys_run[0], False
        if prev_type == "GENERIC":
            owning_planner, batch_generics, prefix_count = (
                _resolve_owning_planner_for_generics(
                    lines,
                    prev_line_idx,
                    prev_entry,
                    decoded_cache=decoded_cache,
                    owner_cache=owner_cache,
                )
            )
            if owning_planner is None:
                return None, True
            if _completed_swarm_wait(owning_planner, batch_generics, prefix_count):
                return sys_run[0], False

    return None, False


def _agy_current_turn_slice_detailed(
    lines: list[bytes], *, truncated_at_start: bool
) -> tuple[list[dict[str, Any]], bool, int | None, bool, bool]:
    """Return ``(turn_entries, found_turn_start, turn_boundary_step, reached_bof_cleanly, corrupt_or_gapped)``."""
    decoded_cache: dict[int, tuple[dict[str, Any] | None, bool]] = {}
    owner_cache: dict[int, tuple[dict[str, Any] | None, list[dict[str, Any]], int]] = {}
    batch_cap_cache: dict[int, int | None] = {}
    turn_entries_reversed: list[dict[str, Any]] = []
    found_turn_start = False
    turn_boundary_step: int | None = None
    after_entry: dict[str, Any] | None = None
    after_type: str | None = None
    batch_last_generic_line_idx: int | None = None
    saw_corrupt = False
    scan_aborted = False
    corrupt_or_gapped = False

    line_idx, entry, skipped_tail = _prev_valid_agy_entry(
        lines, len(lines) - 1, decoded_cache
    )
    if skipped_tail:
        saw_corrupt = True
        scan_aborted = True
        corrupt_or_gapped = True
        entry = None
    while entry is not None:
        if (
            after_entry is not None
            and _has_step_gap(entry, after_entry)
            and not _is_intra_batch_generic_gap(
                lines,
                line_idx,
                entry,
                after_entry,
                batch_last_generic_line_idx,
                decoded_cache,
                batch_cap_cache,
            )
        ):
            scan_aborted = True
            corrupt_or_gapped = True
            break
        step_type = entry.get("type")
        if step_type == "USER_INPUT":
            found_turn_start = True
            turn_boundary_step = _int_step_or_none(entry)
            break
        if step_type == "SYSTEM_MESSAGE":
            sys_run_reversed: list[dict[str, Any]] = [entry]
            first_sys_line_idx = line_idx
            coalesce_aborted = False
            while True:
                prev_line_idx, prev_entry, skipped_invalid = _prev_valid_agy_entry(
                    lines, first_sys_line_idx - 1, decoded_cache
                )
                if skipped_invalid:
                    saw_corrupt = True
                    coalesce_aborted = True
                    break
                if (
                    prev_entry is not None
                    and prev_entry.get("type") == "SYSTEM_MESSAGE"
                ):
                    if _has_step_gap(prev_entry, sys_run_reversed[-1]):
                        coalesce_aborted = True
                        break
                    sys_run_reversed.append(prev_entry)
                    first_sys_line_idx = prev_line_idx
                    continue
                break
            sys_run = list(reversed(sys_run_reversed))
            last_block_idx: int | None = None
            for idx, sys_entry in enumerate(sys_run):
                if _is_agy_stop_hook_block(sys_entry):
                    last_block_idx = idx

            if coalesce_aborted:
                if last_block_idx is not None and after_type != "GENERIC":
                    turn_entries_reversed.extend(reversed(sys_run[last_block_idx:]))
                scan_aborted = True
                corrupt_or_gapped = True
                break

            boundary_entry, abort_scan = _agy_system_run_boundary_entry(
                lines,
                sys_run,
                prev_line_idx,
                prev_entry,
                last_block_idx=last_block_idx,
                after_sys_type=after_type,
                truncated_at_start=truncated_at_start,
                decoded_cache=decoded_cache,
                owner_cache=owner_cache,
            )
            if boundary_entry is not None:
                found_turn_start = True
                boundary_step = _int_step_or_none(boundary_entry)
                if boundary_step is not None:
                    turn_boundary_step = boundary_step
                else:
                    for sys_entry in sys_run:
                        cand_step = _int_step_or_none(sys_entry)
                        if cand_step is not None:
                            turn_boundary_step = cand_step
                            break
                break
            if abort_scan:
                if last_block_idx is not None and after_type != "GENERIC":
                    turn_entries_reversed.extend(reversed(sys_run[last_block_idx:]))
                scan_aborted = True
                clean_trunc_head = (
                    prev_entry is None
                    and truncated_at_start
                    and after_type != "GENERIC"
                    and (
                        last_block_idx is None
                        or all(
                            _is_agy_in_turn_nudge(s) or _is_agy_stop_hook_block(s)
                            for s in sys_run[:last_block_idx]
                        )
                    )
                )
                if not clean_trunc_head:
                    corrupt_or_gapped = True
                break
            turn_entries_reversed.extend(sys_run_reversed)
            if after_type != "GENERIC":
                batch_last_generic_line_idx = None
            after_entry = sys_run[0]
            after_type = "SYSTEM_MESSAGE"
            line_idx, entry = prev_line_idx, prev_entry
            continue
        turn_entries_reversed.append(entry)
        if step_type == "GENERIC":
            if batch_last_generic_line_idx is None:
                batch_last_generic_line_idx = line_idx
        else:
            batch_last_generic_line_idx = None
        after_entry = entry
        after_type = str(step_type or "")
        line_idx, entry, skipped_step = _prev_valid_agy_entry(
            lines, line_idx - 1, decoded_cache
        )
        if skipped_step:
            saw_corrupt = True
            scan_aborted = True
            corrupt_or_gapped = True
            break

    turn_entries_reversed.reverse()
    reached_bof_cleanly = (
        not found_turn_start
        and not truncated_at_start
        and not scan_aborted
        and not saw_corrupt
    )
    return (
        turn_entries_reversed,
        found_turn_start,
        turn_boundary_step,
        reached_bof_cleanly,
        corrupt_or_gapped or saw_corrupt,
    )


def _agy_current_turn_slice(
    lines: list[bytes], *, truncated_at_start: bool
) -> tuple[list[dict[str, Any]], bool, int | None, bool]:
    """Return ``(turn_entries, found_turn_start, turn_boundary_step, reached_bof_cleanly)``."""
    entries, found_start, boundary_step, reached_bof, _corrupt = (
        _agy_current_turn_slice_detailed(lines, truncated_at_start=truncated_at_start)
    )
    return entries, found_start, boundary_step, reached_bof


def _agy_turn_from_transcript(
    payload: Mapping[str, Any], session_id: str
) -> tuple[str, int | None, tuple[str, ...], bool]:
    """Extract ``(response_text, tool_count, tool_names, is_subagent)`` for the current agy turn."""
    tail = _read_agy_transcript_tail(payload, session_id)
    if tail is None:
        return "", None, (), False
    lines, truncated_at_start, is_subagent, _transcript_path, has_partial_eof_write = (
        tail
    )
    turn_entries, found_turn_start, _turn_boundary_step, reached_bof_cleanly = (
        _agy_current_turn_slice(lines, truncated_at_start=truncated_at_start)
    )
    last_stop_block_pos: int | None = None
    for pos, entry in enumerate(turn_entries):
        if entry.get("type") == "SYSTEM_MESSAGE" and _is_agy_stop_hook_block(entry):
            last_stop_block_pos = pos
    active_entries = (
        turn_entries[last_stop_block_pos + 1 :]
        if last_stop_block_pos is not None
        else turn_entries
    )
    saw_active_planner = any(
        entry.get("type") == "PLANNER_RESPONSE" for entry in active_entries
    )

    response_text = ""
    ordered_names: list[str] = []
    for entry in active_entries:
        if entry.get("type") != "PLANNER_RESPONSE":
            continue
        content = entry.get("content")
        if isinstance(content, str) and content.strip():
            response_text = content
        raw_calls = entry.get("tool_calls")
        if isinstance(raw_calls, list):
            for call in raw_calls:
                if (
                    isinstance(call, dict)
                    and isinstance(call.get("name"), str)
                    and call["name"].strip()
                ):
                    ordered_names.append(call["name"].strip())

    if has_partial_eof_write or not (
        found_turn_start
        or (last_stop_block_pos is not None and saw_active_planner)
        or (reached_bof_cleanly and saw_active_planner)
    ):
        return response_text, None, (), is_subagent

    return response_text, len(ordered_names), tuple(ordered_names), is_subagent


def _unwrap_agy_arg_string(value: Any) -> Any:
    """Unwrap JSON-encoded string values recorded inside agy transcript tool_calls.args."""
    if not isinstance(value, str):
        return value
    text = value.strip()
    if len(text) >= 2 and text[0] in ('"', "{") and text[-1] in ('"', "}"):
        try:
            return json.loads(text)
        except (ValueError, RecursionError):
            return value
    return value


def _flatten_onboard_tool_args(raw_args: Mapping[str, Any]) -> dict[str, Any] | None:
    """Flatten up to two nested ``kwargs`` layers, returning None on malformed/conflicting proof."""
    flat: dict[str, Any] = {
        k: _unwrap_agy_arg_string(v) for k, v in raw_args.items() if k != "kwargs"
    }
    layer: Mapping[str, Any] = raw_args
    for _ in range(2):
        if "kwargs" not in layer:
            return flat
        nested = _unwrap_agy_arg_string(layer.get("kwargs"))
        if nested is None or (isinstance(nested, str) and not nested.strip()):
            return flat
        if not isinstance(nested, dict):
            return None
        for key in (
            "client_session_id",
            "continuity_token",
            "agent_uuid",
            "parent_agent_id",
            "spawn_reason",
        ):
            v_outer = flat.get(key)
            v_inner = _unwrap_agy_arg_string(nested.get(key)) if key in nested else None
            has_outer = v_outer is not None and not (
                isinstance(v_outer, str) and not v_outer.strip()
            )
            has_inner = v_inner is not None and not (
                isinstance(v_inner, str) and not v_inner.strip()
            )
            if (
                has_outer
                and has_inner
                and (
                    not isinstance(v_outer, str)
                    or not isinstance(v_inner, str)
                    or v_outer.strip() != v_inner.strip()
                )
            ):
                return None
        for k, v in nested.items():
            if k != "kwargs":
                flat[k] = _unwrap_agy_arg_string(v)
        layer = nested
    return None if "kwargs" in layer else flat


def _strict_str_id(val: Any) -> str:
    return val.strip() if isinstance(val, str) else ""


def _parse_iso_timestamp_s(raw):
    if not isinstance(raw, str) or not raw.strip():
        return None
    text = raw.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        return None
    return dt.timestamp()


def _mapping_has_agy_proof_field(args_map):
    for field in _AGY_PROOF_FIELDS:
        val = args_map.get(field)
        if val is None:
            continue
        if isinstance(val, str) and (not val.strip()):
            continue
        return True
    return False


def _nested_agy_kwargs_has_proof_key(args_map):
    layer = args_map
    for _ in range(2):
        if not isinstance(layer, Mapping) or "kwargs" not in layer:
            return False
        nested = _unwrap_agy_arg_string(layer.get("kwargs"))
        if nested is None or (isinstance(nested, str) and (not nested.strip())):
            return False
        if not isinstance(nested, dict):
            return True
        if any((field in nested for field in _AGY_PROOF_FIELDS)):
            return True
        layer = nested
    return "kwargs" in layer


def _strip_agy_mcp_server_prefix(lowered):
    for prefix in ("mcp__", "mcp_"):
        if lowered.startswith(prefix):
            rest = lowered[len(prefix) :]
            for server in sorted(_AGY_GOVERNANCE_SERVERS, key=len, reverse=True):
                for sep in ("__", "_"):
                    tag = f"{server}{sep}"
                    if rest.startswith(tag):
                        return rest[len(tag) :]
    return None


def _normalize_agy_gateway_tool_name(raw_name):
    s = str(_unwrap_agy_arg_string(raw_name) or "").strip().casefold()
    if not s:
        return ""
    cand = _strip_agy_mcp_server_prefix(s)
    return cand if cand else s


def _coerce_bool_arg(val):
    if isinstance(val, bool):
        return val
    if isinstance(val, int):
        return val == 1
    if isinstance(val, str):
        return val.strip().lower() in {"1", "true", "yes", "on"}
    return False


def _parse_agy_gov_tool_and_args(call):
    name = _strict_str_id(call.get("name"))
    if not name:
        return ("", None)
    raw_args = call.get("args") if isinstance(call.get("args"), Mapping) else {}
    if name == "call_mcp_tool":
        server = (
            str(_unwrap_agy_arg_string(raw_args.get("ServerName")) or "")
            .strip()
            .casefold()
        )
        tool = (
            str(_unwrap_agy_arg_string(raw_args.get("ToolName")) or "")
            .strip()
            .casefold()
        )
        if server not in _AGY_GOVERNANCE_SERVERS or not tool:
            return ("", None)
        raw_inner = raw_args.get("Arguments")
        if raw_inner is None or (
            isinstance(raw_inner, str) and (not raw_inner.strip())
        ):
            return (tool, {})
        unwrapped = _unwrap_agy_arg_string(raw_inner)
        return (tool, {} if unwrapped is None else unwrapped)
    stripped_tool = _strip_agy_mcp_server_prefix(name.casefold())
    return (stripped_tool, dict(raw_args)) if stripped_tool is not None else ("", None)


def _agy_governance_call_sent_csid(call):
    (tool, unwrapped_args) = _parse_agy_gov_tool_and_args(call)
    if not tool:
        return (False, "", False)
    if not isinstance(unwrapped_args, dict):
        return (True, "", False)
    flat = _flatten_onboard_tool_args(unwrapped_args)
    if flat is None:
        return (True, "", False)
    outer_csid = _strict_str_id(flat.get("client_session_id"))
    if tool == "use_tool":
        inner_raw = _unwrap_agy_arg_string(
            flat.get("arguments") if "arguments" in flat else flat.get("args")
        )
        inner_flat = (
            _flatten_onboard_tool_args(inner_raw)
            if isinstance(inner_raw, dict)
            else {}
            if inner_raw is None
            else None
        )
        if inner_flat is None:
            return (True, "", False)
        inner_csid = _strict_str_id(inner_flat.get("client_session_id"))
        if outer_csid and inner_csid and (outer_csid != inner_csid):
            return (True, "", False)
        inner_has_csid_key = (
            isinstance(inner_raw, dict)
            and "client_session_id" in inner_raw
            or "client_session_id" in inner_flat
        )
        eff_sent_csid = inner_csid if inner_has_csid_key else outer_csid
        target_tool = _normalize_agy_gateway_tool_name(unwrapped_args.get("tool_name"))
        raw_nested = unwrapped_args.get("arguments")
        auto_injects = bool(
            "kwargs" not in unwrapped_args
            and "args" not in unwrapped_args
            and (not inner_has_csid_key)
            and (target_tool in _AGY_AUTO_INJECT_TOOLS)
            and (not _mapping_has_agy_proof_field(unwrapped_args))
            and (not _mapping_has_agy_proof_field(flat))
            and (
                raw_nested is None
                or (
                    isinstance(raw_nested, dict)
                    and inner_flat is not None
                    and (not _nested_agy_kwargs_has_proof_key(raw_nested))
                    and (not _mapping_has_agy_proof_field(raw_nested))
                    and (not _mapping_has_agy_proof_field(inner_flat))
                )
            )
        )
        return (True, eff_sent_csid, auto_injects)
    auto_injects = bool(
        tool in _AGY_AUTO_INJECT_TOOLS
        and (not _mapping_has_agy_proof_field(unwrapped_args))
        and (not _mapping_has_agy_proof_field(flat))
        and (not _nested_agy_kwargs_has_proof_key(unwrapped_args))
    )
    return (True, outer_csid, auto_injects)


def _unwrap_json_text_blocks(val, _depth=0):
    if _depth > 12:
        return []
    if isinstance(val, dict):
        val_canon = (
            val.get("raw_governance")
            if isinstance(val.get("raw_governance"), Mapping)
            else {}
        )
        outer_failed = bool(
            val.get("_outer_envelope_failed") is True
            or _onboard_json_is_refused(val, val_canon)
            or "Err" in val
        )
        outer_id_status = (
            str(val.get("identity_status") or val_canon.get("identity_status") or "")
            .strip()
            .lower()
        )
        outer_summary = (
            val.get("state_summary")
            if isinstance(val.get("state_summary"), Mapping)
            else {}
        )
        outer_canon_summary = (
            val_canon.get("state_summary")
            if isinstance(val_canon.get("state_summary"), Mapping)
            else {}
        )
        outer_lin = (
            str(
                val.get("lineage_state")
                or val_canon.get("lineage_state")
                or outer_summary.get("lineage_state")
                or outer_canon_summary.get("lineage_state")
                or val.get("lineage_disposition")
                or val_canon.get("lineage_disposition")
                or ""
            )
            .strip()
            .lower()
        )
        outer_id_ctx = (
            val.get("identity_context")
            if isinstance(val.get("identity_context"), Mapping)
            else {}
        )
        outer_canon_id_ctx = (
            val_canon.get("identity_context")
            if isinstance(val_canon.get("identity_context"), Mapping)
            else {}
        )
        outer_assur = [
            d
            for d in (
                val.get("identity_assurance"),
                val_canon.get("identity_assurance"),
                outer_id_ctx.get("identity_assurance"),
                outer_canon_id_ctx.get("identity_assurance"),
            )
            if isinstance(d, Mapping)
        ]
        inherited_outer = {}
        if outer_failed:
            inherited_outer["_outer_envelope_failed"] = True
        if bool(
            val.get("credentials_withheld") or val_canon.get("credentials_withheld")
        ):
            inherited_outer["credentials_withheld"] = True
        if bool(
            val.get("archived")
            or val_canon.get("archived")
            or outer_id_status == "archived"
        ):
            inherited_outer["archived"] = True
        if bool(val.get("rebind_refused") or val_canon.get("rebind_refused")):
            inherited_outer["rebind_refused"] = True
        if (
            outer_lin.startswith("rejected")
            or outer_lin in ("denied", "invalid", "failed", "error")
            or bool(val.get("lineage_rejected") or val_canon.get("lineage_rejected"))
        ):
            inherited_outer["lineage_rejected"] = True
        if (
            (val.get("resumed") is False or val_canon.get("resumed") is False)
            and val.get("is_new") is not True
            and (val_canon.get("is_new") is not True)
            and (outer_id_status != "created")
        ):
            inherited_outer["_outer_resumed_false"] = True
        if val.get("_outer_weak_assurance") is True or any(
            (
                d.get("caller_proven") is False
                or str(d.get("proof_origin") or "").strip().lower() == "server_inferred"
                or str(d.get("tier") or "").strip().lower() == "weak"
                for d in outer_assur
            )
        ):
            inherited_outer["_outer_weak_assurance"] = True
        if val.get("_outer_resumed_false") is True:
            inherited_outer["_outer_resumed_false"] = True
        if bool(
            val.get("_outer_claims_created") is True
            or val.get("is_new") is True
            or val_canon.get("is_new") is True
            or (outer_id_status == "created")
        ):
            inherited_outer["_outer_claims_created"] = True
        if bool(
            val.get("_outer_claims_not_new") is True
            or val.get("is_new") is False
            or val_canon.get("is_new") is False
            or (val.get("resumed") is True)
            or (val_canon.get("resumed") is True)
            or (outer_id_status == "resumed")
        ):
            inherited_outer["_outer_claims_not_new"] = True

        def _mark_failed(items):
            if not inherited_outer:
                return items
            return [{**d, **inherited_outer} for d in items]

        has_wrapper_children = any(
            (
                k in val
                for k in (
                    "structuredContent",
                    "content",
                    "result",
                    "output",
                    "text",
                    "Ok",
                    "Err",
                )
            )
        )
        is_direct_app = any(
            (
                k in val
                for k in (
                    "agent_uuid",
                    "uuid",
                    "client_session_id",
                    "is_new",
                    "resumed",
                    "identity_status",
                    "bound_identity",
                    "raw_governance",
                    "refused",
                    "resume_failed",
                    "unbound_reason",
                    "surface_context",
                )
            )
        ) or ("error_code" in val and (not has_wrapper_children))
        combined_sub = [val] if is_direct_app else []
        if isinstance(val.get("structuredContent"), (dict, list, str)):
            combined_sub.extend(
                _unwrap_json_text_blocks(val["structuredContent"], _depth + 1)
            )
        if isinstance(val.get("content"), list):
            acc = []
            for item in val["content"]:
                if isinstance(item, dict):
                    item_err = bool(
                        item.get("isError") is True or item.get("is_error") is True
                    )
                    if item_err:
                        inherited_outer["_outer_envelope_failed"] = True
                    if isinstance(item.get("text"), str):
                        sub_d = _extract_top_level_json_dicts(
                            item["text"], _depth=_depth + 1
                        )
                        if item_err:
                            sub_d = [
                                {**d, "_outer_envelope_failed": True} for d in sub_d
                            ]
                        acc.extend(reversed(sub_d))
            if acc:
                acc.reverse()
                combined_sub.extend(acc)
        wrapper_keys = (
            ("result", "output", "Ok", "Err")
            if is_direct_app
            else ("result", "output", "text", "Ok", "Err")
        )
        for key in wrapper_keys:
            if key in val and isinstance(val[key], (dict, list, str)):
                combined_sub.extend(_unwrap_json_text_blocks(val[key], _depth + 1))
        if combined_sub:
            return _mark_failed(combined_sub)
        return _mark_failed([val])
    if isinstance(val, list):
        acc_l = []
        list_err = any(
            (
                isinstance(it, dict)
                and (it.get("isError") is True or it.get("is_error") is True)
                for it in val
            )
        )
        for item in val:
            if isinstance(item, dict) and isinstance(item.get("text"), str):
                sub_l = _extract_top_level_json_dicts(item["text"], _depth=_depth + 1)
                if (
                    list_err
                    or item.get("isError") is True
                    or item.get("is_error") is True
                ):
                    sub_l = [{**d, "_outer_envelope_failed": True} for d in sub_l]
                acc_l.extend(reversed(sub_l))
            elif isinstance(item, (dict, list)):
                sub_u = _unwrap_json_text_blocks(item, _depth + 1)
                if list_err:
                    sub_u = [{**d, "_outer_envelope_failed": True} for d in sub_u]
                acc_l.extend(reversed(sub_u))
        acc_l.reverse()
        return acc_l
    if isinstance(val, str):
        return _extract_top_level_json_dicts(val, _depth=_depth + 1)
    return []


_MAX_JSON_EXTRACT_CHARS = 8 * 1024 * 1024
_JSON_OBJ_START_RE = re.compile(r'^\{\s*(?:"|\})')
_JSON_ARR_START_RE = re.compile(r'^\[\s*(?:[\{"\[]|$)')


def _extract_top_level_json_dicts(content, *, _depth=0):
    if _depth > 12:
        return []
    if not isinstance(content, str) or ("{" not in content and "[" not in content):
        return []
    front_truncated = len(content) > _MAX_JSON_EXTRACT_CHARS
    saw_truncated_json = front_truncated
    text = content[-_MAX_JSON_EXTRACT_CHARS:] if front_truncated else content
    text = _AGY_SPILL_META_PREFIX_RE.sub("", text, count=1)
    stripped_all = text.strip()
    if stripped_all.startswith("["):
        if stripped_all.endswith("]"):
            try:
                arr = json.loads(stripped_all)
            except (ValueError, RecursionError):
                arr = None
            if isinstance(arr, list):
                unwrapped_arr = _unwrap_json_text_blocks(arr, _depth + 1)
                if unwrapped_arr:
                    if saw_truncated_json:
                        return [
                            {**d, "_outer_envelope_failed": True} for d in unwrapped_arr
                        ]
                    return unwrapped_arr
            elif _JSON_ARR_START_RE.match(stripped_all):
                saw_truncated_json = True
        elif _JSON_ARR_START_RE.match(stripped_all):
            saw_truncated_json = True
    if "{" not in text:
        return []
    decoder = json.JSONDecoder()
    objs = []
    pos = 0
    n = len(text)
    decode_failures = 0
    saw_surrounding_prose = False
    while pos < n:
        brace = text.find("{", pos)
        if brace < 0:
            if text[pos:].strip():
                saw_surrounding_prose = True
            break
        if text[pos:brace].strip():
            saw_surrounding_prose = True
        line_s = text.rfind("\n", 0, brace) + 1
        inline_pre = text[line_s:brace].strip()
        try:
            parsed, end_pos = decoder.raw_decode(text, brace)
        except (ValueError, RecursionError):
            if not inline_pre and _JSON_OBJ_START_RE.match(text[brace:]):
                saw_truncated_json = True
            else:
                saw_surrounding_prose = True
            decode_failures += 1
            if decode_failures > 64:
                for line in text[brace:].splitlines():
                    stripped = line.strip()
                    if stripped.startswith("{") and stripped.endswith("}"):
                        try:
                            l_obj = json.loads(stripped)
                        except (ValueError, RecursionError):
                            saw_surrounding_prose = True
                            continue
                        if isinstance(l_obj, dict):
                            objs.extend(
                                reversed(_unwrap_json_text_blocks(l_obj, _depth + 1))
                            )
                    elif stripped:
                        saw_surrounding_prose = True
                pos = n
                break
            pos = brace + 1
            continue
        line_e = text.find("\n", end_pos)
        if line_e < 0:
            line_e = n
        inline_post = text[end_pos:line_e].strip()
        if inline_pre or inline_post:
            saw_surrounding_prose = True
        if isinstance(parsed, dict):
            unw = _unwrap_json_text_blocks(parsed, _depth + 1)
            if inline_pre or inline_post:
                unw = [{**d, "_has_surrounding_prose": True} for d in unw]
            objs.extend(reversed(unw))
            pos = max(end_pos, brace + 1)
        else:
            saw_surrounding_prose = True
            pos = brace + 1
    objs.reverse()
    if saw_truncated_json or saw_surrounding_prose:
        extra_flags = {}
        if saw_truncated_json:
            extra_flags["_outer_envelope_failed"] = True
        if saw_surrounding_prose:
            extra_flags["_has_surrounding_prose"] = True
        return [{**d, **extra_flags} for d in objs]
    return objs


def _filter_dead_binding_candidate_objs(objs):
    if not objs:
        return []
    try:
        try:
            from stale_binding import (
                _unwrap_mcp_envelope,
                classify_dead_binding_response,
            )
        except ModuleNotFoundError:
            from scripts.stale_binding import (
                _unwrap_mcp_envelope,
                classify_dead_binding_response,
            )
    except Exception:
        return list(objs)
    kept = []
    for obj in objs:
        unwrapped = _unwrap_mcp_envelope(obj)
        if not isinstance(unwrapped, dict):
            continue
        surf = (
            unwrapped.get("surface_context")
            if isinstance(unwrapped.get("surface_context"), dict)
            else {}
        )
        unb = (
            unwrapped.get("unbound_reason")
            if isinstance(unwrapped.get("unbound_reason"), dict)
            else {}
        )
        probe_csid = "__dead_binding_probe__"
        for raw_ec in (
            unwrapped.get("session_key"),
            unwrapped.get("client_session_id"),
            surf.get("session_key"),
            surf.get("client_session_id"),
            unb.get("session_key"),
            unb.get("client_session_id"),
        ):
            if isinstance(raw_ec, str) and raw_ec.strip():
                probe_csid = raw_ec.strip()
                break
        if (
            classify_dead_binding_response(
                unwrapped, cached_csid=probe_csid, input_matches_cached_csid=True
            )
            is not None
        ):
            kept.append(obj)
    return kept


_DEAD_BIND_APP_MARKERS = frozenset(
    {
        "success",
        "resume_failed",
        "error_code",
        "identity_status",
        "refused",
        "unbound_reason",
        "surface_context",
        "state_summary",
        "agent_uuid",
        "uuid",
        "bound_identity",
        "raw_governance",
    }
)


def _extract_dead_binding_transport_objs(raw_val, *, _depth=0):
    if raw_val is None or _depth > 8:
        return []
    if isinstance(raw_val, str):
        stripped = (
            _AGY_SPILL_META_PREFIX_RE.sub("", raw_val, count=1).strip()
            if _depth == 0
            else raw_val.strip()
        )
        if not stripped or len(stripped) > _MAX_JSON_EXTRACT_CHARS:
            return []
        if stripped[0] not in ("{", "["):
            return []
        try:
            parsed = json.loads(stripped)
        except (ValueError, RecursionError):
            if _depth > 6 or not stripped.startswith("{"):
                return []
            nd_objs = []
            for ln in stripped.splitlines():
                ln_s = ln.strip()
                if not ln_s:
                    continue
                if not (ln_s.startswith("{") and ln_s.endswith("}")):
                    return []
                try:
                    ln_obj = json.loads(ln_s)
                except (ValueError, RecursionError):
                    return []
                if not isinstance(ln_obj, dict):
                    return []
                nd_objs.extend(
                    _extract_dead_binding_transport_objs(ln_obj, _depth=_depth + 1)
                )
            return nd_objs
        return _extract_dead_binding_transport_objs(parsed, _depth=_depth + 1)
    if isinstance(raw_val, list):
        out_l = []
        for item in raw_val:
            if (
                isinstance(item, dict)
                and isinstance(item.get("text"), str)
                and (not any((m in item for m in _DEAD_BIND_APP_MARKERS)))
            ):
                out_l.extend(
                    _extract_dead_binding_transport_objs(
                        item["text"], _depth=_depth + 1
                    )
                )
            elif isinstance(item, (dict, list)):
                out_l.extend(
                    _extract_dead_binding_transport_objs(item, _depth=_depth + 1)
                )
        return out_l
    if isinstance(raw_val, dict):
        if any((m in raw_val for m in _DEAD_BIND_APP_MARKERS)):
            app_out = [raw_val]
            canon = raw_val.get("raw_governance")
            if isinstance(canon, dict) and raw_val.get("success") is not True:
                app_out.append(canon)
            return app_out
        trans_out = []
        saw_wrapper = False
        if isinstance(raw_val.get("structuredContent"), (dict, list, str)):
            saw_wrapper = True
            trans_out.extend(
                _extract_dead_binding_transport_objs(
                    raw_val["structuredContent"], _depth=_depth + 1
                )
            )
        if isinstance(raw_val.get("content"), list):
            saw_wrapper = True
            trans_out.extend(
                _extract_dead_binding_transport_objs(
                    raw_val["content"], _depth=_depth + 1
                )
            )
        for w_key in ("result", "output", "Ok", "Err"):
            if w_key in raw_val and isinstance(raw_val[w_key], (dict, list, str)):
                saw_wrapper = True
                trans_out.extend(
                    _extract_dead_binding_transport_objs(
                        raw_val[w_key], _depth=_depth + 1
                    )
                )
        return trans_out if saw_wrapper else trans_out or [raw_val]
    return []


def _extract_agy_generic_dead_binding_objs(entry, transcript_path=""):
    raw_c = entry.get("content")
    if not isinstance(raw_c, str) or not raw_c.strip():
        return ([], False)
    is_spilled, spilled_text = _read_agy_full_spilled_text(raw_c, transcript_path)
    if is_spilled:
        if spilled_text is not None:
            return (
                _filter_dead_binding_candidate_objs(
                    _extract_dead_binding_transport_objs(spilled_text)
                ),
                False,
            )
        return (
            _filter_dead_binding_candidate_objs(
                _extract_dead_binding_transport_objs(raw_c)
            ),
            True,
        )
    return (
        _filter_dead_binding_candidate_objs(
            _extract_dead_binding_transport_objs(raw_c)
        ),
        False,
    )


def _evicted_candidate_csids_from_generic(
    entry,
    candidates,
    *,
    explicit_sent_csid,
    active_csid,
    auto_injects_csid=False,
    observed_injected_csid="",
    current_batch_id=0,
    preparsed_objs=None,
    transcript_path="",
):
    objs = (
        list(preparsed_objs)
        if preparsed_objs is not None
        else _extract_agy_generic_dead_binding_objs(entry, transcript_path)[0]
    )
    if not objs:
        return set()
    try:
        try:
            from stale_binding import classify_dead_binding_response
        except ModuleNotFoundError:
            from scripts.stale_binding import classify_dead_binding_response
    except Exception:
        return set()
    obs_inj_clean = _strict_str_id(observed_injected_csid)
    evicted = set()
    for obj in objs:
        for prev_cand, _prev_meta in candidates:
            if prev_cand.get("_superseded_by_in_turn_eviction"):
                continue
            cand_csid = _strict_str_id(prev_cand.get("client_session_id"))
            if not cand_csid:
                continue
            if explicit_sent_csid:
                input_matches = explicit_sent_csid == cand_csid
            else:
                same_batch = bool(
                    current_batch_id > 0
                    and prev_cand.get("_batch_id") == current_batch_id
                )
                input_matches = bool(
                    auto_injects_csid
                    and obs_inj_clean
                    and (obs_inj_clean == cand_csid)
                    and (not same_batch)
                    and active_csid
                    and (cand_csid == active_csid)
                )
            if (
                classify_dead_binding_response(
                    obj, cached_csid=cand_csid, input_matches_cached_csid=input_matches
                )
                is not None
            ):
                evicted.add(cand_csid)
    return evicted


def _agy_extract_planner_gov_tool_suffix(call):
    (matched_tool, tool_args) = _parse_agy_gov_tool_and_args(call)
    if matched_tool == "use_tool" and isinstance(tool_args, Mapping):
        flat = _flatten_onboard_tool_args(dict(tool_args))
        if isinstance(flat, Mapping):
            inner = _normalize_agy_gateway_tool_name(
                flat.get("tool_name") or flat.get("name")
            )
            if inner and inner != "use_tool":
                return inner
    return matched_tool


def _is_proven_identity_csid_canonicalization(
    cand_uuid, cand_csid, *, server_proven, positive_mint=False
):
    if positive_mint:
        return True
    if not server_proven or not cand_uuid or (not cand_csid):
        return False
    u_low = cand_uuid.strip().lower()
    c_low = cand_csid.strip().lower()
    if len(u_low) >= 12:
        p12 = f"agent-{u_low[:12]}"
        return c_low == p12 or (
            c_low.startswith(p12 + "-") and len(c_low) > len(p12) + 1
        )
    return True


def _agy_cand_matches_requested_ids(candidate, meta):
    tool_k = _strict_str_id(meta.get("tool"))
    cand_u = _strict_str_id(candidate.get("uuid"))
    cand_c = _strict_str_id(candidate.get("client_session_id"))
    req_u = _strict_str_id(meta.get("requested_uuid"))
    req_c = _strict_str_id(meta.get("requested_csid"))
    if (
        req_u
        and (not cand_u or cand_u.lower() != req_u.lower())
        and not (
            tool_k != "bind_session"
            and meta.get("force_new") == "1"
            and candidate.get("_positive_mint") is True
        )
    ):
        return False
    if req_c and cand_c and (cand_c != req_c):
        if tool_k == "bind_session":
            return False
        if candidate.get("_positive_mint") is not True and (
            not _is_proven_identity_csid_canonicalization(
                cand_u,
                cand_c,
                server_proven=bool(candidate.get("_server_proven_identity")),
                positive_mint=False,
            )
        ):
            return False
    return True


def _agy_driver_onboard_call_meta(
    entry: Mapping[str, Any], *, include_subagents: bool = False
) -> dict[int, dict[str, str]]:
    """Return 0-based tool_calls offsets mapped to call metadata for driver onboarding."""
    raw_calls = entry.get("tool_calls")
    if not isinstance(raw_calls, list):
        return {}
    matched: dict[int, dict[str, str]] = {}

    def _merge_gw_onboard_args(
        outer_f: dict[str, Any], inner_d: dict[str, Any], inner_t: str = ""
    ) -> tuple[dict[str, Any] | None, bool]:
        t_args = _flatten_onboard_tool_args(inner_d)
        if t_args is None:
            return (None, False)
        skip_aid = inner_t == "bind_session"
        for pf_k in (
            "client_session_id",
            "continuity_token",
            "agent_uuid",
            "uuid",
            "agent_id",
        ):
            if pf_k == "agent_id" and skip_aid:
                continue
            ov = outer_f.get(pf_k)
            iv = t_args.get(pf_k)
            has_o = ov is not None and (not (isinstance(ov, str) and (not ov.strip())))
            has_i = iv is not None and (not (isinstance(iv, str) and (not iv.strip())))
            if (
                has_o
                and has_i
                and (
                    not isinstance(ov, str)
                    or not isinstance(iv, str)
                    or ov.strip() != iv.strip()
                )
            ):
                return (None, False)
        for fwd_k in ("client_session_id", "continuity_token", "agent_id"):
            if fwd_k == "agent_id" and skip_aid:
                continue
            if fwd_k not in t_args:
                ov_f = outer_f.get(fwd_k)
                if isinstance(ov_f, str) and ov_f.strip():
                    t_args[fwd_k] = ov_f.strip()
        outer_ro_hint = bool(
            _strict_str_id(outer_f.get("agent_uuid"))
            or _strict_str_id(outer_f.get("uuid"))
            or _strict_str_id(outer_f.get("name"))
        )
        return (t_args, outer_ro_hint)

    def _unwrap_use_tool_ob(
        raw_outer: dict[str, Any],
    ) -> tuple[str, dict[str, Any] | None, bool]:
        outer_flat = _flatten_onboard_tool_args(raw_outer)
        if outer_flat is None:
            return ("", None, False)
        inner_tool = _normalize_agy_gateway_tool_name(
            outer_flat.get("tool_name") or outer_flat.get("name")
        )
        if inner_tool not in _AGY_ONBOARD_TOOLS:
            return ("", None, False)
        inner_raw = _unwrap_agy_arg_string(
            outer_flat.get("arguments")
            if "arguments" in outer_flat
            else outer_flat.get("args")
        )
        if inner_raw is None or (isinstance(inner_raw, str) and not inner_raw.strip()):
            inner_raw = {}
        if not isinstance(inner_raw, dict):
            return (inner_tool, None, False)
        (t_a, ro_h) = _merge_gw_onboard_args(outer_flat, inner_raw, inner_tool)
        return (inner_tool, t_a, ro_h)

    for idx, call in enumerate(raw_calls):
        if not isinstance(call, dict):
            continue
        name = str(call.get("name") or "").strip()
        args = call.get("args") if isinstance(call.get("args"), dict) else {}
        tool_args: dict[str, Any] | None = None
        matched_tool = ""
        gw_outer_lookup_hint = False
        if name == "call_mcp_tool":
            server = (
                str(_unwrap_agy_arg_string(args.get("ServerName")) or "")
                .strip()
                .casefold()
            )
            tool = (
                str(_unwrap_agy_arg_string(args.get("ToolName")) or "")
                .strip()
                .casefold()
            )
            if server in _AGY_GOVERNANCE_SERVERS:
                unwrapped_args = _unwrap_agy_arg_string(args.get("Arguments"))
                if tool in _AGY_ONBOARD_TOOLS:
                    matched_tool = tool
                    tool_args = (
                        _flatten_onboard_tool_args(unwrapped_args)
                        if isinstance(unwrapped_args, dict)
                        else ({} if unwrapped_args is None else None)
                    )
                elif tool == "use_tool" and isinstance(unwrapped_args, dict):
                    (matched_tool, tool_args, gw_outer_lookup_hint) = (
                        _unwrap_use_tool_ob(unwrapped_args)
                    )
        else:
            suffix_cand = _strip_agy_mcp_server_prefix(name.casefold()) or ""
            if suffix_cand in _AGY_ONBOARD_TOOLS:
                matched_tool = suffix_cand
                tool_args = _flatten_onboard_tool_args(args)
            elif suffix_cand == "use_tool":
                (matched_tool, tool_args, gw_outer_lookup_hint) = _unwrap_use_tool_ob(
                    args
                )
        if not matched_tool or tool_args is None:
            continue
        spawn_reason = str(tool_args.get("spawn_reason") or "").strip().casefold()
        raw_req_au = tool_args.get("agent_uuid")
        raw_req_uu = tool_args.get("uuid")
        raw_parent = tool_args.get("parent_agent_id")
        raw_req_csid = tool_args.get("client_session_id")
        if (
            (raw_parent is not None and not isinstance(raw_parent, str))
            or (raw_req_csid is not None and not isinstance(raw_req_csid, str))
            or (raw_req_au is not None and not isinstance(raw_req_au, str))
            or (raw_req_uu is not None and not isinstance(raw_req_uu, str))
        ):
            continue
        parent_str = _strict_str_id(raw_parent)
        is_sub_mint = spawn_reason == "subagent" or (
            matched_tool in ("onboard", "start_session")
            and spawn_reason in ("dispatch", "dialectic_reviewer")
            and not parent_str
        )
        if is_sub_mint and not include_subagents:
            continue
        is_force_new_arg = _coerce_bool_arg(tool_args.get("force_new"))
        has_legacy_resume_arg = bool(
            matched_tool == "identity"
            and (
                _coerce_bool_arg(tool_args.get("resume"))
                or bool(_strict_str_id(tool_args.get("continuity_token")))
                or bool(_strict_str_id(tool_args.get("client_session_id")))
            )
        )
        req_au_s = _strict_str_id(raw_req_au)
        req_uu_s = _strict_str_id(raw_req_uu)
        if req_au_s and req_uu_s and (req_au_s.lower() != req_uu_s.lower()):
            continue
        req_uuid_s = req_au_s or req_uu_s
        has_uuid_lookup_arg = bool(req_uuid_s)
        has_any_lookup_arg = bool(
            has_uuid_lookup_arg
            or bool(_strict_str_id(tool_args.get("name")))
            or gw_outer_lookup_hint
        )
        is_bare_identity = bool(
            matched_tool == "identity"
            and not is_force_new_arg
            and not (has_legacy_resume_arg or has_any_lookup_arg)
        )
        is_readonly_lookup = bool(
            matched_tool == "identity"
            and not has_legacy_resume_arg
            and not is_bare_identity
            and not is_force_new_arg
        )
        matched[idx] = {
            "tool": matched_tool,
            "parent_agent_id": _strict_str_id(raw_parent),
            "spawn_reason": spawn_reason,
            "requested_csid": _strict_str_id(raw_req_csid),
            "requested_uuid": req_uuid_s,
            "force_new": "1" if is_force_new_arg else "",
            "call_id": _strict_str_id(call.get("id")),
            "bare_identity": "1" if is_bare_identity else "",
            "legacy_identity_resume": "1" if has_legacy_resume_arg else "",
            "readonly_lookup": "1" if is_readonly_lookup else "",
            "uuid_only_lookup": "1"
            if is_readonly_lookup and has_uuid_lookup_arg
            else "",
            "subagent_mint": "1" if is_sub_mint else "",
        }
    return matched


def _onboard_json_is_refused(resp, canonical, *, check_error_fields=True):
    resp_surface = (
        resp.get("surface_context")
        if isinstance(resp.get("surface_context"), Mapping)
        else {}
    )
    canon_surface = (
        canonical.get("surface_context")
        if isinstance(canonical.get("surface_context"), Mapping)
        else {}
    )
    for d_chk, s_chk in ((resp, resp_surface), (canonical, canon_surface)):
        if (
            d_chk.get("_outer_envelope_failed") is True
            or d_chk.get("refused") is True
            or d_chk.get("resume_failed") is True
            or d_chk.get("bound") is False
            or d_chk.get("rebound") is False
            or d_chk.get("success") is False
        ):
            return True
        if (
            bool(d_chk.get("rebind_refused"))
            or d_chk.get("isError") is True
            or d_chk.get("is_error") is True
            or d_chk.get("cancelled") is True
            or d_chk.get("canceled") is True
            or d_chk.get("timed_out") is True
            or _strict_str_id(d_chk.get("identity_status")).lower()
            in {"unbound", "archived", "cancelled", "canceled", "failed", "error"}
        ):
            return True
        ub_v = d_chk.get("unbound_reason")
        if isinstance(ub_v, Mapping) or bool(
            ub_v.strip() if isinstance(ub_v, str) else ub_v
        ):
            return True
        if (
            bool(_strict_str_id(s_chk.get("resume_rejected_reason")))
            or bool(_strict_str_id(d_chk.get("error_code")))
            or (
                check_error_fields
                and bool(
                    str(d_chk.get("error") or d_chk.get("lineage_error") or "").strip()
                )
            )
        ):
            return True
    refused_statuses = {
        "rebind_refused",
        "duplicate_mint_refused",
        "refused",
        "error",
        "failed",
        "rejected",
        "cancelled",
        "canceled",
        "timed_out",
        "timeout",
        "aborted",
        "denied",
    }
    for raw_st in (resp.get("status"), canonical.get("status")):
        s_low = str(raw_st or "").strip().lower()
        if s_low in refused_statuses or s_low.endswith("unbound"):
            return True
    for sum_d in (resp.get("state_summary"), canonical.get("state_summary")):
        if isinstance(sum_d, Mapping):
            sm_low = str(sum_d.get("status") or "").strip().lower()
            if sm_low in refused_statuses or sm_low.endswith("unbound"):
                return True
    return False


def _dict_carries_positive_onboard_signal(
    resp, canonical, *, allow_bound_identity=False
):
    success = resp.get("success")
    if success is None:
        success = canonical.get("success", True)
    if success is False:
        return False
    if bool(
        resp.get("credentials_withheld")
        or canonical.get("credentials_withheld")
        or resp.get("archived")
        or canonical.get("archived")
    ):
        return False
    bi_sig_ok = bool(
        allow_bound_identity
        and (resp.get("bound") is True or canonical.get("bound") is True)
        and not bool(resp.get("rebind_refused") or canonical.get("rebind_refused"))
    )
    bound_id = (
        resp.get("bound_identity")
        if bi_sig_ok and isinstance(resp.get("bound_identity"), Mapping)
        else {}
    )
    canon_bound_id = (
        canonical.get("bound_identity")
        if bi_sig_ok and isinstance(canonical.get("bound_identity"), Mapping)
        else {}
    )
    has_uuid = any(
        (
            _UUID_RE.fullmatch(_strict_str_id(src.get(k)))
            for src in (resp, canonical, bound_id, canon_bound_id)
            for k in ("agent_uuid", "uuid")
        )
    )
    has_csid = any(
        (
            bool(_strict_str_id(src.get("client_session_id")))
            for src in (resp, canonical, bound_id, canon_bound_id)
        )
    )
    is_created_or_bound = bool(
        resp.get("is_new") is True
        or canonical.get("is_new") is True
        or str(resp.get("identity_status") or canonical.get("identity_status") or "")
        .strip()
        .lower()
        == "created"
        or (resp.get("bound") is True)
        or (canonical.get("bound") is True)
    )
    return bool(has_uuid and (has_csid or is_created_or_bound))


def _parse_onboard_json_lines_detailed(
    text,
    *,
    fallback_csid="",
    allow_bound_identity=False,
    allow_empty_csid=False,
    tool_hint="",
    strict_error_refusal=True,
):
    raw_extracted = _extract_top_level_json_dicts(text)
    decoded_objs = []
    saw_prose_wrapped = False
    for resp in raw_extracted:
        canonical = (
            resp.get("raw_governance")
            if isinstance(resp.get("raw_governance"), dict)
            else {}
        )
        if _onboard_json_is_refused(
            resp, canonical, check_error_fields=strict_error_refusal
        ):
            return (None, False)
        if not strict_error_refusal:
            if any(
                mk in md and md[mk] is not None and not isinstance(md[mk], dict)
                for md in (resp, canonical)
                for mk in ("bound_identity", "surface_context")
            ):
                return (None, False)
            chk_ls = (
                resp,
                canonical,
                resp.get("bound_identity")
                if isinstance(resp.get("bound_identity"), dict)
                else {},
                canonical.get("bound_identity")
                if isinstance(canonical.get("bound_identity"), dict)
                else {},
                resp.get("surface_context")
                if isinstance(resp.get("surface_context"), dict)
                else {},
                canonical.get("surface_context")
                if isinstance(canonical.get("surface_context"), dict)
                else {},
            )
            if (
                len(
                    {
                        v.strip()
                        for d_s in chk_ls
                        for v in (d_s.get("agent_uuid"), d_s.get("uuid"))
                        if isinstance(v, str) and v.strip()
                    }
                )
                > 1
            ):
                return (None, False)
            if (
                len(
                    {
                        v.strip()
                        for d_s in chk_ls
                        for v in (d_s.get("client_session_id"),)
                        if isinstance(v, str) and v.strip()
                    }
                )
                > 1
            ):
                return (None, False)
        if (
            resp.get("_has_surrounding_prose") is True
            or canonical.get("_has_surrounding_prose") is True
        ):
            saw_prose_wrapped = True
            continue
        decoded_objs.append((resp, canonical))
    if saw_prose_wrapped:
        return (
            None,
            any(
                (
                    _dict_carries_positive_onboard_signal(
                        r,
                        r.get("raw_governance")
                        if isinstance(r.get("raw_governance"), dict)
                        else {},
                        allow_bound_identity=allow_bound_identity,
                    )
                    for r in raw_extracted
                )
            ),
        )
    parsed_candidates = []
    extra_uuids = set()
    extra_csids = set()
    saw_malformed_positive = False
    saw_malformed_id_type = False
    csidless_positive_mint = False
    csidless_claims_not_new = False
    csidless_non_binding = False
    csidless_weak_assurance = False
    csidless_lineage_rejected = False
    csidless_archived = False
    csidless_resumed_false = False
    for resp, canonical in decoded_objs:
        success = resp.get("success")
        if (canonical.get("success", True) if success is None else success) is not True:
            continue
        id_ctx = (
            resp.get("identity_context")
            if isinstance(resp.get("identity_context"), dict)
            else {}
        )
        canon_id_ctx = (
            canonical.get("identity_context")
            if isinstance(canonical.get("identity_context"), dict)
            else {}
        )
        assurance_dicts = [
            d
            for d in (
                resp.get("identity_assurance"),
                canonical.get("identity_assurance"),
                id_ctx.get("identity_assurance"),
                canon_id_ctx.get("identity_assurance"),
            )
            if isinstance(d, dict)
        ]
        primary_assurance = assurance_dicts[0] if assurance_dicts else {}
        assurance_explicitly_weak = bool(
            resp.get("_outer_weak_assurance") is True
            or any(
                (
                    d.get("caller_proven") is False
                    or str(d.get("proof_origin") or "").strip().lower()
                    == "server_inferred"
                    or str(d.get("tier") or "").strip().lower() == "weak"
                    for d in assurance_dicts
                )
            )
        )
        obs_bi = (
            resp["bound_identity"]
            if isinstance(resp.get("bound_identity"), dict)
            else {}
        )
        obs_cbi = (
            canonical["bound_identity"]
            if isinstance(canonical.get("bound_identity"), dict)
            else {}
        )
        obs_sf = (
            resp["surface_context"]
            if isinstance(resp.get("surface_context"), dict)
            else {}
        )
        obs_csf = (
            canonical["surface_context"]
            if isinstance(canonical.get("surface_context"), dict)
            else {}
        )
        bi_ok = bool(
            allow_bound_identity
            and (not assurance_explicitly_weak)
            and (resp.get("bound") is True or canonical.get("bound") is True)
            and not bool(resp.get("rebind_refused") or canonical.get("rebind_refused"))
        )
        bound_id = obs_bi if bi_ok else {}
        canon_bound_id = obs_cbi if bi_ok else {}
        malformed_id_type = bool(
            any(
                mk in md and md[mk] is not None and not isinstance(md[mk], dict)
                for md in (resp, canonical)
                for mk in ("bound_identity", "surface_context")
            )
            or any(
                (
                    id_k in src_d
                    and src_d[id_k] is not None
                    and not isinstance(src_d[id_k], str)
                    for src_d in (resp, canonical, obs_bi, obs_cbi, obs_sf, obs_csf)
                    for id_k in (
                        "agent_uuid",
                        "uuid",
                        "client_session_id",
                        "session_key",
                    )
                )
            )
        )
        if malformed_id_type:
            saw_malformed_id_type = True
            if (
                resp.get("is_new") is True
                or canonical.get("is_new") is True
                or str(
                    resp.get("identity_status")
                    or canonical.get("identity_status")
                    or ""
                )
                .strip()
                .lower()
                == "created"
                or _dict_carries_positive_onboard_signal(
                    resp, canonical, allow_bound_identity=allow_bound_identity
                )
            ):
                saw_malformed_positive = True
            continue
        top_uuids = [
            u
            for d_t in (resp, canonical)
            for u in (
                _strict_str_id(d_t.get("agent_uuid")),
                _strict_str_id(d_t.get("uuid")),
            )
            if u
        ]
        bi_uuids = [
            u
            for d_b in (obs_bi, obs_cbi)
            for u in (
                _strict_str_id(d_b.get("agent_uuid")),
                _strict_str_id(d_b.get("uuid")),
            )
            if u
        ]
        sf_uuids = [
            u
            for d_s in (obs_sf, obs_csf)
            for u in (
                _strict_str_id(d_s.get("agent_uuid")),
                _strict_str_id(d_s.get("uuid")),
            )
            if u
        ]
        if len(set(top_uuids + bi_uuids + sf_uuids)) > 1:
            return (None, True)
        for bi_u in bi_uuids + sf_uuids:
            if _UUID_RE.fullmatch(bi_u):
                extra_uuids.add(bi_u)
        explicit_uuids = [
            u
            for u in (
                *top_uuids,
                *(
                    _strict_str_id(d_e.get(k_e))
                    for d_e in (bound_id, canon_bound_id)
                    for k_e in ("agent_uuid", "uuid")
                ),
            )
            if u
        ]
        if len(set(explicit_uuids)) > 1 or (sf_uuids and not explicit_uuids):
            return (None, True)
        uuid_val = explicit_uuids[0] if explicit_uuids else ""
        has_valid_uuid = bool(_UUID_RE.fullmatch(uuid_val))
        if has_valid_uuid:
            extra_uuids.add(uuid_val)
        top_csids = [
            c
            for c in (
                _strict_str_id(resp.get("client_session_id")),
                _strict_str_id(canonical.get("client_session_id")),
            )
            if c
        ]
        bi_csids = [
            c
            for c in (
                _strict_str_id(obs_bi.get("client_session_id")),
                _strict_str_id(obs_cbi.get("client_session_id")),
            )
            if c
        ]
        sf_csids = [
            c
            for d_s in (obs_sf, obs_csf)
            for c in (_strict_str_id(d_s.get("client_session_id")),)
            if c
        ]
        if len(set(top_csids + bi_csids + sf_csids)) > 1:
            return (None, True)
        extra_csids.update(bi_csids + sf_csids)
        explicit_csids = [
            c
            for c in (
                *top_csids,
                _strict_str_id(bound_id.get("client_session_id")),
                _strict_str_id(canon_bound_id.get("client_session_id")),
            )
            if c
        ]
        if len(set(explicit_csids)) > 1:
            return (None, True)
        raw_csid = explicit_csids[0] if explicit_csids else ""
        if raw_csid:
            extra_csids.add(raw_csid)
        used_fallback_csid = False
        fb_clean = _strict_str_id(fallback_csid)
        requested_csid_mismatch = bool(fb_clean and raw_csid and raw_csid != fb_clean)
        if raw_csid:
            csid_val = raw_csid
        elif fb_clean and (resp.get("bound") is True or canonical.get("bound") is True):
            csid_val = fb_clean
            used_fallback_csid = True
        else:
            csid_val = ""
        if sf_csids and (
            (csid_val or fb_clean)
            and any(c != (csid_val or fb_clean) for c in sf_csids)
            or not (csid_val or fb_clean)
        ):
            return (None, True)
        summary = (
            resp.get("state_summary")
            if isinstance(resp.get("state_summary"), dict)
            else {}
        )
        canon_summary = (
            canonical.get("state_summary")
            if isinstance(canonical.get("state_summary"), dict)
            else {}
        )
        raw_id_st_r = str(resp.get("identity_status") or "").strip().lower()
        raw_id_st_c = str(canonical.get("identity_status") or "").strip().lower()
        if raw_id_st_r and raw_id_st_c and raw_id_st_r != raw_id_st_c:
            return (None, True)
        identity_status = raw_id_st_r or raw_id_st_c
        if (
            isinstance(resp.get("is_new"), bool)
            and isinstance(canonical.get("is_new"), bool)
            and resp.get("is_new") != canonical.get("is_new")
        ) or (
            isinstance(resp.get("resumed"), bool)
            and isinstance(canonical.get("resumed"), bool)
            and resp.get("resumed") != canonical.get("resumed")
        ):
            return (None, True)
        claims_created = bool(
            resp.get("_outer_claims_created") is True
            or resp.get("is_new") is True
            or canonical.get("is_new") is True
            or identity_status == "created"
        )
        claims_not_new = bool(
            resp.get("_outer_claims_not_new") is True
            or resp.get("is_new") is False
            or canonical.get("is_new") is False
            or resp.get("resumed") is True
            or canonical.get("resumed") is True
            or identity_status == "resumed"
        )
        if claims_created and claims_not_new:
            return (None, True)
        res_source = (
            str(
                resp.get("session_resolution_source")
                or canonical.get("session_resolution_source")
                or primary_assurance.get("session_source")
                or ""
            )
            .strip()
            .lower()
        )
        credentials_withheld = bool(
            resp.get("credentials_withheld") or canonical.get("credentials_withheld")
        )
        archived_resp = bool(
            resp.get("archived")
            or canonical.get("archived")
            or identity_status == "archived"
        )
        resumed_false = bool(
            resp.get("_outer_resumed_false") is True
            or (
                (resp.get("resumed") is False or canonical.get("resumed") is False)
                and not claims_created
            )
        )
        non_binding_resp = bool(
            credentials_withheld
            or archived_resp
            or resumed_false
            or requested_csid_mismatch
        )
        lineage_state = (
            str(
                resp.get("lineage_state")
                or canonical.get("lineage_state")
                or summary.get("lineage_state")
                or canon_summary.get("lineage_state")
                or resp.get("lineage_disposition")
                or canonical.get("lineage_disposition")
                or ""
            )
            .strip()
            .lower()
        )
        lineage_rejected = (
            lineage_state.startswith("rejected")
            or lineage_state in ("denied", "invalid", "failed", "error")
            or bool(resp.get("lineage_rejected") or canonical.get("lineage_rejected"))
        )
        has_inline_err = not strict_error_refusal and bool(
            str(
                resp.get("error")
                or canonical.get("error")
                or resp.get("lineage_error")
                or canonical.get("lineage_error")
                or ""
            ).strip()
        )
        positive_mint = bool(not non_binding_resp and claims_created)
        explicitly_unproven = bool(
            non_binding_resp or (assurance_explicitly_weak and not positive_mint)
        )
        server_proven_identity = bool(
            not non_binding_resp
            and (not assurance_explicitly_weak)
            and (
                any(
                    (
                        d.get("caller_proven") is True
                        or str(d.get("tier") or "").strip().lower() == "strong"
                        for d in assurance_dicts
                    )
                )
                or resp.get("rebound") is True
                or canonical.get("rebound") is True
                or res_source
                in {
                    "continuity_token",
                    "explicit_client_session_id",
                    "explicit_client_session_id_scoped",
                }
            )
        )
        bound_ok = bool(
            not non_binding_resp
            and (not assurance_explicitly_weak)
            and (resp.get("bound") is True or canonical.get("bound") is True)
            and not bool(resp.get("rebind_refused") or canonical.get("rebind_refused"))
        )
        admit_empty_csid = False
        if (
            allow_empty_csid
            and has_valid_uuid
            and (not raw_csid)
            and (not csid_val)
            and (not has_inline_err)
        ):
            if tool_hint == "bind_session":
                admit_empty_csid = bool(
                    not non_binding_resp
                    and (not assurance_explicitly_weak)
                    and (
                        bound_ok
                        or resp.get("rebound") is True
                        or canonical.get("rebound") is True
                    )
                )
            elif tool_hint == "identity":
                admit_empty_csid = bool(
                    not non_binding_resp and (positive_mint or server_proven_identity)
                )
            else:
                admit_empty_csid = bool(
                    not non_binding_resp
                    and (
                        positive_mint
                        or server_proven_identity
                        or bound_ok
                        or (not assurance_explicitly_weak and bool(bound_id))
                    )
                )
            if admit_empty_csid:
                csid_val = fb_clean
        if (
            has_inline_err
            or not has_valid_uuid
            or (not csid_val and not admit_empty_csid)
        ):
            if (
                has_valid_uuid
                or credentials_withheld
                or archived_resp
                or resumed_false
                or identity_status
                or assurance_dicts
                or lineage_rejected
            ):
                csidless_positive_mint = csidless_positive_mint or bool(
                    has_valid_uuid and claims_created and not non_binding_resp
                )
                csidless_claims_not_new = csidless_claims_not_new or claims_not_new
                csidless_non_binding = csidless_non_binding or non_binding_resp
                csidless_weak_assurance = (
                    csidless_weak_assurance or assurance_explicitly_weak
                )
                csidless_lineage_rejected = (
                    csidless_lineage_rejected or lineage_rejected
                )
                csidless_archived = csidless_archived or archived_resp
                csidless_resumed_false = csidless_resumed_false or bool(
                    resumed_false
                    or resp.get("is_new") is False
                    or canonical.get("is_new") is False
                )
            continue
        is_new_val = resp.get("is_new") if "is_new" in resp else canonical.get("is_new")
        if is_new_val is None and (not non_binding_resp):
            if identity_status == "created":
                is_new_val = True
            elif (
                resp.get("resumed") is True
                or canonical.get("resumed") is True
                or identity_status == "resumed"
            ):
                is_new_val = False
        if used_fallback_csid and lineage_rejected:
            if not allow_empty_csid:
                csidless_lineage_rejected = True
                continue
            used_fallback_csid = False
        parsed_candidates.append(
            {
                "uuid": uuid_val,
                "agent_id": str(
                    resp.get("agent_id") or canonical.get("agent_id") or ""
                ).strip(),
                "client_session_id": csid_val,
                "display_name": str(
                    resp.get("display_name") or canonical.get("display_name") or ""
                ).strip(),
                "session_resolution_source": str(
                    resp.get("session_resolution_source")
                    or canonical.get("session_resolution_source")
                    or ""
                ).strip(),
                "onboard_origin": str(
                    summary.get("onboard_origin")
                    or canon_summary.get("onboard_origin")
                    or resp.get("onboard_origin")
                    or "agent"
                ).strip(),
                "onboard_origin_basis": str(
                    summary.get("onboard_origin_basis")
                    or canon_summary.get("onboard_origin_basis")
                    or resp.get("onboard_origin_basis")
                    or ""
                ).strip(),
                "_is_new": is_new_val,
                "_resumed": bool(
                    not non_binding_resp
                    and (
                        resp.get("resumed") is True
                        or canonical.get("resumed") is True
                        or identity_status == "resumed"
                    )
                ),
                "_identity_status": identity_status,
                "_positive_mint": positive_mint,
                "_server_proven_identity": server_proven_identity,
                "_explicitly_unproven": explicitly_unproven,
                "_non_binding": non_binding_resp,
                "_bound_ok": bound_ok,
                "_lineage_state": lineage_state,
                "_lineage_rejected": lineage_rejected,
                "_used_fallback_csid": used_fallback_csid,
            }
        )
    if not parsed_candidates:
        return (
            None,
            bool(
                saw_malformed_positive
                or csidless_positive_mint
                or len(extra_uuids) > 1
                or len(extra_csids) > 1
                or (bool(extra_uuids) and bool(extra_csids))
            ),
        )
    first = dict(parsed_candidates[0])
    first_csid = str(first.get("client_session_id") or "").strip()
    if (
        any((u != first["uuid"] for u in extra_uuids))
        or len(extra_csids) > 1
        or (first_csid and any((c != first_csid for c in extra_csids)))
        or (not first_csid and bool(extra_csids))
        or saw_malformed_positive
        or saw_malformed_id_type
    ):
        return (None, True)
    for other in parsed_candidates[1:]:
        other_csid = str(other.get("client_session_id") or "").strip()
        if other["uuid"] != first["uuid"] or (
            first_csid and other_csid and other_csid != first_csid
        ):
            return (None, True)
        if not first_csid and other_csid:
            first_csid = other_csid
            first["client_session_id"] = other_csid
        first_cr = bool(
            first.get("_positive_mint")
            or first.get("_is_new") is True
            or first.get("_identity_status") == "created"
        )
        other_cr = bool(
            other.get("_positive_mint")
            or other.get("_is_new") is True
            or other.get("_identity_status") == "created"
        )
        first_nn = bool(
            first.get("_is_new") is False or first.get("_identity_status") == "resumed"
        )
        other_nn = bool(
            other.get("_is_new") is False or other.get("_identity_status") == "resumed"
        )
        if (first_cr and other_nn) or (other_cr and first_nn):
            return (None, True)
        for b_k in (
            "_lineage_rejected",
            "_non_binding",
            "_explicitly_unproven",
            "_used_fallback_csid",
        ):
            first[b_k] = bool(first.get(b_k) or other.get(b_k))
        first["_positive_mint"] = bool(
            not first["_non_binding"]
            and first.get("_positive_mint")
            and other.get("_positive_mint")
        )
        first["_resumed"] = bool(
            not first["_non_binding"]
            and (first.get("_resumed") or other.get("_resumed"))
        )
        first["_server_proven_identity"] = bool(
            not first["_non_binding"]
            and (not first["_explicitly_unproven"])
            and first.get("_server_proven_identity")
            and other.get("_server_proven_identity")
        )
        first["_bound_ok"] = bool(
            not first["_non_binding"]
            and (not first["_explicitly_unproven"])
            and first.get("_bound_ok")
            and other.get("_bound_ok")
        )
        if first.get("_is_new") != other.get("_is_new"):
            first["_is_new"] = (
                False
                if first.get("_is_new") is False or other.get("_is_new") is False
                else None
            )
        if first.get("_identity_status") != other.get("_identity_status"):
            if first["_non_binding"] and "archived" in (
                first.get("_identity_status"),
                other.get("_identity_status"),
            ):
                first["_identity_status"] = "archived"
            elif (
                not first["_positive_mint"]
                and first.get("_identity_status") == "created"
            ):
                first["_identity_status"] = str(other.get("_identity_status") or "")
    if csidless_lineage_rejected:
        first["_lineage_rejected"] = True
        if first.get("_used_fallback_csid"):
            return (None, False)
    if csidless_non_binding:
        first.update(
            _non_binding=True,
            _explicitly_unproven=True,
            _positive_mint=False,
            _resumed=False,
            _server_proven_identity=False,
            _bound_ok=False,
        )
        if csidless_archived:
            first["_identity_status"] = "archived"
        elif first.get("_identity_status") == "created":
            first["_identity_status"] = ""
    if (
        csidless_claims_not_new
        and bool(
            first.get("_positive_mint")
            or first.get("_is_new") is True
            or first.get("_identity_status") == "created"
        )
    ) or (
        csidless_positive_mint
        and bool(
            first.get("_is_new") is False or first.get("_identity_status") == "resumed"
        )
    ):
        return (None, True)
    if csidless_resumed_false and first.get("_is_new") is not False:
        first["_is_new"] = False
        first["_positive_mint"] = False
        first["_resumed"] = False
    if csidless_weak_assurance:
        if not first.get("_positive_mint"):
            first["_explicitly_unproven"] = True
        first["_server_proven_identity"] = False
        first["_bound_ok"] = False
    return (first, False)


def _parse_onboard_json_lines(
    text: str, *, fallback_csid: str = "", allow_bound_identity: bool = False
) -> dict[str, Any] | None:
    return _parse_onboard_json_lines_detailed(
        text, fallback_csid=fallback_csid, allow_bound_identity=allow_bound_identity
    )[0]


def _extract_agy_step_timestamp_iso(entry):
    for key in ("completed_at", "created_at", "timestamp"):
        raw = entry.get(key)
        if isinstance(raw, str) and raw.strip():
            return raw.strip()
    content = entry.get("content")
    if isinstance(content, str) and content:
        head = content[:512]
        for label in ("Completed At:", "Created At:"):
            match = re.search(f"^\\s*{re.escape(label)}\\s*(\\S+)", head, re.MULTILINE)
            if match:
                return match.group(1).strip()
    return ""


def _read_agy_full_spilled_text(content, transcript_path):
    if "file://" not in content:
        return (False, None)
    stripped_meta = _AGY_SPILL_META_PREFIX_RE.sub("", content, count=1)
    match = _SPILLED_FILE_RE.match(stripped_meta)
    if not match:
        if (
            "/.system_generated/steps/" in stripped_meta
            and "output.txt" in stripped_meta
        ):
            return (True, None)
        return (False, None)
    if not transcript_path:
        return (True, None)
    spilled_path = match.group(1).rstrip(".,;:)")
    spilled_cand = Path(spilled_path)
    if not spilled_path or ".." in spilled_cand.parts or spilled_cand.is_symlink():
        return (True, None)
    try:
        steps_root = Path(os.path.realpath(transcript_path)).parent.parent / "steps"
        spilled_real = Path(os.path.realpath(spilled_path))
        if steps_root not in spilled_real.parents:
            return (True, None)
        if not _dir_is_safe_owned(steps_root) or not _dir_is_safe_owned(
            spilled_real.parent
        ):
            return (True, None)
        fd = _open_regular_transcript_fd(spilled_path, check_write_bits=True)
        if fd is None:
            return (True, None)
        try:
            st_sp = os.fstat(fd)
            if st_sp.st_size > _MAX_JSON_EXTRACT_CHARS:
                return (True, None)
            chunks = []
            total = 0
            while total <= _MAX_JSON_EXTRACT_CHARS:
                chunk = os.read(fd, min(65536, _MAX_JSON_EXTRACT_CHARS + 1 - total))
                if not chunk:
                    break
                chunks.append(chunk)
                total += len(chunk)
            if total > _MAX_JSON_EXTRACT_CHARS:
                return (True, None)
            return (True, b"".join(chunks).decode("utf-8", errors="replace"))
        finally:
            try:
                os.close(fd)
            except OSError:
                pass
    except OSError:
        return (True, None)


_AGY_FAILED_ENTRY_STATUSES = frozenset(
    {
        "RUNNING",
        "ERROR",
        "CANCELLED",
        "CANCELED",
        "FAILED",
        "ABORTED",
        "TIMED_OUT",
        "TIMEOUT",
    }
)


def _agy_entry_has_failed_status(entry) -> bool:
    raw_st = entry.get("status")
    return bool(
        isinstance(raw_st, str) and raw_st.strip().upper() in _AGY_FAILED_ENTRY_STATUSES
    )


def _extract_onboard_response_from_generic_detailed(
    entry, transcript_path="", *, fallback_csid="", allow_bound_identity=False
):
    if _agy_entry_has_failed_status(entry) or entry.get("error"):
        return (None, False)
    content = entry.get("content")
    if not isinstance(content, str) or not content.strip():
        return (None, False)
    step_ts = _extract_agy_step_timestamp_iso(entry)
    is_spilled, spilled_text = _read_agy_full_spilled_text(content, transcript_path)
    if is_spilled:
        if spilled_text is None:
            return (None, False)
        parsed_spill, spill_contradictory = _parse_onboard_json_lines_detailed(
            spilled_text,
            fallback_csid=fallback_csid,
            allow_bound_identity=allow_bound_identity,
        )
        if parsed_spill is not None and step_ts:
            parsed_spill["_step_bound_at"] = step_ts
        return (parsed_spill, spill_contradictory)
    inline, inline_contradictory = _parse_onboard_json_lines_detailed(
        content, fallback_csid=fallback_csid, allow_bound_identity=allow_bound_identity
    )
    if inline is not None and step_ts:
        inline["_step_bound_at"] = step_ts
    return (inline, inline_contradictory)


def _extract_onboard_response_from_generic(
    entry: Mapping[str, Any],
    transcript_path: str = "",
    *,
    fallback_csid: str = "",
    allow_bound_identity: bool = False,
) -> dict[str, Any] | None:
    """Parse a successful start_session/onboard JSON response from an agy GENERIC step."""
    return _extract_onboard_response_from_generic_detailed(
        entry,
        transcript_path,
        fallback_csid=fallback_csid,
        allow_bound_identity=allow_bound_identity,
    )[0]


def _agy_turn_mint_marker_path(slot: str) -> Path:
    slot_clean = (slot or "").strip()
    safe = "".join((c if c.isalnum() or c in ("-", "_") else "_" for c in slot_clean))[
        :64
    ]
    if "_" not in slot_clean and len(slot_clean) < 64 and (safe == slot_clean):
        return Path.home() / ".unitares" / f".agy-turn-mint-{slot_clean}.json"
    digest = hashlib.sha256(slot_clean.encode("utf-8")).hexdigest()[:16]
    return Path.home() / ".unitares" / f".agy-turn-mint-{safe}-{digest}.json"


_AGY_PRETOOL_INJECT_TTL_S = 7 * 86400.0
_AGY_PRETOOL_INJECT_PINNED_TTL_S = 30 * 86400.0
_AGY_PRETOOL_INJECT_SWEEP_IDLE_S = _AGY_PRETOOL_INJECT_TTL_S
_AGY_PRETOOL_INJECT_MAX = 512
_AGY_PRETOOL_INJECT_MAX_BYTES = 262144
_AGY_PRETOOL_INJECT_READ_MAX_BYTES = 2097152


def _agy_pretool_inject_safe_slot(slot):
    return "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in slot)[:64]


def _agy_pretool_inject_dir() -> Path:
    return Path.home() / ".unitares" / "agy-pretool-inject"


def _agy_pretool_inject_path(slot):
    slot_clean = (slot or "").strip()
    safe = _agy_pretool_inject_safe_slot(slot_clean)
    digest = hashlib.sha256(slot_clean.encode("utf-8")).hexdigest()[:16]
    return _agy_pretool_inject_dir() / f"inj-{safe}-{digest}.json"


def _file_has_live_agy_receipt(path, *, now, pinned_only=False):
    fd = _open_regular_transcript_fd(str(path), check_write_bits=True)
    if fd is None:
        return False
    try:
        raw = (
            os.read(fd, _AGY_PRETOOL_INJECT_READ_MAX_BYTES)
            .decode("utf-8", errors="replace")
            .strip()
        )
    except OSError:
        return False
    finally:
        try:
            os.close(fd)
        except OSError:
            pass
    if not raw:
        return False
    try:
        parsed = json.loads(raw)
    except ValueError:
        return False
    if not isinstance(parsed, dict) or not isinstance(parsed.get("records"), list):
        return False
    for item in parsed["records"]:
        if not isinstance(item, dict):
            continue
        is_pin = item.get("pinned") is True
        if pinned_only and (not is_pin):
            continue
        raw_ts = item.get("ts")
        ttl_lim = (
            _AGY_PRETOOL_INJECT_PINNED_TTL_S if is_pin else _AGY_PRETOOL_INJECT_TTL_S
        )
        if (
            isinstance(raw_ts, (int, float))
            and (not isinstance(raw_ts, bool))
            and (now - float(raw_ts) <= ttl_lim)
        ):
            return True
    return False


def _close_agy_pretool_lock_fd(lock_fd):
    if lock_fd is None or lock_fd < 0:
        return
    try:
        if fcntl is not None:
            fcntl.flock(lock_fd, fcntl.LOCK_UN)
    except OSError:
        pass
    try:
        os.close(lock_fd)
    except OSError:
        pass


def _unlink_stale_agy_pretool_inject_locked(path, *, now, timeout_s=0.0):
    lock_fd = _open_agy_pretool_lock_fd(path, timeout_s=timeout_s)
    if lock_fd is None:
        return
    try:
        st2 = os.lstat(path)
        uid2 = _cur_uid_she()
        if not stat.S_ISREG(st2.st_mode) or (uid2 is not None and st2.st_uid != uid2):
            return
        age2 = now - float(st2.st_mtime)
        if age2 <= _AGY_PRETOOL_INJECT_SWEEP_IDLE_S:
            return
        if not _file_has_live_agy_receipt(path, now=now):
            os.unlink(path)
    except OSError:
        pass
    finally:
        _close_agy_pretool_lock_fd(lock_fd)


def _sweep_stale_agy_pretool_inject_files(inject_dir, *, now):
    uid = _cur_uid_she()

    def _scan_dir(root, match_cap, classify):
        if not _dir_is_safe_owned(root):
            return
        matched = 0
        total = 0
        try:
            with os.scandir(str(root)) as it:
                for dent in it:
                    total += 1
                    if total > 4096 or matched >= match_cap:
                        break
                    action = classify(dent.name)
                    if not action:
                        continue
                    matched += 1
                    try:
                        if dent.is_symlink() or not dent.is_file(follow_symlinks=False):
                            continue
                        st = dent.stat(follow_symlinks=False)
                        if uid is not None and st.st_uid != uid:
                            continue
                        age_s = now - float(st.st_mtime)
                        if action == "unlink_tmp" and age_s > 3600.0:
                            os.unlink(dent.path)
                        elif (
                            action == "unlink_legacy"
                            and age_s > _AGY_PRETOOL_INJECT_SWEEP_IDLE_S
                        ):
                            os.unlink(dent.path)
                        elif (
                            action == "locked_inj"
                            and age_s > _AGY_PRETOOL_INJECT_SWEEP_IDLE_S
                        ):
                            _unlink_stale_agy_pretool_inject_locked(
                                Path(dent.path), now=now, timeout_s=0.0
                            )
                    except OSError:
                        continue
        except OSError:
            pass

    _scan_dir(
        inject_dir,
        256,
        lambda n: "locked_inj"
        if n.startswith("inj-") and n.endswith(".json")
        else ("unlink_tmp" if n.startswith(".tmp-inj-") and n.endswith(".tmp") else ""),
    )
    _scan_dir(
        inject_dir.parent,
        64,
        lambda n: "unlink_legacy"
        if n.startswith(".agy-pretool-inject-") and n.endswith(".json")
        else "",
    )


def _agy_turn_fp_from_boundary(boundary_entry, *, boundary_step, boundary_offset):
    b_txt = (
        json.dumps(boundary_entry, sort_keys=True, separators=(",", ":"))
        if boundary_entry is not None
        else ""
    )
    if boundary_step is not None:
        material = f"step:{boundary_step}:{b_txt}"
    elif boundary_offset is not None:
        material = f"off:{boundary_offset}:{b_txt}"
    else:
        material = f"tail:{b_txt}"
    return hashlib.sha256(material.encode("utf-8")).hexdigest()[:16]


def _compute_agy_turn_fp_from_lines(
    lines,
    *,
    truncated_at_start,
    turn_boundary_step=None,
    found_turn_start=False,
    transcript_path="",
    has_partial_eof_write=False,
):
    _ = (turn_boundary_step, found_turn_start)
    last_user_idx = None
    last_user_entry = None
    for idx, raw in enumerate(lines):
        if not raw.strip():
            continue
        parsed = _decode_agy_transcript_line(raw)
        if parsed is None:
            continue
        if parsed.get("type") == "USER_INPUT":
            last_user_idx = idx
            last_user_entry = parsed
    if last_user_entry is None:
        if truncated_at_start:
            return ""
        return _agy_turn_fp_from_boundary(None, boundary_step=None, boundary_offset=0)
    user_step = _int_step_or_none(last_user_entry)
    if user_step is not None:
        return _agy_turn_fp_from_boundary(
            last_user_entry, boundary_step=user_step, boundary_offset=None
        )
    boundary_offset = None
    assert last_user_idx is not None
    if not truncated_at_start:
        boundary_offset = sum((len(ln) + 1 for ln in lines[:last_user_idx]))
    elif transcript_path:
        fd = _open_regular_transcript_fd(transcript_path, check_write_bits=False)
        if fd is not None:
            try:
                fsize = os.fstat(fd).st_size
                complete_end = fsize
                ends_with_nl = bool(lines and lines[-1] == b"")
                if has_partial_eof_write and fsize > 0:
                    probe_start = max(0, fsize - 65536)
                    os.lseek(fd, probe_start, os.SEEK_SET)
                    tail_probe = os.read(fd, fsize - probe_start)
                    last_nl = tail_probe.rfind(b"\n")
                    if last_nl >= 0:
                        complete_end = probe_start + last_nl + 1
                        ends_with_nl = True
                    else:
                        complete_end = -1
                if complete_end >= 0:
                    if ends_with_nl:
                        comp_lines = lines[:-1] if lines and lines[-1] == b"" else lines
                        if last_user_idx < len(comp_lines):
                            dist = sum(
                                (len(ln) + 1 for ln in comp_lines[last_user_idx:])
                            )
                            if complete_end >= dist:
                                boundary_offset = complete_end - dist
                    elif last_user_idx < len(lines):
                        dist = sum(
                            (len(ln) + 1 for ln in lines[last_user_idx:-1])
                        ) + len(lines[-1])
                        if complete_end >= dist:
                            boundary_offset = complete_end - dist
            except OSError:
                boundary_offset = None
            finally:
                try:
                    os.close(fd)
                except OSError:
                    pass
    return _agy_turn_fp_from_boundary(
        last_user_entry, boundary_step=None, boundary_offset=boundary_offset
    )


def _atomic_write_agy_pretool_payload(path, encoded):
    tmp_fd, tmp_name = tempfile.mkstemp(
        dir=str(path.parent), prefix=".tmp-inj-", suffix=".tmp"
    )
    try:
        try:
            os.write(tmp_fd, encoded)
            if hasattr(os, "fchmod"):
                os.fchmod(tmp_fd, 384)
        finally:
            os.close(tmp_fd)
        os.replace(tmp_name, str(path))
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def _open_agy_pretool_lock_fd(path, *, timeout_s=0.25):
    shard_hex = hashlib.sha256(path.name.encode("utf-8")).hexdigest()[0]
    lock_path = path.parent / f".shard-{shard_hex}.lock"
    flags = os.O_RDWR | os.O_CREAT
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        fd = os.open(str(lock_path), flags, 384)
    except OSError:
        return None
    try:
        st = os.fstat(fd)
        uid_l = _cur_uid_she()
        if not stat.S_ISREG(st.st_mode) or (uid_l is not None and st.st_uid != uid_l):
            os.close(fd)
            return None
        if hasattr(os, "fchmod") and os.name != "nt" and st.st_mode & 63 != 0:
            os.fchmod(fd, 384)
        if fcntl is not None:
            deadline = time.monotonic() + (
                0.0 if timeout_s <= 0 else max(0.02, timeout_s)
            )
            while True:
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    if time.monotonic() >= deadline:
                        os.close(fd)
                        return None
                    time.sleep(0.002)
        try:
            os.utime(fd, None)
        except (OSError, TypeError, NotImplementedError):
            pass
        return fd
    except OSError:
        try:
            os.close(fd)
        except OSError:
            pass
        return None


def _encode_bounded_agy_pretool_payload(slot_clean, records, *, tfp_clean=""):
    cur = list(records)
    while True:
        encoded = json.dumps(
            {"schema_version": 1, "slot": slot_clean, "records": cur},
            separators=(",", ":"),
        ).encode("utf-8")
        if len(encoded) <= _AGY_PRETOOL_INJECT_MAX_BYTES or len(cur) <= 1:
            return encoded
        drop_idx = None
        for idx, r in enumerate(cur):
            if r.get("pinned") is True:
                continue
            if (
                tfp_clean
                and _strict_str_id(r.get("turn_fp")) == tfp_clean
                and _strict_str_id(r.get("csid"))
            ):
                continue
            drop_idx = idx
            break
        if drop_idx is None:
            for idx, r in enumerate(cur):
                if r.get("pinned") is not True:
                    drop_idx = idx
                    break
        if drop_idx is None:
            drop_idx = 0
        cur.pop(drop_idx)


def _read_agy_pretool_payload(path, slot_clean, safe_slot):
    fd = _open_regular_transcript_fd(str(path), check_write_bits=True)
    if fd is None:
        return (None, 0.0)
    try:
        st_mt = float(os.fstat(fd).st_mtime)
        raw = (
            os.read(fd, _AGY_PRETOOL_INJECT_READ_MAX_BYTES)
            .decode("utf-8", errors="replace")
            .strip()
        )
    except OSError:
        return (None, 0.0)
    finally:
        try:
            os.close(fd)
        except OSError:
            pass
    if not raw:
        return (None, st_mt)
    try:
        parsed = json.loads(raw)
    except ValueError:
        return (None, st_mt)
    if (
        not isinstance(parsed, dict)
        or parsed.get("schema_version") != 1
        or parsed.get("slot") not in (slot_clean, safe_slot)
        or (not isinstance(parsed.get("records"), list))
    ):
        return (None, st_mt)
    return ([r for r in parsed["records"] if isinstance(r, dict)], st_mt)


def _filter_live_agy_pretool_records(recs, now):
    out = []
    for item in recs:
        raw_ts = item.get("ts")
        ttl_lim = (
            _AGY_PRETOOL_INJECT_PINNED_TTL_S
            if item.get("pinned") is True
            else _AGY_PRETOOL_INJECT_TTL_S
        )
        if (
            isinstance(raw_ts, (int, float))
            and (not isinstance(raw_ts, bool))
            and (now - float(raw_ts) <= ttl_lim)
        ):
            out.append(item)
    return out


def _trim_unpinned_prefer_positive(pool, cap):
    pos = [r for r in pool if _strict_str_id(r.get("csid"))]
    neg = [r for r in pool if not _strict_str_id(r.get("csid"))]
    if len(pos) <= cap:
        return sorted(
            (neg[-(cap - len(pos)) :] if cap - len(pos) > 0 else []) + pos,
            key=lambda x: float(x.get("ts") or 0.0),
        )
    return pos[-cap:]


def _resolve_agy_pretool_slot(slot, *, create_dirs=False):
    slot_clean = (slot or "").strip()
    safe_slot = _agy_pretool_inject_safe_slot(slot_clean)
    if not safe_slot:
        return None
    path = _agy_pretool_inject_path(slot_clean)
    parent = path.parent
    if create_dirs:
        try:
            parent.parent.mkdir(mode=448, parents=True, exist_ok=True)
            parent.mkdir(mode=448, parents=True, exist_ok=True)
        except OSError:
            return None
    return (slot_clean, safe_slot, path) if _dir_is_safe_owned(parent) else None


def record_agy_pretool_injection(
    slot: str,
    *,
    call_id: str = "",
    tool: str = "",
    last_step: int | None = None,
    turn_fp: str = "",
    csid: str = "",
    pinned: bool = False,
) -> None:
    resolved = _resolve_agy_pretool_slot(slot, create_dirs=True)
    if resolved is None:
        return
    (slot_clean, safe_slot, path) = resolved
    now = time.time()
    lock_fd = _open_agy_pretool_lock_fd(path)
    if lock_fd is None:
        return
    try:
        (raw_recs, _) = _read_agy_pretool_payload(path, slot_clean, safe_slot)
        records = _filter_live_agy_pretool_records(raw_recs, now) if raw_recs else []
        cid_clean = _strict_str_id(call_id)
        tool_clean = _strict_str_id(tool).casefold()
        tfp_clean = _strict_str_id(turn_fp)
        csid_clean = _strict_str_id(csid)
        pin_clean = bool(pinned)
        step_clean = (
            last_step
            if isinstance(last_step, int) and (not isinstance(last_step, bool))
            else None
        )
        if cid_clean:
            kept_cid: list[dict[str, Any]] = []
            for r in records:
                if (
                    _strict_str_id(r.get("call_id")) == cid_clean
                    and _strict_str_id(r.get("tool")).casefold() == tool_clean
                    and (_strict_str_id(r.get("turn_fp")) == tfp_clean)
                ):
                    if r.get("pinned") is True:
                        pin_clean = True
                else:
                    kept_cid.append(r)
            records = kept_cid
        new_entry: dict[str, Any] = {
            "call_id": cid_clean,
            "tool": tool_clean,
            "last_step": step_clean,
            "turn_fp": tfp_clean,
            "csid": csid_clean,
            "ts": now,
        }
        if pin_clean:
            new_entry["pinned"] = True
        records.append(new_entry)
        if len(records) > _AGY_PRETOOL_INJECT_MAX:
            pinned_recs = [r for r in records if r.get("pinned") is True][-256:]
            unpinned = [r for r in records if r.get("pinned") is not True]
            budget = max(1, _AGY_PRETOOL_INJECT_MAX - len(pinned_recs))
            if len(unpinned) > budget and tfp_clean:
                cur_turn = [
                    r for r in unpinned if _strict_str_id(r.get("turn_fp")) == tfp_clean
                ]
                other_turn = [
                    r for r in unpinned if _strict_str_id(r.get("turn_fp")) != tfp_clean
                ]
                unpinned = (
                    (
                        (
                            other_turn[-(budget - len(cur_turn)) :]
                            if budget - len(cur_turn) > 0
                            else []
                        )
                        + cur_turn
                    )
                    if len(cur_turn) <= budget
                    else _trim_unpinned_prefer_positive(cur_turn, budget)
                )
            elif len(unpinned) > budget:
                unpinned = _trim_unpinned_prefer_positive(unpinned, budget)
            records = sorted(
                pinned_recs + unpinned, key=lambda x: float(x.get("ts") or 0.0)
            )
        _atomic_write_agy_pretool_payload(
            path,
            _encode_bounded_agy_pretool_payload(
                slot_clean, records, tfp_clean=tfp_clean
            ),
        )
    except OSError:
        return
    finally:
        _close_agy_pretool_lock_fd(lock_fd)
    _sweep_stale_agy_pretool_inject_files(path.parent, now=now)


def pin_agy_pretool_injection(slot: str, rec: Mapping[str, Any]) -> None:
    if rec.get("pinned") is True:
        return
    resolved = _resolve_agy_pretool_slot(slot)
    if resolved is None:
        return
    (slot_clean, safe_slot, path) = resolved
    lock_fd = _open_agy_pretool_lock_fd(path)
    if lock_fd is None:
        return
    try:
        (recs, _) = _read_agy_pretool_payload(path, slot_clean, safe_slot)
        if not recs:
            return
        target_cid = _strict_str_id(rec.get("call_id"))
        target_tool = _strict_str_id(rec.get("tool")).casefold()
        target_csid = _strict_str_id(rec.get("csid"))
        target_tfp = _strict_str_id(rec.get("turn_fp"))
        target_ls = rec.get("last_step")
        changed = False
        for item in reversed(recs):
            if target_cid:
                matched_pin = (
                    _strict_str_id(item.get("call_id")) == target_cid
                    and (
                        not target_tool
                        or _strict_str_id(item.get("tool")).casefold() == target_tool
                    )
                    and (
                        not target_tfp
                        or not _strict_str_id(item.get("turn_fp"))
                        or _strict_str_id(item.get("turn_fp")) == target_tfp
                    )
                    and (
                        not target_csid
                        or _strict_str_id(item.get("csid")) == target_csid
                    )
                )
            else:
                matched_pin = (
                    _strict_str_id(item.get("call_id")) == ""
                    and _strict_str_id(item.get("tool")).casefold() == target_tool
                    and (_strict_str_id(item.get("csid")) == target_csid)
                    and (_strict_str_id(item.get("turn_fp")) == target_tfp)
                    and (item.get("last_step") == target_ls)
                )
            if matched_pin:
                item["pinned"] = True
                changed = True
                break
        if changed:
            _atomic_write_agy_pretool_payload(
                path,
                _encode_bounded_agy_pretool_payload(
                    slot_clean, recs, tfp_clean=target_tfp
                ),
            )
    except (OSError, ValueError):
        return
    finally:
        _close_agy_pretool_lock_fd(lock_fd)


def load_agy_pretool_injections(slot: str) -> list[dict[str, Any]]:
    resolved = _resolve_agy_pretool_slot(slot)
    if resolved is None:
        return []
    (slot_clean, safe_slot, path) = resolved
    (recs, st_mtime) = _read_agy_pretool_payload(path, slot_clean, safe_slot)
    if recs is None:
        return []
    now = time.time()
    out = _filter_live_agy_pretool_records(recs, now)
    if (
        not out
        and st_mtime > 0.0
        and (now - st_mtime > _AGY_PRETOOL_INJECT_SWEEP_IDLE_S)
    ):
        _unlink_stale_agy_pretool_inject_locked(path, now=now, timeout_s=0.0)
    return out


def _match_agy_pretool_injected_csid(
    records,
    *,
    call_id,
    tool,
    prev_logged_step,
    planner_step,
    generic_step,
    consumed_indices,
    turn_fp="",
    remaining_idless_for_tool=1,
    matched_out=None,
):
    if not records:
        return ""
    cid_clean = _strict_str_id(call_id)
    tool_clean = _strict_str_id(tool).casefold()
    tfp_clean = _strict_str_id(turn_fp)

    def _rec_common(r_idx, rec, want_cid):
        if r_idx in consumed_indices or _strict_str_id(rec.get("call_id")) != want_cid:
            return None
        if tool_clean and _strict_str_id(rec.get("tool")).casefold() != tool_clean:
            return None
        rec_tfp = _strict_str_id(rec.get("turn_fp"))
        if tfp_clean and rec_tfp and (rec_tfp != tfp_clean):
            return None
        raw_ls = rec.get("last_step")
        rec_ls = (
            raw_ls
            if isinstance(raw_ls, int) and (not isinstance(raw_ls, bool))
            else None
        )
        return (bool(tfp_clean and rec_tfp == tfp_clean), bool(rec_tfp), rec_ls)

    def _step_range_ok(rec_ls):
        assert planner_step is not None and generic_step is not None
        return (
            (rec_ls == prev_logged_step or planner_step <= rec_ls <= generic_step - 1)
            if prev_logged_step is not None
            else (planner_step - 1 <= rec_ls <= generic_step - 1)
        )

    def _consume_rec(r_idx):
        consumed_indices.add(r_idx)
        rec = records[r_idx]
        if matched_out is not None:
            matched_out.append(dict(rec))
        return _strict_str_id(rec.get("csid"))

    if cid_clean:
        for r_idx in range(len(records) - 1, -1, -1):
            cm = _rec_common(r_idx, records[r_idx], cid_clean)
            if cm is None:
                continue
            (has_turn_corr, _has_rec_tfp, c_rec_ls) = cm
            has_step_corr = False
            if c_rec_ls is not None:
                if planner_step is not None and generic_step is not None:
                    if not _step_range_ok(c_rec_ls):
                        continue
                    has_step_corr = True
                elif not has_turn_corr:
                    continue
            if has_turn_corr or has_step_corr:
                return _consume_rec(r_idx)
        return ""
    eligible_idxs = []
    for r_idx, rec in enumerate(records):
        cm = _rec_common(r_idx, rec, "")
        if cm is None:
            continue
        (has_idless_turn, has_rec_tfp, rec_ls) = cm
        if (
            not tfp_clean
            and has_rec_tfp
            and (rec_ls is None)
            and (rec.get("pinned") is not True)
            and (planner_step is not None or generic_step is not None)
        ):
            continue
        has_idless_step = False
        if rec_ls is None:
            if planner_step is not None and generic_step is not None:
                if not (
                    planner_step <= 2
                    and (prev_logged_step is None or prev_logged_step <= 1)
                ):
                    continue
                if not has_rec_tfp or has_idless_turn:
                    has_idless_step = True
        elif planner_step is not None and generic_step is not None:
            if not _step_range_ok(rec_ls):
                continue
            has_idless_step = True
        elif planner_step is not None or generic_step is not None:
            continue
        if has_idless_turn or has_idless_step:
            eligible_idxs.append(r_idx)
    if not eligible_idxs:
        return ""
    rem_need = max(1, int(remaining_idless_for_tool))
    if (
        planner_step is None
        and generic_step is None
        and (len(eligible_idxs) > rem_need)
    ):
        pick_pos = len(eligible_idxs) - rem_need
        for skip_idx in eligible_idxs[:pick_pos]:
            consumed_indices.add(skip_idx)
        return _consume_rec(eligible_idxs[pick_pos])
    return _consume_rec(eligible_idxs[0])


def clear_agy_turn_mint_marker(slot: str) -> None:
    """Remove any in-turn pending-mint marker for ``slot`` once a turn ends."""
    slot_clean = (slot or "").strip()
    if not slot_clean:
        return
    try:
        _agy_turn_mint_marker_path(slot_clean).unlink(missing_ok=True)
    except OSError:
        pass


_RECOVER_COMMITTED = "committed"
_RECOVER_NONE = "none"
_RECOVER_INCONCLUSIVE = "inconclusive"


class _AgyTurnOnboardInspection(NamedTuple):
    candidates: list[tuple[dict[str, Any], dict[str, str]]]
    failed_attempts: list[dict[str, Any]]
    turn_boundary_step: int | None
    corrupt_or_gapped: bool
    has_partial_eof_write: bool
    truncated_without_start: bool
    last_step: int | None
    refusal_steps: tuple[dict[str, Any], ...] = ()
    turn_fp: str = ""
    unreadable_tail: bool = False
    has_contradictory_onboard: bool = False
    has_untrusted_onboard: bool = False
    subagent_proofs: tuple[tuple[str, str], ...] = ()
    is_slot_bound_transcript: bool = False
    subagent_proof_kinds: tuple[tuple[str, str], ...] = ()


def _newest_int_step_in_lines(lines: list[bytes]) -> int | None:
    """Return the newest integer ``step_index`` from ``lines`` scanning from EOF."""
    for raw in reversed(lines):
        if not raw.strip():
            continue
        parsed = _decode_agy_transcript_line(raw)
        if parsed is None:
            continue
        step = _int_step_or_none(parsed)
        if step is not None:
            return step
    return None


def _inspect_current_turn_agy_onboards_internal(
    payload: Mapping[str, Any],
    *,
    require_slot_bound: bool = False,
    allow_unverified_transcript: bool = False,
    workspace: str | Path | None = None,
    slot_already_live: bool = False,
    in_flight_call_id: str = "",
    in_flight_tool_suffix: str = "",
    include_turn_mint_marker: bool = True,
    persist_subagent_proofs: bool = False,
) -> _AgyTurnOnboardInspection:
    """Inspect the current Antigravity turn's onboard attempts and scan completeness."""
    if _has_conflicting_agy_slot_ids(payload):
        return _AgyTurnOnboardInspection(
            candidates=[],
            failed_attempts=[],
            turn_boundary_step=None,
            corrupt_or_gapped=True,
            has_partial_eof_write=False,
            truncated_without_start=False,
            last_step=None,
        )
    conv_id = str(payload.get("conversationId") or "").strip()
    sess_id = str(payload.get("session_id") or "").strip()
    session_id = conv_id or sess_id
    if require_slot_bound and not session_id:
        return _AgyTurnOnboardInspection(
            candidates=[],
            failed_attempts=[],
            turn_boundary_step=None,
            corrupt_or_gapped=False,
            has_partial_eof_write=False,
            truncated_without_start=False,
            last_step=None,
        )
    _pre_sub_guard = (
        _snapshot_agy_clear_guard(workspace, session_id)
        if persist_subagent_proofs and session_id
        else None
    )
    tail = _read_agy_transcript_tail(
        payload,
        session_id,
        check_subagent=False,
        require_slot_bound=require_slot_bound,
        check_write_bits=True,
    )
    if tail is None:
        missing_inconc = _tail_missing_is_inconclusive(
            payload,
            session_id,
            require_slot_bound=require_slot_bound,
            workspace=workspace,
            include_turn_mint_marker=include_turn_mint_marker,
        )
        return _AgyTurnOnboardInspection(
            candidates=[],
            failed_attempts=[],
            turn_boundary_step=None,
            corrupt_or_gapped=missing_inconc,
            has_partial_eof_write=False,
            truncated_without_start=False,
            last_step=None,
            unreadable_tail=True,
        )
    lines, truncated_at_start, _is_subagent, transcript_path_used, raw_partial_eof = (
        tail
    )
    has_partial_eof_write = bool(raw_partial_eof)
    partial_eof_is_generic = raw_partial_eof == "generic" or (
        has_partial_eof_write and truncated_at_start and not lines
    )
    (
        turn_entries,
        found_turn_start,
        turn_boundary_step,
        _reached_bof,
        slice_corrupt_or_gapped,
    ) = _agy_current_turn_slice_detailed(lines, truncated_at_start=truncated_at_start)
    truncated_without_start = truncated_at_start and not found_turn_start
    cur_turn_fp = _compute_agy_turn_fp_from_lines(
        lines,
        truncated_at_start=truncated_at_start,
        turn_boundary_step=turn_boundary_step,
        found_turn_start=found_turn_start,
        transcript_path=transcript_path_used,
        has_partial_eof_write=has_partial_eof_write,
    )
    last_step: int | None = None
    for entry in reversed(turn_entries):
        cand_s = _int_step_or_none(entry)
        if cand_s is not None:
            last_step = cand_s
            break
    if last_step is None:
        last_step = _newest_int_step_in_lines(lines)

    if not turn_entries:
        return _AgyTurnOnboardInspection(
            candidates=[],
            failed_attempts=[],
            turn_boundary_step=turn_boundary_step,
            corrupt_or_gapped=slice_corrupt_or_gapped or partial_eof_is_generic,
            has_partial_eof_write=has_partial_eof_write,
            truncated_without_start=truncated_without_start,
            last_step=last_step,
            turn_fp=cur_turn_fp,
        )

    candidates: list[tuple[dict[str, Any], dict[str, str]]] = []
    failed_attempts: list[dict[str, Any]] = []
    pending_meta: dict[int, dict[str, str]] = {}
    prev_batch_step: int | None = None
    allow_stepless_single = False
    generic_idx = 0
    batch_discontinuity = False
    is_slot_bound_tx = bool(session_id) and _is_trusted_slot_bound_transcript(
        transcript_path_used, session_id
    )
    is_trusted_tx = is_slot_bound_tx or allow_unverified_transcript
    refusal_steps: list[dict[str, Any]] = []
    pending_gov_calls: dict[int, tuple[str, bool, str, str]] = {}
    last_batch_call_ids: dict[int, str] = {}
    last_batch_tool_suffixes: dict[int, str] = {}
    batch_id_to_idx: dict[str, int] = {}
    batch_dup_call_ids: set[str] = set()
    consumed_batch_slots: set[int] = set()
    batch_cand_start = 0
    batch_refusal_start = 0
    batch_failed_start = 0
    batch_sub_start = 0
    batch_sub_uuids_snap: set[str] = set()
    batch_sub_csids_snap: set[str] = set()
    batch_sub_orig_snap: dict[str, int] = {}
    batch_sub_parent_snap: dict[str, str] = {}
    batch_sub_kind_snap: dict[str, str] = {}
    batch_evicted_snap: list[bool] = []
    batch_live_so_far_snap = bool(slot_already_live)
    batch_had_driver_binding = False
    batch_saw_explicit_gen_id = False
    batch_saw_idless_gen = False
    pretool_records = (
        load_agy_pretool_injections(session_id) if is_slot_bound_tx else []
    )
    rem_idless_by_tool: dict[str, int] = {}
    if pretool_records:
        for pre_ent in turn_entries:
            if pre_ent.get("type") == "PLANNER_RESPONSE":
                pre_rc = pre_ent.get("tool_calls")
                if isinstance(pre_rc, list):
                    for pre_c in pre_rc:
                        if isinstance(pre_c, Mapping) and not _strict_str_id(
                            pre_c.get("id") or pre_c.get("toolUseId")
                        ):
                            (p_is_g, p_sent, p_auto) = _agy_governance_call_sent_csid(
                                pre_c
                            )
                            if p_is_g and p_auto and (not p_sent):
                                p_suf = _agy_extract_planner_gov_tool_suffix(
                                    pre_c
                                ).casefold()
                                rem_idless_by_tool[p_suf] = (
                                    rem_idless_by_tool.get(p_suf, 0) + 1
                                )
    consumed_pretool_idxs: set[int] = set()
    last_logged_step: int | None = turn_boundary_step
    batch_prev_logged_step: int | None = turn_boundary_step
    batch_planner_step: int | None = None
    turn_seq = 0
    planner_batch_id = 0
    saw_contradictory_onboard = False
    saw_untrusted_onboard = False
    active_csid_cache = ""
    active_csid_dirty = False
    has_live_slot_so_far = bool(slot_already_live)
    turn_subagent_uuids: set[str] = set()
    turn_subagent_csids: set[str] = set()
    turn_subagent_pairs: list[tuple[str, str, int, str, str]] = []
    turn_subagent_origin_seq: dict[str, int] = {}
    turn_subagent_parent: dict[str, str] = {}
    turn_subagent_kind: dict[str, str] = {}
    persisted_subagent_uuids: set[str] = set()
    persisted_subagent_csid_shas: set[str] = set()
    persisted_subagent_kinds: dict[str, str] = {}
    drv_auth_uuid = ""
    drv_auth_csid = ""
    _drv_rec: dict[str, Any] = {}
    if is_slot_bound_tx and session_id:
        try:
            from _session_lookup import (
                load_all_subagent_proof_entries,
                load_authoritative_session_for_hook,
            )

            _drv_rec = (
                load_authoritative_session_for_hook(
                    workspace or Path.cwd(), json.dumps({"conversationId": session_id})
                )
                or {}
            )
            drv_auth_uuid = _strict_str_id(_drv_rec.get("uuid"))
            drv_auth_csid = _strict_str_id(_drv_rec.get("client_session_id"))
            _drv_csid_sha = (
                hashlib.sha256(drv_auth_csid.encode("utf-8")).hexdigest()[:32]
                if drv_auth_csid
                else ""
            )
            for _psh, (_pu, _pkd) in load_all_subagent_proof_entries(
                session_id
            ).items():
                if (not drv_auth_uuid or _pu != drv_auth_uuid) and (
                    not _drv_csid_sha or _psh != _drv_csid_sha
                ):
                    persisted_subagent_csid_shas.add(_psh)
                    if _pu:
                        persisted_subagent_uuids.add(_pu)
                        persisted_subagent_kinds[_pu] = _pkd
        except Exception:
            pass

    def _has_binding_pending(
        pm: Mapping[int, Mapping[str, str]], *, include_named_lookup: bool = True
    ) -> bool:
        for m in pm.values():
            if m.get("uuid_only_lookup") == "1" or m.get("subagent_mint") == "1":
                continue
            if not include_named_lookup and m.get("readonly_lookup") == "1":
                continue
            if has_live_slot_so_far and m.get("bare_identity") == "1":
                continue
            return True
        return False

    def _reset_agy_turn_batch() -> None:
        nonlocal \
            batch_discontinuity, \
            batch_had_driver_binding, \
            batch_saw_explicit_gen_id, \
            batch_saw_idless_gen
        if _has_binding_pending(pending_meta):
            batch_discontinuity = True
        pending_meta.clear()
        pending_gov_calls.clear()
        last_batch_call_ids.clear()
        last_batch_tool_suffixes.clear()
        batch_id_to_idx.clear()
        batch_dup_call_ids.clear()
        consumed_batch_slots.clear()
        batch_had_driver_binding = False
        batch_saw_explicit_gen_id = False
        batch_saw_idless_gen = False

    def _abort_agy_batch_on_id_conflict() -> None:
        nonlocal \
            batch_discontinuity, \
            saw_contradictory_onboard, \
            active_csid_dirty, \
            prev_batch_step, \
            has_live_slot_so_far
        had_batch_effects = (
            batch_had_driver_binding
            or _has_binding_pending(pending_meta, include_named_lookup=True)
            or len(candidates) > batch_cand_start
            or len(refusal_steps) > batch_refusal_start
            or len(turn_subagent_pairs) > batch_sub_start
            or len(failed_attempts) > batch_failed_start
            or any(
                bool(c.get("_superseded_by_in_turn_eviction")) != was_ev
                for (c, _), was_ev in zip(candidates[:batch_cand_start], batch_evicted_snap)
            )
        )
        del candidates[batch_cand_start:]
        for (prev_c, _), was_ev in zip(candidates, batch_evicted_snap):
            if was_ev:
                prev_c["_superseded_by_in_turn_eviction"] = True
            else:
                prev_c.pop("_superseded_by_in_turn_eviction", None)
        del refusal_steps[batch_refusal_start:]
        del failed_attempts[batch_failed_start:]
        del turn_subagent_pairs[batch_sub_start:]
        turn_subagent_uuids.clear()
        turn_subagent_uuids.update(batch_sub_uuids_snap)
        turn_subagent_csids.clear()
        turn_subagent_csids.update(batch_sub_csids_snap)
        turn_subagent_origin_seq.clear()
        turn_subagent_origin_seq.update(batch_sub_orig_snap)
        turn_subagent_parent.clear()
        turn_subagent_parent.update(batch_sub_parent_snap)
        turn_subagent_kind.clear()
        turn_subagent_kind.update(batch_sub_kind_snap)
        has_live_slot_so_far = batch_live_so_far_snap
        if had_batch_effects:
            batch_discontinuity = True
            saw_contradictory_onboard = True
            active_csid_dirty = True
        _reset_agy_turn_batch()
        prev_batch_step = None

    def _record_turn_sub_pair(
        su: str, sc: str, origin_seq: int, sub_parent: str = "", sub_kind: str = "child"
    ) -> None:
        known_u = {
            u
            for u in (
                drv_auth_uuid,
                *(_strict_str_id(cd.get("uuid")) for (cd, _) in candidates),
            )
            if u
        }
        known_c = {
            c
            for c in (
                drv_auth_csid,
                *(
                    _strict_str_id(cd.get("client_session_id"))
                    for (cd, _) in candidates
                ),
            )
            if c
        }
        if su and sc and (su not in known_u) and (sc not in known_c):
            turn_subagent_uuids.add(su)
            turn_subagent_csids.add(sc)
            turn_subagent_origin_seq.setdefault(su, origin_seq)
            eff_sk = turn_subagent_kind.setdefault(
                su, "co_resident" if sub_kind == "co_resident" else "child"
            )
            if sub_parent and su not in turn_subagent_parent:
                turn_subagent_parent[su] = sub_parent
            turn_subagent_pairs.append(
                (
                    sc,
                    su,
                    turn_subagent_origin_seq[su],
                    turn_subagent_parent.get(su, ""),
                    eff_sk,
                )
            )

    for entry in turn_entries:
        step_type = entry.get("type")
        entry_step_int = _int_step_or_none(entry)
        prev_logged_for_entry = last_logged_step
        if entry_step_int is not None:
            last_logged_step = entry_step_int
        if step_type == "PLANNER_RESPONSE":
            planner_batch_id += 1
            batch_prev_logged_step = prev_logged_for_entry
            batch_planner_step = entry_step_int
            _reset_agy_turn_batch()
            batch_cand_start = len(candidates)
            batch_refusal_start = len(refusal_steps)
            batch_failed_start = len(failed_attempts)
            batch_sub_start = len(turn_subagent_pairs)
            batch_sub_uuids_snap = set(turn_subagent_uuids)
            batch_sub_csids_snap = set(turn_subagent_csids)
            batch_sub_orig_snap = dict(turn_subagent_origin_seq)
            batch_sub_parent_snap = dict(turn_subagent_parent)
            batch_sub_kind_snap = dict(turn_subagent_kind)
            batch_evicted_snap = [
                bool(c_prev.get("_superseded_by_in_turn_eviction"))
                for (c_prev, _) in candidates
            ]
            batch_live_so_far_snap = has_live_slot_so_far
            pending_meta = _agy_driver_onboard_call_meta(entry, include_subagents=True)
            batch_had_driver_binding = _has_binding_pending(
                pending_meta, include_named_lookup=True
            )
            raw_calls = entry.get("tool_calls")
            if isinstance(raw_calls, list):
                for c_i, c_obj in enumerate(raw_calls):
                    if isinstance(c_obj, Mapping):
                        cid_v = _strict_str_id(
                            c_obj.get("id") or c_obj.get("toolUseId")
                        )
                        if cid_v:
                            last_batch_call_ids[c_i] = cid_v
                            if cid_v in batch_id_to_idx:
                                batch_dup_call_ids.add(cid_v)
                            else:
                                batch_id_to_idx[cid_v] = c_i
                        suf_v = _agy_extract_planner_gov_tool_suffix(c_obj)
                        if suf_v:
                            last_batch_tool_suffixes[c_i] = suf_v
                        (is_gov, sent_csid, auto_inj) = _agy_governance_call_sent_csid(
                            c_obj
                        )
                        if is_gov:
                            pending_gov_calls[c_i] = (sent_csid, auto_inj, cid_v, suf_v)
            generic_idx = 0
            allow_stepless_single = False
            has_tracked = bool(pending_meta or pending_gov_calls)
            prev_batch_step = entry_step_int if has_tracked else None
            if has_tracked and prev_batch_step is None:
                if isinstance(raw_calls, list) and len(raw_calls) == 1:
                    allow_stepless_single = True
                else:
                    _reset_agy_turn_batch()
            continue
        if pending_meta or pending_gov_calls:
            if allow_stepless_single:
                allow_stepless_single = False
                if step_type != "GENERIC" or entry_step_int is not None:
                    _reset_agy_turn_batch()
            elif (
                step_type not in ("GENERIC", "SYSTEM_MESSAGE")
                or prev_batch_step is None
                or entry_step_int != prev_batch_step + 1
            ):
                _reset_agy_turn_batch()
                prev_batch_step = None
            else:
                prev_batch_step = entry_step_int
        if step_type == "GENERIC":
            turn_seq += 1
            gen_call_id = _strict_str_id(
                entry.get("tool_call_id")
                or entry.get("toolCallId")
                or entry.get("tool_use_id")
                or entry.get("toolUseId")
                or entry.get("call_id")
            )
            slot_idx: int | None = generic_idx
            if gen_call_id:
                if batch_saw_idless_gen or gen_call_id in batch_dup_call_ids:
                    _abort_agy_batch_on_id_conflict()
                    slot_idx = None
                elif gen_call_id in batch_id_to_idx:
                    cand_slot_idx = batch_id_to_idx[gen_call_id]
                    if cand_slot_idx in consumed_batch_slots:
                        _abort_agy_batch_on_id_conflict()
                        slot_idx = None
                    else:
                        slot_idx = cand_slot_idx
                        consumed_batch_slots.add(slot_idx)
                        batch_saw_explicit_gen_id = True
                elif pending_meta or pending_gov_calls or last_batch_call_ids:
                    _abort_agy_batch_on_id_conflict()
                    slot_idx = None
            elif slot_idx is not None:
                if batch_saw_explicit_gen_id or slot_idx in consumed_batch_slots:
                    _abort_agy_batch_on_id_conflict()
                    slot_idx = None
                elif pending_meta or pending_gov_calls or last_batch_call_ids:
                    consumed_batch_slots.add(slot_idx)
                    batch_saw_idless_gen = True
            gov_call_info = (
                pending_gov_calls.pop(slot_idx, None) if slot_idx is not None else None
            )
            is_gov_call = gov_call_info is not None
            (explicit_sent_csid, auto_injects_csid, gov_call_id, gov_tool_suf) = (
                gov_call_info if gov_call_info is not None else ("", False, "", "")
            )
            observed_injected_csid = ""
            matched_pretool_list: list[dict[str, Any]] = []
            if (
                is_gov_call
                and auto_injects_csid
                and (not explicit_sent_csid)
                and pretool_records
            ):
                suf_key = gov_tool_suf.casefold()
                rem_k = rem_idless_by_tool.get(suf_key, 1) if not gov_call_id else 1
                observed_injected_csid = _match_agy_pretool_injected_csid(
                    pretool_records,
                    call_id=gov_call_id,
                    tool=gov_tool_suf,
                    prev_logged_step=batch_prev_logged_step,
                    planner_step=batch_planner_step,
                    generic_step=entry_step_int,
                    consumed_indices=consumed_pretool_idxs,
                    turn_fp=cur_turn_fp,
                    remaining_idless_for_tool=rem_k,
                    matched_out=matched_pretool_list,
                )
                if not gov_call_id and suf_key in rem_idless_by_tool:
                    rem_idless_by_tool[suf_key] = max(0, rem_k - 1)
            call_meta = (
                pending_meta.pop(slot_idx, None) if slot_idx is not None else None
            )
            dead_objs: list[dict[str, Any]] = []
            if (
                is_gov_call
                and entry.get("status") not in ("RUNNING", "ERROR")
                and (not entry.get("error"))
            ):
                (dead_objs, _) = _extract_agy_generic_dead_binding_objs(
                    entry, transcript_path_used
                )
            if (
                dead_objs
                and observed_injected_csid
                and matched_pretool_list
                and is_slot_bound_tx
            ):
                pin_agy_pretool_injection(session_id, matched_pretool_list[0])
            if (
                dead_objs
                and candidates
                and any(
                    (
                        not p_c.get("_superseded_by_in_turn_eviction")
                        for (p_c, _) in candidates
                    )
                )
            ):
                if active_csid_dirty:
                    (cur_resolved, _) = resolve_agy_turn_candidates(
                        candidates,
                        current={},
                        slot=session_id,
                        _ignore_attached_refusals=True,
                    )
                    active_csid_cache = (
                        ""
                        if cur_resolved is None
                        or cur_resolved.get("prior_process") is True
                        else _strict_str_id(cur_resolved.get("client_session_id"))
                    )
                    if not active_csid_cache and (
                        cur_resolved is None
                        or cur_resolved.get("prior_process") is not True
                    ):
                        for p_c, p_m in reversed(candidates):
                            if (
                                not p_c.get("_superseded_by_in_turn_eviction")
                                and p_m.get("readonly_lookup") != "1"
                            ):
                                active_csid_cache = _strict_str_id(
                                    p_c.get("client_session_id")
                                )
                                if active_csid_cache:
                                    break
                    active_csid_dirty = False
                evicted_csids = _evicted_candidate_csids_from_generic(
                    entry,
                    candidates,
                    explicit_sent_csid=explicit_sent_csid,
                    active_csid=active_csid_cache,
                    auto_injects_csid=auto_injects_csid,
                    observed_injected_csid=observed_injected_csid,
                    current_batch_id=planner_batch_id,
                    preparsed_objs=dead_objs,
                )
                if evicted_csids:
                    for prev_cand, _ in candidates:
                        if (
                            _strict_str_id(prev_cand.get("client_session_id"))
                            in evicted_csids
                        ):
                            prev_cand["_superseded_by_in_turn_eviction"] = True
                    active_csid_dirty = True
                    if not slot_already_live and all(
                        (
                            bool(p_c.get("_superseded_by_in_turn_eviction"))
                            for (p_c, _) in candidates
                        )
                    ):
                        has_live_slot_so_far = False
            if dead_objs and is_slot_bound_tx:
                refusal_steps.append(
                    {
                        "turn_seq": turn_seq,
                        "batch_id": planner_batch_id,
                        "objs": dead_objs,
                        "explicit_sent_csid": explicit_sent_csid,
                        "auto_injects_csid": auto_injects_csid,
                        "observed_injected_csid": observed_injected_csid,
                        "step_at": _extract_agy_step_timestamp_iso(entry),
                    }
                )
            if call_meta is not None:
                if call_meta.get("subagent_mint") == "1":
                    if (
                        is_trusted_tx
                        and (not _agy_entry_has_failed_status(entry))
                        and (not entry.get("error"))
                    ):
                        (_sub_c, _) = _extract_onboard_response_from_generic_detailed(
                            entry,
                            transcript_path_used,
                            fallback_csid="",
                            allow_bound_identity=False,
                        )
                        if (
                            _sub_c is not None
                            and (not _sub_c.get("_non_binding"))
                            and (_sub_c.get("_positive_mint") is True)
                            and (_sub_c.get("_is_new") is not False)
                            and (_sub_c.get("_resumed") is not True)
                        ):
                            _record_turn_sub_pair(
                                _strict_str_id(_sub_c.get("uuid")),
                                _strict_str_id(_sub_c.get("client_session_id")),
                                turn_seq,
                                _strict_str_id(call_meta.get("parent_agent_id")),
                            )
                else:
                    tool_kind = call_meta.get("tool")
                    is_ro_cand = call_meta.get("readonly_lookup") == "1"
                    is_uuid_ro = call_meta.get("uuid_only_lookup") == "1"
                    needs_slot_bound = tool_kind == "bind_session" or (
                        tool_kind == "identity"
                        and call_meta.get("legacy_identity_resume") != "1"
                    )
                    if entry.get("status") == "RUNNING":
                        if not is_uuid_ro:
                            batch_discontinuity = True
                    elif not is_trusted_tx or (
                        needs_slot_bound and not is_slot_bound_tx
                    ):
                        if not is_uuid_ro:
                            if (
                                is_ro_cand
                                and (not _agy_entry_has_failed_status(entry))
                                and (not entry.get("error"))
                            ):
                                (_untr_sp, _untr_txt) = _read_agy_full_spilled_text(
                                    str(entry.get("content") or ""),
                                    transcript_path_used,
                                )
                                if _untr_sp and _untr_txt is None:
                                    saw_untrusted_onboard = True
                                else:
                                    (_untr_c, _untr_bad) = (
                                        _extract_onboard_response_from_generic_detailed(
                                            entry,
                                            transcript_path_used,
                                            fallback_csid="",
                                            allow_bound_identity=False,
                                        )
                                    )
                                    if _untr_bad or (
                                        _untr_c is not None
                                        and _untr_c.get("_positive_mint") is True
                                    ):
                                        saw_untrusted_onboard = True
                            else:
                                saw_untrusted_onboard = True
                    else:
                        (ob_is_spilled, ob_spilled_text) = _read_agy_full_spilled_text(
                            str(entry.get("content") or ""), transcript_path_used
                        )
                        ob_contradictory = False
                        if ob_is_spilled and ob_spilled_text is None:
                            if not is_uuid_ro:
                                batch_discontinuity = True
                            candidate = None
                        else:
                            is_trusted_bind = (
                                tool_kind == "bind_session" and is_slot_bound_tx
                            )
                            fb_csid_ob = (
                                _strict_str_id(call_meta.get("requested_csid"))
                                if is_trusted_bind
                                else ""
                            )
                            (candidate, ob_contradictory) = (
                                _extract_onboard_response_from_generic_detailed(
                                    entry,
                                    transcript_path_used,
                                    fallback_csid=fb_csid_ob,
                                    allow_bound_identity=is_trusted_bind,
                                )
                            )
                            if candidate is not None and (
                                not _agy_cand_matches_requested_ids(
                                    candidate, call_meta
                                )
                            ):
                                ob_contradictory = True
                                candidate = None
                            if ob_contradictory and (not is_uuid_ro):
                                batch_discontinuity = True
                                saw_contradictory_onboard = True
                        if is_ro_cand and not (
                            candidate is not None
                            and (not candidate.get("_non_binding"))
                            and (
                                candidate.get("_positive_mint") is True
                                or (
                                    is_uuid_ro
                                    and (
                                        candidate.get("_resumed") is True
                                        or candidate.get("_server_proven_identity")
                                        is True
                                    )
                                )
                            )
                        ):
                            candidate = None
                        if candidate is not None:
                            _cu_chk = _strict_str_id(candidate.get("uuid"))
                            _cc_chk = _strict_str_id(candidate.get("client_session_id"))
                            _rc_chk = _strict_str_id(call_meta.get("requested_csid"))
                            _in_turn_sub = bool(
                                (_cu_chk and _cu_chk in turn_subagent_uuids)
                                or (_cc_chk and _cc_chk in turn_subagent_csids)
                                or (_rc_chk and _rc_chk in turn_subagent_csids)
                            )
                            _persisted_sub = bool(
                                candidate.get("_positive_mint") is not True
                                and (
                                    (_cu_chk and _cu_chk in persisted_subagent_uuids)
                                    or (
                                        _cc_chk
                                        and hashlib.sha256(
                                            _cc_chk.encode("utf-8")
                                        ).hexdigest()[:32]
                                        in persisted_subagent_csid_shas
                                    )
                                    or (
                                        _rc_chk
                                        and hashlib.sha256(
                                            _rc_chk.encode("utf-8")
                                        ).hexdigest()[:32]
                                        in persisted_subagent_csid_shas
                                    )
                                )
                            )
                            if _in_turn_sub or _persisted_sub:
                                _confirmed_sub_rot = (
                                    (
                                        candidate.get("_bound_ok") is True
                                        and bool(_rc_chk)
                                        and _cc_chk == _rc_chk
                                    )
                                    if tool_kind == "bind_session"
                                    else (
                                        tool_kind == "identity"
                                        and candidate.get("_server_proven_identity")
                                        is True
                                        and (not is_ro_cand)
                                        and (
                                            not _rc_chk
                                            or _cc_chk == _rc_chk
                                            or _is_proven_identity_csid_canonicalization(
                                                _cu_chk,
                                                _cc_chk,
                                                server_proven=True,
                                                positive_mint=False,
                                            )
                                        )
                                    )
                                )
                                if (
                                    _confirmed_sub_rot
                                    and _cu_chk
                                    and _cc_chk
                                    and (
                                        _cu_chk in turn_subagent_uuids
                                        or _cu_chk in persisted_subagent_uuids
                                    )
                                    and (not candidate.get("_non_binding"))
                                    and (not candidate.get("_explicitly_unproven"))
                                    and (candidate.get("_positive_mint") is not True)
                                ):
                                    _record_turn_sub_pair(
                                        _cu_chk,
                                        _cc_chk,
                                        turn_subagent_origin_seq.get(_cu_chk, 0),
                                        sub_kind=turn_subagent_kind.get(
                                            _cu_chk,
                                            persisted_subagent_kinds.get(
                                                _cu_chk, "child"
                                            ),
                                        ),
                                    )
                                candidate = None
                        if candidate is not None:
                            candidate.update(
                                _trusted_transcript=is_trusted_tx,
                                _slot_bound_transcript=is_slot_bound_tx,
                                _turn_seq=turn_seq,
                                _batch_id=planner_batch_id,
                                _turn_refusal_steps=refusal_steps,
                            )
                            candidates.append((candidate, call_meta))
                            active_csid_dirty = True
                            if not candidate.get("_non_binding") and (
                                not candidate.get("_explicitly_unproven")
                            ):
                                has_live_slot_so_far = True
                        elif (
                            not (ob_is_spilled and ob_spilled_text is None)
                            and (not ob_contradictory)
                            and (not is_ro_cand)
                        ):
                            failed_attempts.append(
                                {
                                    "call_id": call_meta.get("call_id", ""),
                                    "tool": call_meta.get("tool", ""),
                                    "step_index": entry.get("step_index"),
                                }
                            )
                if not pending_meta and not pending_gov_calls:
                    prev_batch_step = None
            generic_idx += 1
    if has_partial_eof_write and (partial_eof_is_generic or bool(pending_gov_calls)):
        batch_discontinuity = True
    eof_inc_named = bool(generic_idx > 0 or has_partial_eof_write)
    if _has_binding_pending(pending_meta, include_named_lookup=eof_inc_named):
        trailing_self_idx: int | None = None
        clean_if_id = _strict_str_id(in_flight_call_id)
        clean_if_suf = _strict_str_id(in_flight_tool_suffix).casefold()
        if not has_partial_eof_write and (clean_if_id or clean_if_suf):
            if clean_if_id:
                for c_idx, cid_val in last_batch_call_ids.items():
                    if c_idx >= generic_idx and cid_val == clean_if_id:
                        trailing_self_idx = c_idx
                        break
            if trailing_self_idx is None and clean_if_suf:
                matching_indices = [
                    c_idx
                    for (c_idx, suf_v) in last_batch_tool_suffixes.items()
                    if c_idx >= generic_idx
                    and suf_v == clean_if_suf
                    and (not clean_if_id or c_idx not in last_batch_call_ids)
                ]
                if matching_indices:
                    trailing_self_idx = max(matching_indices)
        if trailing_self_idx is not None:
            if _has_binding_pending(
                {k: v for (k, v) in pending_meta.items() if k != trailing_self_idx},
                include_named_lookup=eof_inc_named,
            ):
                batch_discontinuity = True
        else:
            batch_discontinuity = True
    in_turn_sub_out: list[tuple[str, str]] = []
    if (
        is_slot_bound_tx
        and session_id
        and not (slice_corrupt_or_gapped or batch_discontinuity)
    ):
        _accepted_drv_pairs: set[tuple[str, str]] = set()
        _resolved_drv: dict[str, Any] | None = None
        _drv_inherited = bool(_drv_rec.get("prior_process") is True)
        if not _drv_inherited and drv_auth_uuid and drv_auth_csid:
            try:
                from _session_lookup import resolve_proof_session_file
                from binding_activity import is_idle as _agy_drv_is_idle

                _dp = resolve_proof_session_file(session_id)
                if _dp is not None and _agy_drv_is_idle(
                    _dp, session_id, drv_auth_uuid, drv_auth_csid
                ):
                    _drv_inherited = True
            except Exception:
                pass
        try:
            (_resolved_drv, _) = resolve_agy_turn_candidates(
                candidates,
                current=_drv_rec,
                inherited=_drv_inherited,
                slot=session_id,
                truncated_without_start=truncated_without_start,
                refusal_steps=refusal_steps,
                accepted_driver_pairs_out=_accepted_drv_pairs,
            )
        except Exception:
            pass
        _drv_evicted_unreplaced = bool(
            _resolved_drv is not None and _resolved_drv.get("prior_process") is True
        )
        _final_drv_u = {
            u for u in (drv_auth_uuid, *(du for (_, du) in _accepted_drv_pairs)) if u
        }
        _final_drv_c = {
            c for c in (drv_auth_csid, *(dc for (dc, _) in _accepted_drv_pairs)) if c
        }
        for cd_anc, cm_anc in reversed(candidates):
            if (
                cd_anc.get("_non_binding")
                or cd_anc.get("_explicitly_unproven")
                or cd_anc.get("_lineage_rejected")
            ):
                continue
            _anc_u = _strict_str_id(cd_anc.get("uuid"))
            _anc_c = _strict_str_id(cd_anc.get("client_session_id"))
            if _anc_u and _anc_u in _final_drv_u:
                if _anc_c:
                    _final_drv_c.add(_anc_c)
                    _accepted_drv_pairs.add((_anc_c, _anc_u))
                _anc_p = _strict_str_id(cm_anc.get("parent_agent_id"))
                if (
                    _anc_p
                    and cm_anc.get("spawn_reason") in _AGY_DELIBERATE_SWITCH_REASONS
                ):
                    _final_drv_u.add(_anc_p)
        _ref_seqs = [
            int(r.get("turn_seq") or 0)
            for r in refusal_steps
            if isinstance(r.get("turn_seq"), int)
            and not isinstance(r.get("turn_seq"), bool)
        ]
        _tenure_u = "" if _drv_inherited else drv_auth_uuid
        _tenure_min_seq = 0
        _first_final_seq = 0
        for cd_t, _cm_t in candidates:
            _tu = _strict_str_id(cd_t.get("uuid"))
            _tc = _strict_str_id(cd_t.get("client_session_id"))
            if _tu and ((_tc, _tu) in _accepted_drv_pairs):
                _tseq = int(cd_t.get("_turn_seq") or 0)
                _tp = _strict_str_id(_cm_t.get("parent_agent_id"))
                _is_fresh_t = bool(
                    cd_t.get("_positive_mint") is True
                    or cd_t.get("_identity_status") == "created"
                    or (
                        _cm_t.get("tool") in ("onboard", "start_session")
                        and cd_t.get("_is_new") is not False
                    )
                )
                _had_earlier_other = any(
                    (
                        _strict_str_id(cd_e.get("uuid")) not in ("", _tu)
                        and int(cd_e.get("_turn_seq") or 0) < _tseq
                        and (not cd_e.get("_non_binding"))
                        and (not cd_e.get("_explicitly_unproven"))
                        and (not cd_e.get("_lineage_rejected"))
                        and cm_e.get("readonly_lookup") != "1"
                        and not (
                            cm_e.get("spawn_reason")
                            in ("subagent", "dispatch", "dialectic_reviewer")
                            and not _strict_str_id(cm_e.get("parent_agent_id"))
                        )
                        for (cd_e, cm_e) in candidates
                    )
                )
                if (_tenure_u and _tu != _tenure_u) or (
                    _is_fresh_t
                    and (
                        (_tp and _tp != _tu)
                        or _had_earlier_other
                        or any((0 < rs < _tseq for rs in _ref_seqs))
                    )
                ):
                    _tenure_min_seq = max(_tenure_min_seq, _tseq)
                if not _first_final_seq or _tu != _tenure_u:
                    _first_final_seq = _tseq
                _tenure_u = _tu
        in_turn_sub_kinds_out: list[tuple[str, str]] = []
        _raw_sub_pairs = list(turn_subagent_pairs)
        for cd_s, cm_s in candidates:
            _sr_s = cm_s.get("spawn_reason")
            _tl_s = cm_s.get("tool")
            if (
                cd_s.get("_positive_mint") is True
                and (not cd_s.get("_non_binding"))
                and (not cd_s.get("_lineage_rejected"))
                and (
                    _sr_s
                    in ("dispatch", "dialectic_reviewer", "explicit", "compaction")
                    or bool(cm_s.get("parent_agent_id"))
                    or (
                        _tl_s == "identity"
                        and cm_s.get("bare_identity") != "1"
                        and cm_s.get("uuid_only_lookup") != "1"
                    )
                )
            ):
                _sc_cand = _strict_str_id(cd_s.get("client_session_id"))
                _su_cand = _strict_str_id(cd_s.get("uuid"))
                if (_sc_cand, _su_cand) not in _accepted_drv_pairs:
                    _sk_cand = (
                        "child"
                        if _sr_s in ("subagent", "dispatch", "dialectic_reviewer")
                        else "co_resident"
                    )
                    _raw_sub_pairs.append(
                        (
                            _sc_cand,
                            _su_cand,
                            int(cd_s.get("_turn_seq") or 0),
                            _strict_str_id(cm_s.get("parent_agent_id")),
                            _sk_cand,
                        )
                    )
        if not _drv_evicted_unreplaced:
            for _psc, _psu, _pseq, _psub_p, _psub_k in _raw_sub_pairs:
                if (
                    _psc
                    and _psu
                    and (_pseq >= _tenure_min_seq)
                    and (
                        not (
                            _psub_p
                            and _tenure_u
                            and _first_final_seq > 0
                            and _pseq < _first_final_seq
                            and _psub_p != _tenure_u
                        )
                    )
                    and (_psu not in _final_drv_u)
                    and (_psc not in _final_drv_c)
                ):
                    in_turn_sub_out.append((_psc, _psu))
                    in_turn_sub_kinds_out.append((_psc, _psub_k))
        if (
            persist_subagent_proofs
            and in_turn_sub_out
            and (not _tenure_u or _tenure_u == drv_auth_uuid)
        ):
            _persist_agy_subagent_proofs_guarded(
                _pre_sub_guard,
                session_id,
                in_turn_sub_out,
                kinds=dict(in_turn_sub_kinds_out),
            )
    else:
        in_turn_sub_kinds_out = []
    return _AgyTurnOnboardInspection(
        candidates=candidates,
        failed_attempts=failed_attempts,
        turn_boundary_step=turn_boundary_step,
        corrupt_or_gapped=slice_corrupt_or_gapped or batch_discontinuity,
        has_partial_eof_write=has_partial_eof_write,
        truncated_without_start=truncated_without_start,
        last_step=last_step,
        refusal_steps=tuple(refusal_steps),
        turn_fp=cur_turn_fp,
        has_contradictory_onboard=saw_contradictory_onboard,
        has_untrusted_onboard=saw_untrusted_onboard,
        subagent_proofs=tuple(in_turn_sub_out),
        is_slot_bound_transcript=is_slot_bound_tx,
        subagent_proof_kinds=tuple(in_turn_sub_kinds_out),
    )


def inspect_current_turn_agy_onboards(
    payload: Mapping[str, Any],
    *,
    require_slot_bound: bool = False,
    require_complete_turn: bool = False,
) -> tuple[
    list[tuple[dict[str, Any], dict[str, str]]],
    list[dict[str, Any]],
    int | None,
]:
    """Return ``(succeeded_candidates, failed_attempts, turn_boundary_step)`` for the current agy turn."""
    info = _inspect_current_turn_agy_onboards_internal(
        payload,
        require_slot_bound=require_slot_bound,
        allow_unverified_transcript=not require_slot_bound,
    )
    if require_complete_turn and (
        info.truncated_without_start
        or info.corrupt_or_gapped
        or info.has_partial_eof_write
    ):
        return [], [], None
    return info.candidates, info.failed_attempts, info.turn_boundary_step


def find_current_turn_agy_onboards(
    payload: Mapping[str, Any],
) -> tuple[list[tuple[dict[str, Any], dict[str, str]]], int | None]:
    """Return chronological ``(candidates, turn_boundary_step)`` for the current agy turn."""
    candidates, _failed, turn_boundary_step = inspect_current_turn_agy_onboards(payload)
    return candidates, turn_boundary_step


def resolve_agy_turn_candidates(
    candidates: list[tuple[dict[str, Any], dict[str, str]]],
    *,
    current: Mapping[str, Any] | None = None,
    inherited: bool = False,
    slot: str = "",
    truncated_without_start: bool = False,
    refusal_steps: Sequence[Mapping[str, Any]] = (),
    return_in_turn_eviction: bool = False,
    _ignore_attached_refusals: bool = False,
    accepted_driver_pairs_out: set[tuple[str, str]] | None = None,
) -> tuple[dict[str, Any] | None, bool]:
    """Apply chronological agy slot-binding rules to current-turn candidates.

    Shared by Stop transcript recovery and PreToolUse Turn-1 fallback so both
    paths select the exact same binding after initial mints, same-UUID resumes,
    and declared lineage switches while ignoring unparented duplicate mints.
    Returns ``(chosen_state_or_None, matched_existing)``.
    """
    state = dict(current or {})
    state_uuid = _strict_str_id(state.get("uuid"))
    state_csid = _strict_str_id(state.get("client_session_id"))
    initial_uuid = state_uuid
    initial_csid = state_csid
    state_inherited = bool(inherited)
    initial_cache_was_usable = bool(
        state_uuid and state_csid and state.get("prior_process") is not True
    )
    initial_was_live = bool(initial_cache_was_usable and not state_inherited)
    initial_bound_ts = (
        _parse_iso_timestamp_s(state.get("bound_at") or state.get("cache_bound_at"))
        if initial_cache_was_usable
        else None
    )
    initial_is_auto_origin = bool(
        initial_cache_was_usable
        and _strict_str_id(state.get("onboard_origin"))
        in ("harness_backstop", "orchestrated_resume")
    )
    effective_refusals: Sequence[Mapping[str, Any]] = refusal_steps
    if not effective_refusals and (not _ignore_attached_refusals):
        for cand_item, _ in candidates:
            attached_refs = cand_item.get("_turn_refusal_steps")
            if isinstance(attached_refs, (list, tuple)) and attached_refs:
                effective_refusals = attached_refs
                break
    initial_state_seq = 0
    initial_state_batch_id = 0
    cached_bound_at_str = _strict_str_id(state.get("bound_at"))
    if initial_cache_was_usable:
        for init_cand, init_meta in candidates:
            if (
                init_cand.get("_trusted_transcript", True) is not True
                or init_cand.get("_superseded_by_in_turn_eviction")
                or init_cand.get("_non_binding")
                or init_cand.get("_explicitly_unproven")
                or init_cand.get("_lineage_rejected")
            ):
                continue
            init_tool = _strict_str_id(init_meta.get("tool"))
            raw_ib_at = _strict_str_id(init_cand.get("_step_bound_at"))
            if init_tool == "bind_session":
                if (
                    init_cand.get("_slot_bound_transcript", True) is not True
                    or init_cand.get("_bound_ok") is not True
                    or (not cached_bound_at_str)
                    or (raw_ib_at != cached_bound_at_str)
                ):
                    continue
            else:
                if (
                    init_tool == "identity"
                    and init_meta.get("legacy_identity_resume") != "1"
                    and (init_cand.get("_slot_bound_transcript", True) is not True)
                ):
                    continue
                init_parent = _strict_str_id(init_meta.get("parent_agent_id"))
                is_fresh_creation = bool(
                    init_cand.get("_positive_mint") is True
                    or init_cand.get("_identity_status") == "created"
                    or (
                        init_tool in ("onboard", "start_session")
                        and init_cand.get("_is_new") is not False
                        and bool(init_parent)
                        and (init_parent != state_uuid)
                        and (
                            init_meta.get("spawn_reason")
                            in _AGY_DELIBERATE_SWITCH_REASONS
                        )
                    )
                )
                is_committed_proven_resume = bool(
                    init_cand.get("_server_proven_identity") is True
                    and bool(cached_bound_at_str)
                    and (raw_ib_at == cached_bound_at_str)
                )
                if not (is_fresh_creation or is_committed_proven_resume):
                    continue
            if initial_bound_ts is not None and raw_ib_at:
                ib_ts = _parse_iso_timestamp_s(raw_ib_at)
                if ib_ts is not None:
                    eff_ib_cut = (
                        initial_bound_ts
                        if "." in raw_ib_at or "," in raw_ib_at
                        else float(math.floor(initial_bound_ts))
                    )
                    if ib_ts < eff_ib_cut:
                        continue
            if (
                _strict_str_id(init_cand.get("uuid")) == state_uuid
                and _strict_str_id(init_cand.get("client_session_id")) == state_csid
            ):
                raw_iseq = init_cand.get("_turn_seq")
                if isinstance(raw_iseq, int) and (not isinstance(raw_iseq, bool)):
                    if raw_iseq >= initial_state_seq:
                        initial_state_seq = raw_iseq
                        raw_ib = init_cand.get("_batch_id")
                        initial_state_batch_id = (
                            raw_ib
                            if isinstance(raw_ib, int)
                            and (not isinstance(raw_ib, bool))
                            else 0
                        )

    mutated = False
    matched_existing = False
    in_turn_evicted_seq = 0
    state_batch_id = initial_state_batch_id
    cached_host_anchor: str | None = None

    def _current_host_anchor() -> str:
        nonlocal cached_host_anchor
        if cached_host_anchor is not None:
            return cached_host_anchor
        try:
            try:
                from stale_binding import (
                    current_host_process_anchor as _agy_host_anchor,
                )
            except ModuleNotFoundError:
                from scripts.stale_binding import (
                    current_host_process_anchor as _agy_host_anchor,
                )
            cached_host_anchor = _agy_host_anchor()
        except Exception:
            cached_host_anchor = ""
        return cached_host_anchor

    def _abort_on_truncation() -> tuple[dict[str, Any] | None, bool]:
        owner_changed = bool(
            initial_uuid
            and initial_csid
            and (state_uuid != initial_uuid or state_csid != initial_csid)
        )
        if (
            (
                initial_was_live
                or initial_cache_was_usable
                or owner_changed
                or return_in_turn_eviction
            )
            and mutated
            and (state.get("prior_process") is True)
            and bool(state_uuid)
            and bool(state_csid)
        ):
            if (
                state.get("prior_process_reason") == "server_rejected"
                and _parse_iso_timestamp_s(state.get("rejected_at")) is None
            ):
                state["rejected_at"] = datetime.now(timezone.utc).isoformat()
            return (state, False)
        return (None, False)

    sorted_refusals = (
        sorted(
            effective_refusals,
            key=lambda r: int(r["turn_seq"])
            if isinstance(r.get("turn_seq"), int)
            and (not isinstance(r.get("turn_seq"), bool))
            else 0,
        )
        if effective_refusals
        else []
    )
    ref_idx = 0

    def _advance_refusals_until(cutoff_seq: int | None) -> None:
        nonlocal \
            ref_idx, \
            state, \
            state_inherited, \
            in_turn_evicted_seq, \
            state_batch_id, \
            matched_existing, \
            mutated
        if not sorted_refusals:
            return
        try:
            try:
                from stale_binding import classify_dead_binding_response
            except ModuleNotFoundError:
                from scripts.stale_binding import classify_dead_binding_response
        except Exception:
            return
        while ref_idx < len(sorted_refusals):
            ref_step = sorted_refusals[ref_idx]
            raw_rseq = ref_step.get("turn_seq")
            rseq = (
                raw_rseq
                if isinstance(raw_rseq, int) and (not isinstance(raw_rseq, bool))
                else 0
            )
            if cutoff_seq is not None and rseq >= cutoff_seq:
                break
            ref_idx += 1
            if (
                not state_uuid
                or not state_csid
                or state.get("prior_process") is True
                or (state_inherited and (not initial_cache_was_usable))
            ):
                continue
            exp_sent = _strict_str_id(ref_step.get("explicit_sent_csid"))
            ref_iso = _strict_str_id(ref_step.get("step_at"))
            ref_ts = _parse_iso_timestamp_s(ref_iso)
            if not mutated:
                if initial_state_seq > 0 and rseq <= initial_state_seq:
                    continue
                if initial_state_seq == 0 and initial_bound_ts is not None:
                    eff_bound_ts = (
                        initial_bound_ts
                        if "." in ref_iso or "," in ref_iso
                        else float(math.floor(initial_bound_ts))
                    )
                    if ref_ts is not None and ref_ts < eff_bound_ts:
                        continue
            if exp_sent:
                input_matches = exp_sent == state_csid
            else:
                raw_rb = ref_step.get("batch_id")
                ref_batch = (
                    raw_rb
                    if isinstance(raw_rb, int) and (not isinstance(raw_rb, bool))
                    else 0
                )
                same_batch = bool(state_batch_id > 0 and ref_batch == state_batch_id)
                unverifiable_auto_origin = bool(
                    not mutated
                    and initial_is_auto_origin
                    and (initial_state_seq == 0)
                    and (initial_bound_ts is None or ref_ts is None)
                )
                obs_inj = _strict_str_id(ref_step.get("observed_injected_csid"))
                input_matches = bool(
                    ref_step.get("auto_injects_csid")
                    and obs_inj
                    and (obs_inj == state_csid)
                    and (not state_inherited)
                    and (not same_batch)
                    and (not unverifiable_auto_origin)
                )
            objs = ref_step.get("objs")
            if not isinstance(objs, list):
                continue
            for obj in objs:
                if not isinstance(obj, dict):
                    continue
                if (
                    classify_dead_binding_response(
                        obj,
                        cached_csid=state_csid,
                        input_matches_cached_csid=input_matches,
                    )
                    is not None
                ):
                    raw_ev_seq = state.get("eviction_seq")
                    next_ev_seq = (
                        raw_ev_seq + 1
                        if isinstance(raw_ev_seq, int)
                        and (not isinstance(raw_ev_seq, bool))
                        else 1
                    )
                    evict_iso = _strict_str_id(ref_step.get("step_at"))
                    state = {
                        **state,
                        "continuity_token": "",
                        "eviction_seq": next_ev_seq,
                        "prior_process": True,
                        "prior_process_reason": "server_rejected",
                        "rejected_binding": f"{state_uuid}:{state_csid}",
                        "rejected_host_proc": _current_host_anchor(),
                        "rejected_at": evict_iso
                        if _parse_iso_timestamp_s(evict_iso) is not None
                        else "",
                    }
                    state_inherited = True
                    in_turn_evicted_seq = max(rseq, 1)
                    state_batch_id = 0
                    matched_existing = False
                    mutated = True
                    break

    # Evaluate candidates in chronological order so that on an unbound/idle
    # slot the FIRST valid mint binds the slot and any subsequent unparented
    # duplicate in the same turn is rejected by live-slot protection.
    non_driver_child_uuids: set[str] = set()
    non_driver_child_csids: set[str] = set()
    for candidate, meta in candidates:
        if meta.get("readonly_lookup") == "1" and not (
            not candidate.get("_non_binding")
            and (
                candidate.get("_positive_mint") is True
                or (
                    meta.get("uuid_only_lookup") == "1"
                    and (
                        candidate.get("_resumed") is True
                        or candidate.get("_server_proven_identity") is True
                    )
                )
            )
        ):
            continue
        raw_cseq = candidate.get("_turn_seq")
        cand_seq_int = (
            raw_cseq
            if isinstance(raw_cseq, int) and (not isinstance(raw_cseq, bool))
            else None
        )
        raw_cbatch = candidate.get("_batch_id")
        cand_batch_int = (
            raw_cbatch
            if isinstance(raw_cbatch, int) and (not isinstance(raw_cbatch, bool))
            else 0
        )
        if cand_seq_int is not None:
            _advance_refusals_until(cand_seq_int)
        if candidate.get("_trusted_transcript", True) is not True or (
            not effective_refusals and candidate.get("_superseded_by_in_turn_eviction")
        ):
            continue
        raw_cu = candidate.get("uuid")
        raw_cc = candidate.get("client_session_id")
        if not isinstance(raw_cu, str) or not isinstance(raw_cc, str):
            continue
        cand_uuid = raw_cu.strip()
        cand_csid = raw_cc.strip()
        if not _UUID_RE.fullmatch(cand_uuid) or not cand_csid:
            continue
        is_new = candidate.get("_is_new")
        lineage_rejected = bool(candidate.get("_lineage_rejected"))
        used_fallback_csid = bool(candidate.get("_used_fallback_csid"))
        raw_step_bound_at = _strict_str_id(candidate.get("_step_bound_at"))
        cand_step_ts = _parse_iso_timestamp_s(raw_step_bound_at)
        step_bound_at = raw_step_bound_at if cand_step_ts is not None else ""
        if not mutated and initial_cache_was_usable:
            if (
                initial_state_seq > 0
                and cand_seq_int is not None
                and (cand_seq_int < initial_state_seq)
            ):
                continue
            if (
                initial_state_seq > 0
                and cand_seq_int is not None
                and (cand_seq_int == initial_state_seq)
            ):
                if accepted_driver_pairs_out is not None and cand_csid and cand_uuid:
                    accepted_driver_pairs_out.add((cand_csid, cand_uuid))
                state_inherited = False
                matched_existing = True
                continue
            if initial_bound_ts is not None and cand_step_ts is not None:
                eff_cand_init_cut = (
                    initial_bound_ts
                    if "." in raw_step_bound_at or "," in raw_step_bound_at
                    else float(math.floor(initial_bound_ts))
                )
                if cand_step_ts < eff_cand_init_cut:
                    continue
        is_slot_bound_cand = candidate.get("_slot_bound_transcript", True) is True
        public_fields = {k: v for k, v in candidate.items() if not k.startswith("_")}
        entry_cache = {
            **public_fields,
            "continuity_token": "",
            "prior_process": False,
            "schema_version": 2,
            "slot": slot,
        }
        if step_bound_at:
            entry_cache["bound_at"] = step_bound_at
        prior_reason = _strict_str_id(state.get("prior_process_reason"))
        host_anchor = (
            _current_host_anchor() if prior_reason == "server_rejected" else ""
        )
        has_server_rejected_reason = (
            state.get("prior_process") is True and prior_reason == "server_rejected"
        )
        slot_is_server_rejected = (
            has_server_rejected_reason
            and bool(state_uuid)
            and bool(state_csid)
            and (
                _strict_str_id(state.get("rejected_binding"))
                == f"{state_uuid}:{state_csid}"
            )
            and (
                in_turn_evicted_seq > 0
                and cand_seq_int is not None
                and (cand_seq_int > in_turn_evicted_seq)
                or (
                    bool(host_anchor)
                    and _strict_str_id(state.get("rejected_host_proc")) == host_anchor
                )
            )
        )
        raw_rejected_at = state.get("rejected_at")
        has_rejected_at_field = raw_rejected_at is not None and not (
            isinstance(raw_rejected_at, str) and not raw_rejected_at.strip()
        )
        rejected_cutoff_ts = _parse_iso_timestamp_s(raw_rejected_at)
        cand_has_subsecond = "." in step_bound_at or "," in step_bound_at
        in_turn_post_eviction = bool(
            in_turn_evicted_seq > 0
            and cand_seq_int is not None
            and cand_seq_int > in_turn_evicted_seq
        )
        if in_turn_post_eviction:
            in_turn_rejected_cutoff_ts = (
                (
                    rejected_cutoff_ts
                    if cand_has_subsecond
                    else float(math.floor(rejected_cutoff_ts))
                )
                if rejected_cutoff_ts is not None
                else None
            )
            proven_rebind_after_eviction = (
                in_turn_rejected_cutoff_ts is None
                or cand_step_ts is None
                or cand_step_ts >= in_turn_rejected_cutoff_ts
            )
            proven_mint_after_eviction = proven_rebind_after_eviction
        else:
            proven_rebind_after_eviction = (
                rejected_cutoff_ts is not None
                and cand_step_ts is not None
                and (cand_step_ts >= rejected_cutoff_ts)
            )
            if has_rejected_at_field:
                proven_mint_after_eviction = proven_rebind_after_eviction
            else:
                legacy_bound_cutoff = _parse_iso_timestamp_s(state.get("bound_at"))
                if legacy_bound_cutoff is not None:
                    proven_mint_after_eviction = (
                        cand_step_ts is not None and cand_step_ts >= legacy_bound_cutoff
                    )
                else:
                    proven_mint_after_eviction = True
        tool_name = _strict_str_id(meta.get("tool"))
        req_meta_csid = _strict_str_id(meta.get("requested_csid"))
        if not _agy_cand_matches_requested_ids(candidate, meta):
            continue
        if (
            (cand_uuid and cand_uuid in non_driver_child_uuids)
            or (cand_csid and cand_csid in non_driver_child_csids)
            or (req_meta_csid and req_meta_csid in non_driver_child_csids)
        ):
            if cand_uuid:
                non_driver_child_uuids.add(cand_uuid)
            if cand_csid:
                non_driver_child_csids.add(cand_csid)
            continue
        if tool_name == "bind_session" and (not is_slot_bound_cand):
            continue
        if (
            tool_name == "identity"
            and meta.get("legacy_identity_resume") != "1"
            and (not is_slot_bound_cand)
        ):
            continue

        def _commit_agy_cand(
            *,
            keep_origin: bool = False,
            pop_stale: bool = True,
            record_pair: bool = True,
            clear_evicted: bool = True,
            set_uuid: bool = True,
        ) -> None:
            nonlocal \
                state, \
                state_uuid, \
                state_csid, \
                state_inherited, \
                in_turn_evicted_seq, \
                state_batch_id, \
                mutated
            if keep_origin:
                for ok_k in ("onboard_origin", "onboard_origin_basis"):
                    if state.get(ok_k):
                        entry_cache[ok_k] = state[ok_k]
            state = {**state, **entry_cache}
            if pop_stale:
                for stale_key in (
                    "prior_process_reason",
                    "rejected_binding",
                    "rejected_host_proc",
                    "rejected_at",
                    "cache_bound_at",
                ):
                    state.pop(stale_key, None)
            if not step_bound_at:
                state.pop("bound_at", None)
            if set_uuid:
                state_uuid = cand_uuid
            state_csid = cand_csid
            if (
                record_pair
                and accepted_driver_pairs_out is not None
                and cand_csid
                and cand_uuid
            ):
                accepted_driver_pairs_out.add((cand_csid, cand_uuid))
            state_inherited = False
            if clear_evicted:
                in_turn_evicted_seq = 0
            state_batch_id = cand_batch_int
            mutated = True

        if used_fallback_csid:
            proven_live_rotation = bool(
                req_meta_csid
                and cand_csid == req_meta_csid
                and (not state_inherited or initial_cache_was_usable)
            )
            if not (
                is_slot_bound_cand
                and (not candidate.get("_non_binding"))
                and (not candidate.get("_explicitly_unproven"))
                and (tool_name == "bind_session")
                and (candidate.get("_bound_ok") is True)
                and bool(state_uuid)
                and (cand_uuid == state_uuid)
                and (not lineage_rejected)
                and (
                    slot_is_server_rejected
                    and proven_rebind_after_eviction
                    or (
                        not has_server_rejected_reason
                        and (
                            not state_inherited
                            and (not state_csid)
                            or (initial_cache_was_usable and cand_csid == state_csid)
                            or proven_live_rotation
                        )
                    )
                )
            ):
                continue
            if (
                not has_server_rejected_reason
                and initial_cache_was_usable
                and (cand_csid == state_csid)
            ):
                if initial_bound_ts is not None and cand_step_ts is not None:
                    eff_init_bts = (
                        initial_bound_ts
                        if cand_has_subsecond
                        else float(math.floor(initial_bound_ts))
                    )
                    if cand_step_ts < eff_init_bts:
                        continue
                state_inherited = False
                matched_existing = True
                continue
            if (slot_is_server_rejected or state_inherited) and truncated_without_start:
                return _abort_on_truncation()
            _commit_agy_cand(keep_origin=True, record_pair=False, set_uuid=False)
            continue
        if has_server_rejected_reason:
            if (
                not is_slot_bound_cand
                or candidate.get("_non_binding")
                or candidate.get("_explicitly_unproven")
            ):
                continue
            rejected_pair = _strict_str_id(state.get("rejected_binding"))
            cand_pair = f"{cand_uuid}:{cand_csid}"
            keep_rej_origin = False
            if cand_uuid == state_uuid:
                creates_new_identity = (
                    slot_is_server_rejected
                    and proven_mint_after_eviction
                    and (not lineage_rejected)
                    and (cand_pair != rejected_pair)
                    and (tool_name in ("onboard", "start_session", "identity"))
                    and (candidate.get("_positive_mint") is True)
                )
                proven_rebind = (
                    slot_is_server_rejected
                    and proven_rebind_after_eviction
                    and (not lineage_rejected)
                    and (
                        tool_name == "bind_session"
                        and candidate.get("_bound_ok") is True
                        or (
                            tool_name in ("identity", "onboard", "start_session")
                            and candidate.get("_server_proven_identity") is True
                        )
                    )
                )
                if not (creates_new_identity or proven_rebind):
                    continue
                if truncated_without_start:
                    return _abort_on_truncation()
                keep_rej_origin = not creates_new_identity
            else:
                if not proven_mint_after_eviction:
                    continue
                inherited_id_created = (
                    slot_is_server_rejected
                    and tool_name == "identity"
                    and (candidate.get("_positive_mint") is True)
                    and (not lineage_rejected)
                    and (cand_pair != rejected_pair)
                )
                declared_successor = (
                    bool(state_uuid)
                    and tool_name in ("onboard", "start_session")
                    and (is_new is not False)
                    and (not lineage_rejected)
                    and (cand_pair != rejected_pair)
                    and (meta.get("parent_agent_id") == state_uuid)
                    and (meta.get("spawn_reason") in _AGY_DELIBERATE_SWITCH_REASONS)
                )
                evicted_owner_fresh_mint = (
                    slot_is_server_rejected
                    and tool_name in ("onboard", "start_session")
                    and (candidate.get("_positive_mint") is True)
                    and (not lineage_rejected)
                    and (cand_pair != rejected_pair)
                    and (not meta.get("parent_agent_id"))
                    and (meta.get("spawn_reason", "") in ("", "new_session"))
                )
                if not (
                    inherited_id_created
                    or declared_successor
                    or evicted_owner_fresh_mint
                ):
                    if candidate.get("_positive_mint") is True:
                        non_driver_child_uuids.add(cand_uuid)
                        non_driver_child_csids.add(cand_csid)
                    continue
                if truncated_without_start:
                    return _abort_on_truncation()
            _commit_agy_cand(keep_origin=keep_rej_origin)
            continue
        if not state_uuid or not state_csid or state_inherited:
            if meta.get("spawn_reason") in (
                "subagent",
                "dispatch",
                "dialectic_reviewer",
            ) and not (
                tool_name in ("onboard", "start_session")
                and (is_new is not False)
                and (not lineage_rejected)
                and (
                    (bool(state_uuid) and meta.get("parent_agent_id") == state_uuid)
                    or (
                        not state_uuid
                        and meta.get("spawn_reason") in ("dispatch", "dialectic_reviewer")
                        and bool(_strict_str_id(meta.get("parent_agent_id")))
                    )
                )
            ):
                if candidate.get("_positive_mint") is True:
                    non_driver_child_uuids.add(cand_uuid)
                    non_driver_child_csids.add(cand_csid)
                continue
            if candidate.get("_explicitly_unproven") or (
                tool_name == "bind_session" and candidate.get("_bound_ok") is not True
            ):
                continue
            if tool_name == "identity" and (
                not (
                    candidate.get("_positive_mint") is True
                    or candidate.get("_server_proven_identity") is True
                    or candidate.get("_resumed") is True
                    or meta.get("legacy_identity_resume") == "1"
                )
            ):
                continue
            if truncated_without_start:
                return _abort_on_truncation()
            _commit_agy_cand()
            continue
        if cand_uuid == state_uuid:
            if (
                lineage_rejected
                or candidate.get("_explicitly_unproven")
                or (
                    tool_name == "bind_session"
                    and candidate.get("_bound_ok") is not True
                )
            ):
                continue
            if cand_csid == state_csid:
                if tool_name == "identity" and (
                    not (
                        candidate.get("_positive_mint") is True
                        or candidate.get("_server_proven_identity") is True
                        or candidate.get("_resumed") is True
                        or meta.get("legacy_identity_resume") == "1"
                    )
                ):
                    continue
                matched_existing = True
                if accepted_driver_pairs_out is not None and cand_csid and cand_uuid:
                    accepted_driver_pairs_out.add((cand_csid, cand_uuid))
                continue
            if tool_name == "identity" and (
                not (
                    candidate.get("_positive_mint") is True
                    or candidate.get("_server_proven_identity") is True
                    or candidate.get("_resumed") is True
                    or meta.get("legacy_identity_resume") == "1"
                )
            ):
                continue
            if (
                tool_name in ("onboard", "start_session")
                and (
                    candidate.get("_positive_mint") is not True
                    and (is_new is False or candidate.get("_resumed") is True)
                )
                and (candidate.get("_server_proven_identity") is not True)
            ):
                continue
            _commit_agy_cand(
                keep_origin=bool(
                    meta.get("tool") in ("identity", "bind_session") or is_new is False
                ),
                pop_stale=False,
                clear_evicted=False,
                set_uuid=False,
            )
            continue
        declared_switch = (
            meta.get("tool") in ("onboard", "start_session")
            and meta.get("parent_agent_id") == state_uuid
            and meta.get("spawn_reason") in _AGY_DELIBERATE_SWITCH_REASONS
            and is_new is not False
            and not lineage_rejected
            and not candidate.get("_non_binding")
            and not candidate.get("_explicitly_unproven")
        )
        if declared_switch:
            _commit_agy_cand(pop_stale=False)
        elif candidate.get("_positive_mint") is True:
            non_driver_child_uuids.add(cand_uuid)
            non_driver_child_csids.add(cand_csid)
    _advance_refusals_until(None)
    if mutated and state.get("prior_process") is True:
        owner_changed = bool(
            initial_uuid
            and initial_csid
            and (state_uuid != initial_uuid or state_csid != initial_csid)
        )
        if (
            not initial_was_live
            and (not initial_cache_was_usable)
            and (not owner_changed)
            and (not return_in_turn_eviction)
            or not state_uuid
            or (not state_csid)
        ):
            return (None, False)
        if (
            state.get("prior_process_reason") == "server_rejected"
            and _parse_iso_timestamp_s(state.get("rejected_at")) is None
        ):
            state["rejected_at"] = datetime.now(timezone.utc).isoformat()
    return (state if mutated else None), matched_existing


def _snapshot_agy_clear_guard(workspace, raw_slot):
    clean_slot = (raw_slot or "").strip()
    if not clean_slot:
        return None
    try:
        try:
            from _session_cache_io import peek_session_cache_snapshot
            from session_cache import _cache_path, _slot_suffix
        except ModuleNotFoundError:
            from scripts._session_cache_io import peek_session_cache_snapshot
            from scripts.session_cache import _cache_path, _slot_suffix
        safe_s = _slot_suffix(clean_slot)
        if not safe_s:
            return None
        ws_p = Path(workspace or Path.cwd()).expanduser().resolve()
        p_ws = _cache_path("session", ws_p, safe_s)
        p_hm = _cache_path("session", Path.home(), safe_s)
        cur, _g, _ag, cg1, cg2 = peek_session_cache_snapshot(p_ws, home_path=p_hm)
        act_u = (
            _strict_str_id(cur.get("uuid"))
            if cur.get("prior_process") is not True
            else ""
        )
        return (p_ws, p_hm, cg1, cg2, act_u)
    except Exception:
        return None


def _persist_agy_subagent_proofs_guarded(
    guard_snap, raw_slot, pairs, *, expected_owner_uuid=None, kinds=None
):
    clean_slot = (raw_slot or "").strip()
    kind_map = dict(kinds or {})
    if guard_snap is None or not clean_slot or (not pairs):
        return False
    p_ws, p_hm, cg1, cg2, snap_u = guard_snap
    exp_u = snap_u if expected_owner_uuid is None else expected_owner_uuid
    try:
        try:
            from _session_cache_io import run_under_owner_clear_guard
            from _session_lookup import (
                _has_matching_agy_pending_notice,
                _slot_filename,
                record_subagent_session_proof,
            )
        except ModuleNotFoundError:
            from scripts._session_cache_io import run_under_owner_clear_guard
            from scripts._session_lookup import (
                _has_matching_agy_pending_notice,
                _slot_filename,
                record_subagent_session_proof,
            )

        def _commit_sub(current):
            cur_u = _strict_str_id(current.get("uuid"))
            cur_c = _strict_str_id(current.get("client_session_id"))
            cur_owner_u = cur_u if current.get("prior_process") is not True else ""
            if cur_owner_u != exp_u:
                return False
            cur_idle = False
            if cur_u and cur_c and current.get("prior_process") is not True:
                try:
                    try:
                        from binding_activity import is_idle as _sub_is_idle
                    except ModuleNotFoundError:
                        from scripts.binding_activity import is_idle as _sub_is_idle
                    cur_idle = bool(_sub_is_idle(p_hm, clean_slot, cur_u, cur_c))
                except Exception:
                    cur_idle = False
            is_inact = bool(current.get("prior_process") is True or cur_idle)
            cur_act_u = "" if is_inact else cur_u
            cur_hsid = _strict_str_id(current.get("host_session_id"))
            cur_s = _strict_str_id(current.get("slot"))
            canon_clean_slot = canonical_vendor_owner_id(clean_slot)
            if cur_hsid and (not canon_clean_slot or cur_hsid != canon_clean_slot):
                return False
            if (
                not cur_hsid
                and cur_s
                and (cur_s != clean_slot or "_" in cur_s or len(cur_s) >= 64)
                and (
                    not (
                        cur_u
                        and _has_matching_agy_pending_notice(clean_slot, cur_s, cur_u)
                    )
                )
                and (_slot_filename(cur_s) == _slot_filename(clean_slot))
            ):
                return False
            wrote = False
            for psc, psu in pairs:
                if psc and psu and (psc != cur_c) and (psu != cur_u):
                    wrote = (
                        bool(
                            record_subagent_session_proof(
                                clean_slot,
                                psc,
                                psu,
                                kind="co_resident"
                                if kind_map.get(psc) == "co_resident"
                                else "child",
                                owner_uuid=cur_act_u,
                            )
                        )
                        or wrote
                    )
            return wrote

        return bool(
            run_under_owner_clear_guard(
                p_ws,
                home_path=p_hm,
                expected_clear_generation=cg1,
                expected_mirror_clear_generation=cg2,
                expected_owner_uuid=exp_u,
                action=_commit_sub,
            )
        )
    except Exception:
        return False


def _recover_agy_identity_with_status(
    raw: str | Mapping[str, Any],
    *,
    workspace: str | Path,
    slot: str,
) -> str:
    """Return ``_RECOVER_COMMITTED``, ``_RECOVER_NONE``, or ``_RECOVER_INCONCLUSIVE``."""
    slot_clean = (slot or "").strip()
    if not slot_clean:
        return _RECOVER_NONE
    payload = _decode_payload(raw)
    raw_conv_id = str(
        payload.get("conversationId") or payload.get("session_id") or ""
    ).strip()
    guard_slot_key = raw_conv_id or slot_clean
    rec_clear_guard = _snapshot_agy_clear_guard(workspace, guard_slot_key)
    slot_live_before_turn = False
    try:
        try:
            from _session_lookup import (
                load_authoritative_session_for_hook,
                resolve_proof_session_file,
            )
            from binding_activity import is_idle as _probe_binding_idle
        except ModuleNotFoundError:
            from scripts._session_lookup import (
                load_authoritative_session_for_hook,
                resolve_proof_session_file,
            )
            from scripts.binding_activity import is_idle as _probe_binding_idle
        prior_rec = load_authoritative_session_for_hook(
            Path(workspace).expanduser().resolve(),
            raw if isinstance(raw, str) else json.dumps(payload),
        )
        prior_hsid = (
            _strict_str_id(prior_rec.get("host_session_id"))
            if isinstance(prior_rec, dict)
            else ""
        )
        canon_raw_cid = canonical_vendor_owner_id(raw_conv_id) if raw_conv_id else ""
        if (
            isinstance(prior_rec, dict)
            and prior_rec.get("prior_process") is not True
            and (not prior_hsid or not canon_raw_cid or prior_hsid == canon_raw_cid)
            and _strict_str_id(prior_rec.get("uuid"))
            and _strict_str_id(prior_rec.get("client_session_id"))
        ):
            proof_p = resolve_proof_session_file(slot_clean)
            if proof_p is None or not _probe_binding_idle(
                proof_p,
                slot_clean,
                _strict_str_id(prior_rec.get("uuid")),
                _strict_str_id(prior_rec.get("client_session_id")),
            ):
                slot_live_before_turn = True
    except Exception:
        slot_live_before_turn = False
    info = _inspect_current_turn_agy_onboards_internal(
        payload,
        workspace=workspace,
        slot_already_live=slot_live_before_turn,
        persist_subagent_proofs=False,
    )
    candidates = info.candidates
    refusal_steps = info.refusal_steps
    truncated_without_start = info.truncated_without_start
    corrupt_or_gapped = info.corrupt_or_gapped or info.has_partial_eof_write
    marker_key = raw_conv_id or slot_clean
    if corrupt_or_gapped:
        return _RECOVER_INCONCLUSIVE
    if not candidates and not refusal_steps:
        if (
            truncated_without_start
            or info.has_untrusted_onboard
            or _has_unflushed_current_turn_mint_marker(
                marker_key,
                turn_boundary_step=info.turn_boundary_step,
                failed_attempts=info.failed_attempts,
            )
        ):
            return _RECOVER_INCONCLUSIVE
        if info.subagent_proofs:
            _persist_agy_subagent_proofs_guarded(
                rec_clear_guard,
                guard_slot_key,
                info.subagent_proofs,
                kinds=dict(info.subagent_proof_kinds),
            )
        clear_agy_turn_mint_marker(marker_key)
        return _RECOVER_NONE
    if rec_clear_guard is None:
        return _RECOVER_INCONCLUSIVE

    try:
        from onboard_helper import _update_cache_transaction
    except ModuleNotFoundError:
        try:
            from scripts.onboard_helper import _update_cache_transaction
        except Exception:
            return _RECOVER_INCONCLUSIVE
    except Exception:
        return _RECOVER_INCONCLUSIVE

    chosen: dict[str, Any] | None = None
    matched_existing = False
    blocked_by_truncation = False
    blocked_by_clear_guard = False

    def _is_live_binding_idle(
        cur_uuid: str, cur_csid: str, check_slot: str = ""
    ) -> bool:
        try:
            from _session_lookup import resolve_proof_session_file
            from binding_activity import is_idle
        except ModuleNotFoundError:
            from scripts._session_lookup import resolve_proof_session_file
            from scripts.binding_activity import is_idle
        try:
            target_slot = check_slot or slot_clean
            proof_path = resolve_proof_session_file(target_slot)
            if proof_path is not None and is_idle(
                proof_path, target_slot, cur_uuid, cur_csid
            ):
                return True
        except Exception:
            return False
        return False

    def _commit_if_eligible(current: dict[str, Any]) -> dict[str, Any] | None:
        nonlocal chosen, matched_existing, blocked_by_truncation, blocked_by_clear_guard
        try:
            try:
                from _session_cache_io import read_session_clear_counters
            except ModuleNotFoundError:
                from scripts._session_cache_io import read_session_clear_counters
            if read_session_clear_counters(
                rec_clear_guard[0], home_path=rec_clear_guard[1]
            ) != (
                rec_clear_guard[2],
                rec_clear_guard[3],
            ):
                blocked_by_clear_guard = True
                return None
        except Exception:
            blocked_by_clear_guard = True
            return None
        state_uuid = str(current.get("uuid") or "").strip()
        state_csid = str(current.get("client_session_id") or "").strip()
        state_inherited = bool(current.get("prior_process"))
        cur_hsid = _strict_str_id(current.get("host_session_id"))
        cur_slot = _strict_str_id(current.get("slot"))
        try:
            try:
                from _session_lookup import (
                    _has_matching_agy_pending_notice as _agy_has_notice,
                    _slot_filename as _agy_slot_fn,
                )
            except ModuleNotFoundError:
                from scripts._session_lookup import (
                    _has_matching_agy_pending_notice as _agy_has_notice,
                    _slot_filename as _agy_slot_fn,
                )
        except Exception:
            _agy_slot_fn = lambda s: str(s or "")
            _agy_has_notice = lambda *_a: False
        req_owner_id = canonical_vendor_owner_id(raw_conv_id) or slot_clean
        has_legacy_slot_mismatch = bool(
            not cur_hsid
            and cur_slot
            and req_owner_id
            and (cur_slot != req_owner_id or "_" in cur_slot or len(cur_slot) >= 64)
            and (
                not (
                    raw_conv_id
                    and state_uuid
                    and _agy_has_notice(raw_conv_id, cur_slot, state_uuid)
                )
            )
            and (_agy_slot_fn(cur_slot) == _agy_slot_fn(slot_clean))
        )
        has_owner_mismatch = bool(
            cur_hsid
            and raw_conv_id
            and (cur_hsid != canonical_vendor_owner_id(raw_conv_id))
            or has_legacy_slot_mismatch
        )
        if state_uuid and state_csid and not state_inherited:
            if _is_live_binding_idle(state_uuid, state_csid, cur_slot or slot_clean):
                state_inherited = True
        if has_owner_mismatch and state_uuid and state_csid and (not state_inherited):
            return None
        eff_current = {} if has_owner_mismatch else current
        resolved, matched = resolve_agy_turn_candidates(
            candidates,
            current=eff_current,
            inherited=state_inherited or has_owner_mismatch,
            slot=slot_clean,
            truncated_without_start=truncated_without_start,
            refusal_steps=refusal_steps,
        )
        if (
            truncated_without_start
            and (not state_uuid or not state_csid or state_inherited)
            and resolved is None
            and not matched
        ):
            blocked_by_truncation = True
            return None
        if matched:
            matched_existing = True
        if resolved is not None:
            canon_cid_out = (
                canonical_vendor_owner_id(raw_conv_id) if raw_conv_id else ""
            )
            if canon_cid_out and info.is_slot_bound_transcript:
                resolved = {**resolved, "host_session_id": canon_cid_out}
            chosen = resolved
            return resolved
        return None

    try:
        _auth, committed = _update_cache_transaction(
            Path(workspace).expanduser().resolve(),
            _commit_if_eligible,
            slot_clean,
        )
    except Exception:
        return _RECOVER_INCONCLUSIVE
    if blocked_by_truncation or blocked_by_clear_guard:
        return _RECOVER_INCONCLUSIVE
    if committed and chosen is not None and rec_clear_guard is not None:
        if rec_clear_guard[4] and (
            _strict_str_id(chosen.get("uuid")) != rec_clear_guard[4]
            or chosen.get("prior_process") is True
        ):
            try:
                from _session_lookup import clear_subagent_session_proofs

                clear_subagent_session_proofs(
                    guard_slot_key, evict_owner_uuid=rec_clear_guard[4]
                )
            except Exception:
                pass
        elif (
            not rec_clear_guard[4]
            and chosen.get("prior_process") is not True
            and _strict_str_id(chosen.get("uuid"))
        ):
            try:
                from _session_lookup import adopt_unbound_subagent_proofs

                adopt_unbound_subagent_proofs(
                    guard_slot_key, _strict_str_id(chosen.get("uuid"))
                )
            except Exception:
                pass
    if info.subagent_proofs:
        _post_owner_u = (
            (
                _strict_str_id(chosen.get("uuid"))
                if chosen.get("prior_process") is not True
                else ""
            )
            if committed and chosen is not None
            else rec_clear_guard[4]
            if rec_clear_guard is not None
            else ""
        )
        _persist_agy_subagent_proofs_guarded(
            rec_clear_guard,
            guard_slot_key,
            info.subagent_proofs,
            expected_owner_uuid=_post_owner_u,
            kinds=dict(info.subagent_proof_kinds),
        )
    touch_rec: Mapping[str, Any] | None = None
    if committed and chosen is not None and (chosen.get("prior_process") is not True):
        touch_rec = chosen
    elif (
        matched_existing
        and isinstance(_auth, Mapping)
        and (_auth.get("prior_process") is not True)
    ):
        touch_rec = _auth
    if touch_rec is not None:
        touch_u = _strict_str_id(touch_rec.get("uuid"))
        touch_c = _strict_str_id(touch_rec.get("client_session_id"))
        if touch_u and touch_c:
            try:
                try:
                    from binding_activity import touch as _touch_binding_activity
                except ModuleNotFoundError:
                    from scripts.binding_activity import (
                        touch as _touch_binding_activity,
                    )
                _touch_binding_activity(slot_clean, touch_u, touch_c)
            except Exception:
                pass
            if rec_clear_guard is not None and not rec_clear_guard[4]:
                try:
                    from _session_lookup import adopt_unbound_subagent_proofs

                    adopt_unbound_subagent_proofs(guard_slot_key, touch_u)
                except Exception:
                    pass
    if (
        committed
        and chosen is not None
        and (chosen.get("prior_process") is True)
        and (
            (truncated_without_start and bool(candidates))
            or _has_unflushed_current_turn_mint_marker(
                marker_key,
                turn_boundary_step=info.turn_boundary_step,
                failed_attempts=info.failed_attempts,
            )
        )
    ):
        return _RECOVER_INCONCLUSIVE
    if committed or matched_existing:
        clear_agy_turn_mint_marker(marker_key)
        return _RECOVER_COMMITTED
    if (
        chosen is not None
        or truncated_without_start
        or info.has_untrusted_onboard
        or _has_unflushed_current_turn_mint_marker(
            marker_key,
            turn_boundary_step=info.turn_boundary_step,
            failed_attempts=info.failed_attempts,
        )
    ):
        return _RECOVER_INCONCLUSIVE
    clear_agy_turn_mint_marker(marker_key)
    return _RECOVER_NONE


def recover_agy_identity_from_transcript(
    raw: str | Mapping[str, Any],
    *,
    workspace: str | Path,
    slot: str,
) -> bool:
    """Recover an agent-minted start_session/onboard binding from the current agy turn."""
    status = _recover_agy_identity_with_status(raw, workspace=workspace, slot=slot)
    return status == _RECOVER_COMMITTED


def normalize_agy(payload: Mapping[str, Any]) -> StopHookEvent:
    """Normalize Antigravity (agy) Stop/SessionStart input and its transcript tail."""
    if _has_conflicting_agy_slot_ids(payload):
        raise StopHookPayloadError(
            "Antigravity Stop payload carries conflicting conversationId and session_id"
        )
    session_id = str(
        payload.get("conversationId") or payload.get("session_id") or ""
    ).strip()
    transcript_text, tool_count, tool_names, is_subagent = _agy_turn_from_transcript(
        payload, session_id
    )
    parent_cid = str(
        payload.get("parentConversationId")
        or payload.get("parent_conversation_id")
        or ""
    ).strip()
    if parent_cid:
        is_subagent = True
    if (
        "last_assistant_message" in payload
        and payload.get("last_assistant_message") is not None
    ):
        raw_message = payload.get("last_assistant_message")
        if not isinstance(raw_message, str):
            raise StopHookPayloadError(
                "Antigravity Stop payload last_assistant_message must be a string or null"
            )
        message = raw_message
    else:
        message = transcript_text

    raw_model = _provenance_identifier(payload, "model", "modelName")
    model = "" if raw_model.casefold() == "auto" else raw_model

    workspace_dir = ""
    workspaces = payload.get("workspacePaths")
    if isinstance(workspaces, list):
        candidates: list[str] = []
        for item in workspaces:
            if not isinstance(item, str):
                continue
            cand = item.strip()
            if not cand.startswith("/") or any(ord(ch) < 32 for ch in cand):
                continue
            candidates.append(cand)
        for cand in candidates:
            if Path(cand).is_dir():
                workspace_dir = cand
                break
        if not workspace_dir and candidates:
            workspace_dir = candidates[0]

    return StopHookEvent(
        host="agy",
        session_id=session_id,
        response_text=_safe_truncate_redacted(message, 512),
        tool_count=tool_count,
        tool_names=tool_names,
        model=model,
        model_provider=_provenance_identifier(
            payload, "model_provider", "provider", maximum=80
        ),
        model_source="harness_reported" if model else "unavailable",
        harness_type="antigravity",
        harness_version=_provenance_identifier(
            payload, "harness_version", "client_version", "version", maximum=80
        ),
        workspace_dir=workspace_dir,
        is_subagent=is_subagent,
    )


_HEX_RE = re.compile(r"^[0-9a-fA-F]{7,}$")
_BRANCH_AB_RE = re.compile(r"^\+(\d+)\s+-(\d+)$")


def _sanitize_git_branch(raw_branch: str) -> str:
    value = raw_branch.strip()
    if not value:
        return "unknown"
    if value == "(detached)":
        return "detached"
    if "://" in value or redact_secrets(value) != value:
        return "<redacted>"
    candidate = value[:80]
    if not _SAFE_IDENTIFIER_RE.fullmatch(candidate):
        return "<redacted>"
    return candidate


def git_state_breadcrumb(workspace: str | Path, *, timeout_s: float = 0.75) -> str:
    """Return a compact, lock-free ``git=<branch>@<sha>(...)`` summary, or ``""``."""
    if not workspace:
        return ""
    try:
        ws_path = Path(workspace)
        if not ws_path.is_dir():
            return ""
        clean_env = {
            k: v for k, v in os.environ.items() if k not in _GIT_OVERRIDE_ENV_VARS
        }
        clean_env["GIT_OPTIONAL_LOCKS"] = "0"
        proc = subprocess.Popen(
            [
                "git",
                "-C",
                str(ws_path),
                "-c",
                "core.fsmonitor=false",
                "-c",
                "core.untrackedCache=false",
                "-c",
                "protocol.ext.allow=never",
                "status",
                "--porcelain=v2",
                "--branch",
                "--untracked-files=normal",
                "--ignore-submodules=all",
            ],
            env=clean_env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            start_new_session=True,
        )
        try:
            stdout_text, _ = proc.communicate(timeout=timeout_s)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except OSError:
                proc.kill()
            try:
                proc.communicate(timeout=0.2)
            except Exception:
                pass
            return ""
    except (OSError, subprocess.SubprocessError, ValueError):
        return ""
    if proc.returncode != 0:
        return ""

    branch = ""
    oid = ""
    ahead = 0
    behind = 0
    unmerged_count = 0
    dirty_count = 0
    for raw_line in stdout_text.splitlines():
        line = raw_line.rstrip("\r\n")
        if not line:
            continue
        if line.startswith("# branch.head "):
            branch = _sanitize_git_branch(line[len("# branch.head ") :])
        elif line.startswith("# branch.oid "):
            raw_oid = line[len("# branch.oid ") :].strip()
            oid = raw_oid[:9].lower() if _HEX_RE.fullmatch(raw_oid) else "initial"
        elif line.startswith("# branch.ab "):
            ab_match = _BRANCH_AB_RE.match(line[len("# branch.ab ") :].strip())
            if ab_match:
                ahead = int(ab_match.group(1))
                behind = int(ab_match.group(2))
        elif line.startswith("u "):
            unmerged_count += 1
        elif not line.startswith("# "):
            dirty_count += 1

    if not branch and not oid:
        return ""
    branch = branch or "unknown"
    oid = oid or "initial"
    tokens: list[str] = []
    if ahead > 0:
        tokens.append(f"+{ahead}")
    if behind > 0:
        tokens.append(f"-{behind}")
    if unmerged_count > 0:
        tokens.append(f"conflict={unmerged_count}")
    if dirty_count > 0:
        tokens.append(f"dirty={dirty_count}")
    elif unmerged_count == 0:
        tokens.append("clean")
    return f"git={branch}@{oid}({','.join(tokens)})"


def _stop_git_probe_enabled() -> bool:
    raw = (os.environ.get("UNITARES_STOP_GIT_PROBE") or "1").strip().lower()
    return raw not in ("0", "false", "no", "off")


def normalize_stop_hook(
    raw: str | Mapping[str, Any],
    *,
    host: str,
    workspace: str | Path = "",
    probe_git: bool = False,
) -> StopHookEvent:
    payload = _decode_payload(raw)
    if host == "claude":
        event = normalize_claude(payload)
    elif host == "codex":
        event = normalize_codex(payload)
    elif host == "agy":
        event = normalize_agy(payload)
    else:
        raise StopHookPayloadError(f"unsupported hook host: {host or '<missing>'}")
    if probe_git and _stop_git_probe_enabled():
        if host == "agy":
            probe_dir = event.workspace_dir
        else:
            probe_dir = str(workspace).strip()
            if not probe_dir:
                raw_cwd = payload.get("cwd")
                if isinstance(raw_cwd, str) and raw_cwd.strip().startswith("/"):
                    probe_dir = raw_cwd.strip()
        crumb = git_state_breadcrumb(probe_dir)
        if crumb:
            event = replace(event, git_context=crumb)
    return event


_SHELL_VAR_NAME_RE = re.compile(r"^STOP_[A-Z0-9_]+$")


def format_shell_vars(
    event: StopHookEvent,
    *,
    host_session_id: str = "",
    raw_host_session_id: str = "",
) -> str:
    """Format ``event`` as POSIX-safe ``STOP_*`` shell variable assignments."""
    pairs: tuple[tuple[str, str], ...] = (
        ("STOP_WORKSPACE_DIR", event.workspace_dir),
        ("STOP_IS_SUBAGENT", "true" if event.is_subagent else "false"),
        ("STOP_HOST_SESSION_ID", host_session_id),
        ("STOP_RAW_HOST_SESSION_ID", raw_host_session_id),
        (
            "STOP_FLOOR_TOOLS",
            str(event.tool_count if event.tool_count is not None else 0),
        ),
        ("STOP_FLOOR_SUMMARY", event.floor_summary),
        ("STOP_SUMMARY", event.summary),
        ("STOP_COMPLEXITY", str(event.complexity)),
        ("STOP_MODEL", event.model),
        ("STOP_MODEL_PROVIDER", event.model_provider),
        ("STOP_MODEL_SOURCE", event.model_source),
        ("STOP_HARNESS_TYPE", event.harness_type),
        ("STOP_HARNESS_VERSION", event.harness_version),
        ("STOP_HARNESS_SOURCE", event.harness_source),
    )
    lines: list[str] = []
    for key, raw_val in pairs:
        if not _SHELL_VAR_NAME_RE.fullmatch(key):
            raise ValueError(f"unsafe shell variable name: {key!r}")
        clean = (
            str(raw_val or "")
            .replace("\x00", "")
            .encode("utf-8", "replace")
            .decode("utf-8")
        )
        lines.append(f"{key}={shlex.quote(clean)}")
    lines.append("STOP_FORMAT_OK=1")
    return "\n".join(lines)


def guard_agy_orchestrated_anchor(
    anchor: str,
    owner_pid: str,
    slot: str,
    *,
    claim: bool,
    lock_timeout_s: float = 1.0,
) -> bool:
    """Return True when ``slot`` must be skipped because another slot in ``owner_pid`` owns ``anchor``.

    Uses an OS-managed ``fcntl.flock`` advisory lock so crashed/SIGKILLed hooks
    never leave stuck locks, live holders never lose their lock to a waiter,
    and contended callers fail closed (already-bound top-level Stop slots keep
    their cached CSID, while unbound children cannot claim the anchor).
    """
    anchor_clean = (anchor or "").strip()
    pid_clean = (owner_pid or "").strip()
    slot_clean = (slot or "").strip()
    if not anchor_clean or not slot_clean or not pid_clean.isdigit():
        return False

    owner_lstart = ""
    try:
        proc = subprocess.run(
            ["ps", "-o", "lstart=", "-p", pid_clean],
            capture_output=True,
            text=True,
            timeout=1.0,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            owner_lstart = proc.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        owner_lstart = ""
    owner_proc_key = f"{pid_clean}|{owner_lstart}"

    digest = hashlib.sha256(anchor_clean.encode("utf-8")).hexdigest()[:24]
    state_dir = Path.home() / ".unitares"
    try:
        state_dir.mkdir(parents=True, exist_ok=True)
        fd = os.open(
            str(state_dir / f".orchestrated-anchor-{digest}"),
            os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0),
            0o600,
        )
    except OSError:
        return True

    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            return True
        deadline = time.monotonic() + max(0.01, lock_timeout_s)
        acquired = False
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                acquired = True
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    break
                time.sleep(0.02)
            except OSError:
                return True
        if not acquired:
            # Preserve the live holder's lock and fail closed for unbound callers.
            return True

        os.lseek(fd, 0, os.SEEK_SET)
        lines = os.read(fd, 4096).decode("utf-8", errors="replace").splitlines()
        recorded_proc_key = lines[0] if len(lines) >= 1 else ""
        recorded_slot = lines[1] if len(lines) >= 2 else ""
        if (
            recorded_proc_key == owner_proc_key
            and recorded_slot
            and recorded_slot != slot_clean
        ):
            return True
        if claim:
            os.lseek(fd, 0, os.SEEK_SET)
            os.ftruncate(fd, 0)
            os.write(fd, f"{owner_proc_key}\n{slot_clean}\n".encode("utf-8"))
        return False
    except OSError:
        return True
    finally:
        try:
            os.close(fd)
        except OSError:
            pass


def main(argv: list[str] | None = None, stdin_text: str | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", choices=SUPPORTED_HOSTS, required=True)
    parser.add_argument("--recover-agy-identity", action="store_true")
    parser.add_argument("--workspace", default="")
    parser.add_argument("--slot", default="")
    parser.add_argument("--probe-git", action="store_true")
    parser.add_argument("--format", choices=("json", "shell"), default="json")
    parser.add_argument("--agy-anchor", default="")
    parser.add_argument("--agy-owner-pid", default="")
    parser.add_argument("--session-start", action="store_true")
    parser.add_argument("--agy-lock-timeout", type=float, default=1.0)
    args = parser.parse_args(argv)
    raw = sys.stdin.read() if stdin_text is None else stdin_text
    if args.recover_agy_identity:
        if args.host != "agy":
            return 2
        try:
            status = _recover_agy_identity_with_status(
                raw,
                workspace=args.workspace or os.getcwd(),
                slot=args.slot,
            )
        except StopHookPayloadError:
            return 3
        except Exception:
            return 3
        if status == _RECOVER_COMMITTED:
            return 0
        return 3 if status == _RECOVER_INCONCLUSIVE else 4
    try:
        event = normalize_stop_hook(
            raw,
            host=args.host,
            workspace=args.workspace,
            probe_git=args.probe_git,
        )
    except StopHookPayloadError as exc:
        print(f"stop_hook_event.py: {exc}", file=sys.stderr)
        return 2
    if (
        args.host == "agy"
        and args.agy_anchor
        and args.agy_owner_pid
        and not event.is_subagent
    ):
        if guard_agy_orchestrated_anchor(
            args.agy_anchor,
            args.agy_owner_pid,
            slot_from_payload(raw),
            claim=args.session_start,
            lock_timeout_s=args.agy_lock_timeout,
        ):
            event = replace(event, is_subagent=True)
    if args.format == "shell":
        print(
            format_shell_vars(
                event,
                host_session_id=host_session_id_from_payload(raw),
                raw_host_session_id=raw_vendor_session_id_from_payload(raw),
            )
        )
    else:
        print(json.dumps(event.to_json_dict(), separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
