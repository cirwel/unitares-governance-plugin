#!/usr/bin/env python3
"""Emit verified external test outcomes at synchronous Stop for Codex and Antigravity.

Reads the unread closing-turn portion of the host session transcript under a
per-slot cursor, classifies completed pytest / test-cache.sh runs with the v5
red-step / induced-failure / cache-hit guard, and posts genuine ``test_passed``
/ ``test_failed`` events to ``POST /v1/harness/outcome`` with
``verification_source="external_signal"``.

Why synchronous Stop hosts only (Codex + Antigravity):
- Antigravity's ``PostToolUse`` stdin omits ``tool_response``; command exit
  codes and outputs land in ``transcript.jsonl`` (and ``steps/*/output.txt``
  spills, plus ``SYSTEM_MESSAGE`` completions for backgrounded ``run_command``
  tasks).
- Codex CLI's ``code-mode`` nested ``CommandExecution`` items appear in the
  session rollout transcript as ``event_msg`` ``item_completed`` entries rather
  than top-level ``PostToolUse`` payloads.
- Both Codex and Antigravity invoke ``Stop`` synchronously before accepting the
  next user turn, whereas Claude's ``Stop`` hook is asynchronous (and Claude
  already provides ``tool_response`` synchronously at ``PostToolUse``).

Privacy & trust boundary:
- ``/v1/harness/outcome`` requires an operator credential (``X-Unitares-Operator``).
  Explicitly configured ``UNITARES_OPERATOR_TOKEN``, ``UNITARES_OPERATOR_TOKEN_FILE``,
  or ``UNITARES_SECRETS_FILE`` fail closed without falling back to default files.
- Operator credentials are sent only to loopback ``UNITARES_SERVER_URL`` origins
  unless ``UNITARES_ALLOW_REMOTE_OPERATOR_TOKEN`` is explicitly set to ``1`` /
  ``true`` / ``yes`` / ``on``.
- Raw shell commands are never persisted to disk or transmitted over HTTP:
  command clauses are reduced in memory to linear-time structural metadata, and
  invocations containing unknown option flags extract zero positional targets.
- Whole-helper wall-clock execution is enforced via ``ITIMER_REAL`` (2.0s) using
  a ``BaseException`` subclass and non-lossy per-classified-entry cursor commits.
"""

from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import os
import re
import signal
import stat
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _http_auth import (  # noqa: E402
    InsecureBearerTransportError,
    _http_origin,
    _is_loopback_host,
    authorization_safe_urlopen,
    governance_json_headers,
    read_limited_response,
)
from activity_observer import (  # noqa: E402
    _lock_timeout_s,
    _read_state,
    _state_lock,
    _truthy,
    _write_state,
)
from stop_hook_event import (  # noqa: E402
    _AGY_TRANSCRIPT_TAIL_BYTES,
    _agy_current_turn_slice_detailed,
    _agy_transcript_candidates,
    _dir_is_safe_owned,
    _has_conflicting_agy_slot_ids,
    _is_agy_stop_hook_block,
    _open_regular_transcript_fd,
    _unwrap_agy_arg_string,
    _unwrap_agy_system_message_strict,
)
from tool_outcomes import (  # noqa: E402
    MAX_COMPLETED_IDS,
    READ_BOUND_BYTES,
    _entries,
    _read_range,
    _slot_hash,
)

SCHEMA_VERSION = 4
CLASSIFIER_VERSION = "v5-2026-12-25"
CURSOR_DIRNAME = "test-outcomes"
RESOLUTION_WINDOW_S = 24 * 3600
MAX_PENDING_TASKS = 16
MAX_POSTS_PER_STOP = 8
TOTAL_HELPER_BUDGET_S = 2.0
MAX_LOCK_WAIT_S = 0.35
MIN_POST_TIMEOUT_S = 0.25
MAX_OUTPUT_TAIL_CHARS = 16000
MAX_COMMAND_SCAN_CHARS = 32768
MAX_HEREDOC_INPUT_CHARS = 524288
SPILLED_HEAD_BYTES = 2048
SPILLED_TAIL_BYTES = 32768
HEADER_BOUND_BYTES = 1024 * 1024

_AFFIRMATIVE_VALUES = frozenset({"1", "true", "yes", "on"})

_ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
_HEREDOC_DELIM_RE = re.compile(r"^<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")
_SUMMARY_ITEM = (
    r"\d+\s+(?:passed|failed|errors?|skipped|deselected|xfailed|xpassed"
    r"|warnings?|rerun|subtests?\s+passed)"
)
_SUMMARY = re.compile(
    rf"^\s*(?:[✅❌]\s+)?(?:=+\s+)?({_SUMMARY_ITEM}(?:,\s*{_SUMMARY_ITEM})*)"
    rf"\s+in\s+\d+(?:\.\d+)?\s*s(?:\s+\([0-9:]+\))?(?:\s+=+)?\s*$",
    re.MULTILINE,
)
_COUNT = re.compile(r"\b(\d+)\s+(passed|failed|errors?|skipped)\b")
_TEST_CACHE_HIT_RE = re.compile(
    r"(?:^|\n)\[test-cache\]\s+(?:HIT\b|cache hit\b)",
    re.IGNORECASE,
)
_TEST_CACHE_MISS_RE = re.compile(
    r"(?:^|\n)\[test-cache\]\s+MISS\b",
    re.IGNORECASE,
)
_NO_TESTS_RAN_RE = re.compile(r"\bno\s+tests\s+ran\b", re.IGNORECASE)
_PYTEST_FAILURE_EVIDENCE = re.compile(
    r"(?:^INTERNALERROR>|^ERROR\s+collecting\s+|^FAILED\s+\S+::|^ERROR\s+\S+::"
    r"|Interrupted:\s+\d+\s+errors?\s+during\s+collection|Fatal Python error:)",
    re.MULTILINE,
)
_TEST_PREFILTER = re.compile(r"\bpy\.?test\b|test-cache\.sh")
_REDIRECT = re.compile(r"(?:\d*>>?)(?!&)\s*(['\"]?)([^\s;|&>()'\"]+)\1")
_REDIRECT_OP_TOKEN_RE = re.compile(r"^(?:\d*>>?|\d*<<?-?|\d*[<>]&|&>>?)$")
_LEADING_REDIR_OP_RE = re.compile(r"^(?:<<-?|>>|[<>]&|<>|>\|?|<)")
_CLEAN_TARGET_RE = re.compile(
    r"^([A-Za-z0-9_./-]*test[A-Za-z0-9_./-]*\.py(?:::[A-Za-z_][A-Za-z0-9_:]*)?)(\[.*\])?$"
)
_SAFE_DIR_ARG_RE = re.compile(r"^[A-Za-z0-9_./-]{1,200}$")
_TARGET_SCRUB_RE = re.compile(
    r"(?:^|[\s=])[A-Za-z0-9_./-]*test[A-Za-z0-9_./-]*\.py(?:::[^\s;|&)]+)?"
)
_K_SELECTOR_RE = re.compile(r"(?:^|\s)-k\s+(?:'[^']*'|\"[^\"]*\"|\S+)")
_WRITE_CALL = re.compile(
    r"write_text\(|\bopen\([^)]*,\s*['\"][wax+]|\.write\(|\.writelines\(|\bshutil\.(?:copy|move)\b"
)
_INDUCED = re.compile(
    r"(?:^|[\s#;])(?:"
    r"simulate\s+(?:a\s+)?(?:fail(?:ure)?|regression|break|error)\b"
    r"|deliberately\b"
    r"|induce[sd]?\b"
    r"|expect(?:ed|ing)?[\s_-]*(?:to\s+)?fail\b"
    r"|regression\s+this\s+test\b"
    r")|\bgit\s+stash(?:\s+(?:push|save)\b|\s*$|\s+-[A-Za-z-])|\.bak\b",
    re.IGNORECASE,
)

_TOKEN_LINE_RE = re.compile(
    r"^\s*(?:export\s+)?UNITARES_OPERATOR_TOKEN\s*=\s*(.*?)\s*$"
)
_ENV_KV_LINE_RE = re.compile(r"^(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$")
_AGY_HEADER_EXIT_CODE_RE = re.compile(r"^Command exited with code (-?\d+)\.\s*$", re.MULTILINE)
_AGY_STEP_META_PREFIX_RE = re.compile(
    r"^(?:\s*(?:Created At|Completed At):\s*[^\r\n]*\r?\n)+"
)
_AGY_BG_TASK_RE = re.compile(
    r"^\s*Tool is running as a background task with task id:\s*([^\s\"'<>]+)"
)
_AGY_TRUNCATION_SPILL_RE = re.compile(
    r"^\s*The tool's output was truncated(?: due to being too long)?\."
    r"\s+You can find the full output in a file at file://(/[^\s\"'<>]+)"
)
_AGY_AUTH_TASK_DONE_RE = re.compile(
    r"^\[Message\](?:\s+timestamp=\S+)?\s+sender=(\S+)(?:\s+priority=\S+)?"
    r'\s+content=Task id "([^"]+)" finished with result:(?:\r?\n|$)'
)
_ENV_ASSIGN_TOKEN_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=.*$")
_PYTHON_BIN_RE = re.compile(r"^python(?:\d+(?:\.\d+)*)?$")
_PY_TOKEN_SPLIT_RE = re.compile(r"[\s'\"`()\[\]{},;:=<>|&]+")
_SHORT_BOOL_CLUSTER_RE = re.compile(r"^-[qvsxl]+$")
_SHORT_REPORT_CLUSTER_RE = re.compile(r"^-r[A-Za-z]+$")
_SHORT_XDIST_CLUSTER_RE = re.compile(r"^-n(?:\d+|auto)$")

_PYTEST_BOOL_FLAGS = frozenset({
    "-q",
    "-qq",
    "-v",
    "-vv",
    "-vvv",
    "-s",
    "-x",
    "-l",
    "--quiet",
    "--verbose",
    "--exitfirst",
    "--showlocals",
    "--lf",
    "--last-failed",
    "--ff",
    "--failed-first",
    "--nf",
    "--new-first",
    "--sw",
    "--stepwise",
    "--stepwise-skip",
    "--strict-markers",
    "--strict-config",
    "--strict",
    "--no-cov",
    "--no-header",
    "--no-summary",
    "--pdb",
    "--trace",
    "--cache-clear",
    "--runxfail",
    "--disable-warnings",
    "--quick",
    "--full",
    "--fresh",
})

