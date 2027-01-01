#!/usr/bin/env python3
"""Emit verified external test outcomes at synchronous Stop for Codex and Antigravity."""

from __future__ import annotations
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping
import argparse, ast, errno, fnmatch, hashlib, http.client, inspect, json, math, os, re, shlex, signal, socket, stat, sys, time, urllib.error, urllib.parse, urllib.request

try:
    import fcntl
except ImportError:
    fcntl = None
try:
    import msvcrt
except ImportError:
    msvcrt = None
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _http_auth import (
    InsecureBearerTransportError,
    _http_origin,
    _is_loopback_host,
    authorization_safe_urlopen,
    governance_json_headers,
    read_limited_response,
)
from _session_cache_io import (
    cache_authority_path,
    home_session_mirror_is_valid,
    read_json_dict_unlocked,
)
from _session_lookup import _slot_filename, load_subagent_proof_csid_map
from _slot_from_stdin import canonical_vendor_owner_id, slot_key_for_vendor_id
from activity_observer import _lock_timeout_s, _read_state
from edit_hook_event import _AGY_EDIT_TOOLS
from governance_call_inject import CODEX_REWRITE_SUFFIXES, PROOF_FIELDS
from governance_tool_name import (
    CODEX_GOVERNANCE_SERVER_ALIASES,
    CODEX_SHORT_SERVER_ALIASES,
    governance_server_aliases,
)
from stop_hook_event import (
    _AGY_GOVERNANCE_SERVERS,
    _AGY_ONBOARD_TOOLS,
    _AGY_TRANSCRIPT_TAIL_BYTES,
    _UUID_RE,
    _agy_current_turn_slice_detailed,
    _agy_driver_onboard_call_meta,
    _agy_extract_planner_gov_tool_suffix,
    _agy_governance_call_sent_csid,
    _agy_transcript_candidates,
    _agy_turn_fp_from_boundary,
    _coerce_bool_arg,
    _dir_is_safe_owned,
    _extract_agy_generic_dead_binding_objs,
    _extract_dead_binding_transport_objs,
    _extract_onboard_response_from_generic_detailed,
    _extract_top_level_json_dicts,
    _filter_dead_binding_candidate_objs,
    _has_conflicting_agy_slot_ids,
    _is_agy_stop_hook_block,
    _is_proven_identity_csid_canonicalization,
    _match_agy_pretool_injected_csid,
    _onboard_json_is_refused,
    _open_regular_transcript_fd,
    _parse_onboard_json_lines,
    _parse_onboard_json_lines_detailed,
    _read_agy_full_spilled_text,
    _extract_agy_step_timestamp_iso,
    _unwrap_agy_arg_string,
    _unwrap_agy_system_message_strict,
    _unwrap_json_text_blocks,
    load_agy_pretool_injections,
)
from tool_outcomes import READ_BOUND_BYTES, _read_range, _slot_hash

SCHEMA_VERSION = 20


def _is_int_no_b(val):
    return isinstance(val, int) and (not isinstance(val, bool))


def _is_number(val):
    return isinstance(val, (int, float)) and (not isinstance(val, bool))


def _is_str(val):
    return isinstance(val, str)


def _is_dict(val):
    return isinstance(val, dict)


def _is_list(val):
    return isinstance(val, list)


def _is_map(val):
    return isinstance(val, Mapping)


def _is_bool(val):
    return isinstance(val, bool)


def _is_int(val):
    return isinstance(val, int)


def _clean_str(val):
    return str(val or "").strip()


def _get_str(mapping, key):
    return str(mapping.get(key) or "").strip()


def _sha_hex(text, length=64):
    digest = hashlib.sha256(text.encode("utf-8", errors="surrogatepass")).hexdigest()
    return digest[:length] if length < 64 else digest


def _strip_dot_slash(raw_path):
    cleaned = raw_path.strip().strip("'\"").replace("\\", "/")
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    return cleaned


_WIN_ABS_RE = re.compile("^[A-Za-z]:[/\\\\]")


def _is_abs_path(p):
    return _is_str(p) and (p.startswith("/") or bool(_WIN_ABS_RE.match(p)))


def _norm_host_path(p):
    return (
        os.path.normpath(p.replace("\\", "/"))
        if _is_str(p) and _WIN_ABS_RE.match(p) and (os.sep == "/")
        else os.path.normpath(p)
    )


def _cur_uid():
    fn = getattr(os, "geteuid", None) or getattr(os, "getuid", None)
    return fn() if callable(fn) else None


def _norm_cwd_path(rel_or_abs, base_cwd):
    return _norm_host_path(
        rel_or_abs
        if _is_abs_path(rel_or_abs)
        else f"{base_cwd}/{rel_or_abs}"
        if base_cwd
        else rel_or_abs
    )


def _write_priv_b(path, data):
    tmp_path = path.parent / f".{path.name}.{os.getpid()}.{time.monotonic_ns()}.tmp"
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(str(tmp_path), flags, 384)
    try:
        try:
            if hasattr(os, "fchmod"):
                os.fchmod(fd, 384)
            os.write(fd, data)
        finally:
            os.close(fd)
        os.replace(str(tmp_path), str(path))
    except BaseException:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def _ensure_private_dir(dir_p: Path, *, reject_symlink: bool = False) -> None:
    if reject_symlink and os.path.islink(dir_p):
        raise OSError(f"refusing symlinked private directory: {dir_p}")
    dir_p.mkdir(mode=0o700, parents=True, exist_ok=True)
    if (reject_symlink and os.path.islink(dir_p)) or not dir_p.is_dir():
        raise OSError(f"invalid private directory: {dir_p}")
    if os.name != "nt" and not os.path.islink(dir_p):
        st_d = os.lstat(dir_p)
        getuid_fn = getattr(os, "getuid", None)
        if callable(getuid_fn) and st_d.st_uid != getuid_fn():
            raise OSError(f"private directory not owned by current uid: {dir_p}")
        if (st_d.st_mode & 0o777) != 0o700:
            os.chmod(dir_p, 0o700)


def _write_state(path, state):
    _ensure_private_dir(
        path.parent, reject_symlink=not bool(os.environ.get("UNITARES_TEST_OUTCOMES_DIR"))
    )
    _write_priv_b(path, (json.dumps(dict(state), indent=2, sort_keys=True) + "\n").encode("utf-8"))


CLASSIFIER_VERSION = "v21-2026-12-25"
CURSOR_DIRNAME = "test-outcomes"
RESOLUTION_WINDOW_S = 24 * 3600
MAX_COMPLETED_TEST_IDS = 1024
MAX_PENDING_TASKS = 16
MAX_POSTS_PER_STOP = 8
MAX_POST_RETRY_ATTEMPTS = 5
_AGY_TEST_EDIT_TOOLS = frozenset(_AGY_EDIT_TOOLS) | {"multi_edit"}
MAX_TRACKED_TURNS = 32
MAX_EXCLUDED_TURNS = 64
MAX_LOGGED_POST_FAILURES = 64
MAX_GAP_BIND_SCAN_BYTES = 64 * 1024 * 1024
GAP_SCAN_CHUNK_BYTES = 512 * 1024
TOTAL_HELPER_BUDGET_S = 2.0
COOPERATIVE_DEADLINE_S = 1.65
MAX_LOCK_WAIT_S = 0.35
MIN_POST_TIMEOUT_S = 0.25
MAX_OUTPUT_TAIL_CHARS = 16000
MAX_COMMAND_SCAN_CHARS = 32768
MAX_HEREDOC_INPUT_CHARS = 524288
SPILLED_HEAD_BYTES = 2048
SPILLED_TAIL_BYTES = 32768
HEADER_BOUND_BYTES = 1024 * 1024
_AFFIRMATIVE_VALUES = frozenset({"1", "true", "yes", "on"})
_CODEX_GOVERNANCE_SERVERS = CODEX_GOVERNANCE_SERVER_ALIASES
_UNTRUSTED_ENV_KEYS = frozenset(
    {
        "PATH",
        "FPATH",
        "CDPATH",
        "PYTHONPATH",
        "PYTHONHOME",
        "PYTHONSTARTUP",
        "PYTHONUSERBASE",
        "PYTHONEXECUTABLE",
        "PYTEST_PLUGINS",
        "UV_PYTHON",
        "UV_PROJECT_ENVIRONMENT",
        "ZDOTDIR",
        "LD_PRELOAD",
        "LD_LIBRARY_PATH",
        "DYLD_INSERT_LIBRARIES",
        "DYLD_FRAMEWORK_PATH",
        "DYLD_LIBRARY_PATH",
        "BASH_ENV",
        "ENV",
    }
)
_ANSI_ESCAPE_RE = re.compile("\\x1b\\[[0-9;]*[A-Za-z]")
_HEREDOC_DELIM_RE = re.compile(
    "^<<(-?)[ \\t]*(?:(['\\\"])([A-Za-z0-9_.-]+)\\2|\\\\([A-Za-z0-9_.-]+)|([A-Za-z0-9_.-]+))"
)
_SUMMARY_ITEM = "\\d+[ \\t]+(?:passed|failed|errors?|skipped|deselected|xfailed|xpassed|warnings?|rerun|subtests?[ \\t]+passed)"
_SUMMARY = re.compile(
    f"^[ \\t]*(?:[✅❌][ \\t]+)?(?:=+[ \\t]+)?({_SUMMARY_ITEM}(?:,[ \\t]*{_SUMMARY_ITEM})*)[ \\t]+in[ \\t]+\\d+(?:\\.\\d+)?[ \\t]*s(?:[ \\t]+\\([0-9:]+\\))?(?:[ \\t]+=+)?[ \\t]*\\r?$",
    re.MULTILINE,
)
_COUNT = re.compile("\\b(\\d+)[ \\t]+(passed|failed|errors?|skipped)\\b")
_TEST_CACHE_HIT_RE = re.compile(
    "(?:^|\\n)\\[test-cache\\]\\s+(?:HIT\\b|cache hit\\b)", re.IGNORECASE
)
_TEST_CACHE_MISS_RE = re.compile("(?:^|\\n)\\[test-cache\\]\\s+MISS\\b", re.IGNORECASE)
_NO_TESTS_RAN_RE = re.compile("\\bno\\s+tests\\s+ran\\b", re.IGNORECASE)
_PYTEST_FAILURE_EVIDENCE = re.compile(
    "(?:^INTERNALERROR>|^ERROR\\s+collecting\\s+|^FAILED\\s+[^\\r\\n:]+?\\.py::|^ERROR\\s+[^\\r\\n:]+?\\.py::|Interrupted:\\s+\\d+\\s+errors?\\s+during\\s+collection|Fatal Python error:)",
    re.MULTILINE,
)
_TEST_PREFILTER = re.compile("(?:\\b|-[A-Za-z]*m)py\\.?test\\b|test-cache\\.sh")
_CLEAN_TARGET_RE = re.compile(
    "^([A-Za-z0-9_./-]*test[A-Za-z0-9_./-]*\\.py(?:::[A-Za-z_][A-Za-z0-9_:]*)?)(\\[.*\\])?$"
)
_SAFE_DIR_ARG_RE = re.compile("^[A-Za-z0-9_./-]{1,200}$")
_TARGET_SCRUB_RE = re.compile(
    "(?:^|[\\s=])[A-Za-z0-9_./-]*test[A-Za-z0-9_./-]*\\.py(?:::[^\\s;|&)]+)?"
)
_K_SELECTOR_RE = re.compile("(?:^|\\s)-k\\s+(?:'[^']*'|\\\"[^\\\"]*\\\"|\\S+)")
_WRITE_CALL = re.compile(
    "write_(?:text|bytes)\\(|\\bopen\\(|\\.write(?:lines)?\\(|\\.(?:copy2?|copyfile|move|replace|rename)\\("
)
_INDUCED = re.compile(
    "(?:^|[\\s#;])(?:simulate\\s+(?:a\\s+)?(?:fail(?:ure)?|regression|break|error)\\b|deliberately\\b|induce[sd]?\\b|expect(?:ed|ing)?[\\s_-]*(?:to\\s+|a\\s+)?fail(?:ure|s|ing|ed)?\\b|regression\\s+this\\s+test\\b)|\\bgit\\s+stash(?:\\s+(?:push|save)\\b|\\s*$|\\s+-[A-Za-z-])|\\.bak\\b",
    re.IGNORECASE,
)
_TOKEN_LINE_RE = re.compile(
    "^[ \\t]*(?:export[ \\t]+)?UNITARES_OPERATOR_TOKEN[ \\t]*=[ \\t]*(.*?)[ \\t]*$"
)
_OUTCOME_TOKEN_LINE_RE = re.compile(
    "^[ \\t]*(?:export[ \\t]+)?UNITARES_OUTCOME_TOKEN[ \\t]*=[ \\t]*(.*?)[ \\t]*$"
)
_APPLY_PATCH_FILE_RE = re.compile(
    "^\\*\\*\\*[ \\t]+(?:Add File|Update File|Move to):[ \\t]*(.+?)[ \\t]*\\r?$", re.MULTILINE
)
_PATCH_PATH_TOKEN_RE = re.compile("[a-z0-9_./\\\\-]*(?:/|\\\\|\\.py\\b)[a-z0-9_./\\\\-]*")
_CODEX_HASHED_FALLBACK_SLOT_RE = re.compile(
    "^codex-(?:thread_id|conversation_id|transcript_path)-[0-9a-f]{16}$"
)
_PYTEST_FAILED_NODE_RE = re.compile(
    "^[ \\t]*(?:\\[gw\\d+\\][ \\t]+)?(?:FAILED|ERROR)(?:[ \\t]+\\[gw\\d+\\])?(?:[ \\t]+collecting)?[ \\t]+([^:\\r\\n]+?\\.py)(?:::(?:\\S|[ \\t](?!-[ \\t]))+|[ \\t]*$|[ \\t]+-)|^[ \\t]*(?:\\[gw\\d+\\][ \\t]+)?([A-Za-z0-9_./\\\\-][^:\\r\\n]*?\\.py)::\\S+[ \\t]+(?:FAILED|ERROR)\\b|^[ \\t]*([^\\s:]+\\.py)[ \\t]+([.sFxXEw]+)(?:[ \\t]+\\[\\s*\\d+%\\])?[ \\t]*\\r?$|^([A-Za-z0-9_.][^\\r\\n:]*?\\.py)[ \\t]+([.sFxXEw]+)[ \\t]+\\[\\s*\\d+%\\][ \\t]*\\r?$",
    re.MULTILINE,
)
_PYTEST_ANY_FAIL_LINE_RE = re.compile(
    "^[ \\t]*(?:INTERNALERROR>|(?:\\[gw\\d+\\][ \\t]+)?(?:FAILED[ \\t]+\\S|ERROR[ \\t]+(?:collecting\\b|at[ \\t]+(?:setup|teardown)\\b|\\[gw\\d+\\]|[A-Za-z0-9_./\\\\-][^:\\r\\n]*::)))",
    re.MULTILINE,
)
_ENV_KV_LINE_RE = re.compile("^(?:export[ \\t]+)?([A-Za-z_][A-Za-z0-9_]*)[ \\t]*=[ \\t]*(.*)$")
_AGY_HEADER_EXIT_CODE_RE = re.compile(
    "^Command exited with code (-?\\d+)\\.[ \\t]*\\r?$", re.MULTILINE
)
_AGY_STEP_META_PREFIX_RE = re.compile(
    "^(?:[ \\t\\r\\n]*(?:Created At|Completed At):[ \\t]*[^\\r\\n]*(?:\\r?\\n|$))+[ \\t\\r\\n]*"
)
_AGY_COMPLETED_AT_RE = re.compile("^[ \\t]*Completed At:[ \\t]*(\\S+)", re.MULTILINE)
_AGY_CREATED_AT_RE = re.compile("^[ \\t]*Created At:[ \\t]*(\\S+)", re.MULTILINE)
_AGY_MSG_TS_RE = re.compile("\\[Message\\]\\s+timestamp=(\\S+)")
_AGY_BG_TASK_RE = re.compile(
    "^[ \\t]*Tool is running as a background task with task id:[ \\t]*([^\\s\\\"'<>]+)"
)
_AGY_TRUNCATION_SPILL_RE = re.compile(
    "^\\s*The tool's output was truncated(?: due to being too long)?\\.(?:[ \\t]+|\\r?\\n[ \\t]*)You can find the full output in a file at file://(/[^\\s\\\"'<>]+)"
)
_AGY_AUTH_TASK_DONE_RE = re.compile(
    '^\\[Message\\](?:\\s+timestamp=\\S+)?\\s+sender=(\\S+)(?:\\s+priority=\\S+)?\\s+content=Task id "([^"]+)" finished with result:(?:\\r?\\n|$)'
)
_ENV_ASSIGN_TOKEN_RE = re.compile("^([A-Za-z_][A-Za-z0-9_]*)(\\+?)=(.*)$", re.DOTALL)
_PYTHON_BIN_RE = re.compile("^python(?:\\d+(?:\\.\\d+)*)?$")
_PY_TOKEN_SPLIT_RE = re.compile("[\\s'\\\"`()\\[\\]{},;:=<>|&]+")
_SHORT_BOOL_CLUSTER_RE = re.compile("^-[qvsxl]+$")
_SHORT_REPORT_CLUSTER_RE = re.compile("^-r[A-Za-z]+$")
_SHORT_XDIST_CLUSTER_RE = re.compile("^-n(?:\\d+|auto)$")
_PYTEST_BOOL_FLAGS = frozenset(
    {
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
        "--doctest-modules",
        "--cov-branch",
        "--cov-append",
        "--no-cov-on-fail",
        "--no-fold-skipped",
        "--setup-show",
        "--forked",
        "--quick",
        "--full",
        "--fresh",
    }
)
_KNOWN_VALUE_PYTEST_FLAGS = frozenset(
    {
        "-k",
        "-m",
        "-c",
        "-o",
        "--override-ini",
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
        "--log-cli-level",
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
        "--code-highlight",
        "--verbosity",
        "--asyncio-mode",
        "--timeout",
        "--timeout-method",
        "--reruns",
        "--numprocesses",
    }
)
_SELECTION_VALUE_FLAGS = frozenset(
    {
        "-k",
        "-m",
        "-c",
        "-o",
        "-p",
        "-W",
        "-n",
        "--numprocesses",
        "--dist",
        "--override-ini",
        "--import-mode",
        "--rootdir",
        "--confcutdir",
        "--basetemp",
        "--cov",
        "--cov-config",
        "--cov-fail-under",
        "--asyncio-mode",
        "--deselect",
        "--ignore",
        "--ignore-glob",
        "--maxfail",
        "--timeout",
        "--timeout-method",
        "--reruns",
    }
)
_SELECTION_BOOL_FLAGS = frozenset(
    {
        "-x",
        "--exitfirst",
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
        "--doctest-modules",
        "--forked",
        "--runxfail",
        "--quick",
        "--full",
        "--fresh",
    }
)
_COLLECTION_FILTER_VALUE_FLAGS = frozenset(
    {"-k", "-m", "--deselect", "--ignore", "--ignore-glob", "-c", "--rootdir", "--confcutdir"}
)
_COLLECTION_FILTER_BOOL_FLAGS = frozenset(
    {"--lf", "--last-failed", "--sw", "--stepwise", "--stepwise-skip", "--quick"}
)
_FILE_SUBSET_VALUE_FLAGS = frozenset({"-k", "-m", "--deselect"})
_FILE_SUBSET_BOOL_FLAGS = frozenset(
    {"--lf", "--last-failed", "--sw", "--stepwise", "--stepwise-skip"}
)
_COLLECTION_INI_KEYS = frozenset(
    {"addopts", "testpaths", "norecursedirs", "python_files", "python_functions", "python_classes"}
)
_PKG_RUN_BOOL_FLAGS = frozenset(
    {
        "-q",
        "--quiet",
        "-v",
        "--verbose",
        "--frozen",
        "--locked",
        "--no-sync",
        "--isolated",
        "--no-project",
        "--no-dev",
        "--only-dev",
        "--all-extras",
        "--all-groups",
        "--no-default-groups",
        "--offline",
        "--no-cache",
    }
)
_PKG_RUN_VALUE_FLAGS = frozenset({"--python", "-p", "--group", "--extra", "--package"})
_PYTEST_OUTPUT_PATH_FLAGS = frozenset(
    {
        "--junitxml",
        "--junit-xml",
        "--log-file",
        "--basetemp",
        "--cov-report",
        "-o",
        "--override-ini",
    }
)
_PYTEST_OUTPUT_INI_KEYS = frozenset(
    {"log_file", "cache_dir", "basetemp", "junit_xml", "junitxml", "result_log"}
)
_PYTEST_READONLY_INI_KEYS = frozenset(
    {
        "asyncio_default_fixture_loop_scope",
        "asyncio_mode",
        "consider_namespace_packages",
        "console_output_style",
        "doctest_encoding",
        "doctest_optionflags",
        "empty_parameter_set_mark",
        "faulthandler_timeout",
        "filterwarnings",
        "junit_duration_report",
        "junit_family",
        "junit_log_passing_tests",
        "junit_logging",
        "junit_suite_name",
        "log_auto_indent",
        "log_cli",
        "log_cli_date_format",
        "log_cli_format",
        "log_cli_level",
        "log_date_format",
        "log_file_date_format",
        "log_file_format",
        "log_file_level",
        "log_file_mode",
        "log_format",
        "log_level",
        "markers",
        "minversion",
        "norecursedirs",
        "python_classes",
        "python_files",
        "python_functions",
        "pythonpath",
        "required_plugins",
        "testpaths",
        "tmp_path_retention_count",
        "tmp_path_retention_policy",
        "truncation_limit_chars",
        "truncation_limit_lines",
        "usefixtures",
        "verbosity_assertions",
        "verbosity_test_cases",
        "xfail_strict",
    }
)
_SAFE_SET_O_OPTIONS = frozenset({"pipefail", "errexit", "nounset", "xtrace"})


def _is_safe_shell_set_args(rest):
    if not rest:
        return False
    idx = 0
    n = len(rest)
    while idx < n:
        tok = rest[idx]
        if not tok.startswith("-") or tok in {"-", "--"} or tok.startswith("--"):
            return False
        cluster = tok[1:]
        for pos, ch in enumerate(cluster):
            if ch in {"e", "u", "x"}:
                continue
            if ch == "o" and pos == len(cluster) - 1:
                if idx + 1 >= n or rest[idx + 1] not in _SAFE_SET_O_OPTIONS:
                    return False
                idx += 1
                break
            return False
        idx += 1
    return True


def _is_untrusted_env_key(name):
    upper = name.upper()
    return (
        upper in _UNTRUSTED_ENV_KEYS
        or upper == "VIRTUAL_ENV"
        or upper.startswith(("UV_", "POETRY_", "PIPENV_", "PDM_", "HATCH_"))
    )


_NON_EXECUTING_PYTEST_FLAGS = frozenset(
    {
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
        "--setup-only",
    }
)


class _HelperBudgetTimeout(BaseException):
    """BaseException raised by ITIMER_REAL so broad `except Exception` blocks never swallow it."""


_DEFER_ALARM_DEPTH = 0
_DEFERRED_ALARM_FIRED = False
_LAST_OUTCOME_HTTP_STATUS = 0
MAX_DEFERRED_BACKLOG = 16
MAX_DEFERRED_AGE_S = 600.0


def _on_budget_alarm(_signum, _frame):
    global _DEFERRED_ALARM_FIRED
    if _DEFER_ALARM_DEPTH > 0:
        _DEFERRED_ALARM_FIRED = True
        return
    raise _HelperBudgetTimeout("test_outcomes wall-clock budget exceeded")


def _disarm_itimer():
    global _DEFER_ALARM_DEPTH, _DEFERRED_ALARM_FIRED
    _DEFER_ALARM_DEPTH = 0
    _DEFERRED_ALARM_FIRED = False
    if hasattr(signal, "ITIMER_REAL") and hasattr(signal, "setitimer"):
        try:
            signal.setitimer(signal.ITIMER_REAL, 0.0)
        except OSError:
            pass


@contextmanager
def _pause_itimer(*, raise_on_exit=True):
    global _DEFER_ALARM_DEPTH, _DEFERRED_ALARM_FIRED
    _DEFER_ALARM_DEPTH += 1
    try:
        yield
    finally:
        _DEFER_ALARM_DEPTH = max(0, _DEFER_ALARM_DEPTH - 1)
        if _DEFER_ALARM_DEPTH == 0 and _DEFERRED_ALARM_FIRED and raise_on_exit:
            _DEFERRED_ALARM_FIRED = False
            raise _HelperBudgetTimeout("test_outcomes wall-clock budget exceeded")


def _is_opt_in(raw):
    return (raw or "").strip().lower() in _AFFIRMATIVE_VALUES


def _is_loopback(server_url):
    origin = _http_origin(server_url)
    if origin is None:
        return False
    _scheme, host, _port = origin
    return _is_loopback_host(host)


def _outcome_mode():
    if os.environ.get("UNITARES_CHECKINS", "on").strip().lower() in {"0", "false", "off", "no"}:
        return "off"
    raw = (os.environ.get("UNITARES_TEST_OUTCOMES") or "").strip().lower()
    if raw in {"", "auto"}:
        return "auto"
    if raw in _AFFIRMATIVE_VALUES:
        return "on"
    return "off"


def enabled(host: str) -> bool:
    return host in {"codex", "agy"} and _outcome_mode() != "off"


def _analysis_dir(home):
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


def _derive_codex_fallback_slot(payload):
    for field in ("thread_id", "conversation_id", "transcript_path"):
        raw_val = payload.get(field)
        if _is_str(raw_val) and raw_val.strip():
            clean_val = raw_val.strip()
            return (
                f"codex-{field}-{_sha_hex(clean_val, 16)}",
                clean_val if field in ("thread_id", "conversation_id") else None,
            )
    return ("", None)


def _codex_slot_tid(payload, slot):
    if _has_conflicting_agy_slot_ids(payload):
        return (False, "", None)
    raw_sid = payload.get("session_id")
    sid = raw_sid.strip() if _is_str(raw_sid) and raw_sid.strip() else ""
    if sid:
        sid_slot = slot_key_for_vendor_id(sid, sanitize=False)
        if not sid_slot or (sid_slot != slot and _slot_filename(sid_slot) != _slot_filename(slot)):
            return (False, "", None)
        return (True, sid, sid)
    raw_cid = payload.get("conversationId")
    if _is_str(raw_cid) and raw_cid.strip():
        return (False, "", None)
    derived_slot, expected_tid = _derive_codex_fallback_slot(payload)
    if not derived_slot or derived_slot != slot:
        return (False, "", None)
    return (True, "", expected_tid)


def _eff_cur_slot(payload, slot, host):
    if host == "agy":
        if not _is_map(payload):
            return None
        return _agy_raw_sid(payload, slot)
    return slot


def _trusted_codex_session_roots(home=None):
    roots = []
    uid = _cur_uid()

    def _append_resolved_subroots(base_dir):
        for sub_name in ("sessions", "archived_sessions"):
            cand_sub = base_dir / sub_name
            try:
                if (
                    os.path.islink(cand_sub)
                    and uid is not None
                    and (os.lstat(cand_sub).st_uid != uid)
                ):
                    continue
                roots.append(cand_sub.resolve())
            except OSError:
                continue

    res_home_dir = (home or Path.home()).expanduser()
    try:
        dot_codex = res_home_dir.resolve() / ".codex"
        if not os.path.islink(dot_codex) or uid is None or os.lstat(dot_codex).st_uid == uid:
            _append_resolved_subroots(dot_codex.resolve())
    except OSError:
        pass
    raw_codex_home = (os.environ.get("CODEX_HOME") or "").strip()
    if raw_codex_home:
        try:
            raw_env_path = Path(raw_codex_home).expanduser()
            if (
                not os.path.islink(raw_env_path)
                or uid is None
                or os.lstat(raw_env_path).st_uid == uid
            ):
                _append_resolved_subroots(raw_env_path.resolve())
        except OSError:
            pass
    return tuple(roots)


def _open_trusted_codex_jsonl_fd(path, *, home=None):
    if (
        not _is_abs_path(path)
        or not path.endswith(".jsonl")
        or ".." in Path(path.replace("\\", "/")).parts
    ):
        return None
    try:
        real_tp = Path(os.path.realpath(path))
    except OSError:
        return None
    matched_root = None
    for cand_root in _trusted_codex_session_roots(home):
        if cand_root in real_tp.parents:
            matched_root = cand_root
            break
    if matched_root is None:
        return None
    cur_dir = real_tp.parent
    while True:
        if not _dir_is_safe_owned(cur_dir):
            return None
        if cur_dir == matched_root:
            break
        if cur_dir.parent == cur_dir:
            return None
        cur_dir = cur_dir.parent
    if not _dir_is_safe_owned(matched_root.parent):
        return None
    return _open_regular_transcript_fd(str(real_tp), check_write_bits=True)


def _normalize_host_cwd(raw_cwd):
    if raw_cwd is None or (_is_str(raw_cwd) and (not raw_cwd.strip())):
        return (None, False)
    if not _is_str(raw_cwd):
        return (None, True)
    val = raw_cwd.strip()
    if val.startswith("file://"):
        parts = urllib.parse.urlsplit(val)
        if (
            parts.scheme == "file"
            and parts.netloc in {"", "localhost"}
            and (not parts.query)
            and (not parts.fragment)
        ):
            decoded = urllib.parse.unquote(parts.path)
            if decoded.startswith("/") and _WIN_ABS_RE.match(decoded[1:]):
                decoded = decoded[1:]
            if _is_abs_path(decoded) and "\x00" not in decoded:
                return (_norm_host_path(decoded), False)
        return (None, True)
    if _is_abs_path(val) and "\x00" not in val:
        return (_norm_host_path(val), False)
    return (None, True)


def _parse_entry_timestamp(raw):
    if _is_number(raw):
        val = float(raw)
        if not math.isfinite(val):
            return None
        return val / 1000.0 if val > 1000000000000.0 else val
    if _is_str(raw) and raw.strip():
        text = raw.strip()
        try:
            fval = float(text)
        except ValueError:
            fval = None
        if fval is not None and math.isfinite(fval):
            return fval / 1000.0 if fval > 1000000000000.0 else fval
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


def _extract_agy_header_pattern_timestamp(content, pattern):
    if not content:
        return None
    header_only = content.partition("\n\nCommand output:\n")[0]
    prefix_match = _AGY_STEP_META_PREFIX_RE.match(header_only)
    if prefix_match is None:
        return None
    match = pattern.search(prefix_match.group(0))
    if match:
        return _parse_entry_timestamp(match.group(1).rstrip(".,;)"))
    return None


def _agy_step_ts_pair(entry, content):
    created_ts = _parse_entry_timestamp(
        entry.get("created_at")
    ) or _extract_agy_header_pattern_timestamp(content, _AGY_CREATED_AT_RE)
    completed_ts = _parse_entry_timestamp(
        entry.get("completed_at") or entry.get("timestamp")
    ) or _extract_agy_header_pattern_timestamp(content, _AGY_COMPLETED_AT_RE)
    end_ts = completed_ts if completed_ts is not None else created_ts
    return (created_ts, end_ts)


def _extract_agy_sysmsg_timestamp(content):
    if not content:
        return None
    inner = _unwrap_agy_system_message_strict(content)
    if inner is None:
        return None
    stripped = inner.lstrip()
    if not stripped.startswith("[Message]"):
        return None
    first_line = stripped.split("\n", 1)[0][:256]
    match = _AGY_MSG_TS_RE.match(first_line)
    if match:
        return _parse_entry_timestamp(match.group(1).rstrip(".,;)"))
    return None


def _read_private_file_text(path, *, max_bytes=65536):
    flags = (
        os.O_RDONLY
        | getattr(os, "O_NONBLOCK", 0)
        | getattr(os, "O_BINARY", 0)
        | getattr(os, "O_NOFOLLOW", 0)
    )
    try:
        fd = os.open(str(path), flags)
    except (OSError, ValueError):
        return ""
    try:
        st = os.fstat(fd)
        uid_r = _cur_uid()
        if not stat.S_ISREG(st.st_mode):
            return ""
        if uid_r is not None and st.st_uid != uid_r:
            return ""
        if os.name != "nt" and st.st_mode & 63 != 0:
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


def _read_slot_home_dict(home, slot):
    raw = _read_private_file_text(home / ".unitares" / _slot_filename(slot))
    if not raw:
        return None
    try:
        data = json.loads(raw)
    except ValueError:
        return None
    return data if _is_dict(data) else None


def _slot_bind_meta(
    *, home, slot, agent_uuid, client_session_id, expected_raw_session_id="", host=""
):
    if not slot or not agent_uuid or (not client_session_id):
        return (False, None, "", 0)
    home_cand = home / ".unitares" / _slot_filename(slot)
    if not home_session_mirror_is_valid(home_cand):
        return (False, None, "", 0)
    data = _read_slot_home_dict(home, slot)
    if data is None:
        return (False, None, "", 0)
    raw_gen = read_json_dict_unlocked(cache_authority_path(home_cand)).get("generation")
    auth_gen = raw_gen if isinstance(raw_gen, int) and not isinstance(raw_gen, bool) else 0
    cache_gen = (
        auth_gen,
        data.get("uuid"),
        data.get("client_session_id"),
        data.get("bound_at"),
        data.get("cache_bound_at"),
        data.get("binding_incarnation"),
        data.get("rebind_seq"),
        data.get("prior_process"),
        data.get("host_session_id"),
        data.get("slot"),
    )
    data_slot = _get_str(data, "slot")
    if (
        not data_slot
        or (data_slot != slot and _slot_filename(data_slot) != _slot_filename(slot))
        or data.get("schema_version") != 2
        or (data.get("prior_process") is True)
    ):
        return (False, None, "", cache_gen)
    cached_hsid = _get_str(data, "host_session_id")
    canon_exp_sid = (
        canonical_vendor_owner_id(expected_raw_session_id) if expected_raw_session_id else ""
    )
    exp_slot_key = (
        slot_key_for_vendor_id(expected_raw_session_id, sanitize=False)
        if expected_raw_session_id
        else ""
    )
    if cached_hsid:
        if canon_exp_sid:
            if cached_hsid != canon_exp_sid:
                return (False, None, "", cache_gen)
        elif not (
            bool(_CODEX_HASHED_FALLBACK_SLOT_RE.fullmatch(slot))
            and cached_hsid == slot
            and (data_slot == slot)
        ):
            return (False, None, "", cache_gen)
    elif expected_raw_session_id:
        if (
            not exp_slot_key
            or data_slot != exp_slot_key
            or (
                ("_" in data_slot or len(data_slot) >= 64)
                and (not _CODEX_HASHED_FALLBACK_SLOT_RE.fullmatch(data_slot))
            )
        ):
            return (False, None, "", cache_gen)
    elif not _CODEX_HASHED_FALLBACK_SLOT_RE.fullmatch(data_slot):
        return (False, None, "", cache_gen)
    if (
        str(data.get("uuid") or "") != agent_uuid
        or str(data.get("client_session_id") or "") != client_session_id
    ):
        return (False, None, "", cache_gen)
    raw_bound_at = data.get("bound_at")
    bind_tag = (
        str(raw_bound_at).strip()
        if isinstance(raw_bound_at, (str, int, float)) and (not _is_bool(raw_bound_at))
        else ""
    )
    if "bound_at" in data and raw_bound_at not in (None, ""):
        parsed_bind = _parse_entry_timestamp(raw_bound_at)
        if parsed_bind is None:
            return (False, None, "", cache_gen)
        return (True, parsed_bind, bind_tag, cache_gen)
    return (True, None, bind_tag, cache_gen)


def _slot_home_refusal_cutoff(home, slot):
    data = _read_slot_home_dict(home, slot)
    if data is None:
        return (None, False)
    is_auto = _get_str(data, "onboard_origin") in {"harness_backstop", "orchestrated_resume"}
    raw_ts = data.get("bound_at") or data.get("cache_bound_at")
    return (_parse_entry_timestamp(raw_ts) if raw_ts not in (None, "") else None, is_auto)


def _is_unrestored_backstop_binding(home, slot):
    data = _read_slot_home_dict(home, slot)
    return (
        data is not None
        and str(data.get("onboard_origin") or "") == "harness_backstop"
        and (data.get("bound_at") in (None, ""))
    )


def _parse_single_token_value(raw_val):
    val = raw_val.strip()
    if not val:
        return ("", True)
    if val[0] in ("'", '"'):
        quote = val[0]
        chars = []
        idx = 1
        closed = False
        while idx < len(val):
            ch = val[idx]
            if (
                quote == '"'
                and ch == "\\"
                and (idx + 1 < len(val))
                and (val[idx + 1] in ('"', "\\"))
            ):
                chars.append(val[idx + 1])
                idx += 2
                continue
            if ch == quote:
                closed = True
                idx += 1
                break
            chars.append(ch)
            idx += 1
        if not closed:
            return ("", True)
        trailing = val[idx:].strip()
        if trailing and (not trailing.startswith("#")):
            return ("", True)
        return ("".join(chars), True)
    for c_idx, c_ch in enumerate(val):
        if c_ch == "#" and (c_idx == 0 or val[c_idx - 1].isspace()):
            val = val[:c_idx]
            break
    return (val.strip(), True)


def _parse_named_token_from_env_text(text, pattern, *, allow_bare=False):
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        match = pattern.match(line)
        if match:
            return _parse_single_token_value(match.group(1))
    if allow_bare:
        lines = [
            ln.strip()
            for ln in text.splitlines()
            if ln.strip() and (not ln.strip().startswith("#"))
        ]
        if len(lines) == 1:
            candidate = lines[0]
            kv = _ENV_KV_LINE_RE.match(candidate)
            if kv is None or (
                not candidate.lstrip().startswith("export ") and kv.group(2) in {"", "="}
            ):
                return (candidate, True)
    return ("", False)


def _parse_token_from_env_text_detailed(text, *, allow_bare=False):
    for pat in (_OUTCOME_TOKEN_LINE_RE, _TOKEN_LINE_RE):
        parsed, matched = _parse_named_token_from_env_text(text, pat, allow_bare=False)
        if matched:
            return (parsed, True)
    if allow_bare:
        return _parse_named_token_from_env_text(text, _OUTCOME_TOKEN_LINE_RE, allow_bare=True)
    return ("", False)


def _parse_token_from_env_text(text, *, allow_bare=False):
    return _parse_token_from_env_text_detailed(text, allow_bare=allow_bare)[0]


def resolve_operator_token_with_source(home: Path | None = None) -> tuple[str, str]:
    res_home_dir = home or Path.home()
    xdg_root_raw = (os.environ.get("XDG_CONFIG_HOME") or "").strip()
    default_cfg = res_home_dir / ".config"
    xdg_root = Path(xdg_root_raw).expanduser() if xdg_root_raw else default_cfg
    pinned_sec = False
    sec_files = []
    for sec_env_k in ("UNITARES_SECRETS_ENV", "UNITARES_SECRETS_FILE"):
        if sec_env_k in os.environ:
            pinned_sec = True
            s_val = (os.environ.get(sec_env_k) or "").strip()
            if s_val:
                sec_files = [Path(s_val).expanduser()]
            break
    else:
        for p_cand in (
            xdg_root / "unitares" / "secrets.env",
            xdg_root / "cirwel" / "secrets.env",
            default_cfg / "unitares" / "secrets.env",
            default_cfg / "cirwel" / "secrets.env",
            res_home_dir / ".unitares" / "secrets.env",
        ):
            if p_cand not in sec_files:
                sec_files.append(p_cand)
    for kind_lbl, env_k, file_k, pat in (
        (
            "outcome",
            "UNITARES_OUTCOME_TOKEN",
            "UNITARES_OUTCOME_TOKEN_FILE",
            _OUTCOME_TOKEN_LINE_RE,
        ),
        ("operator", "UNITARES_OPERATOR_TOKEN", "UNITARES_OPERATOR_TOKEN_FILE", _TOKEN_LINE_RE),
    ):
        if env_k in os.environ:
            tok = (os.environ.get(env_k) or "").strip()
            return (tok, kind_lbl if tok else "")
        if file_k in os.environ:
            f_val = (os.environ.get(file_k) or "").strip()
            if not f_val:
                return ("", "")
            tok, _ = _parse_named_token_from_env_text(
                _read_private_file_text(Path(f_val).expanduser()), pat, allow_bare=True
            )
            return (tok, kind_lbl if tok else "")
        if kind_lbl == "operator" and pinned_sec and (not sec_files):
            return ("", "")
        for candidate in sec_files:
            text = _read_private_file_text(candidate)
            if text:
                parsed_t, matched_t = _parse_named_token_from_env_text(text, pat, allow_bare=False)
                if matched_t:
                    return (parsed_t, kind_lbl if parsed_t else "")
    return ("", "")


def resolve_operator_token(home: Path | None = None) -> str:
    return resolve_operator_token_with_source(home)[0]


def _extract_py_paths_linear(text):
    bounded = text[:MAX_COMMAND_SCAN_CHARS]
    found = []
    for raw_tok in _PY_TOKEN_SPLIT_RE.split(bounded):
        tok = raw_tok.rstrip(".")
        if (
            4 <= len(tok) <= 240
            and tok.endswith(".py")
            and all((ch.isalnum() or ch in "_./-" for ch in tok))
        ):
            found.append(tok)
    return found


_DIRECT_PY_WRITE_RE = re.compile(
    "(?:Path\\(\\s*['\\\"]([^'\\\"]+)['\\\"]\\s*\\)\\s*\\.(?:write_text|write_bytes|open\\s*\\(\\s*['\\\"][^'\\\"]*[wax+])|\\bopen\\(\\s*['\\\"]([^'\\\"]+)['\\\"]\\s*,\\s*(?:mode\\s*=\\s*)?['\\\"][^'\\\"]*[wax+]|\\b(?:shutil\\.(?:copy\\w*|move)|os\\.(?:replace|rename))\\([^,]+,\\s*['\\\"]([^'\\\"]+)['\\\"]|\\.(?:replace|rename)\\(\\s*(?:Path\\(\\s*)?['\\\"]([^'\\\"]+)['\\\"]\\s*\\)?\\s*\\))"
)


def _extract_py_written_paths(code):
    bounded = code[:MAX_COMMAND_SCAN_CHARS]
    try:
        tree = ast.parse(bounded)
    except (SyntaxError, ValueError):
        return [g for m in _DIRECT_PY_WRITE_RE.finditer(bounded) for g in m.groups() if g]
    except (RecursionError, MemoryError):
        fallback = [g for m in _DIRECT_PY_WRITE_RE.finditer(bounded) for g in m.groups() if g]
        return fallback or ["$*"]
    var_paths = {}
    fh_paths = {}

    def _eval_p(n):
        if n is None:
            return []
        if isinstance(n, ast.Constant) and _is_str(n.value):
            return [n.value]
        if isinstance(n, ast.Name):
            return list(var_paths.get(n.id, ()))
        if isinstance(n, ast.JoinedStr):
            return [
                "$"
                + "".join(
                    (
                        v.value if isinstance(v, ast.Constant) and _is_str(v.value) else "*"
                        for v in n.values
                    )
                )
            ]
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div):
            ls = _eval_p(n.left)
            rs = _eval_p(n.right)
            return (
                [f"{lp.rstrip('/')}/{rp.lstrip('/')}" for lp in ls for rp in rs][:8]
                if ls and rs
                else ["$*"]
            )
        if isinstance(n, ast.Call):
            fn_nm = (
                n.func.id
                if isinstance(n.func, ast.Name)
                else n.func.attr
                if isinstance(n.func, ast.Attribute)
                else ""
            )
            if fn_nm in {"Path", "PurePath", "PurePosixPath", "join"} and n.args:
                parts = [_eval_p(a) for a in n.args]
                if all(parts):
                    acc = parts[0]
                    for ps in parts[1:]:
                        acc = [f"{a.rstrip('/')}/{b.lstrip('/')}" for a in acc for b in ps][:8]
                    return acc
                return ["$*"]
        return []

    def _is_w_mode(m_node):
        return not (isinstance(m_node, ast.Constant) and _is_str(m_node.value)) or any(
            (c in m_node.value for c in "wax+")
        )

    def _open_w_paths(call_n):
        fn = call_n.func
        is_direct_open = (
            isinstance(fn, ast.Name)
            and fn.id == "open"
            or (
                isinstance(fn, ast.Attribute)
                and fn.attr == "open"
                and isinstance(fn.value, ast.Name)
                and (fn.value.id == "io")
            )
        )
        if is_direct_open and call_n.args:
            m_arg = (
                call_n.args[1]
                if len(call_n.args) >= 2
                else next((kw.value for kw in call_n.keywords if kw.arg == "mode"), None)
            )
            return _eval_p(call_n.args[0]) if m_arg is not None and _is_w_mode(m_arg) else []
        if isinstance(fn, ast.Attribute) and fn.attr == "open":
            m_arg = (
                call_n.args[0]
                if call_n.args
                else next((kw.value for kw in call_n.keywords if kw.arg == "mode"), None)
            )
            return _eval_p(fn.value) if m_arg is not None and _is_w_mode(m_arg) else []
        return []

    out_p = []
    fn_defs = {}
    walked_fns = set()

    def _static_py_bool(tn):
        if isinstance(tn, ast.Constant):
            return bool(tn.value)
        if isinstance(tn, (ast.Tuple, ast.List, ast.Set)) and (not tn.elts):
            return False
        if isinstance(tn, ast.Dict) and (not tn.keys):
            return False
        if isinstance(tn, ast.UnaryOp) and isinstance(tn.op, ast.Not):
            sb = _static_py_bool(tn.operand)
            return not sb if sb is not None else None
        if isinstance(tn, ast.BoolOp):
            vals = [_static_py_bool(v) for v in tn.values]
            if isinstance(tn.op, ast.And):
                return False if False in vals else True if all((v is True for v in vals)) else None
            return True if True in vals else False if all((v is False for v in vals)) else None
        if isinstance(tn, ast.Compare) and len(tn.ops) == 1 and (len(tn.comparators) == 1):
            lv = (
                (
                    "__main__"
                    if isinstance(tn.left, ast.Name) and tn.left.id == "__name__"
                    else tn.left.value
                )
                if isinstance(tn.left, ast.Constant)
                or (isinstance(tn.left, ast.Name) and tn.left.id == "__name__")
                else Ellipsis
            )
            rv = (
                (
                    "__main__"
                    if isinstance(tn.comparators[0], ast.Name)
                    and tn.comparators[0].id == "__name__"
                    else tn.comparators[0].value
                )
                if isinstance(tn.comparators[0], ast.Constant)
                or (isinstance(tn.comparators[0], ast.Name) and tn.comparators[0].id == "__name__")
                else Ellipsis
            )
            if lv is not Ellipsis and rv is not Ellipsis:
                if isinstance(tn.ops[0], (ast.Eq, ast.Is)):
                    return lv == rv
                if isinstance(tn.ops[0], (ast.NotEq, ast.IsNot)):
                    return lv != rv
        return None

    def _invoke_fn_def(fdef):
        nonlocal var_paths, fh_paths
        vp_s, fp_s = (dict(var_paths), dict(fh_paths))
        if isinstance(fdef, ast.Lambda):
            _scan_expr(fdef.body)
        else:
            _walk_stmts(fdef.body)
        var_paths, fh_paths = (vp_s, fp_s)

    def _scan_expr(en):
        if en is None:
            return
        if isinstance(en, ast.Lambda):
            for d_arg in (*en.args.defaults, *(d for d in en.args.kw_defaults if d is not None)):
                _scan_expr(d_arg)
            return
        if isinstance(en, ast.IfExp):
            _scan_expr(en.test)
            tb = _static_py_bool(en.test)
            if tb is not False:
                _scan_expr(en.body)
            if tb is not True:
                _scan_expr(en.orelse)
            return
        if isinstance(en, ast.BoolOp):
            is_and = isinstance(en.op, ast.And)
            for bv in en.values:
                _scan_expr(bv)
                sb = _static_py_bool(bv)
                if is_and and sb is False or (not is_and and sb is True):
                    break
            return
        for ch_n in ast.iter_child_nodes(en):
            _scan_expr(ch_n)
        if isinstance(en, ast.Call):
            if isinstance(en.func, ast.Lambda):
                _invoke_fn_def(en.func)
            elif (
                isinstance(en.func, ast.Name)
                and en.func.id in fn_defs
                and (en.func.id not in walked_fns)
            ):
                walked_fns.add(en.func.id)
                _invoke_fn_def(fn_defs[en.func.id])
            op_w = _open_w_paths(en)
            if op_w:
                out_p.extend(op_w)
                return
            fn = en.func
            if isinstance(fn, ast.Attribute):
                if fn.attr in {"write_text", "write_bytes"}:
                    out_p.extend(_eval_p(fn.value) or ["$*"])
                elif (
                    fn.attr in {"write", "writelines"}
                    and isinstance(fn.value, ast.Name)
                    and (fn.value.id in fh_paths)
                ):
                    out_p.extend(fh_paths[fn.value.id])
                elif fn.attr in {"copy", "copy2", "copyfile", "move"} and (
                    len(en.args) >= 2 or any((kw.arg in {"dst", "dst_dir"} for kw in en.keywords))
                ):
                    dst_n = (
                        en.args[1]
                        if len(en.args) >= 2
                        else next(
                            (kw.value for kw in en.keywords if kw.arg in {"dst", "dst_dir"}), None
                        )
                    )
                    if dst_n is not None:
                        out_p.extend(_eval_p(dst_n) or ["$*"])
                elif fn.attr in {"replace", "rename"}:
                    dst_n = (
                        (
                            en.args[1]
                            if len(en.args) >= 2
                            else next((kw.value for kw in en.keywords if kw.arg == "dst"), None)
                        )
                        if isinstance(fn.value, ast.Name) and fn.value.id in {"os", "posix", "nt"}
                        else en.args[0]
                        if len(en.args) == 1
                        and (not en.keywords)
                        and (not isinstance(fn.value, ast.Constant))
                        else en.keywords[0].value
                        if not en.args
                        and len(en.keywords) == 1
                        and (en.keywords[0].arg == "target")
                        and (not isinstance(fn.value, ast.Constant))
                        else None
                    )
                    if dst_n is not None:
                        out_p.extend(_eval_p(dst_n) or ["$*"])
            elif (
                isinstance(fn, ast.Name)
                and fn.id in {"copy", "copy2", "copyfile", "move", "replace", "rename"}
                and (len(en.args) >= 2 or any((kw.arg in {"dst", "dst_dir"} for kw in en.keywords)))
            ):
                dst_n = (
                    en.args[1]
                    if len(en.args) >= 2
                    else next(
                        (kw.value for kw in en.keywords if kw.arg in {"dst", "dst_dir"}), None
                    )
                )
                if dst_n is not None:
                    out_p.extend(_eval_p(dst_n) or ["$*"])

    def _walk_stmts(stmts):
        nonlocal var_paths, fh_paths
        for st in stmts:
            if isinstance(st, ast.Assign):
                _scan_expr(st.value)
                if len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
                    v_nm = st.targets[0].id
                    op_w = _open_w_paths(st.value) if isinstance(st.value, ast.Call) else []
                    if isinstance(st.value, ast.Lambda):
                        fn_defs[v_nm] = st.value
                    else:
                        fn_defs.pop(v_nm, None)
                    if op_w:
                        fh_paths[v_nm] = op_w
                        var_paths.pop(v_nm, None)
                    else:
                        fh_paths.pop(v_nm, None)
                        var_paths[v_nm] = _eval_p(st.value) or ["$*"]
            elif isinstance(st, ast.AnnAssign) and st.value is not None:
                _scan_expr(st.value)
                if isinstance(st.target, ast.Name):
                    if isinstance(st.value, ast.Lambda):
                        fn_defs[st.target.id] = st.value
                    else:
                        fn_defs.pop(st.target.id, None)
                    fh_paths.pop(st.target.id, None)
                    var_paths[st.target.id] = _eval_p(st.value) or ["$*"]
            elif isinstance(st, (ast.With, ast.AsyncWith)):
                for wi in st.items:
                    _scan_expr(wi.context_expr)
                    if isinstance(wi.optional_vars, ast.Name):
                        op_w = (
                            _open_w_paths(wi.context_expr)
                            if isinstance(wi.context_expr, ast.Call)
                            else []
                        )
                        if op_w:
                            fh_paths[wi.optional_vars.id] = op_w
                _walk_stmts(st.body)
            elif isinstance(st, ast.If):
                _scan_expr(st.test)
                tb_if = _static_py_bool(st.test)
                if tb_if is True:
                    _walk_stmts(st.body)
                elif tb_if is False:
                    _walk_stmts(st.orelse)
                else:
                    vp0, fp0 = (dict(var_paths), dict(fh_paths))
                    _walk_stmts(st.body)
                    vp1, fp1 = (var_paths, fh_paths)
                    var_paths, fh_paths = (dict(vp0), dict(fp0))
                    _walk_stmts(st.orelse)
                    for k in set(vp1) | set(var_paths):
                        var_paths[k] = list(
                            dict.fromkeys((*(vp1.get(k) or ()), *(var_paths.get(k) or ())))
                        )[:8]
                    for k in set(fp1) | set(fh_paths):
                        fh_paths[k] = list(
                            dict.fromkeys((*(fp1.get(k) or ()), *(fh_paths.get(k) or ())))
                        )[:8]
            elif isinstance(st, ast.While):
                _scan_expr(st.test)
                if _static_py_bool(st.test) is not False:
                    _walk_stmts(st.body)
                _walk_stmts(st.orelse)
            elif isinstance(st, (ast.For, ast.AsyncFor)):
                _scan_expr(st.iter)
                if not (isinstance(st.iter, (ast.Tuple, ast.List, ast.Set)) and (not st.iter.elts)):
                    _walk_stmts(st.body)
                _walk_stmts(st.orelse)
            elif isinstance(st, ast.Try):
                _walk_stmts(st.body)
                for h in st.handlers:
                    _walk_stmts(h.body)
                _walk_stmts(st.orelse)
                _walk_stmts(st.finalbody)
            elif isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for dec in st.decorator_list:
                    _scan_expr(dec)
                for d_arg in (
                    *st.args.defaults,
                    *(d for d in st.args.kw_defaults if d is not None),
                ):
                    _scan_expr(d_arg)
                if st.decorator_list:
                    _invoke_fn_def(st)
                else:
                    fn_defs[st.name] = st
            elif isinstance(st, ast.ClassDef):
                for dec in st.decorator_list:
                    _scan_expr(dec)
                for b_ex in st.bases:
                    _scan_expr(b_ex)
                for kw_c in st.keywords:
                    _scan_expr(kw_c.value)
                vp0, fp0 = (dict(var_paths), dict(fh_paths))
                _walk_stmts(st.body)
                var_paths, fh_paths = (vp0, fp0)
            else:
                _scan_expr(st)

    try:
        _walk_stmts(tree.body)
    except (SyntaxError, ValueError):
        fallback = [g for m in _DIRECT_PY_WRITE_RE.finditer(bounded) for g in m.groups() if g]
        return list(dict.fromkeys([*out_p, *fallback]))
    except (RecursionError, MemoryError):
        fallback = [g for m in _DIRECT_PY_WRITE_RE.finditer(bounded) for g in m.groups() if g]
        return list(dict.fromkeys([*out_p, *(fallback or ["$*"])]))
    return out_p


def _scan_line_for_unquoted_heredoc(line, *, in_single=False, in_double=False):
    found = None
    malformed = False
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
        if ch == "$" and idx + 1 < n and (line[idx + 1] in ("'", '"')):
            malformed = True
            break
        if ch == "#" and (idx == 0 or line[idx - 1] in " \t\r;()|&"):
            break
        if ch == "<" and idx + 1 < n and (line[idx + 1] == "<"):
            if idx + 2 < n and line[idx + 2] == "<":
                idx += 3
                continue
            prefix_before = line[:idx]
            if prefix_before.count("((") > prefix_before.count("))"):
                idx += 2
                continue
            match = _HEREDOC_DELIM_RE.match(line[idx:])
            if match:
                if found is None:
                    is_dash = bool(match.group(1))
                    q_delim = match.group(3) or match.group(4)
                    delim_quoted = q_delim is not None
                    delimiter = q_delim if q_delim is not None else match.group(5) or ""
                    found = (idx, delimiter, is_dash, delim_quoted)
                else:
                    malformed = True
                idx += match.end()
                continue
            malformed = True
            idx += 2
            continue
        idx += 1
    return (found, in_single, in_double, malformed)


def _strip_heredocs(command):
    oversized = len(command) > MAX_HEREDOC_INPUT_CHARS
    bounded = command[:MAX_HEREDOC_INPUT_CHARS]
    lines = bounded.split("\n")
    kept = []
    bodies = []
    in_single = False
    in_double = False
    idx = 0
    while idx < len(lines):
        line = lines[idx]
        kept.append(line)
        found, in_single, in_double, malformed_hd = _scan_line_for_unquoted_heredoc(
            line, in_single=in_single, in_double=in_double
        )
        if malformed_hd:
            oversized = True
        if found is not None:
            if in_single or in_double:
                oversized = True
            h_start, delimiter, is_dash, delim_quoted = found
            prefix = line[:h_start]
            body = []
            body_chars = 0
            idx += 1
            closed = False
            while idx < len(lines):
                cand_line = lines[idx].rstrip("\r")
                exact_close = (
                    cand_line.lstrip("\t") == delimiter if is_dash else cand_line == delimiter
                )
                if exact_close:
                    closed = True
                    break
                if cand_line.strip() == delimiter:
                    oversized = True
                if not delim_quoted and ("$(" in cand_line or "`" in cand_line):
                    oversized = True
                if body_chars < MAX_COMMAND_SCAN_CHARS:
                    chunk = lines[idx][: MAX_COMMAND_SCAN_CHARS - body_chars]
                    body.append(chunk)
                    body_chars += len(chunk) + 1
                else:
                    oversized = True
                idx += 1
            if not closed:
                oversized = True
            bodies.append((prefix, "\n".join(body)))
        idx += 1
    if in_single or in_double:
        oversized = True
    joined_kept = "\n".join(kept)
    if len(joined_kept) > MAX_COMMAND_SCAN_CHARS:
        oversized = True
    return (joined_kept[:MAX_COMMAND_SCAN_CHARS], bodies, oversized)


def _split_clauses(text, *, clause_io_out=None, clause_ops_out=None):
    clauses = []
    operators = set()
    pending_seq_ops = set()
    last_sep_op = ""
    output_redirects = []
    current_redirects = []
    current_hdocs = []
    heredoc_ord = 0
    has_cmd_subst = False
    has_var_expansion = False
    current_clause = []
    buf = []
    token_started = False
    token_had_quote = False
    clause_had_redirect = False
    in_single = False
    in_double = False
    idx = 0
    length = min(len(text), MAX_COMMAND_SCAN_CHARS)

    def flush_token():
        nonlocal buf, token_started, token_had_quote
        if token_started:
            current_clause.append("".join(buf))
            buf = []
            token_started = False
            token_had_quote = False

    def flush_clause():
        nonlocal current_clause, clause_had_redirect, current_redirects, current_hdocs, last_sep_op
        flush_token()
        if current_clause or clause_had_redirect:
            if clauses:
                if pending_seq_ops:
                    operators.update(pending_seq_ops)
                if clause_ops_out is not None:
                    clause_ops_out.append(last_sep_op or ";")
            pending_seq_ops.clear()
            last_sep_op = ""
            clauses.append(current_clause if current_clause else ["__redir_only__"])
            if clause_io_out is not None:
                clause_io_out.append((list(current_redirects), list(current_hdocs)))
            current_clause = []
            current_redirects = []
            current_hdocs = []
            clause_had_redirect = False

    def _note_expansion(pos, in_dbl):
        nonlocal has_cmd_subst, has_var_expansion
        c = text[pos]
        if c == "`":
            has_cmd_subst = True
        elif c == "$" and pos + 1 < length:
            nxt = text[pos + 1]
            if nxt == "(" or (not in_dbl and nxt in ("'", '"')):
                has_cmd_subst = True
            elif not nxt.isspace() and (not in_dbl or nxt != '"'):
                has_var_expansion = True

    def _step_quoted_or_escaped(pos, in_s, in_d, dst):
        c = text[pos]
        if in_s:
            if c == "'":
                return (pos + 1, False, in_d, True, False)
            dst.append(c)
            return (pos + 1, in_s, in_d, True, False)
        if in_d:
            if c == "\\" and pos + 1 < length and (text[pos + 1] in {'"', "\\", "$", "`"}):
                dst.append(text[pos + 1])
                return (pos + 2, in_s, in_d, True, False)
            if c == '"':
                return (pos + 1, in_s, False, True, False)
            _note_expansion(pos, True)
            dst.append(c)
            return (pos + 1, in_s, in_d, True, False)
        if c == "\\" and pos + 1 < length:
            if text[pos + 1] != "\n":
                dst.append(text[pos + 1])
                return (pos + 2, in_s, in_d, True, False)
            return (pos + 2, in_s, in_d, False, False)
        if c in ("'", '"'):
            return (pos + 1, c == "'", c == '"', True, True)
        return (pos, in_s, in_d, False, False)

    def read_redirect_word(pos):
        nonlocal has_cmd_subst
        while pos < length and text[pos] in " \t\r":
            pos += 1
        rbuf = []
        r_single, r_double = (False, False)
        while pos < length:
            npos, r_single, r_double, handled, _q = _step_quoted_or_escaped(
                pos, r_single, r_double, rbuf
            )
            if npos != pos:
                pos = npos
                continue
            rc = text[pos]
            if rc in " \t\r\n;()|&<>":
                break
            _note_expansion(pos, False)
            rbuf.append(rc)
            pos += 1
        if r_single or r_double:
            has_cmd_subst = True
        return ("".join(rbuf), pos)

    while idx < length:
        nidx, in_single, in_double, started_q, was_quote = _step_quoted_or_escaped(
            idx, in_single, in_double, buf
        )
        if nidx != idx:
            if started_q:
                token_started = True
            if was_quote:
                token_had_quote = True
            idx = nidx
            continue
        ch = text[idx]
        if ch == "#" and (not token_started):
            nl = text.find("\n", idx)
            if nl < 0:
                break
            flush_clause()
            if clauses:
                pending_seq_ops.add("\n")
                last_sep_op = "\n"
            idx = nl + 1
            continue
        _note_expansion(idx, False)
        if ch in " \t\r":
            flush_token()
            idx += 1
            continue
        if ch in "\n;()":
            flush_clause()
            if ch in ";\n":
                if clauses:
                    pending_seq_ops.add(ch)
                    last_sep_op = ch
            else:
                operators.add("(")
            idx += 1
            continue
        if ch in "<>":
            prefix_str = "".join(buf)
            has_amp_prefix = not token_had_quote and prefix_str == "&" and (ch == ">")
            is_fd_or_amp = not token_had_quote and (
                not token_started or prefix_str.isdigit() or has_amp_prefix
            )
            if is_fd_or_amp:
                buf = []
                token_started = False
                token_had_quote = False
            else:
                flush_token()
            rem = text[idx:length]
            if rem.startswith(("<<<", "<<-")):
                op_str, op_len = (rem[:3], 3)
            elif rem[:2] in {"<<", ">>", "<&", ">&", "<>", ">|"}:
                op_str, op_len = (rem[:2], 2)
            else:
                op_str, op_len = (ch, 1)
            idx += op_len
            clause_had_redirect = True
            target_word, idx = read_redirect_word(idx)
            is_dup_fd = op_str == ">&" and (target_word == "-" or target_word.isdigit())
            if op_str in {"<<", "<<-"}:
                current_hdocs.append(heredoc_ord)
                heredoc_ord += 1
            elif (
                op_str in {">", ">>", ">|", "<>"}
                or has_amp_prefix
                or (op_str == ">&" and (not is_dup_fd))
            ) and target_word:
                output_redirects.append(target_word)
                current_redirects.append(target_word)
            continue
        if ch in "|&":
            next_ch = text[idx + 1] if idx + 1 < length else ""
            if ch == "&" and next_ch == ">" and (not token_started):
                buf.append(ch)
                token_started = True
                idx += 1
                continue
            flush_clause()
            if idx + 1 < length and text[idx + 1] == ch:
                op_s = ch * 2
                operators.add(op_s)
                idx += 2
            else:
                op_s = ch
                operators.add(op_s)
                idx += 1
            if clauses:
                last_sep_op = op_s
            continue
        buf.append(ch)
        token_started = True
        idx += 1
    if in_single or in_double:
        has_cmd_subst = True
    flush_clause()
    return (clauses, operators, output_redirects, has_cmd_subst, has_var_expansion)


def _looks_like_test_path(path):
    cleaned = path.strip().strip("'\"")
    if not cleaned.endswith(".py") or cleaned.startswith("/dev/"):
        return False
    base = cleaned.rsplit("/", 1)[-1].lower()
    return (
        base.startswith("test_")
        or base.endswith("_test.py")
        or base == "conftest.py"
        or ("/tests/" in cleaned)
        or cleaned.startswith("tests/")
    )


def _edited_test_token(raw_path, base_cwd):
    if not _is_str(raw_path):
        return None
    cleaned = _strip_dot_slash(raw_path)
    if not cleaned or not _looks_like_test_path(cleaned):
        return None
    full_p = _norm_cwd_path(cleaned, base_cwd)
    f_sha = _sha_hex(full_p, 24)
    ancs = [_sha_hex(os.path.basename(full_p), 12)]
    cur_d = os.path.dirname(full_p)
    for _ in range(16):
        if not cur_d or cur_d == "/":
            break
        d_sha = _sha_hex(cur_d, 12)
        if d_sha not in ancs:
            ancs.append(d_sha)
        nxt_d = os.path.dirname(cur_d)
        if nxt_d == cur_d:
            break
        cur_d = nxt_d
    return f"{f_sha}:{','.join(ancs)}"


def _patch_test_toks(raw_args, base_cwd):
    patch_txt = ""
    if _is_str(raw_args):
        s_arg = raw_args.strip()
        if s_arg.startswith("{"):
            try:
                dec_arg = json.loads(s_arg)
            except ValueError:
                dec_arg = None
            if _is_map(dec_arg):
                patch_txt = str(
                    dec_arg.get("command") or dec_arg.get("patch") or dec_arg.get("input") or ""
                )
            else:
                patch_txt = raw_args
        else:
            patch_txt = raw_args
    elif _is_map(raw_args):
        patch_txt = str(
            raw_args.get("command") or raw_args.get("patch") or raw_args.get("input") or ""
        )
    if not patch_txt or "*** " not in patch_txt:
        return []
    out_toks = []
    for m_ap in _APPLY_PATCH_FILE_RE.finditer(patch_txt[:MAX_HEREDOC_INPUT_CHARS]):
        tok_ap = _edited_test_token(m_ap.group(1), base_cwd)
        if tok_ap:
            _push_unique(out_toks, tok_ap, 64)
    return out_toks


def _parse_maxfail_arg(raw_val):
    cleaned = raw_val.strip().strip("'\"")
    try:
        n_val = int(cleaned)
    except ValueError:
        return (False, True)
    return (n_val > 0, False)


def _codex_apply_patch_text_succeeded(txt):
    lines = [line.strip() for line in txt.strip().splitlines() if line.strip()]
    if not lines:
        return False
    first_line_lower = lines[0].lower()
    if first_line_lower == "success" or first_line_lower.startswith(
        ("success.", "success:", "updated the following files")
    ):
        return True
    lowered = "\n".join(lines).lower()
    if first_line_lower.startswith(
        (
            "error",
            "fail",
            "fatal",
            "denied",
            "refused",
            "declined",
            "aborted",
            "rejected",
            "cancelled",
            "canceled",
        )
    ):
        return False
    scrubbed = _PATCH_PATH_TOKEN_RE.sub(" ", lowered)
    bad_markers = (
        "verification failed",
        "patch failed",
        "failed to",
        "error:",
        "rejected",
        "permission denied",
        "no such file",
        "invalid patch",
        "corrupt patch",
        "cannot ",
        "traceback (most recent call last)",
        "aborted",
        "declined",
    )
    if any((marker in scrubbed for marker in bad_markers)):
        return False
    return True


def _patch_out_ok(raw_ap_out):
    if raw_ap_out is None or _is_bool(raw_ap_out):
        return False
    obj = raw_ap_out
    if _is_str(raw_ap_out):
        s_trim = raw_ap_out.strip()
        if not s_trim:
            return False
        if s_trim.startswith("{") and s_trim.endswith("}"):
            try:
                obj = json.loads(s_trim)
            except ValueError:
                return False
    if _is_map(obj):
        if obj.get("isError") is True or obj.get("is_error") is True or obj.get("success") is False:
            return False
        if obj.get("error") not in (None, "", False):
            return False
        st_v = obj.get("status")
        if _is_str(st_v) and st_v.strip().lower() in (
            "failed",
            "error",
            "declined",
            "cancelled",
            "canceled",
            "aborted",
        ):
            return False
        meta_v = obj.get("metadata")
        for src_d in (obj, meta_v if _is_map(meta_v) else {}):
            for ck in ("exit_code", "returncode", "exitCode", "code"):
                cv = src_d.get(ck)
                if cv is not None:
                    if _is_bool(cv) or not (
                        _is_int(cv)
                        and cv == 0
                        or (
                            _is_str(cv)
                            and cv.strip().lstrip("+-").isdigit()
                            and (int(cv.strip()) == 0)
                        )
                    ):
                        return False
        inner_out = obj.get("output") if obj.get("output") is not None else obj.get("content")
        if _is_str(inner_out):
            return _codex_apply_patch_text_succeeded(inner_out)
        if _is_list(inner_out):
            if any(
                (
                    _is_map(it) and (it.get("isError") is True or it.get("is_error") is True)
                    for it in inner_out
                )
            ):
                return False
            txts = [str(it.get("text") or "") for it in inner_out if _is_map(it)]
            return (
                _codex_apply_patch_text_succeeded("\n".join(txts))
                if txts
                else bool(obj.get("success") is True)
            )
        return bool(
            obj.get("success") is True or (_is_map(meta_v) and meta_v.get("exit_code") == 0)
        )
    if _is_str(obj):
        return _codex_apply_patch_text_succeeded(obj)
    return False


def _is_file_excluded_by_pytest_ignores(raw_file, eff_cwd, ignores, ignore_globs):
    tf = _strip_dot_slash(raw_file.split("::", 1)[0])
    if not tf:
        return False
    norm_f = _norm_cwd_path(tf, eff_cwd)
    base_f = os.path.basename(norm_f)
    for ig in ignores:
        ig_c = _strip_dot_slash(str(ig or ""))
        if not ig_c:
            continue
        norm_ig = _norm_cwd_path(ig_c, eff_cwd)
        if (
            norm_f == norm_ig
            or norm_f.startswith(norm_ig.rstrip("/") + "/")
            or (
                not eff_cwd and (not ig_c.startswith("/")) and (base_f == os.path.basename(norm_ig))
            )
        ):
            return True
    for pat in ignore_globs:
        pat_c = _clean_str(pat).strip("'\"")
        if pat_c and (
            fnmatch.fnmatch(base_f, pat_c)
            or fnmatch.fnmatch(norm_f, pat_c)
            or fnmatch.fnmatch(tf, pat_c)
        ):
            return True
    return False


def _build_test_match_shas(
    raw_files,
    raw_dirs,
    has_extra_pos,
    eff_cwd,
    *,
    ignores=None,
    ignore_globs=None,
    collection_filtered=False,
):
    has_pos = bool(raw_files or raw_dirs or has_extra_pos)
    ig_list = list(ignores or [])
    igl_list = list(ignore_globs or [])
    f_shas = set()
    b_shas = set()
    d_shas = set()
    for rf in raw_files:
        if (
            not _is_str(rf)
            or not rf
            or (
                (ig_list or igl_list)
                and _is_file_excluded_by_pytest_ignores(rf, eff_cwd, ig_list, igl_list)
            )
        ):
            continue
        tf = _strip_dot_slash(rf.split("::", 1)[0])
        if not tf:
            continue
        full_f = _norm_cwd_path(tf, eff_cwd)
        f_shas.add(_sha_hex(full_f, 24))
        if not eff_cwd and (not tf.startswith("/")):
            b_shas.add(_sha_hex(os.path.basename(full_f), 12))
    if not collection_filtered:
        for rd in raw_dirs:
            if not _is_str(rd) or not rd:
                continue
            td = _strip_dot_slash(rd)
            if td in ("", "."):
                if eff_cwd:
                    d_shas.add(_sha_hex(os.path.normpath(eff_cwd), 12))
            elif td.startswith("/") or eff_cwd:
                d_shas.add(_sha_hex(_norm_cwd_path(td, eff_cwd), 12))
        if not has_pos and eff_cwd:
            d_shas.add(_sha_hex(os.path.normpath(eff_cwd), 12))
    return (sorted(f_shas)[:32], sorted(b_shas)[:32], sorted(d_shas)[:32], has_pos)


def _failed_out_shas(
    output, effective_cwd, *, rootdir=None, explicit_targets=None, known_dirty_file_shas=None
):
    if not _is_str(output) or not output.strip():
        return (set(), set())
    clean_text = _ANSI_ESCAPE_RE.sub("", output[:65536])
    observed_file_shas = set()
    observed_base_shas = set()
    clean_explicit = []
    explicit_abs_shas = set()
    for raw_t in explicit_targets or []:
        if _is_str(raw_t) and raw_t.strip():
            rel_t = _strip_dot_slash(raw_t.split("::", 1)[0])
            if rel_t:
                clean_explicit.append(rel_t)
                explicit_abs_shas.add(_sha_hex(_norm_cwd_path(rel_t, effective_cwd), 24))
    rel_rootdir = ""
    if rootdir and effective_cwd and (rootdir != effective_cwd):
        try:
            cand_rel_rd = os.path.relpath(rootdir, effective_cwd).replace("\\", "/")
            if cand_rel_rd not in (".", "") and (not cand_rel_rd.startswith("../")):
                rel_rootdir = cand_rel_rd.rstrip("/")
        except ValueError:
            rel_rootdir = ""
    matched_line_starts = set()
    for match in _PYTEST_FAILED_NODE_RE.finditer(clean_text):
        progress_chars = match.group(4) or match.group(6)
        if progress_chars is not None and ("F" not in progress_chars and "E" not in progress_chars):
            continue
        matched_line_starts.add(clean_text.rfind("\n", 0, match.start()) + 1)
        raw_test_path = _strip_dot_slash(
            match.group(1) or match.group(2) or match.group(3) or match.group(5) or ""
        )
        if not raw_test_path or not _looks_like_test_path(raw_test_path):
            observed_file_shas.add("__non_test_failure__")
            continue
        if raw_test_path.startswith("/"):
            normalized_path = os.path.normpath(raw_test_path)
        else:
            chosen_rel = raw_test_path
            if clean_explicit and raw_test_path not in clean_explicit:
                suffix_hits = {et for et in clean_explicit if et.endswith("/" + raw_test_path)}
                if len(suffix_hits) == 1:
                    chosen_rel = next(iter(suffix_hits))
            normalized_path = _norm_cwd_path(chosen_rel, effective_cwd or rootdir)
            sha_primary = _sha_hex(normalized_path, 24)
            if (
                rootdir
                and effective_cwd
                and (rootdir != effective_cwd)
                and (not (rel_rootdir and raw_test_path.startswith(rel_rootdir + "/")))
            ):
                cand_root_path = os.path.normpath(f"{rootdir}/{raw_test_path}")
                sha_root = _sha_hex(cand_root_path, 24)
                ref_set = set(explicit_abs_shas or ()) | set(known_dirty_file_shas or ())
                if ref_set and sha_primary not in ref_set and (sha_root in ref_set):
                    normalized_path = cand_root_path
        observed_file_shas.add(_sha_hex(normalized_path, 24))
        if not (effective_cwd or rootdir) and (not raw_test_path.startswith("/")):
            observed_base_shas.add(_sha_hex(os.path.basename(normalized_path), 12))
    for any_m in _PYTEST_ANY_FAIL_LINE_RE.finditer(clean_text):
        if clean_text.rfind("\n", 0, any_m.start()) + 1 not in matched_line_starts:
            observed_file_shas.add("__unparsed_failure__")
    return (observed_file_shas, observed_base_shas)


def _add_dirty_ed(dirty_list, ts_map, tok, ts):
    was_in = tok in dirty_list
    _push_unique(dirty_list, tok, 64)
    if _is_number(ts):
        ts_val = float(ts)
        prev_pair = ts_map.get(tok) if was_in else None
        ts_map[tok] = (
            [min(prev_pair[0], ts_val), max(prev_pair[1], ts_val)]
            if prev_pair
            else [ts_val, ts_val]
        )
    elif not was_in:
        ts_map.pop(tok, None)
    for key_rm in list(ts_map):
        if key_rm not in dirty_list:
            ts_map.pop(key_rm, None)


def _consume_matching_dirty_tests(
    dirty_tokens,
    cmd_meta,
    cmd_cwd,
    *,
    outcome_emit=None,
    output=None,
    cmd_start_ts=None,
    edit_ts_map=None,
):
    if (
        not dirty_tokens
        or not cmd_meta.get("has_test_cmd")
        or cmd_meta.get("ambiguous_shell")
        or cmd_meta.get("non_executing_flag")
    ):
        return False
    if _is_number(cmd_start_ts) and edit_ts_map:
        start_ts_val = float(cmd_start_ts)
        if any((t in edit_ts_map and edit_ts_map[t][1] > start_ts_val for t in dirty_tokens)):
            eligible_tokens = [
                t
                for t in dirty_tokens
                if not (t in edit_ts_map and edit_ts_map[t][0] > start_ts_val)
            ]
            orig_eligible = list(eligible_tokens)
            consumed_ok = _consume_matching_dirty_tests(
                eligible_tokens, cmd_meta, cmd_cwd, outcome_emit=outcome_emit, output=output
            )
            if len(eligible_tokens) != len(orig_eligible):
                consumed_set = set(orig_eligible) - set(eligible_tokens)
                reedited_set = {
                    t for t in consumed_set if t in edit_ts_map and edit_ts_map[t][1] > start_ts_val
                }
                for tok_re in reedited_set:
                    edit_ts_map[tok_re] = [edit_ts_map[tok_re][1], edit_ts_map[tok_re][1]]
                keep_set = (
                    set(eligible_tokens)
                    | reedited_set
                    | {
                        t
                        for t in dirty_tokens
                        if t in edit_ts_map and edit_ts_map[t][0] > start_ts_val
                    }
                )
                dirty_tokens[:] = [t for t in dirty_tokens if t in keep_set]
                for key_rm in list(edit_ts_map):
                    if key_rm not in dirty_tokens:
                        edit_ts_map.pop(key_rm, None)
            return consumed_ok
    if outcome_emit == "test_passed" and cmd_meta.get("file_subset_filtered"):
        return False
    effective_cwd = _get_str(cmd_meta, "effective_cwd") or cmd_cwd
    raw_rootdir = _get_str(cmd_meta, "rootdir")
    resolved_rootdir = (
        os.path.normpath(
            raw_rootdir if raw_rootdir.startswith("/") else f"{effective_cwd}/{raw_rootdir}"
        )
        if raw_rootdir and (raw_rootdir.startswith("/") or effective_cwd)
        else None
    )
    if outcome_emit == "test_failed":
        has_overflow_hdr = _is_str(output) and "__UNITARES_OUTPUT_PREFIX_OVERFLOW__" in output
        pre_dirty_f_shas = {
            tok.split(":", 1)[0] for tok in dirty_tokens if _is_str(tok) and ":" in tok
        }
        observed_file_shas, observed_base_shas = _failed_out_shas(
            output,
            effective_cwd,
            rootdir=resolved_rootdir,
            explicit_targets=cmd_meta.get("targets"),
            known_dirty_file_shas=pre_dirty_f_shas,
        )
        if has_overflow_hdr or observed_file_shas or observed_base_shas:
            dirty_file_shas = set()
            dirty_base_shas = set()
            remaining_tokens = []
            matched_observed = False
            for tok in dirty_tokens:
                if not _is_str(tok) or ":" not in tok:
                    continue
                file_sha, ancestor_part = tok.split(":", 1)
                ancestor_shas = ancestor_part.split(",") if ancestor_part else []
                dirty_file_shas.add(file_sha)
                if ancestor_shas:
                    dirty_base_shas.add(ancestor_shas[0])
                if (
                    observed_file_shas
                    and file_sha in observed_file_shas
                    or (
                        observed_base_shas
                        and ancestor_shas
                        and (ancestor_shas[0] in observed_base_shas)
                    )
                ):
                    matched_observed = True
                else:
                    remaining_tokens.append(tok)
            if matched_observed:
                dirty_tokens[:] = remaining_tokens
                if edit_ts_map:
                    for key_rm in list(edit_ts_map):
                        if key_rm not in dirty_tokens:
                            edit_ts_map.pop(key_rm, None)
            if has_overflow_hdr:
                return False
            all_failures_dirty = bool(
                matched_observed
                and (
                    observed_file_shas <= dirty_file_shas
                    if not observed_base_shas
                    else observed_file_shas <= dirty_file_shas
                    or observed_base_shas <= dirty_base_shas
                )
            )
            return all_failures_dirty
    if "has_pos_filter" in cmd_meta:
        cand_f_shas = {str(x) for x in cmd_meta.get("match_file_shas") or [] if _is_str(x) and x}
        cand_b_shas = {str(x) for x in cmd_meta.get("match_base_shas") or [] if _is_str(x) and x}
        cand_d_shas = {str(x) for x in cmd_meta.get("match_dir_shas") or [] if _is_str(x) and x}
    else:
        f_l, b_l, d_l, _ = _build_test_match_shas(
            [str(t).split("::", 1)[0] for t in cmd_meta.get("targets") or [] if _is_str(t)],
            [],
            False,
            effective_cwd,
        )
        cand_f_shas, cand_b_shas, cand_d_shas = (set(f_l), set(b_l), set(d_l))
    if (
        outcome_emit == "test_failed"
        and cmd_meta.get("early_abort")
        and (not (cand_f_shas or cand_b_shas))
    ):
        cand_d_shas = set()
    if not (cand_f_shas or cand_b_shas or cand_d_shas):
        return False
    kept = []
    matched = False
    for tok in dirty_tokens:
        if not _is_str(tok) or ":" not in tok:
            continue
        f_s, anc_s = tok.split(":", 1)
        anc_parts = anc_s.split(",") if anc_s else []
        if (
            cand_f_shas
            and f_s in cand_f_shas
            or (cand_b_shas and anc_parts and (anc_parts[0] in cand_b_shas))
            or (cand_d_shas and any((d_s in anc_parts[1:] for d_s in cand_d_shas)))
        ):
            matched = True
        else:
            kept.append(tok)
    if matched:
        dirty_tokens[:] = kept
        if edit_ts_map:
            for key_rm in list(edit_ts_map):
                if key_rm not in dirty_tokens:
                    edit_ts_map.pop(key_rm, None)
    return matched


def _strip_agy_ts(text):
    return _AGY_STEP_META_PREFIX_RE.sub("", text, count=1)


_TRUSTED_SYSTEM_BIN_DIRS = frozenset(
    {"/usr/bin", "/bin", "/usr/local/bin", "/opt/homebrew/bin", "/opt/local/bin"}
)
_UNTRUSTED_TMP_ROOTS = (
    "/tmp",
    "/private/tmp",
    "/var/tmp",
    "/private/var/tmp",
    "/var/folders",
    "/private/var/folders",
)
_UNTRUSTED_TMP_PREFIXES = (
    "/tmp/",
    "/private/tmp/",
    "/var/tmp/",
    "/private/var/tmp/",
    "/var/folders/",
    "/private/var/folders/",
)


def _untrusted_tmp(path_str):
    if not path_str:
        return False
    norm = _norm_host_path(path_str)
    low = norm.replace("\\", "/").lower()
    if _WIN_ABS_RE.match(low) and (
        low[2:] in {"/temp", "/tmp", "/windows/temp"}
        or low[2:].startswith(("/temp/", "/tmp/", "/windows/temp/"))
        or "/appdata/local/temp/" in low + "/"
        or ("/local settings/temp/" in low + "/")
    ):
        return True
    return norm in _UNTRUSTED_TMP_ROOTS or norm.startswith(_UNTRUSTED_TMP_PREFIXES)


def _arg_resolves_to_untrusted_tmp(raw_path, effective_cwd):
    cleaned = raw_path.strip().strip("'\"")
    if not cleaned:
        return False
    file_part = cleaned.split("::", 1)[0].split("[", 1)[0]
    if not file_part:
        return False
    if file_part.startswith("~"):
        file_part = os.path.expanduser(file_part)
    if _untrusted_tmp(file_part):
        return True
    if _is_abs_path(file_part):
        if _WIN_ABS_RE.match(file_part) and os.sep == "/":
            return False
        try:
            return _untrusted_tmp(os.path.realpath(file_part))
        except OSError:
            return False
    if effective_cwd:
        joined = _norm_cwd_path(file_part, effective_cwd)
        if _untrusted_tmp(joined):
            return True
        try:
            if os.path.lexists(joined) and _untrusted_tmp(os.path.realpath(joined)):
                return True
        except OSError:
            pass
    return False


def _trusted_runner(head, base, *, effective_cwd=None, cwd_unknown=False):
    if not head:
        return False
    if cwd_unknown or _untrusted_tmp(effective_cwd):
        return False
    head_sl = head.replace("\\", "/")
    if "/" not in head_sl:
        return base != "test-cache.sh"
    if head_sl.startswith("~") or ".." in Path(head_sl).parts:
        return False
    norm = _norm_host_path(head)
    if _untrusted_tmp(norm):
        return False
    raw_base = head_sl.rsplit("/", 1)[-1]
    win_bases = {base, f"{base}.exe"}
    if not _is_abs_path(head):
        if cwd_unknown or _untrusted_tmp(effective_cwd):
            return False
        if base == "test-cache.sh":
            clean = head_sl[2:] if head_sl.startswith("./") else head_sl
            return clean == "scripts/dev/test-cache.sh"
        rel_sl = head_sl[2:] if head_sl.startswith("./") else head_sl
        return (
            tuple(rel_sl.split("/"))
            in {
                (".venv", "bin", base),
                ("venv", "bin", base),
                *((".venv", "Scripts", wb) for wb in win_bases),
                *(("venv", "Scripts", wb) for wb in win_bases),
            }
            and raw_base in win_bases
        )
    if base == "test-cache.sh":
        if cwd_unknown or not effective_cwd or _untrusted_tmp(effective_cwd):
            return False
        return (
            norm.replace("\\", "/")
            == f"{_norm_host_path(effective_cwd).replace(chr(92), '/').rstrip('/')}/scripts/dev/test-cache.sh"
        )
    if os.path.dirname(norm) in _TRUSTED_SYSTEM_BIN_DIRS and os.path.basename(norm) == base:
        return True
    parts = Path(norm).parts
    if (
        len(parts) == 8
        and parts[:5] == ("/", "Library", "Frameworks", "Python.framework", "Versions")
        and (parts[6] == "bin")
        and (parts[7] == base)
    ):
        return True
    if (
        len(parts) == 6
        and parts[:3] == ("/", "nix", "store")
        and (parts[4] == "bin")
        and (parts[5] == base)
    ):
        return True
    if effective_cwd and (not cwd_unknown) and (not _untrusted_tmp(effective_cwd)):
        nc = _norm_host_path(effective_cwd).replace("\\", "/").rstrip("/")
        ns = norm.replace("\\", "/")
        if ns in {
            f"{nc}/.venv/bin/{base}",
            f"{nc}/venv/bin/{base}",
            *(f"{nc}/.venv/Scripts/{wb}" for wb in win_bases),
            *(f"{nc}/venv/Scripts/{wb}" for wb in win_bases),
        }:
            return True
    return False


def _relativize_display_target(target, effective_cwd):
    if not _is_abs_path(target):
        return target
    file_part, sep, node_part = target.partition("::")
    norm_fp = _norm_host_path(file_part).replace("\\", "/")
    if effective_cwd:
        norm_cwd = _norm_host_path(effective_cwd).replace("\\", "/").rstrip("/")
        if (
            norm_fp.lower().startswith(norm_cwd.lower() + "/")
            if _WIN_ABS_RE.match(norm_fp)
            else norm_fp.startswith(norm_cwd + "/")
        ):
            rel_fp = (
                norm_fp[len(norm_cwd) + 1 :]
                if _WIN_ABS_RE.match(norm_fp)
                else os.path.relpath(norm_fp, norm_cwd)
            )
            if rel_fp and ".." not in Path(rel_fp).parts and (not _is_abs_path(rel_fp)):
                return f"{rel_fp}{sep}{node_part}"
    if "/tests/" in norm_fp:
        rel_fp = "tests/" + norm_fp.split("/tests/", 1)[1]
        if ".." not in Path(rel_fp).parts:
            return f"{rel_fp}{sep}{node_part}"
    return None


def _extract_pytest_output_dest(flag, val):
    cleaned = val.strip().strip("'\"")
    if not cleaned:
        return ""
    if flag == "--cov-report":
        return cleaned.partition(":")[2].strip() if ":" in cleaned else ""
    if flag in ("-o", "--override-ini"):
        ini_k, has_ini_eq, ini_v = cleaned.partition("=")
        if not has_ini_eq:
            return ""
        clean_k = ini_k.strip().lower()
        clean_v = ini_v.strip().strip("'\"")
        if not clean_v:
            return ""
        if clean_k in _PYTEST_READONLY_INI_KEYS:
            return ""
        if clean_k in _PYTEST_OUTPUT_INI_KEYS or _looks_like_test_path(clean_v):
            return clean_v
        return ""
    return cleaned


def _fold_match_out(dst, src, *, overwrite_rootdir=True):
    if dst is None or not src:
        return
    for lk in ("files", "dirs", "ignores", "ignore_globs"):
        if src.get(lk):
            dst.setdefault(lk, []).extend(src[lk])
    for fk in ("collection_filtered", "file_subset_filtered", "early_abort", "extra_pos"):
        if src.get(fk):
            dst[fk] = True
    if src.get("rootdir") and (overwrite_rootdir or "rootdir" not in dst):
        dst["rootdir"] = src["rootdir"]


def _normalize_runner_context(raw_exec, effective_cwd):
    cleaned = raw_exec.strip()
    if "/" not in cleaned:
        return cleaned
    norm = os.path.normpath(cleaned)
    if norm.startswith("/") and effective_cwd:
        norm_cwd = os.path.normpath(effective_cwd)
        if norm.startswith(norm_cwd.rstrip("/") + "/"):
            return os.path.relpath(norm, norm_cwd)
    return norm


def _parse_r_args(
    raw_args,
    *,
    effective_cwd=None,
    require_cwd_for_scope=False,
    env_selectors=None,
    scope_ambiguous=False,
    runner_context="",
    is_test_cache=False,
    _addopts_depth=0,
    match_out=None,
):
    args = list(raw_args)
    targets = []
    raw_m_files = []
    target_scopes = []
    dir_args = []
    extra_pos_digests = []
    norm_env_selectors = sorted(env_selectors or [])
    bool_selectors = set()
    ordered_value_selectors = []
    output_paths = set()
    ign_paths = []
    ignore_globs = []
    rootdir_val = None
    collection_filtered = False
    file_subset_filtered = False
    early_abort = False
    has_non_exec = False
    has_unk_flag = any((t.startswith("@") for t in args))
    consumed_wrapper_ddash = False
    after_double_dash = False

    def _record_value_option(opt_name, opt_val):
        nonlocal \
            collection_filtered, \
            file_subset_filtered, \
            early_abort, \
            has_non_exec, \
            has_unk_flag, \
            rootdir_val
        if "$" in opt_val and (
            opt_name in _PYTEST_OUTPUT_PATH_FLAGS
            or opt_name in {"-p", "--import-mode", "-o", "--override-ini"}
        ):
            has_unk_flag = True
        if opt_name in {
            "-c",
            "--rootdir",
            "--confcutdir",
            "--cov-config",
        } and _arg_resolves_to_untrusted_tmp(opt_val, effective_cwd):
            has_unk_flag = True
        if opt_name in ("-o", "--override-ini"):
            if "=" not in opt_val:
                has_unk_flag = True
            else:
                ao_k, _, ao_v = opt_val.strip().strip("'\"").partition("=")
                ao_kl = ao_k.strip().lower()
                if ao_kl in _COLLECTION_INI_KEYS:
                    collection_filtered = True
                    file_subset_filtered = True
                if ao_kl == "addopts":
                    ao_ne, ao_bad = _inspect_pytest_addopts(
                        ao_v,
                        effective_cwd=effective_cwd,
                        _depth=_addopts_depth + 1,
                        match_out=match_out,
                    )
                    has_non_exec = has_non_exec or ao_ne
                    has_unk_flag = has_unk_flag or ao_bad
                elif ao_kl == "testpaths" and any(
                    (
                        _arg_resolves_to_untrusted_tmp(tp, effective_cwd)
                        for tp in re.split("[\\s,]+", ao_v)
                        if tp
                    )
                ):
                    has_unk_flag = True
        if opt_name == "--rootdir":
            rootdir_val = opt_val.strip().strip("'\"")
        if opt_name == "--ignore":
            ign_paths.append(opt_val)
        elif opt_name == "--ignore-glob":
            ignore_globs.append(opt_val)
        if opt_name in _COLLECTION_FILTER_VALUE_FLAGS:
            collection_filtered = True
        if opt_name in _FILE_SUBSET_VALUE_FLAGS:
            file_subset_filtered = True
        if opt_name == "--maxfail":
            mf_ea, mf_bad = _parse_maxfail_arg(opt_val)
            early_abort = early_abort or mf_ea
            has_unk_flag = has_unk_flag or mf_bad
        if opt_name in _PYTEST_OUTPUT_PATH_FLAGS:
            dest = _extract_pytest_output_dest(opt_name, opt_val)
            if dest:
                output_paths.add(dest)
        if opt_name in _SELECTION_VALUE_FLAGS:
            norm_opt = "-n" if opt_name == "--numprocesses" else opt_name
            ordered_value_selectors.append(f"{norm_opt}={opt_val}")
            return True
        return False

    idx = 0
    n = len(args)
    while idx < n:
        tok = args[idx]
        if not after_double_dash and tok == "--":
            if is_test_cache and (not consumed_wrapper_ddash):
                consumed_wrapper_ddash = True
            else:
                after_double_dash = True
            idx += 1
            continue
        if not after_double_dash and tok.startswith("-"):
            flag_name, has_eq, eq_val = tok.partition("=")
            if flag_name in _NON_EXECUTING_PYTEST_FLAGS:
                has_non_exec = True
            if has_eq:
                if "$" in flag_name:
                    has_unk_flag = True
                if not _record_value_option(flag_name, eq_val):
                    if (
                        flag_name in _PYTEST_BOOL_FLAGS
                        or flag_name in _NON_EXECUTING_PYTEST_FLAGS
                        or flag_name not in _KNOWN_VALUE_PYTEST_FLAGS
                    ):
                        has_unk_flag = True
                idx += 1
                continue
            if "$" in tok:
                has_unk_flag = True
                idx += 1
                continue
            if tok in _NON_EXECUTING_PYTEST_FLAGS:
                has_non_exec = True
                idx += 1
                continue
            if tok in _PYTEST_BOOL_FLAGS:
                if tok in _SELECTION_BOOL_FLAGS:
                    bool_selectors.add("-x" if tok == "--exitfirst" else tok)
                if tok in _COLLECTION_FILTER_BOOL_FLAGS:
                    collection_filtered = True
                if tok in _FILE_SUBSET_BOOL_FLAGS:
                    file_subset_filtered = True
                if tok in ("-x", "--exitfirst"):
                    early_abort = True
                idx += 1
                continue
            if _SHORT_BOOL_CLUSTER_RE.match(tok):
                if "x" in tok[1:]:
                    bool_selectors.add("-x")
                    early_abort = True
                idx += 1
                continue
            if _SHORT_REPORT_CLUSTER_RE.match(tok):
                idx += 1
                continue
            if _SHORT_XDIST_CLUSTER_RE.match(tok):
                ordered_value_selectors.append(f"-n={tok[2:]}")
                idx += 1
                continue
            if tok.startswith("-W") and len(tok) > 2:
                ordered_value_selectors.append(f"-W={tok[2:]}")
                idx += 1
                continue
            if tok.startswith("-p") and len(tok) > 2:
                ordered_value_selectors.append(f"-p={tok[2:]}")
                idx += 1
                continue
            if tok in _KNOWN_VALUE_PYTEST_FLAGS:
                if idx + 1 < n and (not args[idx + 1].startswith("-")):
                    _record_value_option(tok, args[idx + 1])
                    idx += 2
                    continue
                if tok != "--cov":
                    has_unk_flag = True
                idx += 1
                continue
            has_unk_flag = True
            idx += 1
            continue
        if tok.startswith("-") or "$" in tok or _arg_resolves_to_untrusted_tmp(tok, effective_cwd):
            has_unk_flag = True
            idx += 1
            continue
        tok_sl = tok.replace("\\", "/") if _WIN_ABS_RE.match(tok) or "\\" in tok else tok
        tok_rel = tok_sl[2:] if _WIN_ABS_RE.match(tok_sl) else tok_sl
        match = _CLEAN_TARGET_RE.match(tok_rel)
        matched_target = False
        if match:
            target = tok_sl[:2] + match.group(1) if _WIN_ABS_RE.match(tok_sl) else match.group(1)
            param_suffix = match.group(2) or ""
            file_part = target.split("::", 1)[0]
            if (
                len(target) <= 200
                and ".." not in Path(file_part.replace("\\", "/")).parts
                and _looks_like_test_path(file_part.replace("\\", "/"))
            ):
                disp_target = _relativize_display_target(target, effective_cwd)
                if disp_target is not None:
                    targets.append(disp_target)
                raw_m_files.append(
                    _norm_host_path(file_part)
                    if _is_abs_path(target)
                    else file_part.replace("\\", "/")
                )
                if "::" in target or param_suffix:
                    file_subset_filtered = True
                norm_scope_target = (
                    _norm_host_path(file_part)
                    + ("::" + target.split("::", 1)[1] if "::" in target else "")
                    if _is_abs_path(target)
                    else target.replace("\\", "/")
                )
                target_scopes.append((norm_scope_target, param_suffix))
                matched_target = True
        if not matched_target:
            if (
                _SAFE_DIR_ARG_RE.match(tok)
                and (not tok.endswith(".py"))
                and (".." not in Path(tok).parts)
            ):
                dir_args.append(os.path.normpath(tok))
            else:
                extra_pos_digests.append(_sha_hex(tok, 16))
        idx += 1
    if has_unk_flag:
        if match_out is not None:
            match_out["bad_test"] = True
        return ([], [], has_non_exec, True, output_paths)
    _fold_match_out(
        match_out,
        {
            "files": raw_m_files,
            "dirs": dir_args,
            "ignores": ign_paths,
            "ignore_globs": ignore_globs,
            "collection_filtered": collection_filtered,
            "file_subset_filtered": file_subset_filtered,
            "early_abort": early_abort,
            "rootdir": rootdir_val,
            "extra_pos": bool(extra_pos_digests),
        },
    )
    dedup_targets = sorted(set(targets))[:32]
    if scope_ambiguous or (require_cwd_for_scope and (not effective_cwd)):
        return (dedup_targets, [], has_non_exec, False, output_paths)
    cwd_tag = os.path.normpath(effective_cwd) if effective_cwd else "<default_cwd>"
    norm_targets = [f"{t}{p}" for t, p in sorted(set(target_scopes))]
    norm_dirs = sorted(set(dir_args))
    composite_material = json.dumps(
        {
            "bool_selectors": sorted(bool_selectors),
            "cli_selectors": ordered_value_selectors,
            "cwd": cwd_tag,
            "dirs": norm_dirs,
            "env_selectors": norm_env_selectors,
            "extra_pos": sorted(set(extra_pos_digests)),
            "runner_ctx": runner_context or "pytest",
            "targets": norm_targets,
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return (
        dedup_targets,
        [f"scope:{_sha_hex(composite_material, 24)}"],
        has_non_exec,
        False,
        output_paths,
    )


def _inspect_pytest_addopts(raw_addopts, *, effective_cwd=None, _depth=0, match_out=None):
    if _depth > 2:
        return (False, True)
    if raw_addopts is None or not raw_addopts.strip():
        return (False, False)
    if len(raw_addopts) > MAX_COMMAND_SCAN_CHARS:
        return (False, True)
    clauses, ops, redirs, cmd_subst, _var_exp = _split_clauses(raw_addopts)
    if ops or redirs or cmd_subst or (len(clauses) > 1):
        return (False, True)
    if not clauses:
        return (False, False)
    _tgs, _sks, non_exec, unknown_flag, out_paths = _parse_r_args(
        clauses[0], effective_cwd=effective_cwd, _addopts_depth=_depth, match_out=match_out
    )
    return (non_exec, bool(unknown_flag or out_paths))


def _parse_python_interpreter_invocation(
    tokens,
    pos,
    *,
    py_trusted,
    untrusted_env,
    eff_cwd,
    eff_req_cwd,
    env_selectors,
    scope_ambiguous,
    match_out=None,
):
    py_head_norm = _normalize_runner_context(tokens[pos], eff_cwd)
    py_cli_opts = []

    def _ret_py_other(wr_s=None):
        return ({"other"}, None, 0, [], [], False, untrusted_env, wr_s or set())

    idx = pos + 1
    n = len(tokens)
    while idx < n:
        tok = tokens[idx]
        if tok in {"-", "--"} or not tok.startswith("-"):
            return _ret_py_other()
        if tok.startswith("--"):
            if tok in {"--version", "--help", "--help-env", "--help-xoptions", "--help-all"}:
                return _ret_py_other()
            if tok.startswith("--check-hash-based-pycs="):
                py_cli_opts.append(tok)
                idx += 1
                continue
            if tok == "--check-hash-based-pycs":
                if idx + 1 >= n:
                    return _ret_py_other()
                py_cli_opts.append(f"{tok}={tokens[idx + 1]}")
                idx += 2
                continue
            return _ret_py_other()
        cluster = tok[1:]
        c_pos = 0
        advance_idx = 1
        while c_pos < len(cluster):
            ch = cluster[c_pos]
            if ch in "bBdEiIOqsSuv":
                py_cli_opts.append(f"-{ch}")
                c_pos += 1
                continue
            if ch in "Vh?":
                return _ret_py_other()
            if ch in "WX":
                rest_in_tok = cluster[c_pos + 1 :]
                if not rest_in_tok:
                    if idx + 1 >= n:
                        return _ret_py_other()
                    py_cli_opts.append(f"-{ch}={tokens[idx + 1]}")
                    advance_idx = 2
                else:
                    py_cli_opts.append(f"-{ch}={rest_in_tok}")
                break
            if ch == "c":
                rest_in_tok = cluster[c_pos + 1 :]
                code = rest_in_tok if rest_in_tok else tokens[idx + 1] if idx + 1 < n else ""
                return _ret_py_other(
                    set(_extract_py_written_paths(code)) if _WRITE_CALL.search(code) else set()
                )
            if ch == "m":
                rest_in_tok = cluster[c_pos + 1 :]
                if rest_in_tok:
                    mod_name = rest_in_tok
                    pytest_args = tokens[idx + 1 :]
                elif idx + 1 < n:
                    mod_name = tokens[idx + 1]
                    pytest_args = tokens[idx + 2 :]
                else:
                    return _ret_py_other()
                if mod_name not in {"pytest", "py.test"}:
                    return _ret_py_other()
                if not py_trusted or not eff_cwd or _untrusted_tmp(eff_cwd):
                    return ({"test"}, mod_name, 1, [], [], False, True, set())
                py_runner_ctx = f"py:{py_head_norm}:{' '.join(py_cli_opts)}:{mod_name}"
                tgs, sks, non_exec, unk_flag, out_paths = _parse_r_args(
                    pytest_args,
                    effective_cwd=eff_cwd,
                    require_cwd_for_scope=eff_req_cwd,
                    env_selectors=env_selectors,
                    scope_ambiguous=scope_ambiguous,
                    runner_context=py_runner_ctx,
                    match_out=match_out,
                )
                is_bad = bool(untrusted_env or unk_flag)
                return (
                    {"test"},
                    mod_name,
                    1,
                    [] if unk_flag else tgs,
                    [] if is_bad else sks,
                    non_exec,
                    is_bad,
                    out_paths,
                )
            return _ret_py_other()
        idx += advance_idx
    return _ret_py_other()


def _build_env_selectors(env_map):
    return [
        f"PYTEST_ADDOPTS={val}" if key == "PYTEST_ADDOPTS" else f"env:{key}={_sha_hex(val, 16)}"
        for key, val in sorted(env_map.items())
    ]


def _inspect_clause(
    tokens,
    *,
    depth=0,
    is_argv=False,
    working_cwd=None,
    cwd_unknown=False,
    require_cwd_for_scope=False,
    persisted_env=None,
    env_ambiguous=False,
    unconditional_seq=False,
    match_out=None,
):
    pos = 0
    n = len(tokens)
    untrusted_env = False
    base_env = dict(persisted_env or {})
    clause_env = dict(base_env)
    clause_env_ambig = env_ambiguous

    def _ret_cl(
        k_s="other",
        rn=None,
        tc=0,
        tg=None,
        sc=None,
        ne=False,
        ia=None,
        wr=None,
        cw_v=working_cwd,
        cu_v=cwd_unknown,
        ev_v=None,
        ea_v=None,
    ):
        return (
            {k_s},
            rn,
            tc,
            tg or [],
            sc or [],
            ne,
            untrusted_env if ia is None else ia,
            wr or set(),
            cw_v,
            cu_v,
            base_env if ev_v is None else ev_v,
            env_ambiguous if ea_v is None else ea_v,
        )

    def _check_wrapper_trust(head_tok, base_tok):
        nonlocal saw_exec_wrapper, untrusted_env
        saw_exec_wrapper = True
        if not _trusted_runner(
            head_tok, base_tok, effective_cwd=working_cwd, cwd_unknown=cwd_unknown
        ):
            untrusted_env = True

    def _mutate_env(target_env, k_name, k_val, *, is_append=False, is_unset=False):
        nonlocal untrusted_env
        if _is_untrusted_env_key(k_name):
            untrusted_env = True
            return False
        if is_unset:
            target_env.pop(k_name, None)
            return False
        if is_append and k_name not in target_env:
            target_env[k_name] = k_val
            if k_name == "PYTEST_ADDOPTS":
                untrusted_env = True
            return True
        target_env[k_name] = target_env[k_name] + k_val if is_append else k_val
        return False

    def _apply_clause_env_assign(m):
        nonlocal clause_env_ambig
        if _mutate_env(clause_env, m.group(1), m.group(3), is_append=m.group(2) == "+"):
            clause_env_ambig = True

    while not is_argv and pos < n:
        env_match = _ENV_ASSIGN_TOKEN_RE.match(tokens[pos])
        if not env_match:
            break
        _apply_clause_env_assign(env_match)
        pos += 1
    if pos >= n:
        return (
            {"setup"},
            None,
            0,
            [],
            [],
            False,
            untrusted_env,
            set(),
            working_cwd,
            cwd_unknown,
            clause_env,
            clause_env_ambig,
        )
    saw_exec_wrapper = False
    while pos < n:
        w_head = tokens[pos]
        base = w_head.rsplit("/", 1)[-1]
        if base in {"command", "builtin"}:
            if "/" in w_head or base == "command":
                saw_exec_wrapper = True
            if "/" in w_head:
                untrusted_env = True
            pos += 1
            continue
        if base in {"time", "nohup"}:
            _check_wrapper_trust(w_head, base)
            pos += 1
            continue
        if base == "env":
            _check_wrapper_trust(w_head, base)
            pos += 1
            while pos < n:
                tok = tokens[pos]
                if tok in {"-i", "-0"}:
                    if tok == "-i":
                        untrusted_env = True
                    pos += 1
                elif tok == "-u" and pos + 1 < n:
                    _mutate_env(clause_env, tokens[pos + 1], "", is_unset=True)
                    pos += 2
                else:
                    env_match = _ENV_ASSIGN_TOKEN_RE.match(tok)
                    if env_match:
                        _apply_clause_env_assign(env_match)
                        pos += 1
                    else:
                        break
            continue
        if base == "nice":
            _check_wrapper_trust(w_head, base)
            pos += 1
            if pos + 1 < n and tokens[pos] == "-n":
                pos += 2
            continue
        if base == "timeout":
            _check_wrapper_trust(w_head, base)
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
            _check_wrapper_trust(w_head, base)
            if "--" in tokens[pos + 1 :]:
                pos = tokens.index("--", pos + 1) + 1
                continue
            return _ret_cl()
        break
    if pos >= n:
        return _ret_cl("setup")
    head = tokens[pos]
    head_sl = head.replace("\\", "/")
    base_raw = head_sl.rsplit("/", 1)[-1]
    base = base_raw[:-4] if base_raw.lower().endswith(".exe") else base_raw
    rest = tokens[pos + 1 :]
    is_shell_builtin = "/" not in head_sl and (not saw_exec_wrapper)
    if base == "cd":
        if not is_shell_builtin:
            return _ret_cl()
        args_no_flags = [a for a in rest if not a.startswith("-")]
        if (
            not unconditional_seq
            and len(rest) == 1
            and (len(args_no_flags) == 1)
            and (rest[0] != "-")
            and (not rest[0].startswith("~"))
            and (not any((ch in rest[0] for ch in "$`*?[\n\r")))
        ):
            dest = rest[0]
            if dest.startswith("/"):
                next_cwd = os.path.normpath(dest)
                next_unknown = False
            elif working_cwd and (not cwd_unknown):
                next_cwd = os.path.normpath(os.path.join(working_cwd, dest))
                next_unknown = False
            else:
                next_cwd = None
                next_unknown = True
        else:
            next_cwd = None
            next_unknown = True
        return _ret_cl("setup", cw_v=next_cwd, cu_v=next_unknown)
    if base in {"pushd", "popd"}:
        return _ret_cl("setup", cw_v=None, cu_v=True) if is_shell_builtin else _ret_cl()
    if base in {"export", "unset"}:
        if not is_shell_builtin:
            return _ret_cl()
        next_env = dict(base_env)
        next_env_ambig = env_ambiguous
        for arg in rest:
            if arg.startswith("-"):
                continue
            var_raw, has_eq, var_val = arg.partition("=")
            is_append = has_eq and var_raw.endswith("+")
            var_name = var_raw[:-1] if is_append else var_raw
            if not re.fullmatch("[A-Za-z_][A-Za-z0-9_]*", var_name):
                untrusted_env = True
                next_env_ambig = True
            elif base == "unset":
                _mutate_env(next_env, var_name, "", is_unset=True)
            elif has_eq:
                if _mutate_env(next_env, var_name, var_val, is_append=is_append):
                    next_env_ambig = True
            else:
                next_env_ambig = True
        return _ret_cl("setup", ev_v=next_env, ea_v=next_env_ambig)
    if base in {"set", "source", ".", "ulimit", "umask"}:
        if not is_shell_builtin:
            return _ret_cl()
        if base in {"source", "."} or (base == "set" and (not _is_safe_shell_set_args(rest))):
            untrusted_env = True
        return _ret_cl("setup")
    eff_cwd = None if cwd_unknown else working_cwd
    eff_req_cwd = require_cwd_for_scope or cwd_unknown
    env_selectors = _build_env_selectors(clause_env)
    ao_env_match = {}
    addopts_non_exec, addopts_ambig = _inspect_pytest_addopts(
        clause_env.get("PYTEST_ADDOPTS"), effective_cwd=eff_cwd, match_out=ao_env_match
    )

    def _fold_ao_match():
        _fold_match_out(match_out, ao_env_match, overwrite_rootdir=False)

    if addopts_ambig:
        untrusted_env = True
    if base in {"pytest", "py.test", "test-cache.sh"}:
        if not _trusted_runner(head, base, effective_cwd=working_cwd, cwd_unknown=cwd_unknown):
            return _ret_cl("test", base, 1, ia=True)
        if match_out is not None:
            match_out.setdefault("cwds", []).append(eff_cwd)
            _fold_ao_match()
        tgs, sks, non_exec, unk_flag, out_paths = _parse_r_args(
            rest,
            effective_cwd=eff_cwd,
            require_cwd_for_scope=eff_req_cwd,
            env_selectors=env_selectors,
            scope_ambiguous=clause_env_ambig,
            runner_context=_normalize_runner_context(head, eff_cwd),
            is_test_cache=base == "test-cache.sh",
            match_out=match_out,
        )
        is_bad = bool(untrusted_env or unk_flag)
        return _ret_cl(
            "test",
            base,
            1,
            [] if unk_flag else tgs,
            [] if is_bad else sks,
            bool(non_exec or addopts_non_exec),
            is_bad,
            out_paths,
        )
    if base in {"sh", "bash", "zsh", "dash", "ksh"}:
        sh_trusted = _trusted_runner(head, base, effective_cwd=working_cwd, cwd_unknown=cwd_unknown)
        if len(rest) >= 2 and rest[0] in {"-c", "-lc"} and (depth < 2):
            if not sh_trusted or len(rest[1]) > MAX_COMMAND_SCAN_CHARS:
                return _ret_cl("test", None, 1, ia=True)
            kinds, runner, t_count, targets, scopes, non_exec, inner_ambig, written, _ = (
                _walk_shell_script_clauses(
                    rest[1],
                    depth=depth + 1,
                    working_cwd=working_cwd,
                    cwd_unknown=cwd_unknown,
                    require_cwd_for_scope=require_cwd_for_scope,
                    persisted_env=clause_env,
                    base_env_ambig=clause_env_ambig,
                    base_ambig=untrusted_env,
                    match_out=match_out,
                )[:9]
            )
            return (
                kinds or {"setup"},
                runner,
                t_count,
                targets,
                [] if inner_ambig else scopes,
                non_exec,
                inner_ambig,
                written,
                working_cwd,
                cwd_unknown,
                base_env,
                env_ambiguous,
            )
        safe_sh_flags = {"--", "-e", "-u", "-x", "-eu", "-eux"}
        bad_sh_flag = False
        for idx, arg in enumerate(rest):
            if arg == "--":
                idx += 1
                if idx < len(rest):
                    arg = rest[idx]
                else:
                    break
            elif arg.startswith("-"):
                if arg not in safe_sh_flags:
                    bad_sh_flag = True
                    break
                continue
            if arg.rsplit("/", 1)[-1] == "test-cache.sh":
                if (
                    bad_sh_flag
                    or not sh_trusted
                    or (
                        not _trusted_runner(
                            arg, "test-cache.sh", effective_cwd=working_cwd, cwd_unknown=cwd_unknown
                        )
                    )
                ):
                    return _ret_cl("test", "test-cache.sh", 1, ia=True)
                if match_out is not None:
                    match_out.setdefault("cwds", []).append(eff_cwd)
                    _fold_ao_match()
                sh_ctx = f"sh:{_normalize_runner_context(head, eff_cwd)}:{_normalize_runner_context(arg, eff_cwd)}"
                tgs, sks, non_exec, unk_flag, out_paths = _parse_r_args(
                    rest[idx + 1 :],
                    effective_cwd=eff_cwd,
                    require_cwd_for_scope=eff_req_cwd,
                    env_selectors=env_selectors,
                    scope_ambiguous=clause_env_ambig,
                    runner_context=sh_ctx,
                    is_test_cache=True,
                    match_out=match_out,
                )
                is_bad = bool(untrusted_env or unk_flag)
                return _ret_cl(
                    "test",
                    "test-cache.sh",
                    1,
                    [] if unk_flag else tgs,
                    [] if is_bad else sks,
                    bool(non_exec or addopts_non_exec),
                    is_bad,
                    out_paths,
                )
            break
        if bad_sh_flag and any((tok.rsplit("/", 1)[-1] == "test-cache.sh" for tok in rest)):
            return _ret_cl("test", "test-cache.sh", 1, ia=True)
        return _ret_cl()
    if _PYTHON_BIN_RE.match(base):
        py_trusted = _trusted_runner(head, base, effective_cwd=working_cwd, cwd_unknown=cwd_unknown)
        pk, pr, ptc, ptg, psk, pne, pia, pwr = _parse_python_interpreter_invocation(
            tokens,
            pos,
            py_trusted=py_trusted,
            untrusted_env=untrusted_env,
            eff_cwd=eff_cwd,
            eff_req_cwd=eff_req_cwd,
            env_selectors=env_selectors,
            scope_ambiguous=clause_env_ambig,
            match_out=match_out,
        )
        if "test" in pk and match_out is not None:
            match_out.setdefault("cwds", []).append(eff_cwd)
            _fold_ao_match()
        return (
            pk,
            pr,
            ptc,
            ptg,
            [] if pia else psk,
            bool(pne or (addopts_non_exec and "test" in pk)),
            pia,
            pwr,
            working_cwd,
            cwd_unknown,
            base_env,
            env_ambiguous,
        )
    if base in {"uv", "poetry", "pipenv", "pdm", "hatch"}:
        pkg_trusted = _trusted_runner(
            head, base, effective_cwd=working_cwd, cwd_unknown=cwd_unknown
        )
        if rest and rest[0] == "run" and (depth < 2):
            if not pkg_trusted:
                return _ret_cl("test", None, 1, ia=True)
            pkg_env = dict(clause_env)
            pkg_env[f"_PKG_RUNNER_{depth}"] = _normalize_runner_context(head, eff_cwd)
            pkg_opts = []
            pkg_bad = False
            idx = 1
            while idx < len(rest) and rest[idx].startswith("-"):
                ptok = rest[idx]
                if ptok == "--":
                    idx += 1
                    break
                pflag, phas_eq, peq_val = ptok.partition("=")
                if phas_eq:
                    if pflag not in _PKG_RUN_VALUE_FLAGS:
                        pkg_bad = True
                        break
                    pval = peq_val
                    idx += 1
                elif ptok in _PKG_RUN_BOOL_FLAGS:
                    pkg_opts.append(ptok)
                    idx += 1
                    continue
                elif ptok in _PKG_RUN_VALUE_FLAGS and idx + 1 < len(rest):
                    pflag = ptok
                    pval = rest[idx + 1]
                    idx += 2
                else:
                    pkg_bad = True
                    break
                if pflag in {"--python", "-p"} and ("/" in pval or pval.startswith((".", "~"))):
                    py_base = pval.rsplit("/", 1)[-1]
                    if not _PYTHON_BIN_RE.match(py_base) or not _trusted_runner(
                        pval, py_base, effective_cwd=working_cwd, cwd_unknown=cwd_unknown
                    ):
                        pkg_bad = True
                        break
                pkg_opts.append(f"{pflag}={pval}")
            pkg_env[f"_PKG_OPTS_{depth}"] = json.dumps(pkg_opts, separators=(",", ":"))
            if pkg_bad:
                return _ret_cl("test", None, 1, ia=True)
            if idx < len(rest):
                sk, sr, stc, st, ssc, sne, sia, sw, ncwd, nunk, _nadd, _namb = _inspect_clause(
                    rest[idx:],
                    depth=depth + 1,
                    is_argv=is_argv,
                    working_cwd=working_cwd,
                    cwd_unknown=cwd_unknown,
                    require_cwd_for_scope=require_cwd_for_scope,
                    persisted_env=pkg_env,
                    env_ambiguous=clause_env_ambig,
                    match_out=match_out,
                )
                return (
                    sk,
                    sr,
                    stc,
                    st,
                    ssc,
                    sne,
                    untrusted_env or sia,
                    sw,
                    ncwd,
                    nunk,
                    base_env,
                    env_ambiguous,
                )
        return _ret_cl()
    inline_written = set()
    if base == "tee":
        for arg in rest:
            if not arg.startswith("-"):
                inline_written.update(_extract_py_paths_linear(arg))
    elif base in {"cp", "mv", "install"}:
        non_opts = [arg for arg in rest if not arg.startswith("-")]
        if len(non_opts) >= 2:
            inline_written.update(_extract_py_paths_linear(non_opts[-1]))
    elif base == "sed" and any((arg == "-i" or arg.startswith("-i") for arg in rest)):
        for arg in rest:
            if not arg.startswith("-"):
                inline_written.update(_extract_py_paths_linear(arg))
    return _ret_cl(wr=inline_written)


def _is_real_tree_write_target(path):
    cleaned = path.strip().strip("'\"")
    if not cleaned or cleaned.startswith("&") or cleaned.startswith("/dev/"):
        return False
    if cleaned.startswith(("/tmp/", "/private/tmp/", "/var/folders/")) and (
        not cleaned.endswith(".py")
    ):
        return False
    return True


def _command_has_induced_marker(command):
    bounded = command[:MAX_COMMAND_SCAN_CHARS]
    scrubbed = _TARGET_SCRUB_RE.sub(" ", bounded)
    scrubbed = _K_SELECTOR_RE.sub(" ", scrubbed)
    return bool(_INDUCED.search(scrubbed))


def _argv_has_induced_marker(argv):
    quoted_parts = []
    idx = 0
    n = len(argv)
    while idx < n:
        part = str(argv[idx])
        base = part.rsplit("/", 1)[-1]
        if (
            base in {"sh", "bash", "zsh", "dash", "ksh"}
            and idx + 2 < n
            and (str(argv[idx + 1]) in {"-c", "-lc"})
        ):
            script_stripped, _, _ = _strip_heredocs(str(argv[idx + 2]))
            if _command_has_induced_marker(script_stripped):
                return True
            idx += 3
            continue
        quoted_parts.append(shlex.quote(part))
        idx += 1
    return bool(quoted_parts) and _command_has_induced_marker(" ".join(quoted_parts))


def _clause_invokes_python(tokens):
    idx = 0
    n = len(tokens)
    while idx < n:
        tok = tokens[idx]
        if _ENV_ASSIGN_TOKEN_RE.match(tok):
            idx += 1
            continue
        base = tok.rsplit("/", 1)[-1]
        if base in {"env", "command", "exec", "nice", "nohup", "time"}:
            idx += 1
            while idx < n and (
                tokens[idx].startswith("-")
                or (base == "env" and _ENV_ASSIGN_TOKEN_RE.match(tokens[idx]))
            ):
                idx += 1
            continue
        if (
            base in {"uv", "poetry", "pipenv", "pdm", "hatch"}
            and idx + 1 < n
            and (tokens[idx + 1] == "run")
        ):
            idx += 2
            while idx < n and tokens[idx].startswith("-"):
                pf = tokens[idx]
                if pf == "--":
                    idx += 1
                    break
                idx += 2 if "=" not in pf and pf in _PKG_RUN_VALUE_FLAGS and (idx + 1 < n) else 1
            continue
        if (
            base in {"sh", "bash", "zsh", "dash", "ksh"}
            and idx + 2 < n
            and (tokens[idx + 1] in {"-c", "-lc"})
        ):
            sub_cl, _, _, _, _ = _split_clauses(tokens[idx + 2])
            return any((_clause_invokes_python(sc) for sc in sub_cl))
        return bool(_PYTHON_BIN_RE.match(base))
    return False


def _walk_shell_script_clauses(
    script,
    *,
    depth=0,
    working_cwd=None,
    cwd_unknown=False,
    require_cwd_for_scope=False,
    persisted_env=None,
    base_env_ambig=False,
    base_ambig=False,
    match_out=None,
):
    stripped, heredocs, oversized = _strip_heredocs(script)
    walk_cio = []
    clauses, operators, lexed_redirects, has_cmd_subst, has_var_expansion = _split_clauses(
        stripped, clause_io_out=walk_cio
    )
    kinds = set()
    runner = None
    test_count = 0
    targets = []
    scopes = []
    non_exec = False
    inner_ambig = base_ambig or has_cmd_subst
    written = set(lexed_redirects)
    hdoc_py_idxs = set()
    for w_ci, w_cl in enumerate(clauses):
        _, w_hd = walk_cio[w_ci] if w_ci < len(walk_cio) else ([], [])
        if w_hd and (
            _clause_invokes_python(w_cl)
            or (
                "|" in operators
                and any((_clause_invokes_python(later_cl) for later_cl in clauses[w_ci + 1 :]))
            )
        ):
            hdoc_py_idxs.update(w_hd)
    walk_seen_hd = {h_idx for _, w_hd in walk_cio for h_idx in w_hd}
    for h_idx, (prefix, body) in enumerate(heredocs):
        pref_cl, pref_op, prefix_redirs, _pcs, _pve = _split_clauses(prefix)
        written.update(prefix_redirs)
        allow_py_hd = h_idx in hdoc_py_idxs or (
            h_idx not in walk_seen_hd and any((_clause_invokes_python(pc) for pc in pref_cl))
        )
        written.update(
            _extract_heredoc_written_paths(
                body, allow_patch="apply_patch" in prefix, allow_py=allow_py_hd
            )
        )
    cur_cwd = working_cwd
    cur_unknown = cwd_unknown
    cur_env = dict(persisted_env or {})
    env_ambig = base_env_ambig or has_var_expansion
    uncond = bool(operators & {";", "\n"})
    saw_test = False
    clause_after_test = False
    for clause in clauses:
        ck, cr, ctc, ct, csc, cne, cia, cw, cur_cwd, cur_unknown, cur_env, env_ambig = (
            _inspect_clause(
                clause,
                depth=depth,
                working_cwd=cur_cwd,
                cwd_unknown=cur_unknown,
                require_cwd_for_scope=require_cwd_for_scope,
                persisted_env=cur_env,
                env_ambiguous=env_ambig,
                unconditional_seq=uncond,
                match_out=match_out,
            )
        )
        if saw_test and ck:
            clause_after_test = True
        if "test" in ck:
            saw_test = True
        kinds.update(ck)
        test_count += ctc
        if runner is None and cr is not None:
            runner = cr
        targets.extend(ct)
        scopes.extend(csc)
        non_exec = non_exec or cne
        inner_ambig = inner_ambig or cia
        written.update(cw)
    has_unexpanded = any((any((ch in path for ch in "$`*?[")) for path in written))
    is_ambig = bool(
        oversized
        or inner_ambig
        or has_unexpanded
        or (test_count > 1)
        or clause_after_test
        or operators & {"|", "||", "&", "("}
    )
    return (
        kinds,
        runner,
        test_count,
        targets,
        scopes,
        non_exec,
        is_ambig,
        written,
        oversized,
        stripped,
        heredocs,
    )


def _finalize_command_metadata(
    *,
    kinds,
    test_clause_count,
    ambiguous_shell,
    non_exec,
    pytest_only_in_heredoc,
    runner,
    targets,
    scopes,
    raw_written,
    oversized,
    induced,
    match_info,
    norm_cwd,
):
    has_test_cmd = "test" in kinds
    written = {path for path in raw_written if _is_real_tree_write_target(path)}
    cwds = match_info.get("cwds") or []
    resolved_cwd = cwds[0] if len(cwds) == 1 else norm_cwd
    mf, mb, md, hp = (
        _build_test_match_shas(
            match_info.get("files") or [],
            match_info.get("dirs") or [],
            bool(match_info.get("extra_pos")),
            resolved_cwd,
            ignores=match_info.get("ignores"),
            ignore_globs=match_info.get("ignore_globs"),
            collection_filtered=bool(match_info.get("collection_filtered")),
        )
        if has_test_cmd and test_clause_count == 1 and (not match_info.get("bad_test"))
        else ([], [], [], bool(match_info.get("bad_test")))
    )
    return {
        "has_test_cmd": has_test_cmd,
        "test_clause_count": test_clause_count,
        "has_other_cmd": "other" in kinds,
        "ambiguous_shell": ambiguous_shell,
        "non_executing_flag": non_exec,
        "pytest_only_in_heredoc": pytest_only_in_heredoc,
        "runner": runner,
        "targets": sorted(set(targets))[:32] if not oversized else [],
        "scope_keys": list(dict.fromkeys(scopes))[:16] if not ambiguous_shell else [],
        "wrote_test": any((_looks_like_test_path(p) for p in written)),
        "tree_modified": bool(written),
        "induced": induced if has_test_cmd else False,
        "match_file_shas": mf,
        "match_base_shas": mb,
        "match_dir_shas": md,
        "has_pos_filter": hp,
        "file_subset_filtered": bool(match_info.get("file_subset_filtered")),
        "early_abort": bool(match_info.get("early_abort")),
        "effective_cwd": resolved_cwd,
        "rootdir": match_info.get("rootdir"),
    }


def extract_command_metadata(
    raw_command: str | list[str],
    *,
    cwd: str | None = None,
    cwd_unknown: bool = False,
    require_cwd_for_scope: bool = False,
) -> dict[str, Any]:
    parsed_cwd, parsed_cwd_bad = _normalize_host_cwd(cwd)
    norm_cwd = None if cwd_unknown or parsed_cwd_bad else parsed_cwd
    init_cwd_unknown = bool(cwd_unknown or parsed_cwd_bad)
    if _is_list(raw_command):
        argv_oversized = sum((len(str(part)) for part in raw_command)) > MAX_COMMAND_SCAN_CHARS
        if (
            len(raw_command) >= 3
            and raw_command[1] in {"-c", "-lc"}
            and (raw_command[0].rsplit("/", 1)[-1] in {"sh", "bash", "zsh", "dash", "ksh"})
        ):
            sh_base = raw_command[0].rsplit("/", 1)[-1]
            if not _trusted_runner(
                raw_command[0], sh_base, effective_cwd=norm_cwd, cwd_unknown=init_cwd_unknown
            ):
                return {
                    "has_test_cmd": True,
                    "test_clause_count": 1,
                    "has_other_cmd": False,
                    "ambiguous_shell": True,
                    "non_executing_flag": False,
                    "pytest_only_in_heredoc": False,
                    "runner": None,
                    "targets": [],
                    "scope_keys": [],
                    "wrote_test": False,
                    "tree_modified": False,
                    "induced": False,
                }
            return extract_command_metadata(
                raw_command[2],
                cwd=norm_cwd,
                cwd_unknown=init_cwd_unknown,
                require_cwd_for_scope=require_cwd_for_scope,
            )
        m_argv = {}
        ck, cr, ctc, ct, csc, cne, cia, cw, _wc, _cu, _ad, _aa = _inspect_clause(
            raw_command,
            is_argv=True,
            working_cwd=norm_cwd,
            cwd_unknown=init_cwd_unknown,
            require_cwd_for_scope=require_cwd_for_scope,
            match_out=m_argv,
        )
        has_unexpanded_argv = any((any((ch in p for ch in "$`*?[")) for p in cw))
        is_ambig = bool("other" in ck or cia or has_unexpanded_argv or (ctc > 1) or argv_oversized)
        return _finalize_command_metadata(
            kinds=ck,
            test_clause_count=ctc,
            ambiguous_shell=is_ambig,
            non_exec=cne,
            pytest_only_in_heredoc=False,
            runner=cr,
            targets=ct,
            scopes=csc,
            raw_written=cw,
            oversized=argv_oversized,
            induced=_argv_has_induced_marker(raw_command) if "test" in ck else False,
            match_info=m_argv,
            norm_cwd=norm_cwd,
        )
    m_shell = {}
    (
        kinds,
        runner,
        test_count,
        accum_targets,
        accum_scopes,
        non_exec,
        walk_ambig,
        raw_redirects,
        oversized,
        stripped,
        heredocs,
    ) = _walk_shell_script_clauses(
        raw_command,
        working_cwd=norm_cwd,
        cwd_unknown=init_cwd_unknown,
        require_cwd_for_scope=require_cwd_for_scope,
        match_out=m_shell,
    )
    ambiguous_shell = bool(walk_ambig or "other" in kinds)
    pytest_only_in_heredoc = (
        "test" not in kinds
        and (not bool(_TEST_PREFILTER.search(stripped)))
        and any((_TEST_PREFILTER.search(body) for _, body in heredocs))
    )
    return _finalize_command_metadata(
        kinds=kinds,
        test_clause_count=test_count,
        ambiguous_shell=ambiguous_shell,
        non_exec=non_exec,
        pytest_only_in_heredoc=pytest_only_in_heredoc,
        runner=runner,
        targets=accum_targets,
        scopes=accum_scopes,
        raw_written=raw_redirects,
        oversized=oversized,
        induced=_command_has_induced_marker(stripped) if "test" in kinds else False,
        match_info=m_shell,
        norm_cwd=norm_cwd,
    )


def _extract_heredoc_written_paths(body, *, allow_patch=False, allow_py=False):
    out_hp = []
    if allow_py and _WRITE_CALL.search(body):
        out_hp.extend(_extract_py_written_paths(body))
    if allow_patch and "*** " in body:
        out_hp.extend(
            (
                m_ap.group(1).strip()
                for m_ap in _APPLY_PATCH_FILE_RE.finditer(body[:MAX_HEREDOC_INPUT_CHARS])
            )
        )
    return out_hp


def _extract_shell_written_test_tokens(
    raw_command, base_cwd, *, partition=False, exit_ok=None, test_failed_ev=None
):
    empty = ([], []) if partition else []
    if _is_list(raw_command):
        if not raw_command:
            return empty
        parts_s = [str(x) for x in raw_command]
        if sum((len(x) for x in parts_s)) > MAX_COMMAND_SCAN_CHARS or not any(
            ("test" in x.lower() or "conftest" in x.lower() for x in parts_s)
        ):
            return empty
        if len(parts_s) >= 2 and parts_s[0].rsplit("/", 1)[-1] == "apply_patch":
            toks_ap = _patch_test_toks(parts_s[1], base_cwd)
            return ([], toks_ap) if partition else toks_ap
        if (
            len(parts_s) >= 3
            and parts_s[1] in {"-c", "-lc"}
            and (parts_s[0].rsplit("/", 1)[-1] in {"sh", "bash", "zsh", "dash", "ksh"})
        ):
            return _extract_shell_written_test_tokens(
                parts_s[2],
                base_cwd,
                partition=partition,
                exit_ok=exit_ok,
                test_failed_ev=test_failed_ev,
            )
        _ck, _cr, _ctc, _ct, _csc, _cne, _cia, cw, _wc, _cu, _ad, _aa = _inspect_clause(
            parts_s, is_argv=True, working_cwd=base_cwd, cwd_unknown=base_cwd is None
        )
        out_av = []
        for p_w in sorted(cw):
            if _is_real_tree_write_target(p_w) and (not any((ch in p_w for ch in "$`*?["))):
                tok_w = _edited_test_token(p_w, base_cwd)
                if tok_w:
                    _push_unique(out_av, tok_w, 64)
        return ([], out_av) if partition else out_av
    if not _is_str(raw_command) or not raw_command.strip():
        return empty
    probe_low = raw_command[:MAX_HEREDOC_INPUT_CHARS].lower()
    if "test" not in probe_low and "conftest" not in probe_low:
        return empty
    stripped, heredocs, oversized = _strip_heredocs(raw_command)
    if oversized:
        return empty
    clause_io = []
    clause_ops = []
    clauses, operators, _lexed_redirects, _hcs, _hve = _split_clauses(
        stripped, clause_io_out=clause_io, clause_ops_out=clause_ops
    )
    cur_cwd = base_cwd
    cur_unk = base_cwd is None
    top_unc = bool(operators & {";", "\n"})
    cand_pairs = []
    p_env = {}
    e_amb = False
    seen_hdocs = set()
    last_test_idx = -1
    for c_idx, clause in enumerate(clauses):
        clause_cwd = None if cur_unk else cur_cwd
        _ck, _cr, _ctc, _ct, _csc, _cne, _cia, cw, cur_cwd, cur_unk, p_env, e_amb = _inspect_clause(
            clause,
            working_cwd=cur_cwd,
            cwd_unknown=cur_unk,
            persisted_env=p_env,
            env_ambiguous=e_amb,
            unconditional_seq=top_unc,
        )
        if "test" in _ck or _ctc > 0:
            last_test_idx = c_idx
        for p_c in sorted(cw):
            cand_pairs.append((c_idx, p_c, clause_cwd))
        c_redirs, c_hdocs = clause_io[c_idx] if c_idx < len(clause_io) else ([], [])
        for lr in c_redirs:
            cand_pairs.append((c_idx, lr, clause_cwd))
        is_ap_cl = any((tok.rsplit("/", 1)[-1] == "apply_patch" for tok in clause))
        is_py_cl = _clause_invokes_python(clause) or (
            "|" in operators
            and any((_clause_invokes_python(later_cl) for later_cl in clauses[c_idx + 1 :]))
        )
        for h_i in c_hdocs:
            seen_hdocs.add(h_i)
            if 0 <= h_i < len(heredocs):
                for bp in _extract_heredoc_written_paths(
                    heredocs[h_i][1],
                    allow_patch=is_ap_cl or "apply_patch" in heredocs[h_i][0],
                    allow_py=is_py_cl,
                ):
                    cand_pairs.append((c_idx, bp, clause_cwd))
    eff_redir_cwd = None if cur_unk else cur_cwd
    for h_i, (h_pref, h_body) in enumerate(heredocs):
        if h_i not in seen_hdocs:
            hp_cl, _, _, _, _ = _split_clauses(h_pref)
            for bp in _extract_heredoc_written_paths(
                h_body,
                allow_patch="apply_patch" in h_pref,
                allow_py=any((_clause_invokes_python(pc) for pc in hp_cl)),
            ):
                cand_pairs.append((len(clauses), bp, eff_redir_cwd))
    pre_sh = []
    post_sh = []
    out_all = []
    n_cl = len(clauses)

    def _seg_bounds(idx):
        lim = min(idx, len(clause_ops))
        s_st = max((i + 1 for i in range(lim) if clause_ops[i] in {";", "\n"}), default=0)
        s_en = next(
            (i for i in range(lim, len(clause_ops)) if clause_ops[i] in {";", "\n"}),
            max(0, n_cl - 1),
        )
        return (s_st, s_en)

    def _write_ran(idx, *, post_test=False):
        eff_i = min(idx, max(0, n_cl - 1))
        if any((cl and cl[0] == "exit" for cl in clauses[:eff_i])):
            return False
        s_st, s_en = _seg_bounds(eff_i)
        pre_ops = clause_ops[s_st : min(eff_i, len(clause_ops))]
        if any((cl == ["false"] for cl in clauses[s_st:eff_i])):
            return False
        tail_all_and = s_en == n_cl - 1 and all(
            (op == "&&" for op in clause_ops[min(eff_i, len(clause_ops)) :])
        )
        if post_test:
            if exit_ok is False or not tail_all_and:
                return False
            ops_af = clause_ops[last_test_idx : min(eff_i, len(clause_ops))]
            if "||" in ops_af:
                return bool(test_failed_ev is True and len(ops_af) == 1)
            return "||" not in pre_ops
        if "||" in pre_ops:
            return False
        if (
            partition
            and last_test_idx >= 0
            and (eff_i < last_test_idx <= s_en)
            and all((op == "&&" for op in clause_ops[min(eff_i, len(clause_ops)) : last_test_idx]))
        ):
            return True
        if partition and eff_i == last_test_idx:
            return bool(tail_all_and or exit_ok is not False)
        return bool(tail_all_and and exit_ok is not False)

    for w_idx, raw_p, p_cwd in cand_pairs:
        if _is_real_tree_write_target(raw_p) and (not any((ch in raw_p for ch in "$`*?["))):
            tok_s = _edited_test_token(raw_p, p_cwd)
            if tok_s:
                if partition and last_test_idx >= 0:
                    if w_idx < last_test_idx:
                        if _write_ran(w_idx):
                            _push_unique(pre_sh, tok_s, 64)
                    elif w_idx == last_test_idx:
                        if _write_ran(w_idx):
                            _push_unique(post_sh, tok_s, 64)
                    elif _write_ran(w_idx, post_test=True):
                        _push_unique(post_sh, tok_s, 64)
                elif _write_ran(w_idx):
                    _push_unique(post_sh if partition else out_all, tok_s, 64)
    return (pre_sh, post_sh) if partition else out_all


def _coerce_command_metadata(raw, *, cwd=None):
    if isinstance(raw, (str, list)):
        return extract_command_metadata(raw, cwd=cwd)
    targets = [
        str(t)
        for t in raw.get("targets") or []
        if _is_str(t) and _CLEAN_TARGET_RE.match(t) and _looks_like_test_path(t.split("::", 1)[0])
    ]
    scopes = [str(s) for s in raw.get("scope_keys") or [] if _is_str(s) and len(s) <= 220]
    runner = raw.get("runner")
    if runner not in ("pytest", "py.test", "test-cache.sh"):
        runner = None
    try:
        tcc = max(0, int(raw.get("test_clause_count", 1 if raw.get("has_test_cmd") else 0)))
    except (TypeError, ValueError):
        tcc = 1 if raw.get("has_test_cmd") else 0
    out_meta = {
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
        "prior_test_edit": bool(raw.get("prior_test_edit")),
        "tree_modified": bool(raw.get("tree_modified")),
        "induced": bool(raw.get("induced")),
    }
    if "has_pos_filter" in raw:
        out_meta["has_pos_filter"] = bool(raw.get("has_pos_filter"))
        out_meta["file_subset_filtered"] = bool(raw.get("file_subset_filtered"))
        out_meta["early_abort"] = bool(raw.get("early_abort"))
        for mk, ml in (("match_file_shas", 24), ("match_base_shas", 12), ("match_dir_shas", 12)):
            out_meta[mk] = [str(x) for x in raw.get(mk) or [] if _is_str(x) and len(x) == ml][:32]
    raw_launch_ts = raw.get("launch_ts")
    if _is_number(raw_launch_ts):
        out_meta["launch_ts"] = float(raw_launch_ts)
    raw_effective_cwd = raw.get("effective_cwd") or raw.get("_eff_cwd")
    if _is_str(raw_effective_cwd) and _is_abs_path(raw_effective_cwd.strip()):
        out_meta["effective_cwd"] = _norm_host_path(raw_effective_cwd.strip())
    raw_rootdir = raw.get("rootdir")
    if _is_str(raw_rootdir) and raw_rootdir.strip():
        out_meta["rootdir"] = raw_rootdir.strip()
    if raw.get("_pre_blocked"):
        out_meta["_pre_blocked"] = True
    return out_meta


def _parse_counts(clean_output):
    matches = _SUMMARY.findall(clean_output)
    counts = {"passed": None, "failed": None, "errors": None}
    if not matches:
        return (counts, 0)
    totals = {"passed": 0, "failed": 0, "errors": 0}
    seen_keys = set()
    for summary in matches:
        for value, word in _COUNT.findall(summary):
            key = "errors" if word.startswith("error") else word
            if key in totals:
                totals[key] += int(value)
                seen_keys.add(key)
    for key in seen_keys:
        counts[key] = totals[key]
    return (counts, len(matches))


_LEDGER_FILE_RE = re.compile("^test-ledger-[0-9a-f]{32}\\.json$")
_LEDGER_TMP_RE = re.compile("^\\.test-ledger-[0-9a-f]{32}\\.json\\.\\d+\\.\\d+\\.tmp$")
_CURSOR_FILE_RE = re.compile("^cursor-[0-9a-f]{32}\\.json(?:\\.disabled)?$")
_CURSOR_TMP_RE = re.compile("^\\.cursor-[0-9a-f]{32}\\.json(?:\\.disabled)?\\.\\d+\\.\\d+\\.tmp$")
_CURSOR_LOCK_RE = re.compile("^\\.cursor-[0-9a-f]{32}\\.lck$")


def _resolution_ledger_path(analysis_dir, ledger_scope):
    return analysis_dir / f"test-ledger-{_slot_hash(ledger_scope)}.json"


def _prune_stale_resolution_ledgers(analysis_dir, *, now=None):
    cur_now = float(now) if now is not None else time.time()
    uid = _cur_uid()
    total_dentries = 0
    matched_count = 0
    try:
        with os.scandir(str(analysis_dir)) as it:
            for dent in it:
                total_dentries += 1
                if total_dentries > 4096 or matched_count >= 256:
                    break
                name = dent.name
                is_ledger_tmp = _LEDGER_TMP_RE.match(name) is not None
                is_ledger = _LEDGER_FILE_RE.match(name) is not None
                if not (is_ledger or is_ledger_tmp):
                    continue
                matched_count += 1
                try:
                    if dent.is_symlink() or not dent.is_file(follow_symlinks=False):
                        continue
                    st = dent.stat(follow_symlinks=False)
                    if uid is not None and st.st_uid != uid:
                        continue
                    ttl_s = 3600.0 if is_ledger_tmp else float(RESOLUTION_WINDOW_S)
                    if cur_now - float(st.st_mtime) >= ttl_s:
                        os.unlink(dent.path)
                except OSError:
                    continue
    except OSError:
        return


def _load_resolution_ledger(path, *, now=None):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    if not _is_dict(data):
        return {}
    out = {}
    for key, value in data.items():
        if not isinstance(value, (int, float)) or _is_bool(value):
            continue
        fval = float(value)
        if now is not None and float(now) - fval >= RESOLUTION_WINDOW_S:
            continue
        out[str(key)] = fval
    if now is not None and data and (not out):
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass
    return out


def _save_resolution_ledger(path, ledger):
    try:
        if not ledger:
            path.unlink(missing_ok=True)
        else:
            _write_state(path, ledger)
    except Exception:
        pass
    _prune_stale_resolution_ledgers(path.parent)


_RESOLVED_LEDGER_PREFIX = "__resolved__:"


def _step_ledger(ledger, *, emit_type, scope_keys, now):
    updated = dict(ledger)
    if now is None or not scope_keys:
        return (updated, None)
    now_f = float(now)
    for skey in list(updated.keys()):
        if now_f - updated[skey] >= RESOLUTION_WINDOW_S:
            updated.pop(skey, None)
    if emit_type == "test_failed":
        for skey in scope_keys:
            res_wm = updated.get(f"{_RESOLVED_LEDGER_PREFIX}{skey}")
            if res_wm is not None and now_f <= res_wm:
                continue
            prev_f = updated.get(skey)
            updated[skey] = max(prev_f, now_f) if prev_f is not None else now_f
        return (updated, None)
    if emit_type == "test_passed":
        ages = []
        for skey in list(scope_keys):
            if skey in updated and now_f >= updated[skey]:
                ages.append(now_f - updated.pop(skey))
            res_k = f"{_RESOLVED_LEDGER_PREFIX}{skey}"
            prev_res = updated.get(res_k)
            updated[res_k] = max(prev_res, now_f) if prev_res is not None else now_f
        resolved = round(max(ages), 1) if ages else None
        return (updated, resolved)
    return (updated, None)


def classify_test_command(
    *,
    command: str | list[str] | Mapping[str, Any],
    output: str,
    exit_code: str,
    slot: str,
    home: Path | None = None,
    now: float | None = None,
    cwd: str | None = None,
    cache_hit: bool = False,
    cache_miss: bool | None = None,
    apply_ledger: bool = True,
) -> dict[str, Any]:
    meta = _coerce_command_metadata(command, cwd=cwd)
    result = {
        "emit": "none",
        "kind": None,
        "suppress_reason": None,
        "runner": meta["runner"],
        "passed": None,
        "failed": None,
        "errors": None,
        "targets": list(meta["targets"]),
        "_scope_keys": list(meta["scope_keys"]),
        "tree_modified_in_command": bool(meta["tree_modified"]),
        "resolved_after_s": None,
    }

    def _suppress(kind_v=None, reason_v=None):
        if kind_v is not None:
            result["kind"] = kind_v
        if reason_v is not None:
            result["suppress_reason"] = reason_v
        result.pop("_scope_keys", None)
        return result

    if not meta["has_test_cmd"]:
        return (
            _suppress("not_a_test_run", "pytest_only_inside_heredoc")
            if meta["pytest_only_in_heredoc"]
            else _suppress()
        )
    if meta["non_executing_flag"]:
        return _suppress("no_run", "non_executing_pytest_flag")
    try:
        code_int = int(str(exit_code).strip())
    except (TypeError, ValueError):
        return _suppress("no_run", "missing_exit_code")
    raw_output = output or ""
    full_clean_head = _ANSI_ESCAPE_RE.sub("", raw_output[:4096])
    clean_output = _ANSI_ESCAPE_RE.sub("", _compact_test_output_preserving_evidence(raw_output))
    if "__UNITARES_OUTPUT_PREFIX_OVERFLOW__" in clean_output:
        return _suppress("ambiguous_output", "oversized_output_prefix_unscanned")
    if cache_hit or bool(
        _TEST_CACHE_HIT_RE.search(full_clean_head) or _TEST_CACHE_HIT_RE.search(clean_output)
    ):
        return _suppress("no_run", "test_cache_hit")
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
            return _suppress(
                "no_run",
                "no_pytest_summary"
                if _parse_counts(clean_output)[1] == 0
                else "test_cache_without_miss_banner",
            )
    counts, summary_count = _parse_counts(clean_output)
    result.update(counts)
    has_summary = summary_count > 0
    has_counted_failure = bool((counts["failed"] or 0) > 0 or (counts["errors"] or 0) > 0)
    has_explicit_failure = bool(_PYTEST_FAILURE_EVIDENCE.search(clean_output))
    has_clean_pass_summary = bool(
        has_summary and (not has_counted_failure) and ((counts["passed"] or 0) > 0)
    )
    if (
        meta["test_clause_count"] == 1
        and (not meta["ambiguous_shell"])
        and (
            code_int != 5
            and summary_count > 1
            or (code_int == 0 and (has_counted_failure or has_explicit_failure))
            or (has_clean_pass_summary and has_explicit_failure)
        )
    ):
        amb_rsn = (
            "exit_zero_with_nested_failure_text"
            if code_int == 0
            else "multiple_pytest_summaries_in_output"
            if summary_count > 1
            else "clean_pytest_summary_with_contradictory_failure_text"
        )
        return _suppress("ambiguous_output", amb_rsn)
    is_failed = has_counted_failure or has_explicit_failure
    if meta["wrote_test"]:
        return _suppress("red_step", "wrote_test_file_in_same_command")
    if meta["induced"]:
        return _suppress("induced", "explicit_induced_or_controlled_marker")
    if meta["ambiguous_shell"]:
        return _suppress("ambiguous_compound", "compound_command_with_non_test_clause")
    if code_int == 5:
        return _suppress("no_run", "pytest_no_tests_collected")
    if is_failed and meta.get("prior_test_edit"):
        return _suppress("red_step", "edited_test_first_failure_red_step")
    if not is_failed:
        if code_int == 5 or _NO_TESTS_RAN_RE.search(clean_output):
            return _suppress("no_run", "pytest_no_tests_collected")
        if code_int != 0:
            return (
                _suppress("ambiguous_compound", "nonzero_exit_with_clean_pytest_summary")
                if has_summary
                else _suppress("no_run", "nonzero_exit_without_failure_evidence")
            )
        if not has_summary:
            return _suppress("no_run", "no_pytest_summary")
        if (counts["passed"] or 0) <= 0:
            return _suppress("no_run", "no_passed_tests_recorded")
    scope_keys = list(meta["scope_keys"])
    result["kind"] = "failure" if is_failed else "pass"
    result["emit"] = "test_failed" if is_failed else "test_passed"
    if apply_ledger:
        result.pop("_scope_keys", None)
        if slot and now is not None and scope_keys:
            analysis_root = _analysis_dir(home or Path.home())
            lpath = _resolution_ledger_path(analysis_root, slot)
            cur_ledger = _load_resolution_ledger(lpath, now=float(now))
            next_ledger, resolved_s = _step_ledger(
                cur_ledger, emit_type=result["emit"], scope_keys=scope_keys, now=now
            )
            result["resolved_after_s"] = resolved_s
            _save_resolution_ledger(lpath, next_ledger)
    return result


MAX_WITHHELD_LEDGER_BYTES = 2 * 1024 * 1024


def _append_withheld_ledger(*, home, agent_uuid, host, verdict, now=None):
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
    if verdict.get("dropped_commands") is not None:
        record["dropped_commands"] = int(verdict["dropped_commands"])
    try:
        _ensure_private_dir(
            path.parent, reject_symlink=not bool(os.environ.get("UNITARES_ANALYSIS_DIR"))
        )
        try:
            st_cur = os.lstat(path)
            if not stat.S_ISREG(st_cur.st_mode):
                return
            if st_cur.st_size >= MAX_WITHHELD_LEDGER_BYTES:
                os.replace(str(path), f"{path}.1")
        except FileNotFoundError:
            pass
        flags = (
            os.O_WRONLY
            | os.O_CREAT
            | os.O_APPEND
            | getattr(os, "O_NONBLOCK", 0)
            | getattr(os, "O_NOFOLLOW", 0)
        )
        fd = os.open(str(path), flags, 384)
        try:
            if stat.S_ISREG(os.fstat(fd).st_mode):
                os.write(fd, (json.dumps(record, sort_keys=True) + "\n").encode("utf-8"))
        finally:
            os.close(fd)
    except OSError:
        pass


def _span_jsonl(data):
    out = []
    pos = 0
    for raw_line in data.splitlines(keepends=True):
        if not raw_line.endswith(b"\n"):
            break
        next_pos = pos + len(raw_line)
        stripped = raw_line.strip()
        if stripped:
            try:
                parsed = json.loads(stripped)
            except (ValueError, RecursionError):
                parsed = None
            if _is_dict(parsed):
                out.append((pos, next_pos, parsed))
            else:
                out.append((pos, next_pos, {"__corrupt_jsonl__": True}))
        pos = next_pos
    return out


def _flat_cdx_arg(m, *, check_proof_conflicts=True):
    flat = {k: v for k, v in m.items() if k != "kwargs"}
    layer = m
    for _ in range(10):
        if "kwargs" not in layer:
            return flat
        kw = layer.get("kwargs")
        if kw is None or (_is_str(kw) and (not kw.strip())):
            return flat
        if _is_str(kw) and kw.strip():
            try:
                kw = json.loads(kw)
            except ValueError:
                return None
        if not _is_map(kw):
            return None
        if check_proof_conflicts:
            for pk in ("client_session_id", "continuity_token", "agent_uuid"):
                ov, iv = (flat.get(pk), kw.get(pk))
                has_o = ov is not None and (not (_is_str(ov) and (not ov.strip())))
                has_i = iv is not None and (not (_is_str(iv) and (not iv.strip())))
                if (
                    has_o
                    and has_i
                    and (not _is_str(ov) or not _is_str(iv) or ov.strip() != iv.strip())
                ):
                    return None
        flat.update({k: v for k, v in kw.items() if k != "kwargs"})
        layer = kw
    return None


def _cdx_gov_suf(tool_name, server_hint):
    if (
        not _is_str(tool_name)
        or not tool_name.strip()
        or (server_hint is not None and (not _is_str(server_hint)))
    ):
        return ""
    clean = tool_name.strip().casefold()
    codex_servers = governance_server_aliases("codex") | CODEX_SHORT_SERVER_ALIASES
    if _is_str(server_hint) and server_hint.strip():
        srv = server_hint.strip().casefold()
        if srv not in codex_servers:
            return ""
        if clean.startswith("mcp__"):
            rest = clean[len("mcp__") :]
            return rest[len(srv) + 2 :] if rest.startswith(f"{srv}__") else ""
        return clean
    if clean.startswith("mcp__"):
        rest = clean[len("mcp__") :]
        for srv in sorted(codex_servers, key=len, reverse=True):
            if rest.startswith(f"{srv}__"):
                return rest[len(srv) + 2 :]
    return ""


def _as_json_map(val):
    if val is None:
        return {}
    if _is_str(val):
        s = val.strip()
        if not s:
            return {}
        try:
            val = json.loads(s)
        except ValueError:
            return None
    return val if _is_map(val) else None


def _codex_driver_onboard_call_meta(name, args_raw, *, server_hint=None):
    raw_suffix = _cdx_gov_suf(name, server_hint)
    if not raw_suffix:
        return None
    matched_tool = ""
    args_obj = _as_json_map(args_raw)
    if args_obj is None:
        return None

    def _unwrap_codex_use_tool(outer_map):
        outer_flat = _flat_cdx_arg(outer_map)
        if outer_flat is None:
            return None
        raw_inner_name = _clean_str(
            outer_flat.get("tool_name") or outer_flat.get("name")
        ).casefold()
        inner = raw_inner_name
        for pfx in ("mcp__", "mcp_"):
            if inner.startswith(pfx):
                rest_i = inner[len(pfx) :]
                for g_srv in sorted(
                    governance_server_aliases("codex")
                    | CODEX_SHORT_SERVER_ALIASES
                    | _AGY_GOVERNANCE_SERVERS,
                    key=len,
                    reverse=True,
                ):
                    for sep_i in ("__", "_"):
                        t_i = f"{g_srv}{sep_i}"
                        if rest_i.startswith(t_i):
                            cand_i = rest_i[len(t_i) :]
                            if cand_i:
                                inner = cand_i
                                break
                    if inner != raw_inner_name:
                        break
        if inner not in _AGY_ONBOARD_TOOLS:
            return None
        inner_args = _as_json_map(
            outer_flat.get("arguments") if "arguments" in outer_flat else outer_flat.get("args")
        )
        if inner_args is None:
            return None
        inner_flat = _flat_cdx_arg(inner_args)
        if inner_flat is None:
            return None
        skip_aid = inner == "bind_session"
        chk_keys = (
            ("client_session_id", "agent_uuid", "uuid", "continuity_token")
            if skip_aid
            else ("client_session_id", "agent_uuid", "uuid", "continuity_token", "agent_id")
        )
        for pk in chk_keys:
            ov, iv = (outer_flat.get(pk), inner_flat.get(pk))
            if (
                ov is not None
                and (not _is_str(ov))
                or (iv is not None and (not _is_str(iv)))
                or (
                    bool(ov and ov.strip())
                    and bool(iv and iv.strip())
                    and (ov.strip() != iv.strip())
                )
            ):
                return None
            if (
                pk not in ("agent_uuid", "uuid")
                and pk not in inner_flat
                and _is_str(ov)
                and ov.strip()
            ):
                inner_flat[pk] = ov.strip()
        return (inner, inner_flat)

    flat_top = _flat_cdx_arg(args_obj)
    if flat_top is None:
        return None
    args_obj = flat_top
    if raw_suffix in _AGY_ONBOARD_TOOLS:
        matched_tool = raw_suffix
    elif raw_suffix == "use_tool":
        unwrapped = _unwrap_codex_use_tool(args_obj)
        if unwrapped is None:
            return None
        matched_tool, args_obj = unwrapped
    if not matched_tool:
        return None
    spawn_reason = _get_str(args_obj, "spawn_reason").casefold()
    if spawn_reason == "subagent":
        return None
    raw_req_csid = args_obj.get("client_session_id")
    raw_req_au = args_obj.get("agent_uuid")
    raw_req_uu = args_obj.get("uuid")
    if (
        raw_req_csid is not None
        and (not _is_str(raw_req_csid))
        or (raw_req_au is not None and (not _is_str(raw_req_au)))
        or (raw_req_uu is not None and (not _is_str(raw_req_uu)))
    ):
        return None
    if (
        _is_str(raw_req_au)
        and raw_req_au.strip()
        and _is_str(raw_req_uu)
        and raw_req_uu.strip()
        and (raw_req_au.strip().lower() != raw_req_uu.strip().lower())
    ):
        return None
    req_csid = raw_req_csid.strip() if _is_str(raw_req_csid) else ""
    has_legacy_resume = bool(
        matched_tool == "identity"
        and (
            _coerce_bool_arg(args_obj.get("resume"))
            or bool(_get_str(args_obj, "continuity_token"))
            or bool(req_csid)
        )
    )
    out_cmeta = {"tool": matched_tool, "requested_csid": req_csid}
    if has_legacy_resume:
        out_cmeta["legacy_identity_resume"] = "1"
    return out_cmeta


def _cdx_id_meta(name, args_raw, *, server_hint=None):
    raw_suf = _cdx_gov_suf(name, server_hint)
    ao = _as_json_map(args_raw) if raw_suf else None
    fl = _flat_cdx_arg(ao, check_proof_conflicts=False) if ao is not None else None
    if not _is_map(fl):
        return ("", False, False)
    if raw_suf == "use_tool":
        ni = _as_json_map(fl.get("arguments") if "arguments" in fl else fl.get("args"))
        fl = _flat_cdx_arg(ni, check_proof_conflicts=False) if _is_map(ni) else {}
    if not _is_map(fl):
        return ("", False, False)
    u_s = _get_str(fl, "agent_uuid") or _get_str(fl, "uuid")
    return (_csid_sha(u_s.lower()), _coerce_bool_arg(fl.get("force_new")), bool(u_s))


def _is_codex_readonly_identity_lookup(name, args_raw, *, server_hint=None):
    cmeta = _codex_driver_onboard_call_meta(name, args_raw, server_hint=server_hint)
    if (
        cmeta is None
        or cmeta.get("tool") != "identity"
        or cmeta.get("legacy_identity_resume") == "1"
    ):
        return False
    args_obj = (
        _as_json_map(args_raw)
        if args_raw is not None and (not (_is_str(args_raw) and (not args_raw.strip())))
        else None
    )
    if args_obj is None:
        return False
    flat_ro = _flat_cdx_arg(args_obj, check_proof_conflicts=False)
    if flat_ro is None:
        return False
    flat = flat_ro
    outer_ro_lookup = False
    if "tool_name" in flat or ("name" in flat and ("arguments" in flat or "args" in flat)):
        outer_ro_lookup = bool(_get_str(flat, "agent_uuid") or _get_str(flat, "uuid"))
        nested = _as_json_map(flat.get("arguments") if "arguments" in flat else flat.get("args"))
        if _is_map(nested):
            nested_peeled = _flat_cdx_arg(nested, check_proof_conflicts=False)
            if nested_peeled is not None:
                flat = nested_peeled
    if _coerce_bool_arg(flat.get("force_new")):
        return False
    return bool(
        outer_ro_lookup
        or _get_str(flat, "name")
        or _get_str(flat, "agent_uuid")
        or _get_str(flat, "uuid")
    )


def _resp_is_new_id(resp):
    return bool(resp is not None and resp.get("_positive_mint") is True)


def _resp_binds_uu(resp):
    return bool(
        resp is not None
        and (not resp.get("_non_binding"))
        and (
            resp.get("_positive_mint") is True
            or resp.get("_resumed") is True
            or resp.get("_server_proven_identity") is True
        )
    )


_CODEX_AUTO_INJECT_TOOLS = tuple(sorted(CODEX_REWRITE_SUFFIXES))


def _codex_governance_call_sent_csid(tool_name, raw_args, *, server_hint=None):
    matched_tool = _cdx_gov_suf(tool_name, server_hint)
    if not matched_tool:
        return (False, "", False)
    args_obj = _as_json_map(raw_args)
    if args_obj is None:
        return (True, "", False)

    def _has_proof(m):
        return any(
            (
                _is_str(m.get(pk))
                and bool(m[pk].strip())
                or (m.get(pk) is not None and (not _is_str(m.get(pk))))
                for pk in PROOF_FIELDS
            )
        )

    flat = _flat_cdx_arg(args_obj)
    if flat is None:
        return (True, "", False)
    outer_csid = flat["client_session_id"].strip() if _is_str(flat.get("client_session_id")) else ""
    if matched_tool == "use_tool":
        raw_in_field = flat.get("arguments") if "arguments" in flat else flat.get("args")
        inner_raw = _as_json_map(raw_in_field)
        if inner_raw is None:
            return (True, "", False)
        inner_flat = _flat_cdx_arg(inner_raw)
        if inner_flat is None:
            return (True, "", False)
        inner_csid = (
            inner_flat["client_session_id"].strip()
            if _is_str(inner_flat.get("client_session_id"))
            else ""
        )
        if outer_csid and inner_csid and (outer_csid != inner_csid):
            return (True, "", False)
        inner_has_csid_key = "client_session_id" in inner_raw or "client_session_id" in inner_flat
        return (True, inner_csid if inner_has_csid_key else outer_csid, False)

    def _nested_kw_has_proof(m):
        cur_layer = m
        for _ in range(10):
            if not _is_map(cur_layer) or "kwargs" not in cur_layer:
                return False
            kw_v = cur_layer.get("kwargs")
            if kw_v is None or (_is_str(kw_v) and (not kw_v.strip())):
                return False
            if _is_str(kw_v):
                try:
                    kw_v = json.loads(kw_v)
                except ValueError:
                    return True
            if not _is_map(kw_v):
                return True
            if any((pk in kw_v for pk in PROOF_FIELDS)):
                return True
            cur_layer = kw_v
        return True

    auto_inj = bool(
        matched_tool in _CODEX_AUTO_INJECT_TOOLS
        and (not _has_proof(args_obj))
        and (not _has_proof(flat))
        and (not _nested_kw_has_proof(args_obj))
    )
    return (True, outer_csid, auto_inj)


_CODEX_DIRECT_APP_BASE_KEYS = (
    "agent_uuid",
    "uuid",
    "client_session_id",
    "is_new",
    "bound_identity",
    "raw_governance",
    "credentials_withheld",
    "archived",
    "lineage_rejected",
    "lineage_state",
    "lineage_disposition",
    "rebind_refused",
    "identity_status",
    "identity_assurance",
    "identity_context",
    "resumed",
)
_CODEX_DIRECT_APP_ALL_KEYS = _CODEX_DIRECT_APP_BASE_KEYS + (
    "refused",
    "resume_failed",
    "unbound_reason",
    "surface_context",
)


def _extract_codex_tool_response_text(obj, _depth=0):
    if _depth > 4:
        return obj if _is_str(obj) else ""
    if _depth == 0 and any((_binding_json_is_refused(d) for d in _unwrap_json_text_blocks(obj))):
        return ""
    if _is_str(obj):
        stripped = obj.strip()
        if stripped and stripped[0] in ("{", "["):
            try:
                decoded = json.loads(stripped)
            except (ValueError, RecursionError):
                return obj
            if _is_list(decoded):
                unwrapped_l = _extract_codex_tool_response_text(decoded, _depth + 1)
                return unwrapped_l if unwrapped_l else obj
            if _is_map(decoded):
                if (
                    decoded.get("isError") is True
                    or decoded.get("is_error") is True
                    or "Err" in decoded
                    or _binding_json_is_refused(decoded)
                ):
                    return ""
                str_is_direct_app = any((k in decoded for k in _CODEX_DIRECT_APP_BASE_KEYS))
                str_wrapper_keys = (
                    ("content", "structuredContent", "output", "result")
                    if str_is_direct_app
                    else ("content", "structuredContent", "output", "result", "text")
                )
                if any((k in decoded for k in str_wrapper_keys)):
                    unwrapped_d = _extract_codex_tool_response_text(decoded, _depth + 1)
                    return unwrapped_d if unwrapped_d else obj
        return obj
    if _is_map(obj):
        if (
            obj.get("isError") is True
            or obj.get("is_error") is True
            or "Err" in obj
            or _binding_json_is_refused(obj)
        ):
            return ""
        is_direct_app = any((k in obj for k in _CODEX_DIRECT_APP_ALL_KEYS))
        combined_parts = []
        if is_direct_app:
            try:
                combined_parts.append(
                    json.dumps(
                        {
                            k: v
                            for k, v in obj.items()
                            if k not in ("structuredContent", "content", "output", "result")
                        }
                    )
                )
            except (TypeError, ValueError):
                pass
        if isinstance(obj.get("structuredContent"), (Mapping, list, str)):
            unwrapped_sc = _extract_codex_tool_response_text(obj["structuredContent"], _depth + 1)
            if unwrapped_sc:
                combined_parts.append(unwrapped_sc)
        content = obj.get("content")
        if _is_list(content):
            for it in content:
                if _is_map(it) and _is_str(it.get("text")):
                    p = _extract_codex_tool_response_text(it.get("text"), _depth + 1)
                elif isinstance(it, (Mapping, list, str)):
                    p = _extract_codex_tool_response_text(it, _depth + 1)
                else:
                    p = ""
                if p:
                    combined_parts.append(p)
        elif isinstance(content, (Mapping, str)):
            unwrapped_c = _extract_codex_tool_response_text(content, _depth + 1)
            if unwrapped_c:
                combined_parts.append(unwrapped_c)
        wrapper_keys = ("output", "result") if is_direct_app else ("output", "result", "text")
        for key in wrapper_keys:
            val = obj.get(key)
            if isinstance(val, (str, Mapping, list)):
                unwrapped_v = _extract_codex_tool_response_text(val, _depth + 1)
                if unwrapped_v:
                    combined_parts.append(unwrapped_v)
        if combined_parts:
            return "\n".join(combined_parts)
        try:
            return json.dumps(dict(obj))
        except (TypeError, ValueError):
            return ""
    if _is_list(obj):
        parts = [_extract_codex_tool_response_text(x, _depth + 1) for x in obj]
        return "\n".join((p for p in parts if p))
    return ""


def _binding_json_is_refused(raw_obj):
    canon = raw_obj.get("raw_governance") if _is_map(raw_obj.get("raw_governance")) else {}
    return _onboard_json_is_refused(raw_obj, canon, check_error_fields=False)


def _parse_valid_binding_json_lines(
    text, *, fallback_csid="", allow_empty_csid=False, tool_hint=""
):
    if not text:
        return None
    return _parse_onboard_json_lines_detailed(
        text,
        fallback_csid=fallback_csid,
        allow_bound_identity=tool_hint == "bind_session",
        allow_empty_csid=allow_empty_csid,
        tool_hint=tool_hint,
        strict_error_refusal=False,
    )[0]


def _extract_valid_agy_binding_response(
    entry, transcript_path, *, fallback_csid="", allow_empty_csid=False, tool_hint=""
):
    if entry.get("status") in ("RUNNING", "ERROR") or entry.get("error"):
        return None
    content = str(entry.get("content") or "")
    if not content.strip():
        return None
    is_spilled, spilled_text = _read_agy_full_spilled_text(content, transcript_path)
    if is_spilled:
        if spilled_text is None:
            return None
        effective_content = spilled_text
    else:
        effective_content = content
    for raw_obj in _extract_top_level_json_dicts(effective_content):
        if _binding_json_is_refused(raw_obj):
            return None
    step_ts = _extract_agy_step_timestamp_iso(entry)
    resp = _parse_onboard_json_lines(
        effective_content,
        fallback_csid=fallback_csid,
        allow_bound_identity=tool_hint == "bind_session",
    )
    if resp is not None:
        if step_ts:
            resp["_step_bound_at"] = step_ts
        return resp
    if allow_empty_csid:
        empty_resp = _parse_valid_binding_json_lines(
            effective_content,
            fallback_csid=fallback_csid,
            allow_empty_csid=True,
            tool_hint=tool_hint,
        )
        if empty_resp is not None and step_ts:
            empty_resp["_step_bound_at"] = step_ts
        return empty_resp
    return None


_SIBLING_AMBIGUOUS_TAG = "|sibling_ambiguous"
_EVICTION_TAINT_TAG = "|evicted"


def _pre_auto_cut(
    evt_ts,
    evt_has_subsec,
    *,
    is_auto_origin,
    refusal_cutoff_ts,
    last_target_bind_ts,
    initial_auto_scan=False,
):
    if (
        not is_auto_origin
        or refusal_cutoff_ts is None
        or (last_target_bind_ts is not None and last_target_bind_ts >= refusal_cutoff_ts)
        or (evt_ts is None)
    ):
        return False
    if evt_has_subsec:
        return evt_ts < refusal_cutoff_ts
    floor_cut = float(math.floor(refusal_cutoff_ts))
    if initial_auto_scan:
        return evt_ts <= floor_cut
    return evt_ts < floor_cut


def _is_pos_tgt_gov(raw_out, *, target_agent_uuid, target_csid, input_matched_target_csid):
    if not target_csid:
        return False
    cand_objs = _extract_dead_binding_transport_objs(raw_out)
    if not cand_objs:
        return False
    try:
        from stale_binding import _unwrap_mcp_envelope as _gov_unwrap
    except Exception:
        _gov_unwrap = None
    saw_positive = False
    for obj in cand_objs:
        d = _gov_unwrap(obj) if _gov_unwrap is not None else obj
        if not _is_map(d):
            continue
        if _binding_json_is_refused(d) or d.get("error") or d.get("error_code"):
            return False
        d_bi = d.get("bound_identity") if _is_map(d.get("bound_identity")) else {}
        for cand_u_v in (
            d.get("agent_uuid"),
            d.get("uuid"),
            d_bi.get("agent_uuid"),
            d_bi.get("uuid"),
        ):
            u_s = _clean_str(cand_u_v)
            if u_s and target_agent_uuid and (u_s != target_agent_uuid):
                return False
        for cand_c_v in (
            d.get("client_session_id"),
            d.get("session_key"),
            d_bi.get("client_session_id"),
            d_bi.get("session_key"),
        ):
            c_s = _clean_str(cand_c_v)
            if c_s and c_s != target_csid:
                return False
        resp_u = _clean_str(
            d.get("agent_uuid") or d.get("uuid") or d_bi.get("agent_uuid") or d_bi.get("uuid")
        )
        resp_c = _clean_str(d.get("client_session_id") or d.get("session_key"))
        positive_marker = bool(
            d.get("success") is True
            or d.get("status") in ("ok", "proceed", "guide", "pause", "recorded")
            or _is_str(d.get("verdict"))
            or _is_map(d.get("metrics"))
            or isinstance(d.get("coherence"), (int, float))
        )
        if (
            positive_marker
            and bool(target_agent_uuid and resp_u == target_agent_uuid)
            and (resp_c == target_csid or input_matched_target_csid)
        ):
            saw_positive = True
    return saw_positive


def _csid_sha(val):
    clean = (val or "").strip()
    return _sha_hex(clean, 32) if clean else ""


def _pair_csid_token(val):
    clean = (val or "").strip()
    if not clean:
        return ""
    if clean.startswith("sha256:") and len(clean) == 39:
        return clean[7:]
    return _csid_sha(clean)


_PREFIX_BLOCK_BYTES = 64 * 1024 * 1024


class _HashDeadline(Exception):
    def __init__(self, pos, partial_sha):
        super().__init__("prefix hash deadline exceeded")
        self.pos = pos
        self.partial_sha = partial_sha


class _PrefixVerifyDeferred(Exception):
    def __init__(
        self, next_block, blocks, head_sha="", dirty_before=0, mtime_ns=0, ctime_ns=0, file_size=0
    ):
        super().__init__("prefix block verification deferred")
        self.next_block = next_block
        self.blocks = blocks
        self.head_sha = head_sha
        self.dirty_before = dirty_before
        self.mtime_ns = mtime_ns
        self.ctime_ns = ctime_ns
        self.file_size = file_size


_PREFIX_SHA_MEMO: dict[tuple[int, int, int, int, int], str] = {}
_PREFIX_HASHER_CACHE: dict[tuple[int, int, int, int], tuple[int, Any]] = {}
_REWIND_BLOCKS_MEMO: dict[int, list[str]] = {}
_PREFIX_MEMO_DEPTH = 0


def _combine_block_shas(blocks):
    if not blocks:
        return ""
    if len(blocks) == 1:
        return blocks[0]
    return hashlib.sha256(":".join(blocks).encode("ascii")).hexdigest()[:32]


def _blks_for_off(raw_blocks, offset, expected_sha):
    if offset <= 0 or not expected_sha or expected_sha.startswith("partial:"):
        return None
    b_sz = max(4096, int(_PREFIX_BLOCK_BYTES))
    need = (offset + b_sz - 1) // b_sz
    if (
        _is_list(raw_blocks)
        and len(raw_blocks) == need
        and all((_is_str(x) and len(x) == 32 for x in raw_blocks))
    ):
        if _combine_block_shas(raw_blocks) == expected_sha:
            return list(raw_blocks)
    if need == 1 and len(expected_sha) == 32:
        return [expected_sha]
    return None


def _fd_range_sha256(
    fd, start_pos, end_pos, *, deadline=None, allow_abort=False, allow_immediate_abort=False
):
    if end_pos <= start_pos:
        return ""
    if start_pos == 0 and (not allow_abort):
        return _fd_pref_sha(
            fd, end_pos, deadline=deadline, allow_immediate_abort=allow_immediate_abort
        )
    hasher = hashlib.sha256()
    pos = start_pos
    saw = False
    eff_dl = (
        (deadline if allow_immediate_abort else max(deadline, time.monotonic() + 0.15))
        if deadline is not None
        else None
    )
    min_span = 0 if allow_immediate_abort else 262144 if allow_abort else 4 * 1024 * 1024
    while pos < end_pos:
        if (
            eff_dl is not None
            and (allow_abort or allow_immediate_abort)
            and (pos - start_pos >= min_span)
            and (time.monotonic() >= eff_dl)
        ):
            raise _HashDeadline(
                pos, hasher.copy().hexdigest()[:32] if saw and start_pos == 0 else ""
            )
        step = min(262144, end_pos - pos)
        chunk = _read_range(fd, pos, pos + step)
        if not chunk:
            break
        saw = True
        hasher.update(chunk)
        pos += len(chunk)
        if len(chunk) < step:
            break
    return hasher.hexdigest()[:32] if saw and pos == end_pos else ""


def _fd_pref_sha(fd, end_offset, *, deadline=None, allow_immediate_abort=False):
    if end_offset <= 0:
        return ""
    file_key = None
    memo_key = None
    hasher = hashlib.sha256()
    saw_bytes = False
    pos = 0
    if _PREFIX_MEMO_DEPTH > 0:
        try:
            st = os.fstat(fd)
            if stat.S_ISREG(st.st_mode) and st.st_size >= end_offset:
                file_key = (st.st_dev, st.st_ino, st.st_mtime_ns, st.st_size)
                memo_key = (file_key[0], file_key[1], file_key[2], file_key[3], end_offset)
                hit = _PREFIX_SHA_MEMO.get(memo_key)
                if hit is not None:
                    return hit
                res_entry = _PREFIX_HASHER_CACHE.get(file_key)
                if res_entry is not None and 0 < res_entry[0] <= end_offset:
                    pos = res_entry[0]
                    hasher = res_entry[1].copy()
                    saw_bytes = True
        except OSError:
            file_key = None
            memo_key = None
    eff_dl = (
        (deadline if allow_immediate_abort else max(deadline, time.monotonic() + 0.15))
        if deadline is not None
        else None
    )
    min_abort_pos = 0 if allow_immediate_abort else 4 * 1024 * 1024
    while pos < end_offset:
        if eff_dl is not None and pos >= min_abort_pos and (time.monotonic() >= eff_dl):
            if file_key is not None and saw_bytes and (pos > 0):
                _put_bounded_dict(_PREFIX_HASHER_CACHE, file_key, (pos, hasher.copy()), 16)
            raise _HashDeadline(
                pos, hasher.copy().hexdigest()[:32] if saw_bytes and pos > 0 else ""
            )
        step = min(262144, end_offset - pos)
        chunk = _read_range(fd, pos, pos + step)
        if not chunk:
            break
        saw_bytes = True
        hasher.update(chunk)
        pos += len(chunk)
        if len(chunk) < step:
            break
    digest = hasher.hexdigest()[:32] if saw_bytes else ""
    if memo_key is not None and file_key is not None and digest and (pos == end_offset):
        _put_bounded_dict(_PREFIX_SHA_MEMO, memo_key, digest, 32)
        prev_h = _PREFIX_HASHER_CACHE.get(file_key)
        if prev_h is None or end_offset >= prev_h[0]:
            _put_bounded_dict(_PREFIX_HASHER_CACHE, file_key, (end_offset, hasher.copy()), 16)
    return digest


def _fd_disabled_quick_sha(fd, end_offset, *, deadline=None):
    if end_offset <= 0:
        return ""
    if end_offset <= 65536:
        return _fd_pref_sha(fd, end_offset, deadline=deadline, allow_immediate_abort=True)
    head = _read_range(fd, 0, 32768)
    tail = _read_range(fd, end_offset - 32768, end_offset)
    return (
        f"ht:{hashlib.sha256(head + b':' + tail).hexdigest()[:29]}"
        if len(head) == 32768 and len(tail) == 32768
        else ""
    )


def _dis_sha_ok(fd, end_offset, expected_sha, *, deadline=None):
    if not expected_sha or end_offset <= 0:
        return False
    if expected_sha.startswith("ht:"):
        return (
            end_offset > 65536
            and _fd_disabled_quick_sha(fd, end_offset, deadline=deadline) == expected_sha
        )
    return _fd_pref_sha(fd, end_offset, deadline=deadline) == expected_sha


def _fd_blk_shas(
    fd, end_offset, file_size, *, known_full_blocks=None, deadline=None, allow_partial=True
):
    if end_offset <= 0:
        return ("", [])
    b_sz = max(4096, int(_PREFIX_BLOCK_BYTES))
    num_segs = (end_offset + b_sz - 1) // b_sz
    if num_segs == 1:
        try:
            s0 = _fd_pref_sha(fd, end_offset, deadline=deadline)
        except _HashDeadline as exc:
            if not allow_partial:
                raise
            return (
                f"partial:{exc.pos}:{exc.partial_sha}:{file_size}"
                if 0 < end_offset <= file_size
                else "",
                [],
            )
        return (s0, [s0] if len(s0) == 32 else [])
    full_needed = end_offset // b_sz
    known = list(known_full_blocks or [])
    reused = min(len(known), full_needed)
    out_blocks = known[:reused]
    for b_idx in range(reused, num_segs):
        seg_s = b_idx * b_sz
        seg_e = min(seg_s + b_sz, end_offset)
        try:
            if seg_s == 0:
                seg_sha = _fd_pref_sha(fd, seg_e, deadline=deadline)
            else:
                seg_sha = _fd_range_sha256(
                    fd, seg_s, seg_e, deadline=deadline, allow_abort=b_idx > reused
                )
        except _HashDeadline as exc:
            if not allow_partial:
                raise
            if seg_s == 0:
                return (
                    f"partial:{exc.pos}:{exc.partial_sha}:{file_size}"
                    if 0 < end_offset <= file_size
                    else "",
                    [],
                )
            return (f"partial:0::{file_size}" if 0 < end_offset <= file_size else "", [])
        if len(seg_sha) != 32:
            return ("", [])
        out_blocks.append(seg_sha)
    return (_combine_block_shas(out_blocks), out_blocks)


def _verify_cursor_prefix(
    fd,
    info,
    offset,
    expected_sha,
    *,
    prev_blocks_raw=None,
    next_block_raw=0,
    prev_head_sha="",
    prev_dirty_raw=0,
    prev_mtime_ns=None,
    prev_ctime_ns=None,
    prev_fsize=None,
    deadline=None,
):
    if not expected_sha or offset <= 0:
        return ("mismatch", [])
    if expected_sha.startswith("partial:"):
        return (_cursor_prefix_sha_status(fd, info, offset, expected_sha, deadline=deadline), [])
    blocks = _blks_for_off(prev_blocks_raw, offset, expected_sha)
    if blocks is None:
        return (
            "match"
            if len(expected_sha) == 32
            and _fd_pref_sha(fd, offset, deadline=deadline) == expected_sha
            else "mismatch",
            [],
        )
    b_sz = max(4096, int(_PREFIX_BLOCK_BYTES))
    num_segs = len(blocks)
    start_blk = (
        next_block_raw if _is_int_no_b(next_block_raw) and 0 < next_block_raw < num_segs else 0
    )
    prev_dirty = (
        prev_dirty_raw if _is_int_no_b(prev_dirty_raw) and 0 < prev_dirty_raw <= num_segs else 0
    )
    cur_mtime = int(getattr(info, "st_mtime_ns", 0))
    cur_ctime = int(getattr(info, "st_ctime_ns", 0))
    cur_fsize = int(info.st_size)
    has_prev_meta = bool(
        _is_int_no_b(prev_mtime_ns) and _is_int_no_b(prev_ctime_ns) and _is_int_no_b(prev_fsize)
    )
    inode_unchanged = bool(
        has_prev_meta
        and prev_mtime_ns == cur_mtime
        and (prev_ctime_ns == cur_ctime)
        and (prev_fsize == cur_fsize)
    )
    dirty_before = (
        (prev_dirty if inode_unchanged else max(prev_dirty, start_blk)) if start_blk > 0 else 0
    )
    head_len = min(offset, 65536)
    if start_blk > 0 and len(prev_head_sha) == 32:
        if _fd_range_sha256(fd, 0, head_len) != prev_head_sha:
            return ("mismatch", [])
    req_wrap = min(dirty_before, start_blk)
    order = [(b_idx, "main") for b_idx in range(start_blk, num_segs)] + [
        (b_idx, "req") for b_idx in range(0, req_wrap)
    ]
    for step_i, (b_idx, phase) in enumerate(order):
        if step_i > 0 and deadline is not None and (time.monotonic() >= deadline):
            if phase == "req":
                return ("reverify", [])
            h_sha = prev_head_sha if len(prev_head_sha) == 32 else _fd_range_sha256(fd, 0, head_len)
            raise _PrefixVerifyDeferred(
                b_idx, blocks, h_sha, dirty_before, cur_mtime, cur_ctime, cur_fsize
            )
        seg_s = b_idx * b_sz
        seg_e = min(seg_s + b_sz, offset)
        try:
            seg_sha = _fd_range_sha256(fd, seg_s, seg_e, deadline=deadline, allow_abort=step_i > 0)
        except _HashDeadline:
            if phase == "req":
                return ("reverify", [])
            h_sha = prev_head_sha if len(prev_head_sha) == 32 else _fd_range_sha256(fd, 0, head_len)
            raise _PrefixVerifyDeferred(
                b_idx, blocks, h_sha, dirty_before, cur_mtime, cur_ctime, cur_fsize
            )
        if seg_sha != blocks[b_idx]:
            return ("mismatch", [])
    return ("match", blocks[: offset // b_sz])


def _cursor_prefix_sha_status(fd, info, offset, expected_sha, *, deadline=None):
    if not expected_sha or offset <= 0:
        return "mismatch"
    if expected_sha.startswith("partial:"):
        parts = expected_sha.split(":", 3)
        if len(parts) != 4:
            return "mismatch"
        try:
            hashed_pos = int(parts[1])
            min_sz = int(parts[3])
        except ValueError:
            return "mismatch"
        part_sha = parts[2]
        if not 0 <= hashed_pos < offset <= min_sz <= info.st_size:
            return "mismatch"
        if hashed_pos == 0:
            return "reverify" if part_sha == "" else "mismatch"
        if len(part_sha) == 32 and _fd_pref_sha(fd, hashed_pos, deadline=deadline) == part_sha:
            return "reverify"
        return "mismatch"
    blocks = _blks_for_off(None, offset, expected_sha)
    if blocks is not None and len(blocks) == 1:
        return (
            "match" if _fd_pref_sha(fd, offset, deadline=deadline) == expected_sha else "mismatch"
        )
    if len(expected_sha) == 32 and _fd_pref_sha(fd, offset, deadline=deadline) == expected_sha:
        return "match"
    return "mismatch"


def _file_prefix_tail_blocks(
    transcript_path, end_offset, *, known_full_blocks=None, deadline=None, allow_partial=False
):
    if end_offset <= 0 or not transcript_path:
        return ("", [])
    fd = _open_regular_transcript_fd(transcript_path, check_write_bits=True)
    if fd is None:
        return ("", [])
    try:
        st_p = os.fstat(fd)
        return _fd_blk_shas(
            fd,
            end_offset,
            st_p.st_size,
            known_full_blocks=known_full_blocks,
            deadline=deadline,
            allow_partial=allow_partial,
        )
    except OSError:
        return ("", [])
    finally:
        try:
            os.close(fd)
        except OSError:
            pass


def _file_prefix_tail_sha256(transcript_path, end_offset, *, deadline=None, allow_partial=False):
    return _file_prefix_tail_blocks(
        transcript_path, end_offset, deadline=deadline, allow_partial=allow_partial
    )[0]


def _apply_slot_binding_event(
    resp_info,
    *,
    tool,
    prior_seen_uuid,
    target_agent_uuid="",
    target_client_session_id="",
    prior_tainted=False,
    legacy_identity_resume=False,
):
    if resp_info is None:
        return (False, prior_tainted, prior_seen_uuid, False)
    raw_u = resp_info.get("uuid")
    raw_c = resp_info.get("client_session_id")
    if not _is_str(raw_u) or (raw_c is not None and (not _is_str(raw_c))):
        return (False, prior_tainted, prior_seen_uuid, False)
    cand_uuid = raw_u.strip()
    cand_csid = raw_c.strip() if _is_str(raw_c) else ""
    if not _UUID_RE.fullmatch(cand_uuid):
        return (False, prior_tainted, prior_seen_uuid, False)
    target_csid_tok = _pair_csid_token(target_client_session_id)
    cand_csid_tok = _pair_csid_token(cand_csid)
    target_pair = (
        f"{target_agent_uuid}:{target_csid_tok}"
        if target_agent_uuid and target_client_session_id
        else target_agent_uuid
    )
    had_eviction_tag = prior_seen_uuid.endswith(_EVICTION_TAINT_TAG)
    stripped_evict = (
        prior_seen_uuid[: -len(_EVICTION_TAINT_TAG)] if had_eviction_tag else prior_seen_uuid
    )
    had_sibling_tag = stripped_evict.endswith(_SIBLING_AMBIGUOUS_TAG)
    base_prior_seen = (
        stripped_evict[: -len(_SIBLING_AMBIGUOUS_TAG)] if had_sibling_tag else stripped_evict
    )
    same_uuid_sibling_taint = bool(
        prior_tainted
        and bool(target_client_session_id)
        and (
            had_sibling_tag
            or (
                base_prior_seen.startswith(f"{target_agent_uuid}:")
                and base_prior_seen != target_pair
            )
        )
    )
    is_current_sibling = bool(
        target_agent_uuid
        and target_client_session_id
        and (cand_uuid == target_agent_uuid)
        and bool(cand_csid_tok)
        and (cand_csid_tok != target_csid_tok)
    )
    matches_target = bool(
        target_agent_uuid
        and cand_uuid == target_agent_uuid
        and (
            not target_client_session_id
            or (bool(cand_csid_tok) and cand_csid_tok == target_csid_tok)
            or (
                not cand_csid
                and (not same_uuid_sibling_taint)
                and (not (prior_tainted and had_eviction_tag))
            )
        )
    )
    eff_csid_tok = cand_csid_tok if cand_csid_tok else target_csid_tok if matches_target else ""
    cand_pair = f"{cand_uuid}:{eff_csid_tok}" if target_client_session_id else cand_uuid

    def _tainted_pair(pair, *, preserve_eviction=False):
        base_p = pair
        if base_p.endswith(_EVICTION_TAINT_TAG):
            base_p = base_p[: -len(_EVICTION_TAINT_TAG)]
        if base_p.endswith(_SIBLING_AMBIGUOUS_TAG):
            base_p = base_p[: -len(_SIBLING_AMBIGUOUS_TAG)]
        if same_uuid_sibling_taint or is_current_sibling:
            base_p = f"{base_p}{_SIBLING_AMBIGUOUS_TAG}"
        if preserve_eviction and had_eviction_tag:
            base_p = f"{base_p}{_EVICTION_TAINT_TAG}"
        return base_p

    is_new = resp_info.get("_is_new")
    non_binding = bool(resp_info.get("_non_binding"))
    explicitly_unproven = bool(resp_info.get("_explicitly_unproven"))
    positive_mint = bool(
        not non_binding
        and (
            is_new is True
            or resp_info.get("_positive_mint") is True
            or resp_info.get("_identity_status") == "created"
        )
    )
    if non_binding:
        return (False, prior_tainted, prior_seen_uuid, False)
    if resp_info.get("_lineage_rejected"):
        if target_agent_uuid and (not matches_target):
            return (False, True, _tainted_pair(cand_pair, preserve_eviction=True), False)
        if (
            not prior_tainted
            and positive_mint
            and (tool in {"onboard", "start_session", "identity"})
            and (not target_agent_uuid or matches_target)
        ):
            return (True, False, cand_pair, True)
        return (
            False,
            prior_tainted,
            _tainted_pair(prior_seen_uuid, preserve_eviction=True)
            if prior_tainted
            else base_prior_seen,
            False,
        )
    is_fresh_mint = bool(
        not non_binding
        and (not explicitly_unproven)
        and (
            tool in {"onboard", "start_session"}
            and is_new is not False
            or (tool == "identity" and positive_mint)
        )
    )
    legacy_resume_ok = bool(
        tool == "identity"
        and legacy_identity_resume
        and (not non_binding)
        and (not explicitly_unproven)
        and bool(cand_csid)
    )
    if tool == "identity":
        proven_bind = bool(
            not non_binding
            and (
                positive_mint
                or (not explicitly_unproven and resp_info.get("_server_proven_identity") is True)
                or (legacy_resume_ok and (not (prior_tainted and had_eviction_tag)))
            )
        )
    elif tool == "bind_session":
        proven_bind = bool(
            not non_binding
            and (not explicitly_unproven)
            and (
                not (prior_tainted and had_eviction_tag)
                or not target_client_session_id
                or bool(cand_csid)
            )
            and (
                resp_info.get("_bound_ok") is True
                or (
                    not (prior_tainted and had_eviction_tag)
                    and bool(cand_csid)
                    and (not resp_info.get("_used_fallback_csid"))
                )
            )
        )
    elif prior_tainted:
        proven_bind = bool(
            not non_binding
            and (
                positive_mint
                or (not explicitly_unproven and resp_info.get("_server_proven_identity") is True)
            )
        )
    else:
        proven_bind = bool(
            not non_binding
            and (not explicitly_unproven)
            and (is_fresh_mint or resp_info.get("_server_proven_identity") is True)
        )
    if target_agent_uuid:
        if not matches_target:
            if not (proven_bind or legacy_resume_ok) and tool == "identity":
                return (
                    False,
                    prior_tainted,
                    _tainted_pair(prior_seen_uuid, preserve_eviction=True)
                    if prior_tainted
                    else base_prior_seen,
                    False,
                )
            return (False, True, _tainted_pair(cand_pair, preserve_eviction=True), False)
        if not proven_bind:
            return (
                False,
                prior_tainted,
                _tainted_pair(prior_seen_uuid, preserve_eviction=True)
                if prior_tainted
                else base_prior_seen,
                False,
            )
        if (
            is_fresh_mint
            or (tool == "bind_session" and base_prior_seen != target_pair and (not prior_tainted))
            or (base_prior_seen and base_prior_seen != target_pair and (not prior_tainted))
        ):
            return (True, False, cand_pair, True)
        return (False, False, cand_pair, True)
    if not proven_bind:
        return (False, prior_tainted, prior_seen_uuid, False)
    if is_fresh_mint:
        return (True, False, cand_pair, True)
    if base_prior_seen and cand_pair != base_prior_seen:
        return (True, False, cand_pair, True)
    return (False, False, cand_pair or base_prior_seen, True)


def _apply_bind_evt(
    resp_info,
    *,
    tool,
    evt_ts,
    evt_has_subsec,
    is_auto_origin,
    refusal_cutoff_ts,
    initial_auto_scan,
    bind_ts,
    seen_bound_uuid,
    target_agent_uuid,
    target_client_session_id,
    foreign_tainted,
    awaiting_in_delta_bind,
    last_target_bind_ts,
    auto_cut_ts,
    ever_active,
    had_prior_seen,
    legacy_identity_resume,
    on_pre_foreign,
    on_bind_change,
):
    if _pre_auto_cut(
        evt_ts,
        evt_has_subsec,
        is_auto_origin=is_auto_origin,
        refusal_cutoff_ts=refusal_cutoff_ts,
        last_target_bind_ts=last_target_bind_ts,
        initial_auto_scan=initial_auto_scan,
    ):
        if resp_info is None:
            return (
                False,
                foreign_tainted,
                seen_bound_uuid,
                awaiting_in_delta_bind,
                last_target_bind_ts,
                auto_cut_ts,
                ever_active,
                False,
            )
        cu = _clean_str((resp_info or {}).get("uuid") or (resp_info or {}).get("agent_uuid"))
        cc = _get_str(resp_info or {}, "client_session_id")
        if not (
            target_agent_uuid
            and cu == target_agent_uuid
            and (not target_client_session_id or cc == target_client_session_id)
        ):
            on_pre_foreign()
            return (
                False,
                foreign_tainted,
                seen_bound_uuid,
                awaiting_in_delta_bind,
                last_target_bind_ts,
                _adv_auto_cut(auto_cut_ts, refusal_cutoff_ts, initial_auto_scan),
                ever_active,
                False,
            )
    was_t, was_aw = (foreign_tainted, awaiting_in_delta_bind)
    changed, foreign_tainted, seen_bound_uuid, confirmed = _apply_slot_binding_event(
        resp_info,
        tool=tool,
        prior_seen_uuid=seen_bound_uuid,
        target_agent_uuid=target_agent_uuid,
        target_client_session_id=target_client_session_id,
        prior_tainted=foreign_tainted,
        legacy_identity_resume=legacy_identity_resume,
    )
    est = bool(
        confirmed
        and (
            changed
            or was_t
            or was_aw
            or (
                not had_prior_seen
                and (bind_ts is None or (evt_ts is not None and bind_ts >= evt_ts))
            )
        )
    )
    on_bind_change(changed, foreign_tainted, est, was_t, was_aw, ever_active)
    if est and evt_ts is not None:
        last_target_bind_ts = (
            evt_ts if last_target_bind_ts is None else max(last_target_bind_ts, evt_ts)
        )
    if confirmed:
        ever_active = True
        awaiting_in_delta_bind = False
    return (
        est,
        foreign_tainted,
        seen_bound_uuid,
        awaiting_in_delta_bind,
        last_target_bind_ts,
        auto_cut_ts,
        ever_active,
        confirmed,
    )


def _cdx_cmd_prefilt(raw_cmd):
    if _is_str(raw_cmd):
        return raw_cmd if _TEST_PREFILTER.search(raw_cmd[:MAX_HEREDOC_INPUT_CHARS]) else None
    if _is_list(raw_cmd) and raw_cmd and all((_is_str(part) for part in raw_cmd)):
        if (
            len(raw_cmd) >= 3
            and raw_cmd[1] in {"-c", "-lc"}
            and (raw_cmd[0].rsplit("/", 1)[-1] in {"sh", "bash", "zsh", "dash", "ksh"})
        ):
            return (
                list(raw_cmd)
                if _TEST_PREFILTER.search(raw_cmd[2][:MAX_HEREDOC_INPUT_CHARS])
                else None
            )
        if any((_TEST_PREFILTER.search(part[:1024]) for part in raw_cmd[:16])):
            return list(raw_cmd)
    return None


def _compact_test_output_preserving_evidence(text):
    if len(text) <= MAX_OUTPUT_TAIL_CHARS:
        return text
    cut = max(0, len(text) - (MAX_OUTPUT_TAIL_CHARS - 1024))
    nl = text.find("\n", cut)
    if 0 <= nl < len(text) - 1:
        split_at = nl + 1
    elif nl == len(text) - 1:
        pnl = text.rfind("\n", 0, nl)
        split_at = pnl + 1 if pnl >= 0 else 0
    else:
        pnl = text.rfind("\n", 0, cut)
        split_at = pnl + 1 if pnl >= 0 else 0
    if split_at <= 0:
        c1 = _ANSI_ESCAPE_RE.sub("", text[:MAX_HEREDOC_INPUT_CHARS])
        ev1 = []
        if "__UNITARES_OUTPUT_PREFIX_OVERFLOW__" in c1:
            ev1.append("__UNITARES_OUTPUT_PREFIX_OVERFLOW__")
        for ms in _SUMMARY.finditer(c1):
            ev1.append(ms.group(0).strip()[:240])
            if len(ev1) >= 4:
                break
        for mf in _PYTEST_FAILURE_EVIDENCE.finditer(c1):
            ls = c1.rfind("\n", 0, mf.start()) + 1
            le = c1.find("\n", mf.end())
            ev1.append(c1[ls : len(c1) if le < 0 else le].strip()[:240])
            if len(ev1) >= 6:
                break
        h1 = "\n".join(ev1) + "\n" if ev1 else ""
        return h1 + text[-(MAX_OUTPUT_TAIL_CHARS - len(h1)) :]
    pre = text[:split_at]
    tail = text[split_at:]
    ev = []
    seen_fail_files = set()
    overflowed_ev = False
    if "__UNITARES_OUTPUT_PREFIX_OVERFLOW__" in pre[:1024]:
        overflowed_ev = True
    pos = 0
    lim = min(len(pre), 8 * 1024 * 1024)
    while pos < lim:
        end = min(lim, pos + 262144)
        if end < lim:
            cnl = pre.rfind("\n", pos, end)
            if cnl >= pos:
                end = cnl + 1
        chk = _ANSI_ESCAPE_RE.sub("", pre[pos:end])
        if "__UNITARES_OUTPUT_PREFIX_OVERFLOW__" in chk:
            overflowed_ev = True
        for ms in _SUMMARY.finditer(chk):
            if len(ev) < 36:
                ev.append(ms.group(0).strip()[:240])
            else:
                overflowed_ev = True
        for mf in _PYTEST_FAILED_NODE_RE.finditer(chk):
            pc = mf.group(4) or mf.group(6)
            if pc is not None and ("F" not in pc and "E" not in pc):
                continue
            fp = (
                (mf.group(1) or mf.group(2) or mf.group(3) or mf.group(5) or "")
                .strip()
                .replace("\\", "/")
            )
            if fp and fp not in seen_fail_files:
                if len(seen_fail_files) < 32:
                    seen_fail_files.add(fp)
                    ln = chk[
                        chk.rfind("\n", 0, mf.start()) + 1 : len(chk)
                        if chk.find("\n", mf.end()) < 0
                        else chk.find("\n", mf.end())
                    ].strip()[:240]
                    if ln not in ev:
                        ev.append(ln)
                else:
                    overflowed_ev = True
        if not seen_fail_files and len(ev) < 6:
            for mf2 in _PYTEST_FAILURE_EVIDENCE.finditer(chk):
                ln = chk[
                    chk.rfind("\n", 0, mf2.start()) + 1 : len(chk)
                    if chk.find("\n", mf2.end()) < 0
                    else chk.find("\n", mf2.end())
                ].strip()[:240]
                if ln not in ev:
                    ev.append(ln)
                if len(ev) >= 6:
                    break
        pos = end
    if len(pre) > lim:
        overflowed_ev = True
    if overflowed_ev:
        ev.insert(0, "__UNITARES_OUTPUT_PREFIX_OVERFLOW__")
    if not ev:
        return text[-MAX_OUTPUT_TAIL_CHARS:]
    hdr = "\n".join(ev) + "\n"
    return (
        hdr + tail
        if len(hdr) + len(tail) <= MAX_OUTPUT_TAIL_CHARS
        else hdr + tail[-(MAX_OUTPUT_TAIL_CHARS - len(hdr)) :]
    )


def _codex_command_output_and_cache_flags(item):
    agg = item.get("aggregated_output")
    if _is_str(agg) and agg:
        full = agg
    else:
        parts = [
            str(item.get(key))
            for key in ("stdout", "stderr", "output")
            if _is_str(item.get(key)) and item.get(key)
        ]
        full = "\n".join(parts)
    head_clean = _ANSI_ESCAPE_RE.sub("", full[:8192])
    hit = bool(_TEST_CACHE_HIT_RE.search(head_clean))
    miss = bool(_TEST_CACHE_MISS_RE.search(head_clean))
    return (_compact_test_output_preserving_evidence(full), hit, miss)


def _push_unique(seq, item, cap):
    if item in seq:
        seq.remove(item)
    seq.append(item)
    if len(seq) > cap:
        del seq[:-cap]


def _put_bounded_dict(mapping, key, val, cap):
    mapping[key] = val
    while len(mapping) > cap:
        mapping.pop(next(iter(mapping)))


_CODEX_BIND_GAP_MARKERS = (
    b"task_started",
    b"item_started",
    b"start_session",
    b"onboard",
    b"bind_session",
    b"identity",
    b"use_tool",
    b"mcp_tool_call",
    b"McpToolCall",
    b"mcp_tool_call_output",
    b"function_call_output",
    b"custom_tool_call",
    b"custom_tool_call_output",
    *(s.encode("utf-8") for s in sorted(_AGY_GOVERNANCE_SERVERS)),
    *(t.encode("utf-8") for t in _CODEX_AUTO_INJECT_TOOLS),
)
_AGY_ONBOARD_GAP_MARKERS = (
    b"start_session",
    b"onboard",
    b"bind_session",
    b"identity",
    b"use_tool",
    b"call_mcp_tool",
    *(s.encode("utf-8") for s in sorted(_AGY_GOVERNANCE_SERVERS)),
)
_CODEX_TEST_GAP_MARKERS = (b"pytest", b"py.test", b"test-cache.sh")


def _chunk_gap_ln(fd, gap_start, gap_end, *, deadline, has_overflow_marker, partial_at_eof):
    scan_limit = min(gap_end, gap_start + MAX_GAP_BIND_SCAN_BYTES)
    lines_out = []
    cur = gap_start
    scanned_end = gap_start
    rem = b""
    rem_overflow = False
    rem_head = b""
    rem_marked = False
    max_single_line_buf = 8 * 1024 * 1024
    while cur < scan_limit or (scanned_end == gap_start and cur < gap_end):
        if deadline is not None and time.monotonic() >= (
            deadline if cur == gap_start else deadline - 0.02
        ):
            return (lines_out, scanned_end, False)
        chunk_end = min(scan_limit if cur < scan_limit else gap_end, cur + GAP_SCAN_CHUNK_BYTES)
        chunk = _read_range(fd, cur, chunk_end)
        if not chunk:
            if partial_at_eof:
                scanned_end = cur
            break
        cur = chunk_end
        if rem_overflow:
            nl_pos = chunk.find(b"\n")
            window_check = rem[-64:] + (chunk[:nl_pos] if nl_pos >= 0 else chunk)
            if not rem_marked and has_overflow_marker(window_check):
                rem_marked = True
            if nl_pos < 0:
                rem = window_check[-64:]
                if cur == gap_end:
                    return (lines_out, scanned_end, not partial_at_eof)
                continue
            ov_end = cur - len(chunk) + nl_pos + 1
            is_bad = (
                not rem_head.lstrip().startswith(b"{")
                or not window_check.rstrip().endswith(b"}")
                or rem_marked
            )
            lines_out.append((scanned_end, ov_end, b"", is_bad))
            scanned_end = ov_end
            rem = b""
            rem_overflow = False
            rem_head = b""
            rem_marked = False
            after_nl = chunk[nl_pos + 1 :]
            if not after_nl:
                if scanned_end > gap_start and cur >= scan_limit:
                    break
                continue
            buf = after_nl
        else:
            buf = rem + chunk
        parts = buf.split(b"\n")
        has_partial = (
            not buf.endswith(b"\n")
            if partial_at_eof
            else cur < gap_end and (not buf.endswith(b"\n"))
        )
        rem = parts.pop() if has_partial else b""
        if len(rem) > max_single_line_buf:
            rem_overflow = True
            rem_head = rem[:64]
            rem_marked = has_overflow_marker(rem)
            rem = rem[-64:]
        if not has_partial and parts and (parts[-1] == b""):
            parts.pop()
        for raw_line in parts:
            l_start = scanned_end
            scanned_end = l_start + len(raw_line) + 1
            lines_out.append((l_start, scanned_end, raw_line, False))
    return (lines_out, min(scanned_end, gap_end), False)


def _scan_cdx_gap(fd, gap_start, gap_end, *, deadline=None):
    if gap_end <= gap_start:
        return ([], gap_end, False)
    raw_lines, scanned_end, _eof_ov = _chunk_gap_ln(
        fd,
        gap_start,
        gap_end,
        deadline=deadline,
        has_overflow_marker=lambda w: any((m in w for m in _CODEX_BIND_GAP_MARKERS)),
        partial_at_eof=True,
    )
    rows = []
    saw_corrupt = False
    for l_start, l_end, raw_line, ov_bad in raw_lines:
        if ov_bad:
            saw_corrupt = True
            rows.append((l_start, l_end, {"__corrupt_jsonl__": True}))
            continue
        stripped = raw_line.strip()
        if not stripped:
            continue
        if not (stripped.startswith(b"{") and stripped.endswith(b"}")):
            saw_corrupt = True
            rows.append((l_start, l_end, {"__corrupt_jsonl__": True}))
            continue
        is_bind_or_turn = any((m in raw_line for m in _CODEX_BIND_GAP_MARKERS))
        is_test_cmd = b"CommandExecution" in raw_line and any(
            (tm in raw_line for tm in _CODEX_TEST_GAP_MARKERS)
        )
        is_test_edit = (
            b"apply_patch" in raw_line
            or b"FileChange" in raw_line
            or b"function_call_output" in raw_line
            or (b"custom_tool_call_output" in raw_line)
            or (
                b"CommandExecution" in raw_line
                and (b"test" in raw_line or b"TEST" in raw_line or b"conftest" in raw_line)
            )
        )
        if not is_bind_or_turn and (not is_test_cmd) and (not is_test_edit):
            continue
        try:
            parsed = json.loads(stripped)
        except (ValueError, RecursionError):
            saw_corrupt = True
            rows.append((l_start, l_end, {"__corrupt_jsonl__": True}))
            continue
        if _is_dict(parsed):
            rows.append((l_start, l_end, parsed))
        else:
            saw_corrupt = True
            rows.append((l_start, l_end, {"__corrupt_jsonl__": True}))
    return (rows, scanned_end, saw_corrupt)


def _scan_agy_gap(fd, gap_start, gap_end, *, deadline=None):
    if gap_end <= gap_start:
        return ([], gap_end, False)

    def _has_agy_marker(w):
        return (
            b"PLANNER_RESPONSE" in w
            or b"GENERIC" in w
            or b"USER_INPUT" in w
            or (b"SYSTEM_MESSAGE" in w)
            or any((m in w for m in _AGY_ONBOARD_GAP_MARKERS))
            or any((tm in w for tm in _CODEX_TEST_GAP_MARKERS))
        )

    raw_lines, line_offset, eof_ov = _chunk_gap_ln(
        fd,
        gap_start,
        gap_end,
        deadline=deadline,
        has_overflow_marker=_has_agy_marker,
        partial_at_eof=False,
    )
    entries = []
    capture_batch = False
    for l_start, l_end, raw_line, ov_bad in raw_lines:
        if ov_bad:
            return (entries, gap_end, True)
        if not raw_line:
            continue
        stripped = raw_line.strip()
        if not stripped:
            continue
        if not (stripped.startswith(b"{") and stripped.endswith(b"}")):
            return (entries, gap_end, True)
        is_turn_or_sys = b"USER_INPUT" in raw_line or b"SYSTEM_MESSAGE" in raw_line
        is_edit_cand = any((et.encode("utf-8") in raw_line for et in _AGY_TEST_EDIT_TOOLS)) or (
            b"run_command" in raw_line
            and (b"test" in raw_line or b"TEST" in raw_line or b"conftest" in raw_line)
        )
        is_planner_cand = b"PLANNER_RESPONSE" in raw_line and (
            any((m in raw_line for m in _AGY_ONBOARD_GAP_MARKERS))
            or is_edit_cand
            or (
                b"run_command" in raw_line
                and any((tm in raw_line for tm in _CODEX_TEST_GAP_MARKERS))
            )
        )
        if not capture_batch and (not is_planner_cand) and (not is_turn_or_sys):
            continue
        try:
            ent = json.loads(stripped)
        except (ValueError, RecursionError):
            return (entries, gap_end, True)
        if not _is_dict(ent):
            return (entries, gap_end, True)
        stype = ent.get("type")
        if stype == "PLANNER_RESPONSE":
            has_ob = bool(_agy_driver_onboard_call_meta(ent))
            has_gov = False
            has_test_rc = False
            rc_list = ent.get("tool_calls")
            if not has_ob and _is_list(rc_list):
                for rc in rc_list:
                    if _is_map(rc) and _agy_governance_call_sent_csid(rc)[0]:
                        has_gov = True
                        break
                    if _is_dict(rc):
                        rc_nm = _get_str(rc, "name")
                        if rc_nm in _AGY_TEST_EDIT_TOOLS:
                            has_test_rc = True
                            break
                        if rc_nm == "run_command":
                            rargs = rc.get("args") if _is_map(rc.get("args")) else {}
                            rcmd = _unwrap_agy_arg_string(rargs.get("CommandLine"))
                            if _is_str(rcmd) and (
                                _TEST_PREFILTER.search(rcmd[:MAX_HEREDOC_INPUT_CHARS])
                                or "test" in rcmd[:MAX_HEREDOC_INPUT_CHARS].lower()
                                or "conftest" in rcmd[:MAX_HEREDOC_INPUT_CHARS].lower()
                            ):
                                has_test_rc = True
                                break
            if has_ob or has_gov or has_test_rc:
                capture_batch = True
                entries.append((l_start, l_end, ent))
            else:
                if capture_batch:
                    entries.append((l_start, l_end, ent))
                capture_batch = False
        elif capture_batch:
            entries.append((l_start, l_end, ent))
            if stype not in ("GENERIC", "SYSTEM_MESSAGE"):
                capture_batch = False
        elif stype in ("USER_INPUT", "SYSTEM_MESSAGE"):
            entries.append((l_start, l_end, ent))
    if eof_ov:
        return (entries, gap_end, True)
    return (entries, line_offset, False)


_PREFIX_VERIFY_KEYS = (
    "prefix_verify_next_block",
    "prefix_verify_head_sha",
    "prefix_verify_dirty_before",
    "prefix_verify_mtime_ns",
    "prefix_verify_ctime_ns",
    "prefix_verify_fsize",
)


def _fin_dis_cursor(
    st_dict,
    *,
    is_cgs,
    skip_wm,
    prev_pend_eof,
    prev_inc,
    dis_skip_until,
    fsize,
    dis_fsize,
    dis_sha,
    previous,
    dirty_shas,
    rev_floor,
    dirty_ts=None,
):
    cur_off = st_dict.get("offset", 0)
    dis_inc = (
        bool(is_cgs or not _is_int(cur_off) or cur_off < fsize)
        if skip_wm or prev_pend_eof
        else bool(
            prev_inc
            and (
                is_cgs
                or (dis_skip_until > 0 and (not _is_int(cur_off) or cur_off < dis_skip_until))
            )
        )
    )
    keep_fp = bool(dis_inc or dis_skip_until > 0)
    st_dict["disabled_scan_incomplete"] = dis_inc
    st_dict["disabled_pending_eof"] = False
    st_dict["disabled_file_size"] = dis_fsize if keep_fp else 0
    st_dict["disabled_tail_sha256"] = dis_sha if keep_fp else ""
    if "last_folded_disabled_marker_id" in previous:
        st_dict["last_folded_disabled_marker_id"] = previous["last_folded_disabled_marker_id"]
    st_dict["dirty_test_shas"] = [] if st_dict.get("foreign_tainted") else dirty_shas[-64:]
    if dirty_ts is not None:
        st_dict["dirty_edit_ts"] = (
            {}
            if st_dict.get("foreign_tainted")
            else {k: list(dirty_ts[k]) for k in st_dict["dirty_test_shas"] if k in dirty_ts}
        )
    if rev_floor > 0 and _is_int(cur_off) and (cur_off < rev_floor):
        st_dict["reverify_cmd_floor"] = rev_floor
    else:
        st_dict.pop("reverify_cmd_floor", None)
    for pv_k in _PREFIX_VERIFY_KEYS:
        st_dict.pop(pv_k, None)
    return cur_off


def _set_cursor_sha_pair(st_dict, sha_v, blks_v):
    st_dict["cursor_prefix_sha256"] = sha_v
    if blks_v:
        st_dict["cursor_block_shas"] = blks_v
    else:
        st_dict.pop("cursor_block_shas", None)


def _build_st_base(
    *,
    info,
    off,
    dis_skip,
    cold_key,
    cold_gap,
    completed,
    trim,
    awaiting_delta,
    last_bind_ts,
    auto_cut_ts,
    seen_uuid,
    foreign_tainted,
    scan_inc,
    extra,
):
    base = {
        "schema_version": SCHEMA_VERSION,
        "inode": info.st_ino,
        "device": info.st_dev,
        "offset": off,
        "disabled_skip_until_offset": dis_skip,
        cold_key: cold_gap,
        "completed": completed[-MAX_COMPLETED_TEST_IDS:] if trim else completed,
        "awaiting_in_delta_bind": awaiting_delta,
        "last_target_bind_ts": last_bind_ts,
        "auto_origin_cmd_cutoff_ts": auto_cut_ts,
        "seen_bound_uuid": seen_uuid,
        "foreign_tainted": foreign_tainted,
        "scan_incomplete": scan_inc,
    }
    base.update(extra)
    return base


def _fin_cursor_sha(
    st_dict,
    *,
    cur_off,
    same,
    prev_off,
    prev_sha,
    prev_valid_blocks,
    verified_full_blocks,
    compute_fn,
):
    if "cursor_prefix_sha256" in st_dict:
        return
    b_sz = max(4096, int(_PREFIX_BLOCK_BYTES))
    if (
        same
        and _is_int(cur_off)
        and (cur_off == prev_off)
        and (len(prev_sha) == 32)
        and (prev_valid_blocks is not None)
    ):
        _set_cursor_sha_pair(st_dict, prev_sha, prev_valid_blocks)
    elif _is_int(cur_off) and cur_off > 0:
        known = (
            verified_full_blocks if same and cur_off >= len(verified_full_blocks) * b_sz else None
        )
        sha_out, blks_out = compute_fn(cur_off, known)
        _set_cursor_sha_pair(st_dict, sha_out, blks_out)
    else:
        _set_cursor_sha_pair(st_dict, "", None)


def _has_for_gov_u(raw_obj, target_u):
    if not target_u:
        return False
    for g_obj in _unwrap_json_text_blocks(raw_obj):
        g_bi = g_obj.get("bound_identity") if _is_map(g_obj.get("bound_identity")) else {}
        g_u = _clean_str(g_bi.get("agent_uuid") or g_obj.get("agent_uuid"))
        if (
            g_u
            and _UUID_RE.fullmatch(g_u)
            and (g_u != target_u)
            and ("verdict" in g_obj or "bound_identity" in g_obj or "continuity_health" in g_obj)
        ):
            return True
    return False


def _load_edit_ts(previous, dirty_list):
    raw_m = previous.get("dirty_edit_ts")
    out_m = {}
    if _is_map(raw_m) and dirty_list:
        d_set = set(dirty_list)
        for dk, dv in raw_m.items():
            if (
                dk in d_set
                and _is_list(dv)
                and (len(dv) == 2)
                and _is_number(dv[0])
                and _is_number(dv[1])
            ):
                out_m[dk] = [float(dv[0]), float(dv[1])]
    return out_m


def _is_test_probe(cmd_m, out_s, ec_s, home_p=None):
    pv = classify_test_command(
        command=cmd_m, output=out_s, exit_code=ec_s, slot="", home=home_p, apply_ledger=False
    )
    return bool(pv.get("emit") in ("test_passed", "test_failed") or pv.get("kind") is not None)


def _adv_auto_cut(cur_cut, refusal_cutoff_ts, initial_auto_scan):
    if refusal_cutoff_ts is None:
        return cur_cut
    eff = (
        refusal_cutoff_ts + 1e-06
        if initial_auto_scan and refusal_cutoff_ts == math.floor(refusal_cutoff_ts)
        else refusal_cutoff_ts
    )
    return eff if cur_cut is None else max(cur_cut, eff)


def _is_dead_bind(dead_objs, cached_csid, input_matches):
    if not dead_objs:
        return False
    try:
        from stale_binding import classify_dead_binding_response as _cls_dead
    except Exception:
        return False
    return any(
        (
            _cls_dead(d_obj, cached_csid=cached_csid, input_matches_cached_csid=input_matches)
            is not None
            for d_obj in dead_objs
        )
    )


def _load_coll_state(
    previous,
    *,
    same,
    prev_offset,
    rev_floor,
    identity_changed,
    cold_flag_key,
    target_agent_uuid,
    target_client_session_id,
    awaiting_requires_same,
):
    reverify_bof = bool(same and prev_offset == 0 and (rev_floor > 0))
    keep_binding = not identity_changed and (not reverify_bof)
    completed = (
        [str(x) for x in previous.get("completed", [])][-MAX_COMPLETED_TEST_IDS:]
        if _is_list(previous.get("completed"))
        else []
    )
    dirty_t_shas = (
        [str(x) for x in previous.get("dirty_test_shas", []) if _is_str(x) and ":" in x][-64:]
        if same
        and keep_binding
        and (not previous.get("foreign_tainted"))
        and _is_list(previous.get("dirty_test_shas"))
        else []
    )
    seen_bound_uuid = str(previous.get("seen_bound_uuid") or "") if keep_binding else ""
    foreign_tainted = bool(previous.get("foreign_tainted")) if keep_binding else False
    scan_incomplete = bool(same and keep_binding and (previous.get("scan_incomplete") is True))
    raw_bts = previous.get("last_target_bind_ts") if keep_binding else None
    last_target_bind_ts = float(raw_bts) if _is_number(raw_bts) else None
    raw_acut = previous.get("auto_origin_cmd_cutoff_ts") if keep_binding else None
    auto_cut = float(raw_acut) if _is_number(raw_acut) else None
    awaiting_prev_ok = same if awaiting_requires_same else not reverify_bof
    awaiting_in_delta_bind = bool(
        identity_changed or (awaiting_prev_ok and previous.get("awaiting_in_delta_bind") is True)
    )
    is_cold = bool(
        not same or (prev_offset == 0 and rev_floor == 0) or previous.get(cold_flag_key) is True
    )
    initial_auto_scan = bool(is_cold or identity_changed)
    ever_active = bool(
        not awaiting_in_delta_bind
        and (not foreign_tainted)
        and (
            (prev_offset > 0 or rev_floor > 0)
            and same
            and (not identity_changed)
            and (previous.get(cold_flag_key) is not True)
            or (
                bool(target_agent_uuid and target_client_session_id)
                and seen_bound_uuid
                == f"{target_agent_uuid}:{_pair_csid_token(target_client_session_id)}"
            )
        )
    )
    return (
        reverify_bof,
        completed,
        dirty_t_shas,
        seen_bound_uuid,
        foreign_tainted,
        scan_incomplete,
        last_target_bind_ts,
        auto_cut,
        awaiting_in_delta_bind,
        is_cold,
        initial_auto_scan,
        ever_active,
    )


def _is_sub_rebind(
    sub_map,
    *,
    tool_s,
    req_sha,
    readonly_lookup,
    target_agent_uuid,
    target_csid,
    cand,
    parse_empty_fn,
    allow_empty_uuid_fallback=False,
):
    resp_sha = _csid_sha(str(cand.get("client_session_id") or "")) if cand is not None else ""
    resp_u = _get_str(cand, "uuid") if cand is not None else ""
    if req_sha:
        exp_u = sub_map.get(req_sha)
        if not exp_u:
            if tool_s in ("bind_session", "identity") and (
                not target_csid or req_sha != _csid_sha(target_csid)
            ):
                rot_c = (
                    cand
                    if cand is not None
                    else parse_empty_fn()
                    if tool_s == "bind_session"
                    else None
                )
                rot_u = _get_str(rot_c or {}, "uuid")
                rot_ok = bool(
                    rot_c is not None
                    and (
                        rot_c.get("_bound_ok") is True
                        if tool_s == "bind_session"
                        else rot_c.get("_server_proven_identity") is True and (not readonly_lookup)
                    )
                )
                if (
                    rot_ok
                    and rot_c is not None
                    and (not rot_c.get("_non_binding"))
                    and (not rot_c.get("_explicitly_unproven"))
                    and (rot_c.get("_positive_mint") is not True)
                    and rot_u
                    and (not target_agent_uuid or rot_u != target_agent_uuid)
                    and (rot_u in set(sub_map.values()))
                    and (cand is None or resp_sha == req_sha)
                ):
                    sub_map[req_sha] = rot_u
                    return True
            return False
        if cand is not None:
            return bool(resp_sha == req_sha and resp_u == exp_u)
        emp_c = parse_empty_fn()
        return bool(emp_c is None or _get_str(emp_c, "uuid") == exp_u)
    if cand is not None and resp_sha in sub_map and (resp_u == sub_map[resp_sha]):
        return True
    if allow_empty_uuid_fallback and tool_s in {"bind_session", "identity"}:
        emp_u = parse_empty_fn()
        if emp_u is not None and _get_str(emp_u, "uuid") in set(sub_map.values()):
            return True
    return False


def _init_tx_cursor(
    fd,
    info,
    previous,
    *,
    skip_watermark_only,
    cold_flag_key,
    cold_spans_key,
    max_cold_spans,
    deadline,
):
    ver_ok = ("schema_version" not in previous) or (previous.get("schema_version") == SCHEMA_VERSION)
    same = (
        ver_ok
        and previous.get("inode") == info.st_ino
        and previous.get("device") == info.st_dev
    )
    off = previous.get("offset", 0) if same else 0
    if not _is_int(off) or off < 0 or off > info.st_size:
        off, same = (0, False)
    raw_rev = previous.get("reverify_cmd_floor", 0) if same else 0
    rev_floor = raw_rev if _is_int_no_b(raw_rev) and 0 < raw_rev <= info.st_size else 0
    prev_sha = (
        str(previous.get("cursor_prefix_sha256") or "")
        if _is_str(previous.get("cursor_prefix_sha256"))
        else ""
    )
    verified_blocks = []
    prev_valid_blocks = None
    if same and off > 0 and ("cursor_prefix_sha256" in previous or prev_sha):
        sha_st, verified_blocks = _verify_cursor_prefix(
            fd,
            info,
            off,
            prev_sha,
            prev_blocks_raw=previous.get("cursor_block_shas"),
            next_block_raw=previous.get("prefix_verify_next_block", 0),
            prev_head_sha=str(previous.get("prefix_verify_head_sha") or ""),
            prev_dirty_raw=previous.get("prefix_verify_dirty_before", 0),
            prev_mtime_ns=previous.get("prefix_verify_mtime_ns"),
            prev_ctime_ns=previous.get("prefix_verify_ctime_ns"),
            prev_fsize=previous.get("prefix_verify_fsize"),
            deadline=deadline,
        )
        if sha_st == "mismatch":
            off, same, rev_floor, verified_blocks = (0, False, 0, [])
        elif sha_st == "reverify":
            rev_floor = max(rev_floor, off)
            off, verified_blocks = (0, [])
        else:
            prev_valid_blocks = _blks_for_off(previous.get("cursor_block_shas"), off, prev_sha)
    prev_dis_inc = bool(previous.get("disabled_scan_incomplete") is True)
    prev_dis_pend = bool(previous.get("disabled_pending_eof") is True)
    raw_df = previous.get("disabled_file_size", 0)
    prev_dis_fsize = raw_df if _is_int_no_b(raw_df) and raw_df > 0 else 0
    prev_dis_sha = (
        str(previous.get("disabled_tail_sha256") or "")
        if _is_str(previous.get("disabled_tail_sha256"))
        else ""
    )
    raw_any_dis = previous.get("disabled_skip_until_offset", 0)
    had_prior_dis = bool(
        prev_dis_fsize > 0
        or prev_dis_inc
        or prev_dis_pend
        or (_is_int_no_b(raw_any_dis) and raw_any_dis > 0)
    )
    if (
        same
        and prev_dis_fsize > 0
        and prev_dis_sha
        and (
            info.st_size < prev_dis_fsize
            or not _dis_sha_ok(fd, prev_dis_fsize, prev_dis_sha, deadline=deadline)
        )
    ):
        off, same, rev_floor = (0, False, 0)
    raw_pdis = raw_any_dis if same else 0
    prev_dis_skip = raw_pdis if _is_int_no_b(raw_pdis) and 0 <= raw_pdis <= info.st_size else 0
    if prev_dis_pend:
        prev_dis_skip = max(prev_dis_skip, info.st_size)
    if not same:
        rot_ok = bool(
            prev_dis_fsize > 0
            and prev_dis_sha
            and (info.st_size >= prev_dis_fsize)
            and _dis_sha_ok(fd, prev_dis_fsize, prev_dis_sha, deadline=deadline)
        )
        if rot_ok:
            prev_dis_skip = max(prev_dis_skip, prev_dis_fsize)
        elif had_prior_dis:
            prev_dis_skip = max(prev_dis_skip, info.st_size)
    dis_skip = max(prev_dis_skip, info.st_size) if skip_watermark_only else prev_dis_skip
    if skip_watermark_only or prev_dis_pend:
        dis_fsize = dis_skip
        dis_sha = _fd_pref_sha(fd, dis_skip, deadline=deadline) if dis_skip > 0 else ""
    elif dis_skip > 0:
        dis_fsize = dis_skip
        dis_sha = (
            prev_dis_sha
            if same and prev_dis_fsize == dis_skip and prev_dis_sha
            else _fd_pref_sha(fd, dis_skip, deadline=deadline)
        )
    else:
        dis_fsize = prev_dis_fsize if prev_dis_inc else 0
        dis_sha = prev_dis_sha if prev_dis_inc else ""
    cold_spans = []
    if same and previous.get(cold_flag_key) is True and _is_list(previous.get(cold_spans_key)):
        for raw_sp in previous[cold_spans_key][-max_cold_spans:]:
            if (
                _is_list(raw_sp)
                and len(raw_sp) == 2
                and _is_int_no_b(raw_sp[0])
                and _is_int_no_b(raw_sp[1])
                and (0 <= raw_sp[0] < raw_sp[1] <= off)
                and (raw_sp[1] - raw_sp[0] <= 1024 * 1024)
            ):
                cold_spans.append([raw_sp[0], raw_sp[1]])
    return (
        same,
        off,
        rev_floor,
        prev_sha,
        verified_blocks,
        prev_valid_blocks,
        prev_dis_inc,
        prev_dis_pend,
        dis_skip,
        dis_fsize,
        dis_sha,
        cold_spans,
    )


def _read_cold_sp(fd, spans):
    out = []
    for sp_s, sp_e in spans:
        sp_bytes = _read_range(fd, sp_s, sp_e).strip()
        if sp_bytes.startswith(b"{") and sp_bytes.endswith(b"}"):
            try:
                sp_row = json.loads(sp_bytes)
            except (ValueError, RecursionError):
                sp_row = None
            if _is_dict(sp_row):
                out.append((sp_s, sp_e, sp_row))
    return out


def collect_codex_commands(
    transcript_path: Any,
    state: Mapping[str, Any] | None,
    *,
    slot: str,
    expected_thread_id: str | None = None,
    home: Path | None = None,
    target_agent_uuid: str = "",
    target_client_session_id: str = "",
    bind_ts: float | None = None,
    refusal_cutoff_ts: float | None = None,
    is_auto_origin: bool = False,
    identity_changed: bool = False,
    ignore_pre_turn_binds: bool = False,
    skip_watermark_only: bool = False,
    read_bound: int = READ_BOUND_BYTES,
    deadline: float | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]] | None:
    fd = _open_trusted_codex_jsonl_fd(transcript_path, home=home)
    if fd is None:
        return None
    gap_rows = []
    gap_scan_end = 0
    gap_corrupt = False
    cold_test_spans = []
    old_cold_rows = []
    dis_skip_off = 0
    cdx_ver_blocks = []
    cdx_prev_blks = None
    sub_cdx_map = {
        k: u
        for k, u in load_subagent_proof_csid_map(slot, home=home).items()
        if not target_agent_uuid or u != target_agent_uuid
    }
    if target_client_session_id:
        sub_cdx_map.pop(_csid_sha(target_client_session_id), None)
    try:
        info = os.fstat(fd)
        header = _read_range(fd, 0, min(info.st_size, HEADER_BOUND_BYTES))
        line, separator, _ = header.partition(b"\n")
        if not separator:
            return None
        meta = json.loads(line)
        meta_payload = meta.get("payload", {})
        if meta.get("type") != "session_meta" or not _is_dict(meta_payload):
            return None
        if any(
            (
                k in meta_payload and (not _is_str(meta_payload[k]) or not meta_payload[k].strip())
                for k in ("id", "session_id")
            )
        ):
            return None
        ids = [meta_payload[k].strip() for k in ("id", "session_id") if k in meta_payload]
        if not ids or len(set(ids)) > 1:
            return None
        if expected_thread_id is not None:
            if ids[0] != expected_thread_id:
                return None
            transcript_tid = expected_thread_id
        elif _CODEX_HASHED_FALLBACK_SLOT_RE.fullmatch(slot):
            transcript_tid = ids[0]
        else:
            if ids[0] != slot:
                return None
            transcript_tid = slot
        raw_meta_cwd = meta_payload.get("cwd")
        previous = dict(state or {})
        (
            same,
            offset,
            cdx_rev_floor,
            prev_cdx_sha,
            cdx_ver_blocks,
            cdx_prev_blks,
            prev_cdx_inc,
            prev_cdx_eof,
            dis_skip_off,
            dis_file_sz,
            dis_tail_sha,
            cold_test_spans,
        ) = _init_tx_cursor(
            fd,
            info,
            previous,
            skip_watermark_only=skip_watermark_only,
            cold_flag_key="cold_gap_scan",
            cold_spans_key="cold_test_spans",
            max_cold_spans=32,
            deadline=deadline,
        )
        raw_cl_start = (
            previous.get("cold_last_turn_start", 0)
            if same and previous.get("cold_gap_scan") is True
            else 0
        )
        cold_last_turn_start = (
            raw_cl_start if _is_int_no_b(raw_cl_start) and raw_cl_start >= 0 else 0
        )
        raw_prev_dis_ts = previous.get("disabled_skip_until_ts")
        dis_skip_ts = float(raw_prev_dis_ts) if _is_number(raw_prev_dis_ts) else None
        start = max(offset, info.st_size - read_bound)
        data = _read_range(fd, start, info.st_size)
        if start > offset:
            cut = data.find(b"\n")
            if cut < 0:
                data, start = (b"", start + len(data))
            else:
                data, start = (data[cut + 1 :], start + cut + 1)
            gap_rows, gap_scan_end, gap_corrupt = _scan_cdx_gap(
                fd, offset, start, deadline=deadline
            )
        else:
            gap_scan_end = start
        if cold_test_spans and (not (start > offset and gap_scan_end < start)):
            old_cold_rows = _read_cold_sp(fd, cold_test_spans)
    except (OSError, ValueError, TypeError, AttributeError, RecursionError):
        return None
    finally:
        os.close(fd)
    (
        reverify_cdx,
        completed,
        dirty_t_shas,
        seen_bound_uuid,
        foreign_tainted,
        scan_incomplete,
        last_target_bind_ts,
        auto_cut_off_ts,
        awaiting_in_delta_bind,
        is_cold_scan,
        init_cdx_auto,
        active_on_tgt,
    ) = _load_coll_state(
        previous,
        same=same,
        prev_offset=offset,
        rev_floor=cdx_rev_floor,
        identity_changed=identity_changed,
        cold_flag_key="cold_gap_scan",
        target_agent_uuid=target_agent_uuid,
        target_client_session_id=target_client_session_id,
        awaiting_requires_same=True,
    )
    dirty_edit_ts = _load_edit_ts(previous, dirty_t_shas)
    known_turn_ids = (
        [str(x) for x in previous.get("known_turn_ids", []) if _is_str(x) and x][
            -MAX_TRACKED_TURNS:
        ]
        if same and _is_list(previous.get("known_turn_ids"))
        else []
    )
    dis_turn_ids = (
        [str(x) for x in previous.get("disabled_turn_ids", []) if _is_str(x) and x][
            -MAX_EXCLUDED_TURNS:
        ]
        if _is_list(previous.get("disabled_turn_ids"))
        else []
    )
    excl_turn_ids = (
        [str(x) for x in previous.get("excluded_turn_ids", []) if _is_str(x) and x][
            -MAX_EXCLUDED_TURNS:
        ]
        if same and _is_list(previous.get("excluded_turn_ids"))
        else []
    )
    for dtid in dis_turn_ids:
        _push_unique(excl_turn_ids, dtid, MAX_EXCLUDED_TURNS)
    if skip_watermark_only or prev_cdx_eof:
        for open_tid in known_turn_ids:
            _push_unique(dis_turn_ids, open_tid, MAX_EXCLUDED_TURNS)
            _push_unique(excl_turn_ids, open_tid, MAX_EXCLUDED_TURNS)
        known_turn_ids = []
    awaiting_post_rebind_turn = bool(same and previous.get("awaiting_post_rebind_turn") is True)
    inflight_cids = (
        [str(x) for x in previous.get("active_in_flight_ids", []) if _is_str(x) and x][-64:]
        if same and (not reverify_cdx) and _is_list(previous.get("active_in_flight_ids"))
        else []
    )
    raw_inf_ts = previous.get("inflight_start_ts")
    cdx_start_ts_m = (
        {
            str(k): float(v)
            for k, v in raw_inf_ts.items()
            if _is_str(k) and k in set(inflight_cids) and _is_number(v)
        }
        if _is_map(raw_inf_ts) and inflight_cids
        else {}
    )
    tainted_cids = (
        [str(x) for x in previous.get("tainted_call_ids", []) if _is_str(x) and x][-128:]
        if _is_list(previous.get("tainted_call_ids"))
        else []
    )
    incomp_call_ids = (
        [str(x) for x in previous.get("incomplete_call_ids", []) if _is_str(x) and x][-128:]
        if same
        and (not reverify_cdx)
        and (not identity_changed)
        and _is_list(previous.get("incomplete_call_ids"))
        else []
    )
    norm_meta_cwd, _meta_cwd_bad = _normalize_host_cwd(raw_meta_cwd)
    pending_codex_id_calls = {}
    if same and (not reverify_cdx) and _is_map(previous.get("pending_codex_id_calls")):
        for pk, pv in list(previous["pending_codex_id_calls"].items())[-32:]:
            if _is_str(pk) and pk and _is_map(pv) and _is_str(pv.get("tool")):
                req_sha = _get_str(pv, "requested_csid_sha") or _csid_sha(
                    str(pv.get("requested_csid") or "")
                )
                pending_codex_id_calls[pk] = {
                    "tool": str(pv["tool"]),
                    "requested_csid_sha": req_sha,
                    "req_u_sha": _get_str(pv, "req_u_sha"),
                    "fn": str(pv.get("fn") or ""),
                    "legacy_identity_resume": str(pv.get("legacy_identity_resume") or ""),
                    "readonly_lookup": str(pv.get("readonly_lookup") or ""),
                    "uuid_only_lookup": str(pv.get("uuid_only_lookup") or ""),
                }
    pending_codex_gov_calls = {}
    if same and (not reverify_cdx) and _is_map(previous.get("pending_codex_gov_calls")):
        for gk, gv in list(previous["pending_codex_gov_calls"].items())[-32:]:
            if _is_str(gk) and gk and _is_map(gv):
                prev_csha = _get_str(gv, "exp_csid_sha") or _csid_sha(str(gv.get("exp_csid") or ""))
                pending_codex_gov_calls[gk] = {
                    "exp_csid_sha": prev_csha,
                    "auto_match": bool(gv.get("auto_match")),
                    "auto_inj": bool(gv.get("auto_inj", gv.get("auto_match"))),
                }
    pend_cdx_edits = {}
    if (
        same
        and (not reverify_cdx)
        and (not identity_changed)
        and (not previous.get("foreign_tainted"))
        and _is_map(previous.get("pending_codex_edit_calls"))
    ):
        for ek, ev in list(previous["pending_codex_edit_calls"].items())[-32:]:
            if _is_str(ek) and ek and _is_list(ev):
                etoks = [str(x) for x in ev if _is_str(x) and ":" in x][:64]
                if etoks:
                    pend_cdx_edits[ek] = etoks
    last_nl = data.rfind(b"\n")
    end = start + last_nl + 1 if last_nl >= 0 else start
    entries = _span_jsonl(data) if last_nl >= 0 else []
    if identity_changed:
        for old_tid in known_turn_ids:
            _push_unique(excl_turn_ids, old_tid, MAX_EXCLUDED_TURNS)
        known_turn_ids = []
        for inflight_cid in inflight_cids:
            _push_unique(tainted_cids, inflight_cid, 128)
        inflight_cids = []
        cdx_start_ts_m.clear()
        awaiting_post_rebind_turn = True
        awaiting_in_delta_bind = True

    def _compute_codex_sha(cur_off, known_cdx):
        sha_fd = _open_trusted_codex_jsonl_fd(transcript_path, home=home)
        if sha_fd is None:
            return ("", [])
        try:
            return _fd_blk_shas(
                sha_fd,
                cur_off,
                info.st_size,
                known_full_blocks=known_cdx,
                deadline=deadline,
                allow_partial=True,
            )
        except OSError:
            return ("", [])
        finally:
            try:
                os.close(sha_fd)
            except OSError:
                pass

    def _codex_state(off, *, cold_gap=False, awaiting_delta=False, trim=False, **extra):
        eff_inf = inflight_cids[-64:] if trim else inflight_cids
        st_dict = _build_st_base(
            info=info,
            off=off,
            dis_skip=dis_skip_off,
            cold_key="cold_gap_scan",
            cold_gap=cold_gap,
            completed=completed,
            trim=trim,
            awaiting_delta=awaiting_delta,
            last_bind_ts=last_target_bind_ts,
            auto_cut_ts=auto_cut_off_ts,
            seen_uuid=seen_bound_uuid,
            foreign_tainted=foreign_tainted,
            scan_inc=scan_incomplete,
            extra={
                "disabled_skip_until_ts": dis_skip_ts,
                "known_turn_ids": known_turn_ids[-MAX_TRACKED_TURNS:] if trim else known_turn_ids,
                "excluded_turn_ids": excl_turn_ids[-MAX_EXCLUDED_TURNS:] if trim else excl_turn_ids,
                "disabled_turn_ids": dis_turn_ids[-MAX_EXCLUDED_TURNS:] if trim else dis_turn_ids,
                "awaiting_post_rebind_turn": awaiting_post_rebind_turn,
                "active_in_flight_ids": eff_inf,
                "inflight_start_ts": {k: cdx_start_ts_m[k] for k in eff_inf if k in cdx_start_ts_m},
                "tainted_call_ids": tainted_cids[-128:] if trim else tainted_cids,
                "incomplete_call_ids": incomp_call_ids[-128:] if trim else incomp_call_ids,
                "pending_codex_id_calls": pending_codex_id_calls,
                **extra,
            },
        )
        cur_off = _fin_dis_cursor(
            st_dict,
            is_cgs=bool(st_dict.get("cold_gap_scan") is True),
            skip_wm=skip_watermark_only,
            prev_pend_eof=prev_cdx_eof,
            prev_inc=prev_cdx_inc,
            dis_skip_until=dis_skip_off,
            fsize=info.st_size,
            dis_fsize=dis_file_sz,
            dis_sha=dis_tail_sha,
            previous=previous,
            dirty_shas=dirty_t_shas,
            rev_floor=cdx_rev_floor,
            dirty_ts=dirty_edit_ts,
        )
        st_dict.setdefault("pending_codex_gov_calls", pending_codex_gov_calls)
        st_dict.setdefault(
            "pending_codex_edit_calls", {} if st_dict.get("foreign_tainted") else pend_cdx_edits
        )
        _fin_cursor_sha(
            st_dict,
            cur_off=cur_off,
            same=same,
            prev_off=offset,
            prev_sha=prev_cdx_sha,
            prev_valid_blocks=cdx_prev_blks,
            verified_full_blocks=cdx_ver_blocks,
            compute_fn=_compute_codex_sha,
        )
        return st_dict

    if (
        last_nl < 0
        and (not gap_rows)
        and (not old_cold_rows)
        and (not (same and previous.get("cold_gap_scan") is True))
        and (not gap_corrupt)
        and (gap_scan_end >= start)
    ):
        return ([], _codex_state(start))
    excluded_set = set(excl_turn_ids)
    dis_turn_set = set(dis_turn_ids)
    invocations = []
    cur_turn_id = known_turn_ids[-1] if known_turn_ids else ""
    cont_cursor = not is_cold_scan
    inc_withheld_n = 0
    cdx_ft_withheld = 0
    cdx_rec_err_n = 0
    max_cdx_bad_off = start - 1 if gap_corrupt else None

    def _taint_inflight(*, cold=False, inv=False, edits=False):
        for inflight_cid in inflight_cids:
            _push_unique(tainted_cids, inflight_cid, 128)
        inflight_cids.clear()
        cdx_start_ts_m.clear()
        if cold:
            cold_test_spans.clear()
        if inv:
            invocations.clear()
        if edits:
            dirty_t_shas.clear()
            dirty_edit_ts.clear()
            pend_cdx_edits.clear()

    def _on_codex_binding_response(
        parsed_resp,
        tool_name,
        row_payload,
        evt_ts,
        *,
        evt_has_subsec=False,
        allow_activate_turn=True,
        evt_entry_start=0,
        legacy_identity_resume=False,
    ):
        nonlocal \
            foreign_tainted, \
            scan_incomplete, \
            seen_bound_uuid, \
            awaiting_post_rebind_turn, \
            awaiting_in_delta_bind, \
            last_target_bind_ts, \
            auto_cut_off_ts, \
            active_on_tgt

        def _cdx_chg(ch, ft, est, wt, wa, ea):
            if ch or ft or est:
                _taint_inflight(cold=True)
            if ch or ft or (est and (wt or wa or (not ea))):
                dirty_t_shas.clear()
                dirty_edit_ts.clear()
                pend_cdx_edits.clear()
            if ch or (est and (not wt or not ea)):
                invocations.clear()

        (
            _est,
            foreign_tainted,
            seen_bound_uuid,
            awaiting_in_delta_bind,
            last_target_bind_ts,
            auto_cut_off_ts,
            active_on_tgt,
            confirmed,
        ) = _apply_bind_evt(
            parsed_resp,
            tool=tool_name,
            evt_ts=evt_ts,
            evt_has_subsec=evt_has_subsec,
            is_auto_origin=is_auto_origin,
            refusal_cutoff_ts=refusal_cutoff_ts,
            initial_auto_scan=init_cdx_auto,
            bind_ts=bind_ts,
            seen_bound_uuid=seen_bound_uuid,
            target_agent_uuid=target_agent_uuid,
            target_client_session_id=target_client_session_id,
            foreign_tainted=foreign_tainted,
            awaiting_in_delta_bind=awaiting_in_delta_bind,
            last_target_bind_ts=last_target_bind_ts,
            auto_cut_ts=auto_cut_off_ts,
            ever_active=active_on_tgt,
            had_prior_seen=bool(seen_bound_uuid and (not foreign_tainted)),
            legacy_identity_resume=legacy_identity_resume,
            on_pre_foreign=lambda: _taint_inflight(cold=True, inv=True, edits=True),
            on_bind_change=_cdx_chg,
        )
        if confirmed:
            if max_cdx_bad_off is None or evt_entry_start > max_cdx_bad_off:
                scan_incomplete = False
            if allow_activate_turn:
                awaiting_post_rebind_turn = False
                active_turn = cur_turn_id or _get_str(row_payload, "turn_id")
                if (
                    active_turn
                    and (not skip_watermark_only)
                    and (evt_entry_start >= dis_skip_off)
                    and (active_turn not in dis_turn_set)
                ):
                    excluded_set.discard(active_turn)
                    if active_turn in excl_turn_ids:
                        excl_turn_ids.remove(active_turn)
                    _push_unique(known_turn_ids, active_turn, MAX_TRACKED_TURNS)

    def _codex_bind_meta_ctx(cmeta):
        tool_n = str(cmeta.get("tool") or "")
        is_rebind = tool_n in {"bind_session", "identity"}
        is_bs = tool_n == "bind_session"
        raw_fb = _get_str(cmeta, "requested_csid")
        req_sha = _get_str(cmeta, "requested_csid_sha") or _csid_sha(raw_fb)
        fb_csid = (
            raw_fb
            if is_bs and raw_fb
            else target_client_session_id
            if is_bs
            and req_sha
            and target_client_session_id
            and (req_sha == _csid_sha(target_client_session_id))
            else ""
        )
        return (tool_n, is_rebind, is_bs, req_sha, fb_csid)

    def _codex_csid_mismatch(tool_n, req_sha, cand, explicit_c):
        return bool(
            _csid_sha(explicit_c) != req_sha
            and (
                tool_n == "bind_session"
                or (
                    cand.get("_positive_mint") is not True
                    and (
                        not _is_proven_identity_csid_canonicalization(
                            str(cand.get("uuid") or ""),
                            explicit_c,
                            server_proven=bool(cand.get("_server_proven_identity")),
                            positive_mint=False,
                        )
                    )
                )
            )
        )

    def _codex_uuid_mismatch(cmeta, tool_n, cand):
        ru_sha = _get_str(cmeta, "req_u_sha")
        u_c = _get_str(cand, "uuid")
        return bool(
            ru_sha
            and u_c
            and (_csid_sha(u_c.lower()) != ru_sha)
            and (
                not (
                    tool_n != "bind_session"
                    and cmeta.get("fn") == "1"
                    and (cand.get("_positive_mint") is True)
                )
            )
        )

    def _parse_codex_bind_text(resp_text, cmeta):
        tool_n, is_rebind, is_bs, req_sha, fb_csid = _codex_bind_meta_ctx(cmeta)
        parsed = _parse_valid_binding_json_lines(
            resp_text, fallback_csid=fb_csid, allow_empty_csid=is_bs, tool_hint=tool_n
        )
        if parsed is None or _codex_uuid_mismatch(cmeta, tool_n, parsed):
            return None
        if req_sha:
            explicit_c = _get_str(parsed, "client_session_id")
            if explicit_c:
                if _codex_csid_mismatch(tool_n, req_sha, parsed, explicit_c):
                    return None
            elif is_bs:
                parsed = {
                    **parsed,
                    "client_session_id": target_client_session_id
                    if target_client_session_id and req_sha == _csid_sha(target_client_session_id)
                    else f"sha256:{req_sha}",
                    "_used_fallback_csid": True,
                }
            elif is_rebind:
                return None
        return parsed

    def _raw_ts_has_subsecond(raw_ts_val):
        if isinstance(raw_ts_val, float):
            return True
        if _is_int_no_b(raw_ts_val):
            return raw_ts_val >= 10**11
        if _is_str(raw_ts_val):
            return "." in raw_ts_val or "," in raw_ts_val
        return False

    def _chk_cdx_dead(
        raw_out_obj,
        *,
        exp_csid="",
        exp_csid_sha="",
        auto_match,
        auto_inj=False,
        allow_positive_recovery=True,
        evt_ts=None,
        evt_has_subsec=False,
        evt_entry_start=0,
    ):
        nonlocal \
            foreign_tainted, \
            seen_bound_uuid, \
            scan_incomplete, \
            auto_cut_off_ts, \
            last_target_bind_ts, \
            active_on_tgt
        eff_exp_sha = exp_csid_sha or _csid_sha(exp_csid)
        if eff_exp_sha and eff_exp_sha in sub_cdx_map:
            return
        target_csid_sha = _csid_sha(target_client_session_id)
        has_exp_csid = bool(eff_exp_sha)
        if _pre_auto_cut(
            evt_ts,
            evt_has_subsec,
            is_auto_origin=is_auto_origin,
            refusal_cutoff_ts=refusal_cutoff_ts,
            last_target_bind_ts=last_target_bind_ts,
            initial_auto_scan=init_cdx_auto,
        ):
            foreign_pre_g = bool(
                has_exp_csid and target_csid_sha and (eff_exp_sha != target_csid_sha)
            ) or _has_for_gov_u(raw_out_obj, target_agent_uuid)
            if foreign_pre_g:
                _taint_inflight(cold=True, inv=True)
                auto_cut_off_ts = _adv_auto_cut(auto_cut_off_ts, refusal_cutoff_ts, init_cdx_auto)
            return
        if not target_client_session_id or (
            foreign_tainted and seen_bound_uuid.endswith(_EVICTION_TAINT_TAG)
        ):
            return
        eff_cut = last_target_bind_ts if last_target_bind_ts is not None else refusal_cutoff_ts
        if eff_cut is not None and evt_ts is not None:
            cmp_cut = eff_cut if evt_has_subsec else float(math.floor(eff_cut))
            if evt_ts < cmp_cut:
                return
        if (
            last_target_bind_ts is None
            and is_auto_origin
            and (not has_exp_csid)
            and (refusal_cutoff_ts is None or evt_ts is None)
        ):
            return
        dead_c_objs = _filter_dead_binding_candidate_objs(
            _extract_dead_binding_transport_objs(raw_out_obj)
        )
        in_match = (
            eff_exp_sha == target_csid_sha
            if has_exp_csid
            else bool(auto_match and (not foreign_tainted))
        )
        if not dead_c_objs:
            if not allow_positive_recovery:
                return
            pos_in_match = (
                eff_exp_sha == target_csid_sha
                if has_exp_csid
                else bool(
                    (auto_match or auto_inj)
                    and (not awaiting_in_delta_bind)
                    and (not seen_bound_uuid.endswith(_EVICTION_TAINT_TAG))
                    and (not seen_bound_uuid.endswith(_SIBLING_AMBIGUOUS_TAG))
                )
            )
            if not awaiting_in_delta_bind and _is_pos_tgt_gov(
                raw_out_obj,
                target_agent_uuid=target_agent_uuid,
                target_csid=target_client_session_id,
                input_matched_target_csid=pos_in_match,
            ):
                if foreign_tainted and (not seen_bound_uuid.endswith(_EVICTION_TAINT_TAG)):
                    foreign_tainted = False
                    seen_bound_uuid = (
                        f"{target_agent_uuid}:{_pair_csid_token(target_client_session_id)}"
                        if target_agent_uuid
                        else seen_bound_uuid
                    )
                    active_on_tgt = True
                    _taint_inflight(cold=True, inv=True, edits=True)
                    if evt_ts is not None:
                        last_target_bind_ts = (
                            evt_ts
                            if last_target_bind_ts is None
                            else max(last_target_bind_ts, evt_ts)
                        )
                if (
                    scan_incomplete
                    and (not foreign_tainted)
                    and (max_cdx_bad_off is None or evt_entry_start > max_cdx_bad_off)
                ):
                    scan_incomplete = False
            return
        if _is_dead_bind(dead_c_objs, target_client_session_id, in_match):
            foreign_tainted = True
            if not seen_bound_uuid.endswith(_EVICTION_TAINT_TAG):
                seen_bound_uuid = f"{seen_bound_uuid}{_EVICTION_TAINT_TAG}"
            _taint_inflight(cold=True, edits=True)

    def _codex_target_active_for_auto_inject():
        if foreign_tainted or awaiting_in_delta_bind or (not target_client_session_id):
            return False
        if not seen_bound_uuid:
            return True
        target_p = (
            f"{target_agent_uuid}:{_pair_csid_token(target_client_session_id)}"
            if target_agent_uuid
            else ""
        )
        base_seen = seen_bound_uuid
        if base_seen.endswith(_EVICTION_TAINT_TAG):
            base_seen = base_seen[: -len(_EVICTION_TAINT_TAG)]
        if base_seen.endswith(_SIBLING_AMBIGUOUS_TAG):
            base_seen = base_seen[: -len(_SIBLING_AMBIGUOUS_TAG)]
        return not target_p or base_seen == target_p

    def _ign_cdx_sub(resp_text, cmeta):
        if not sub_cdx_map:
            return False
        tool_s = str(cmeta.get("tool") or "")
        req_s = _get_str(cmeta, "requested_csid_sha") or _csid_sha(
            str(cmeta.get("requested_csid") or "")
        )
        if (
            resp_text
            and _parse_onboard_json_lines_detailed(
                resp_text, fallback_csid="", allow_bound_identity=tool_s == "bind_session"
            )[1]
        ):
            return False
        cand_s = (
            _parse_valid_binding_json_lines(
                resp_text, fallback_csid="", allow_empty_csid=False, tool_hint=tool_s
            )
            if resp_text
            else None
        )
        return _is_sub_rebind(
            sub_cdx_map,
            tool_s=tool_s,
            req_sha=req_s,
            readonly_lookup=cmeta.get("readonly_lookup") == "1",
            target_agent_uuid=target_agent_uuid,
            target_csid=target_client_session_id,
            cand=cand_s,
            parse_empty_fn=lambda: _parse_valid_binding_json_lines(
                resp_text, fallback_csid="", allow_empty_csid=True, tool_hint=tool_s
            )
            if resp_text
            else None,
        )

    def _taint_bad_cdx(resp_text, cmeta):
        nonlocal foreign_tainted, scan_incomplete
        tool_n_c, _is_reb_c, is_bs_c, req_sha_c, fb_csid_c = _codex_bind_meta_ctx(cmeta)
        has_contradiction = bool(
            resp_text
            and _parse_onboard_json_lines_detailed(
                resp_text, fallback_csid=fb_csid_c, allow_bound_identity=is_bs_c
            )[1]
        )
        if not has_contradiction and resp_text and (req_sha_c or cmeta.get("req_u_sha")):
            unc_c = _parse_valid_binding_json_lines(
                resp_text, fallback_csid="", allow_empty_csid=False, tool_hint=tool_n_c
            )
            if unc_c is not None and (not unc_c.get("_non_binding")):
                exp_rc = _get_str(unc_c, "client_session_id")
                has_contradiction = bool(
                    _codex_uuid_mismatch(cmeta, tool_n_c, unc_c)
                    or (
                        req_sha_c
                        and exp_rc
                        and _codex_csid_mismatch(tool_n_c, req_sha_c, unc_c, exp_rc)
                    )
                )
        if not has_contradiction:
            return False
        foreign_tainted = True
        scan_incomplete = True
        _taint_inflight(cold=True, inv=True, edits=True)
        return True

    def _fin_cdx_bind(
        cmeta,
        *,
        resp_obj,
        dead_obj,
        has_gov,
        exp_csid="",
        exp_csid_sha="",
        auto_match=False,
        auto_inj=False,
        p_obj,
        raw_ts,
        allow_activate_turn,
        entry_start_offset,
        cmeta_completed=True,
    ):
        evt_ts = _parse_entry_timestamp(raw_ts)
        evt_sub = _raw_ts_has_subsecond(raw_ts)
        if cmeta is not None and cmeta_completed:
            resp_text = _extract_codex_tool_response_text(resp_obj) if resp_obj is not None else ""
            if _ign_cdx_sub(resp_text, cmeta):
                return (True, False)
            parsed_resp = _parse_codex_bind_text(resp_text, cmeta)
            if parsed_resp is None and _taint_bad_cdx(resp_text, cmeta):
                return (True, True)
            if cmeta.get("readonly_lookup") == "1" and (
                not (
                    _resp_binds_uu(parsed_resp)
                    if cmeta.get("uuid_only_lookup") == "1"
                    else _resp_is_new_id(parsed_resp)
                )
            ):
                return (True, False)
            _on_codex_binding_response(
                parsed_resp,
                cmeta["tool"],
                p_obj,
                evt_ts,
                evt_has_subsec=evt_sub,
                allow_activate_turn=allow_activate_turn,
                evt_entry_start=entry_start_offset,
                legacy_identity_resume=bool(
                    cmeta.get("legacy_identity_resume") == "1"
                    or (
                        cmeta.get("uuid_only_lookup") == "1"
                        and parsed_resp is not None
                        and (parsed_resp.get("_resumed") is True)
                    )
                ),
            )
            if parsed_resp is None and has_gov:
                _chk_cdx_dead(
                    dead_obj,
                    exp_csid=exp_csid,
                    exp_csid_sha=exp_csid_sha,
                    auto_match=auto_match,
                    auto_inj=auto_inj,
                    allow_positive_recovery=False,
                    evt_ts=evt_ts,
                    evt_has_subsec=evt_sub,
                    evt_entry_start=entry_start_offset,
                )
            return (True, True)
        if has_gov:
            _chk_cdx_dead(
                dead_obj,
                exp_csid=exp_csid,
                exp_csid_sha=exp_csid_sha,
                auto_match=auto_match,
                auto_inj=auto_inj,
                evt_ts=evt_ts,
                evt_has_subsec=evt_sub,
                evt_entry_start=entry_start_offset,
            )
        return (True, False)

    def _inspect_codex_gov_call(t_name, t_args, t_srv):
        cm = _codex_driver_onboard_call_meta(t_name, t_args, server_hint=t_srv)
        if cm is not None:
            ru_s, fn_b, has_iu = _cdx_id_meta(t_name, t_args, server_hint=t_srv)
            is_ro = _is_codex_readonly_identity_lookup(t_name, t_args, server_hint=t_srv)
            cm = {**cm, "req_u_sha": ru_s, "fn": "1" if fn_b else ""}
            if is_ro:
                cm["readonly_lookup"] = "1"
            if is_ro and has_iu:
                cm["uuid_only_lookup"] = "1"
        ig, ec, ac = _codex_governance_call_sent_csid(t_name, t_args, server_hint=t_srv)
        return (cm, ig, ec, ac)

    def _proc_cdx_bind(entry_obj, p_obj, *, allow_activate_turn=True, entry_start_offset=0):
        etype_val = entry_obj.get("type")
        if etype_val == "response_item":
            r_tid = p_obj.get("thread_id") or entry_obj.get("thread_id")
            if _is_str(r_tid) and r_tid.strip() and (r_tid.strip() != transcript_tid):
                return (True, False)
            ptype_val = p_obj.get("type")
            if ptype_val in ("function_call", "mcp_tool_call", "custom_tool_call"):
                cid = _clean_str(p_obj.get("call_id") or p_obj.get("id"))
                cmeta, is_g, exp_c, auto_c = _inspect_codex_gov_call(
                    p_obj.get("name") or p_obj.get("tool_name") or p_obj.get("tool"),
                    p_obj.get("arguments") or p_obj.get("input"),
                    p_obj.get("server"),
                )
                if cid and is_g and (target_client_session_id or target_agent_uuid):
                    _put_bounded_dict(
                        pending_codex_gov_calls,
                        cid,
                        {
                            "exp_csid_sha": _csid_sha(exp_c),
                            "auto_match": bool(auto_c and _codex_target_active_for_auto_inject()),
                            "auto_inj": bool(auto_c),
                        },
                        32,
                    )
                if cid and cmeta is not None:
                    _put_bounded_dict(
                        pending_codex_id_calls,
                        cid,
                        {
                            "tool": str(cmeta["tool"]),
                            "requested_csid_sha": _csid_sha(str(cmeta.get("requested_csid") or "")),
                            "req_u_sha": str(cmeta.get("req_u_sha") or ""),
                            "fn": str(cmeta.get("fn") or ""),
                            "legacy_identity_resume": str(
                                cmeta.get("legacy_identity_resume") or ""
                            ),
                            "readonly_lookup": str(cmeta.get("readonly_lookup") or ""),
                            "uuid_only_lookup": str(cmeta.get("uuid_only_lookup") or ""),
                        },
                        32,
                    )
                return (True, False)
            if ptype_val in (
                "function_call_output",
                "mcp_tool_call_output",
                "custom_tool_call_output",
            ):
                cid = _clean_str(p_obj.get("call_id") or p_obj.get("id"))
                cmeta = pending_codex_id_calls.pop(cid, None) if cid else None
                gmeta = pending_codex_gov_calls.pop(cid, None) if cid else None
                raw_out = p_obj.get("output")
                return _fin_cdx_bind(
                    cmeta,
                    resp_obj=raw_out,
                    dead_obj=raw_out,
                    has_gov=gmeta is not None,
                    exp_csid_sha=str((gmeta or {}).get("exp_csid_sha") or ""),
                    auto_match=bool((gmeta or {}).get("auto_match")),
                    auto_inj=bool((gmeta or {}).get("auto_inj")),
                    p_obj=p_obj,
                    raw_ts=p_obj.get("completed_at_ms") or entry_obj.get("timestamp"),
                    allow_activate_turn=allow_activate_turn,
                    entry_start_offset=entry_start_offset,
                )
            return (True, False)
        if etype_val != "event_msg":
            return (False, False)
        ptype_val = p_obj.get("type")
        if ptype_val == "mcp_tool_call_end":
            m_tid = p_obj.get("thread_id") or entry_obj.get("thread_id")
            if _is_str(m_tid) and m_tid.strip() and (m_tid.strip() != transcript_tid):
                return (True, False)
            inv_obj = p_obj.get("invocation")
            if _is_map(inv_obj):
                cmeta, is_g, exp_c, auto_c = _inspect_codex_gov_call(
                    inv_obj.get("tool") or inv_obj.get("name"),
                    inv_obj.get("arguments"),
                    inv_obj.get("server"),
                )
                res_obj = p_obj.get("result")
                ok_res = (
                    None
                    if _is_map(res_obj)
                    and (
                        "Err" in res_obj
                        or res_obj.get("isError") is True
                        or res_obj.get("is_error") is True
                    )
                    else res_obj.get("Ok")
                    if _is_map(res_obj)
                    else res_obj
                )
                return _fin_cdx_bind(
                    cmeta,
                    resp_obj=ok_res,
                    dead_obj=res_obj,
                    has_gov=is_g,
                    exp_csid=exp_c,
                    auto_match=bool(auto_c and _codex_target_active_for_auto_inject()),
                    auto_inj=bool(auto_c),
                    p_obj=p_obj,
                    raw_ts=p_obj.get("completed_at_ms") or entry_obj.get("timestamp"),
                    allow_activate_turn=allow_activate_turn,
                    entry_start_offset=entry_start_offset,
                )
            return (True, False)
        if ptype_val == "item_completed" and p_obj.get("thread_id") == transcript_tid:
            it_obj = p_obj.get("item")
            if _is_dict(it_obj) and it_obj.get("type") in ("McpToolCall", "mcp_tool_call"):
                cmeta, is_g, exp_c, auto_c = _inspect_codex_gov_call(
                    it_obj.get("tool") or it_obj.get("name"),
                    it_obj.get("arguments"),
                    it_obj.get("server"),
                )
                if cmeta is not None or is_g:
                    it_ok = it_obj.get("status") == "completed" and (not it_obj.get("error"))
                    it_res = it_obj.get("result")
                    return _fin_cdx_bind(
                        cmeta,
                        resp_obj=it_res,
                        dead_obj=it_res
                        if cmeta is not None and it_ok or it_res is not None
                        else it_obj.get("error"),
                        has_gov=is_g,
                        exp_csid=exp_c,
                        auto_match=bool(auto_c and _codex_target_active_for_auto_inject()),
                        auto_inj=bool(auto_c),
                        p_obj=p_obj,
                        raw_ts=p_obj.get("completed_at_ms")
                        or it_obj.get("completed_at_ms")
                        or it_obj.get("completed_at")
                        or entry_obj.get("timestamp"),
                        allow_activate_turn=allow_activate_turn,
                        entry_start_offset=entry_start_offset,
                        cmeta_completed=it_ok,
                    )
        return (False, False)

    win_entries = [(start + rs, start + re, row) for rs, re, row in entries]
    partial_gap = bool(start > offset and gap_scan_end < start)
    cold_last_turn_id = (
        _get_str(previous, "cold_last_turn_id")
        if same and previous.get("cold_gap_scan") is True
        else ""
    )
    raw_cl_ts = (
        previous.get("cold_last_turn_ts")
        if same and previous.get("cold_gap_scan") is True
        else None
    )
    cold_last_turn_ts = float(raw_cl_ts) if _is_number(raw_cl_ts) else None
    cur_turn_id = cur_turn_id or cold_last_turn_id

    def _exclude_turn(tid_val, *, disabled=False, drop_known=False):
        if not tid_val:
            return
        if disabled:
            dis_turn_set.add(tid_val)
            _push_unique(dis_turn_ids, tid_val, MAX_EXCLUDED_TURNS)
        excluded_set.add(tid_val)
        _push_unique(excl_turn_ids, tid_val, MAX_EXCLUDED_TURNS)
        if drop_known and tid_val in known_turn_ids:
            known_turn_ids.remove(tid_val)

    def _is_codex_binding_row(entry_obj, p_obj):
        et_b = entry_obj.get("type")
        if et_b == "response_item":
            return p_obj.get("type") in (
                "function_call",
                "mcp_tool_call",
                "custom_tool_call",
                "function_call_output",
                "mcp_tool_call_output",
                "custom_tool_call_output",
            )
        if et_b == "event_msg":
            pt_b = p_obj.get("type")
            if pt_b == "mcp_tool_call_end":
                return True
            if pt_b == "item_completed" and p_obj.get("thread_id") == transcript_tid:
                it_b = p_obj.get("item")
                return _is_dict(it_b) and it_b.get("type") in ("McpToolCall", "mcp_tool_call")
        return False

    cold_act_off = None
    if not cont_cursor:
        if partial_gap:
            cold_proc_end = offset
            hit_cold_dl = False
            for c_idx, (_gs, _ge, row) in enumerate(gap_rows):
                if c_idx > 0 and deadline is not None and (time.monotonic() >= deadline):
                    hit_cold_dl = True
                    break
                if row.get("__corrupt_jsonl__") is True:
                    if not ignore_pre_turn_binds:
                        _taint_inflight(cold=True)
                        scan_incomplete = True
                    cold_proc_end = _ge
                    continue
                p = row.get("payload")
                if not _is_dict(p):
                    cold_proc_end = _ge
                    continue
                if _gs < dis_skip_off:
                    obs_ts = _parse_entry_timestamp(
                        row.get("timestamp")
                        or p.get("completed_at_ms")
                        or p.get("started_at_ms")
                        or p.get("timestamp")
                    )
                    if obs_ts is not None:
                        dis_skip_ts = obs_ts if dis_skip_ts is None else max(dis_skip_ts, obs_ts)
                if row.get("type") == "event_msg" and p.get("type") == "task_started":
                    tid = p.get("turn_id")
                    if _is_str(tid) and tid.strip():
                        clean_old_tid = tid.strip()
                        if cold_last_turn_id and cold_last_turn_id != clean_old_tid:
                            _exclude_turn(cold_last_turn_id)
                        _taint_inflight(cold=True)
                        cold_last_turn_id = clean_old_tid
                        cold_last_turn_start = _gs
                        cold_last_turn_ts = _parse_entry_timestamp(
                            row.get("timestamp") or p.get("timestamp")
                        )
                        cur_turn_id = clean_old_tid
                        if skip_watermark_only or _gs < dis_skip_off:
                            _exclude_turn(clean_old_tid, disabled=True)
                elif (
                    not skip_watermark_only
                    and _gs >= dis_skip_off
                    and (row.get("type") == "response_item")
                    and (
                        not (
                            (p.get("thread_id") or row.get("thread_id")) is not None
                            and (
                                not _is_str(p.get("thread_id") or row.get("thread_id"))
                                or (
                                    bool(str(p.get("thread_id") or row.get("thread_id")).strip())
                                    and str(p.get("thread_id") or row.get("thread_id")).strip()
                                    != transcript_tid
                                )
                            )
                        )
                    )
                    and cold_last_turn_id
                    and (not foreign_tainted)
                    and (not scan_incomplete)
                    and (not awaiting_in_delta_bind)
                    and (_gs < _ge)
                    and (_ge - _gs <= 1024 * 1024)
                    and (
                        p.get("type") in ("function_call_output", "custom_tool_call_output")
                        or (
                            p.get("type") in ("function_call", "custom_tool_call")
                            and _clean_str(p.get("name") or p.get("tool_name")) == "apply_patch"
                        )
                    )
                ):
                    cold_test_spans = (cold_test_spans + [[_gs, _ge]])[-64:]
                    if not ignore_pre_turn_binds:
                        _proc_cdx_bind(row, p, allow_activate_turn=False, entry_start_offset=_gs)
                    cold_proc_end = _ge
                    continue
                elif (
                    not ignore_pre_turn_binds
                    and _proc_cdx_bind(row, p, allow_activate_turn=False, entry_start_offset=_gs)[0]
                ):
                    cold_proc_end = _ge
                    continue
                elif ignore_pre_turn_binds and _is_codex_binding_row(row, p):
                    if (
                        not skip_watermark_only
                        and _gs >= dis_skip_off
                        and cold_last_turn_id
                        and (_gs < _ge)
                        and (_ge - _gs <= 1024 * 1024)
                    ):
                        cold_test_spans = (cold_test_spans + [[_gs, _ge]])[-64:]
                    cold_proc_end = _ge
                    continue
                elif (
                    row.get("type") == "event_msg"
                    and p.get("type") == "item_started"
                    and (p.get("thread_id") == transcript_tid)
                ):
                    it_pre = p.get("item")
                    if _is_dict(it_pre) and it_pre.get("type") == "CommandExecution":
                        cid_pre = it_pre.get("id")
                        if _is_str(cid_pre) and cid_pre:
                            s_ts_pre = _parse_entry_timestamp(
                                p.get("started_at_ms")
                                or it_pre.get("started_at_ms")
                                or it_pre.get("started_at")
                                or it_pre.get("created_at")
                                or row.get("timestamp")
                            )
                            s_tid_pre = _get_str(p, "turn_id")
                            if (
                                skip_watermark_only
                                or _gs < dis_skip_off
                                or (not cold_last_turn_id)
                                or (s_tid_pre and s_tid_pre != cold_last_turn_id)
                                or foreign_tainted
                                or scan_incomplete
                                or awaiting_in_delta_bind
                                or (
                                    bind_ts is not None
                                    and s_ts_pre is not None
                                    and (s_ts_pre < bind_ts)
                                )
                                or (
                                    last_target_bind_ts is not None
                                    and s_ts_pre is not None
                                    and (s_ts_pre < last_target_bind_ts)
                                )
                                or (
                                    auto_cut_off_ts is not None
                                    and s_ts_pre is not None
                                    and (s_ts_pre < auto_cut_off_ts)
                                )
                            ):
                                _push_unique(tainted_cids, cid_pre, 128)
                            else:
                                if s_ts_pre is not None:
                                    _put_bounded_dict(cdx_start_ts_m, cid_pre, s_ts_pre, 256)
                                _push_unique(inflight_cids, cid_pre, 64)
                elif (
                    row.get("type") == "event_msg"
                    and p.get("type") == "item_completed"
                    and (p.get("thread_id") == transcript_tid)
                ):
                    it_done = p.get("item")
                    if (
                        (skip_watermark_only or _gs < dis_skip_off)
                        and _is_dict(it_done)
                        and (it_done.get("type") == "CommandExecution")
                    ):
                        dis_cid = it_done.get("id")
                        if (
                            _is_str(dis_cid)
                            and dis_cid
                            and (_cdx_cmd_prefilt(it_done.get("command")) is not None)
                        ):
                            _push_unique(completed, _sha_hex(dis_cid), MAX_COMPLETED_TEST_IDS)
                    if (
                        not skip_watermark_only
                        and _gs >= dis_skip_off
                        and _is_dict(it_done)
                        and (it_done.get("type") in ("CommandExecution", "FileChange"))
                        and cold_last_turn_id
                        and (not foreign_tainted)
                        and (not scan_incomplete)
                        and (not awaiting_in_delta_bind)
                        and (_gs < _ge)
                        and (_ge - _gs <= 1024 * 1024)
                    ):
                        cold_test_spans = (cold_test_spans + [[_gs, _ge]])[-64:]
                cold_proc_end = _ge
            if skip_watermark_only:
                _taint_inflight()
            return (
                [],
                _codex_state(
                    cold_proc_end if hit_cold_dl else gap_scan_end,
                    cold_gap=True,
                    awaiting_delta=awaiting_in_delta_bind,
                    cold_last_turn_id=cold_last_turn_id,
                    cold_last_turn_start=cold_last_turn_start,
                    cold_last_turn_ts=cold_last_turn_ts,
                    cold_test_spans=cold_test_spans,
                ),
            )
        merged_cold = gap_rows + win_entries
        if last_nl < 0 and (not merged_cold) and (not cold_last_turn_id):
            return ([], _codex_state(start, awaiting_delta=awaiting_in_delta_bind))
        had_prior_cold_gap = bool(same and previous.get("cold_gap_scan") is True)
        pre_cold_state = _codex_state(
            offset,
            cold_gap=had_prior_cold_gap,
            awaiting_delta=awaiting_in_delta_bind,
            **{
                "cold_last_turn_id": cold_last_turn_id,
                "cold_last_turn_start": cold_last_turn_start,
                "cold_last_turn_ts": cold_last_turn_ts,
                "cold_test_spans": [[sr, er] for sr, er, _ in old_cold_rows],
            }
            if had_prior_cold_gap
            else {},
        )
        need_cold_active = False
        last_turn_idx = None
        for index in range(len(merged_cold) - 1, -1, -1):
            row = merged_cold[index][2]
            p = row.get("payload", {})
            if row.get("type") == "event_msg" and _is_dict(p) and (p.get("type") == "task_started"):
                last_turn_idx = index
                break
        if last_turn_idx is not None:
            cold_act_off = merged_cold[last_turn_idx][0]
            init_proc_end = offset
            need_cold_active = True
            act_entries = [*old_cold_rows, *merged_cold]
        elif cold_last_turn_id:
            cur_turn_id = cold_last_turn_id
            cold_act_off = cold_last_turn_start
            if (
                skip_watermark_only
                or cold_last_turn_start < dis_skip_off
                or (
                    awaiting_in_delta_bind
                    and (
                        not (
                            bind_ts is not None
                            and cold_last_turn_ts is not None
                            and (cold_last_turn_ts >= bind_ts)
                        )
                    )
                )
            ):
                _exclude_turn(
                    cold_last_turn_id,
                    disabled=bool(skip_watermark_only or cold_last_turn_start < dis_skip_off),
                )
            elif cold_last_turn_id not in excluded_set:
                _push_unique(known_turn_ids, cold_last_turn_id, MAX_TRACKED_TURNS)
                awaiting_post_rebind_turn = False
                awaiting_in_delta_bind = False
            init_proc_end = offset
            act_entries = old_cold_rows + merged_cold
        else:
            for _as, _ae, row in merged_cold:
                if row.get("__corrupt_jsonl__") is True:
                    _taint_inflight()
                    scan_incomplete = True
                    continue
                p = row.get("payload")
                if not _is_dict(p):
                    continue
                if _proc_cdx_bind(row, p, allow_activate_turn=False, entry_start_offset=_as)[0]:
                    continue
                if (
                    row.get("type") == "event_msg"
                    and p.get("type") == "item_started"
                    and (p.get("thread_id") == transcript_tid)
                    and _is_dict(p.get("item"))
                    and (p["item"].get("type") == "CommandExecution")
                    and _is_str(p["item"].get("id"))
                    and p["item"]["id"]
                ):
                    _push_unique(tainted_cids, p["item"]["id"], 128)
            return ([], _codex_state(end))
    else:
        pre_cold_state = None
        need_cold_active = False
        init_proc_end = offset
        if partial_gap:
            act_entries = gap_rows
        else:
            act_entries = gap_rows + win_entries
            if last_nl < 0 and (not act_entries):
                return ([], _codex_state(start))
    seen = set(completed)
    processed_end = init_proc_end
    hit_loop_dl = False
    rem_cold_spans = []
    saw_cold_act = not need_cold_active
    hist_turn_st = cold_last_turn_start
    hist_turn_ts = cold_last_turn_ts
    stopped_idx = len(act_entries)
    for entry_idx, (entry_start, entry_end, entry) in enumerate(act_entries):
        is_cold_hist = bool(cold_act_off is not None and entry_start < cold_act_off)
        if entry_idx > 0 and deadline is not None and (time.monotonic() >= deadline):
            hit_loop_dl = True
            stopped_idx = entry_idx
            rem_cold_spans = [
                [s_rem, e_rem] for s_rem, e_rem, _ in act_entries[entry_idx:] if e_rem <= offset
            ]
            break
        if not is_cold_hist:
            saw_cold_act = True
        if entry.get("__corrupt_jsonl__") is True:
            if is_cold_hist and ignore_pre_turn_binds:
                continue
            for inflight_cid in inflight_cids:
                _push_unique(incomp_call_ids, inflight_cid, 128)
            inflight_cids.clear()
            scan_incomplete = True
            if not is_cold_hist:
                max_cdx_bad_off = (
                    entry_start if max_cdx_bad_off is None else max(max_cdx_bad_off, entry_start)
                )
                processed_end = max(processed_end, entry_end)
            continue
        etype = entry.get("type")
        p = entry.get("payload")
        if not _is_dict(p):
            if not is_cold_hist:
                processed_end = max(processed_end, entry_end)
            continue
        if entry_start < dis_skip_off:
            obs_e_ts = _parse_entry_timestamp(
                entry.get("timestamp")
                or p.get("completed_at_ms")
                or p.get("started_at_ms")
                or p.get("timestamp")
            )
            if obs_e_ts is not None:
                dis_skip_ts = obs_e_ts if dis_skip_ts is None else max(dis_skip_ts, obs_e_ts)
        elif not skip_watermark_only and etype == "response_item":
            raw_ri_tid = p.get("thread_id") or entry.get("thread_id")
            ri_foreign_tid = raw_ri_tid is not None and (
                not _is_str(raw_ri_tid)
                or (bool(raw_ri_tid.strip()) and raw_ri_tid.strip() != transcript_tid)
            )
            ri_pt = "" if ri_foreign_tid else p.get("type")
            ri_cid = _clean_str(p.get("call_id") or p.get("id"))
            bad_t_ap = bool(
                cur_turn_id
                and (
                    cur_turn_id in dis_turn_set
                    or (not is_cold_hist and cur_turn_id in excluded_set)
                )
            )
            if (
                ri_pt in ("function_call", "custom_tool_call")
                and _clean_str(p.get("name") or p.get("tool_name")) == "apply_patch"
            ):
                ap_call_ok = bool(
                    not foreign_tainted
                    and (not awaiting_in_delta_bind)
                    and (not awaiting_post_rebind_turn)
                    and (not bad_t_ap)
                )
                ap_toks = (
                    _patch_test_toks(
                        p.get("input") if p.get("input") is not None else p.get("arguments"),
                        norm_meta_cwd,
                    )
                    if ap_call_ok
                    else []
                )
                if ap_toks and ri_cid:
                    _put_bounded_dict(pend_cdx_edits, ri_cid, ap_toks, 32)
            elif (
                ri_pt in ("function_call_output", "custom_tool_call_output")
                and ri_cid
                and (ri_cid in pend_cdx_edits)
            ):
                prev_ap_toks = pend_cdx_edits.pop(ri_cid, [])
                ap_ts = _parse_entry_timestamp(entry.get("timestamp") or p.get("timestamp"))
                ap_active = bool(
                    not foreign_tainted
                    and (not awaiting_in_delta_bind)
                    and (not awaiting_post_rebind_turn)
                    and (not bad_t_ap)
                    and (
                        not any(
                            (
                                c_ts is not None and ap_ts is not None and (ap_ts < c_ts)
                                for c_ts in (bind_ts, last_target_bind_ts, auto_cut_off_ts)
                            )
                        )
                    )
                    and (
                        not (
                            dis_skip_ts is not None and ap_ts is not None and (ap_ts <= dis_skip_ts)
                        )
                    )
                )
                if ap_active and _patch_out_ok(p.get("output")) and prev_ap_toks:
                    for t_ap in prev_ap_toks:
                        _add_dirty_ed(dirty_t_shas, dirty_edit_ts, t_ap, ap_ts)
        # Per scripts/codex_tool_outcomes.py:1-7, native event_msg/item_completed/CommandExecution
        # records include nested commands in code mode and carry authoritative thread_id + integer
        # exit_code; response_item wrappers only carry unstructured text without thread_id or
        # exit_code and are deliberately excluded from test collection so tool stdout text can
        # never forge exit codes and code-mode executions are never double-counted.
        if (
            not (is_cold_hist and ignore_pre_turn_binds)
            and _proc_cdx_bind(
                entry, p, allow_activate_turn=not is_cold_hist, entry_start_offset=entry_start
            )[0]
        ):
            if not is_cold_hist:
                processed_end = max(processed_end, entry_end)
            continue
        if etype != "event_msg":
            if not is_cold_hist:
                processed_end = max(processed_end, entry_end)
            continue
        ptype = p.get("type")
        if skip_watermark_only or entry_start < dis_skip_off:
            raw_dis_tid = p.get("turn_id")
            if _is_str(raw_dis_tid) and raw_dis_tid.strip():
                _exclude_turn(raw_dis_tid.strip(), disabled=True, drop_known=True)
        if ptype == "task_started":
            if cold_act_off is not None and entry_start == cold_act_off:
                if cold_last_turn_id:
                    _exclude_turn(cold_last_turn_id)
                _taint_inflight()
            tid = p.get("turn_id")
            clean_tid = tid.strip() if _is_str(tid) and tid.strip() else ""
            if clean_tid:
                cur_turn_id = clean_tid
            turn_ts = _parse_entry_timestamp(entry.get("timestamp") or p.get("timestamp"))
            if (
                skip_watermark_only
                or entry_start < dis_skip_off
                or (
                    awaiting_in_delta_bind
                    and (not (bind_ts is not None and turn_ts is not None and (turn_ts >= bind_ts)))
                )
            ):
                _exclude_turn(
                    clean_tid, disabled=bool(skip_watermark_only or entry_start < dis_skip_off)
                )
                if turn_ts is not None and entry_start < dis_skip_off:
                    dis_skip_ts = turn_ts if dis_skip_ts is None else max(dis_skip_ts, turn_ts)
            elif is_cold_hist:
                hist_turn_st = entry_start
                hist_turn_ts = turn_ts
                awaiting_post_rebind_turn = False
                awaiting_in_delta_bind = False
                _exclude_turn(clean_tid)
            else:
                awaiting_post_rebind_turn = False
                awaiting_in_delta_bind = False
                if clean_tid and clean_tid not in excluded_set:
                    _push_unique(known_turn_ids, clean_tid, MAX_TRACKED_TURNS)
            if not is_cold_hist:
                processed_end = max(processed_end, entry_end)
            continue
        if ptype == "item_started" and p.get("thread_id") == transcript_tid:
            s_item = p.get("item")
            if _is_dict(s_item) and s_item.get("type") == "CommandExecution":
                s_cid = s_item.get("id")
                if _is_str(s_cid) and s_cid:
                    s_ts = _parse_entry_timestamp(
                        p.get("started_at_ms")
                        or s_item.get("started_at_ms")
                        or s_item.get("started_at")
                        or s_item.get("created_at")
                        or entry.get("timestamp")
                    )
                    s_tid_raw = p.get("turn_id")
                    s_tid = s_tid_raw.strip() if _is_str(s_tid_raw) else ""
                    turn_blocked = bool(
                        awaiting_post_rebind_turn
                        or awaiting_in_delta_bind
                        or (
                            s_tid
                            and (s_tid in dis_turn_set if is_cold_hist else s_tid in excluded_set)
                        )
                        or (not is_cold_hist and (known_turn_ids or excluded_set) and (not s_tid))
                    )
                    if s_ts is not None:
                        _put_bounded_dict(cdx_start_ts_m, s_cid, s_ts, 256)
                    if (
                        skip_watermark_only
                        or entry_start < dis_skip_off
                        or foreign_tainted
                        or turn_blocked
                        or (bind_ts is not None and s_ts is not None and (s_ts < bind_ts))
                        or (
                            last_target_bind_ts is not None
                            and s_ts is not None
                            and (s_ts < last_target_bind_ts)
                        )
                        or (
                            auto_cut_off_ts is not None
                            and s_ts is not None
                            and (s_ts < auto_cut_off_ts)
                        )
                    ):
                        _push_unique(tainted_cids, s_cid, 128)
                    elif scan_incomplete:
                        _push_unique(incomp_call_ids, s_cid, 128)
                    else:
                        _push_unique(inflight_cids, s_cid, 64)
            if not is_cold_hist:
                processed_end = max(processed_end, entry_end)
            continue
        if ptype != "item_completed" or p.get("thread_id") != transcript_tid:
            if not is_cold_hist:
                processed_end = max(processed_end, entry_end)
            continue
        item = p.get("item")
        if awaiting_post_rebind_turn or awaiting_in_delta_bind:
            if not is_cold_hist:
                processed_end = max(processed_end, entry_end)
            continue
        item_tid_raw = p.get("turn_id")
        item_tid = item_tid_raw.strip() if _is_str(item_tid_raw) and item_tid_raw.strip() else ""
        is_dis_turn_it = bool(item_tid and item_tid in dis_turn_set)
        if not is_cold_hist:
            if known_turn_ids or excluded_set:
                if not item_tid or (item_tid in excluded_set and (not is_dis_turn_it)):
                    processed_end = max(processed_end, entry_end)
                    continue
                if known_turn_ids and item_tid not in known_turn_ids and (not is_dis_turn_it):
                    processed_end = max(processed_end, entry_end)
                    continue
            elif item_tid and item_tid in excluded_set and (not is_dis_turn_it):
                processed_end = max(processed_end, entry_end)
                continue
        if (
            _is_dict(item)
            and item.get("type") == "FileChange"
            and (not skip_watermark_only)
            and (entry_start >= dis_skip_off)
            and (not is_dis_turn_it)
            and (not foreign_tainted)
            and (
                _is_str(item.get("status"))
                and item["status"].strip().lower()
                in ("completed", "applied", "succeeded", "ok", "done")
            )
        ):
            fc_ts = _parse_entry_timestamp(
                p.get("started_at_ms") or p.get("completed_at_ms") or entry.get("timestamp")
            )
            fc_cut_ok = not any(
                (
                    c_ts is not None and (fc_ts is None or fc_ts < c_ts)
                    for c_ts in (bind_ts, last_target_bind_ts, auto_cut_off_ts)
                )
            ) and (not (dis_skip_ts is not None and fc_ts is not None and (fc_ts <= dis_skip_ts)))
            fc_cwd, _ = _normalize_host_cwd(item.get("cwd") or p.get("cwd") or raw_meta_cwd)
            fc_paths = []
            if fc_cut_ok and _is_str(item.get("path")):
                fc_paths.append(item["path"])
            raw_chgs = item.get("changes") if fc_cut_ok else None
            if _is_list(raw_chgs):
                for chg_it in raw_chgs:
                    if _is_map(chg_it):
                        fc_paths.append(chg_it.get("path") or chg_it.get("file_path"))
            elif _is_map(raw_chgs):
                fc_paths.extend(raw_chgs.keys())
            for fp_cand in fc_paths:
                fc_tok = _edited_test_token(fp_cand, fc_cwd or norm_meta_cwd)
                if fc_tok:
                    _add_dirty_ed(dirty_t_shas, dirty_edit_ts, fc_tok, fc_ts)
            if not is_cold_hist:
                processed_end = max(processed_end, entry_end)
            continue
        if not _is_dict(item) or item.get("type") != "CommandExecution":
            if not is_cold_hist:
                processed_end = max(processed_end, entry_end)
            continue
        status = item.get("status")
        if status not in ("completed", "failed"):
            if not is_cold_hist:
                processed_end = max(processed_end, entry_end)
            continue
        call_id = item.get("id")
        if not _is_str(call_id) or not call_id:
            if not is_cold_hist:
                processed_end = max(processed_end, entry_end)
            continue
        raw_code = item.get("exit_code")
        if not _is_int_no_b(raw_code):
            if not is_cold_hist:
                processed_end = max(processed_end, entry_end)
            continue
        if status == "failed" and raw_code == 0:
            if not is_cold_hist:
                processed_end = max(processed_end, entry_end)
            continue
        pre_bind_snap = {
            "known_turn_ids": list(known_turn_ids[-MAX_TRACKED_TURNS:]),
            "excluded_turn_ids": list(excl_turn_ids[-MAX_EXCLUDED_TURNS:]),
            "disabled_turn_ids": list(dis_turn_ids[-MAX_EXCLUDED_TURNS:]),
            "awaiting_post_rebind_turn": awaiting_post_rebind_turn,
            "awaiting_in_delta_bind": awaiting_in_delta_bind,
            "active_in_flight_ids": list(inflight_cids[-64:]),
            "inflight_start_ts": {
                k: cdx_start_ts_m[k] for k in inflight_cids[-64:] if k in cdx_start_ts_m
            },
            "tainted_call_ids": list(tainted_cids[-128:]),
            "incomplete_call_ids": list(incomp_call_ids[-128:]),
            "pending_codex_id_calls": dict(pending_codex_id_calls),
            "pending_codex_gov_calls": dict(pending_codex_gov_calls),
            "pending_codex_edit_calls": dict(pend_cdx_edits),
            "last_target_bind_ts": last_target_bind_ts,
            "auto_origin_cmd_cutoff_ts": auto_cut_off_ts,
            "seen_bound_uuid": seen_bound_uuid,
            "foreign_tainted": foreign_tainted,
            "scan_incomplete": scan_incomplete,
            "dirty_test_shas": list(dirty_t_shas[-64:]),
            "dirty_edit_ts": {
                k: list(dirty_edit_ts[k]) for k in dirty_t_shas[-64:] if k in dirty_edit_ts
            },
        }
        if call_id in inflight_cids:
            inflight_cids.remove(call_id)
        was_tnt_start = call_id in tainted_cids
        if was_tnt_start:
            tainted_cids.remove(call_id)
        was_inc_start = call_id in incomp_call_ids
        if was_inc_start:
            incomp_call_ids.remove(call_id)
        rec_st_ts = cdx_start_ts_m.pop(call_id, None)
        item_beg_ts = _parse_entry_timestamp(
            p.get("started_at_ms")
            or item.get("started_at_ms")
            or item.get("started_at")
            or item.get("created_at")
        )
        item_done_ts = _parse_entry_timestamp(
            p.get("completed_at_ms")
            or item.get("completed_at_ms")
            or item.get("completed_at")
            or entry.get("timestamp")
        )
        if item_beg_ts is None:
            item_beg_ts = rec_st_ts
        eff_codex_ts = item_beg_ts if item_beg_ts is not None else item_done_ts
        if bind_ts is not None and (
            eff_codex_ts is None
            or eff_codex_ts < bind_ts
            or (item_done_ts is not None and item_done_ts < bind_ts)
        ):
            was_tnt_start = True
        if last_target_bind_ts is not None and (
            eff_codex_ts is None or eff_codex_ts < last_target_bind_ts
        ):
            was_tnt_start = True
        if auto_cut_off_ts is not None and (eff_codex_ts is None or eff_codex_ts < auto_cut_off_ts):
            was_tnt_start = True
        if dis_skip_ts is not None and eff_codex_ts is not None and (eff_codex_ts <= dis_skip_ts):
            was_tnt_start = True
        if entry_start < cdx_rev_floor:
            if not is_cold_hist:
                processed_end = max(processed_end, entry_end)
            continue
        exit_code = str(raw_code)
        key = _sha_hex(call_id)
        chosen_raw_cwd = None
        for cand_cwd in (item.get("cwd"), p.get("cwd"), raw_meta_cwd):
            if cand_cwd is not None and (not (_is_str(cand_cwd) and (not cand_cwd.strip()))):
                chosen_raw_cwd = cand_cwd
                break
        item_cwd, item_cwd_bad = _normalize_host_cwd(chosen_raw_cwd)
        if key in seen:
            if (
                dirty_t_shas
                and (not skip_watermark_only)
                and (entry_start >= dis_skip_off)
                and (not is_dis_turn_it)
                and (not foreign_tainted)
                and (not scan_incomplete)
                and (not was_inc_start)
                and (not was_tnt_start)
            ):
                seen_raw_cmd = _cdx_cmd_prefilt(item.get("command"))
                if seen_raw_cmd is not None:
                    s_out, s_hit, s_miss = _codex_command_output_and_cache_flags(item)
                    s_meta = extract_command_metadata(
                        seen_raw_cmd,
                        cwd=item_cwd,
                        cwd_unknown=item_cwd_bad,
                        require_cwd_for_scope=True,
                    )
                    s_pr = classify_test_command(
                        command=s_meta,
                        output=s_out,
                        exit_code=exit_code,
                        slot="",
                        home=home,
                        cache_hit=s_hit,
                        cache_miss=s_miss,
                        apply_ledger=False,
                    )
                    if s_pr.get("emit") in ("test_passed", "test_failed"):
                        _consume_matching_dirty_tests(
                            dirty_t_shas,
                            s_meta,
                            item_cwd,
                            outcome_emit=str(s_pr.get("emit")),
                            output=s_out,
                            cmd_start_ts=item_beg_ts,
                            edit_ts_map=dirty_edit_ts,
                        )
            if not is_cold_hist:
                processed_end = max(processed_end, entry_end)
            continue
        raw_cmd = _cdx_cmd_prefilt(item.get("command"))
        if raw_cmd is None:
            if (
                raw_code == 0
                and (not skip_watermark_only)
                and (entry_start >= dis_skip_off)
                and (not is_dis_turn_it)
                and (not foreign_tainted)
                and (not was_tnt_start)
            ):
                for sh_tok in _extract_shell_written_test_tokens(
                    item.get("command"),
                    item_cwd if not item_cwd_bad else norm_meta_cwd,
                    exit_ok=True,
                ):
                    _add_dirty_ed(dirty_t_shas, dirty_edit_ts, sh_tok, item_done_ts)
            if not is_cold_hist:
                processed_end = max(processed_end, entry_end)
            continue
        output, cache_hit, cache_miss = _codex_command_output_and_cache_flags(item)
        if not is_cold_hist:
            seen.add(key)
            completed.append(key)
            processed_end = max(processed_end, entry_end)
        elif skip_watermark_only or entry_start < dis_skip_off or is_dis_turn_it:
            seen.add(key)
            completed.append(key)
            continue
        if (
            skip_watermark_only
            or entry_start < dis_skip_off
            or is_dis_turn_it
            or foreign_tainted
            or scan_incomplete
            or was_inc_start
            or was_tnt_start
        ):
            if (
                not is_cold_hist
                and (not skip_watermark_only)
                and (entry_start >= dis_skip_off)
                and (not is_dis_turn_it)
            ):
                need_inc = bool(
                    (scan_incomplete or was_inc_start)
                    and (not foreign_tainted)
                    and (not was_tnt_start)
                )
                if (need_inc or foreign_tainted) and _is_test_probe(
                    extract_command_metadata(
                        raw_cmd, cwd=item_cwd, cwd_unknown=item_cwd_bad, require_cwd_for_scope=True
                    ),
                    output,
                    exit_code,
                    home,
                ):
                    if need_inc:
                        inc_withheld_n += 1
                    else:
                        cdx_ft_withheld += 1
            continue
        if (
            not is_cold_hist
            and bind_ts is not None
            and (eff_codex_ts is not None)
            and (eff_codex_ts >= bind_ts)
        ):
            active_on_tgt = True
        try:
            cdx_cmd_meta = extract_command_metadata(
                raw_cmd, cwd=item_cwd, cwd_unknown=item_cwd_bad, require_cwd_for_scope=True
            )
            if (
                not cdx_cmd_meta["has_test_cmd"]
                and raw_code == 0
                or (
                    cdx_cmd_meta["has_test_cmd"]
                    and cdx_cmd_meta["wrote_test"]
                    and (
                        raw_code == 0
                        or bool(_SUMMARY.search(output) or _PYTEST_FAILURE_EVIDENCE.search(output))
                    )
                )
            ):
                pre_sh_c, post_sh_c = _extract_shell_written_test_tokens(
                    raw_cmd,
                    item_cwd if not item_cwd_bad else norm_meta_cwd,
                    partition=True,
                    exit_ok=raw_code == 0,
                    test_failed_ev=bool(raw_code != 0 or _PYTEST_FAILURE_EVIDENCE.search(output)),
                )
                if cdx_cmd_meta["has_test_cmd"] and pre_sh_c:
                    _consume_matching_dirty_tests(
                        pre_sh_c,
                        {**cdx_cmd_meta, "ambiguous_shell": False},
                        item_cwd,
                        outcome_emit="test_passed" if raw_code == 0 else "test_failed",
                        output=output,
                    )
                for sh_tok2 in (*pre_sh_c, *post_sh_c):
                    _add_dirty_ed(dirty_t_shas, dirty_edit_ts, sh_tok2, item_done_ts)
            if cdx_cmd_meta["has_test_cmd"] and dirty_t_shas:
                cdx_probe = classify_test_command(
                    command=cdx_cmd_meta,
                    output=output,
                    exit_code=exit_code,
                    slot="",
                    home=home,
                    cache_hit=cache_hit,
                    cache_miss=cache_miss,
                    apply_ledger=False,
                )
                if cdx_probe.get("emit") in (
                    "test_passed",
                    "test_failed",
                ) and _consume_matching_dirty_tests(
                    dirty_t_shas,
                    cdx_cmd_meta,
                    item_cwd,
                    outcome_emit=str(cdx_probe.get("emit")),
                    output=output,
                    cmd_start_ts=item_beg_ts,
                    edit_ts_map=dirty_edit_ts,
                ):
                    cdx_cmd_meta["prior_test_edit"] = True
        except _HelperBudgetTimeout:
            raise
        except Exception:
            if not is_cold_hist:
                cdx_rec_err_n += 1
            continue
        if is_cold_hist:
            continue
        invocations.append(
            {
                "command": cdx_cmd_meta,
                "output": output,
                "exit_code": exit_code,
                "cache_hit": cache_hit,
                "cache_miss": cache_miss,
                "ts": item_done_ts,
                "start_ts": item_beg_ts,
                "cursor_start": entry_start,
                "cursor_end": entry_end,
                "call_key": key,
                "pre_binding_state": pre_bind_snap,
            }
        )
    if hit_loop_dl and (not saw_cold_act):
        next_cold_off = act_entries[stopped_idx][0] if stopped_idx < len(act_entries) else offset
        if skip_watermark_only:
            _taint_inflight()
        if next_cold_off > offset:
            return (
                [],
                _codex_state(
                    next_cold_off,
                    cold_gap=True,
                    awaiting_delta=awaiting_in_delta_bind,
                    trim=True,
                    cold_last_turn_id=cur_turn_id,
                    cold_last_turn_start=hist_turn_st,
                    cold_last_turn_ts=hist_turn_ts,
                    cold_test_spans=[],
                ),
            )
        return (
            [],
            _codex_state(
                offset,
                cold_gap=True,
                awaiting_delta=awaiting_in_delta_bind,
                trim=True,
                cold_last_turn_id=cur_turn_id,
                cold_last_turn_start=hist_turn_st,
                cold_last_turn_ts=hist_turn_ts,
                cold_test_spans=rem_cold_spans[-32:],
            ),
        )
    broke_on_dl = bool(hit_loop_dl or partial_gap)
    if hit_loop_dl:
        final_cdx_off = offset if rem_cold_spans else processed_end
    elif partial_gap:
        final_cdx_off = max(processed_end, gap_scan_end)
    else:
        final_cdx_off = end
    if skip_watermark_only:
        _taint_inflight()
    extra_cdx = {}
    if inc_withheld_n > 0:
        extra_cdx["_scan_incomplete_withheld"] = inc_withheld_n
    if cdx_ft_withheld > 0:
        extra_cdx["_foreign_tainted_withheld"] = cdx_ft_withheld
    if cdx_rec_err_n > 0:
        extra_cdx["_record_error_withheld"] = cdx_rec_err_n
    if rem_cold_spans:
        extra_cdx.update(
            cold_last_turn_id=cur_turn_id,
            cold_last_turn_start=cold_last_turn_start,
            cold_last_turn_ts=cold_last_turn_ts,
            cold_test_spans=rem_cold_spans[-32:],
        )
    return (
        invocations,
        _codex_state(
            final_cdx_off,
            cold_gap=bool(rem_cold_spans),
            awaiting_delta=awaiting_in_delta_bind if broke_on_dl else False,
            trim=True,
            **extra_cdx,
        ),
    )


def _agy_spill_ht(header_text, transcript_path):
    if not transcript_path or "file://" not in header_text:
        return ("", "")
    match = _AGY_TRUNCATION_SPILL_RE.match(_strip_agy_ts(header_text))
    if not match:
        return ("", "")
    spilled_path = match.group(1).rstrip(".,;:)")
    if not spilled_path or ".." in Path(spilled_path).parts:
        return ("", "")
    try:
        steps_root = Path(os.path.realpath(transcript_path)).parent.parent / "steps"
        spilled_real = Path(os.path.realpath(spilled_path))
        if steps_root not in spilled_real.parents or spilled_real.name != "output.txt":
            return ("", "")
        if not _dir_is_safe_owned(steps_root) or not _dir_is_safe_owned(spilled_real.parent):
            return ("", "")
        fd = _open_regular_transcript_fd(spilled_path, check_write_bits=True)
        if fd is None:
            return ("", "")
        try:
            size = os.lseek(fd, 0, os.SEEK_END)
            os.lseek(fd, 0, os.SEEK_SET)
            if size <= 8 * 1024 * 1024:
                chunks = []
                rem_b = size
                while rem_b > 0:
                    blk = os.read(fd, min(rem_b, 262144))
                    if not blk:
                        break
                    chunks.append(blk)
                    rem_b -= len(blk)
                full_raw = b"".join(chunks)
                head_s = full_raw[:SPILLED_HEAD_BYTES].decode("utf-8", errors="replace")
                full_s = full_raw.decode("utf-8", errors="replace")
                if "\n\nCommand output:\n" in full_s:
                    sp_h, sp_sep, sp_b = full_s.partition("\n\nCommand output:\n")
                    return (head_s, sp_h + sp_sep + _compact_test_output_preserving_evidence(sp_b))
                return (head_s, _compact_test_output_preserving_evidence(full_s))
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
            "__UNITARES_OUTPUT_PREFIX_OVERFLOW__\n" + tail_raw.decode("utf-8", errors="replace"),
        )
    except OSError:
        return ("", "")


def _parse_agy_out(entry, content, transcript_path):
    hdr_section, sep, out_section = content.partition("\n\nCommand output:\n")
    if not sep:
        return None
    hdr_match = _AGY_HEADER_EXIT_CODE_RE.search(hdr_section)
    raw_ec = entry.get("exit_code")
    if _is_int_no_b(raw_ec):
        exit_code = str(raw_ec)
        if hdr_match and hdr_match.group(1) != exit_code:
            return None
    elif raw_ec is not None or not hdr_match:
        return None
    else:
        exit_code = hdr_match.group(1)
    clean_hdr = _strip_agy_ts(hdr_section)
    is_spilled = bool(
        _AGY_TRUNCATION_SPILL_RE.match(clean_hdr)
        or clean_hdr.lstrip().startswith("The tool's output was truncated")
    )
    spill_head, spill_tail = _agy_spill_ht(hdr_section, transcript_path) if is_spilled else ("", "")
    if is_spilled and (not spill_tail):
        return None
    if spill_tail:
        if "\n\nCommand output:\n" in spill_head:
            sp_hdr_m = _AGY_HEADER_EXIT_CODE_RE.search(
                spill_head.partition("\n\nCommand output:\n")[0]
            )
            if sp_hdr_m and sp_hdr_m.group(1) != exit_code:
                return None
        spill_t_body = (
            spill_tail.partition("\n\nCommand output:\n")[2]
            if "\n\nCommand output:\n" in spill_tail
            else spill_tail
        )
        spill_h_body = (
            spill_head.partition("\n\nCommand output:\n")[2]
            if "\n\nCommand output:\n" in spill_head
            else spill_head
        )
        head_probe = _ANSI_ESCAPE_RE.sub("", spill_h_body)
        combined = spill_t_body
    else:
        head_probe = _ANSI_ESCAPE_RE.sub("", out_section[:4096])
        combined = out_section
    cache_hit = bool(_TEST_CACHE_HIT_RE.search(head_probe))
    cache_miss = bool(_TEST_CACHE_MISS_RE.search(head_probe))
    return (_compact_test_output_preserving_evidence(combined), exit_code, cache_hit, cache_miss)


def _agy_task_done(content, slot):
    inner = _unwrap_agy_system_message_strict(content)
    if inner is None:
        return None
    stripped = inner.lstrip()
    match = _AGY_AUTH_TASK_DONE_RE.match(stripped)
    if not match:
        return None
    sender_id, task_id = (match.group(1), match.group(2))
    if sender_id != task_id or not task_id.startswith(f"{slot}/task-"):
        return None
    return (task_id, stripped[match.end() :])


def _agy_pl_cwd(payload):
    for key in ("cwd", "workspace_dir", "workspaceDir"):
        val = payload.get(key)
        if val is not None and (not (_is_str(val) and (not val.strip()))):
            return _normalize_host_cwd(val)
    workspaces = payload.get("workspacePaths")
    if workspaces is not None and (not _is_list(workspaces)):
        return (None, True)
    if _is_list(workspaces) and workspaces:
        parsed_ws = [_normalize_host_cwd(w) for w in workspaces]
        valid = [cw for cw, bad in parsed_ws if cw is not None and (not bad)]
        if len(valid) == 1 and all((not bad for _cw, bad in parsed_ws)):
            return (valid[0], False)
        return (None, True)
    return (None, False)


def _agy_cmd_cwd(args, default_cwd, default_bad=False):
    for key in ("Cwd", "cwd", "WorkingDirectory", "working_directory"):
        if key in args:
            raw_val = _unwrap_agy_arg_string(args.get(key))
            if raw_val is None or (_is_str(raw_val) and (not raw_val.strip())):
                return (default_cwd, default_bad)
            return _normalize_host_cwd(raw_val)
    return (default_cwd, default_bad)


def _agy_raw_sid(payload, slot):
    if _has_conflicting_agy_slot_ids(payload):
        return None
    raw_sid = payload.get("session_id")
    raw_cid = payload.get("conversationId")
    raw_session_id = _clean_str(raw_cid or raw_sid)
    if _is_str(raw_sid) and raw_sid.strip():
        canonical_slot = slot_key_for_vendor_id(raw_sid.strip(), sanitize=False)
    elif _is_str(raw_cid) and raw_cid.strip():
        canonical_slot = slot_key_for_vendor_id(raw_cid.strip(), sanitize=True)
    else:
        canonical_slot = ""
    if (
        not raw_session_id
        or not canonical_slot
        or "/" in raw_session_id
        or (raw_session_id in (".", ".."))
        or (raw_session_id != slot and canonical_slot != slot)
    ):
        return None
    return raw_session_id


def collect_agy_commands(
    payload: Mapping[str, Any],
    state: Mapping[str, Any] | None,
    *,
    slot: str,
    home: Path | None = None,
    target_agent_uuid: str = "",
    target_client_session_id: str = "",
    bind_ts: float | None = None,
    refusal_cutoff_ts: float | None = None,
    is_auto_origin: bool = False,
    identity_changed: bool = False,
    ignore_pre_turn_binds: bool = False,
    skip_watermark_only: bool = False,
    read_bound: int = _AGY_TRANSCRIPT_TAIL_BYTES,
    deadline: float | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]] | None:
    raw_session_id = _agy_raw_sid(payload, slot)
    if raw_session_id is None:
        return None
    sub_agy_map = {
        k: u
        for k, u in load_subagent_proof_csid_map(raw_session_id, home=home).items()
        if not target_agent_uuid or u != target_agent_uuid
    }
    if target_client_session_id:
        sub_agy_map.pop(_csid_sha(target_client_session_id), None)
    agy_cwd, agy_cwd_bad = _agy_pl_cwd(payload)
    agy_pre_recs = load_agy_pretool_injections(raw_session_id) if target_client_session_id else []
    transcript_path = ""
    fd = None
    for cand in _agy_transcript_candidates(payload, raw_session_id, require_slot_bound=True):
        opened = _open_regular_transcript_fd(cand, check_write_bits=True)
        if opened is not None:
            transcript_path = cand
            fd = opened
            break
    if fd is None:
        return None
    agy_gap_rows = []
    agy_gap_end = 0
    agy_gap_bad = False
    tail_unterm = False
    agy_cold_spans = []
    prior_agy_cold = []
    dis_skip_off = 0
    agy_ver_blocks = []
    agy_prev_blks = None
    try:
        info = os.fstat(fd)
        previous = dict(state or {})
        prev_raw_sid = _get_str(previous, "raw_session_id")
        if prev_raw_sid and prev_raw_sid != raw_session_id:
            if not identity_changed:
                return None
            previous = {}
        (
            same,
            prev_offset,
            agy_rev_floor,
            prev_cursor_sha,
            agy_ver_blocks,
            agy_prev_blks,
            prev_agy_inc,
            prev_agy_eof,
            dis_skip_off,
            agy_dis_fsize,
            agy_dis_sha,
            agy_cold_spans,
        ) = _init_tx_cursor(
            fd,
            info,
            previous,
            skip_watermark_only=skip_watermark_only,
            cold_flag_key="agy_cold_gap_scan",
            cold_spans_key="agy_cold_spans",
            max_cold_spans=256,
            deadline=deadline,
        )
        win_start = max(0, info.st_size - read_bound)
        data = _read_range(fd, win_start, info.st_size)
        if win_start > 0:
            cut = data.find(b"\n")
            if cut < 0:
                tail_unterm = True
                data = b""
            else:
                data, win_start = (data[cut + 1 :], win_start + cut + 1)
        if not tail_unterm and win_start > prev_offset:
            agy_gap_rows, agy_gap_end, agy_gap_bad = _scan_agy_gap(
                fd, prev_offset, win_start, deadline=deadline
            )
        elif not tail_unterm:
            agy_gap_end = win_start
        if agy_cold_spans and (not tail_unterm):
            prior_agy_cold = _read_cold_sp(fd, agy_cold_spans)
    except OSError:
        return None
    finally:
        try:
            os.close(fd)
        except OSError:
            pass
    (
        reverify_agy,
        completed,
        agy_dirty_shas,
        seen_bound_uuid,
        foreign_tainted,
        scan_incomplete,
        last_target_bind_ts,
        agy_cut_off_ts,
        awaiting_in_delta_bind,
        is_agy_cold,
        init_agy_auto,
        active_on_tgt,
    ) = _load_coll_state(
        previous,
        same=same,
        prev_offset=prev_offset,
        rev_floor=agy_rev_floor,
        identity_changed=identity_changed,
        cold_flag_key="agy_cold_gap_scan",
        target_agent_uuid=target_agent_uuid,
        target_client_session_id=target_client_session_id,
        awaiting_requires_same=False,
    )
    if identity_changed and is_auto_origin and refusal_cutoff_ts is not None:
        agy_cut_off_ts = _adv_auto_cut(agy_cut_off_ts, refusal_cutoff_ts, False)
    agy_edit_ts_m = _load_edit_ts(previous, agy_dirty_shas)
    pending_tasks = (
        {
            str(k): _coerce_command_metadata(v)
            for k, v in previous.get("pending_tasks", {}).items()
            if _is_map(v)
        }
        if same
        and (not reverify_agy)
        and (not identity_changed)
        and _is_map(previous.get("pending_tasks"))
        else {}
    )
    estab_cursor = bool(same and (prev_offset > 0 or agy_rev_floor > 0) and (not is_agy_cold))
    agy_inc_drop = 0
    turn_noid_occ = {}
    cur_noid_tfp = ""
    agy_user_turn_ord = 0
    if estab_cursor and (not reverify_agy):
        raw_saved_uto = previous.get("agy_user_turn_ord", 0)
        if _is_int_no_b(raw_saved_uto) and raw_saved_uto >= 0:
            agy_user_turn_ord = raw_saved_uto
        if not identity_changed:
            raw_saved_nfp = previous.get("turn_noid_fp")
            if _is_str(raw_saved_nfp):
                cur_noid_tfp = raw_saved_nfp
            raw_saved_nocc = previous.get("turn_noid_occ")
            if _is_map(raw_saved_nocc):
                for nk, nv in list(raw_saved_nocc.items())[-64:]:
                    if _is_str(nk) and nk and _is_int_no_b(nv) and (nv > 0):
                        turn_noid_occ[nk] = nv
    agy_cold_saw_boundary = bool(
        same
        and previous.get("agy_cold_gap_scan") is True
        and (previous.get("agy_cold_saw_boundary") is True)
    )
    prior_tx_bind = bool(
        estab_cursor
        and (not reverify_agy)
        and (not identity_changed)
        and (not foreign_tainted)
        and (previous.get("post_in_tx_bind") is True)
    )
    max_bad_offset = win_start - 1 if agy_gap_bad else None

    def _step_int(ent):
        val = ent.get("step_index")
        return val if _is_int_no_b(val) else None

    def _agy_span_turn_fp(b_ent, b_off, b_step):
        return _agy_turn_fp_from_boundary(b_ent, boundary_step=b_step, boundary_offset=b_off)

    def _is_agy_subagent_req(ob_meta):
        if ob_meta.get("subagent_mint") == "1":
            return True
        if not sub_agy_map:
            return False
        req_c = _get_str(ob_meta, "requested_csid")
        return bool(req_c and _csid_sha(req_c) in sub_agy_map)

    def _is_ignored_agy_subagent_bind(ent, ob_meta):
        tool_s = str(ob_meta.get("tool") or "")
        if ob_meta.get("subagent_mint") == "1":
            if ent.get("status") not in ("RUNNING", "ERROR") and (not ent.get("error")):
                sub_m = _extract_valid_agy_binding_response(
                    ent, transcript_path, fallback_csid="", allow_empty_csid=False, tool_hint=tool_s
                )
                if (
                    sub_m is not None
                    and (not sub_m.get("_non_binding"))
                    and (sub_m.get("_positive_mint") is True)
                    and (sub_m.get("_is_new") is not False)
                    and (sub_m.get("_resumed") is not True)
                ):
                    sm_sha = _csid_sha(str(sub_m.get("client_session_id") or ""))
                    sm_u = _get_str(sub_m, "uuid")
                    if (
                        sm_sha
                        and sm_u
                        and (not target_agent_uuid or sm_u != target_agent_uuid)
                        and (
                            not target_client_session_id
                            or sm_sha != _csid_sha(target_client_session_id)
                        )
                        and (not seen_bound_uuid or not seen_bound_uuid.startswith(f"{sm_u}:"))
                    ):
                        sub_agy_map[sm_sha] = sm_u
            return True
        if not sub_agy_map:
            return False
        req_c = _get_str(ob_meta, "requested_csid")
        req_sha_a = _csid_sha(req_c)
        if (
            ent.get("status") not in ("RUNNING", "ERROR")
            and (not ent.get("error"))
            and _extract_onboard_response_from_generic_detailed(
                ent,
                transcript_path,
                fallback_csid="",
                allow_bound_identity=tool_s == "bind_session",
            )[1]
        ):
            return False
        unc_a = _extract_valid_agy_binding_response(
            ent, transcript_path, fallback_csid="", allow_empty_csid=False, tool_hint=tool_s
        )
        return _is_sub_rebind(
            sub_agy_map,
            tool_s=tool_s,
            req_sha=req_sha_a,
            readonly_lookup=ob_meta.get("readonly_lookup") == "1",
            target_agent_uuid=target_agent_uuid,
            target_csid=target_client_session_id,
            cand=unc_a,
            parse_empty_fn=lambda: _extract_valid_agy_binding_response(
                ent, transcript_path, fallback_csid="", allow_empty_csid=True, tool_hint=tool_s
            ),
            allow_empty_uuid_fallback=True,
        )

    def _reset_agy_lists(inv_list=None, *, taint=False, inc=False):
        nonlocal foreign_tainted, scan_incomplete
        if taint:
            foreign_tainted = True
        if inc:
            scan_incomplete = True
        if inv_list is not None:
            inv_list.clear()
        pending_tasks.clear()
        agy_dirty_shas.clear()
        agy_edit_ts_m.clear()

    def _agy_rebind_has_csid_mismatch(ent, *, tool_n, ob_meta, requested_csid, parsed_info):
        req_u_m = _get_str(ob_meta, "requested_uuid")
        fn_m = ob_meta.get("force_new") == "1"
        if (
            not requested_csid
            and (not req_u_m)
            or ent.get("status") in ("RUNNING", "ERROR")
            or ent.get("error")
        ):
            return False

        def _mis(d_i):
            u_i = _get_str(d_i, "uuid")
            c_i = _get_str(d_i, "client_session_id")
            if (
                req_u_m
                and u_i
                and (u_i.lower() != req_u_m.lower())
                and (
                    not (tool_n != "bind_session" and fn_m and (d_i.get("_positive_mint") is True))
                )
            ):
                return True
            if not requested_csid or not c_i or c_i == requested_csid:
                return False
            if tool_n == "bind_session":
                return True
            return d_i.get("_positive_mint") is not True and (
                not _is_proven_identity_csid_canonicalization(
                    u_i,
                    c_i,
                    server_proven=bool(d_i.get("_server_proven_identity")),
                    positive_mint=False,
                )
            )

        unc_r = _extract_valid_agy_binding_response(
            ent, transcript_path, fallback_csid="", allow_empty_csid=False, tool_hint=tool_n
        )
        if unc_r is not None and (not unc_r.get("_non_binding")) and _mis(unc_r):
            return True
        if parsed_info is not None and (not parsed_info.get("_non_binding")) and _mis(parsed_info):
            return True
        return False

    def _apply_agy_onboard_entry(ent, ob_meta, *, ent_start=0, inv_list=None):
        nonlocal \
            foreign_tainted, \
            scan_incomplete, \
            seen_bound_uuid, \
            last_target_bind_ts, \
            agy_cut_off_ts, \
            awaiting_in_delta_bind, \
            active_on_tgt
        is_ro_ob = ob_meta.get("readonly_lookup") == "1"
        is_uuid_ro_ob = ob_meta.get("uuid_only_lookup") == "1"
        if ent.get("status") not in {"RUNNING", "ERROR"} and (not ent.get("error")):
            ob_is_sp, ob_sp_txt = _read_agy_full_spilled_text(
                str(ent.get("content") or ""), transcript_path
            )
            if ob_is_sp and ob_sp_txt is None:
                if not is_uuid_ro_ob and (not _is_agy_subagent_req(ob_meta)):
                    _reset_agy_lists(inv_list, taint=True, inc=True)
                return (None, False)
        if _is_ignored_agy_subagent_bind(ent, ob_meta):
            return (None, False)
        tool_n = str(ob_meta.get("tool") or "")
        is_bs_a = tool_n == "bind_session"
        req_c_a = _get_str(ob_meta, "requested_csid")
        fb_csid = req_c_a if is_bs_a else ""
        resp_info = _extract_valid_agy_binding_response(
            ent, transcript_path, fallback_csid=fb_csid, allow_empty_csid=is_bs_a, tool_hint=tool_n
        )
        if (
            ent.get("status") not in ("RUNNING", "ERROR")
            and (not ent.get("error"))
            and (
                _agy_rebind_has_csid_mismatch(
                    ent,
                    tool_n=tool_n,
                    ob_meta=ob_meta,
                    requested_csid=req_c_a,
                    parsed_info=resp_info,
                )
                or (
                    not is_uuid_ro_ob
                    and resp_info is None
                    and _extract_onboard_response_from_generic_detailed(
                        ent, transcript_path, fallback_csid=fb_csid, allow_bound_identity=is_bs_a
                    )[1]
                )
            )
        ):
            _reset_agy_lists(inv_list, taint=True, inc=True)
            return (None, False)
        if is_ro_ob and (
            not (_resp_binds_uu(resp_info) if is_uuid_ro_ob else _resp_is_new_id(resp_info))
        ):
            return (None, False)
        _ob_st, ob_end_ts = _agy_step_ts_pair(ent, str(ent.get("content") or ""))
        raw_sl_iso = _extract_agy_step_timestamp_iso(ent)

        def _agy_chg(ch, ft, est, wt, wa, ea):
            if ch or est:
                pending_tasks.clear()
            if ch or ft or (est and (wt or wa or (not ea))):
                agy_dirty_shas.clear()
                agy_edit_ts_m.clear()
            if inv_list is not None and (ch or (est and (not wt or not ea))):
                inv_list.clear()

        (
            estab_sl_bind,
            foreign_tainted,
            seen_bound_uuid,
            awaiting_in_delta_bind,
            last_target_bind_ts,
            agy_cut_off_ts,
            active_on_tgt,
            confirmed,
        ) = _apply_bind_evt(
            resp_info,
            tool=ob_meta["tool"],
            evt_ts=ob_end_ts,
            evt_has_subsec="." in raw_sl_iso or "," in raw_sl_iso,
            is_auto_origin=is_auto_origin,
            refusal_cutoff_ts=refusal_cutoff_ts,
            initial_auto_scan=init_agy_auto,
            bind_ts=bind_ts,
            seen_bound_uuid=seen_bound_uuid,
            target_agent_uuid=target_agent_uuid,
            target_client_session_id=target_client_session_id,
            foreign_tainted=foreign_tainted,
            awaiting_in_delta_bind=awaiting_in_delta_bind,
            last_target_bind_ts=last_target_bind_ts,
            auto_cut_ts=agy_cut_off_ts,
            ever_active=active_on_tgt,
            had_prior_seen=bool(
                (seen_bound_uuid or (inv_list is not None and active_on_tgt))
                and (not foreign_tainted)
            ),
            legacy_identity_resume=bool(
                ob_meta.get("legacy_identity_resume") == "1"
                or (is_uuid_ro_ob and resp_info is not None and (resp_info.get("_resumed") is True))
            ),
            on_pre_foreign=lambda: _reset_agy_lists(inv_list),
            on_bind_change=_agy_chg,
        )
        if confirmed and (max_bad_offset is None or ent_start > max_bad_offset):
            scan_incomplete = False
        return (
            resp_info
            if confirmed
            or (
                resp_info is not None
                and (
                    not _pre_auto_cut(
                        ob_end_ts,
                        "." in raw_sl_iso or "," in raw_sl_iso,
                        is_auto_origin=is_auto_origin,
                        refusal_cutoff_ts=refusal_cutoff_ts,
                        last_target_bind_ts=last_target_bind_ts,
                        initial_auto_scan=init_agy_auto,
                    )
                )
            )
            else None,
            estab_sl_bind,
        )

    def _has_binding_ob(ob_dict):
        live_slot_active = bool(
            target_agent_uuid
            and target_client_session_id
            and (not awaiting_in_delta_bind)
            and (not foreign_tainted)
        )
        for m in ob_dict.values():
            if m.get("uuid_only_lookup") == "1" or _is_agy_subagent_req(m):
                continue
            if live_slot_active and m.get("bare_identity") == "1":
                continue
            return True
        return False

    def _check_agy_pre_cutoff_foreign_gov(ent_g, exp_csid_g, obs_inj_g, inv_list=None):
        nonlocal agy_cut_off_ts
        raw_g_iso = _extract_agy_step_timestamp_iso(ent_g)
        g_has_subsec = "." in raw_g_iso or "," in raw_g_iso
        _g_st, g_end_ts = _agy_step_ts_pair(ent_g, str(ent_g.get("content") or ""))
        if not _pre_auto_cut(
            g_end_ts,
            g_has_subsec,
            is_auto_origin=is_auto_origin,
            refusal_cutoff_ts=refusal_cutoff_ts,
            last_target_bind_ts=last_target_bind_ts,
            initial_auto_scan=init_agy_auto,
        ):
            return False
        eff_sent_c = exp_csid_g or obs_inj_g
        foreign_pre_g = bool(
            eff_sent_c and target_client_session_id and (eff_sent_c != target_client_session_id)
        )
        if not foreign_pre_g and target_agent_uuid:
            g_raw_c = str(ent_g.get("content") or "")
            g_sp, g_full_txt = _read_agy_full_spilled_text(g_raw_c, transcript_path)
            foreign_pre_g = _has_for_gov_u(
                g_full_txt if g_sp and g_full_txt is not None else g_raw_c, target_agent_uuid
            )
        if foreign_pre_g:
            _reset_agy_lists(inv_list)
            agy_cut_off_ts = _adv_auto_cut(agy_cut_off_ts, refusal_cutoff_ts, init_agy_auto)
        return True

    def _agy_refusal_predates_target_bind(ent_obj, exp_csid_val):
        raw_r_iso = _extract_agy_step_timestamp_iso(ent_obj)
        r_has_subsec = "." in raw_r_iso or "," in raw_r_iso
        _r_st, r_end_ts = _agy_step_ts_pair(ent_obj, str(ent_obj.get("content") or ""))
        eff_cut = (
            last_target_bind_ts
            if last_target_bind_ts is not None
            else bind_ts
            if bind_ts is not None
            else refusal_cutoff_ts
        )
        if eff_cut is not None and r_end_ts is not None:
            cmp_cut = eff_cut if r_has_subsec else float(math.floor(eff_cut))
            if r_end_ts < cmp_cut:
                return True
        if (
            last_target_bind_ts is None
            and is_auto_origin
            and (not exp_csid_val)
            and (eff_cut is None or r_end_ts is None)
        ):
            return True
        return False

    def _precount_agy_idless_gov_calls(entries_seq, init_tfp):
        rem_map = {}
        if not agy_pre_recs:
            return rem_map
        cur_tfp = init_tfp
        for _ss, _se, s_pre in entries_seq:
            stp_p = s_pre.get("type")
            if stp_p == "USER_INPUT":
                cur_tfp = _agy_span_turn_fp(s_pre, _ss, _step_int(s_pre))
            if estab_cursor and _se <= prev_offset:
                continue
            if stp_p == "PLANNER_RESPONSE":
                rc_pre = s_pre.get("tool_calls")
                if _is_list(rc_pre):
                    for gc_pre in rc_pre:
                        if _is_map(gc_pre) and (
                            not _clean_str(gc_pre.get("id") or gc_pre.get("toolUseId"))
                        ):
                            ig_p, sc_p, ac_p = _agy_governance_call_sent_csid(gc_pre)
                            if ig_p and ac_p and (not sc_p):
                                sf_p = _agy_extract_planner_gov_tool_suffix(gc_pre).casefold()
                                tmap = rem_map.setdefault(cur_tfp, {})
                                tmap[sf_p] = tmap.get(sf_p, 0) + 1
        return rem_map

    def _check_agy_generic_gov_entry(
        ent_g,
        gov_tup,
        obs_inj,
        *,
        resp_info,
        ent_start,
        same_batch_bind,
        has_onboard_meta,
        inv_list=None,
    ):
        nonlocal \
            foreign_tainted, \
            seen_bound_uuid, \
            scan_incomplete, \
            active_on_tgt, \
            last_target_bind_ts
        if gov_tup is not None and _csid_sha(gov_tup[0]) in sub_agy_map:
            gov_tup = None
        if (
            gov_tup is None
            or resp_info is not None
            or ent_g.get("status") in ("RUNNING", "ERROR")
            or ent_g.get("error")
        ):
            return (False, False)
        if _check_agy_pre_cutoff_foreign_gov(ent_g, gov_tup[0], obs_inj, inv_list):
            return (False, False)
        if not target_client_session_id or (
            foreign_tainted and seen_bound_uuid.endswith(_EVICTION_TAINT_TAG)
        ):
            return (False, False)
        dead_objs, spill_bad = _extract_agy_generic_dead_binding_objs(ent_g, transcript_path)
        cleared_unres = False
        allow_untaint = inv_list is not None
        can_recover = (
            not has_onboard_meta
            and (not dead_objs)
            and (not spill_bad)
            and (not awaiting_in_delta_bind)
            and (
                scan_incomplete
                and (not foreign_tainted)
                and (
                    not allow_untaint
                    and (max_bad_offset is None or ent_start > max_bad_offset)
                    or allow_untaint
                )
                or (
                    allow_untaint
                    and (
                        foreign_tainted
                        and (not seen_bound_uuid.endswith(_EVICTION_TAINT_TAG))
                        or unres_ob_off is not None
                    )
                )
            )
        )
        if can_recover:
            exp_c_ok, auto_c_ok, _gc1, _gs1 = gov_tup
            raw_c = str(ent_g.get("content") or "")
            _sp, full_txt = _read_agy_full_spilled_text(raw_c, transcript_path)
            chk_txt = full_txt if _sp and full_txt is not None else raw_c
            in_m_ok = (
                exp_c_ok == target_client_session_id
                if exp_c_ok
                else bool(
                    auto_c_ok
                    and obs_inj
                    and (obs_inj == target_client_session_id)
                    and (not same_batch_bind)
                )
            )
            if _is_pos_tgt_gov(
                chk_txt,
                target_agent_uuid=target_agent_uuid,
                target_csid=target_client_session_id,
                input_matched_target_csid=in_m_ok,
            ):
                cleared_unres = True
                if (
                    allow_untaint
                    and foreign_tainted
                    and (not seen_bound_uuid.endswith(_EVICTION_TAINT_TAG))
                ):
                    foreign_tainted = False
                    seen_bound_uuid = (
                        f"{target_agent_uuid}:{_pair_csid_token(target_client_session_id)}"
                        if target_agent_uuid
                        else seen_bound_uuid
                    )
                    active_on_tgt = True
                    _reset_agy_lists(inv_list)
                    _ag_st, ag_ok_ts = _agy_step_ts_pair(ent_g, raw_c)
                    if ag_ok_ts is not None:
                        last_target_bind_ts = (
                            ag_ok_ts
                            if last_target_bind_ts is None
                            else max(last_target_bind_ts, ag_ok_ts)
                        )
                if (
                    scan_incomplete
                    and (not foreign_tainted)
                    and (max_bad_offset is None or ent_start > max_bad_offset)
                ):
                    scan_incomplete = False
        evicted = False
        if dead_objs:
            exp_c, auto_c, _gc2, _gs2 = gov_tup
            if not _agy_refusal_predates_target_bind(ent_g, exp_c):
                in_m = (
                    exp_c == target_client_session_id
                    if exp_c
                    else bool(
                        auto_c
                        and obs_inj
                        and (obs_inj == target_client_session_id)
                        and (not foreign_tainted)
                        and (not same_batch_bind)
                    )
                )
                if _is_dead_bind(dead_objs, target_client_session_id, in_m):
                    foreign_tainted = True
                    if not seen_bound_uuid.endswith(_EVICTION_TAINT_TAG):
                        seen_bound_uuid = f"{seen_bound_uuid}{_EVICTION_TAINT_TAG}"
                    pending_tasks.clear()
                    agy_dirty_shas.clear()
                    agy_edit_ts_m.clear()
                    evicted = True
        return (cleared_unres, evicted)

    def _extract_agy_planner_gov(raw_c, dst_gov):
        if _is_list(raw_c) and (target_client_session_id or target_agent_uuid):
            for g_i, g_c in enumerate(raw_c):
                if _is_map(g_c):
                    is_g, sent_c, auto_c = _agy_governance_call_sent_csid(g_c)
                    if is_g:
                        dst_gov[str(g_i)] = (
                            sent_c,
                            auto_c,
                            _clean_str(g_c.get("id") or g_c.get("toolUseId")),
                            _agy_extract_planner_gov_tool_suffix(g_c),
                        )

    plan_batch_id = 0
    bind_batch_id = 0

    def _record_agy_generic_edit(g_ent, ed_v, *, fallback_ts=None, post_bind=None):
        if g_ent.get("status") in ("RUNNING", "ERROR") or g_ent.get("error"):
            return
        g_est, g_eet = _agy_step_ts_pair(g_ent, str(g_ent.get("content") or ""))
        eff_ets = g_est if g_est is not None else fallback_ts if fallback_ts is not None else g_eet
        disp_post_bind = (
            bool(
                bind_batch_id > 0
                and plan_batch_id > bind_batch_id
                or (bind_batch_id == 0 and prior_tx_bind and (not foreign_tainted))
            )
            if post_bind is None
            else bool(post_bind)
        )
        if any(
            (
                c_ag is not None
                and (
                    eff_ets is None
                    and (not disp_post_bind)
                    or (eff_ets is not None and eff_ets < c_ag)
                )
                for c_ag in (bind_ts, last_target_bind_ts, agy_cut_off_ts)
            )
        ):
            return
        if isinstance(ed_v, tuple) and ed_v[0] == "shell_cmp":
            _, raw_cm_s, cmp_m, cmp_c = ed_v
            ed_p = _parse_agy_out(g_ent, str(g_ent.get("content") or ""), transcript_path)
            if ed_p is None or not (
                ed_p[1] == "0"
                or bool(_SUMMARY.search(ed_p[0]) or _PYTEST_FAILURE_EVIDENCE.search(ed_p[0]))
            ):
                return
            pre_ed, post_ed = _extract_shell_written_test_tokens(
                raw_cm_s,
                cmp_c,
                partition=True,
                exit_ok=ed_p[1] == "0",
                test_failed_ev=bool(ed_p[1] != "0" or _PYTEST_FAILURE_EVIDENCE.search(ed_p[0])),
            )
            pre_ed = list(pre_ed)
            _consume_matching_dirty_tests(
                pre_ed,
                {**cmp_m, "ambiguous_shell": False},
                cmp_c,
                outcome_emit="test_passed" if ed_p[1] == "0" else "test_failed",
                output=ed_p[0],
            )
            ed_toks = [*pre_ed, *post_ed]
        else:
            ed_kind, ed_toks = ed_v if isinstance(ed_v, tuple) else ("tool", [ed_v])
            if ed_kind == "shell":
                ed_p = _parse_agy_out(g_ent, str(g_ent.get("content") or ""), transcript_path)
                if ed_p is None or ed_p[1] != "0":
                    return
        for et_k in ed_toks:
            _add_dirty_ed(agy_dirty_shas, agy_edit_ts_m, et_k, eff_ets)

    def _match_agy_obs_injected(gov_v, rem_by_turn, tfp, prev_s, plan_s, cur_s, consumed):
        if gov_v is None or not gov_v[1] or gov_v[0] or (not agy_pre_recs):
            return ""
        sf_k = gov_v[3].casefold()
        tmap = rem_by_turn.get(tfp, {})
        rk = tmap.get(sf_k, 1) if not gov_v[2] else 1
        obs = _match_agy_pretool_injected_csid(
            agy_pre_recs,
            call_id=gov_v[2],
            tool=gov_v[3],
            prev_logged_step=prev_s,
            planner_step=plan_s,
            generic_step=cur_s,
            consumed_indices=consumed,
            turn_fp=tfp,
            remaining_idless_for_tool=rk,
        )
        if not gov_v[2] and sf_k in tmap:
            tmap[sf_k] = max(0, rk - 1)
        return obs

    def _try_consume_agy_dirty_tests(cm, out_s, ec_s, hit_b, miss_v, eff_c=None, st_ts=None):
        pr = classify_test_command(
            command=cm,
            output=out_s,
            exit_code=ec_s,
            slot="",
            home=None,
            cache_hit=hit_b,
            cache_miss=miss_v,
            apply_ledger=False,
        )
        if pr.get("emit") in ("test_passed", "test_failed"):
            return _consume_matching_dirty_tests(
                agy_dirty_shas,
                cm,
                eff_c or (agy_cwd if not agy_cwd_bad else None),
                outcome_emit=str(pr.get("emit")),
                output=out_s,
                cmd_start_ts=st_ts,
                edit_ts_map=agy_edit_ts_m,
            )
        return False

    def _agy_tool_edit_tokens(call_d):
        nm_c = _get_str(call_d, "name")
        ar_c = call_d.get("args") if _is_map(call_d.get("args")) else {}
        if nm_c in _AGY_TEST_EDIT_TOOLS:
            rp = _unwrap_agy_arg_string(
                ar_c.get("Path")
                or ar_c.get("TargetFile")
                or ar_c.get("file_path")
                or ar_c.get("path")
            )
            tk = _edited_test_token(rp, agy_cwd if not agy_cwd_bad else None)
            return ("tool", [tk]) if tk else None
        if nm_c == "run_command":
            cm_v = _unwrap_agy_arg_string(ar_c.get("CommandLine"))
            if _is_str(cm_v):
                rc_c, rc_b = _agy_cmd_cwd(ar_c, agy_cwd, agy_cwd_bad)
                if _TEST_PREFILTER.search(cm_v[:MAX_HEREDOC_INPUT_CHARS]):
                    em_c = extract_command_metadata(
                        cm_v, cwd=rc_c, cwd_unknown=rc_b, require_cwd_for_scope=True
                    )
                    if em_c["has_test_cmd"] and (not em_c["wrote_test"]):
                        return None
                    if em_c["has_test_cmd"]:
                        pr_s, po_s = _extract_shell_written_test_tokens(
                            cm_v, rc_c if not rc_b else None, partition=True
                        )
                        return (
                            ("shell_cmp", cm_v, em_c, rc_c if not rc_b else None)
                            if pr_s or po_s
                            else None
                        )
                    st = _extract_shell_written_test_tokens(cm_v, rc_c if not rc_b else None)
                    return ("shell", st) if st else None
                st = _extract_shell_written_test_tokens(cm_v, rc_c if not rc_b else None)
                return ("shell", st) if st else None
        return None

    def _scan_agy_binding_slice(slice_entries, *, init_state=None, stop_when_empty=False):
        nonlocal foreign_tainted, seen_bound_uuid, scan_incomplete
        if init_state is not None:
            p_ob, g_idx, p_step, exp_stepless = (
                dict(init_state[0]),
                init_state[1],
                init_state[2],
                init_state[3],
            )
        else:
            p_ob = {}
            g_idx = 0
            p_step = None
            exp_stepless = False
        p_gov = {}
        p_edit = {}
        init_sl_tfp = (
            _agy_span_turn_fp(None, 0, None) if slice_entries and slice_entries[0][0] == 0 else ""
        )
        sl_rem_by_turn = _precount_agy_idless_gov_calls(slice_entries, init_sl_tfp)
        sl_consumed_pretool = set()
        sl_last_logged_step = None
        sl_batch_prev_step = None
        sl_batch_planner_step = None
        sl_batch_id = 0
        sl_target_batch_id = 0
        sl_turn_fp = init_sl_tfp
        sl_cid_to_idx: dict[str, str] = {}
        sl_dup_cids: set[str] = set()
        sl_consumed_slots: set[str] = set()
        sl_saw_explicit_cid = False
        sl_saw_idless_gen = False
        for s_start, s_end, s_ent in slice_entries:
            if stop_when_empty and (not p_ob) and (not p_gov) and (not p_edit):
                break
            c_step = _step_int(s_ent)
            if s_ent.get("type") == "USER_INPUT":
                sl_turn_fp = _agy_span_turn_fp(s_ent, s_start, c_step)
            prev_sl_logged = sl_last_logged_step
            if c_step is not None:
                sl_last_logged_step = c_step
            if estab_cursor and s_end <= prev_offset:
                continue

            def _clear_agy_slice_batch(*, reset_seq=False):
                nonlocal \
                    foreign_tainted, \
                    sl_target_batch_id, \
                    p_ob, \
                    p_gov, \
                    p_edit, \
                    g_idx, \
                    p_step, \
                    exp_stepless
                if _has_binding_ob(p_ob):
                    foreign_tainted = True
                    sl_target_batch_id = 0
                    pending_tasks.clear()
                p_ob = {}
                p_gov = {}
                p_edit = {}
                if reset_seq:
                    g_idx = 0
                    p_step = None
                    exp_stepless = False
                    sl_cid_to_idx.clear()
                    sl_dup_cids.clear()
                    sl_consumed_slots.clear()
                    sl_saw_explicit_cid = False
                    sl_saw_idless_gen = False

            s_type = s_ent.get("type")
            if s_type == "PLANNER_RESPONSE":
                sl_batch_id += 1
                sl_batch_prev_step = prev_sl_logged
                sl_batch_planner_step = c_step
                _clear_agy_slice_batch(reset_seq=True)
                sl_cid_to_idx = {}
                sl_dup_cids = set()
                sl_consumed_slots = set()
                if stop_when_empty:
                    break
                ob_map = _agy_driver_onboard_call_meta(s_ent, include_subagents=True)
                for ob_i, ob_m in ob_map.items():
                    p_ob[str(ob_i)] = ob_m
                raw_c = s_ent.get("tool_calls")
                if _is_list(raw_c):
                    for rc_i, rc_obj in enumerate(raw_c):
                        if _is_map(rc_obj):
                            rc_cid = _clean_str(rc_obj.get("id") or rc_obj.get("toolUseId"))
                            if rc_cid:
                                if rc_cid in sl_cid_to_idx:
                                    sl_dup_cids.add(rc_cid)
                                else:
                                    sl_cid_to_idx[rc_cid] = str(rc_i)
                _extract_agy_planner_gov(raw_c, p_gov)
                if _is_list(raw_c) and (not skip_watermark_only) and (s_start >= dis_skip_off):
                    for g_i, g_c in enumerate(raw_c):
                        if _is_map(g_c):
                            ed_pair = _agy_tool_edit_tokens(g_c)
                            if ed_pair is not None:
                                p_edit[str(g_i)] = ed_pair
                if p_ob or p_gov or p_edit:
                    if c_step is not None:
                        p_step = c_step
                    elif _is_list(raw_c) and len(raw_c) == 1:
                        exp_stepless = True
                    else:
                        _clear_agy_slice_batch()
                continue
            if (p_ob or p_gov or p_edit or (p_step is not None) or exp_stepless) and s_type in (
                "GENERIC",
                "SYSTEM_MESSAGE",
            ):
                if exp_stepless:
                    exp_stepless = False
                    if s_type != "GENERIC" or c_step is not None:
                        _clear_agy_slice_batch()
                elif p_step is None or c_step != p_step + 1:
                    _clear_agy_slice_batch()
                    p_step = None
                else:
                    p_step = c_step
            if s_type == "GENERIC":
                sl_gen_cid = _clean_str(
                    s_ent.get("tool_call_id")
                    or s_ent.get("toolCallId")
                    or s_ent.get("tool_use_id")
                    or s_ent.get("toolUseId")
                    or s_ent.get("call_id")
                )
                sl_key = str(g_idx)
                if sl_gen_cid:
                    if sl_saw_idless_gen or sl_gen_cid in sl_dup_cids:
                        _clear_agy_slice_batch(reset_seq=True)
                        sl_key = ""
                    elif sl_gen_cid in sl_cid_to_idx:
                        cand_sl_k = sl_cid_to_idx[sl_gen_cid]
                        if cand_sl_k in sl_consumed_slots:
                            _clear_agy_slice_batch(reset_seq=True)
                            sl_key = ""
                        else:
                            sl_key = cand_sl_k
                            sl_consumed_slots.add(sl_key)
                            sl_saw_explicit_cid = True
                    elif p_ob or p_gov or p_edit or sl_cid_to_idx:
                        _clear_agy_slice_batch(reset_seq=True)
                        sl_key = ""
                elif sl_saw_explicit_cid or sl_key in sl_consumed_slots:
                    _clear_agy_slice_batch(reset_seq=True)
                    sl_key = ""
                elif p_ob or p_gov or p_edit or sl_cid_to_idx:
                    sl_consumed_slots.add(sl_key)
                    sl_saw_idless_gen = True
                ob_m = p_ob.pop(sl_key, None) if sl_key else None
                gov_m = p_gov.pop(sl_key, None) if sl_key else None
                ed_m = p_edit.pop(sl_key, None) if sl_key else None
                g_idx += 1
                if (
                    ed_m is not None
                    and (not skip_watermark_only)
                    and (s_start >= dis_skip_off)
                    and (not foreign_tainted)
                    and (not awaiting_in_delta_bind)
                ):
                    _record_agy_generic_edit(
                        s_ent,
                        ed_m,
                        post_bind=bool(
                            sl_target_batch_id > 0
                            and sl_batch_id > sl_target_batch_id
                            or (sl_target_batch_id == 0 and prior_tx_bind and (not foreign_tainted))
                        ),
                    )
                obs_inj_sl = _match_agy_obs_injected(
                    gov_m,
                    sl_rem_by_turn,
                    sl_turn_fp,
                    sl_batch_prev_step,
                    sl_batch_planner_step,
                    c_step,
                    sl_consumed_pretool,
                )
                sl_resp_info = None
                if ob_m is not None:
                    if s_ent.get("status") == "RUNNING":
                        if ob_m.get("uuid_only_lookup") != "1" and (not _is_agy_subagent_req(ob_m)):
                            foreign_tainted = True
                            sl_target_batch_id = 0
                            pending_tasks.clear()
                    else:
                        sl_resp_info, sl_conf = _apply_agy_onboard_entry(
                            s_ent, ob_m, ent_start=s_start
                        )
                        if foreign_tainted:
                            sl_target_batch_id = 0
                        elif sl_conf:
                            sl_target_batch_id = sl_batch_id
                _sl_clr, sl_evicted = _check_agy_generic_gov_entry(
                    s_ent,
                    gov_m,
                    obs_inj_sl,
                    resp_info=sl_resp_info,
                    ent_start=s_start,
                    same_batch_bind=bool(
                        sl_target_batch_id > 0 and sl_batch_id == sl_target_batch_id
                    ),
                    has_onboard_meta=ob_m is not None,
                )
                if sl_evicted:
                    sl_target_batch_id = 0
                continue
            if s_type != "SYSTEM_MESSAGE":
                _clear_agy_slice_batch(reset_seq=True)
        return (p_ob if _has_binding_ob(p_ob) else {}, g_idx, p_step, exp_stepless)

    def _agy_state(off, *, cold_gap=False, awaiting_delta=False, trim=False, **extra):
        st_dict = _build_st_base(
            info=info,
            off=off,
            dis_skip=dis_skip_off,
            cold_key="agy_cold_gap_scan",
            cold_gap=cold_gap,
            completed=completed,
            trim=trim,
            awaiting_delta=awaiting_delta,
            last_bind_ts=last_target_bind_ts,
            auto_cut_ts=agy_cut_off_ts,
            seen_uuid=seen_bound_uuid,
            foreign_tainted=foreign_tainted,
            scan_inc=scan_incomplete,
            extra={"pending_tasks": pending_tasks, "raw_session_id": raw_session_id, **extra},
        )
        cur_off = _fin_dis_cursor(
            st_dict,
            is_cgs=bool(st_dict.get("agy_cold_gap_scan") is True),
            skip_wm=skip_watermark_only,
            prev_pend_eof=prev_agy_eof,
            prev_inc=prev_agy_inc,
            dis_skip_until=dis_skip_off,
            fsize=info.st_size,
            dis_fsize=agy_dis_fsize,
            dis_sha=agy_dis_sha,
            previous=previous,
            dirty_shas=agy_dirty_shas,
            rev_floor=agy_rev_floor,
            dirty_ts=agy_edit_ts_m,
        )
        st_dict.setdefault(
            "post_in_tx_bind", bool(prior_tx_bind and (not st_dict.get("foreign_tainted")))
        )
        st_dict.setdefault("turn_noid_occ", dict(list(turn_noid_occ.items())[-64:]))
        st_dict.setdefault("turn_noid_fp", cur_noid_tfp)
        st_dict.setdefault("agy_user_turn_ord", agy_user_turn_ord)
        _fin_cursor_sha(
            st_dict,
            cur_off=cur_off,
            same=same,
            prev_off=prev_offset,
            prev_sha=prev_cursor_sha,
            prev_valid_blocks=agy_prev_blks,
            verified_full_blocks=agy_ver_blocks,
            compute_fn=lambda c_off, kn: _file_prefix_tail_blocks(
                transcript_path, c_off, known_full_blocks=kn, deadline=deadline, allow_partial=True
            ),
        )
        return st_dict

    if tail_unterm:
        return (
            [],
            _agy_state(
                prev_offset,
                cold_gap=bool(same and previous.get("agy_cold_gap_scan") is True),
                awaiting_delta=awaiting_in_delta_bind,
                agy_cold_saw_boundary=agy_cold_saw_boundary,
                agy_cold_spans=agy_cold_spans,
            ),
        )
    if prior_agy_cold:
        agy_gap_rows = prior_agy_cold + agy_gap_rows
    if agy_gap_bad:
        scan_incomplete = True
        pending_tasks.clear()
        agy_cold_spans = []
    partial_agy_gap = bool(win_start > prev_offset and agy_gap_end < win_start)
    if partial_agy_gap and is_agy_cold:
        cold_entries = list(agy_gap_rows)
        cold_next_offset = agy_gap_end
        last_pl_idx = None
        for idx_c in range(len(cold_entries) - 1, -1, -1):
            et_c = cold_entries[idx_c][2].get("type")
            if et_c == "PLANNER_RESPONSE":
                last_pl_idx = idx_c
                break
            if et_c not in ("GENERIC", "SYSTEM_MESSAGE"):
                break
        if last_pl_idx is not None and cold_entries[last_pl_idx][0] > prev_offset:
            pl_calls = cold_entries[last_pl_idx][2].get("tool_calls")
            need_gen = len(pl_calls) if _is_list(pl_calls) else 0
            got_gen = sum(
                (
                    1
                    for _, _, e_sub in cold_entries[last_pl_idx + 1 :]
                    if e_sub.get("type") == "GENERIC"
                )
            )
            if need_gen > got_gen:
                cold_next_offset = cold_entries[last_pl_idx][0]
                cold_entries = cold_entries[:last_pl_idx]
        part_b_idx = None
        for p_i, (_ps, _pe, p_ent) in enumerate(cold_entries):
            pt = p_ent.get("type")
            if pt == "USER_INPUT" or (pt == "SYSTEM_MESSAGE" and _is_agy_stop_hook_block(p_ent)):
                part_b_idx = p_i
        if part_b_idx is not None:
            if not ignore_pre_turn_binds:
                pre_b_ob, _pb1, _pb2, _pb3 = _scan_agy_binding_slice(cold_entries[: part_b_idx + 1])
                if pre_b_ob:
                    foreign_tainted = True
                    pending_tasks.clear()
            agy_cold_saw_boundary = True
            kept_post_b = cold_entries[part_b_idx + 1 :]
        else:
            kept_post_b = cold_entries

        def _trim_agy_cold_prefix(seq, raw_cut):
            nonlocal foreign_tainted
            cut_p = raw_cut
            while cut_p < len(seq) and seq[cut_p][2].get("type") in ("GENERIC", "SYSTEM_MESSAGE"):
                cut_p += 1
            if (
                cut_p > 0
                and (not ignore_pre_turn_binds)
                and _scan_agy_binding_slice(seq[:cut_p])[0]
            ):
                foreign_tainted = True
                pending_tasks.clear()
            return seq[cut_p:]

        last_oversized_idx = None
        for ov_i, ov_item in enumerate(kept_post_b):
            if not (
                0 <= ov_item[0] < ov_item[1] <= cold_next_offset
                and ov_item[1] - ov_item[0] <= 1024 * 1024
            ):
                last_oversized_idx = ov_i
        if last_oversized_idx is not None:
            kept_post_b = _trim_agy_cold_prefix(kept_post_b, last_oversized_idx + 1)
        valid_post_b = [
            item
            for item in kept_post_b
            if 0 <= item[0] < item[1] <= cold_next_offset and item[1] - item[0] <= 1024 * 1024
        ]
        if len(valid_post_b) > 256:
            valid_post_b = _trim_agy_cold_prefix(valid_post_b, len(valid_post_b) - 256)
        next_cold_spans = [[s_k, e_k] for s_k, e_k, _ in valid_post_b]
        return (
            [],
            _agy_state(
                cold_next_offset,
                cold_gap=True,
                awaiting_delta=awaiting_in_delta_bind,
                agy_cold_saw_boundary=agy_cold_saw_boundary,
                agy_cold_spans=next_cold_spans,
            ),
        )
    prev_def_keys = (
        {str(x) for x in previous.get("deferred_call_keys", ()) if _is_str(x) and x}
        if _is_map(previous) and _is_list(previous.get("deferred_call_keys"))
        else set()
    )
    pre_blk_Ranges = []
    if partial_agy_gap and estab_cursor:
        end = agy_gap_end
        cur_p_s = 0
        cur_p_e = -1
        for ps_i, pe_i, pe_ent in agy_gap_rows:
            pt_i = pe_ent.get("type")
            if pt_i == "USER_INPUT":
                if cur_p_e > cur_p_s:
                    pre_blk_Ranges.append((cur_p_s, cur_p_e))
                cur_p_s = ps_i
                cur_p_e = -1
            elif pt_i == "SYSTEM_MESSAGE" and _is_agy_stop_hook_block(pe_ent):
                cur_p_e = pe_i
        if cur_p_e > cur_p_s:
            pre_blk_Ranges.append((cur_p_s, cur_p_e))
        span_entries = [
            item
            for item in agy_gap_rows
            if item[1] > prev_offset
            and (not (item[2].get("type") == "SYSTEM_MESSAGE" and _is_agy_stop_hook_block(item[2])))
        ]
    else:
        if data:
            last_nl = data.rfind(b"\n")
            if last_nl < 0 and (not agy_gap_rows) and (not is_agy_cold):
                return (
                    [],
                    _agy_state(
                        prev_offset if same else win_start, awaiting_delta=awaiting_in_delta_bind
                    ),
                )
            if last_nl < 0:
                end = win_start
                complete_bytes = b""
            else:
                end = win_start + last_nl + 1
                complete_bytes = data[: last_nl + 1]
        else:
            end = win_start
            complete_bytes = b""
        if estab_cursor and prev_offset >= end:
            return ([], _agy_state(prev_offset, awaiting_delta=awaiting_in_delta_bind))
        raw_lines = complete_bytes.split(b"\n")[:-1] if complete_bytes else []
        pos_cursor = win_start
        all_span_rows = []
        for rline in raw_lines:
            line_start = pos_cursor
            pos_cursor += len(rline) + 1
            if not rline.strip():
                continue
            try:
                ent = json.loads(rline)
            except (ValueError, RecursionError):
                if not estab_cursor or pos_cursor > prev_offset:
                    max_bad_offset = (
                        line_start if max_bad_offset is None else max(max_bad_offset, line_start)
                    )
                continue
            if _is_dict(ent):
                all_span_rows.append((line_start, pos_cursor, ent))
            elif not estab_cursor or pos_cursor > prev_offset:
                max_bad_offset = (
                    line_start if max_bad_offset is None else max(max_bad_offset, line_start)
                )
        if max_bad_offset is not None:
            scan_incomplete = True
            pending_tasks.clear()
        contiguous_gap_suffix = []
        if agy_gap_rows and all_span_rows and (max_bad_offset is None):
            next_tail_step = _step_int(all_span_rows[0][2])
            if next_tail_step is not None:
                rev_contig = []
                expected_prev = next_tail_step - 1
                for g_item in reversed(agy_gap_rows):
                    g_step = _step_int(g_item[2])
                    if g_step is not None and g_step == expected_prev:
                        rev_contig.append(g_item)
                        expected_prev -= 1
                    else:
                        break
                if rev_contig:
                    rev_contig.reverse()
                    contiguous_gap_suffix = rev_contig
        combined_tail = contiguous_gap_suffix + list(all_span_rows)
        slice_lines = [
            json.dumps(item[2], separators=(",", ":")).encode("utf-8")
            for item in contiguous_gap_suffix
        ] + raw_lines
        slice_trunc_start = (
            contiguous_gap_suffix[0][0] > 0 if contiguous_gap_suffix else win_start > 0
        )
        turn_entries, found_start, _boundary_step, reached_bof, corrupt_or_gapped = (
            _agy_current_turn_slice_detailed(slice_lines, truncated_at_start=slice_trunc_start)
        )
        if turn_entries:
            turn_start_pos = max(0, len(combined_tail) - len(turn_entries))
            span_entries = list(combined_tail[turn_start_pos:])
        else:
            turn_start_pos = len(combined_tail)
            span_entries = []
        last_block_pos = None
        for idx, (_as, _ae, ent) in enumerate(span_entries):
            if ent.get("type") == "SYSTEM_MESSAGE" and _is_agy_stop_hook_block(ent):
                last_block_pos = idx
        last_gap_b_idx = None
        for g_i, (_gs, _ge, g_ent) in enumerate(agy_gap_rows):
            gt = g_ent.get("type")
            if gt == "USER_INPUT" or (gt == "SYSTEM_MESSAGE" and _is_agy_stop_hook_block(g_ent)):
                last_gap_b_idx = g_i
        reached_bof_via_gap = bool(
            (prev_offset == 0 or (is_agy_cold and (not agy_cold_saw_boundary)))
            and agy_gap_end >= win_start
        )
        can_recover_large_turn = bool(
            not corrupt_or_gapped
            and (not agy_gap_bad)
            and (agy_gap_end >= win_start)
            and (
                estab_cursor
                or last_gap_b_idx is not None
                or agy_cold_saw_boundary
                or reached_bof_via_gap
            )
        )
        if (corrupt_or_gapped or not (found_start or reached_bof)) and last_block_pos is None:
            if can_recover_large_turn:
                if estab_cursor:
                    span_entries = [
                        item
                        for item in agy_gap_rows
                        if item[1] > prev_offset
                        and (
                            not (
                                item[2].get("type") == "SYSTEM_MESSAGE"
                                and _is_agy_stop_hook_block(item[2])
                            )
                        )
                    ] + list(all_span_rows)
                elif last_gap_b_idx is not None:
                    span_entries = list(agy_gap_rows[last_gap_b_idx + 1 :]) + list(all_span_rows)
                else:
                    span_entries = list(agy_gap_rows) + list(all_span_rows)
            else:
                if not ignore_pre_turn_binds:
                    unrec_slice = [
                        it
                        for it in list(agy_gap_rows) + list(all_span_rows)
                        if not estab_cursor or it[1] > prev_offset
                    ]
                    unrec_ob, _ugi, _ups, _ues = _scan_agy_binding_slice(unrec_slice)
                    if unrec_ob:
                        foreign_tainted = True
                        pending_tasks.clear()
                if corrupt_or_gapped:
                    pending_tasks.clear()
                if estab_cursor:
                    return ([], _agy_state(end))
                return None
        elif last_block_pos is not None:
            if not estab_cursor and ignore_pre_turn_binds and last_block_pos > 0:
                in_turn_pre_blk_ob, _ip1, _ip2, _ip3 = _scan_agy_binding_slice(
                    list(span_entries[:last_block_pos])
                )
                if in_turn_pre_blk_ob:
                    foreign_tainted = True
                    pending_tasks.clear()
            span_entries = span_entries[last_block_pos + 1 :]
        elif found_start and (not corrupt_or_gapped):
            wakeup_sys = []
            k = turn_start_pos - 1
            while k >= 0 and combined_tail[k][2].get("type") == "SYSTEM_MESSAGE":
                if _is_agy_stop_hook_block(combined_tail[k][2]):
                    break
                wakeup_sys.append(combined_tail[k])
                k -= 1
            if wakeup_sys:
                wakeup_sys.reverse()
                span_entries = wakeup_sys + span_entries
        if estab_cursor or can_recover_large_turn:
            combined_for_carry = (
                list(agy_gap_rows) + list(all_span_rows)
                if (not estab_cursor or win_start > prev_offset)
                else list(all_span_rows)
            )
            cur_t_s = 0
            cur_blk_e = -1
            for cs_i, ce_i, ce_ent in combined_for_carry:
                ct_i = ce_ent.get("type")
                if ct_i == "USER_INPUT":
                    if cur_blk_e > cur_t_s:
                        pre_blk_Ranges.append((cur_t_s, cur_blk_e))
                    cur_t_s = cs_i
                    cur_blk_e = -1
                elif ct_i == "SYSTEM_MESSAGE" and _is_agy_stop_hook_block(ce_ent):
                    cur_blk_e = ce_i
            if cur_blk_e > cur_t_s:
                pre_blk_Ranges.append((cur_t_s, cur_blk_e))
            if estab_cursor and (
                not (
                    not (found_start or reached_bof)
                    and last_block_pos is None
                    and can_recover_large_turn
                )
            ):
                first_cur_start = span_entries[0][0] if span_entries else end
                carryover = [
                    item
                    for item in combined_for_carry
                    if item[1] > prev_offset
                    and item[0] < first_cur_start
                    and (
                        not (
                            item[2].get("type") == "SYSTEM_MESSAGE"
                            and _is_agy_stop_hook_block(item[2])
                        )
                    )
                ]
                if carryover:
                    span_entries = carryover + span_entries
        first_slice_start = span_entries[0][0] if span_entries else end
        combined_pre_candidates = (
            list(agy_gap_rows) + list(all_span_rows)
            if win_start > prev_offset or bool(prior_agy_cold)
            else list(all_span_rows)
        )
        pre_slice_unread = [
            item
            for item in combined_pre_candidates
            if item[0] < first_slice_start and (not estab_cursor or item[1] > prev_offset)
        ]
        if pre_slice_unread and (not ignore_pre_turn_binds):
            leftover_pre_ob, _lgi, _lps, _les = _scan_agy_binding_slice(list(pre_slice_unread))
            if leftover_pre_ob:
                foreign_tainted = True
                pending_tasks.clear()
    seen = set(completed)
    invocations = []
    pending_batch = {}
    pending_edit_batch = {}
    pend_ob_batch = {}
    pending_gov_batch = {}
    effective_agy_floor = max(prev_offset, agy_rev_floor) if estab_cursor else 0
    init_cursor_floor = (
        effective_agy_floor if estab_cursor else span_entries[0][0] if span_entries else win_start
    )
    batch_planner_start = init_cursor_floor

    def _agy_pre_state(post_tx):
        return {
            "awaiting_in_delta_bind": awaiting_in_delta_bind,
            "last_target_bind_ts": last_target_bind_ts,
            "seen_bound_uuid": seen_bound_uuid,
            "foreign_tainted": foreign_tainted,
            "scan_incomplete": scan_incomplete,
            "turn_noid_occ": dict(turn_noid_occ),
            "turn_noid_fp": cur_noid_tfp,
            "agy_user_turn_ord": agy_user_turn_ord,
            "post_in_tx_bind": post_tx,
            "dirty_test_shas": list(agy_dirty_shas[-64:]),
            "dirty_edit_ts": {
                k: list(agy_edit_ts_m[k]) for k in agy_dirty_shas[-64:] if k in agy_edit_ts_m
            },
        }

    batch_pre_state = _agy_pre_state(prior_tx_bind)
    generic_idx = 0
    plan_batch_id = 0
    bind_batch_id = 0
    unres_ob_off = None
    batch_est_bind = False
    batch_planner_created_ts = None
    init_main_turn_fp = ""
    all_known_spans = (
        list(agy_gap_rows) + list(all_span_rows)
        if not (partial_agy_gap and estab_cursor)
        else list(agy_gap_rows)
    )
    first_main_off = span_entries[0][0] if span_entries else end
    prior_b_item = None
    prior_user_count = 0
    for cand_sp in all_known_spans:
        if cand_sp[0] >= first_main_off:
            break
        if cand_sp[2].get("type") == "USER_INPUT":
            prior_b_item = cand_sp
            prior_user_count += 1
    if not estab_cursor or reverify_agy:
        agy_user_turn_ord = prior_user_count
        batch_pre_state["agy_user_turn_ord"] = agy_user_turn_ord
    if prior_b_item is not None:
        init_main_turn_fp = _agy_span_turn_fp(
            prior_b_item[2], prior_b_item[0], _step_int(prior_b_item[2])
        )
    elif first_main_off == 0 or (all_known_spans and all_known_spans[0][0] == 0):
        init_main_turn_fp = _agy_span_turn_fp(None, 0, None)
    main_rem_by_turn = _precount_agy_idless_gov_calls(span_entries, init_main_turn_fp)

    def _agy_user_prompt_hash(u_ent):
        if u_ent is None:
            return "none"
        stripped_u = {
            k: u_ent[k]
            for k in ("type", "user_input", "content", "query", "text", "items")
            if k in u_ent
        }
        return _sha_hex(json.dumps(stripped_u, sort_keys=True, separators=(",", ":")), 12)

    init_main_prompt_hash = (
        _agy_user_prompt_hash(prior_b_item[2]) if prior_b_item is not None else "none"
    )
    main_turn_fp = init_main_turn_fp
    if estab_cursor and cur_noid_tfp and init_main_turn_fp and (cur_noid_tfp != init_main_turn_fp):
        turn_noid_occ = {}
        cur_noid_tfp = init_main_turn_fp
    elif not cur_noid_tfp:
        cur_noid_tfp = init_main_turn_fp
    main_turn_prompt_hash = init_main_prompt_hash
    main_consumed_pretool = set()
    main_last_logged_step = None
    main_batch_prev_step = None
    main_batch_planner_step = None
    prev_batch_step = None
    expect_stepless_batch = False
    processed_end = init_cursor_floor
    broke_on_dl = False
    rem_agy_cold_spans = []
    agy_rec_err_n = 0
    main_cid_to_idx: dict[str, str] = {}
    main_dup_cids: set[str] = set()
    main_consumed_slots: set[str] = set()
    main_saw_explicit_cid = False
    main_saw_idless_gen = False
    main_batch_inv_start = 0
    main_batch_pend_snap: dict[str, dict] = {}

    def _in_agy_pre_blocked(off_val):
        return any((bs <= off_val < be for bs, be in pre_blk_Ranges))

    def _clear_agy_main_batch(*, taint_on_ob=True, check_cursor=False, cur_end=0, rollback_batch=False):
        nonlocal \
            foreign_tainted, \
            bind_batch_id, \
            pending_batch, \
            pending_edit_batch, \
            pend_ob_batch, \
            pending_gov_batch, \
            main_saw_explicit_cid, \
            main_saw_idless_gen
        if (
            taint_on_ob
            and _has_binding_ob(pend_ob_batch)
            and (not check_cursor or not estab_cursor or cur_end > prev_offset)
        ):
            foreign_tainted = True
            bind_batch_id = 0
            invocations.clear()
            pending_tasks.clear()
        elif rollback_batch:
            del invocations[main_batch_inv_start:]
            pending_tasks.clear()
            pending_tasks.update(main_batch_pend_snap)
        pending_batch = {}
        pending_edit_batch = {}
        pend_ob_batch = {}
        pending_gov_batch = {}
        main_cid_to_idx.clear()
        main_dup_cids.clear()
        main_consumed_slots.clear()
        main_saw_explicit_cid = False
        main_saw_idless_gen = False

    def _advance_agy_end(cur_end, *, check_ob_fn=False):
        nonlocal processed_end
        ob_empty = not _has_binding_ob(pend_ob_batch) if check_ob_fn else not pend_ob_batch
        if (
            not pending_batch
            and (not pending_edit_batch)
            and ob_empty
            and (not pending_gov_batch)
            and (cur_end > processed_end)
        ):
            processed_end = cur_end

    for dec_idx, (abs_start, abs_end, entry) in enumerate(span_entries):
        if deadline is not None and time.monotonic() >= deadline:
            broke_on_dl = True
            if is_agy_cold:
                rem_agy_cold_spans = [
                    [s_r, e_r] for s_r, e_r, _ in span_entries[dec_idx:] if e_r <= prev_offset
                ]
            break
        step_type = entry.get("type")
        curr_step = _step_int(entry)
        if step_type == "USER_INPUT":
            if unres_ob_off is not None:
                unres_ob_off = None
                pending_tasks.clear()
            if not estab_cursor or reverify_agy or abs_end > effective_agy_floor:
                agy_user_turn_ord += 1
            main_turn_fp = _agy_span_turn_fp(entry, abs_start, curr_step)
            main_turn_prompt_hash = _agy_user_prompt_hash(entry)
            if not estab_cursor or abs_end > effective_agy_floor or main_turn_fp != cur_noid_tfp:
                turn_noid_occ = {}
                cur_noid_tfp = main_turn_fp
        prev_main_logged = main_last_logged_step
        if curr_step is not None:
            main_last_logged_step = curr_step
        if step_type == "PLANNER_RESPONSE":
            plan_batch_id += 1
            main_batch_prev_step = prev_main_logged
            main_batch_planner_step = curr_step
            _clear_agy_main_batch(check_cursor=True, cur_end=abs_end)
            main_batch_inv_start = len(invocations)
            main_batch_pend_snap = dict(pending_tasks)
            batch_est_bind = False
            batch_planner_created_ts = _parse_entry_timestamp(
                entry.get("created_at") or entry.get("timestamp")
            )
            generic_idx = 0
            prev_batch_step = None
            expect_stepless_batch = False
            main_cid_to_idx = {}
            main_dup_cids = set()
            main_consumed_slots = set()
            if estab_cursor and abs_end <= prev_offset:
                continue
            batch_planner_start = abs_start
            batch_pre_state = _agy_pre_state(
                bool((bind_batch_id > 0 or prior_tx_bind) and (not foreign_tainted))
            )
            onboard_map = _agy_driver_onboard_call_meta(entry, include_subagents=True)
            for ob_idx, ob_meta in onboard_map.items():
                pend_ob_batch[str(ob_idx)] = ob_meta
            raw_calls = entry.get("tool_calls")
            if _is_list(raw_calls):
                for mc_i, mc_obj in enumerate(raw_calls):
                    if _is_map(mc_obj):
                        mc_cid = _clean_str(mc_obj.get("id") or mc_obj.get("toolUseId"))
                        if mc_cid:
                            if mc_cid in main_cid_to_idx:
                                main_dup_cids.add(mc_cid)
                            else:
                                main_cid_to_idx[mc_cid] = str(mc_i)
            _extract_agy_planner_gov(raw_calls, pending_gov_batch)
            has_tracked_call = bool(pend_ob_batch or pending_gov_batch)
            if _is_list(raw_calls):
                for idx, call in enumerate(raw_calls):
                    if not _is_dict(call):
                        continue
                    c_name_ag = _get_str(call, "name")
                    if c_name_ag in _AGY_TEST_EDIT_TOOLS:
                        ed_t0 = _agy_tool_edit_tokens(call)
                        if ed_t0 is not None:
                            has_tracked_call = True
                            pending_edit_batch[str(idx)] = ed_t0
                        continue
                    if c_name_ag != "run_command":
                        continue
                    args = call.get("args") if _is_map(call.get("args")) else {}
                    cmd_val = _unwrap_agy_arg_string(args.get("CommandLine"))
                    if _is_str(cmd_val) and cmd_val.strip():
                        has_tracked_call = True
                        cmd_cwd, cmd_cwd_bad = _agy_cmd_cwd(args, agy_cwd, agy_cwd_bad)
                        if _TEST_PREFILTER.search(cmd_val[:MAX_HEREDOC_INPUT_CHARS]):
                            try:
                                extracted_meta = extract_command_metadata(
                                    cmd_val,
                                    cwd=cmd_cwd,
                                    cwd_unknown=cmd_cwd_bad,
                                    require_cwd_for_scope=True,
                                )
                                if (
                                    not extracted_meta["has_test_cmd"]
                                    or extracted_meta["wrote_test"]
                                ):
                                    pr_m, po_m = _extract_shell_written_test_tokens(
                                        cmd_val,
                                        cmd_cwd if not cmd_cwd_bad else None,
                                        partition=True,
                                    )
                                    if pr_m or po_m:
                                        pending_edit_batch[str(idx)] = (
                                            (
                                                "shell_cmp",
                                                cmd_val,
                                                extracted_meta,
                                                cmd_cwd if not cmd_cwd_bad else None,
                                            )
                                            if extracted_meta["has_test_cmd"]
                                            else ("shell", [*pr_m, *po_m])
                                        )
                                extracted_meta["_eff_cwd"] = cmd_cwd or ""
                                extracted_meta["_raw_cmd_sig"] = _sha_hex(cmd_val, 16)
                                cmd_call_id = _clean_str(call.get("id") or call.get("toolUseId"))
                                if cmd_call_id:
                                    extracted_meta["_call_id"] = cmd_call_id
                                pending_batch[str(idx)] = extracted_meta
                            except _HelperBudgetTimeout:
                                raise
                            except Exception:
                                agy_rec_err_n += 1
                        else:
                            ed_sh = _agy_tool_edit_tokens(call)
                            if ed_sh is not None:
                                pending_edit_batch[str(idx)] = ed_sh
            if has_tracked_call:
                if curr_step is not None:
                    prev_batch_step = curr_step
                elif _is_list(raw_calls) and len(raw_calls) == 1:
                    expect_stepless_batch = True
                else:
                    _clear_agy_main_batch()
            _advance_agy_end(abs_end, check_ob_fn=True)
            continue
        if (
            pending_batch
            or pending_edit_batch
            or pend_ob_batch
            or pending_gov_batch
            or (prev_batch_step is not None)
            or expect_stepless_batch
        ) and step_type in ("GENERIC", "SYSTEM_MESSAGE"):
            if expect_stepless_batch:
                expect_stepless_batch = False
                if step_type != "GENERIC" or curr_step is not None:
                    _clear_agy_main_batch()
            elif prev_batch_step is None or curr_step != prev_batch_step + 1:
                _clear_agy_main_batch()
                prev_batch_step = None
            else:
                prev_batch_step = curr_step
        if step_type == "GENERIC":
            main_gen_cid = _clean_str(
                entry.get("tool_call_id")
                or entry.get("toolCallId")
                or entry.get("tool_use_id")
                or entry.get("toolUseId")
                or entry.get("call_id")
            )
            slot_key_str = str(generic_idx)
            if main_gen_cid:
                if main_saw_idless_gen or main_gen_cid in main_dup_cids:
                    _clear_agy_main_batch(check_cursor=True, cur_end=abs_end, rollback_batch=True)
                    prev_batch_step = None
                    slot_key_str = ""
                elif main_gen_cid in main_cid_to_idx:
                    cand_main_k = main_cid_to_idx[main_gen_cid]
                    if cand_main_k in main_consumed_slots:
                        _clear_agy_main_batch(check_cursor=True, cur_end=abs_end, rollback_batch=True)
                        prev_batch_step = None
                        slot_key_str = ""
                    else:
                        slot_key_str = cand_main_k
                        main_consumed_slots.add(slot_key_str)
                        main_saw_explicit_cid = True
                elif (
                    pending_batch
                    or pending_edit_batch
                    or pend_ob_batch
                    or pending_gov_batch
                    or main_cid_to_idx
                ):
                    _clear_agy_main_batch(check_cursor=True, cur_end=abs_end, rollback_batch=True)
                    prev_batch_step = None
                    slot_key_str = ""
            elif main_saw_explicit_cid or slot_key_str in main_consumed_slots:
                _clear_agy_main_batch(check_cursor=True, cur_end=abs_end, rollback_batch=True)
                prev_batch_step = None
                slot_key_str = ""
            elif (
                pending_batch
                or pending_edit_batch
                or pend_ob_batch
                or pending_gov_batch
                or main_cid_to_idx
            ):
                main_consumed_slots.add(slot_key_str)
                main_saw_idless_gen = True
            onboard_meta = pend_ob_batch.pop(slot_key_str, None) if slot_key_str else None
            gov_meta = pending_gov_batch.pop(slot_key_str, None) if slot_key_str else None
            edit_tok = pending_edit_batch.pop(slot_key_str, None) if slot_key_str else None
            cmd_meta = pending_batch.pop(slot_key_str, None) if slot_key_str else None
            generic_idx += 1
            if (
                edit_tok
                and (not skip_watermark_only)
                and (abs_start >= dis_skip_off)
                and (not foreign_tainted)
                and (not awaiting_in_delta_bind)
                and (not batch_est_bind)
                and (reverify_agy or abs_end > effective_agy_floor)
            ):
                _record_agy_generic_edit(entry, edit_tok, fallback_ts=batch_planner_created_ts)
            obs_inj_main = _match_agy_obs_injected(
                gov_meta,
                main_rem_by_turn,
                main_turn_fp,
                main_batch_prev_step,
                main_batch_planner_step,
                curr_step,
                main_consumed_pretool,
            )
            if abs_end <= effective_agy_floor and (not reverify_agy):
                continue
            onboard_resp_info = None
            if onboard_meta is not None:
                is_ro_main_ob = onboard_meta.get("readonly_lookup") == "1"
                is_uuid_ro_main_ob = onboard_meta.get("uuid_only_lookup") == "1"
                is_sub_main_ob = _is_agy_subagent_req(onboard_meta)
                if entry.get("status") == "RUNNING":
                    if not is_ro_main_ob and (not is_sub_main_ob):
                        foreign_tainted = True
                        prior_tx_bind = False
                        bind_batch_id = 0
                        invocations.clear()
                        pending_tasks.clear()
                        agy_dirty_shas.clear()
                    elif not is_uuid_ro_main_ob and (not is_sub_main_ob):
                        if unres_ob_off is None:
                            unres_ob_off = batch_planner_start
                        pending_tasks.clear()
                else:
                    onboard_resp_info, establishes_main_bind = _apply_agy_onboard_entry(
                        entry, onboard_meta, ent_start=abs_start, inv_list=invocations
                    )
                    if foreign_tainted:
                        bind_batch_id = 0
                    elif (
                        onboard_resp_info is not None
                        and (not foreign_tainted)
                        and (not awaiting_in_delta_bind)
                    ):
                        unres_ob_off = None
                        if establishes_main_bind:
                            batch_est_bind = True
                            bind_batch_id = plan_batch_id
            main_clr_unres, main_evicted = _check_agy_generic_gov_entry(
                entry,
                gov_meta,
                obs_inj_main,
                resp_info=onboard_resp_info,
                ent_start=abs_start,
                same_batch_bind=bool(bind_batch_id > 0 and plan_batch_id == bind_batch_id),
                has_onboard_meta=onboard_meta is not None,
                inv_list=invocations,
            )
            if main_clr_unres:
                unres_ob_off = None
            if main_evicted:
                bind_batch_id = 0
            if abs_end <= effective_agy_floor or unres_ob_off is not None:
                continue
            if not cmd_meta or entry.get("status") == "ERROR" or entry.get("error"):
                _advance_agy_end(abs_end)
                continue
            content = str(entry.get("content") or "")
            raw_step_start_ts, step_ts = _agy_step_ts_pair(entry, content)
            step_start_ts = (
                raw_step_start_ts if raw_step_start_ts is not None else batch_planner_created_ts
            )
            effective_cutoff = max(
                (c for c in (bind_ts, last_target_bind_ts, agy_cut_off_ts) if c is not None),
                default=None,
            )
            dispatched_after_in_tx_bind = bool(
                (
                    bind_batch_id > 0
                    and plan_batch_id > bind_batch_id
                    or (bind_batch_id == 0 and prior_tx_bind and (not foreign_tainted))
                )
                and (not batch_est_bind)
            )
            start_ts_ok = not batch_est_bind and (
                effective_cutoff is None
                or (step_start_ts is not None and step_start_ts >= effective_cutoff)
                or (
                    dispatched_after_in_tx_bind
                    and step_start_ts is None
                    and (step_ts is None or step_ts >= effective_cutoff)
                )
            )
            eff_bind_cut = (
                bind_ts
                if bind_ts is not None
                else (refusal_cutoff_ts if is_auto_origin else None)
            )
            post_bind_proven = not batch_est_bind and (
                not awaiting_in_delta_bind
                or (
                    eff_bind_cut is not None
                    and step_start_ts is not None
                    and (step_start_ts >= eff_bind_cut)
                )
            )
            bg_match = _AGY_BG_TASK_RE.match(_strip_agy_ts(content))
            if bg_match:
                task_id = bg_match.group(1).rstrip(".,;:)")
                if (
                    skip_watermark_only
                    or batch_planner_start < dis_skip_off
                    or abs_start < dis_skip_off
                ) and task_id.startswith(f"{raw_session_id}/task-"):
                    dis_bg_key = _sha_hex(f"bg:{task_id}")
                    if dis_bg_key not in seen:
                        seen.add(dis_bg_key)
                        completed.append(dis_bg_key)
                elif (
                    not skip_watermark_only
                    and batch_planner_start >= dis_skip_off
                    and (abs_start >= dis_skip_off)
                    and (not foreign_tainted)
                    and (not scan_incomplete)
                    and post_bind_proven
                    and start_ts_ok
                    and task_id.startswith(f"{raw_session_id}/task-")
                ):
                    bg_meta = dict(cmd_meta)
                    if _in_agy_pre_blocked(batch_planner_start) or _in_agy_pre_blocked(abs_start):
                        bg_meta["_pre_blocked"] = True
                    if step_start_ts is not None:
                        bg_meta["launch_ts"] = step_start_ts
                    elif dispatched_after_in_tx_bind and effective_cutoff is not None:
                        bg_meta["launch_ts"] = effective_cutoff
                    _put_bounded_dict(pending_tasks, task_id, bg_meta, MAX_PENDING_TASKS)
                _advance_agy_end(abs_end)
                continue
            if entry.get("status") == "RUNNING":
                _advance_agy_end(abs_end)
                continue
            raw_call_id = cmd_meta.pop("_call_id", None)
            raw_cmd_sig = cmd_meta.pop("_raw_cmd_sig", None)
            cmd_eff_cwd = str(cmd_meta.pop("_eff_cwd", "") or "") or None
            meta_hash = (
                raw_cmd_sig
                if _is_str(raw_cmd_sig) and raw_cmd_sig
                else _sha_hex(json.dumps(cmd_meta, sort_keys=True, separators=(",", ":")), 16)
            )
            content_hash = _sha_hex(content, 16)
            step_ts_sig = (
                f"{entry.get('created_at') or ''}|{_extract_agy_step_timestamp_iso(entry)}"
            )
            rot_anchor = (
                "ts"
                if step_ts_sig != "|"
                else f"s{curr_step}"
                if curr_step is not None
                else f"u{agy_user_turn_ord}"
            )
            has_cid_ag = _is_str(raw_call_id) and bool(raw_call_id)
            occ_key = f"{('id:' + raw_call_id + ':' if has_cid_ag else '')}{main_turn_prompt_hash}:{rot_anchor}:{generic_idx}:{meta_hash}:{content_hash}:{step_ts_sig}"
            occ_n = turn_noid_occ.get(occ_key, 0) + 1
            turn_noid_occ[occ_key] = occ_n
            rot_sig = f"g:{occ_key}:{occ_n}" if has_cid_ag else f"g:noid:{occ_key}:{occ_n}"
            pos_sig = (
                f"g:pos:{info.st_dev}:{info.st_ino}:{abs_start}:{generic_idx}:{raw_call_id}:{meta_hash}:{content_hash}:{step_ts_sig}"
                if has_cid_ag
                else f"g:step:{info.st_dev}:{info.st_ino}:{curr_step}:{generic_idx}:{meta_hash}:{content_hash}:{step_ts_sig}"
                if curr_step is not None
                else f"g:span:{info.st_dev}:{info.st_ino}:{abs_start}:{abs_end}:{generic_idx}:{meta_hash}:{content_hash}:{step_ts_sig}"
            )
            rot_k = _sha_hex(rot_sig)
            pos_k = _sha_hex(pos_sig)
            key, extra_key = (pos_k, rot_k) if estab_cursor else (rot_k, pos_k)

            def _mark_agy_keys():
                for ak_s in (key, extra_key):
                    if ak_s and ak_s not in seen:
                        seen.add(ak_s)
                        completed.append(ak_s)

            is_pre_blk_cmd = (
                _in_agy_pre_blocked(batch_planner_start) or _in_agy_pre_blocked(abs_start)
            ) and not (key in prev_def_keys or (bool(extra_key) and extra_key in prev_def_keys))
            if key in seen or (extra_key and extra_key in seen):
                _mark_agy_keys()
                if (
                    not is_pre_blk_cmd
                    and agy_dirty_shas
                    and (not skip_watermark_only)
                    and (batch_planner_start >= dis_skip_off)
                    and (abs_start >= dis_skip_off)
                    and (not foreign_tainted)
                    and (not scan_incomplete)
                    and post_bind_proven
                    and start_ts_ok
                ):
                    s_ag_p = _parse_agy_out(entry, content, transcript_path)
                    if s_ag_p is not None:
                        _try_consume_agy_dirty_tests(
                            cmd_meta,
                            s_ag_p[0],
                            s_ag_p[1],
                            s_ag_p[2],
                            s_ag_p[3],
                            cmd_eff_cwd,
                            step_start_ts,
                        )
                _advance_agy_end(abs_end)
                continue
            try:
                parsed = _parse_agy_out(entry, content, transcript_path)
            except _HelperBudgetTimeout:
                raise
            except Exception:
                _mark_agy_keys()
                _advance_agy_end(abs_end)
                agy_rec_err_n += 1
                continue
            if parsed is None:
                _advance_agy_end(abs_end)
                continue
            _mark_agy_keys()
            output, exit_code, cache_hit, cache_miss = parsed
            _advance_agy_end(abs_end)
            if (
                is_pre_blk_cmd
                or skip_watermark_only
                or batch_planner_start < dis_skip_off
                or abs_start < dis_skip_off
                or foreign_tainted
                or scan_incomplete
                or (not post_bind_proven)
                or (not start_ts_ok)
            ):
                if (
                    scan_incomplete
                    and (not skip_watermark_only)
                    and (batch_planner_start >= dis_skip_off)
                    and (abs_start >= dis_skip_off)
                    and (not foreign_tainted)
                    and post_bind_proven
                    and start_ts_ok
                    and _is_test_probe(cmd_meta, output, exit_code)
                ):
                    agy_inc_drop += 1
                continue
            if bind_ts is not None and step_start_ts is not None and (step_start_ts >= bind_ts):
                active_on_tgt = True
            agy_pre_snap = {
                **dict(batch_pre_state),
                "dirty_test_shas": list(agy_dirty_shas[-64:]),
                "dirty_edit_ts": {
                    k: list(agy_edit_ts_m[k]) for k in agy_dirty_shas[-64:] if k in agy_edit_ts_m
                },
            }
            if agy_dirty_shas and _try_consume_agy_dirty_tests(
                cmd_meta, output, exit_code, cache_hit, cache_miss, cmd_eff_cwd, step_start_ts
            ):
                cmd_meta = {**cmd_meta, "prior_test_edit": True}
            invocations.append(
                {
                    "command": cmd_meta,
                    "output": output,
                    "exit_code": exit_code,
                    "cache_hit": cache_hit,
                    "cache_miss": cache_miss,
                    "ts": step_ts,
                    "start_ts": step_start_ts,
                    "cursor_start": batch_planner_start,
                    "cursor_end": abs_end,
                    "call_key": key,
                    "extra_call_key": extra_key,
                    "pre_binding_state": agy_pre_snap,
                }
            )
            continue
        if step_type == "SYSTEM_MESSAGE":
            if abs_end <= effective_agy_floor or unres_ob_off is not None:
                continue
            content = str(entry.get("content") or "")
            auth_done = _agy_task_done(content, raw_session_id)
            if auth_done is None:
                _advance_agy_end(abs_end)
                continue
            task_id, body_text = auth_done
            cmd_meta = pending_tasks.pop(task_id, None)
            if not cmd_meta:
                _advance_agy_end(abs_end)
                continue
            key = _sha_hex(f"bg:{task_id}")
            is_pre_blk_bg = (
                _in_agy_pre_blocked(abs_start) or bool(cmd_meta.get("_pre_blocked"))
            ) and (key not in prev_def_keys)
            cmd_meta.pop("_pre_blocked", None)
            if key in seen:
                if (
                    not is_pre_blk_bg
                    and agy_dirty_shas
                    and (not skip_watermark_only)
                    and (abs_start >= dis_skip_off)
                    and (not foreign_tainted)
                    and (not scan_incomplete)
                ):
                    s_bg_p = _parse_agy_out(entry, body_text, transcript_path)
                    if s_bg_p is not None:
                        _try_consume_agy_dirty_tests(
                            cmd_meta,
                            s_bg_p[0],
                            s_bg_p[1],
                            s_bg_p[2],
                            s_bg_p[3],
                            st_ts=cmd_meta.get("launch_ts"),
                        )
                _advance_agy_end(abs_end)
                continue
            parsed = _parse_agy_out(entry, body_text, transcript_path)
            if parsed is None:
                _advance_agy_end(abs_end)
                continue
            seen.add(key)
            completed.append(key)
            output, exit_code, cache_hit, cache_miss = parsed
            _advance_agy_end(abs_end)
            msg_ts = _parse_entry_timestamp(
                entry.get("completed_at") or entry.get("created_at") or entry.get("timestamp")
            ) or _extract_agy_sysmsg_timestamp(content)
            bg_cutoff = max(
                (c for c in (bind_ts, last_target_bind_ts, agy_cut_off_ts) if c is not None),
                default=None,
            )
            bg_launch_ts = cmd_meta.get("launch_ts")
            bg_launch_ok = bg_cutoff is None or (
                _is_number(bg_launch_ts) and float(bg_launch_ts) >= bg_cutoff
            )
            eff_msg_bind_cut = (
                bind_ts
                if bind_ts is not None
                else (refusal_cutoff_ts if is_auto_origin else None)
            )
            msg_post_bind = not awaiting_in_delta_bind or (
                eff_msg_bind_cut is not None and msg_ts is not None and (msg_ts >= eff_msg_bind_cut)
            )
            if (
                is_pre_blk_bg
                or skip_watermark_only
                or abs_start < dis_skip_off
                or foreign_tainted
                or scan_incomplete
                or (not msg_post_bind)
                or (not bg_launch_ok)
            ):
                if (
                    scan_incomplete
                    and (not skip_watermark_only)
                    and (abs_start >= dis_skip_off)
                    and (not foreign_tainted)
                    and msg_post_bind
                    and bg_launch_ok
                    and _is_test_probe(cmd_meta, output, exit_code)
                ):
                    agy_inc_drop += 1
                continue
            if (
                bind_ts is not None
                and _is_number(bg_launch_ts)
                and (float(bg_launch_ts) >= bind_ts)
            ):
                active_on_tgt = True
            has_open_planner_batch = bool(
                pending_batch or pending_edit_batch or pend_ob_batch or pending_gov_batch
            )
            bg_cursor_start = (
                min(abs_start, batch_planner_start) if has_open_planner_batch else abs_start
            )
            bg_pre_state = (
                dict(batch_pre_state)
                if has_open_planner_batch
                else _agy_pre_state(
                    bool((bind_batch_id > 0 or prior_tx_bind) and (not foreign_tainted))
                )
            )
            bg_raw_meta = cmd_meta
            if agy_dirty_shas and _try_consume_agy_dirty_tests(
                cmd_meta, output, exit_code, cache_hit, cache_miss, st_ts=bg_launch_ts
            ):
                cmd_meta = {**cmd_meta, "prior_test_edit": True}
            invocations.append(
                {
                    "command": cmd_meta,
                    "output": output,
                    "exit_code": exit_code,
                    "cache_hit": cache_hit,
                    "cache_miss": cache_miss,
                    "ts": msg_ts,
                    "start_ts": bg_launch_ts,
                    "cursor_start": bg_cursor_start,
                    "cursor_end": abs_end,
                    "call_key": key,
                    "bg_task_id": task_id,
                    "bg_cmd_meta": bg_raw_meta,
                    "pre_binding_state": bg_pre_state,
                }
            )
            continue
        _clear_agy_main_batch(check_cursor=True, cur_end=abs_end)
        generic_idx = 0
        prev_batch_step = None
        expect_stepless_batch = False
        if abs_end > processed_end:
            processed_end = abs_end
    hold_incomplete_batch = bool(
        _has_binding_ob(pend_ob_batch)
        or (bool(target_client_session_id) and (not foreign_tainted) and bool(pending_gov_batch))
        or (not awaiting_in_delta_bind and bool(pending_batch or pending_edit_batch))
    )
    if rem_agy_cold_spans:
        final_offset = prev_offset
    elif unres_ob_off is not None:
        final_offset = min(processed_end, unres_ob_off)
    elif broke_on_dl or hold_incomplete_batch:
        final_offset = processed_end
    else:
        final_offset = end
    extra_agy = {
        "post_in_tx_bind": bool((bind_batch_id > 0 or prior_tx_bind) and (not foreign_tainted))
    }
    if agy_inc_drop > 0:
        extra_agy["_scan_incomplete_withheld"] = agy_inc_drop
    if agy_rec_err_n > 0:
        extra_agy["_record_error_withheld"] = agy_rec_err_n
    if rem_agy_cold_spans:
        extra_agy.update(
            agy_cold_saw_boundary=agy_cold_saw_boundary, agy_cold_spans=rem_agy_cold_spans[-256:]
        )
    return (
        invocations,
        _agy_state(
            final_offset,
            cold_gap=bool(rem_agy_cold_spans),
            awaiting_delta=awaiting_in_delta_bind,
            trim=True,
            **extra_agy,
        ),
    )


def _set_rewind_sha(st_dict, off, sha_v):
    st_dict["cursor_prefix_sha256"] = sha_v
    blks = _REWIND_BLOCKS_MEMO.get(off)
    if blks and _combine_block_shas(blks) == sha_v:
        st_dict["cursor_block_shas"] = list(blks)
    elif (
        0 < off <= max(4096, int(_PREFIX_BLOCK_BYTES))
        and len(sha_v) == 32
        and (not sha_v.startswith("partial:"))
    ):
        st_dict["cursor_block_shas"] = [sha_v]
    else:
        st_dict.pop("cursor_block_shas", None)


def _rewind_unpost(st, inv_items):
    earliest = min(
        inv_items, key=lambda s: int(s["cursor_start"]) if _is_int(s.get("cursor_start")) else 0
    )
    if _is_map(earliest.get("pre_binding_state")):
        st.update(dict(earliest["pre_binding_state"]))
    keys = {str(it[kf]) for it in inv_items for kf in ("call_key", "extra_call_key") if it.get(kf)}
    if keys and _is_list(st.get("completed")):
        st["completed"] = [k for k in st["completed"] if k not in keys]
    pt = st.get("pending_tasks")
    if _is_dict(pt):
        pt_copy = dict(pt)
        for it in inv_items:
            if it.get("bg_task_id") and _is_dict(it.get("bg_cmd_meta")):
                pt_copy[str(it["bg_task_id"])] = it["bg_cmd_meta"]
        st["pending_tasks"] = pt_copy
    starts = [int(it["cursor_start"]) for it in inv_items if _is_int(it.get("cursor_start"))]
    return (keys, starts)


def _collect_and_classify_unlocked(
    payload,
    slot,
    *,
    state,
    host,
    home,
    agent_uuid,
    client_session_id,
    deadline=None,
    apply_ledger_immediately=False,
    skip_watermark_only=False,
):
    raw_expected_sid = ""
    codex_expected_tid = None
    if host == "agy":
        resolved_raw_agy = _agy_raw_sid(payload, slot)
        if resolved_raw_agy is None:
            return None
        raw_expected_sid = resolved_raw_agy
    elif host == "codex":
        if any(
            (k in payload for k in ("session_id", "conversationId", "thread_id", "conversation_id"))
        ) or _CODEX_HASHED_FALLBACK_SLOT_RE.fullmatch(slot):
            cdx_ok, raw_expected_sid, codex_expected_tid = _codex_slot_tid(payload, slot)
            if not cdx_ok:
                return None
        else:
            raw_expected_sid = slot
    binding_ok, bind_ts, bind_tag, home_cache_gen = _slot_bind_meta(
        home=home,
        slot=slot,
        agent_uuid=agent_uuid,
        client_session_id=client_session_id,
        expected_raw_session_id=raw_expected_sid,
        host=host,
    )
    if not binding_ok:
        return {"stale_binding": True}
    eff_slot = raw_expected_sid if host == "agy" else slot
    slot_digest = _slot_hash(f"{host}:{eff_slot}")
    identity_digest = _slot_hash(f"{agent_uuid}:{client_session_id}:{bind_tag}")
    prev_agy_raw_sid = _get_str(state, "raw_session_id") if host == "agy" else ""
    agy_raw_sid_switched = bool(
        host == "agy" and prev_agy_raw_sid and (prev_agy_raw_sid != raw_expected_sid)
    )
    had_prior_cursor = bool(
        not agy_raw_sid_switched
        and state.get("slot_hash") == slot_digest
        and state.get("identity_hash")
    )
    identity_changed = False
    logged_post_failures = (
        [str(x) for x in state.get("logged_post_failures", []) if _is_str(x) and x][
            -MAX_LOGGED_POST_FAILURES:
        ]
        if had_prior_cursor and _is_list(state.get("logged_post_failures"))
        else []
    )
    raw_prc = (
        state.get("post_retry_counts")
        if had_prior_cursor and _is_map(state.get("post_retry_counts"))
        else {}
    )
    post_retry_counts = {
        str(k): int(v)
        for k, v in list(raw_prc.items())[-256:]
        if _is_str(k) and k and _is_int_no_b(v) and (v > 0)
    }
    if not had_prior_cursor:
        clean_state = {}
        if not agy_raw_sid_switched and (
            state.get("disabled_scan_incomplete") is True
            or state.get("disabled_pending_eof") is True
            or "last_folded_disabled_marker_id" in state
            or (int(state.get("disabled_skip_until_offset", 0) or 0) > 0)
        ):
            for dis_k in (
                "inode",
                "device",
                "disabled_skip_until_offset",
                "disabled_skip_until_ts",
                "disabled_scan_incomplete",
                "disabled_pending_eof",
                "disabled_file_size",
                "disabled_tail_sha256",
                "last_folded_disabled_marker_id",
                "disabled_turn_ids",
                "excluded_turn_ids",
                "tainted_call_ids",
            ):
                if dis_k in state:
                    clean_state[dis_k] = state[dis_k]
    elif state.get("identity_hash") != identity_digest:
        identity_changed = True
        logged_post_failures = []
        post_retry_counts = {}
        id_exc = (
            list(state.get("excluded_turn_ids", []))
            if _is_list(state.get("excluded_turn_ids"))
            else []
        )
        if _is_list(state.get("known_turn_ids")):
            for k_tid in state["known_turn_ids"]:
                if _is_str(k_tid) and k_tid:
                    _push_unique(id_exc, k_tid, MAX_EXCLUDED_TURNS)
        id_taint = (
            list(state.get("tainted_call_ids", []))
            if _is_list(state.get("tainted_call_ids"))
            else []
        )
        if _is_list(state.get("active_in_flight_ids")):
            for a_cid in state["active_in_flight_ids"]:
                if _is_str(a_cid) and a_cid:
                    _push_unique(id_taint, a_cid, 128)
        clean_state = {
            "schema_version": state.get("schema_version", SCHEMA_VERSION),
            "inode": state.get("inode"),
            "device": state.get("device"),
            "offset": state.get("offset", 0),
            "cursor_prefix_sha256": str(state.get("cursor_prefix_sha256") or ""),
            "raw_session_id": str(state.get("raw_session_id") or ""),
            "agy_user_turn_ord": int(state.get("agy_user_turn_ord", 0) or 0),
            "completed": [str(x) for x in state.get("completed", [])][-MAX_COMPLETED_TEST_IDS:]
            if _is_list(state.get("completed"))
            else [],
            "known_turn_ids": [],
            "excluded_turn_ids": id_exc,
            "disabled_turn_ids": list(state.get("disabled_turn_ids", []))
            if _is_list(state.get("disabled_turn_ids"))
            else [],
            "active_in_flight_ids": [],
            "tainted_call_ids": id_taint,
            "pending_codex_id_calls": dict(state.get("pending_codex_id_calls"))
            if _is_map(state.get("pending_codex_id_calls"))
            else {},
            "pending_codex_gov_calls": dict(state.get("pending_codex_gov_calls"))
            if _is_map(state.get("pending_codex_gov_calls"))
            else {},
            "disabled_skip_until_offset": state.get("disabled_skip_until_offset", 0),
            "disabled_skip_until_ts": state.get("disabled_skip_until_ts"),
            "disabled_scan_incomplete": bool(state.get("disabled_scan_incomplete") is True),
            "disabled_pending_eof": bool(state.get("disabled_pending_eof") is True),
            "disabled_file_size": state.get("disabled_file_size", 0),
            "disabled_tail_sha256": state.get("disabled_tail_sha256", ""),
            "cold_gap_scan": bool(state.get("cold_gap_scan") is True),
            "cold_last_turn_id": state.get("cold_last_turn_id", ""),
            "cold_last_turn_start": state.get("cold_last_turn_start", 0),
            "cold_last_turn_ts": state.get("cold_last_turn_ts"),
            "agy_cold_gap_scan": bool(state.get("agy_cold_gap_scan") is True),
            "agy_cold_saw_boundary": bool(state.get("agy_cold_saw_boundary") is True),
            "awaiting_post_rebind_turn": True,
            "awaiting_in_delta_bind": True,
        }
        if "cursor_block_shas" in state and _is_list(state.get("cursor_block_shas")):
            clean_state["cursor_block_shas"] = list(state["cursor_block_shas"])
        for pv_id_k in (
            "prefix_verify_next_block",
            "prefix_verify_head_sha",
            "prefix_verify_dirty_before",
            "prefix_verify_mtime_ns",
            "prefix_verify_ctime_ns",
            "prefix_verify_fsize",
        ):
            if pv_id_k in state:
                clean_state[pv_id_k] = state[pv_id_k]
        if "last_folded_disabled_marker_id" in state:
            clean_state["last_folded_disabled_marker_id"] = state["last_folded_disabled_marker_id"]
    else:
        clean_state = dict(state)
    prev_bind_ts = clean_state.get("bind_ts")
    if _is_number(prev_bind_ts):
        if bind_ts is None or float(prev_bind_ts) > bind_ts:
            bind_ts = float(prev_bind_ts)
    refusal_cutoff_ts, is_auto_origin = _slot_home_refusal_cutoff(home, slot)
    if bind_ts is not None and (refusal_cutoff_ts is None or bind_ts > refusal_cutoff_ts):
        refusal_cutoff_ts = bind_ts
    prev_offset = int(clean_state.get("offset", 0) or 0)
    ignore_pre_turn_binds = bool(
        not had_prior_cursor
        and refusal_cutoff_ts is None
        and _is_unrestored_backstop_binding(home, slot)
    )
    try:
        if host == "codex":
            collected = collect_codex_commands(
                payload.get("transcript_path"),
                clean_state,
                slot=slot,
                expected_thread_id=codex_expected_tid,
                home=home,
                target_agent_uuid=agent_uuid,
                target_client_session_id=client_session_id,
                bind_ts=bind_ts,
                refusal_cutoff_ts=refusal_cutoff_ts,
                is_auto_origin=is_auto_origin,
                identity_changed=identity_changed,
                ignore_pre_turn_binds=ignore_pre_turn_binds,
                skip_watermark_only=skip_watermark_only,
                deadline=deadline,
            )
        elif host == "agy":
            collected = collect_agy_commands(
                payload,
                clean_state,
                slot=slot,
                home=home,
                target_agent_uuid=agent_uuid,
                target_client_session_id=client_session_id,
                bind_ts=bind_ts,
                refusal_cutoff_ts=refusal_cutoff_ts,
                is_auto_origin=is_auto_origin,
                identity_changed=identity_changed,
                ignore_pre_turn_binds=ignore_pre_turn_binds,
                skip_watermark_only=skip_watermark_only,
                deadline=deadline,
            )
        else:
            return None
    except (_PrefixVerifyDeferred, _HashDeadline) as pvd:
        if skip_watermark_only:
            return None
        preserved = dict(clean_state)
        if isinstance(pvd, _PrefixVerifyDeferred):
            preserved["cursor_block_shas"] = pvd.blocks
            preserved["prefix_verify_next_block"] = pvd.next_block
            preserved["prefix_verify_dirty_before"] = pvd.dirty_before
            preserved["prefix_verify_mtime_ns"] = pvd.mtime_ns
            preserved["prefix_verify_ctime_ns"] = pvd.ctime_ns
            preserved["prefix_verify_fsize"] = pvd.file_size
            if pvd.head_sha:
                preserved["prefix_verify_head_sha"] = pvd.head_sha
        preserved["slot_hash"] = slot_digest
        preserved["identity_hash"] = (
            str(state.get("identity_hash") or "")
            if identity_changed and state.get("identity_hash")
            else identity_digest
        )
        preserved["logged_post_failures"] = logged_post_failures
        if post_retry_counts:
            preserved["post_retry_counts"] = post_retry_counts
        preserved["updated_at"] = time.time()
        _append_withheld_ledger(
            home=home,
            agent_uuid=agent_uuid,
            host=host,
            verdict={
                "emit": "none",
                "kind": "budget_deferred",
                "suppress_reason": "prefix_hash_budget_deferred",
            },
        )
        return {
            "bind_tag": bind_tag,
            "home_cache_gen": home_cache_gen,
            "raw_expected_sid": raw_expected_sid,
            "ledger_path": _resolution_ledger_path(
                _analysis_dir(home),
                f"{host}:{eff_slot}:{agent_uuid}:{client_session_id}:{bind_tag}",
            ),
            "initial_ledger": {},
            "next_state": preserved,
            "prev_offset": prev_offset,
            "rewind_prefix_shas": {0: ""},
            "emittable": [],
            "withheld": 1,
            "budget_hit": True,
        }
    if collected is None:
        return None
    invocations, next_state = collected
    scan_inc_withheld = int(next_state.pop("_scan_incomplete_withheld", 0) or 0)
    ft_withheld = int(next_state.pop("_foreign_tainted_withheld", 0) or 0)
    rec_err_withheld = int(next_state.pop("_record_error_withheld", 0) or 0)
    if bind_ts is not None:
        next_state["bind_ts"] = bind_ts
    if skip_watermark_only:
        prior_pt = (
            clean_state.get("pending_tasks") if _is_map(clean_state.get("pending_tasks")) else {}
        )
        if _is_dict(next_state.get("pending_tasks")):
            next_state["pending_tasks"] = {
                k: dict(prior_pt[k])
                for k in next_state["pending_tasks"]
                if k in prior_pt and _is_map(prior_pt[k])
            }
        next_state["slot_hash"] = slot_digest
        next_state["identity_hash"] = identity_digest
        next_state["logged_post_failures"] = logged_post_failures
        next_state["updated_at"] = time.time()
        return {"next_state": next_state}
    ledger_scope = f"{host}:{eff_slot}:{agent_uuid}:{client_session_id}:{bind_tag}"
    analysis_root = _analysis_dir(home)
    ledger_path = _resolution_ledger_path(analysis_root, ledger_scope)
    initial_ledger = _load_resolution_ledger(ledger_path, now=None)
    emittable = []
    withheld = 0
    budget_hit = False
    last_classified_end = prev_offset
    unclassified_keys = set()
    unclassified_starts = []
    for idx, inv in enumerate(invocations):
        if deadline is not None and time.monotonic() >= deadline:
            budget_hit = True
            unclassified_keys, unclassified_starts = _rewind_unpost(next_state, invocations[idx:])
            break
        inv_ts = inv.get("ts")
        inv_start_ts = inv.get("start_ts")
        if bind_ts is not None and (
            not isinstance(inv_ts, (int, float))
            or _is_bool(inv_ts)
            or float(inv_ts) < bind_ts
            or (_is_number(inv_start_ts) and float(inv_start_ts) < bind_ts)
        ):
            if _is_int(inv.get("cursor_end")):
                last_classified_end = max(last_classified_end, int(inv["cursor_end"]))
            continue
        try:
            verdict = classify_test_command(
                command=inv["command"],
                output=inv["output"],
                exit_code=inv["exit_code"],
                slot=ledger_scope,
                home=home,
                now=inv_ts,
                cache_hit=bool(inv.get("cache_hit")),
                cache_miss=inv.get("cache_miss"),
                apply_ledger=apply_ledger_immediately,
            )
        except _HelperBudgetTimeout:
            raise
        except Exception as exc:
            if _is_int(inv.get("cursor_end")):
                last_classified_end = max(last_classified_end, int(inv["cursor_end"]))
            withheld += 1
            _append_withheld_ledger(
                home=home,
                agent_uuid=agent_uuid,
                host=host,
                verdict={
                    "emit": "none",
                    "kind": "record_classify_error",
                    "suppress_reason": "unexpected_record_exception",
                    "error_type": type(exc).__name__,
                },
                now=inv_ts,
            )
            continue
        if _is_int(inv.get("cursor_end")):
            last_classified_end = max(last_classified_end, int(inv["cursor_end"]))
        emit_type = verdict.get("emit")
        if emit_type in ("test_passed", "test_failed"):
            emittable.append((inv, verdict))
        elif verdict.get("kind") is not None:
            verdict.pop("_scope_keys", None)
            withheld += 1
            _append_withheld_ledger(
                home=home, agent_uuid=agent_uuid, host=host, verdict=verdict, now=inv_ts
            )
    if rec_err_withheld > 0:
        withheld += rec_err_withheld
        _append_withheld_ledger(
            home=home,
            agent_uuid=agent_uuid,
            host=host,
            verdict={
                "emit": "none",
                "kind": "record_classify_error",
                "suppress_reason": "unexpected_record_exception",
                "dropped_commands": rec_err_withheld,
            },
        )
    if scan_inc_withheld > 0:
        withheld += scan_inc_withheld
        _append_withheld_ledger(
            home=home,
            agent_uuid=agent_uuid,
            host=host,
            verdict={
                "emit": "none",
                "kind": "scan_incomplete",
                "suppress_reason": "scan_incomplete",
                "dropped_commands": scan_inc_withheld,
            },
        )
    if ft_withheld > 0:
        _append_withheld_ledger(
            home=home,
            agent_uuid=agent_uuid,
            host=host,
            verdict={
                "emit": "none",
                "kind": "foreign_tainted",
                "suppress_reason": "foreign_slot_binding_taint",
                "dropped_commands": ft_withheld,
            },
        )
    rewind_targets = set()
    rewound_budget_off = None
    if budget_hit:
        collector_offset = int(next_state.get("offset", 0) or 0)
        rewound_budget_off = (
            min(collector_offset, min(unclassified_starts))
            if unclassified_starts
            else max(prev_offset, last_classified_end)
        )
        next_state["offset"] = rewound_budget_off
        if rewound_budget_off > 0:
            rewind_targets.add(rewound_budget_off)
    if emittable:
        if prev_offset > 0:
            rewind_targets.add(prev_offset)
        has_prev_def = bool(_is_map(state) and state.get("deferred_call_keys"))
        rw_candidates = (
            (*emittable[: MAX_POSTS_PER_STOP + 1], *emittable[-MAX_POSTS_PER_STOP:])
            if has_prev_def
            else emittable[-MAX_POSTS_PER_STOP:]
        )
        for em_inv, _em_v in rw_candidates:
            if _is_int(em_inv.get("cursor_start")) and int(em_inv["cursor_start"]) > 0:
                rewind_targets.add(int(em_inv["cursor_start"]))
    base_ns_off = int(next_state.get("offset", 0) or 0)
    base_ns_blocks = _blks_for_off(
        next_state.get("cursor_block_shas"),
        base_ns_off,
        str(next_state.get("cursor_prefix_sha256") or ""),
    )
    b_sz_plan = max(4096, int(_PREFIX_BLOCK_BYTES))
    known_plan_full = base_ns_blocks[: base_ns_off // b_sz_plan] if base_ns_blocks else None
    rewind_prefix_shas = _recompute_prefix_shas_for_rewinds(
        payload,
        slot=slot,
        host=host,
        home=home,
        offsets=rewind_targets,
        deadline=deadline,
        known_full_blocks=known_plan_full,
    )
    if prev_offset <= 0:
        rewind_prefix_shas.setdefault(0, "")
    if rewound_budget_off is not None:
        _set_rewind_sha(
            next_state, rewound_budget_off, rewind_prefix_shas.get(rewound_budget_off, "")
        )
    next_state["slot_hash"] = slot_digest
    next_state["identity_hash"] = identity_digest
    next_state["logged_post_failures"] = logged_post_failures
    if post_retry_counts:
        next_state["post_retry_counts"] = post_retry_counts
    else:
        next_state.pop("post_retry_counts", None)
    next_state["updated_at"] = time.time()
    return {
        "bind_tag": bind_tag,
        "home_cache_gen": home_cache_gen,
        "raw_expected_sid": raw_expected_sid,
        "ledger_path": ledger_path,
        "initial_ledger": initial_ledger,
        "next_state": next_state,
        "prev_offset": prev_offset,
        "rewind_prefix_shas": rewind_prefix_shas,
        "emittable": emittable,
        "withheld": withheld,
        "budget_hit": budget_hit,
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
    eff_adv_slot = _eff_cur_slot(payload, slot, host)
    if not eff_adv_slot:
        return None
    path = cursor_path(home, eff_adv_slot, host)
    lock_wait = min(_lock_timeout_s(), MAX_LOCK_WAIT_S)
    if deadline is not None:
        lock_wait = max(0.05, min(lock_wait, deadline - time.monotonic()))
    with _state_lock(path, timeout_s=lock_wait):
        state = _read_state(path)
        plan = _collect_and_classify_unlocked(
            payload,
            slot,
            state=state,
            host=host,
            home=home,
            agent_uuid=agent_uuid,
            client_session_id=client_session_id,
            deadline=deadline,
            apply_ledger_immediately=True,
        )
        if plan is None or plan.get("stale_binding"):
            return None
        _write_state(path, plan["next_state"])
    return (list(plan["emittable"]), int(plan["withheld"]), bool(plan["budget_hit"]))


def _is_provable_pre_send_connect_error(exc):
    if isinstance(exc, (ConnectionRefusedError, socket.gaierror)):
        return True
    if isinstance(exc, urllib.error.URLError):
        reason = getattr(exc, "reason", None)
        if isinstance(reason, BaseException):
            return _is_provable_pre_send_connect_error(reason)
        return False
    if isinstance(exc, OSError):
        return getattr(exc, "errno", None) in {
            errno.ECONNREFUSED,
            errno.EHOSTUNREACH,
            errno.ENETUNREACH,
            errno.EADDRNOTAVAIL,
        }
    return False


def _resolve_verified_outcome_unix_socket():
    raw_sock = (os.environ.get("UNITARES_OUTCOME_UNIX_SOCKET") or "").strip()
    if not raw_sock:
        return (None, "unset")
    if raw_sock.startswith("unix://"):
        raw_sock = raw_sock[len("unix://") :]
    if (
        not raw_sock.startswith("/")
        or ".." in Path(raw_sock).parts
        or (not _dir_is_safe_owned(Path(raw_sock).parent))
    ):
        return (None, "untrusted")
    try:
        st_s = os.lstat(raw_sock)
    except FileNotFoundError:
        return (raw_sock, "missing")
    except OSError:
        return (None, "untrusted")
    uid_s = _cur_uid()
    if (
        stat.S_ISLNK(st_s.st_mode)
        or not stat.S_ISSOCK(st_s.st_mode)
        or (uid_s is not None and st_s.st_uid != uid_s)
        or (st_s.st_mode & 63 != 0)
    ):
        return (None, "untrusted")
    return (raw_sock, "ok")


class _UnixSocketHTTPConnection(http.client.HTTPConnection):
    def __init__(self, unix_path, *, timeout=2.0):
        super().__init__("localhost", timeout=timeout)
        self._unix_path = unix_path

    def connect(self):
        af_unix = getattr(socket, "AF_UNIX", None)
        if af_unix is None:
            raise OSError(errno.EAFNOSUPPORT, "AF_UNIX unavailable")
        verified_p, sock_st = _resolve_verified_outcome_unix_socket()
        if sock_st == "missing":
            raise FileNotFoundError(errno.ENOENT, "outcome unix socket missing", self._unix_path)
        if sock_st != "ok" or verified_p != self._unix_path:
            raise ValueError("untrusted outcome unix socket")
        s = socket.socket(af_unix, socket.SOCK_STREAM)
        try:
            s.settimeout(self.timeout)
            s.connect(self._unix_path)
            local_pc = getattr(socket, "LOCAL_PEERCRED", None)
            so_pc = getattr(socket, "SO_PEERCRED", None)
            pc_opt = (
                (0, local_pc, 16)
                if local_pc is not None
                else (socket.SOL_SOCKET, so_pc, 12)
                if so_pc is not None
                else None
            )
            if pc_opt is not None:
                raw_cred = s.getsockopt(*pc_opt)
                uid_p = _cur_uid()
                if (
                    len(raw_cred) >= 8
                    and uid_p is not None
                    and (int.from_bytes(raw_cred[4:8], sys.byteorder) != uid_p)
                ):
                    raise ValueError("outcome unix socket peer uid mismatch")
            self.sock = s
        except BaseException:
            try:
                s.close()
            except OSError:
                pass
            raise


def _classify_outcome_http_status(status, *, body_complete=True):
    global _LAST_OUTCOME_HTTP_STATUS
    _LAST_OUTCOME_HTTP_STATUS = status
    if 200 <= status < 300:
        return "ok"
    if not body_complete:
        return "uncertain_http_5xx" if status >= 500 and status != 503 else "uncertain_timeout"
    if status in {429, 503}:
        return "retryable_failure"
    if 400 <= status < 500 and status != 408:
        return "permanent_failure"
    return "uncertain_http_5xx" if status >= 500 else "uncertain_timeout"


def post_harness_outcome_detailed(
    server_url: str, op_auth_tok: str, body: Mapping[str, Any], *, timeout: float = 2.0
) -> str:
    unix_sock, sock_st = _resolve_verified_outcome_unix_socket()
    if sock_st != "unset" and unix_sock is None:
        return "permanent_failure"
    if sock_st == "missing":
        return "retryable_failure"
    headers = {**governance_json_headers(), "X-Unitares-Operator": op_auth_tok}
    payload_bytes = json.dumps(dict(body)).encode("utf-8")

    def _drain_and_classify(resp_obj, drain_fn):
        st_code = int(getattr(resp_obj, "status", 200))
        try:
            drain_fn(resp_obj)
        except Exception:
            return _classify_outcome_http_status(st_code, body_complete=False)
        return _classify_outcome_http_status(st_code)

    if unix_sock is not None:
        conn = _UnixSocketHTTPConnection(unix_sock, timeout=timeout)
        connected = False
        try:
            conn.connect()
            connected = True
            conn.request("POST", "/v1/harness/outcome", body=payload_bytes, headers=headers)
            return _drain_and_classify(conn.getresponse(), lambda r: r.read(65537))
        except ValueError:
            return "permanent_failure"
        except Exception as exc:
            return (
                "retryable_failure"
                if not connected
                and (_is_provable_pre_send_connect_error(exc) or isinstance(exc, FileNotFoundError))
                else "uncertain_timeout"
            )
        finally:
            try:
                conn.close()
            except Exception:
                pass
    req = urllib.request.Request(
        f"{server_url.rstrip('/')}/v1/harness/outcome",
        data=payload_bytes,
        headers=headers,
        method="POST",
    )
    try:
        with authorization_safe_urlopen(req, timeout=timeout) as resp:
            return _drain_and_classify(resp, lambda r: read_limited_response(r, max_bytes=65536))
    except urllib.error.HTTPError as exc:
        return _classify_outcome_http_status(int(getattr(exc, "code", 500) or 500))
    except (InsecureBearerTransportError, ValueError):
        return "permanent_failure"
    except Exception as exc:
        return (
            "retryable_failure" if _is_provable_pre_send_connect_error(exc) else "uncertain_timeout"
        )


def post_harness_outcome(
    server_url: str, op_auth_tok: str, body: Mapping[str, Any], *, timeout: float = 2.0
) -> bool:
    return post_harness_outcome_detailed(server_url, op_auth_tok, body, timeout=timeout) == "ok"


def build_outcome_body(
    *,
    agent_uuid: str,
    client_session_id: str,
    host: str,
    verdict: Mapping[str, Any],
    observed_ts: Any = None,
) -> dict[str, Any]:
    det = {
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
        "evidence_channel": "host_transcript",
    }
    if _is_number(observed_ts):
        det["observed_at"] = datetime.fromtimestamp(float(observed_ts), tz=timezone.utc).isoformat()
    return {
        "agent_uuid": agent_uuid,
        "outcome_type": verdict["emit"],
        "session_id": client_session_id,
        "verification_source": "external_signal",
        "detail": det,
    }


def _has_to_arg(fn):
    try:
        sig = inspect.signature(fn)
    except (TypeError, ValueError):
        return False
    return "timeout" in sig.parameters or any(
        (p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values())
    )


def _disabled_marker_path(c_path):
    return c_path.parent / f"{c_path.name}.disabled"


def _recompute_prefix_shas_for_rewinds(
    payload,
    *,
    slot,
    host,
    home,
    offsets,
    deadline=None,
    known_full_blocks=None,
    strict_deadline=False,
):
    positive = sorted((o for o in offsets if _is_int(o) and o > 0))
    out = {0: ""} if 0 in offsets else {}
    if not positive:
        return out
    eff_deadline = (
        (deadline if strict_deadline else max(deadline, time.monotonic() + 0.2))
        if deadline is not None
        else None
    )
    b_sz_rw = max(4096, int(_PREFIX_BLOCK_BYTES))
    fd = _open_payload_transcript_fd(
        payload, slot=slot, host=host, home=home, always_check_codex=False
    )
    try:
        if fd is None:
            return out
        st_f = os.fstat(fd)
        if positive[-1] > b_sz_rw:
            cur_full = list(known_full_blocks or [])
            for t_off in positive:
                t_sha, t_blks = _fd_blk_shas(
                    fd,
                    t_off,
                    st_f.st_size,
                    known_full_blocks=cur_full,
                    deadline=eff_deadline,
                    allow_partial=True,
                )
                out[t_off] = t_sha
                if t_blks:
                    _REWIND_BLOCKS_MEMO[t_off] = t_blks
                    if len(t_blks[: t_off // b_sz_rw]) > len(cur_full):
                        cur_full = t_blks[: t_off // b_sz_rw]
            return out
        f_key_rw = (
            (st_f.st_dev, st_f.st_ino, st_f.st_mtime_ns, st_f.st_size)
            if _PREFIX_MEMO_DEPTH > 0 and stat.S_ISREG(st_f.st_mode)
            else None
        )
        if f_key_rw is not None:
            remaining_pos = []
            for t_off in positive:
                m_hit = _PREFIX_SHA_MEMO.get(
                    (f_key_rw[0], f_key_rw[1], f_key_rw[2], f_key_rw[3], t_off)
                )
                if m_hit is not None:
                    out[t_off] = m_hit
                    _REWIND_BLOCKS_MEMO[t_off] = [m_hit]
                else:
                    remaining_pos.append(t_off)
            positive = remaining_pos
            if not positive:
                return out
        max_target = positive[-1]
        hasher = hashlib.sha256()
        pos = 0
        idx = 0
        saw = False

        def _record_reached_targets():
            nonlocal idx
            while idx < len(positive) and pos == positive[idx]:
                digest_t = hasher.copy().hexdigest()[:32] if saw else ""
                out[positive[idx]] = digest_t
                if digest_t:
                    _REWIND_BLOCKS_MEMO[positive[idx]] = [digest_t]
                    if f_key_rw is not None:
                        _put_bounded_dict(
                            _PREFIX_SHA_MEMO,
                            (f_key_rw[0], f_key_rw[1], f_key_rw[2], f_key_rw[3], positive[idx]),
                            digest_t,
                            32,
                        )
                idx += 1

        if f_key_rw is not None:
            res_rw = _PREFIX_HASHER_CACHE.get(f_key_rw)
            if res_rw is not None and 0 < res_rw[0] <= positive[0]:
                pos = res_rw[0]
                hasher = res_rw[1].copy()
                saw = True
                _record_reached_targets()
        while pos < max_target and idx < len(positive):
            if eff_deadline is not None and time.monotonic() >= eff_deadline:
                part_sha = hasher.copy().hexdigest()[:32] if saw and pos > 0 else ""
                for rem_off in positive[idx:]:
                    if 0 < rem_off <= st_f.st_size:
                        out[rem_off] = f"partial:{pos}:{part_sha}:{st_f.st_size}"
                return out
            next_target = positive[idx]
            step = min(262144, next_target - pos)
            chunk = _read_range(fd, pos, pos + step)
            if not chunk:
                break
            saw = True
            hasher.update(chunk)
            pos += len(chunk)
            _record_reached_targets()
            if len(chunk) < step:
                break
        if f_key_rw is not None and saw and (pos > 0):
            prev_rw = _PREFIX_HASHER_CACHE.get(f_key_rw)
            if prev_rw is None or pos >= prev_rw[0]:
                _put_bounded_dict(_PREFIX_HASHER_CACHE, f_key_rw, (pos, hasher.copy()), 16)
        return out
    except OSError:
        return out
    finally:
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass


def _open_payload_transcript_fd(payload, *, slot, host, home, always_check_codex=True):
    if host == "codex":
        if (
            always_check_codex
            or any(
                (
                    k in payload
                    for k in ("session_id", "conversationId", "thread_id", "conversation_id")
                )
            )
            or _CODEX_HASHED_FALLBACK_SLOT_RE.fullmatch(slot)
        ):
            if not _codex_slot_tid(payload, slot)[0]:
                return None
        t_path = payload.get("transcript_path")
        return (
            _open_trusted_codex_jsonl_fd(t_path, home=home) if _is_str(t_path) and t_path else None
        )
    if host == "agy":
        raw_sess_id = _agy_raw_sid(payload, slot)
        if raw_sess_id is None:
            return None
        for cand in _agy_transcript_candidates(payload, raw_sess_id, require_slot_bound=True):
            opened = _open_regular_transcript_fd(cand, check_write_bits=True)
            if opened is not None:
                return opened
    return None


def _rewind_sha_one(payload, *, slot, host, home, offset, deadline=None):
    if offset <= 0:
        return ""
    return _recompute_prefix_shas_for_rewinds(
        payload,
        slot=slot,
        host=host,
        home=home,
        offsets={offset},
        deadline=deadline,
        strict_deadline=True,
    ).get(offset, "")


def _probe_disabled_transcript_fingerprint(
    payload, *, slot, host, home, deadline=None, quick=False
):
    fd = _open_payload_transcript_fd(
        payload, slot=slot, host=host, home=home, always_check_codex=True
    )
    if fd is None:
        return None
    try:
        st = os.fstat(fd)
        tail_sha = (
            (
                _fd_disabled_quick_sha(fd, st.st_size, deadline=deadline)
                if quick
                else _fd_pref_sha(fd, st.st_size, deadline=deadline, allow_immediate_abort=True)
            )
            if st.st_size > 0
            else ""
        )
        return (st.st_ino, st.st_dev, st.st_size, tail_sha)
    except (OSError, _HashDeadline):
        return None
    finally:
        try:
            os.close(fd)
        except OSError:
            pass


@contextmanager
def _flock_exclusive_file(lock_file, *, timeout_s, err_msg):
    if fcntl is None and msvcrt is None:
        yield
        return
    _ensure_private_dir(
        lock_file.parent,
        reject_symlink=not bool(os.environ.get("UNITARES_TEST_OUTCOMES_DIR")),
    )
    flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    end_t = time.monotonic() + (0.0 if timeout_s <= 0 else max(0.02, timeout_s))
    fd = os.open(str(lock_file), flags, 384)
    locked = False
    used_ms = fcntl is None
    try:
        if used_ms:
            if os.fstat(fd).st_size == 0:
                os.write(fd, b"\x00")
            while True:
                os.lseek(fd, 0, os.SEEK_SET)
                try:
                    msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                    locked = True
                    break
                except OSError:
                    if time.monotonic() >= end_t:
                        raise TimeoutError(err_msg)
                    time.sleep(0.002)
        else:
            while True:
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    try:
                        same_ino = os.fstat(fd).st_ino == os.lstat(str(lock_file)).st_ino
                    except FileNotFoundError:
                        same_ino = False
                    if not same_ino:
                        try:
                            fcntl.flock(fd, fcntl.LOCK_UN)
                        except OSError:
                            pass
                        os.close(fd)
                        if time.monotonic() >= end_t:
                            fd = -1
                            raise TimeoutError(err_msg)
                        fd = os.open(str(lock_file), flags, 384)
                        continue
                    locked = True
                    try:
                        os.utime(fd, None)
                    except Exception:
                        try:
                            os.utime(str(lock_file), None)
                        except OSError:
                            pass
                    break
                except BlockingIOError:
                    if time.monotonic() >= end_t:
                        raise TimeoutError(err_msg)
                    time.sleep(0.002)
        yield
    finally:
        if locked and fd >= 0:
            try:
                if used_ms:
                    os.lseek(fd, 0, os.SEEK_SET)
                    msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(fd, fcntl.LOCK_UN)
            except OSError:
                pass
        if fd >= 0:
            try:
                os.close(fd)
            except OSError:
                pass


def _cursor_state_lock_path(c_path):
    return c_path.parent / f".{c_path.stem}.lck"


@contextmanager
def _state_lock(c_path, *, timeout_s=0.25):
    with _flock_exclusive_file(
        _cursor_state_lock_path(c_path), timeout_s=timeout_s, err_msg="cursor state lock timeout"
    ):
        yield


@contextmanager
def _disabled_sidecar_lock(m_path, *, timeout_s=0.25):
    with _flock_exclusive_file(
        m_path.parent / f".disabled-shard-{_sha_hex(m_path.name, 1)}.lock",
        timeout_s=timeout_s,
        err_msg="disabled sidecar lock timeout",
    ):
        yield


def _read_dis_sc(m_path):
    raw_t = m_path.read_text(encoding="utf-8").strip()
    if not raw_t:
        return None
    dec_m = json.loads(raw_t.splitlines()[-1])
    return dec_m if _is_dict(dec_m) else None


def _write_disabled_sidecar(c_path, fp, *, upgrade_marker_id=""):
    m_path = _disabled_marker_path(c_path)
    marker_id = f"{os.getpid()}:{time.monotonic_ns()}"
    try:
        with _disabled_sidecar_lock(m_path):
            prev_m = {}
            try:
                if m_path.is_file():
                    prev_m = _read_dis_sc(m_path) or {}
            except (OSError, ValueError):
                prev_m = {}
            can_upgrade_unprobed = bool(
                upgrade_marker_id and str(prev_m.get("marker_id") or "") == upgrade_marker_id
            )
            record = {"active": True, "marker_id": marker_id}
            if fp is None or (prev_m.get("unprobed") is True and (not can_upgrade_unprobed)):
                record["unprobed"] = True
            else:
                eff_size = fp[2]
                eff_sha = fp[3]
                if (
                    prev_m.get("inode") == fp[0]
                    and prev_m.get("device") == fp[1]
                    and _is_int(prev_m.get("size"))
                    and (not _is_bool(prev_m.get("size")))
                    and (prev_m["size"] > eff_size)
                ):
                    eff_size = prev_m["size"]
                    eff_sha = str(prev_m.get("tail_sha256") or "")
                record.update(
                    {
                        "inode": fp[0],
                        "device": fp[1],
                        "size": eff_size,
                        "tail_sha256": eff_sha,
                        "unprobed": False,
                    }
                )
            _write_priv_b(m_path, json.dumps(record, separators=(",", ":")).encode("utf-8"))
    except (OSError, TimeoutError):
        pass
    return marker_id


def _unlink_dis_sc(c_path, next_state, *, expected_marker_id, allow_incomplete=False):
    if (
        not expected_marker_id
        or (not allow_incomplete and next_state.get("disabled_scan_incomplete") is True)
        or next_state.get("disabled_pending_eof") is True
    ):
        return
    m_path = _disabled_marker_path(c_path)
    try:
        with _disabled_sidecar_lock(m_path):
            if m_path.is_file():
                cur_m = _read_dis_sc(m_path)
                if cur_m is not None and str(cur_m.get("marker_id") or "") == expected_marker_id:
                    m_path.unlink(missing_ok=True)
    except (OSError, ValueError, TimeoutError):
        pass


def _fold_dis_sc(c_path, state, *, slot_hash=""):
    merged = dict(state or {})
    m_path = _disabled_marker_path(c_path)
    try:
        os.lstat(str(m_path))
    except (FileNotFoundError, NotADirectoryError):
        return (merged, "", False)
    except OSError:
        return (merged, "", True)
    raw_m = None
    try:
        with _disabled_sidecar_lock(m_path):
            try:
                st_m = os.lstat(str(m_path))
            except (FileNotFoundError, NotADirectoryError):
                return (merged, "", False)
            getuid_m = getattr(os, "getuid", None)
            if not stat.S_ISREG(st_m.st_mode) or (
                callable(getuid_m) and st_m.st_uid != getuid_m()
            ):
                return (merged, "", True)
            raw_m = _read_dis_sc(m_path)
    except (OSError, ValueError, TimeoutError):
        return (merged, "", True)
    if raw_m is None:
        return (merged, "", True)
    marker_id = str(raw_m.get("marker_id") or "legacy")
    if marker_id and str(merged.get("last_folded_disabled_marker_id") or "") == marker_id:
        return (merged, marker_id, False)
    merged["last_folded_disabled_marker_id"] = marker_id
    if slot_hash and "slot_hash" not in merged:
        merged["slot_hash"] = slot_hash
        merged.setdefault("schema_version", SCHEMA_VERSION)
    m_ino = raw_m.get("inode")
    m_dev = raw_m.get("device")
    m_size = raw_m.get("size")
    m_sha = str(raw_m.get("tail_sha256") or "")
    has_fp = (
        not bool(raw_m.get("unprobed") is True)
        and _is_int_no_b(m_ino)
        and _is_int_no_b(m_dev)
        and _is_int_no_b(m_size)
        and (m_size >= 0)
    )
    prev_known = merged.get("known_turn_ids")
    if _is_list(prev_known) and prev_known:
        dis_tids = (
            [str(x) for x in merged.get("disabled_turn_ids", []) if _is_str(x) and x]
            if _is_list(merged.get("disabled_turn_ids"))
            else []
        )
        exc_tids = (
            [str(x) for x in merged.get("excluded_turn_ids", []) if _is_str(x) and x]
            if _is_list(merged.get("excluded_turn_ids"))
            else []
        )
        for ktid in prev_known:
            if _is_str(ktid) and ktid:
                _push_unique(dis_tids, ktid, MAX_EXCLUDED_TURNS)
                _push_unique(exc_tids, ktid, MAX_EXCLUDED_TURNS)
        merged["disabled_turn_ids"] = dis_tids
        merged["excluded_turn_ids"] = exc_tids
        merged["known_turn_ids"] = []
    if has_fp:
        cur_ino = merged.get("inode")
        cur_dev = merged.get("device")
        if cur_ino is None or (cur_ino == m_ino and cur_dev == m_dev):
            merged["inode"] = m_ino
            merged["device"] = m_dev
            prev_skip = merged.get("disabled_skip_until_offset", 0)
            prev_skip_int = prev_skip if _is_int_no_b(prev_skip) else 0
            merged["disabled_skip_until_offset"] = max(prev_skip_int, m_size)
        merged["disabled_scan_incomplete"] = True
        merged["disabled_file_size"] = m_size
        merged["disabled_tail_sha256"] = m_sha
    else:
        merged["disabled_pending_eof"] = True
        merged["disabled_scan_incomplete"] = True
    prev_inflight = merged.get("active_in_flight_ids")
    if _is_list(prev_inflight) and prev_inflight:
        tainted_list = (
            [str(x) for x in merged.get("tainted_call_ids", []) if _is_str(x) and x]
            if _is_list(merged.get("tainted_call_ids"))
            else []
        )
        for cid in prev_inflight:
            if _is_str(cid) and cid:
                _push_unique(tainted_list, cid, 128)
        merged["tainted_call_ids"] = tainted_list
        merged["active_in_flight_ids"] = []
    return (merged, marker_id, False)


CURSOR_RETENTION_S = 30.0 * 86400.0


def _prune_stale_cursor_files(cursor_dir, *, now=None, deadline=None):
    if not _dir_is_safe_owned(cursor_dir):
        return
    if deadline is not None and time.monotonic() >= deadline:
        return
    cur_now = time.time() if now is None else float(now)
    uid = _cur_uid()
    raw_dentries = 0
    non_lock_dentries = 0
    matched_count = 0
    lck_pruned = 0
    try:
        with os.scandir(str(cursor_dir)) as it:
            for dent in it:
                if deadline is not None and time.monotonic() >= deadline:
                    break
                raw_dentries += 1
                if raw_dentries > 65536 or non_lock_dentries > 4096 or matched_count >= 256:
                    break
                name = dent.name
                is_lck = _CURSOR_LOCK_RE.match(name) is not None
                if not is_lck:
                    non_lock_dentries += 1
                is_tmp = not is_lck and _CURSOR_TMP_RE.match(name) is not None
                is_cur = not is_lck and (not is_tmp) and (_CURSOR_FILE_RE.match(name) is not None)
                if not (is_cur or is_tmp or is_lck):
                    continue
                if is_cur or is_tmp:
                    matched_count += 1
                try:
                    if dent.is_symlink() or not dent.is_file(follow_symlinks=False):
                        continue
                    st = dent.stat(follow_symlinks=False)
                    if uid is not None and st.st_uid != uid:
                        continue
                    if is_lck:
                        if (
                            fcntl is None
                            or lck_pruned >= 64
                            or cur_now - float(st.st_mtime) < CURSOR_RETENTION_S * 2.0
                        ):
                            continue
                        base_cur = f"{name[1:-4]}.json"
                        if os.path.lexists(cursor_dir / base_cur) or os.path.lexists(
                            cursor_dir / f"{base_cur}.disabled"
                        ):
                            continue
                        lfd = -1
                        try:
                            lfd = os.open(dent.path, os.O_RDWR | getattr(os, "O_NOFOLLOW", 0))
                            fcntl.flock(lfd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                            st_fd = os.fstat(lfd)
                            st_p = os.lstat(dent.path)
                            if (
                                st_fd.st_ino == st_p.st_ino
                                and stat.S_ISREG(st_p.st_mode)
                                and (st_p.st_uid == uid)
                                and (cur_now - float(st_p.st_mtime) >= CURSOR_RETENTION_S * 2.0)
                                and (not os.path.lexists(cursor_dir / base_cur))
                                and (not os.path.lexists(cursor_dir / f"{base_cur}.disabled"))
                            ):
                                os.unlink(dent.path)
                                lck_pruned += 1
                        except (BlockingIOError, OSError):
                            pass
                        finally:
                            if lfd >= 0:
                                try:
                                    fcntl.flock(lfd, fcntl.LOCK_UN)
                                except OSError:
                                    pass
                                try:
                                    os.close(lfd)
                                except OSError:
                                    pass
                        continue
                    ttl_s = 3600.0 if is_tmp else CURSOR_RETENTION_S
                    if cur_now - float(st.st_mtime) >= ttl_s:
                        if is_tmp:
                            os.unlink(dent.path)
                        else:
                            p_cur = Path(dent.path)
                            lk_cm = (
                                _disabled_sidecar_lock(p_cur, timeout_s=0.0)
                                if name.endswith(".disabled")
                                else _state_lock(p_cur, timeout_s=0.0)
                            )
                            try:
                                with lk_cm:
                                    st2 = os.lstat(p_cur)
                                    if (
                                        stat.S_ISREG(st2.st_mode)
                                        and st2.st_uid == uid
                                        and (cur_now - float(st2.st_mtime) >= ttl_s)
                                    ):
                                        os.unlink(p_cur)
                            except (TimeoutError, OSError):
                                continue
                except OSError:
                    continue
    except OSError:
        return


def run(
    payload_text: str,
    *,
    agent_uuid: str,
    client_session_id: str,
    slot: str,
    server_url: str,
    host: str,
    home: Path | None = None,
    sender: Callable[..., Any] | None = None,
    deadline: float | None = None,
) -> str:
    global _PREFIX_MEMO_DEPTH
    _PREFIX_MEMO_DEPTH += 1
    try:
        return _run_inner(
            payload_text,
            agent_uuid=agent_uuid,
            client_session_id=client_session_id,
            slot=slot,
            server_url=server_url,
            host=host,
            home=home,
            sender=sender,
            deadline=deadline,
        )
    finally:
        _PREFIX_MEMO_DEPTH = max(0, _PREFIX_MEMO_DEPTH - 1)
        if _PREFIX_MEMO_DEPTH == 0:
            _PREFIX_SHA_MEMO.clear()
            _PREFIX_HASHER_CACHE.clear()
            _REWIND_BLOCKS_MEMO.clear()


def _run_inner(
    payload_text,
    *,
    agent_uuid,
    client_session_id,
    slot,
    server_url,
    host,
    home=None,
    sender=None,
    deadline=None,
):
    if deadline is None:
        deadline = time.monotonic() + COOPERATIVE_DEADLINE_S
    if host not in {"codex", "agy"}:
        return "skip_unsupported_host"
    res_home_dir = home or Path.home()

    def _save_skip_wm(*, unconfigured_auto=False):
        if not agent_uuid or not client_session_id or (not slot):
            return
        try:
            w_payload = json.loads(payload_text) if payload_text.strip() else {}
        except json.JSONDecodeError:
            return
        if not _is_dict(w_payload):
            return
        w_raw_exp = ""
        if host == "codex":
            w_cdx_ok, w_raw_exp, _ = _codex_slot_tid(w_payload, slot)
            if not w_cdx_ok:
                return
        else:
            w_raw_exp = _clean_str(w_payload.get("conversationId") or w_payload.get("session_id"))
        eff_w_slot = _eff_cur_slot(w_payload, slot, host)
        if not eff_w_slot:
            return

        def _wm_bound():
            return _slot_bind_meta(
                home=res_home_dir,
                slot=slot,
                agent_uuid=agent_uuid,
                client_session_id=client_session_id,
                expected_raw_session_id=w_raw_exp,
                host=host,
            )[0]

        if not _wm_bound():
            return
        w_path = cursor_path(res_home_dir, eff_w_slot, host)
        wm_slot_sha = _slot_hash(f"{host}:{eff_w_slot}")
        pre_mid = _write_disabled_sidecar(w_path, None)
        if time.monotonic() >= deadline:
            return
        fp = _probe_disabled_transcript_fingerprint(
            w_payload,
            slot=slot,
            host=host,
            home=res_home_dir,
            deadline=deadline,
            quick=unconfigured_auto,
        )
        if fp is not None and _wm_bound():
            _write_disabled_sidecar(w_path, fp, upgrade_marker_id=pre_mid)
        if time.monotonic() >= deadline:
            return
        w_wait = max(0.05, min(_lock_timeout_s(), MAX_LOCK_WAIT_S, deadline - time.monotonic()))
        try:
            with _state_lock(w_path, timeout_s=w_wait):
                if not _wm_bound():
                    return
                cur_w = _read_state(w_path)
                w_state, w_marker_id, w_sc_err = _fold_dis_sc(w_path, cur_w, slot_hash=wm_slot_sha)
                if w_sc_err:
                    return
                if (
                    unconfigured_auto
                    and (not cur_w or cur_w.get("unconfigured_auto_wm") is True)
                    and (fp is not None)
                    and (not w_state.get("disabled_pending_eof"))
                ):
                    w_fsize = int(w_state.get("disabled_file_size", fp[2]) or 0)
                    w_next = {
                        **w_state,
                        "inode": fp[0],
                        "device": fp[1],
                        "disabled_skip_until_offset": w_fsize,
                        "disabled_file_size": w_fsize,
                        "disabled_scan_incomplete": True,
                        "unconfigured_auto_wm": True,
                        "updated_at": time.time(),
                    }
                    if _wm_bound():
                        with _pause_itimer():
                            _write_state(w_path, w_next)
                            _unlink_dis_sc(
                                w_path,
                                w_next,
                                expected_marker_id=w_marker_id,
                                allow_incomplete=True,
                            )
                else:
                    w_plan = _collect_and_classify_unlocked(
                        w_payload,
                        slot,
                        state=w_state,
                        host=host,
                        home=res_home_dir,
                        agent_uuid=agent_uuid,
                        client_session_id=client_session_id,
                        deadline=deadline,
                        skip_watermark_only=True,
                    )
                    if w_plan is not None and "next_state" in w_plan and _wm_bound():
                        with _pause_itimer():
                            _write_state(w_path, w_plan["next_state"])
                            _unlink_dis_sc(
                                w_path, w_plan["next_state"], expected_marker_id=w_marker_id
                            )
            if time.monotonic() < deadline:
                _prune_stale_cursor_files(
                    w_path.parent, deadline=min(deadline, time.monotonic() + 0.05)
                )
        except (TimeoutError, OSError):
            pass

    def _skip_wm(code, *, unconfigured_auto=False):
        _save_skip_wm(unconfigured_auto=unconfigured_auto)
        return code

    mode = _outcome_mode()
    if mode == "off":
        return _skip_wm("skip_disabled")
    if not agent_uuid or not client_session_id or (not slot):
        return "skip_unbound"
    _verified_uds, uds_st = _resolve_verified_outcome_unix_socket()
    uds_cfg = uds_st in {"ok", "missing"}
    if uds_st == "untrusted":
        return _skip_wm("skip_untrusted_outcome_socket")
    op_auth_tok, token_kind = resolve_operator_token_with_source(res_home_dir)
    if not op_auth_tok:
        return _skip_wm("skip_no_operator_token", unconfigured_auto=bool(mode == "auto"))
    if mode == "auto" and token_kind != "outcome" and (not uds_cfg):
        return _skip_wm("skip_disabled", unconfigured_auto=True)
    if (
        uds_st == "unset"
        and (not _is_loopback(server_url))
        and (not _is_opt_in(os.environ.get("UNITARES_ALLOW_REMOTE_OPERATOR_TOKEN")))
    ):
        return _skip_wm("skip_untrusted_remote_server")
    try:
        payload = json.loads(payload_text) if payload_text.strip() else {}
    except json.JSONDecodeError:
        return "skip_invalid_payload"
    if not _is_dict(payload):
        return "skip_invalid_payload"
    if host == "codex" and (not _codex_slot_tid(payload, slot)[0]):
        return "skip_session_mismatch"
    main_c_slot = _eff_cur_slot(payload, slot, host)
    if not main_c_slot:
        return "skip_no_transcript"
    path = cursor_path(res_home_dir, main_c_slot, host)

    def _try_prune_cur():
        if time.monotonic() < deadline:
            _prune_stale_cursor_files(path.parent, deadline=min(deadline, time.monotonic() + 0.05))

    lock_wait = max(0.05, min(_lock_timeout_s(), MAX_LOCK_WAIT_S, deadline - time.monotonic()))
    main_slot_sha = _slot_hash(f"{host}:{main_c_slot}")
    early_stat = None
    try:
        with _state_lock(path, timeout_s=lock_wait):
            state, used_marker_id, sidecar_err = _fold_dis_sc(
                path, _read_state(path), slot_hash=main_slot_sha
            )
            if sidecar_err:
                return "ledger_error"
            plan = _collect_and_classify_unlocked(
                payload,
                slot,
                state=state,
                host=host,
                home=res_home_dir,
                agent_uuid=agent_uuid,
                client_session_id=client_session_id,
                deadline=deadline,
                apply_ledger_immediately=False,
            )
            if plan is None:
                return "skip_no_transcript"
            if plan.get("stale_binding"):
                return "skip_stale_binding"
            emittable = plan["emittable"]
            withheld = int(plan["withheld"])
            budget_hit = bool(plan["budget_hit"])
            base_nxt_st = dict(plan["next_state"])
            comm_ledger = dict(plan["initial_ledger"])
            ledger_dirty = False

            def _bind_same():
                b_ok, _, b_tag, b_gen = _slot_bind_meta(
                    home=res_home_dir,
                    slot=slot,
                    agent_uuid=agent_uuid,
                    client_session_id=client_session_id,
                    expected_raw_session_id=str(plan.get("raw_expected_sid") or ""),
                    host=host,
                )
                return bool(
                    b_ok and b_tag == plan["bind_tag"] and (b_gen == plan["home_cache_gen"])
                )

            if not emittable:
                if not _bind_same():
                    return "skip_stale_binding"
                if not budget_hit:
                    base_nxt_st.pop("deferred_call_keys", None)
                    base_nxt_st.pop("deferred_since", None)
                    base_nxt_st.pop("post_retry_counts", None)
                with _pause_itimer():
                    _write_state(path, base_nxt_st)
                    _unlink_dis_sc(path, base_nxt_st, expected_marker_id=used_marker_id)
                early_stat = (
                    "budget_exhausted"
                    if budget_hit
                    else "withheld"
                    if withheld > 0
                    else "skip_nothing_new"
                )

            def _log_withheld_v(v_src, kind_s, reason_s, ts_v=None):
                v_cp = dict(v_src)
                v_cp.pop("_scope_keys", None)
                v_cp["kind"] = kind_s
                v_cp["suppress_reason"] = reason_s
                _append_withheld_ledger(
                    home=res_home_dir, agent_uuid=agent_uuid, host=host, verdict=v_cp, now=ts_v
                )

            if early_stat is None:
                raw_prev_def = state.get("deferred_call_keys") if _is_map(state) else None
                old_def_set = (
                    {str(x) for x in raw_prev_def if _is_str(x) and x}
                    if _is_list(raw_prev_def)
                    else set()
                )
                raw_prev_ds = state.get("deferred_since") if _is_map(state) else None
                old_def_since = (
                    {
                        str(k): float(v)
                        for k, v in raw_prev_ds.items()
                        if _is_str(k) and k and _is_number(v)
                    }
                    if _is_map(raw_prev_ds)
                    else {}
                )
                now_wall = time.time()
                if old_def_set:
                    fresh_em = []
                    for e_inv, e_v in emittable:
                        e_ts = e_inv.get("ts")
                        is_prev_def = any(
                            (
                                str(e_inv.get(kf_e) or "") in old_def_set
                                for kf_e in ("call_key", "extra_call_key")
                            )
                        )
                        def_ref_ts = next(
                            (
                                old_def_since[str(e_inv.get(kf_e) or "")]
                                for kf_e in ("call_key", "extra_call_key")
                                if str(e_inv.get(kf_e) or "") in old_def_since
                            ),
                            e_ts,
                        )
                        if (
                            is_prev_def
                            and _is_number(def_ref_ts)
                            and (now_wall - float(def_ref_ts) > MAX_DEFERRED_AGE_S)
                        ):
                            e_v.pop("_scope_keys", None)
                            _log_withheld_v(e_v, "deferred_expired", "deferred_outcome_stale", e_ts)
                            withheld += 1
                        else:
                            fresh_em.append((e_inv, e_v))
                    emittable = fresh_em
                has_def_backlog = bool(
                    old_def_set
                    and any(
                        (
                            str(inv.get(kf_d) or "") in old_def_set
                            for inv, _v in emittable
                            for kf_d in ("call_key", "extra_call_key")
                        )
                    )
                )
                dropped = 0
                overflow = []
                tail_defer = []
                if has_def_backlog and len(emittable) > MAX_DEFERRED_BACKLOG:
                    for dc_inv, dc_v in emittable[:-MAX_DEFERRED_BACKLOG]:
                        dc_v.pop("_scope_keys", None)
                        _log_withheld_v(
                            dc_v,
                            "deferred_cap_dropped",
                            "exceeded_max_deferred_backlog",
                            dc_inv.get("ts"),
                        )
                        dropped += 1
                    emittable = emittable[-MAX_DEFERRED_BACKLOG:]
                if len(emittable) > MAX_POSTS_PER_STOP:
                    if has_def_backlog:
                        to_post = emittable[:MAX_POSTS_PER_STOP]
                        tail_defer = emittable[MAX_POSTS_PER_STOP:]
                    else:
                        overflow = emittable[:-MAX_POSTS_PER_STOP]
                        to_post = emittable[-MAX_POSTS_PER_STOP:]
                else:
                    to_post = emittable
                deliver = sender if sender is not None else post_harness_outcome_detailed
                takes_timeout = _has_to_arg(deliver)
                logged_fails = list(base_nxt_st.get("logged_post_failures") or [])
                raw_init_rc = base_nxt_st.get("post_retry_counts")
                retry_cnt_m = (
                    {
                        str(k): int(v)
                        for k, v in raw_init_rc.items()
                        if _is_str(k) and k and _is_int_no_b(v) and (v > 0)
                    }
                    if _is_map(raw_init_rc)
                    else {}
                )
                emitted = 0
                failed_post_n = 0
                stale_mid_del = False
                rb_from_idx = 0

                def _mk_cur_state(r_idx, cur_logged, *, include_overflow=False):
                    st = dict(base_nxt_st)
                    unposted = (
                        (overflow if include_overflow else [])
                        + (to_post[r_idx:] if r_idx is not None else [])
                        + tail_defer
                    )
                    if unposted:
                        unpost_keys, starts = _rewind_unpost(
                            st, [rem_inv for rem_inv, _rv in unposted]
                        )
                        rewound_off = (
                            min(int(st.get("offset", 0) or 0), min(starts))
                            if starts
                            else int(plan["prev_offset"])
                        )
                        st["offset"] = rewound_off
                        r_shas = plan.get("rewind_prefix_shas")
                        rw_sha_v = (
                            str(r_shas[rewound_off])
                            if _is_map(r_shas) and rewound_off in r_shas
                            else _rewind_sha_one(
                                payload,
                                slot=slot,
                                host=host,
                                home=res_home_dir,
                                offset=rewound_off,
                                deadline=deadline,
                            )
                        )
                        _set_rewind_sha(st, rewound_off, rw_sha_v)
                        def_keys = []
                        for rem_inv, _rv in unposted:
                            for kf_d in ("call_key", "extra_call_key"):
                                ck_d = str(rem_inv.get(kf_d) or "")
                                if ck_d:
                                    _push_unique(def_keys, ck_d, 512)
                        if def_keys:
                            st["deferred_call_keys"] = def_keys
                            st["deferred_since"] = {
                                ck_s: old_def_since.get(ck_s, now_wall) for ck_s in def_keys[-512:]
                            }
                        else:
                            st.pop("deferred_call_keys", None)
                            st.pop("deferred_since", None)
                        kept_rc = {
                            k: v
                            for k, v in list(retry_cnt_m.items())[-256:]
                            if k in unpost_keys and v > 0
                        }
                        if kept_rc:
                            st["post_retry_counts"] = kept_rc
                        else:
                            st.pop("post_retry_counts", None)
                    else:
                        st.pop("deferred_call_keys", None)
                        st.pop("deferred_since", None)
                        st.pop("post_retry_counts", None)
                    st["logged_post_failures"] = cur_logged[-MAX_LOGGED_POST_FAILURES:]
                    st["updated_at"] = time.time()
                    return st

                pre_post_wrote = False
                try:
                    for idx, (inv, verdict) in enumerate(to_post):
                        rb_from_idx = idx
                        scope_keys = list(verdict.pop("_scope_keys", None) or [])
                        cur_ok, _cur_bts, cur_btag, cur_gen = _slot_bind_meta(
                            home=res_home_dir,
                            slot=slot,
                            agent_uuid=agent_uuid,
                            client_session_id=client_session_id,
                            expected_raw_session_id=str(plan.get("raw_expected_sid") or ""),
                            host=host,
                        )
                        if (
                            not cur_ok
                            or cur_btag != plan["bind_tag"]
                            or cur_gen != plan["home_cache_gen"]
                        ):
                            stale_mid_del = True
                            if emitted > 0:
                                failed_post_n += len(to_post) - idx
                            break
                        remaining = deadline - time.monotonic()
                        if remaining < MIN_POST_TIMEOUT_S:
                            budget_hit = True
                            for rem_inv, rem_verdict in (
                                (overflow if idx == 0 else []) + to_post[idx:] + tail_defer
                            ):
                                rem_verdict.pop("_scope_keys", None)
                                ck = str(rem_inv.get("call_key") or "")
                                if not ck or ck not in logged_fails:
                                    if ck:
                                        _push_unique(logged_fails, ck, MAX_LOGGED_POST_FAILURES)
                                    _log_withheld_v(
                                        rem_verdict,
                                        "budget_deferred",
                                        "helper_budget_deferred_for_retry",
                                        rem_inv.get("ts"),
                                    )
                            failed_post_n += len(to_post) - idx
                            break
                        cand_ledger, resolved_s = _step_ledger(
                            comm_ledger,
                            emit_type=verdict["emit"],
                            scope_keys=scope_keys,
                            now=inv.get("ts"),
                        )
                        verdict["resolved_after_s"] = resolved_s
                        body = build_outcome_body(
                            agent_uuid=agent_uuid,
                            client_session_id=client_session_id,
                            host=host,
                            verdict=verdict,
                            observed_ts=inv.get("ts"),
                        )
                        next_rb_idx = idx + 1 if idx + 1 < len(to_post) else None
                        with _pause_itimer():
                            _write_state(path, _mk_cur_state(next_rb_idx, logged_fails))
                            pre_post_wrote = True
                        post_write_ok, _pw_bts, post_write_btag, post_write_gen = _slot_bind_meta(
                            home=res_home_dir,
                            slot=slot,
                            agent_uuid=agent_uuid,
                            client_session_id=client_session_id,
                            expected_raw_session_id=str(plan.get("raw_expected_sid") or ""),
                            host=host,
                        )
                        if (
                            not post_write_ok
                            or post_write_btag != plan["bind_tag"]
                            or post_write_gen != plan["home_cache_gen"]
                        ):
                            stale_mid_del = True
                            rb_from_idx = idx
                            if emitted > 0:
                                failed_post_n += len(to_post) - idx
                            break
                        rb_from_idx = next_rb_idx
                        global _LAST_OUTCOME_HTTP_STATUS
                        _LAST_OUTCOME_HTTP_STATUS = 0
                        try:
                            if takes_timeout:
                                raw_res = deliver(
                                    server_url,
                                    op_auth_tok,
                                    body,
                                    timeout=min(TOTAL_HELPER_BUDGET_S, remaining),
                                )
                            else:
                                raw_res = deliver(server_url, op_auth_tok, body)
                            if _is_str(raw_res):
                                outcome_status = raw_res
                            else:
                                outcome_status = "ok" if bool(raw_res) else "retryable_failure"
                        except _HelperBudgetTimeout:
                            budget_hit = True
                            outcome_status = "uncertain_timeout"
                        except Exception as exc:
                            if _is_provable_pre_send_connect_error(exc):
                                outcome_status = "retryable_failure"
                            else:
                                outcome_status = "uncertain_timeout"
                        ck = str(inv.get("call_key") or "")
                        inv_keys = [
                            str(inv.get(kf_i) or "")
                            for kf_i in ("call_key", "extra_call_key")
                            if inv.get(kf_i)
                        ]
                        if outcome_status == "ok":
                            emitted += 1
                            comm_ledger = cand_ledger
                            ledger_dirty = True
                            for k_ok in inv_keys:
                                retry_cnt_m.pop(k_ok, None)
                                if k_ok in logged_fails:
                                    logged_fails.remove(k_ok)
                        elif outcome_status in ("uncertain_timeout", "uncertain_http_5xx"):
                            for k_ut in inv_keys:
                                retry_cnt_m.pop(k_ut, None)
                            if outcome_status == "uncertain_http_5xx":
                                _log_withheld_v(
                                    verdict,
                                    "post_http_5xx_uncertain",
                                    "harness_outcome_http_5xx_not_retried",
                                    inv.get("ts"),
                                )
                            else:
                                _log_withheld_v(
                                    verdict,
                                    "post_timeout_uncertain",
                                    "harness_outcome_timeout_not_retried",
                                    inv.get("ts"),
                                )
                            failed_post_n += len(to_post) - idx
                            break
                        elif outcome_status == "permanent_failure":
                            for k_pf in inv_keys:
                                retry_cnt_m.pop(k_pf, None)
                            _log_withheld_v(
                                verdict,
                                "post_rejected",
                                "harness_outcome_permanent_rejection",
                                inv.get("ts"),
                            )
                            if _LAST_OUTCOME_HTTP_STATUS in {401, 403, 404}:
                                for ep_inv, ep_v in to_post[idx + 1 :] + tail_defer:
                                    ep_v.pop("_scope_keys", None)
                                    for kf_ep in ("call_key", "extra_call_key"):
                                        if ep_inv.get(kf_ep):
                                            retry_cnt_m.pop(str(ep_inv[kf_ep]), None)
                                    _log_withheld_v(
                                        ep_v,
                                        "post_rejected",
                                        "harness_outcome_permanent_rejection",
                                        ep_inv.get("ts"),
                                    )
                                tail_defer = []
                                rb_from_idx = None
                                failed_post_n += len(to_post) - idx
                                break
                            failed_post_n += 1
                        else:
                            attempts = (
                                max([int(retry_cnt_m.get(k_rt, 0)) for k_rt in inv_keys], default=0)
                                + 1
                            )
                            if inv_keys and attempts >= MAX_POST_RETRY_ATTEMPTS:
                                for k_ex in inv_keys:
                                    retry_cnt_m.pop(k_ex, None)
                                    if k_ex in logged_fails:
                                        logged_fails.remove(k_ex)
                                _log_withheld_v(
                                    verdict,
                                    "post_retry_exhausted",
                                    "harness_outcome_retry_limit_exceeded",
                                    inv.get("ts"),
                                )
                                failed_post_n += len(to_post) - idx
                                break
                            for k_rt in inv_keys:
                                retry_cnt_m[k_rt] = attempts
                            rb_from_idx = idx
                            if not inv_keys or not any((k_lg in logged_fails for k_lg in inv_keys)):
                                for k_lg in inv_keys:
                                    _push_unique(logged_fails, k_lg, MAX_LOGGED_POST_FAILURES)
                                _log_withheld_v(
                                    verdict,
                                    "post_failed",
                                    "harness_outcome_post_failed",
                                    inv.get("ts"),
                                )
                            failed_post_n += len(to_post) - idx
                            break
                finally:
                    with _pause_itimer(raise_on_exit=False):
                        keep_overflow_for_retry = bool(overflow and rb_from_idx == 0)
                        for _oi, ov_v in (
                            overflow
                            + tail_defer
                            + (to_post[rb_from_idx:] if rb_from_idx is not None else [])
                        ):
                            ov_v.pop("_scope_keys", None)
                        commit_ok = (
                            not stale_mid_del and _bind_same() or (emitted > 0 and path.exists())
                        )
                        if commit_ok and overflow and (not keep_overflow_for_retry):
                            dropped += len(overflow)
                            for ov_inv, ov_verdict in overflow:
                                _log_withheld_v(
                                    ov_verdict,
                                    "cap_dropped",
                                    "exceeded_max_posts_per_stop",
                                    ov_inv.get("ts"),
                                )
                        if commit_ok:
                            next_state = _mk_cur_state(
                                rb_from_idx, logged_fails, include_overflow=keep_overflow_for_retry
                            )
                            _write_state(path, next_state)
                            if rb_from_idx is None and (not tail_defer):
                                _unlink_dis_sc(path, next_state, expected_marker_id=used_marker_id)
                            if ledger_dirty and comm_ledger != plan["initial_ledger"]:
                                _save_resolution_ledger(plan["ledger_path"], comm_ledger)
                        elif (
                            pre_post_wrote and emitted == 0 and (rb_from_idx == 0) and path.exists()
                        ):
                            _write_state(path, state)
                        if _DEFERRED_ALARM_FIRED:
                            budget_hit = True
    except _HelperBudgetTimeout:
        return "budget_exhausted"
    except TimeoutError:
        _append_withheld_ledger(
            home=res_home_dir,
            agent_uuid=agent_uuid,
            host=host,
            verdict={
                "emit": "none",
                "kind": "lock_timeout_deferred",
                "suppress_reason": "cursor_state_lock_timeout",
            },
        )
        return "ledger_error"
    except Exception:
        return "ledger_error"
    if early_stat is not None:
        _try_prune_cur()
        return early_stat
    if stale_mid_del and emitted == 0:
        _try_prune_cur()
        return "skip_stale_binding"
    _try_prune_cur()
    if emitted > 0:
        if failed_post_n > 0 or budget_hit or stale_mid_del:
            return "partial_failed"
        return "sent_capped" if dropped > 0 else "sent"
    if budget_hit:
        return "budget_exhausted"
    if failed_post_n > 0:
        return "post_failed"
    if withheld > 0:
        return "withheld"
    return "skip_nothing_new"


def _cli(argv=None, *, started=None, prev_alarm_handler=None):
    t_start = time.monotonic() if started is None else started
    parser = argparse.ArgumentParser(
        description="Emit verified test_passed / test_failed outcomes at Stop"
    )
    parser.add_argument("--host", choices=("codex", "agy"), required=True)
    parser.add_argument("--uuid", default="")
    parser.add_argument("--client-session-id", default="")
    parser.add_argument("--slot", default="")
    parser.add_argument("--server-url", default="http://localhost:8767")
    args = parser.parse_args(argv)
    has_itimer = hasattr(signal, "ITIMER_REAL") and hasattr(signal, "SIGALRM")
    prev_handler = prev_alarm_handler
    if has_itimer:
        installed = signal.signal(signal.SIGALRM, _on_budget_alarm)
        if prev_handler is None:
            prev_handler = installed
        rem_budget = max(0.05, TOTAL_HELPER_BUDGET_S - max(0.0, time.monotonic() - t_start))
        signal.setitimer(signal.ITIMER_REAL, rem_budget)
    try:
        payload_text = "" if sys.stdin.isatty() else sys.stdin.read()
        status = run(
            payload_text,
            agent_uuid=args.uuid.strip(),
            client_session_id=args.client_session_id.strip(),
            slot=args.slot.strip(),
            server_url=args.server_url,
            host=args.host,
            deadline=t_start + COOPERATIVE_DEADLINE_S,
        )
        should_diag_log = status in {
            "skip_untrusted_outcome_socket",
            "skip_untrusted_remote_server",
            "skip_session_mismatch",
            "ledger_error",
            "post_failed",
            "partial_failed",
        } or (
            status == "skip_no_operator_token"
            and (
                _outcome_mode() == "on"
                or _resolve_verified_outcome_unix_socket()[1] in {"ok", "missing"}
            )
        )
        if status == "skip_no_transcript":
            try:
                st_dir = cursor_path(Path.home(), args.slot.strip() or "slot", args.host).parent
                st_file = (
                    st_dir
                    / f".skip-no-tx-{_sha_hex(f'{args.host}:{args.slot.strip()}', 16)}.stamp"
                )
                now_d = time.time()
                if not st_file.is_file() or (now_d - st_file.stat().st_mtime >= 3600.0):
                    should_diag_log = True
                    st_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
                    st_file.write_text(str(int(now_d)), encoding="ascii")
            except OSError:
                should_diag_log = True
        if should_diag_log:
            try:
                lp = Path(
                    os.environ.get("UNITARES_CHECKIN_LOG")
                    or Path.home() / ".unitares" / "checkins.log"
                ).expanduser()
                uid_l = _cur_uid()
                if not os.path.lexists(lp) or (
                    stat.S_ISREG(os.lstat(lp).st_mode)
                    and (uid_l is None or os.lstat(lp).st_uid == uid_l)
                ):
                    lp.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                    lfd = os.open(
                        str(lp),
                        os.O_WRONLY
                        | os.O_CREAT
                        | os.O_APPEND
                        | getattr(os, "O_NONBLOCK", 0)
                        | getattr(os, "O_NOFOLLOW", 0),
                        0o600,
                    )
                    try:
                        if stat.S_ISREG(os.fstat(lfd).st_mode):
                            http_extra = (
                                f" http_status={_LAST_OUTCOME_HTTP_STATUS}"
                                if _LAST_OUTCOME_HTTP_STATUS
                                else ""
                            )
                            os.write(
                                lfd,
                                f"[{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}] test_outcomes host={args.host} status={status}{http_extra}\n".encode(
                                    "utf-8"
                                ),
                            )
                    finally:
                        os.close(lfd)
            except OSError:
                pass
    except _HelperBudgetTimeout:
        status = "budget_exhausted"
    finally:
        _disarm_itimer()
        if has_itimer and prev_handler is not None:
            signal.signal(signal.SIGALRM, prev_handler)
    print(status)
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli())
