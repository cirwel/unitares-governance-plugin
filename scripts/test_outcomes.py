#!/usr/bin/env python3
"""Emit verified external test outcomes at Stop for Codex, Antigravity, and opt-in Claude.

Reads the unread portion of the host session transcript under a per-slot cursor,
classifies completed pytest / test-cache.sh runs with the v2 red-step / induced-
failure guard, and posts genuine ``test_passed`` / ``test_failed`` events to
``POST /v1/harness/outcome`` with ``verification_source="external_signal"``.

Why Stop-cursor rather than PostToolUse:
- Antigravity's ``PostToolUse`` stdin omits ``tool_response``; command exit
  codes and outputs land in ``transcript.jsonl`` (and optional ``steps/*/output.txt``
  spills, plus ``SYSTEM_MESSAGE`` completions for backgrounded ``run_command``
  tasks).
- Codex CLI's ``code-mode`` nested ``CommandExecution`` items appear in the
  session rollout transcript as ``event_msg`` ``item_completed`` entries rather
  than top-level ``PostToolUse`` payloads.
- Claude defaults to off (``UNITARES_TEST_OUTCOMES_CLAUDE=off``) so hosts
  running a legacy ``PostToolUse`` Bash outcome hook never double-emit; pure-
  plugin installs can opt in with ``UNITARES_TEST_OUTCOMES_CLAUDE=on``.

Privacy & trust boundary:
- ``/v1/harness/outcome`` requires an operator credential (``X-Unitares-Operator``).
  When no operator token is configured, this helper exits cleanly before
  creating local cursor files or making network calls.
- Auto-discovered or environment operator credentials are sent only to loopback
  ``UNITARES_SERVER_URL`` origins unless ``UNITARES_ALLOW_REMOTE_OPERATOR_TOKEN=1``
  explicitly authorizes remote operator-token transmission.
- Secret patterns are redacted via ``_redact_command`` before any command or
  target reaches ``detail``, persisted cursor state, or the local withheld-run
  audit ledger.
- Cursor state is bound to ``(host, slot, agent_uuid, client_session_id)`` so a
  rebound or withdrawn slot never inherits pending tasks from an earlier identity.
- Delivery is at-most-once: the per-slot transcript cursor advances before
  network delivery so a transient failure never replays historical turns.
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
from _redact import redact_secrets  # noqa: E402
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

SCHEMA_VERSION = 1
CLASSIFIER_VERSION = "v2-2026-12-25"
CURSOR_DIRNAME = "test-outcomes"
RESOLUTION_WINDOW_S = 24 * 3600
MAX_PENDING_TASKS = 16
MAX_POSTS_PER_STOP = 8
TOTAL_POST_BUDGET_S = 2.0
MIN_POST_TIMEOUT_S = 0.25
MAX_OUTPUT_TAIL_CHARS = 16000
SPILLED_TAIL_BYTES = 32768
HEADER_BOUND_BYTES = 1024 * 1024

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
_PYTEST_SESSION_EVIDENCE = re.compile(
    r"(?:^=+\s+test session starts\s+=+$|^collecting\s+\.\.\.|^collected\s+\d+\s+items\b"
    r"|^INTERNALERROR>|^ERROR\s+collecting\s+|Interrupted:\s+\d+\s+errors?\s+during\s+collection)",
    re.MULTILINE,
)
_PYTEST_FAILURE_EVIDENCE = re.compile(
    r"(?:^INTERNALERROR>|^ERROR\s+collecting\s+|^FAILED\s+\S+::|^ERROR\s+\S+::"
    r"|Interrupted:\s+|Fatal Python error:)",
    re.MULTILINE,
)
_TEST_PREFILTER = re.compile(r"\bpy\.?test\b|test-cache\.sh")
_REDIRECT = re.compile(r"(?:\d*>>?)(?!&)\s*(['\"]?)([^\s;|&>()'\"]+)\1")
_PY_PATH = re.compile(r"[\w./-]+\.py")
_TARGET = re.compile(r"(?:^|[\s=])([\w./-]*test[\w./-]*\.py(?:::[A-Za-z_][A-Za-z0-9_:]*)?)")
_TARGET_FULL = re.compile(r"(?:^|[\s=])[\w./-]*test[\w./-]*\.py(?:::[^\s;|&)]+)?")
_K_SELECTOR = re.compile(r"(?:^|\s)-k\s+(?:'[^']*'|\"[^\"]*\"|\S+)")
_WRITE_CALL = re.compile(
    r"write_text\(|\bopen\(|\.writelines\(|\bshutil\.copy|\bPath\([^)]*\)\.write"
)
_INDUCED = re.compile(
    r"(?:^|[\s#;])(?:"
    r"simulate\s+(?:a\s+)?(?:fail(?:ure)?|regression|break|error)\b"
    r"|deliberately\b"
    r"|induce[sd]?\b"
    r"|expect(?:ed|ing)?[\s_-]*(?:to\s+)?fail\b"
    r"|regression\s+this\s+test\b"
    r")|\bgit\s+stash\b|\.bak\b|--deselect\b",
    re.IGNORECASE,
)

_TOKEN_LINE_RE = re.compile(
    r"^\s*(?:export\s+)?UNITARES_OPERATOR_TOKEN\s*=\s*(.*?)\s*$"
)
_AGY_EXIT_CODE_RE = re.compile(r"Command exited with code (-?\d+)\.")
_AGY_BG_TASK_RE = re.compile(
    r"Tool is running as a background task with task id:\s*([^\s\"'<>]+)"
)
_AGY_TASK_DONE_RE = re.compile(r'Task id "([^"]+)" finished with result:')
_ENV_ASSIGN_TOKEN_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=.*$")
_PYTHON_BIN_RE = re.compile(r"^python(?:\d+(?:\.\d+)*)?$")
_ENV_SECRET_ASSIGN_RE = re.compile(
    r"\b([A-Za-z0-9_]*(?:TOKEN|SECRET|PASSWORD|PASSWD|API_KEY|BEARER)[A-Za-z0-9_]*)=(\"[^\"]*\"|'[^']*'|[^\s;|&]+)",
    re.IGNORECASE,
)


def _redact_command(command: str, max_chars: int = 400) -> str:
    redacted = redact_secrets(command)
    redacted = _ENV_SECRET_ASSIGN_RE.sub(r"\1=[REDACTED:env_secret]", redacted)
    if len(redacted) <= max_chars:
        return redacted
    cut = redacted[:max_chars]
    last_open = cut.rfind("[REDACTED:")
    if last_open != -1 and cut.find("]", last_open) == -1:
        cut = cut[:last_open]
    return cut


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
        return _truthy(os.environ.get("UNITARES_TEST_OUTCOMES_CLAUDE"), default=False)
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


def _strip_heredocs(command: str) -> tuple[str, list[tuple[str, str]]]:
    lines = command.split("\n")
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
            idx += 1
            while idx < len(lines) and lines[idx].strip() != delimiter:
                body.append(lines[idx])
                idx += 1
            bodies.append((prefix, "\n".join(body)))
        idx += 1
    return "\n".join(kept), bodies


def _split_shell_clauses(text: str) -> list[list[str]]:
    """Split shell text into token lists per command clause, respecting quotes."""
    clauses: list[list[str]] = []
    current_clause: list[str] = []
    buf: list[str] = []
    token_started = False
    in_single = False
    in_double = False
    idx = 0
    length = len(text)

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
            # Avoid splitting fd redirections such as 2>&1 or &>/dev/null.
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


def _classify_tokens(tokens: list[str], *, depth: int = 0) -> set[str]:
    """Return clause kinds (subset of ``{'setup', 'test', 'other'}``) for one clause."""
    pos = 0
    n = len(tokens)
    while pos < n and _ENV_ASSIGN_TOKEN_RE.match(tokens[pos]):
        pos += 1
    if pos >= n:
        return {"setup"}

    # Unwrap benign command prefixes (`env`, `command`, `time`, `nice`, `nohup`, `timeout`, `unitares-github --`).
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
                pos += 1  # duration argument
            continue
        if base == "unitares-github":
            if "--" in tokens[pos + 1 :]:
                pos = tokens.index("--", pos + 1) + 1
                continue
            return {"other"}
        break

    if pos >= n:
        return {"setup"}

    head = tokens[pos]
    base = head.rsplit("/", 1)[-1]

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
        return {"setup"}

    if base in {"pytest", "py.test", "test-cache.sh"}:
        return {"test"}

    if base in {"sh", "bash", "zsh", "dash", "ksh"}:
        rest = tokens[pos + 1 :]
        if len(rest) >= 2 and rest[0] in {"-c", "-lc"} and depth < 2:
            kinds: set[str] = set()
            for sub in _split_shell_clauses(rest[1]):
                kinds.update(_classify_tokens(sub, depth=depth + 1))
            return kinds or {"setup"}
        for arg in rest:
            if not arg.startswith("-"):
                return {"test"} if arg.rsplit("/", 1)[-1] == "test-cache.sh" else {"other"}
        return {"other"}

    if _PYTHON_BIN_RE.match(base):
        idx = pos + 1
        while idx < n:
            tok = tokens[idx]
            if tok == "-m":
                if idx + 1 < n and tokens[idx + 1] in {"pytest", "py.test"}:
                    return {"test"}
                return {"other"}
            if tok in {"-W", "-X", "--check-hash-based-pycs"} and idx + 1 < n:
                idx += 2
                continue
            if tok.startswith("-") and tok != "-c":
                idx += 1
                continue
            return {"other"}
        return {"other"}

    if base in {"uv", "poetry", "pipenv", "pdm", "hatch"}:
        rest = tokens[pos + 1 :]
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
                return _classify_tokens(rest[idx:], depth=depth + 1)
        return {"other"}

    return {"other"}


def _analyze_command_clauses(stripped: str) -> tuple[bool, bool]:
    """Return ``(has_test_invocation, has_non_test_command)`` across shell clauses."""
    kinds: set[str] = set()
    for clause in _split_shell_clauses(stripped):
        kinds.update(_classify_tokens(clause))
    return ("test" in kinds), ("other" in kinds)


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


def _command_has_induced_marker(command: str) -> bool:
    scrubbed = _TARGET_FULL.sub(" ", command)
    scrubbed = _K_SELECTOR.sub(" ", scrubbed)
    return bool(_INDUCED.search(scrubbed))


def _resolution_ledger_path(analysis_dir: Path, slot: str) -> Path:
    return analysis_dir / f"test-ledger-{_slot_hash(slot)}.json"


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
        and now - float(value) < RESOLUTION_WINDOW_S
    }


def _save_resolution_ledger(path: Path, ledger: dict[str, float]) -> None:
    try:
        _write_state(path, ledger)
    except Exception:
        pass


def classify_test_command(
    *,
    command: str,
    output: str,
    exit_code: str,
    slot: str,
    home: Path | None = None,
    now: float | None = None,
) -> dict[str, Any]:
    """Classify one completed shell invocation for external_signal test outcomes."""
    stripped, heredocs = _strip_heredocs(command)
    result: dict[str, Any] = {
        "emit": "none",
        "kind": None,
        "suppress_reason": None,
        "passed": None,
        "failed": None,
        "errors": None,
        "targets": [],
        "tree_modified_in_command": False,
        "resolved_after_s": None,
    }

    has_test_cmd, has_other_cmd = _analyze_command_clauses(stripped)
    if not has_test_cmd:
        if not _TEST_PREFILTER.search(stripped) and _TEST_PREFILTER.search(command):
            result["suppress_reason"] = "pytest_only_inside_heredoc"
            result["kind"] = "not_a_test_run"
        return result

    clean_output = _ANSI_ESCAPE_RE.sub("", output or "")
    counts, summary_count = _parse_counts(clean_output)
    result.update(counts)
    has_summary = summary_count > 0
    has_session_evidence = bool(_PYTEST_SESSION_EVIDENCE.search(clean_output))

    if not has_summary and not has_session_evidence:
        result["suppress_reason"] = (
            "no_pytest_summary" if exit_code in ("", "0") else "no_pytest_output_evidence"
        )
        result["kind"] = "no_run"
        return result

    if (
        has_summary
        and exit_code not in ("", "0")
        and (counts["failed"] or 0) == 0
        and (counts["errors"] or 0) == 0
        and (has_other_cmd or not _PYTEST_FAILURE_EVIDENCE.search(clean_output))
    ):
        result["suppress_reason"] = "nonzero_exit_with_clean_pytest_summary"
        result["kind"] = "ambiguous_compound"
        return result

    raw_targets = sorted({match for match in _TARGET.findall(stripped)})
    targets = [_redact_command(target, 200) for target in raw_targets]
    result["targets"] = targets

    raw_redirects = [m[1] for m in _REDIRECT.findall(stripped)]
    for prefix, body in heredocs:
        raw_redirects.extend(m[1] for m in _REDIRECT.findall(prefix))
        if _WRITE_CALL.search(body):
            raw_redirects.extend(_PY_PATH.findall(body))
    written = {path for path in raw_redirects if _is_real_tree_write_target(path)}
    wrote_test = any(_looks_like_test_path(path) for path in written)
    result["tree_modified_in_command"] = bool(written)

    is_failed = bool(
        (counts["failed"] or 0)
        or (counts["errors"] or 0)
        or (exit_code not in ("", "0"))
    )
    ts = time.time() if now is None else float(now)
    analysis_root = _analysis_dir(home or Path.home())

    if is_failed:
        if wrote_test:
            result["kind"] = "red_step"
            result["suppress_reason"] = "wrote_test_file_in_same_command"
            return result
        if _command_has_induced_marker(command):
            result["kind"] = "induced"
            result["suppress_reason"] = "explicit_induced_or_controlled_marker"
            return result
        result["kind"] = "regression"
        result["emit"] = "test_failed"
        if slot:
            lpath = _resolution_ledger_path(analysis_root, slot)
            ledger = _load_resolution_ledger(lpath, now=ts)
            for target in targets or ["<all>"]:
                ledger[target] = ts
            _save_resolution_ledger(lpath, ledger)
        return result

    result["kind"] = "pass"
    result["emit"] = "test_passed"
    if slot:
        lpath = _resolution_ledger_path(analysis_root, slot)
        ledger = _load_resolution_ledger(lpath, now=ts)
        ages = [
            ts - ledger.pop(target)
            for target in list(targets or ["<all>"])
            if target in ledger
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
    command: str,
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
        "kind": verdict.get("kind"),
        "suppress_reason": verdict.get("suppress_reason"),
        "passed": verdict.get("passed"),
        "failed": verdict.get("failed"),
        "errors": verdict.get("errors"),
        "targets": [_redact_command(str(t), 200) for t in (verdict.get("targets") or [])],
        "command": _redact_command(command, 400),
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
) -> tuple[list[dict[str, str]], dict[str, Any]] | None:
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
    invocations: list[dict[str, str]] = []

    for _, entry in entries:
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
        if isinstance(raw_code, int) and not isinstance(raw_code, bool):
            if status == "failed" and raw_code == 0:
                continue
            exit_code = str(raw_code)
        elif status == "completed" and raw_code is None:
            exit_code = ""
        else:
            continue
        key = hashlib.sha256(call_id.encode("utf-8")).hexdigest()
        if key in seen:
            continue
        seen.add(key)
        completed.append(key)
        command = _normalize_codex_command(item.get("command"))
        if not command or not _TEST_PREFILTER.search(command):
            continue
        invocations.append({
            "command": command,
            "output": _codex_command_output(item),
            "exit_code": exit_code,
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


def collect_agy_commands(
    payload: Mapping[str, Any],
    state: Mapping[str, Any] | None,
    *,
    slot: str,
    read_bound: int = READ_BOUND_BYTES,
) -> tuple[list[dict[str, str]], dict[str, Any]] | None:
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

    last_nl = data.rfind(b"\n")
    if last_nl < 0:
        g_idx, pbs, exp_stepless = _restore_batch_counters()
        prev_pb = (
            {str(k): _redact_command(str(v), 2000) for k, v in previous.get("pending_batch", {}).items()}
            if same and isinstance(previous.get("pending_batch"), Mapping)
            else {}
        )
        prev_pt = (
            {str(k): _redact_command(str(v), 2000) for k, v in previous.get("pending_tasks", {}).items()}
            if same and isinstance(previous.get("pending_tasks"), Mapping)
            else {}
        )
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
        pending_batch: dict[str, str] = {}
        pending_tasks: dict[str, str] = {}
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
        raw_pb = previous.get("pending_batch")
        pending_batch = (
            {str(k): str(v) for k, v in raw_pb.items()}
            if isinstance(raw_pb, Mapping)
            else {}
        )
        raw_pt = previous.get("pending_tasks")
        pending_tasks = (
            {str(k): str(v) for k, v in raw_pt.items()}
            if isinstance(raw_pt, Mapping)
            else {}
        )
        generic_idx, prev_batch_step, expect_stepless_batch = _restore_batch_counters()

    seen = set(completed)
    invocations: list[dict[str, str]] = []

    def _step_int(ent: Mapping[str, Any]) -> int | None:
        val = ent.get("step_index")
        return val if isinstance(val, int) and not isinstance(val, bool) else None

    for entry in entries:
        step_type = entry.get("type")
        curr_step = _step_int(entry)
        if step_type == "PLANNER_RESPONSE":
            pending_batch = {}
            generic_idx = 0
            prev_batch_step = None
            expect_stepless_batch = False
            raw_calls = entry.get("tool_calls")
            if isinstance(raw_calls, list):
                for idx, call in enumerate(raw_calls):
                    if not isinstance(call, dict) or str(call.get("name") or "").strip() != "run_command":
                        continue
                    args = call.get("args") if isinstance(call.get("args"), Mapping) else {}
                    cmd_val = _unwrap_agy_arg_string(args.get("CommandLine"))
                    if isinstance(cmd_val, str) and cmd_val.strip():
                        pending_batch[str(idx)] = cmd_val
            if pending_batch:
                if curr_step is not None:
                    prev_batch_step = curr_step
                else:
                    expect_stepless_batch = True
            continue

        if pending_batch and step_type in ("GENERIC", "SYSTEM_MESSAGE"):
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
            cmd = pending_batch.pop(str(generic_idx), None)
            generic_idx += 1
            if not cmd or entry.get("status") == "RUNNING":
                continue
            content = str(entry.get("content") or "")
            bg_match = _AGY_BG_TASK_RE.search(content)
            if bg_match:
                if _TEST_PREFILTER.search(cmd):
                    pending_tasks[bg_match.group(1).rstrip(".,;:)")] = cmd
                    while len(pending_tasks) > MAX_PENDING_TASKS:
                        pending_tasks.pop(next(iter(pending_tasks)))
                continue
            if not _TEST_PREFILTER.search(cmd):
                continue
            call_sig = f"g:{entry.get('step_index')}:{entry.get('created_at')}:{generic_idx}:{hashlib.sha256(cmd.encode('utf-8')).hexdigest()[:16]}"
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
                "command": cmd,
                "output": output,
                "exit_code": exit_code,
            })
            continue

        if step_type == "SYSTEM_MESSAGE":
            content = str(entry.get("content") or "")
            done_match = _AGY_TASK_DONE_RE.search(content)
            if not done_match:
                continue
            task_id = done_match.group(1)
            cmd = pending_tasks.pop(task_id, None)
            if not cmd or not _TEST_PREFILTER.search(cmd):
                continue
            key = hashlib.sha256(f"bg:{task_id}".encode("utf-8")).hexdigest()
            if key in seen:
                continue
            parsed = _parse_agy_output_and_exit_code(entry, content, transcript_path)
            if parsed is None:
                continue
            seen.add(key)
            completed.append(key)
            output, exit_code = parsed
            invocations.append({
                "command": cmd,
                "output": output,
                "exit_code": exit_code,
            })
            continue

        pending_batch = {}
        generic_idx = 0
        prev_batch_step = None
        expect_stepless_batch = False

    redacted_pending_batch = {
        k: _redact_command(v, 2000)
        for k, v in pending_batch.items()
        if _TEST_PREFILTER.search(v)
    }
    redacted_pending_tasks = {
        k: _redact_command(v, 2000) for k, v in pending_tasks.items()
    }
    return invocations, {
        "schema_version": SCHEMA_VERSION,
        "inode": info.st_ino,
        "device": info.st_dev,
        "offset": end,
        "completed": completed[-MAX_COMPLETED_IDS:],
        "generic_idx": generic_idx if redacted_pending_batch else 0,
        "prev_batch_step": prev_batch_step if redacted_pending_batch else None,
        "expect_stepless_batch": expect_stepless_batch if redacted_pending_batch else False,
        "pending_batch": redacted_pending_batch,
        "pending_tasks": redacted_pending_tasks,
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
) -> tuple[list[dict[str, str]], dict[str, Any]] | None:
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

    last_nl = data.rfind(b"\n")
    if last_nl < 0:
        prev_pending = (
            {str(k): _redact_command(str(v), 2000) for k, v in previous.get("pending", {}).items()}
            if same and isinstance(previous.get("pending"), Mapping)
            else {}
        )
        return [], {
            "schema_version": SCHEMA_VERSION,
            "inode": info.st_ino,
            "device": info.st_dev,
            "offset": start,
            "completed": [str(x) for x in previous.get("completed", [])][-MAX_COMPLETED_IDS:] if same and isinstance(previous.get("completed"), list) else [],
            "pending": prev_pending,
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
    raw_pending = previous.get("pending") if same and isinstance(previous.get("pending"), Mapping) else {}
    pending = {str(k): str(v) for k, v in raw_pending.items()}
    seen = set(completed)
    invocations: list[dict[str, str]] = []

    for _, entry in entries:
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
                    and _TEST_PREFILTER.search(cmd)
                    and call_id not in seen
                ):
                    pending[call_id] = cmd
        elif kind == "user":
            for block in _blocks(entry):
                if block.get("type") != "tool_result":
                    continue
                call_id = str(block.get("tool_use_id") or "")
                if not call_id or call_id in seen:
                    continue
                seen.add(call_id)
                completed.append(call_id)
                cmd = pending.pop(call_id, None)
                if not cmd or _never_ran(block):
                    continue
                is_err = block.get("is_error") is True
                invocations.append({
                    "command": cmd,
                    "output": _claude_result_full_text(block),
                    "exit_code": "1" if is_err else "0",
                })

    while len(pending) > MAX_PENDING_TASKS:
        pending.pop(next(iter(pending)))
    redacted_pending = {k: _redact_command(v, 2000) for k, v in pending.items()}
    return invocations, {
        "schema_version": SCHEMA_VERSION,
        "inode": info.st_ino,
        "device": info.st_dev,
        "offset": end,
        "completed": completed[-MAX_COMPLETED_IDS:],
        "pending": redacted_pending,
    }


def advance(
    payload: Mapping[str, Any],
    slot: str,
    *,
    host: str,
    home: Path,
    agent_uuid: str,
    client_session_id: str,
) -> list[dict[str, str]] | None:
    """Advance the host transcript cursor under the slot lock and return test runs."""
    path = cursor_path(home, slot, host)
    with _state_lock(path, timeout_s=_lock_timeout_s()):
        state = _read_state(path)
        slot_digest = _slot_hash(f"{host}:{slot}")
        identity_digest = _slot_hash(f"{agent_uuid}:{client_session_id}")
        if (
            state.get("slot_hash") != slot_digest
            or state.get("identity_hash") != identity_digest
        ):
            state = {}
        if host == "codex":
            collected = collect_codex_commands(payload.get("transcript_path"), state, slot=slot)
        elif host == "agy":
            collected = collect_agy_commands(payload, state, slot=slot)
        elif host == "claude":
            collected = collect_claude_commands(payload.get("transcript_path"), state, slot=slot)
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
    command: str,
    verdict: Mapping[str, Any],
) -> dict[str, Any]:
    return {
        "agent_uuid": agent_uuid,
        "outcome_type": verdict["emit"],
        "session_id": client_session_id,
        "verification_source": "external_signal",
        "detail": {
            "passed": verdict.get("passed"),
            "failed": verdict.get("failed"),
            "errors": verdict.get("errors"),
            "failure_kind": verdict.get("kind"),
            "targets": [_redact_command(str(t), 200) for t in (verdict.get("targets") or [])],
            "tree_modified_in_command": bool(verdict.get("tree_modified_in_command")),
            "resolved_after_s": verdict.get("resolved_after_s"),
            "classifier": CLASSIFIER_VERSION,
            "host_family": host,
            "command": _redact_command(command, 400),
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
    if host not in {"codex", "agy", "claude"}:
        return "skip_unsupported_host"
    if not enabled(host):
        return "skip_disabled"
    if not agent_uuid or not client_session_id or not slot:
        return "skip_unbound"
    if not _server_is_loopback(server_url) and not _truthy(
        os.environ.get("UNITARES_ALLOW_REMOTE_OPERATOR_TOKEN"), default=False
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
        )
    except Exception:
        return "ledger_error"
    if invocations is None:
        return "skip_no_transcript"
    if not invocations:
        return "skip_nothing_new"

    emittable: list[tuple[dict[str, str], dict[str, Any]]] = []
    withheld = 0
    for inv in invocations:
        verdict = classify_test_command(
            command=inv["command"],
            output=inv["output"],
            exit_code=inv["exit_code"],
            slot=f"{host}:{slot}",
            home=resolved_home,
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
                command=inv["command"],
                verdict=verdict,
            )

    to_post = emittable[-MAX_POSTS_PER_STOP:]
    deliver = sender or post_harness_outcome
    accepts_timeout = _sender_accepts_timeout(deliver)
    deadline = time.monotonic() + TOTAL_POST_BUDGET_S
    emitted = 0
    failed_posts = 0
    for idx, (inv, verdict) in enumerate(to_post):
        remaining = deadline - time.monotonic()
        if remaining < MIN_POST_TIMEOUT_S:
            failed_posts += len(to_post) - idx
            break
        body = build_outcome_body(
            agent_uuid=agent_uuid,
            client_session_id=client_session_id,
            host=host,
            command=inv["command"],
            verdict=verdict,
        )
        try:
            if accepts_timeout:
                ok = deliver(
                    server_url,
                    operator_token,
                    body,
                    timeout=min(TOTAL_POST_BUDGET_S, remaining),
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
        return "sent" if failed_posts == 0 else "partial_failed"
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