_KNOWN_VALUE_PYTEST_FLAGS = frozenset({
    "-k",
    "-m",
    "-c",
    "-o",
    "-p",
    "-r",
    "-W",
    "-n",
    "--rootdir",
    "--confcutdir",
    "--basetemp",
    "--cov",
    "--cov-config",
    "--cov-report",
    "--cov-fail-under",
    "--junitxml",
    "--junit-xml",
    "--log-file",
    "--log-level",
    "--log-format",
    "--deselect",
    "--ignore",
    "--ignore-glob",
    "--tb",
    "--maxfail",
    "--dist",
    "--durations",
    "--durations-min",
    "--import-mode",
    "--capture",
    "--color",
})

_NON_EXECUTING_PYTEST_FLAGS = frozenset({
    "--collect-only",
    "--co",
    "--version",
    "-V",
    "--help",
    "-h",
    "--fixtures",
    "--fixtures-per-test",
    "--markers",
    "--setup-plan",
})


class _HelperBudgetTimeout(BaseException):
    """BaseException raised by ITIMER_REAL so broad `except Exception` blocks never swallow it."""


def _explicit_opt_in(raw: str | None) -> bool:
    return (raw or "").strip().lower() in _AFFIRMATIVE_VALUES


def _server_is_loopback(server_url: str) -> bool:
    origin = _http_origin(server_url)
    if origin is None:
        return False
    _scheme, host, _port = origin
    return _is_loopback_host(host)


def enabled(host: str) -> bool:
    if os.environ.get("UNITARES_CHECKINS", "on").strip().lower() == "off":
        return False
    if not _truthy(os.environ.get("UNITARES_TEST_OUTCOMES"), default=True):
        return False
    return host in {"codex", "agy"}


def _analysis_dir(home: Path) -> Path:
    configured = os.environ.get("UNITARES_ANALYSIS_DIR")
    if configured:
        return Path(configured).expanduser().resolve()
    return home / ".unitares" / "analysis"


def cursor_path(home: Path, slot: str, host: str) -> Path:
    configured = os.environ.get("UNITARES_TEST_OUTCOMES_DIR")
    root = (
        Path(configured).expanduser().resolve()
        if configured
        else home / ".unitares" / CURSOR_DIRNAME
    )
    return root / f"cursor-{_slot_hash(f'{host}:{slot}')}.json"


def _open_safe_jsonl_fd(path: Any) -> int | None:
    if (
        not isinstance(path, str)
        or not path.startswith("/")
        or not path.endswith(".jsonl")
        or ".." in Path(path).parts
    ):
        return None
    return _open_regular_transcript_fd(path, check_write_bits=True)


def _parse_entry_timestamp(raw: Any) -> float | None:
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        val = float(raw)
        return val / 1000.0 if val > 1e12 else val
    if isinstance(raw, str) and raw.strip():
        text = raw.strip()
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        try:
            dt = datetime.fromisoformat(text)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.timestamp()
        except ValueError:
            return None
    return None


def _read_private_file_text(path: Path, *, max_bytes: int = 65536) -> str:
    flags = os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(str(path), flags)
    except (OSError, ValueError):
        return ""
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            return ""
        if hasattr(os, "geteuid") and st.st_uid != os.geteuid():
            return ""
        if os.name != "nt" and (st.st_mode & 0o077) != 0:
            return ""
        raw = os.read(fd, max_bytes)
    except OSError:
        return ""
    finally:
        try:
            os.close(fd)
        except OSError:
            pass
    return raw.decode("utf-8", errors="replace")


def _parse_token_from_env_text(text: str, *, allow_bare: bool = False) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        match = _TOKEN_LINE_RE.match(line)
        if match:
            val = match.group(1).strip()
            if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
                val = val[1:-1]
            else:
                val = val.split("#", 1)[0].strip()
            return val
    if allow_bare:
        lines = [
            ln.strip()
            for ln in text.splitlines()
            if ln.strip() and not ln.strip().startswith("#")
        ]
        if len(lines) == 1:
            candidate = lines[0]
            kv = _ENV_KV_LINE_RE.match(candidate)
            # Allow bare Base64-padded tokens ending in `=` or `==`, while
            # rejecting `OTHER_ENV_VAR=value` lines.
            if kv is None or (
                not candidate.lstrip().startswith("export ")
                and kv.group(2) in {"", "="}
            ):
                return candidate
    return ""


def resolve_operator_token(home: Path | None = None) -> str:
    """Resolve UNITARES_OPERATOR_TOKEN fail-closed without cross-source fallback."""
    if "UNITARES_OPERATOR_TOKEN" in os.environ:
        return (os.environ.get("UNITARES_OPERATOR_TOKEN") or "").strip()

    if "UNITARES_OPERATOR_TOKEN_FILE" in os.environ:
        token_file = (os.environ.get("UNITARES_OPERATOR_TOKEN_FILE") or "").strip()
        if not token_file:
            return ""
        text = _read_private_file_text(Path(token_file).expanduser())
        return _parse_token_from_env_text(text, allow_bare=True)

    if "UNITARES_SECRETS_FILE" in os.environ:
        secrets_file = (os.environ.get("UNITARES_SECRETS_FILE") or "").strip()
        if not secrets_file:
            return ""
        text = _read_private_file_text(Path(secrets_file).expanduser())
        return _parse_token_from_env_text(text, allow_bare=False)

    resolved_home = home or Path.home()
    xdg_root_raw = (os.environ.get("XDG_CONFIG_HOME") or "").strip()
    xdg_root = Path(xdg_root_raw).expanduser() if xdg_root_raw else (resolved_home / ".config")
    for candidate in (
        xdg_root / "unitares" / "secrets.env",
        resolved_home / ".unitares" / "secrets.env",
    ):
        text = _read_private_file_text(candidate)
        if not text:
            continue
        parsed = _parse_token_from_env_text(text, allow_bare=False)
        if parsed:
            return parsed
    return ""


def _extract_py_paths_linear(text: str) -> list[str]:
    """Linear O(n) scan for ``*.py`` tokens without regex backtracking."""
    bounded = text[:MAX_COMMAND_SCAN_CHARS]
    found: list[str] = []
    for raw_tok in _PY_TOKEN_SPLIT_RE.split(bounded):
        tok = raw_tok.strip(".")
        if (
            4 <= len(tok) <= 240
            and tok.endswith(".py")
            and all(ch.isalnum() or ch in "_./-" for ch in tok)
        ):
            found.append(tok)
    return found


def _find_unquoted_heredoc(line: str) -> tuple[int, str] | None:
    """Locate an unquoted shell heredoc ``<<`` (excluding ``<<<`` and ``1 << n``)."""
    in_single = False
    in_double = False
    idx = 0
    n = len(line)
    while idx < n:
        ch = line[idx]
        if in_single:
            if ch == "'":
                in_single = False
            idx += 1
            continue
        if in_double:
            if ch == "\\" and idx + 1 < n:
                idx += 2
                continue
            if ch == '"':
                in_double = False
            idx += 1
            continue
        if ch == "\\" and idx + 1 < n:
            idx += 2
            continue
        if ch == "'":
            in_single = True
            idx += 1
            continue
        if ch == '"':
            in_double = True
            idx += 1
            continue
        if ch == "#":
            break
        if ch == "<" and idx + 1 < n and line[idx + 1] == "<":
            if idx + 2 < n and line[idx + 2] == "<":
                idx += 3
                continue
            prev_non_ws = line[:idx].rstrip()
            if prev_non_ws and (prev_non_ws[-1].isdigit() or prev_non_ws.endswith("((")):
                idx += 2
                continue
            match = _HEREDOC_DELIM_RE.match(line[idx:])
            if match:
                return idx, match.group(2)
        idx += 1
    return None


def _strip_heredocs(command: str) -> tuple[str, list[tuple[str, str]]]:
    bounded = command[:MAX_HEREDOC_INPUT_CHARS]
    lines = bounded.split("\n")
    kept: list[str] = []
    bodies: list[tuple[str, str]] = []
    idx = 0
    while idx < len(lines):
        line = lines[idx]
        kept.append(line)
        found = _find_unquoted_heredoc(line)
        if found is not None:
            h_start, delimiter = found
            prefix = line[:h_start]
            body: list[str] = []
            body_chars = 0
            idx += 1
            while idx < len(lines) and lines[idx].strip() != delimiter:
                if body_chars < MAX_COMMAND_SCAN_CHARS:
                    chunk = lines[idx][: MAX_COMMAND_SCAN_CHARS - body_chars]
                    body.append(chunk)
                    body_chars += len(chunk) + 1
                idx += 1
            bodies.append((prefix, "\n".join(body)))
        idx += 1
    return "\n".join(kept)[:MAX_COMMAND_SCAN_CHARS], bodies


def _split_shell_clauses(text: str) -> tuple[list[list[str]], set[str]]:
    """Split shell text into ``(clauses, operators_seen)`` respecting quotes."""
    clauses: list[list[str]] = []
    operators: set[str] = set()
    current_clause: list[str] = []
    buf: list[str] = []
    token_started = False
    in_single = False
    in_double = False
    idx = 0
    length = min(len(text), MAX_COMMAND_SCAN_CHARS)

    def flush_token() -> None:
        nonlocal buf, token_started
        if token_started:
            current_clause.append("".join(buf))
            buf = []
            token_started = False

    def flush_clause() -> None:
        nonlocal current_clause
        flush_token()
        if current_clause:
            clauses.append(current_clause)
            current_clause = []

    while idx < length:
        ch = text[idx]
        if in_single:
            if ch == "'":
                in_single = False
            else:
                buf.append(ch)
            idx += 1
            continue
        if in_double:
            if ch == "\\" and idx + 1 < length and text[idx + 1] in {'"', "\\", "$", "`"}:
                buf.append(text[idx + 1])
                idx += 2
                continue
            if ch == '"':
                in_double = False
            else:
                buf.append(ch)
            idx += 1
            continue

        if ch == "\\" and idx + 1 < length:
            if text[idx + 1] != "\n":
                buf.append(text[idx + 1])
                token_started = True
            idx += 2
            continue
        if ch == "'":
            in_single = True
            token_started = True
            idx += 1
            continue
        if ch == '"':
            in_double = True
            token_started = True
            idx += 1
            continue
        if ch == "#" and not token_started:
            nl = text.find("\n", idx)
            if nl < 0:
                break
            flush_clause()
            idx = nl + 1
            continue
        if ch in " \t\r":
            flush_token()
            idx += 1
            continue
        if ch in "\n;()":
            flush_clause()
            if ch in ";\n":
                operators.add(ch)
            idx += 1
            continue
        if ch in "|&":
            prev_ch = text[idx - 1] if idx > 0 else ""
            next_ch = text[idx + 1] if idx + 1 < length else ""
            if ch == "&" and (prev_ch in {">", "<"} or next_ch == ">"):
                buf.append(ch)
                token_started = True
                idx += 1
                continue
            flush_clause()
            if idx + 1 < length and text[idx + 1] == ch:
                operators.add(ch * 2)
                idx += 2
            else:
                operators.add(ch)
                idx += 1
            continue
        buf.append(ch)
        token_started = True
        idx += 1

    flush_clause()
    return clauses, operators


