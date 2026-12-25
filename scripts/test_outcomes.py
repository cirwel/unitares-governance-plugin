#!/usr/bin/env python3
"""Emit verified external test outcomes at Stop for Codex, Antigravity, and opt-in Claude.

Reads the unread portion of the host session transcript under a per-slot cursor,
classifies completed pytest / test-cache.sh runs with the v2 red-step / induced-
failure guard, and posts genuine ``test_passed`` / ``test_failed`` events to
``POST /v1/harness/outcome`` with ``verification_source="external_signal"``.

Privacy & trust boundary:
- ``/v1/harness/outcome`` requires an operator credential (``X-Unitares-Operator``).
  When no operator token is configured, this helper exits cleanly before
  creating local cursor files or making network calls.
- Operator credentials are sent only to loopback ``UNITARES_SERVER_URL`` origins
  unless ``UNITARES_ALLOW_REMOTE_OPERATOR_TOKEN`` is explicitly set to an
  affirmative value (``1`` / ``true`` / ``yes`` / ``on``).
- Raw shell commands are never persisted to disk or transmitted over HTTP:
  command clauses are reduced in memory to structural metadata (``runner``,
  sanitized test ``targets`` extracted strictly from test-runner positional
  arguments, and boolean write/induced flags).
- Cursor watermarks (``inode``, ``device``, ``offset``, ``completed``) persist
  across slot identity rebinds so prior transcript items are never replayed
  under a new identity, while pending in-flight tasks and resolution ledgers
  are isolated per ``(host, slot, agent_uuid, client_session_id)``.
- Whole-helper wall-clock execution is bounded by ``TOTAL_HELPER_BUDGET_S`` (2.0s).
"""

from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import os
import re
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
    _SPILLED_FILE_RE,
    _agy_current_turn_slice,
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
    _blocks,
    _entries,
    _never_ran,
    _opens_a_turn,
    _read_range,
    _slot_hash,
)

SCHEMA_VERSION = 2
CLASSIFIER_VERSION = "v3-2026-12-25"
CURSOR_DIRNAME = "test-outcomes"
RESOLUTION_WINDOW_S = 24 * 3600
MAX_PENDING_TASKS = 16
MAX_POSTS_PER_STOP = 8
TOTAL_HELPER_BUDGET_S = 2.0
MIN_POST_TIMEOUT_S = 0.25
MAX_OUTPUT_TAIL_CHARS = 16000
MAX_COMMAND_SCAN_CHARS = 32768
SPILLED_TAIL_BYTES = 32768
HEADER_BOUND_BYTES = 1024 * 1024

_AFFIRMATIVE_VALUES = frozenset({"1", "true", "yes", "on"})

_ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
_HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")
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
_NO_TESTS_RAN_RE = re.compile(r"\bno\s+tests\s+ran\b", re.IGNORECASE)
_PYTEST_FAILURE_EVIDENCE = re.compile(
    r"(?:^INTERNALERROR>|^ERROR\s+collecting\s+|^FAILED\s+\S+::|^ERROR\s+\S+::"
    r"|Interrupted:\s+\d+\s+errors?\s+during\s+collection|Fatal Python error:)",
    re.MULTILINE,
)
_TEST_PREFILTER = re.compile(r"\bpy\.?test\b|test-cache\.sh")
_REDIRECT = re.compile(r"(?:\d*>>?)(?!&)\s*(['\"]?)([^\s;|&>()'\"]+)\1")
_CLEAN_TARGET_RE = re.compile(
    r"^([A-Za-z0-9_./-]*test[A-Za-z0-9_./-]*\.py(?:::[A-Za-z_][A-Za-z0-9_:]*)?)(?:\[.*\])?$"
)
_TARGET_SCRUB_RE = re.compile(r"(?:^|[\s=])[A-Za-z0-9_./-]*test[A-Za-z0-9_./-]*\.py(?:::[^\s;|&)]+)?")
_K_SELECTOR_RE = re.compile(r"(?:^|\s)-k\s+(?:'[^']*'|\"[^\"]*\"|\S+)")
_WRITE_CALL = re.compile(
    r"write_text\(|\bopen\(|\.write\(|\.writelines\(|\bshutil\.(?:copy|move)\b"
)
_INDUCED = re.compile(
    r"(?:^|[\s#;])(?:"
    r"simulate\s+(?:a\s+)?(?:fail(?:ure)?|regression|break|error)\b"
    r"|deliberately\b"
    r"|induce[sd]?\b"
    r"|expect(?:ed|ing)?[\s_-]*(?:to\s+)?fail\b"
    r"|regression\s+this\s+test\b"
    r")|\bgit\s+stash\b|\.bak\b",
    re.IGNORECASE,
)