def _looks_like_test_path(path: str) -> bool:
    cleaned = path.strip().strip("'\"")
    if not cleaned.endswith(".py") or cleaned.startswith("/dev/"):
        return False
    base = cleaned.rsplit("/", 1)[-1].lower()
    return (
        base.startswith("test_")
        or base.endswith("_test.py")
        or base == "conftest.py"
        or "/tests/" in cleaned
        or cleaned.startswith("tests/")
    )


def _strip_agy_step_timestamps(text: str) -> str:
    """Strip leading Antigravity `Created At:` / `Completed At:` header lines."""
    return _AGY_STEP_META_PREFIX_RE.sub("", text, count=1)


def _strip_shell_redirect_tokens(args: list[str]) -> list[str]:
    """Remove shell redirect operators/targets while preserving attached word prefixes.

    For ``--client-secret</dev/null``, POSIX tokenization attaches ``</dev/null``
    to ``--client-secret`` because non-digit prefixes are not IO_NUMBER fds; we
    retain ``--client-secret`` so unknown-flag detection still fails closed.
    """
    cleaned: list[str] = []
    idx = 0
    n = len(args)
    while idx < n:
        tok = args[idx]
        if _REDIRECT_OP_TOKEN_RE.match(tok):
            idx += 2
            continue
        pos_lt = tok.find("<")
        pos_gt = tok.find(">")
        redir_positions = [p for p in (pos_lt, pos_gt) if p >= 0]
        if redir_positions:
            rpos = min(redir_positions)
            prefix = tok[:rpos]
            rest = tok[rpos:]
            is_fd_or_combined = (not prefix) or prefix.isdigit() or (
                prefix == "&" and rest.startswith(">")
            )
            if not is_fd_or_combined:
                cleaned.append(prefix)
            op_match = _LEADING_REDIR_OP_RE.match(rest)
            after_op = rest[op_match.end() :] if op_match else rest[1:]
            idx += 1 if after_op else 2
            continue
        cleaned.append(tok)
        idx += 1
    return cleaned


def _parse_runner_args(
    raw_args: list[str], *, is_argv: bool = False
) -> tuple[list[str], list[str], bool]:
    """Return ``(targets, scope_keys, has_non_executing_flag)`` fail-closed.

    If ANY unrecognized ``-*`` option flag appears, ``targets`` and ``scope_keys``
    both fail closed to ``[]`` so unknown flag operands (e.g.
    ``--client-secret 2>/dev/null secret_test.py`` or
    ``--client-secret</dev/null secret_test.py``) can never enter ``targets``.
    """
    args = list(raw_args) if is_argv else _strip_shell_redirect_tokens(raw_args)
    targets: list[str] = []
    target_scopes: list[tuple[str, str]] = []
    dir_args: list[str] = []
    selectors: list[str] = []
    has_non_exec = False
    has_unknown_flag = False
    idx = 0
    n = len(args)
    while idx < n:
        tok = args[idx]
        if tok == "--":
            idx += 1
            continue
        if tok.startswith("-"):
            flag_name, has_eq, eq_val = tok.partition("=")
            if flag_name in _NON_EXECUTING_PYTEST_FLAGS:
                has_non_exec = True
            if has_eq:
                if flag_name in {"-k", "-m"}:
                    selectors.append(f"{flag_name}={eq_val}")
                elif (
                    flag_name not in _KNOWN_VALUE_PYTEST_FLAGS
                    and flag_name not in _PYTEST_BOOL_FLAGS
                ):
                    has_unknown_flag = True
                idx += 1
                continue
            if (
                tok in _PYTEST_BOOL_FLAGS
                or _SHORT_BOOL_CLUSTER_RE.match(tok)
                or _SHORT_REPORT_CLUSTER_RE.match(tok)
                or _SHORT_XDIST_CLUSTER_RE.match(tok)
            ):
                idx += 1
                continue
            if tok in _KNOWN_VALUE_PYTEST_FLAGS:
                val = args[idx + 1] if idx + 1 < n else ""
                if tok in {"-k", "-m"}:
                    selectors.append(f"{tok}={val}")
                idx += 2 if idx + 1 < n else 1
                continue
            has_unknown_flag = True
            idx += 1
            continue

        match = _CLEAN_TARGET_RE.match(tok)
        if match:
            target = match.group(1)
            param_suffix = match.group(2) or ""
            file_part = target.split("::", 1)[0]
            if (
                len(target) <= 200
                and ".." not in Path(file_part).parts
                and _looks_like_test_path(file_part)
            ):
                targets.append(target)
                target_scopes.append((target, param_suffix))
        elif (
            _SAFE_DIR_ARG_RE.match(tok)
            and not tok.endswith(".py")
            and ".." not in Path(tok).parts
        ):
            dir_args.append(os.path.normpath(tok))
        idx += 1

    if has_unknown_flag:
        return [], [], has_non_exec

    dedup_targets = sorted(set(targets))[:32]
    sel_suffix = ""
    if selectors:
        sel_digest = hashlib.sha256("\x00".join(selectors).encode("utf-8")).hexdigest()[:12]
        sel_suffix = f"#sel:{sel_digest}"

    if target_scopes:
        scope_keys = []
        for t, param_suffix in sorted(set(target_scopes))[:32]:
            param_tag = (
                f"#param:{hashlib.sha256(param_suffix.encode('utf-8')).hexdigest()[:12]}"
                if param_suffix
                else ""
            )
            scope_keys.append(f"{t}{param_tag}{sel_suffix}")
    elif dir_args:
        scope_keys = [
            f"dir:{hashlib.sha256(d.encode('utf-8')).hexdigest()[:16]}{sel_suffix}"
            for d in sorted(set(dir_args))[:16]
        ]
    elif sel_suffix:
        scope_keys = [f"suite{sel_suffix}"]
    else:
        scope_keys = ["<full_suite>"]
    return dedup_targets, scope_keys, has_non_exec


def _inspect_clause(
    tokens: list[str], *, depth: int = 0, is_argv: bool = False
) -> tuple[set[str], str | None, int, list[str], list[str], bool, bool, set[str]]:
    """Inspect one clause -> ``(kinds, runner, test_count, targets, scopes, non_exec, inner_ambig, written)``."""
    pos = 0
    n = len(tokens)
    while not is_argv and pos < n and _ENV_ASSIGN_TOKEN_RE.match(tokens[pos]):
        pos += 1
    if pos >= n:
        return {"setup"}, None, 0, [], [], False, False, set()

    while pos < n:
        base = tokens[pos].rsplit("/", 1)[-1]
        if base in {"command", "builtin", "time", "nohup"}:
            pos += 1
            continue
        if base == "env":
            pos += 1
            while pos < n:
                tok = tokens[pos]
                if tok in {"-i", "-0"}:
                    pos += 1
                elif tok == "-u" and pos + 1 < n:
                    pos += 2
                elif _ENV_ASSIGN_TOKEN_RE.match(tok):
                    pos += 1
                else:
                    break
            continue
        if base == "nice":
            pos += 1
            if pos + 1 < n and tokens[pos] == "-n":
                pos += 2
            continue
        if base == "timeout":
            pos += 1
            while pos < n and tokens[pos].startswith("-"):
                if tokens[pos] in {"-k", "-s", "--kill-after", "--signal"} and pos + 1 < n:
                    pos += 2
                else:
                    pos += 1
            if pos < n:
                pos += 1
            continue
        if base == "unitares-github":
            if "--" in tokens[pos + 1 :]:
                pos = tokens.index("--", pos + 1) + 1
                continue
            return {"other"}, None, 0, [], [], False, False, set()
        break

    if pos >= n:
        return {"setup"}, None, 0, [], [], False, False, set()

    head = tokens[pos]
    base = head.rsplit("/", 1)[-1]
    rest = tokens[pos + 1 :]

    if base in {
        "cd",
        "pushd",
        "popd",
        "export",
        "set",
        "unset",
        "source",
        ".",
        "ulimit",
        "umask",
    }:
        return {"setup"}, None, 0, [], [], False, False, set()

    if base in {"pytest", "py.test", "test-cache.sh"}:
        tgs, sks, non_exec = _parse_runner_args(rest, is_argv=is_argv)
        return {"test"}, base, 1, tgs, sks, non_exec, False, set()

    if base in {"sh", "bash", "zsh", "dash", "ksh"}:
        if len(rest) >= 2 and rest[0] in {"-c", "-lc"} and depth < 2:
            sub_clauses, sub_ops = _split_shell_clauses(rest[1])
            kinds: set[str] = set()
            runner: str | None = None
            t_count = 0
            targets: list[str] = []
            scopes: list[str] = []
            non_exec = False
            inner_ambig = bool(sub_ops & {"|", "||", "&"})
            written: set[str] = set()
            for sub in sub_clauses:
                sk, sr, stc, st, ssc, sne, sia, sw = _inspect_clause(sub, depth=depth + 1)
                kinds.update(sk)
                t_count += stc
                if runner is None and sr is not None:
                    runner = sr
                targets.extend(st)
                scopes.extend(ssc)
                non_exec = non_exec or sne
                inner_ambig = inner_ambig or sia
                written.update(sw)
            return (kinds or {"setup"}), runner, t_count, targets, scopes, non_exec, inner_ambig, written
        for idx, arg in enumerate(rest):
            if not arg.startswith("-"):
                if arg.rsplit("/", 1)[-1] == "test-cache.sh":
                    tgs, sks, non_exec = _parse_runner_args(rest[idx + 1 :], is_argv=is_argv)
                    return {"test"}, "test-cache.sh", 1, tgs, sks, non_exec, False, set()
                break
        return {"other"}, None, 0, [], [], False, False, set()

    if _PYTHON_BIN_RE.match(base):
        idx = pos + 1
        while idx < n:
            tok = tokens[idx]
            if tok == "-m":
                if idx + 1 < n and tokens[idx + 1] in {"pytest", "py.test"}:
                    tgs, sks, non_exec = _parse_runner_args(
                        tokens[idx + 2 :], is_argv=is_argv
                    )
                    return {"test"}, tokens[idx + 1], 1, tgs, sks, non_exec, False, set()
                return {"other"}, None, 0, [], [], False, False, set()
            if tok == "-c" and idx + 1 < n:
                code = tokens[idx + 1]
                written_py = (
                    set(_extract_py_paths_linear(code)) if _WRITE_CALL.search(code) else set()
                )
                return {"other"}, None, 0, [], [], False, False, written_py
            if tok in {"-W", "-X", "--check-hash-based-pycs"} and idx + 1 < n:
                idx += 2
                continue
            if tok.startswith("-"):
                idx += 1
                continue
            break
        return {"other"}, None, 0, [], [], False, False, set()

    if base in {"uv", "poetry", "pipenv", "pdm", "hatch"}:
        if rest and rest[0] == "run" and depth < 2:
            idx = 1
            while idx < len(rest) and rest[idx].startswith("-"):
                if rest[idx] in {"--python", "-p", "--group", "--extra", "--package"} and idx + 1 < len(rest):
                    idx += 2
                else:
                    idx += 1
            if idx < len(rest) and rest[idx] == "--":
                idx += 1
            if idx < len(rest):
                return _inspect_clause(rest[idx:], depth=depth + 1, is_argv=is_argv)
        return {"other"}, None, 0, [], [], False, False, set()

    inline_written: set[str] = set()
    if base == "tee":
        for arg in rest:
            if not arg.startswith("-"):
                inline_written.update(_extract_py_paths_linear(arg))
    elif base in {"cp", "mv", "install"}:
        non_opts = [arg for arg in rest if not arg.startswith("-")]
        if len(non_opts) >= 2:
            inline_written.update(_extract_py_paths_linear(non_opts[-1]))
    elif base == "sed" and any(arg == "-i" or arg.startswith("-i") for arg in rest):
        for arg in rest:
            if not arg.startswith("-"):
                inline_written.update(_extract_py_paths_linear(arg))
    return {"other"}, None, 0, [], [], False, False, inline_written


def _is_real_tree_write_target(path: str) -> bool:
    cleaned = path.strip().strip("'\"")
    if not cleaned or cleaned.startswith("&") or cleaned.startswith("/dev/"):
        return False
    if (
        cleaned.startswith(("/tmp/", "/private/tmp/", "/var/folders/"))
        and not cleaned.endswith(".py")
    ):
        return False
    return True


def _command_has_induced_marker(command: str) -> bool:
    bounded = command[:MAX_COMMAND_SCAN_CHARS]
    scrubbed = _TARGET_SCRUB_RE.sub(" ", bounded)
    scrubbed = _K_SELECTOR_RE.sub(" ", scrubbed)
    return bool(_INDUCED.search(scrubbed))


def extract_command_metadata(raw_command: str | list[str]) -> dict[str, Any]:
    """Reduce a shell string or argv list in memory to secret-free metadata."""
    if isinstance(raw_command, list):
        if (
            len(raw_command) >= 3
            and raw_command[1] in {"-c", "-lc"}
            and raw_command[0].rsplit("/", 1)[-1] in {"sh", "bash", "zsh", "dash", "ksh"}
        ):
            return extract_command_metadata(raw_command[2])
        ck, cr, ctc, ct, csc, cne, cia, cw = _inspect_clause(raw_command, is_argv=True)
        written = {p for p in cw if _is_real_tree_write_target(p)}
        return {
            "has_test_cmd": "test" in ck,
            "test_clause_count": ctc,
            "has_other_cmd": "other" in ck,
            "ambiguous_shell": bool(("other" in ck) or cia),
            "non_executing_flag": cne,
            "pytest_only_in_heredoc": False,
            "runner": cr,
            "targets": sorted(set(ct))[:32],
            "scope_keys": list(dict.fromkeys(csc))[:16],
            "wrote_test": any(_looks_like_test_path(p) for p in written),
            "tree_modified": bool(written),
            "induced": False,
        }

    stripped, heredocs = _strip_heredocs(raw_command)
    clauses, operators = _split_shell_clauses(stripped)
    kinds: set[str] = set()
    runner: str | None = None
    test_clause_count = 0
    targets_accum: list[str] = []
    scopes_accum: list[str] = []
    non_exec = False
    inner_ambig = False
    inline_written: set[str] = set()
    saw_test_clause = False
    clause_after_test = False

    for clause in clauses:
        ck, cr, ctc, ct, csc, cne, cia, cw = _inspect_clause(clause)
        if saw_test_clause and ck:
            clause_after_test = True
        if "test" in ck:
            saw_test_clause = True
        kinds.update(ck)
        test_clause_count += ctc
        if runner is None and cr is not None:
            runner = cr
        targets_accum.extend(ct)
        scopes_accum.extend(csc)
        non_exec = non_exec or cne
        inner_ambig = inner_ambig or cia
        inline_written.update(cw)

    has_test_cmd = "test" in kinds
    has_other_cmd = "other" in kinds
    ambiguous_shell = bool(
        has_other_cmd
        or inner_ambig
        or test_clause_count > 1
        or clause_after_test
        or (operators & {"|", "||", "&"})
    )
    pytest_only_in_heredoc = (
        not has_test_cmd
        and not bool(_TEST_PREFILTER.search(stripped))
        and any(_TEST_PREFILTER.search(body) for _, body in heredocs)
    )

    raw_redirects = [m[1] for m in _REDIRECT.findall(stripped)]
    for prefix, body in heredocs:
        raw_redirects.extend(m[1] for m in _REDIRECT.findall(prefix))
        if _WRITE_CALL.search(body):
            raw_redirects.extend(_extract_py_paths_linear(body))
    raw_redirects.extend(inline_written)

    written = {path for path in raw_redirects if _is_real_tree_write_target(path)}
    wrote_test = any(_looks_like_test_path(path) for path in written)

    return {
        "has_test_cmd": has_test_cmd,
        "test_clause_count": test_clause_count,
        "has_other_cmd": has_other_cmd,
        "ambiguous_shell": ambiguous_shell,
        "non_executing_flag": non_exec,
        "pytest_only_in_heredoc": pytest_only_in_heredoc,
        "runner": runner,
        "targets": sorted(set(targets_accum))[:32],
        "scope_keys": list(dict.fromkeys(scopes_accum))[:16],
        "wrote_test": wrote_test,
        "tree_modified": bool(written),
        "induced": _command_has_induced_marker(stripped) if has_test_cmd else False,
    }


def _coerce_command_metadata(raw: Mapping[str, Any] | str | list[str]) -> dict[str, Any]:
    if isinstance(raw, (str, list)):
        return extract_command_metadata(raw)
    targets = [
        str(t)
        for t in (raw.get("targets") or [])
        if isinstance(t, str)
        and _CLEAN_TARGET_RE.match(t)
        and _looks_like_test_path(t.split("::", 1)[0])
    ]
    scopes = [
        str(s)
        for s in (raw.get("scope_keys") or [])
        if isinstance(s, str) and len(s) <= 220
    ]
    runner = raw.get("runner")
    if runner not in {"pytest", "py.test", "test-cache.sh"}:
        runner = None
    try:
        tcc = max(0, int(raw.get("test_clause_count", 1 if raw.get("has_test_cmd") else 0)))
    except (TypeError, ValueError):
        tcc = 1 if raw.get("has_test_cmd") else 0
    return {
        "has_test_cmd": bool(raw.get("has_test_cmd")),
        "test_clause_count": tcc,
        "has_other_cmd": bool(raw.get("has_other_cmd")),
        "ambiguous_shell": bool(raw.get("ambiguous_shell") or raw.get("has_other_cmd")),
        "non_executing_flag": bool(raw.get("non_executing_flag")),
        "pytest_only_in_heredoc": bool(raw.get("pytest_only_in_heredoc")),
        "runner": runner,
        "targets": sorted(set(targets))[:32],
        "scope_keys": scopes[:16],
        "wrote_test": bool(raw.get("wrote_test")),
        "tree_modified": bool(raw.get("tree_modified")),
        "induced": bool(raw.get("induced")),
    }


def _parse_counts(clean_output: str) -> tuple[dict[str, int | None], int]:
    """Aggregate pytest counts across all summary lines in ``clean_output``."""
    matches = _SUMMARY.findall(clean_output)
    counts: dict[str, int | None] = {"passed": None, "failed": None, "errors": None}
    if not matches:
        return counts, 0
    totals = {"passed": 0, "failed": 0, "errors": 0}
    seen_keys: set[str] = set()
    for summary in matches:
        for value, word in _COUNT.findall(summary):
            key = "errors" if word.startswith("error") else word
            if key in totals:
                totals[key] += int(value)
                seen_keys.add(key)
    for key in seen_keys:
        counts[key] = totals[key]
    return counts, len(matches)


def _resolution_ledger_path(analysis_dir: Path, ledger_scope: str) -> Path:
    return analysis_dir / f"test-ledger-{_slot_hash(ledger_scope)}.json"


def _load_resolution_ledger(path: Path, *, now: float) -> dict[str, float]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    if not isinstance(data, dict):
        return {}
    return {
        key: float(value)
        for key, value in data.items()
        if isinstance(value, (int, float))
        and not isinstance(value, bool)
        and 0.0 <= now - float(value) < RESOLUTION_WINDOW_S
    }


def _save_resolution_ledger(path: Path, ledger: dict[str, float]) -> None:
    try:
        _write_state(path, ledger)
    except Exception:
        pass