_TOKEN_LINE_RE = re.compile(
    r"^\s*(?:export\s+)?UNITARES_OPERATOR_TOKEN\s*=\s*(.*?)\s*$"
)
_AGY_EXIT_CODE_RE = re.compile(r"Command exited with code (-?\d+)\.")
_AGY_BG_TASK_RE = re.compile(
    r"Tool is running as a background task with task id:\s*([^\s\"'<>]+)"
)
_AGY_AUTH_TASK_DONE_RE = re.compile(
    r"^\[Message\](?:\s+timestamp=\S+)?\s+sender=(\S+)(?:\s+priority=\S+)?"
    r'\s+content=Task id "([^"]+)" finished with result:(?:\r?\n|$)'
)
_ENV_ASSIGN_TOKEN_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=.*$")
_PYTHON_BIN_RE = re.compile(r"^python(?:\d+(?:\.\d+)*)?$")
_PY_TOKEN_SPLIT_RE = re.compile(r"[\s'\"`()\[\]{},;:=<>|&]+")

# Pytest flags that consume the next separate argument token (so that argument
# is never mistaken for a positional test target).
_PYTEST_ARG_FLAGS = frozenset({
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
    "-- junit-xml",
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
    "--password",
    "--passwd",
    "--token",
    "--secret",
    "--api-key",
    "--apikey",
})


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
    if host == "claude":
        return _explicit_opt_in(os.environ.get("UNITARES_TEST_OUTCOMES_CLAUDE"))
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
        if len(lines) == 1 and "=" not in lines[0]:
            return lines[0]
    return ""


def resolve_operator_token(home: Path | None = None) -> str:
    """Resolve UNITARES_OPERATOR_TOKEN from env or standard operator-neutral files."""
    direct = (os.environ.get("UNITARES_OPERATOR_TOKEN") or "").strip()
    if direct:
        return direct

    token_file = (os.environ.get("UNITARES_OPERATOR_TOKEN_FILE") or "").strip()
    if token_file:
        text = _read_private_file_text(Path(token_file).expanduser())
        parsed = _parse_token_from_env_text(text, allow_bare=True)
        if parsed:
            return parsed

    secrets_file = (os.environ.get("UNITARES_SECRETS_FILE") or "").strip()
    if secrets_file:
        text = _read_private_file_text(Path(secrets_file).expanduser())
        parsed = _parse_token_from_env_text(text, allow_bare=False)
        if parsed:
            return parsed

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


MAX_HEREDOC_INPUT_CHARS = 524288


def _strip_heredocs(command: str) -> tuple[str, list[tuple[str, str]]]:
    bounded = command[:MAX_HEREDOC_INPUT_CHARS]
    lines = bounded.split("\n")
    kept: list[str] = []
    bodies: list[tuple[str, str]] = []
    idx = 0
    while idx < len(lines):
        line = lines[idx]
        kept.append(line)
        match = _HEREDOC.search(line)
        if match:
            delimiter = match.group(2)
            prefix = line[: match.start()]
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


def _split_shell_clauses(text: str) -> list[list[str]]:
    """Split shell text into token lists per command clause, respecting quotes."""
    clauses: list[list[str]] = []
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
                idx += 2
            else:
                idx += 1
            continue
        buf.append(ch)
        token_started = True
        idx += 1

    flush_clause()
    return clauses


def _targets_from_runner_args(args: list[str]) -> list[str]:
    """Extract sanitized test targets from positional arguments of a test runner."""
    targets: list[str] = []
    idx = 0
    n = len(args)
    while idx < n:
        tok = args[idx]
        if tok == "--":
            idx += 1
            continue
        if tok in _PYTEST_ARG_FLAGS:
            idx += 2
            continue
        if tok.startswith("-"):
            idx += 1
            continue
        # Skip redirect tokens attached without spaces (e.g. >out.log or 2>&1).
        if ">" in tok or "<" in tok:
            idx += 1
            continue
        match = _CLEAN_TARGET_RE.match(tok)
        if match:
            target = match.group(1)
            if len(target) <= 200 and ".." not in Path(target.split("::", 1)[0]).parts:
                targets.append(target)
        idx += 1
    return targets