def classify_test_command(
    *,
    command: str | list[str] | Mapping[str, Any],
    output: str,
    exit_code: str,
    slot: str,
    home: Path | None = None,
    now: float | None = None,
    cache_hit: bool = False,
    cache_miss: bool | None = None,
) -> dict[str, Any]:
    """Classify one completed shell invocation for external_signal test outcomes."""
    meta = _coerce_command_metadata(command)
    result: dict[str, Any] = {
        "emit": "none",
        "kind": None,
        "suppress_reason": None,
        "runner": meta["runner"],
        "passed": None,
        "failed": None,
        "errors": None,
        "targets": list(meta["targets"]),
        "tree_modified_in_command": bool(meta["tree_modified"]),
        "resolved_after_s": None,
    }

    if not meta["has_test_cmd"]:
        if meta["pytest_only_in_heredoc"]:
            result["suppress_reason"] = "pytest_only_inside_heredoc"
            result["kind"] = "not_a_test_run"
        return result

    if meta["non_executing_flag"]:
        result["suppress_reason"] = "non_executing_pytest_flag"
        result["kind"] = "no_run"
        return result

    try:
        code_int = int(str(exit_code).strip())
    except (TypeError, ValueError):
        result["suppress_reason"] = "missing_exit_code"
        result["kind"] = "no_run"
        return result

    raw_output = output or ""
    full_clean_head = _ANSI_ESCAPE_RE.sub("", raw_output[:4096])
    clean_output = _ANSI_ESCAPE_RE.sub("", raw_output[-MAX_OUTPUT_TAIL_CHARS:])
    saw_cache_hit = cache_hit or bool(
        _TEST_CACHE_HIT_RE.search(full_clean_head) or _TEST_CACHE_HIT_RE.search(clean_output)
    )
    if saw_cache_hit:
        result["suppress_reason"] = "test_cache_hit"
        result["kind"] = "no_run"
        return result
    if meta["runner"] == "test-cache.sh" and code_int == 0:
        saw_miss = (
            cache_miss
            if cache_miss is not None
            else bool(
                _TEST_CACHE_MISS_RE.search(full_clean_head)
                or _TEST_CACHE_MISS_RE.search(clean_output)
            )
        )
        if not saw_miss:
            # Direct classify_test_command callers without a [test-cache] MISS
            # header may still pass non-MISS output (e.g. lock/skip); without a
            # MISS marker test-cache.sh did not confirm a fresh pytest run.
            counts_probe, sum_probe = _parse_counts(clean_output)
            if sum_probe == 0:
                result["suppress_reason"] = "no_pytest_summary"
            else:
                result["suppress_reason"] = "test_cache_without_miss_banner"
            result["kind"] = "no_run"
            return result

    counts, summary_count = _parse_counts(clean_output)
    result.update(counts)
    has_summary = summary_count > 0
    has_counted_failure = bool((counts["failed"] or 0) > 0 or (counts["errors"] or 0) > 0)
    has_explicit_failure = bool(_PYTEST_FAILURE_EVIDENCE.search(clean_output))

    # A single unpiped test-runner invocation with exit_code == 0 that prints
    # failure lines or multiple summaries (e.g. `pytest -s` / pytester nested
    # output) is ambiguous rather than a regression.
    if (
        meta["test_clause_count"] == 1
        and not meta["ambiguous_shell"]
        and code_int == 0
        and (has_counted_failure or has_explicit_failure or summary_count > 1)
    ):
        result["suppress_reason"] = "exit_zero_with_nested_failure_text"
        result["kind"] = "ambiguous_output"
        return result

    is_failed = has_counted_failure or has_explicit_failure

    if is_failed and meta["wrote_test"]:
        result["kind"] = "red_step"
        result["suppress_reason"] = "wrote_test_file_in_same_command"
        return result
    if is_failed and meta["induced"]:
        result["kind"] = "induced"
        result["suppress_reason"] = "explicit_induced_or_controlled_marker"
        return result

    if meta["ambiguous_shell"]:
        result["suppress_reason"] = "compound_command_with_non_test_clause"
        result["kind"] = "ambiguous_compound"
        return result

    if not is_failed:
        if code_int == 5 or _NO_TESTS_RAN_RE.search(clean_output):
            result["suppress_reason"] = "pytest_no_tests_collected"
            result["kind"] = "no_run"
            return result
        if code_int != 0:
            if has_summary:
                result["suppress_reason"] = "nonzero_exit_with_clean_pytest_summary"
                result["kind"] = "ambiguous_compound"
            else:
                result["suppress_reason"] = "nonzero_exit_without_failure_evidence"
                result["kind"] = "no_run"
            return result
        if not has_summary:
            result["suppress_reason"] = "no_pytest_summary"
            result["kind"] = "no_run"
            return result
        if (counts["passed"] or 0) <= 0:
            result["suppress_reason"] = "no_passed_tests_recorded"
            result["kind"] = "no_run"
            return result

    scope_keys = meta["scope_keys"]
    analysis_root = _analysis_dir(home or Path.home())

    if is_failed:
        result["kind"] = "regression"
        result["emit"] = "test_failed"
        if slot and now is not None and scope_keys:
            lpath = _resolution_ledger_path(analysis_root, slot)
            ledger = _load_resolution_ledger(lpath, now=float(now))
            for skey in scope_keys:
                ledger[skey] = float(now)
            _save_resolution_ledger(lpath, ledger)
        return result

    result["kind"] = "pass"
    result["emit"] = "test_passed"
    if slot and now is not None and scope_keys:
        lpath = _resolution_ledger_path(analysis_root, slot)
        ledger = _load_resolution_ledger(lpath, now=float(now))
        ages = [
            float(now) - ledger.pop(skey)
            for skey in list(scope_keys)
            if skey in ledger and float(now) >= ledger[skey]
        ]
        if ages:
            result["resolved_after_s"] = round(max(ages), 1)
        _save_resolution_ledger(lpath, ledger)
    return result


def _append_withheld_ledger(
    *,
    home: Path,
    agent_uuid: str,
    host: str,
    verdict: Mapping[str, Any],
    now: float | None = None,
) -> None:
    path = _analysis_dir(home) / "outcome-tracker-withheld.jsonl"
    ts_iso = datetime.fromtimestamp(
        time.time() if now is None else float(now), timezone.utc
    ).strftime("%Y-%m-%dT%H:%M:%SZ")
    record = {
        "ts": ts_iso,
        "agent_uuid": agent_uuid,
        "host": host,
        "runner": verdict.get("runner"),
        "kind": verdict.get("kind"),
        "suppress_reason": verdict.get("suppress_reason"),
        "passed": verdict.get("passed"),
        "failed": verdict.get("failed"),
        "errors": verdict.get("errors"),
        "targets": list(verdict.get("targets") or []),
    }
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(str(path), flags, 0o600)
        try:
            os.write(fd, (json.dumps(record, sort_keys=True) + "\n").encode("utf-8"))
        finally:
            os.close(fd)
    except OSError:
        pass


def _codex_raw_command_passes_prefilter(raw_cmd: Any) -> str | list[str] | None:
    if isinstance(raw_cmd, str):
        return raw_cmd if _TEST_PREFILTER.search(raw_cmd[:MAX_HEREDOC_INPUT_CHARS]) else None
    if isinstance(raw_cmd, list) and raw_cmd and all(isinstance(part, str) for part in raw_cmd):
        if (
            len(raw_cmd) >= 3
            and raw_cmd[1] in {"-c", "-lc"}
            and raw_cmd[0].rsplit("/", 1)[-1] in {"sh", "bash", "zsh", "dash", "ksh"}
        ):
            return raw_cmd[2] if _TEST_PREFILTER.search(raw_cmd[2][:MAX_HEREDOC_INPUT_CHARS]) else None
        if any(_TEST_PREFILTER.search(part[:1024]) for part in raw_cmd[:16]):
            return list(raw_cmd)
    return None


def _codex_command_output_and_cache_flags(item: Mapping[str, Any]) -> tuple[str, bool, bool]:
    agg = item.get("aggregated_output")
    if isinstance(agg, str) and agg:
        full = agg
    else:
        parts = [
            str(item.get(key))
            for key in ("stdout", "stderr", "output")
            if isinstance(item.get(key), str) and item.get(key)
        ]
        full = "\n".join(parts)
    head_clean = _ANSI_ESCAPE_RE.sub("", full[:8192])
    hit = bool(_TEST_CACHE_HIT_RE.search(head_clean))
    miss = bool(_TEST_CACHE_MISS_RE.search(head_clean))
    return full[-MAX_OUTPUT_TAIL_CHARS:], hit, miss


def collect_codex_commands(
    transcript_path: Any,
    state: Mapping[str, Any] | None,
    *,
    slot: str,
    identity_changed: bool = False,
    read_bound: int = READ_BOUND_BYTES,
    deadline: float | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]] | None:
    """Extract unread closing-turn Codex CommandExecution items for ``slot``."""
    fd = _open_safe_jsonl_fd(transcript_path)
    if fd is None:
        return None
    try:
        info = os.fstat(fd)
        header = _read_range(fd, 0, min(info.st_size, HEADER_BOUND_BYTES))
        line, separator, _ = header.partition(b"\n")
        if not separator:
            return None
        meta = json.loads(line)
        meta_payload = meta.get("payload", {})
        if meta.get("type") != "session_meta" or not isinstance(meta_payload, dict):
            return None
        ids = [meta_payload[k] for k in ("id", "session_id") if k in meta_payload]
        if not ids or any(v != slot for v in ids):
            return None
        previous = dict(state or {})
        same = (
            previous.get("inode") == info.st_ino
            and previous.get("device") == info.st_dev
        )
        offset = previous.get("offset", 0) if same else 0
        if not isinstance(offset, int) or offset < 0 or offset > info.st_size:
            offset, same = 0, False
        start = max(offset, info.st_size - read_bound)
        data = _read_range(fd, start, info.st_size)
    except (OSError, ValueError, TypeError, AttributeError, RecursionError):
        return None
    finally:
        os.close(fd)

    if start > offset:
        cut = data.find(b"\n")
        if cut < 0:
            data, start = b"", start + len(data)
        else:
            data, start = data[cut + 1 :], start + cut + 1

    completed = (
        [str(x) for x in previous.get("completed", [])][-MAX_COMPLETED_IDS:]
        if isinstance(previous.get("completed"), list)
        else []
    )
    last_nl = data.rfind(b"\n")
    if last_nl < 0:
        return [], {
            "schema_version": SCHEMA_VERSION,
            "inode": info.st_ino,
            "device": info.st_dev,
            "offset": start,
            "completed": completed,
        }

    entries = _entries(data)
    end = start + last_nl + 1

    last_turn_idx: int | None = None
    for index in range(len(entries) - 1, -1, -1):
        row = entries[index][1]
        p = row.get("payload", {})
        if (
            row.get("type") == "event_msg"
            and isinstance(p, dict)
            and p.get("type") == "task_started"
        ):
            last_turn_idx = index
            break

    if identity_changed:
        # Without an explicit bind boundary in the rollout transcript, any
        # commands between identity A's last Stop and identity B's first Stop
        # (even after a new `task_started`) could have run before B bound;
        # suppress the transition window and advance the cursor under B.
        return [], {
            "schema_version": SCHEMA_VERSION,
            "inode": info.st_ino,
            "device": info.st_dev,
            "offset": end,
            "completed": completed,
        }
    if last_turn_idx is not None:
        entries = entries[last_turn_idx + 1 :]
    elif not same or start > offset:
        return [], {
            "schema_version": SCHEMA_VERSION,
            "inode": info.st_ino,
            "device": info.st_dev,
            "offset": end,
            "completed": completed,
        }

    seen = set(completed)
    invocations: list[dict[str, Any]] = []
    processed_end = start
    broke_on_deadline = False

    for rel_end, entry in entries:
        if deadline is not None and time.monotonic() >= deadline:
            broke_on_deadline = True
            break
        entry_end = start + rel_end
        if entry.get("type") != "event_msg":
            processed_end = entry_end
            continue
        p = entry.get("payload")
        if not isinstance(p, dict) or p.get("type") != "item_completed" or p.get("thread_id") != slot:
            processed_end = entry_end
            continue
        item = p.get("item")
        if not isinstance(item, dict) or item.get("type") != "CommandExecution":
            processed_end = entry_end
            continue
        status = item.get("status")
        if status not in {"completed", "failed"}:
            processed_end = entry_end
            continue
        call_id = item.get("id")
        if not isinstance(call_id, str) or not call_id:
            processed_end = entry_end
            continue
        raw_code = item.get("exit_code")
        if not (isinstance(raw_code, int) and not isinstance(raw_code, bool)):
            processed_end = entry_end
            continue
        if status == "failed" and raw_code == 0:
            processed_end = entry_end
            continue
        exit_code = str(raw_code)
        key = hashlib.sha256(call_id.encode("utf-8")).hexdigest()
        if key in seen:
            processed_end = entry_end
            continue
        raw_cmd = _codex_raw_command_passes_prefilter(item.get("command"))
        if raw_cmd is None:
            seen.add(key)
            completed.append(key)
            processed_end = entry_end
            continue
        output, cache_hit, cache_miss = _codex_command_output_and_cache_flags(item)
        seen.add(key)
        completed.append(key)
        processed_end = entry_end
        invocations.append({
            "command": extract_command_metadata(raw_cmd),
            "output": output,
            "exit_code": exit_code,
            "cache_hit": cache_hit,
            "cache_miss": cache_miss,
            "ts": _parse_entry_timestamp(entry.get("timestamp") or item.get("completed_at")),
            "cursor_end": entry_end,
            "call_key": key,
        })

    return invocations, {
        "schema_version": SCHEMA_VERSION,
        "inode": info.st_ino,
        "device": info.st_dev,
        "offset": processed_end if broke_on_deadline else end,
        "completed": completed[-MAX_COMPLETED_IDS:],
    }


def _read_agy_spilled_head_and_tail(
    header_text: str, transcript_path: str
) -> tuple[str, str]:
    if not transcript_path or "file://" not in header_text:
        return "", ""
    match = _AGY_TRUNCATION_SPILL_RE.match(_strip_agy_step_timestamps(header_text))
    if not match:
        return "", ""
    spilled_path = match.group(1).rstrip(".,;:)")
    if not spilled_path or ".." in Path(spilled_path).parts:
        return "", ""
    try:
        steps_root = Path(os.path.realpath(transcript_path)).parent.parent / "steps"
        spilled_real = Path(os.path.realpath(spilled_path))
        if steps_root not in spilled_real.parents or spilled_real.name != "output.txt":
            return "", ""
        if not _dir_is_safe_owned(steps_root) or not _dir_is_safe_owned(spilled_real.parent):
            return "", ""
        fd = _open_regular_transcript_fd(spilled_path, check_write_bits=True)
        if fd is None:
            return "", ""
        try:
            size = os.lseek(fd, 0, os.SEEK_END)
            os.lseek(fd, 0, os.SEEK_SET)
            head_raw = os.read(fd, min(size, SPILLED_HEAD_BYTES))
            start = max(0, size - SPILLED_TAIL_BYTES)
            os.lseek(fd, start, os.SEEK_SET)
            tail_raw = os.read(fd, SPILLED_TAIL_BYTES)
        finally:
            try:
                os.close(fd)
            except OSError:
                pass
        return (
            head_raw.decode("utf-8", errors="replace"),
            tail_raw.decode("utf-8", errors="replace"),
        )
    except OSError:
        return "", ""


def _parse_agy_output_and_exit_code(
    entry: Mapping[str, Any], content: str, transcript_path: str
) -> tuple[str, str, bool, bool] | None:
    header_part, sep, stdout_part = content.partition("\n\nCommand output:\n")
    header_only = header_part if sep else content
    raw_ec = entry.get("exit_code")
    if isinstance(raw_ec, int) and not isinstance(raw_ec, bool):
        exit_code = str(raw_ec)
    else:
        match = _AGY_HEADER_EXIT_CODE_RE.search(header_only)
        if not match:
            return None
        exit_code = match.group(1)

    spilled_head, spilled_tail = _read_agy_spilled_head_and_tail(
        header_only, transcript_path
    )
    body = stdout_part if sep else content
    head_probe = _ANSI_ESCAPE_RE.sub("", f"{body[:4096]}\n{spilled_head}")
    cache_hit = bool(_TEST_CACHE_HIT_RE.search(head_probe))
    cache_miss = bool(_TEST_CACHE_MISS_RE.search(head_probe))
    combined = f"{body}\n{spilled_tail}" if spilled_tail else body
    return combined[-MAX_OUTPUT_TAIL_CHARS:], exit_code, cache_hit, cache_miss


def _extract_authenticated_agy_task_completion(content: str, slot: str) -> tuple[str, str] | None:
    """Validate Antigravity's outer SYSTEM_MESSAGE wrapper and sender == slot/task-*."""
    inner = _unwrap_agy_system_message_strict(content)
    if inner is None:
        return None
    stripped = inner.lstrip()
    match = _AGY_AUTH_TASK_DONE_RE.match(stripped)
    if not match:
        return None
    sender_id, task_id = match.group(1), match.group(2)
    if sender_id != task_id or not task_id.startswith(f"{slot}/task-"):
        return None
    return task_id, stripped[match.end() :]