def _inspect_clause(
    tokens: list[str], *, depth: int = 0
) -> tuple[set[str], str | None, list[str], set[str]]:
    """Inspect one shell clause -> ``(kinds, runner, targets, inline_written_paths)``."""
    pos = 0
    n = len(tokens)
    while pos < n and _ENV_ASSIGN_TOKEN_RE.match(tokens[pos]):
        pos += 1
    if pos >= n:
        return {"setup"}, None, [], set()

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
            return {"other"}, None, [], set()
        break

    if pos >= n:
        return {"setup"}, None, [], set()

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
        "true",
        "ulimit",
        "umask",
    }:
        return {"setup"}, None, [], set()

    if base in {"pytest", "py.test", "test-cache.sh"}:
        return {"test"}, base, _targets_from_runner_args(rest), set()

    if base in {"sh", "bash", "zsh", "dash", "ksh"}:
        if len(rest) >= 2 and rest[0] in {"-c", "-lc"} and depth < 2:
            kinds: set[str] = set()
            runner: str | None = None
            targets: list[str] = []
            written: set[str] = set()
            for sub in _split_shell_clauses(rest[1]):
                sk, sr, st, sw = _inspect_clause(sub, depth=depth + 1)
                kinds.update(sk)
                if runner is None and sr is not None:
                    runner = sr
                targets.extend(st)
                written.update(sw)
            return (kinds or {"setup"}), runner, targets, written
        for idx, arg in enumerate(rest):
            if not arg.startswith("-"):
                if arg.rsplit("/", 1)[-1] == "test-cache.sh":
                    return {"test"}, "test-cache.sh", _targets_from_runner_args(rest[idx + 1 :]), set()
                break
        return {"other"}, None, [], set()

    if _PYTHON_BIN_RE.match(base):
        idx = pos + 1
        while idx < n:
            tok = tokens[idx]
            if tok == "-m":
                if idx + 1 < n and tokens[idx + 1] in {"pytest", "py.test"}:
                    return (
                        {"test"},
                        tokens[idx + 1],
                        _targets_from_runner_args(tokens[idx + 2 :]),
                        set(),
                    )
                return {"other"}, None, [], set()
            if tok == "-c" and idx + 1 < n:
                code = tokens[idx + 1]
                written_py = set(_extract_py_paths_linear(code)) if _WRITE_CALL.search(code) else set()
                return {"other"}, None, [], written_py
            if tok in {"-W", "-X", "--check-hash-based-pycs"} and idx + 1 < n:
                idx += 2
                continue
            if tok.startswith("-"):
                idx += 1
                continue
            break
        return {"other"}, None, [], set()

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
                return _inspect_clause(rest[idx:], depth=depth + 1)
        return {"other"}, None, [], set()

    inline_written: set[str] = set()
    if base in {"tee", "cp", "mv", "install"}:
        for arg in rest:
            if not arg.startswith("-"):
                inline_written.update(_extract_py_paths_linear(arg))
    elif base == "sed" and any(arg == "-i" or arg.startswith("-i") for arg in rest):
        for arg in rest:
            if not arg.startswith("-"):
                inline_written.update(_extract_py_paths_linear(arg))
    return {"other"}, None, [], inline_written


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


def _command_has_induced_marker(command: str) -> bool:
    bounded = command[:MAX_COMMAND_SCAN_CHARS]
    scrubbed = _TARGET_SCRUB_RE.sub(" ", bounded)
    scrubbed = _K_SELECTOR_RE.sub(" ", scrubbed)
    return bool(_INDUCED.search(scrubbed))


def extract_command_metadata(command: str) -> dict[str, Any]:
    """Reduce a raw shell command in memory to secret-free structural metadata."""
    stripped, heredocs = _strip_heredocs(command)
    bounded = stripped
    kinds: set[str] = set()
    runner: str | None = None
    targets_accum: list[str] = []
    inline_written: set[str] = set()

    for clause in _split_shell_clauses(stripped):
        ck, cr, ct, cw = _inspect_clause(clause)
        kinds.update(ck)
        if runner is None and cr is not None:
            runner = cr
        targets_accum.extend(ct)
        inline_written.update(cw)

    has_test_cmd = "test" in kinds
    has_other_cmd = "other" in kinds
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
        "has_other_cmd": has_other_cmd,
        "pytest_only_in_heredoc": pytest_only_in_heredoc,
        "runner": runner,
        "targets": sorted(set(targets_accum))[:32],
        "wrote_test": wrote_test,
        "tree_modified": bool(written),
        "induced": _command_has_induced_marker(bounded) if has_test_cmd else False,
    }