def collect_agy_commands(
    payload: Mapping[str, Any],
    state: Mapping[str, Any] | None,
    *,
    slot: str,
    identity_changed: bool = False,
    read_bound: int = _AGY_TRANSCRIPT_TAIL_BYTES,
    deadline: float | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]] | None:
    """Extract unread closing-turn Antigravity run_command executions for ``slot``."""
    if _has_conflicting_agy_slot_ids(payload):
        return None
    session_id = str(payload.get("conversationId") or payload.get("session_id") or "").strip()
    if not session_id or session_id != slot:
        return None

    transcript_path = ""
    fd: int | None = None
    for cand in _agy_transcript_candidates(payload, slot, require_slot_bound=True):
        opened = _open_regular_transcript_fd(cand, check_write_bits=True)
        if opened is not None:
            transcript_path = cand
            fd = opened
            break
    if fd is None:
        return None

    try:
        info = os.fstat(fd)
        previous = dict(state or {})
        same = (
            previous.get("inode") == info.st_ino
            and previous.get("device") == info.st_dev
        )
        prev_offset = previous.get("offset", 0) if same else 0
        if not isinstance(prev_offset, int) or prev_offset < 0 or prev_offset > info.st_size:
            prev_offset, same = 0, False
        # Always read the tail window so `_agy_current_turn_slice` accurately
        # identifies both USER_INPUT and `<SYSTEM_MESSAGE>` wakeup turn starts
        # as well as Stop-hook blocks, while tracking exact absolute byte ends!
        win_start = max(0, info.st_size - read_bound)
        data = _read_range(fd, win_start, info.st_size)
    except OSError:
        return None
    finally:
        try:
            os.close(fd)
        except OSError:
            pass

    if win_start > 0:
        cut = data.find(b"\n")
        if cut < 0:
            data, win_start = b"", win_start + len(data)
        else:
            data, win_start = data[cut + 1 :], win_start + cut + 1

    completed = (
        [str(x) for x in previous.get("completed", [])][-MAX_COMPLETED_IDS:]
        if isinstance(previous.get("completed"), list)
        else []
    )
    pending_tasks = (
        {
            str(k): _coerce_command_metadata(v)
            for k, v in previous.get("pending_tasks", {}).items()
            if isinstance(v, Mapping)
        }
        if same and not identity_changed and isinstance(previous.get("pending_tasks"), Mapping)
        else {}
    )

    last_nl = data.rfind(b"\n")
    if last_nl < 0:
        return [], {
            "schema_version": SCHEMA_VERSION,
            "inode": info.st_ino,
            "device": info.st_dev,
            "offset": prev_offset if same else win_start,
            "completed": completed,
            "pending_tasks": pending_tasks,
        }

    complete_bytes = data[: last_nl + 1]
    end = win_start + last_nl + 1
    if same and prev_offset >= end:
        return [], {
            "schema_version": SCHEMA_VERSION,
            "inode": info.st_ino,
            "device": info.st_dev,
            "offset": prev_offset,
            "completed": completed,
            "pending_tasks": pending_tasks,
        }

    raw_lines = complete_bytes.split(b"\n")[:-1]
    if identity_changed:
        # Suppress the ambiguous rebind transition window and clear any
        # pending background tasks launched under the prior identity.
        return [], {
            "schema_version": SCHEMA_VERSION,
            "inode": info.st_ino,
            "device": info.st_dev,
            "offset": end,
            "completed": completed,
            "pending_tasks": {},
        }

    # Compute exact absolute file byte end offset for each raw line and decode
    # all valid JSON objects once (never indexing raw_lines by step_index!).
    line_abs_ends: list[int] = []
    pos_cursor = win_start
    all_decoded_with_ends: list[tuple[int, dict[str, Any]]] = []
    for rline in raw_lines:
        pos_cursor += len(rline) + 1
        line_abs_ends.append(pos_cursor)
        if not rline.strip():
            continue
        try:
            ent = json.loads(rline)
        except (ValueError, RecursionError):
            continue
        if isinstance(ent, dict):
            all_decoded_with_ends.append((pos_cursor, ent))

    turn_entries, found_start, _boundary_step, reached_bof, corrupt_or_gapped = (
        _agy_current_turn_slice_detailed(raw_lines, truncated_at_start=win_start > 0)
    )
    if turn_entries:
        turn_start_pos = max(0, len(all_decoded_with_ends) - len(turn_entries))
        decoded_with_ends: list[tuple[int, Mapping[str, Any]]] = list(
            all_decoded_with_ends[turn_start_pos:]
        )
    else:
        turn_start_pos = len(all_decoded_with_ends)
        decoded_with_ends = []

    # Always slice after the newest Stop-hook block inside the current turn so
    # commands from an earlier blocked Stop attempt are never re-attributed.
    last_block_pos: int | None = None
    for idx, (_ae, ent) in enumerate(decoded_with_ends):
        if ent.get("type") == "SYSTEM_MESSAGE" and _is_agy_stop_hook_block(ent):
            last_block_pos = idx
    if (corrupt_or_gapped or not (found_start or reached_bof)) and last_block_pos is None:
        if same:
            return [], {
                "schema_version": SCHEMA_VERSION,
                "inode": info.st_ino,
                "device": info.st_dev,
                "offset": end,
                "completed": completed,
                "pending_tasks": pending_tasks,
            }
        return None
    if last_block_pos is not None:
        decoded_with_ends = decoded_with_ends[last_block_pos + 1 :]
    elif found_start and not corrupt_or_gapped:
        # Include any wakeup SYSTEM_MESSAGE run that opened this turn (e.g. a
        # background task completion waking the agent after the previous turn
        # closed) so authenticated `slot/task-*` completions are not skipped.
        wakeup_sys: list[tuple[int, Mapping[str, Any]]] = []
        k = turn_start_pos - 1
        while k >= 0 and all_decoded_with_ends[k][1].get("type") == "SYSTEM_MESSAGE":
            if _is_agy_stop_hook_block(all_decoded_with_ends[k][1]):
                break
            wakeup_sys.append(all_decoded_with_ends[k])
            k -= 1
        if wakeup_sys:
            wakeup_sys.reverse()
            decoded_with_ends = wakeup_sys + decoded_with_ends

    seen = set(completed)
    invocations: list[dict[str, Any]] = []
    pending_batch: dict[str, dict[str, Any]] = {}
    generic_idx = 0
    prev_batch_step: int | None = None
    expect_stepless_batch = False
    processed_end = prev_offset if same else win_start
    broke_on_deadline = False

    def _step_int(ent: Mapping[str, Any]) -> int | None:
        val = ent.get("step_index")
        return val if isinstance(val, int) and not isinstance(val, bool) else None

    for abs_end, entry in decoded_with_ends:
        if deadline is not None and time.monotonic() >= deadline:
            broke_on_deadline = True
            break
        step_type = entry.get("type")
        curr_step = _step_int(entry)
        if step_type == "PLANNER_RESPONSE":
            pending_batch = {}
            generic_idx = 0
            prev_batch_step = None
            expect_stepless_batch = False
            raw_calls = entry.get("tool_calls")
            has_any_run_cmd = False
            if isinstance(raw_calls, list):
                for idx, call in enumerate(raw_calls):
                    if not isinstance(call, dict) or str(call.get("name") or "").strip() != "run_command":
                        continue
                    args = call.get("args") if isinstance(call.get("args"), Mapping) else {}
                    cmd_val = _unwrap_agy_arg_string(args.get("CommandLine"))
                    if isinstance(cmd_val, str) and cmd_val.strip():
                        has_any_run_cmd = True
                        if _TEST_PREFILTER.search(cmd_val[:MAX_HEREDOC_INPUT_CHARS]):
                            pending_batch[str(idx)] = extract_command_metadata(cmd_val)
            if has_any_run_cmd:
                if curr_step is not None:
                    prev_batch_step = curr_step
                else:
                    expect_stepless_batch = True
            # Only advance processed_end on PLANNER_RESPONSE if no pending_batch
            # awaits subsequent GENERIC results (so a deadline break right after
            # PLANNER_RESPONSE re-reads the PLANNER_RESPONSE on the next Stop!).
            if not pending_batch and abs_end > processed_end:
                processed_end = abs_end
            continue

        if (pending_batch or prev_batch_step is not None or expect_stepless_batch) and step_type in ("GENERIC", "SYSTEM_MESSAGE"):
            if expect_stepless_batch:
                if curr_step is not None:
                    pending_batch = {}
                    expect_stepless_batch = False
            elif prev_batch_step is None or curr_step != prev_batch_step + 1:
                pending_batch = {}
                prev_batch_step = None
            else:
                prev_batch_step = curr_step

        if step_type == "GENERIC":
            cmd_meta = pending_batch.pop(str(generic_idx), None)
            generic_idx += 1
            if abs_end <= prev_offset:
                continue
            if not cmd_meta or entry.get("status") == "RUNNING":
                if not pending_batch and abs_end > processed_end:
                    processed_end = abs_end
                continue
            content = str(entry.get("content") or "")
            bg_match = _AGY_BG_TASK_RE.match(_strip_agy_step_timestamps(content))
            if bg_match:
                task_id = bg_match.group(1).rstrip(".,;:)")
                if task_id.startswith(f"{slot}/task-"):
                    pending_tasks[task_id] = cmd_meta
                    while len(pending_tasks) > MAX_PENDING_TASKS:
                        pending_tasks.pop(next(iter(pending_tasks)))
                if not pending_batch and abs_end > processed_end:
                    processed_end = abs_end
                continue
            meta_sig = json.dumps(cmd_meta, sort_keys=True, separators=(",", ":"))
            call_sig = f"g:{entry.get('step_index')}:{entry.get('created_at')}:{generic_idx}:{hashlib.sha256(meta_sig.encode('utf-8')).hexdigest()[:16]}"
            key = hashlib.sha256(call_sig.encode("utf-8")).hexdigest()
            if key in seen:
                if not pending_batch and abs_end > processed_end:
                    processed_end = abs_end
                continue
            parsed = _parse_agy_output_and_exit_code(entry, content, transcript_path)
            if parsed is None:
                if not pending_batch and abs_end > processed_end:
                    processed_end = abs_end
                continue
            seen.add(key)
            completed.append(key)
            output, exit_code, cache_hit, cache_miss = parsed
            if not pending_batch and abs_end > processed_end:
                processed_end = abs_end
            invocations.append({
                "command": cmd_meta,
                "output": output,
                "exit_code": exit_code,
                "cache_hit": cache_hit,
                "cache_miss": cache_miss,
                "ts": _parse_entry_timestamp(entry.get("created_at") or entry.get("timestamp")),
                "cursor_end": abs_end,
                "call_key": key,
            })
            continue

        if step_type == "SYSTEM_MESSAGE":
            if abs_end <= prev_offset:
                continue
            content = str(entry.get("content") or "")
            auth_done = _extract_authenticated_agy_task_completion(content, slot)
            if auth_done is None:
                if not pending_batch and abs_end > processed_end:
                    processed_end = abs_end
                continue
            task_id, body_text = auth_done
            cmd_meta = pending_tasks.pop(task_id, None)
            if not cmd_meta:
                if not pending_batch and abs_end > processed_end:
                    processed_end = abs_end
                continue
            key = hashlib.sha256(f"bg:{task_id}".encode("utf-8")).hexdigest()
            if key in seen:
                if not pending_batch and abs_end > processed_end:
                    processed_end = abs_end
                continue
            parsed = _parse_agy_output_and_exit_code(entry, body_text, transcript_path)
            if parsed is None:
                if not pending_batch and abs_end > processed_end:
                    processed_end = abs_end
                continue
            seen.add(key)
            completed.append(key)
            output, exit_code, cache_hit, cache_miss = parsed
            if not pending_batch and abs_end > processed_end:
                processed_end = abs_end
            invocations.append({
                "command": cmd_meta,
                "output": output,
                "exit_code": exit_code,
                "cache_hit": cache_hit,
                "cache_miss": cache_miss,
                "ts": _parse_entry_timestamp(entry.get("created_at") or entry.get("timestamp")),
                "cursor_end": abs_end,
                "call_key": key,
                "bg_task_id": task_id,
                "bg_cmd_meta": cmd_meta,
            })
            continue

        pending_batch = {}
        generic_idx = 0
        prev_batch_step = None
        expect_stepless_batch = False
        if abs_end > processed_end:
            processed_end = abs_end

    # If a batch is still open at EOF (e.g. partial turn), hold cursor BEFORE
    # the owning PLANNER_RESPONSE (`processed_end`) so the remaining GENERIC
    # steps still pair with their PLANNER_RESPONSE on the next Stop!
    final_offset = processed_end if (broke_on_deadline or pending_batch) else end
    return invocations, {
        "schema_version": SCHEMA_VERSION,
        "inode": info.st_ino,
        "device": info.st_dev,
        "offset": final_offset,
        "completed": completed[-MAX_COMPLETED_IDS:],
        "pending_tasks": pending_tasks,
    }