def _coerce_command_metadata(raw: Mapping[str, Any] | str) -> dict[str, Any]:
    if isinstance(raw, str):
        return extract_command_metadata(raw)
    targets = [
        str(t)
        for t in (raw.get("targets") or [])
        if isinstance(t, str) and _CLEAN_TARGET_RE.match(t)
    ]
    runner = raw.get("runner")
    if runner not in {"pytest", "py.test", "test-cache.sh"}:
        runner = None
    return {
        "has_test_cmd": bool(raw.get("has_test_cmd")),
        "has_other_cmd": bool(raw.get("has_other_cmd")),
        "pytest_only_in_heredoc": bool(raw.get("pytest_only_in_heredoc")),
        "runner": runner,
        "targets": sorted(set(targets))[:32],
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
    command: str | Mapping[str, Any],
    output: str,
    exit_code: str,
    slot: str,
    home: Path | None = None,
    now: float | None = None,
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

    try:
        code_int = int(str(exit_code).strip())
    except (TypeError, ValueError):
        result["suppress_reason"] = "missing_exit_code"
        result["kind"] = "no_run"
        return result

    clean_output = _ANSI_ESCAPE_RE.sub("", (output or "")[-MAX_OUTPUT_TAIL_CHARS:])
    counts, summary_count = _parse_counts(clean_output)
    result.update(counts)
    has_summary = summary_count > 0
    has_counted_failure = bool((counts["failed"] or 0) > 0 or (counts["errors"] or 0) > 0)
    has_explicit_failure = bool(_PYTEST_FAILURE_EVIDENCE.search(clean_output))

    is_failed = has_counted_failure or has_explicit_failure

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

    targets = result["targets"]
    analysis_root = _analysis_dir(home or Path.home())

    if is_failed:
        if meta["wrote_test"]:
            result["kind"] = "red_step"
            result["suppress_reason"] = "wrote_test_file_in_same_command"
            return result
        if meta["induced"]:
            result["kind"] = "induced"
            result["suppress_reason"] = "explicit_induced_or_controlled_marker"
            return result
        result["kind"] = "regression"
        result["emit"] = "test_failed"
        if slot and now is not None:
            lpath = _resolution_ledger_path(analysis_root, slot)
            ledger = _load_resolution_ledger(lpath, now=float(now))
            for target in targets or ["<all>"]:
                ledger[target] = float(now)
            _save_resolution_ledger(lpath, ledger)
        return result

    result["kind"] = "pass"
    result["emit"] = "test_passed"
    if slot and now is not None:
        lpath = _resolution_ledger_path(analysis_root, slot)
        ledger = _load_resolution_ledger(lpath, now=float(now))
        ages = [
            float(now) - ledger.pop(target)
            for target in list(targets or ["<all>"])
            if target in ledger and float(now) >= ledger[target]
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


def _normalize_codex_command(raw_cmd: Any) -> str:
    if isinstance(raw_cmd, str):
        return raw_cmd
    if isinstance(raw_cmd, list) and all(isinstance(part, str) for part in raw_cmd):
        if (
            len(raw_cmd) >= 3
            and raw_cmd[1] in {"-c", "-lc"}
            and raw_cmd[0].rsplit("/", 1)[-1] in {"sh", "bash", "zsh", "dash", "ksh"}
        ):
            return raw_cmd[2]
        return " ".join(raw_cmd)
    return ""


def _codex_command_output(item: Mapping[str, Any]) -> str:
    agg = item.get("aggregated_output")
    if isinstance(agg, str) and agg:
        return agg[-MAX_OUTPUT_TAIL_CHARS:]
    parts = [
        str(item.get(key))
        for key in ("stdout", "stderr", "output")
        if isinstance(item.get(key), str) and item.get(key)
    ]
    return "\n".join(parts)[-MAX_OUTPUT_TAIL_CHARS:]


def collect_codex_commands(
    transcript_path: Any,
    state: Mapping[str, Any] | None,
    *,
    slot: str,
    read_bound: int = READ_BOUND_BYTES,
    deadline: float | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]] | None:
    """Extract unread completed Codex CommandExecution items for ``slot``."""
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
    entries = _entries(data)
    end = start + data.rfind(b"\n") + 1
    if not same:
        for index in range(len(entries) - 1, -1, -1):
            row = entries[index][1]
            p = row.get("payload", {})
            if (
                row.get("type") == "event_msg"
                and isinstance(p, dict)
                and p.get("type") == "task_started"
            ):
                entries = entries[index + 1 :]
                break
        else:
            return None

    completed = (
        [str(x) for x in previous.get("completed", [])]
        if same and isinstance(previous.get("completed"), list)
        else []
    )
    seen = set(completed)
    invocations: list[dict[str, Any]] = []

    for _, entry in entries:
        if deadline is not None and time.monotonic() >= deadline:
            break
        if entry.get("type") != "event_msg":
            continue
        p = entry.get("payload")
        if not isinstance(p, dict) or p.get("type") != "item_completed" or p.get("thread_id") != slot:
            continue
        item = p.get("item")
        if not isinstance(item, dict) or item.get("type") != "CommandExecution":
            continue
        status = item.get("status")
        if status not in {"completed", "failed"}:
            continue
        call_id = item.get("id")
        if not isinstance(call_id, str) or not call_id:
            continue
        raw_code = item.get("exit_code")
        if not (isinstance(raw_code, int) and not isinstance(raw_code, bool)):
            continue
        if status == "failed" and raw_code == 0:
            continue
        exit_code = str(raw_code)
        key = hashlib.sha256(call_id.encode("utf-8")).hexdigest()
        if key in seen:
            continue
        seen.add(key)
        completed.append(key)
        command = _normalize_codex_command(item.get("command"))
        if not command or not _TEST_PREFILTER.search(command[:MAX_COMMAND_SCAN_CHARS]):
            continue
        invocations.append({
            "command": extract_command_metadata(command),
            "output": _codex_command_output(item),
            "exit_code": exit_code,
            "ts": _parse_entry_timestamp(entry.get("timestamp") or item.get("completed_at")),
        })

    return invocations, {
        "schema_version": SCHEMA_VERSION,
        "inode": info.st_ino,
        "device": info.st_dev,
        "offset": end,
        "completed": completed[-MAX_COMPLETED_IDS:],
    }


def _read_agy_spilled_tail(content: str, transcript_path: str) -> str:
    if not transcript_path or "file://" not in content:
        return ""
    match = _SPILLED_FILE_RE.search(content)
    if not match:
        return ""
    spilled_path = match.group(1).rstrip(".,;:)")
    if not spilled_path or ".." in Path(spilled_path).parts:
        return ""
    try:
        steps_root = Path(os.path.realpath(transcript_path)).parent.parent / "steps"
        spilled_real = Path(os.path.realpath(spilled_path))
        if steps_root not in spilled_real.parents:
            return ""
        if not _dir_is_safe_owned(steps_root) or not _dir_is_safe_owned(spilled_real.parent):
            return ""
        fd = _open_regular_transcript_fd(spilled_path, check_write_bits=True)
        if fd is None:
            return ""
        try:
            size = os.lseek(fd, 0, os.SEEK_END)
            start = max(0, size - SPILLED_TAIL_BYTES)
            os.lseek(fd, start, os.SEEK_SET)
            raw = os.read(fd, SPILLED_TAIL_BYTES)
        finally:
            try:
                os.close(fd)
            except OSError:
                pass
        return raw.decode("utf-8", errors="replace")
    except OSError:
        return ""


def _parse_agy_output_and_exit_code(
    entry: Mapping[str, Any], content: str, transcript_path: str
) -> tuple[str, str] | None:
    raw_ec = entry.get("exit_code")
    if isinstance(raw_ec, int) and not isinstance(raw_ec, bool):
        exit_code = str(raw_ec)
    else:
        match = _AGY_EXIT_CODE_RE.search(content)
        if not match:
            return None
        exit_code = match.group(1)

    spilled = _read_agy_spilled_tail(content, transcript_path)
    combined = f"{content}\n{spilled}" if spilled else content
    return combined[-MAX_OUTPUT_TAIL_CHARS:], exit_code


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
    read_bound: int = READ_BOUND_BYTES,
    deadline: float | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]] | None:
    """Extract unread completed Antigravity run_command executions for ``slot``."""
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
        offset = previous.get("offset", 0) if same else 0
        if not isinstance(offset, int) or offset < 0 or offset > info.st_size:
            offset, same = 0, False
        start = max(offset, info.st_size - read_bound)
        data = _read_range(fd, start, info.st_size)
    except OSError:
        return None
    finally:
        try:
            os.close(fd)
        except OSError:
            pass

    if start > 0 and (start != offset or not same):
        cut = data.find(b"\n")
        if cut < 0:
            data, start = b"", start + len(data)
        else:
            data, start = data[cut + 1 :], start + cut + 1

    def _restore_batch_counters() -> tuple[int, int | None, bool]:
        if not same:
            return 0, None, False
        try:
            g_idx = int(previous.get("generic_idx", 0))
        except (TypeError, ValueError):
            g_idx = 0
        raw_pbs = previous.get("prev_batch_step")
        pbs = raw_pbs if isinstance(raw_pbs, int) and not isinstance(raw_pbs, bool) else None
        return g_idx, pbs, bool(previous.get("expect_stepless_batch", False))

    def _restore_meta_map(raw_map: Any) -> dict[str, dict[str, Any]]:
        if not same or not isinstance(raw_map, Mapping):
            return {}
        restored: dict[str, dict[str, Any]] = {}
        for k, v in raw_map.items():
            if isinstance(v, Mapping):
                restored[str(k)] = _coerce_command_metadata(v)
        return restored

    last_nl = data.rfind(b"\n")
    if last_nl < 0:
        g_idx, pbs, exp_stepless = _restore_batch_counters()
        prev_pb = _restore_meta_map(previous.get("pending_batch"))
        prev_pt = _restore_meta_map(previous.get("pending_tasks"))
        return [], {
            "schema_version": SCHEMA_VERSION,
            "inode": info.st_ino,
            "device": info.st_dev,
            "offset": start,
            "completed": [str(x) for x in previous.get("completed", [])][-MAX_COMPLETED_IDS:] if same and isinstance(previous.get("completed"), list) else [],
            "generic_idx": g_idx if prev_pb else 0,
            "prev_batch_step": pbs if prev_pb else None,
            "expect_stepless_batch": exp_stepless if prev_pb else False,
            "pending_batch": prev_pb,
            "pending_tasks": prev_pt,
        }

    complete_bytes = data[: last_nl + 1]
    end = start + last_nl + 1

    if not same:
        raw_lines = complete_bytes.split(b"\n")[:-1]
        turn_entries, found_start, _boundary, reached_bof = _agy_current_turn_slice(
            raw_lines, truncated_at_start=start > 0
        )
        if not (found_start or reached_bof):
            last_block: int | None = None
            for pos, ent in enumerate(turn_entries):
                if ent.get("type") == "SYSTEM_MESSAGE" and _is_agy_stop_hook_block(ent):
                    last_block = pos
            if last_block is None:
                return None
            entries = turn_entries[last_block + 1 :]
        else:
            entries = turn_entries
        completed: list[str] = []
        pending_batch: dict[str, dict[str, Any]] = {}
        pending_tasks: dict[str, dict[str, Any]] = {}
        generic_idx = 0
        prev_batch_step: int | None = None
        expect_stepless_batch = False
    else:
        entries = [ent for _, ent in _entries(complete_bytes)]
        completed = (
            [str(x) for x in previous.get("completed", [])]
            if isinstance(previous.get("completed"), list)
            else []
        )
        pending_batch = _restore_meta_map(previous.get("pending_batch"))
        pending_tasks = _restore_meta_map(previous.get("pending_tasks"))
        generic_idx, prev_batch_step, expect_stepless_batch = _restore_batch_counters()

    seen = set(completed)
    invocations: list[dict[str, Any]] = []

    def _step_int(ent: Mapping[str, Any]) -> int | None:
        val = ent.get("step_index")
        return val if isinstance(val, int) and not isinstance(val, bool) else None

    for entry in entries:
        if deadline is not None and time.monotonic() >= deadline:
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
                        if _TEST_PREFILTER.search(cmd_val[:MAX_COMMAND_SCAN_CHARS]):
                            pending_batch[str(idx)] = extract_command_metadata(cmd_val)
            if has_any_run_cmd:
                if curr_step is not None:
                    prev_batch_step = curr_step
                else:
                    expect_stepless_batch = True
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
            if not cmd_meta or entry.get("status") == "RUNNING":
                continue
            content = str(entry.get("content") or "")
            bg_match = _AGY_BG_TASK_RE.search(content)
            if bg_match:
                task_id = bg_match.group(1).rstrip(".,;:)")
                if task_id.startswith(f"{slot}/task-"):
                    pending_tasks[task_id] = cmd_meta
                    while len(pending_tasks) > MAX_PENDING_TASKS:
                        pending_tasks.pop(next(iter(pending_tasks)))
                continue
            meta_sig = json.dumps(cmd_meta, sort_keys=True, separators=(",", ":"))
            call_sig = f"g:{entry.get('step_index')}:{entry.get('created_at')}:{generic_idx}:{hashlib.sha256(meta_sig.encode('utf-8')).hexdigest()[:16]}"
            key = hashlib.sha256(call_sig.encode("utf-8")).hexdigest()
            if key in seen:
                continue
            parsed = _parse_agy_output_and_exit_code(entry, content, transcript_path)
            if parsed is None:
                continue
            seen.add(key)
            completed.append(key)
            output, exit_code = parsed
            invocations.append({
                "command": cmd_meta,
                "output": output,
                "exit_code": exit_code,
                "ts": _parse_entry_timestamp(entry.get("created_at") or entry.get("timestamp")),
            })
            continue

        if step_type == "SYSTEM_MESSAGE":
            content = str(entry.get("content") or "")
            auth_done = _extract_authenticated_agy_task_completion(content, slot)
            if auth_done is None:
                continue
            task_id, body_text = auth_done
            cmd_meta = pending_tasks.pop(task_id, None)
            if not cmd_meta:
                continue
            key = hashlib.sha256(f"bg:{task_id}".encode("utf-8")).hexdigest()
            if key in seen:
                continue
            parsed = _parse_agy_output_and_exit_code(entry, body_text, transcript_path)
            if parsed is None:
                continue
            seen.add(key)
            completed.append(key)
            output, exit_code = parsed
            invocations.append({
                "command": cmd_meta,
                "output": output,
                "exit_code": exit_code,
                "ts": _parse_entry_timestamp(entry.get("created_at") or entry.get("timestamp")),
            })
            continue

        pending_batch = {}
        generic_idx = 0
        prev_batch_step = None
        expect_stepless_batch = False

    return invocations, {
        "schema_version": SCHEMA_VERSION,
        "inode": info.st_ino,
        "device": info.st_dev,
        "offset": end,
        "completed": completed[-MAX_COMPLETED_IDS:],
        "generic_idx": generic_idx if pending_batch else 0,
        "prev_batch_step": prev_batch_step if pending_batch else None,
        "expect_stepless_batch": expect_stepless_batch if pending_batch else False,
        "pending_batch": pending_batch,
        "pending_tasks": pending_tasks,
    }