def advance_and_classify(
    payload: Mapping[str, Any],
    slot: str,
    *,
    host: str,
    home: Path,
    agent_uuid: str,
    client_session_id: str,
    deadline: float | None = None,
) -> tuple[list[tuple[dict[str, Any], dict[str, Any]]], int, bool] | None:
    """Collect, classify, and commit cursor only through classified entries."""
    path = cursor_path(home, slot, host)
    lock_wait = min(_lock_timeout_s(), MAX_LOCK_WAIT_S)
    if deadline is not None:
        lock_wait = max(0.05, min(lock_wait, deadline - time.monotonic()))
    with _state_lock(path, timeout_s=lock_wait):
        state = _read_state(path)
        slot_digest = _slot_hash(f"{host}:{slot}")
        identity_digest = _slot_hash(f"{agent_uuid}:{client_session_id}")
        identity_changed = False
        if state.get("slot_hash") != slot_digest:
            state = {}
        elif state.get("identity_hash") != identity_digest:
            identity_changed = True
            state = {
                "schema_version": state.get("schema_version", SCHEMA_VERSION),
                "inode": state.get("inode"),
                "device": state.get("device"),
                "offset": state.get("offset", 0),
                "completed": (
                    [str(x) for x in state.get("completed", [])][-MAX_COMPLETED_IDS:]
                    if isinstance(state.get("completed"), list)
                    else []
                ),
            }
        prev_offset = int(state.get("offset", 0) or 0)
        if host == "codex":
            collected = collect_codex_commands(
                payload.get("transcript_path"),
                state,
                slot=slot,
                identity_changed=identity_changed,
                deadline=deadline,
            )
        elif host == "agy":
            collected = collect_agy_commands(
                payload,
                state,
                slot=slot,
                identity_changed=identity_changed,
                deadline=deadline,
            )
        else:
            return None
        if collected is None:
            return None
        invocations, next_state = collected

        ledger_scope = f"{host}:{slot}:{agent_uuid}:{client_session_id}"
        emittable: list[tuple[dict[str, Any], dict[str, Any]]] = []
        withheld = 0
        budget_hit = False
        last_classified_end = prev_offset
        unclassified_keys: set[str] = set()

        for idx, inv in enumerate(invocations):
            if deadline is not None and time.monotonic() >= deadline:
                budget_hit = True
                for skipped in invocations[idx:]:
                    if skipped.get("call_key"):
                        unclassified_keys.add(str(skipped["call_key"]))
                    if skipped.get("bg_task_id") and isinstance(skipped.get("bg_cmd_meta"), dict):
                        pt = next_state.get("pending_tasks")
                        if isinstance(pt, dict):
                            pt[str(skipped["bg_task_id"])] = skipped["bg_cmd_meta"]
                break
            verdict = classify_test_command(
                command=inv["command"],
                output=inv["output"],
                exit_code=inv["exit_code"],
                slot=ledger_scope,
                home=home,
                now=inv.get("ts"),
                cache_hit=bool(inv.get("cache_hit")),
                cache_miss=inv.get("cache_miss"),
            )
            if isinstance(inv.get("cursor_end"), int):
                last_classified_end = max(last_classified_end, int(inv["cursor_end"]))
            emit_type = verdict.get("emit")
            if emit_type in ("test_passed", "test_failed"):
                emittable.append((inv, verdict))
            elif verdict.get("kind") is not None:
                withheld += 1
                _append_withheld_ledger(
                    home=home,
                    agent_uuid=agent_uuid,
                    host=host,
                    verdict=verdict,
                    now=inv.get("ts"),
                )

        if budget_hit:
            next_state["offset"] = last_classified_end
            if unclassified_keys and isinstance(next_state.get("completed"), list):
                next_state["completed"] = [
                    k for k in next_state["completed"] if k not in unclassified_keys
                ]

        next_state["slot_hash"] = slot_digest
        next_state["identity_hash"] = identity_digest
        next_state["updated_at"] = time.time()
        _write_state(path, next_state)
    return emittable, withheld, budget_hit


def post_harness_outcome(
    server_url: str,
    operator_token: str,
    body: Mapping[str, Any],
    *,
    timeout: float = 2.0,
) -> bool:
    """POST one external_signal outcome to /v1/harness/outcome."""
    url = f"{server_url.rstrip('/')}/v1/harness/outcome"
    headers = governance_json_headers()
    headers["X-Unitares-Operator"] = operator_token
    req = urllib.request.Request(
        url,
        data=json.dumps(dict(body)).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with authorization_safe_urlopen(req, timeout=timeout) as resp:
            status = getattr(resp, "status", 200)
            read_limited_response(resp, max_bytes=65536)
            return 200 <= int(status) < 300
    except (
        InsecureBearerTransportError,
        urllib.error.URLError,
        TimeoutError,
        OSError,
        ValueError,
    ):
        return False


def build_outcome_body(
    *,
    agent_uuid: str,
    client_session_id: str,
    host: str,
    verdict: Mapping[str, Any],
) -> dict[str, Any]:
    return {
        "agent_uuid": agent_uuid,
        "outcome_type": verdict["emit"],
        "session_id": client_session_id,
        "verification_source": "external_signal",
        "detail": {
            "runner": verdict.get("runner"),
            "passed": verdict.get("passed"),
            "failed": verdict.get("failed"),
            "errors": verdict.get("errors"),
            "failure_kind": verdict.get("kind"),
            "targets": list(verdict.get("targets") or []),
            "tree_modified_in_command": bool(verdict.get("tree_modified_in_command")),
            "resolved_after_s": verdict.get("resolved_after_s"),
            "classifier": CLASSIFIER_VERSION,
            "host_family": host,
        },
    }


def _sender_accepts_timeout(fn: Callable[..., bool]) -> bool:
    try:
        sig = inspect.signature(fn)
    except (TypeError, ValueError):
        return False
    return "timeout" in sig.parameters or any(
        p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values()
    )


def run(
    payload_text: str,
    *,
    agent_uuid: str,
    client_session_id: str,
    slot: str,
    server_url: str,
    host: str,
    home: Path | None = None,
    sender: Callable[..., bool] | None = None,
) -> str:
    """Scan unread host transcript commands at Stop and emit verified test outcomes."""
    deadline = time.monotonic() + TOTAL_HELPER_BUDGET_S
    if host not in {"codex", "agy"}:
        return "skip_unsupported_host"
    if not enabled(host):
        return "skip_disabled"
    if not agent_uuid or not client_session_id or not slot:
        return "skip_unbound"
    if not _server_is_loopback(server_url) and not _explicit_opt_in(
        os.environ.get("UNITARES_ALLOW_REMOTE_OPERATOR_TOKEN")
    ):
        return "skip_untrusted_remote_server"
    resolved_home = home or Path.home()
    operator_token = resolve_operator_token(resolved_home)
    if not operator_token:
        return "skip_no_operator_token"
    try:
        payload = json.loads(payload_text) if payload_text.strip() else {}
    except json.JSONDecodeError:
        return "skip_invalid_payload"
    if not isinstance(payload, dict):
        return "skip_invalid_payload"
    if host == "codex" and payload.get("session_id") != slot:
        return "skip_session_mismatch"

    try:
        outcome = advance_and_classify(
            payload,
            slot,
            host=host,
            home=resolved_home,
            agent_uuid=agent_uuid,
            client_session_id=client_session_id,
            deadline=deadline,
        )
    except _HelperBudgetTimeout:
        return "budget_exhausted"
    except Exception:
        return "ledger_error"
    if outcome is None:
        return "skip_no_transcript"
    emittable, withheld, budget_hit = outcome
    if not emittable and not withheld and not budget_hit:
        return "skip_nothing_new"

    dropped = 0
    if len(emittable) > MAX_POSTS_PER_STOP:
        overflow = emittable[:-MAX_POSTS_PER_STOP]
        dropped = len(overflow)
        for inv, verdict in overflow:
            dropped_verdict = dict(verdict)
            dropped_verdict["kind"] = "cap_dropped"
            dropped_verdict["suppress_reason"] = "exceeded_max_posts_per_stop"
            _append_withheld_ledger(
                home=resolved_home,
                agent_uuid=agent_uuid,
                host=host,
                verdict=dropped_verdict,
                now=inv.get("ts"),
            )
    to_post = emittable[-MAX_POSTS_PER_STOP:]
    deliver = sender or post_harness_outcome
    accepts_timeout = _sender_accepts_timeout(deliver)
    emitted = 0
    failed_posts = 0
    for idx, (inv, verdict) in enumerate(to_post):
        remaining = deadline - time.monotonic()
        if remaining < MIN_POST_TIMEOUT_S:
            budget_hit = True
            for rem_inv, rem_verdict in to_post[idx:]:
                b_verdict = dict(rem_verdict)
                b_verdict["kind"] = "budget_dropped"
                b_verdict["suppress_reason"] = "helper_budget_exhausted"
                _append_withheld_ledger(
                    home=resolved_home,
                    agent_uuid=agent_uuid,
                    host=host,
                    verdict=b_verdict,
                    now=rem_inv.get("ts"),
                )
            failed_posts += len(to_post) - idx
            break
        body = build_outcome_body(
            agent_uuid=agent_uuid,
            client_session_id=client_session_id,
            host=host,
            verdict=verdict,
        )
        try:
            if accepts_timeout:
                ok = deliver(
                    server_url,
                    operator_token,
                    body,
                    timeout=min(TOTAL_HELPER_BUDGET_S, remaining),
                )
            else:
                ok = deliver(server_url, operator_token, body)
        except _HelperBudgetTimeout:
            budget_hit = True
            ok = False
        except Exception:
            ok = False
        if ok:
            emitted += 1
        else:
            failed_posts += len(to_post) - idx
            break

    if emitted > 0:
        if failed_posts > 0 or budget_hit:
            return "partial_failed"
        return "sent_capped" if dropped > 0 else "sent"
    if budget_hit:
        return "budget_exhausted"
    if failed_posts > 0:
        return "post_failed"
    if withheld > 0:
        return "withheld"
    return "skip_nothing_new"


def _cli() -> int:
    parser = argparse.ArgumentParser(
        description="Emit verified test_passed / test_failed outcomes at Stop"
    )
    parser.add_argument("--host", choices=("codex", "agy"), required=True)
    parser.add_argument("--uuid", default="")
    parser.add_argument("--client-session-id", default="")
    parser.add_argument("--slot", default="")
    parser.add_argument("--server-url", default="http://localhost:8767")
    args = parser.parse_args()

    has_itimer = hasattr(signal, "ITIMER_REAL") and hasattr(signal, "SIGALRM")
    prev_handler = None
    if has_itimer:
        def _on_alarm(_signum: int, _frame: Any) -> None:
            raise _HelperBudgetTimeout("test_outcomes wall-clock budget exceeded")

        prev_handler = signal.signal(signal.SIGALRM, _on_alarm)
        signal.setitimer(signal.ITIMER_REAL, TOTAL_HELPER_BUDGET_S)

    try:
        payload_text = "" if sys.stdin.isatty() else sys.stdin.read()
        status = run(
            payload_text,
            agent_uuid=args.uuid.strip(),
            client_session_id=args.client_session_id.strip(),
            slot=args.slot.strip(),
            server_url=args.server_url,
            host=args.host,
        )
    except _HelperBudgetTimeout:
        status = "budget_exhausted"
    finally:
        if has_itimer:
            signal.setitimer(signal.ITIMER_REAL, 0.0)
            if prev_handler is not None:
                signal.signal(signal.SIGALRM, prev_handler)

    print(status)
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli())