def _claude_result_full_text(block: Mapping[str, Any]) -> str:
    content = block.get("content")
    if isinstance(content, str):
        return content[-MAX_OUTPUT_TAIL_CHARS:]
    if isinstance(content, list):
        parts = [
            part["text"]
            for part in content
            if isinstance(part, Mapping) and isinstance(part.get("text"), str)
        ]
        return "\n".join(parts)[-MAX_OUTPUT_TAIL_CHARS:]
    return ""


def collect_claude_commands(
    transcript_path: Any,
    state: Mapping[str, Any] | None,
    *,
    slot: str,
    read_bound: int = READ_BOUND_BYTES,
    deadline: float | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]] | None:
    """Extract unread completed Claude Bash tool results for ``slot`` (opt-in mode)."""
    fd = _open_safe_jsonl_fd(transcript_path)
    if fd is None:
        return None
    try:
        info = os.fstat(fd)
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
    except OSError:
        return None
    finally:
        os.close(fd)

    if start > 0 and (start != offset or not same):
        cut = data.find(b"\n")
        if cut < 0:
            data, start = b"", start + len(data)
        else:
            data, start = data[cut + 1 :], start + cut + 1

    def _restore_pending(raw_map: Any) -> dict[str, dict[str, Any]]:
        if not same or not isinstance(raw_map, Mapping):
            return {}
        return {
            str(k): _coerce_command_metadata(v)
            for k, v in raw_map.items()
            if isinstance(v, Mapping)
        }

    last_nl = data.rfind(b"\n")
    if last_nl < 0:
        return [], {
            "schema_version": SCHEMA_VERSION,
            "inode": info.st_ino,
            "device": info.st_dev,
            "offset": start,
            "completed": [str(x) for x in previous.get("completed", [])][-MAX_COMPLETED_IDS:] if same and isinstance(previous.get("completed"), list) else [],
            "pending": _restore_pending(previous.get("pending")),
        }

    entries = [
        (pos, ent)
        for pos, ent in _entries(data)
        if ent.get("sessionId") == slot
    ]
    if not same and not entries:
        return None
    end = start + last_nl + 1
    if not same:
        for index in range(len(entries) - 1, -1, -1):
            if _opens_a_turn(entries[index][1]):
                entries = entries[index + 1 :]
                break

    completed = (
        [str(x) for x in previous.get("completed", [])]
        if same and isinstance(previous.get("completed"), list)
        else []
    )
    pending = _restore_pending(previous.get("pending"))
    seen = set(completed)
    invocations: list[dict[str, Any]] = []

    for _, entry in entries:
        if deadline is not None and time.monotonic() >= deadline:
            break
        if entry.get("isSidechain"):
            continue
        kind = entry.get("type")
        if kind == "assistant":
            for block in _blocks(entry):
                if block.get("type") != "tool_use" or block.get("name") != "Bash":
                    continue
                call_id = str(block.get("id") or "")
                inp = block.get("input")
                cmd = inp.get("command") if isinstance(inp, Mapping) else None
                if (
                    call_id
                    and isinstance(cmd, str)
                    and _TEST_PREFILTER.search(cmd[:MAX_COMMAND_SCAN_CHARS])
                    and call_id not in seen
                ):
                    pending[call_id] = extract_command_metadata(cmd)
        elif kind == "user":
            for block in _blocks(entry):
                if block.get("type") != "tool_result":
                    continue
                call_id = str(block.get("tool_use_id") or "")
                if not call_id or call_id in seen:
                    continue
                seen.add(call_id)
                completed.append(call_id)
                cmd_meta = pending.pop(call_id, None)
                if not cmd_meta or _never_ran(block):
                    continue
                is_err = block.get("is_error") is True
                invocations.append({
                    "command": cmd_meta,
                    "output": _claude_result_full_text(block),
                    "exit_code": "1" if is_err else "0",
                    "ts": _parse_entry_timestamp(entry.get("timestamp")),
                })

    while len(pending) > MAX_PENDING_TASKS:
        pending.pop(next(iter(pending)))
    return invocations, {
        "schema_version": SCHEMA_VERSION,
        "inode": info.st_ino,
        "device": info.st_dev,
        "offset": end,
        "completed": completed[-MAX_COMPLETED_IDS:],
        "pending": pending,
    }


def advance(
    payload: Mapping[str, Any],
    slot: str,
    *,
    host: str,
    home: Path,
    agent_uuid: str,
    client_session_id: str,
    deadline: float | None = None,
) -> list[dict[str, Any]] | None:
    """Advance the host transcript cursor under the slot lock and return test runs."""
    path = cursor_path(home, slot, host)
    with _state_lock(path, timeout_s=_lock_timeout_s()):
        state = _read_state(path)
        slot_digest = _slot_hash(f"{host}:{slot}")
        identity_digest = _slot_hash(f"{agent_uuid}:{client_session_id}")
        if state.get("slot_hash") != slot_digest:
            state = {}
        elif state.get("identity_hash") != identity_digest:
            # Preserve the consumed transcript watermark so historical runs are
            # never replayed under a rebound identity, while discarding all
            # pending in-flight command state from the prior identity.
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
        if host == "codex":
            collected = collect_codex_commands(
                payload.get("transcript_path"), state, slot=slot, deadline=deadline
            )
        elif host == "agy":
            collected = collect_agy_commands(payload, state, slot=slot, deadline=deadline)
        elif host == "claude":
            collected = collect_claude_commands(
                payload.get("transcript_path"), state, slot=slot, deadline=deadline
            )
        else:
            return None
        if collected is None:
            return None
        invocations, next_state = collected
        next_state["slot_hash"] = slot_digest
        next_state["identity_hash"] = identity_digest
        next_state["updated_at"] = time.time()
        _write_state(path, next_state)
    return invocations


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
    if host not in {"codex", "agy", "claude"}:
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
    if host in {"codex", "claude"} and payload.get("session_id") != slot:
        return "skip_session_mismatch"

    try:
        invocations = advance(
            payload,
            slot,
            host=host,
            home=resolved_home,
            agent_uuid=agent_uuid,
            client_session_id=client_session_id,
            deadline=deadline,
        )
    except Exception:
        return "ledger_error"
    if invocations is None:
        return "skip_no_transcript"
    if not invocations:
        return "skip_nothing_new"

    ledger_scope = f"{host}:{slot}:{agent_uuid}:{client_session_id}"
    emittable: list[tuple[dict[str, Any], dict[str, Any]]] = []
    withheld = 0
    for inv in invocations:
        if time.monotonic() >= deadline:
            return "budget_exhausted"
        verdict = classify_test_command(
            command=inv["command"],
            output=inv["output"],
            exit_code=inv["exit_code"],
            slot=ledger_scope,
            home=resolved_home,
            now=inv.get("ts"),
        )
        emit_type = verdict.get("emit")
        if emit_type in ("test_passed", "test_failed"):
            emittable.append((inv, verdict))
        elif verdict.get("kind") is not None:
            withheld += 1
            _append_withheld_ledger(
                home=resolved_home,
                agent_uuid=agent_uuid,
                host=host,
                verdict=verdict,
                now=inv.get("ts"),
            )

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
    for idx, (_inv, verdict) in enumerate(to_post):
        remaining = deadline - time.monotonic()
        if remaining < MIN_POST_TIMEOUT_S:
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
        except Exception:
            ok = False
        if ok:
            emitted += 1
        else:
            failed_posts += len(to_post) - idx
            break

    if emitted > 0:
        if failed_posts > 0:
            return "partial_failed"
        return "sent_capped" if dropped > 0 else "sent"
    if failed_posts > 0:
        return "post_failed"
    if withheld > 0:
        return "withheld"
    return "skip_no_test_runs"


def _cli() -> int:
    parser = argparse.ArgumentParser(
        description="Emit verified test_passed / test_failed outcomes at Stop"
    )
    parser.add_argument("--host", choices=("codex", "agy", "claude"), required=True)
    parser.add_argument("--uuid", default="")
    parser.add_argument("--client-session-id", default="")
    parser.add_argument("--slot", default="")
    parser.add_argument("--server-url", default="http://localhost:8767")
    args = parser.parse_args()
    payload_text = "" if sys.stdin.isatty() else sys.stdin.read()
    print(
        run(
            payload_text,
            agent_uuid=args.uuid.strip(),
            client_session_id=args.client_session_id.strip(),
            slot=args.slot.strip(),
            server_url=args.server_url,
            host=args.host,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli())
